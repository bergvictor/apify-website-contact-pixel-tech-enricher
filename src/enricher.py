"""Fast zero-proxy B2B contact, ad-pixel, and tech-stack extractor."""
from __future__ import annotations

import ipaddress
import json
import re
import socket
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,14}\b")
PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s.\-]?)?(?:\(?\d{2,4}\)?[\s.\-]?){2,4}\d{2,4}")

JUNK_EMAIL_DOMAINS = {
    "example.com", "example.org", "domain.com", "email.com", "sentry.io",
    "sentry.wixpress.com", "wixpress.com", "w3.org", "schema.org", "cloudflare.com",
    "yourbrand.com", "yourdomain.com", "yoursite.com", "yourcompany.com", "company.com",
    "acme.com", "test.com", "website.com",
}
JUNK_EMAIL_LOCALS = {
    "example", "test", "testing", "user", "username", "name", "email", "you", "yourname",
    "placeholder", "someone", "john.doe", "jane.doe", "firstname.lastname", "noreply",
    "no-reply", "donotreply", "do-not-reply", "mailer-daemon", "postmaster",
}
JUNK_EMAIL_EXTS = (
    ".png", ".jpg", ".jpeg", ".webp", ".avif", ".svg", ".gif", ".ico",
    ".css", ".js", ".mjs", ".map", ".woff", ".woff2", ".ttf", ".mp4", ".webm", ".json", ".xml",
)
PRIORITY_PREFIXES = ("founder", "ceo", "hello", "sales", "contact", "hi", "info", "partners", "press", "team")

CONTACT_HINTS = ("contact", "about", "imprint", "impressum", "kontakt", "om-oss", "team", "legal", "privacy")
PRICING_HINTS = ("/pricing", "/plans", "/packages", "/priser")

SOCIAL_PATTERNS: dict[str, re.Pattern[str]] = {
    "linkedin": re.compile(r"https?://(?:[\w\-]+\.)?linkedin\.com/(?:company|in)/[A-Za-z0-9\-_%]+", re.I),
    "instagram": re.compile(r"https?://(?:www\.)?instagram\.com/[A-Za-z0-9_.]+", re.I),
    "tiktok": re.compile(r"https?://(?:www\.)?tiktok\.com/@[A-Za-z0-9_.]+", re.I),
    "youtube": re.compile(r"https?://(?:www\.)?youtube\.com/(?:@|channel/|c/)[A-Za-z0-9_\-]+", re.I),
    "x": re.compile(r"https?://(?:www\.)?(?:x\.com|twitter\.com)/[A-Za-z0-9_]{2,30}", re.I),
    "facebook": re.compile(r"https?://(?:www\.)?facebook\.com/[A-Za-z0-9.\-]+", re.I),
    "github": re.compile(r"https?://(?:www\.)?github\.com/[A-Za-z0-9\-]+", re.I),
}

BOOKING_RE = re.compile(
    r"https?://(?:[\w\-]+\.)?(?:calendly\.com|cal\.com|meetings\.hubspot\.com|appointlet\.com|savvycal\.com|tidycal\.com)/[^\s\"'<>]+",
    re.I,
)
WHATSAPP_RE = re.compile(r"https?://(?:wa\.me|api\.whatsapp\.com/send[^\s\"'<>]*|chat\.whatsapp\.com)/[^\s\"'<>]*", re.I)

PIXEL_SIGNATURES: list[tuple[str, re.Pattern[str]]] = [
    ("Meta Pixel", re.compile(r"connect\.facebook\.net/.*/fbevents\.js|\bfbq\s*\(\s*['\"]init['\"]", re.I)),
    ("TikTok Pixel", re.compile(r"analytics\.tiktok\.com|ttq\.load\s*\(", re.I)),
    ("Google Ads", re.compile(r"gtag\s*\(\s*['\"]config['\"],\s*['\"]AW-|googleadservices\.com/pagead/conversion", re.I)),
    ("Google Analytics 4", re.compile(r"gtag\s*\(\s*['\"]config['\"],\s*['\"]G-|googletagmanager\.com/gtag/js\?id=G-", re.I)),
    ("Google Tag Manager", re.compile(r"googletagmanager\.com/gtm\.js\?id=GTM-", re.I)),
    ("Klaviyo", re.compile(r"static\.klaviyo\.com|klaviyo\.com/onsite/js", re.I)),
    ("LinkedIn Insight", re.compile(r"snap\.licdn\.com/li\.lms-analytics|_linkedin_partner_id", re.I)),
    ("Pinterest Tag", re.compile(r"s\.pinimg\.com/ct/core\.js|pintrk\s*\(", re.I)),
    ("Snapchat Pixel", re.compile(r"sc-static\.net/scevent\.min\.js|snaptr\s*\(", re.I)),
    ("Hotjar", re.compile(r"static\.hotjar\.com|hjid", re.I)),
    ("Microsoft Clarity", re.compile(r"clarity\.ms/tag/", re.I)),
    ("HubSpot", re.compile(r"js\.hs-scripts\.com|js\.hsforms\.net", re.I)),
    ("PostHog", re.compile(r"posthog\.init|app\.posthog\.com|us\.i\.posthog\.com", re.I)),
    ("Plausible", re.compile(r"plausible\.io/js/", re.I)),
    ("Segment", re.compile(r"cdn\.segment\.com/analytics\.js|analytics\.load\s*\(", re.I)),
    ("Mixpanel", re.compile(r"cdn\.mxpnl\.com|mixpanel\.init\s*\(", re.I)),
    ("Amplitude", re.compile(r"cdn\.amplitude\.com|amplitude\.getInstance", re.I)),
    ("FullStory", re.compile(r"fullstory\.com/s/fs\.js", re.I)),
    ("Reddit Pixel", re.compile(r"redditstatic\.com/ads/pixel\.js|rdt\s*\(\s*['\"]init['\"]", re.I)),
    ("X/Twitter Pixel", re.compile(r"static\.ads-twitter\.com/uwt\.js|twq\s*\(\s*['\"]init['\"]", re.I)),
    ("Cloudflare Web Analytics", re.compile(r"static\.cloudflareinsights\.com/beacon\.min\.js", re.I)),
]

TECH_SIGNATURES: list[tuple[str, re.Pattern[str]]] = [
    ("Shopify", re.compile(r"cdn\.shopify\.com|Shopify\.theme|myshopify\.com", re.I)),
    ("WooCommerce", re.compile(r"/wp-content/plugins/woocommerce|wc-block-|woocommerce-js|woocommerce_params|class=\"[^\"]*woocommerce", re.I)),
    ("WordPress", re.compile(r"/wp-content/|/wp-includes/|content=\"WordPress", re.I)),
    ("Webflow", re.compile(r"assets\.website-files\.com|cdn\.prod\.website-files\.com|data-wf-site", re.I)),
    ("Framer", re.compile(r"framerusercontent\.com|content=\"Framer", re.I)),
    ("Squarespace", re.compile(r"static1\.squarespace\.com|Squarespace\.Constants", re.I)),
    ("Wix", re.compile(r"static\.wixstatic\.com|X-Wix-", re.I)),
    ("Next.js", re.compile(r"__NEXT_DATA__|/_next/static/", re.I)),
    ("Nuxt", re.compile(r"__NUXT__|/_nuxt/", re.I)),
    ("Ghost", re.compile(r"content=\"Ghost|ghost-portal", re.I)),
    ("Stripe", re.compile(r"js\.stripe\.com|buy\.stripe\.com", re.I)),
    ("Paddle", re.compile(r"cdn\.paddle\.com/paddle", re.I)),
    ("Lemon Squeezy", re.compile(r"lemonsqueezy\.com|assets\.lemonsqueezy\.com", re.I)),
    ("Intercom", re.compile(r"widget\.intercom\.io|intercomSettings", re.I)),
    ("Crisp", re.compile(r"client\.crisp\.chat", re.I)),
    ("Zendesk", re.compile(r"static\.zdassets\.com", re.I)),
    ("Smartsupp", re.compile(r"smartsuppchat\.com", re.I)),
    ("Drift", re.compile(r"js\.driftt\.com", re.I)),
    ("Triple Whale", re.compile(r"api\.config-security\.com|triplepixel", re.I)),
]


def normalize_url(raw: str) -> str:
    s = raw.strip()
    if not s:
        return ""
    if not re.match(r"^https?://", s, re.I):
        s = "https://" + s
    p = urlparse(s)
    if not p.netloc:
        return ""
    return f"{p.scheme.lower()}://{p.netloc.lower()}{p.path or '/'}"


def is_public_host(hostname: str) -> bool:
    if not hostname or hostname.lower() in {"localhost", "localhost.localdomain"}:
        return False
    try:
        infos = socket.getaddrinfo(hostname, None)
    except OSError:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False
    return True


def _clean_emails(found: set[str], domain: str) -> list[str]:
    clean = []
    for e in found:
        low = e.lower().strip(".,;:)")
        if any(low.endswith(ext) for ext in JUNK_EMAIL_EXTS):
            continue
        local, dom = low.split("@", 1)
        if local in JUNK_EMAIL_LOCALS or dom in JUNK_EMAIL_DOMAINS or dom.startswith("example."):
            continue
        clean.append(low)

    root_dom = domain.lower().removeprefix("www.")

    def _rank(em: str) -> tuple[int, int, str]:
        local, dom = em.split("@", 1)
        same_dom = 0 if (dom == root_dom or dom.endswith("." + root_dom)) else 1
        pref_rank = next((i for i, p in enumerate(PRIORITY_PREFIXES) if local.startswith(p)), 50)
        return (same_dom, pref_rank, em)

    return sorted(set(clean), key=_rank)[:15]


def extract_page_signals(html: str, page_url: str, headers: dict[str, str] | None = None) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True)[:160] if soup.title else ""

    html_clean = re.sub(r'placeholder\s*=\s*(["\']).*?\1', "", html, flags=re.I)
    html_clean = re.sub(r"\\u00[0-9a-fA-F]{2}|\\[nrt]", " ", html_clean)
    emails: set[str] = set(EMAIL_RE.findall(html_clean))
    phones: set[str] = set()
    whatsapp: set[str] = set(WHATSAPP_RE.findall(html))
    bookings: set[str] = set(BOOKING_RE.findall(html))
    socials: dict[str, str] = {}
    contact_links: list[str] = []
    pricing_url: str | None = None
    company_name: str | None = None
    base_host = urlparse(page_url).netloc.lower().removeprefix("www.")
    org_types = {"organization", "corporation", "localbusiness", "professionalservice", "store", "softwareapplication"}

    # Parse Schema.org JSON-LD for official company name, email, phone, and sameAs socials
    def _walk_ld(obj: object) -> None:
        nonlocal company_name
        if isinstance(obj, list):
            for it in obj:
                _walk_ld(it)
            return
        if not isinstance(obj, dict):
            return
        raw_t = obj.get("@type")
        otypes = {str(t).lower() for t in (raw_t if isinstance(raw_t, list) else [raw_t]) if t}
        if not company_name and (otypes & org_types):
            ref_url = str(obj.get("url") or obj.get("@id") or "").lower()
            ref_host = urlparse(ref_url).netloc.removeprefix("www.") if ref_url.startswith("http") else ""
            if not ref_host or ref_host == base_host or ref_host.endswith("." + base_host):
                nm = str(obj.get("name") or "").strip()
                if nm:
                    company_name = nm[:120]
        em = obj.get("email")
        if isinstance(em, str):
            em_clean = em.replace("mailto:", "").strip()
            if EMAIL_RE.fullmatch(em_clean):
                emails.add(em_clean)
        tel = obj.get("telephone")
        if isinstance(tel, str):
            raw_p = re.sub(r"[^\d+]", "", tel)
            if 7 <= len(re.sub(r"\D", "", raw_p)) <= 16:
                phones.add(raw_p)
        same_as = obj.get("sameAs")
        for s_item in (same_as if isinstance(same_as, list) else ([same_as] if isinstance(same_as, str) else [])):
            if not isinstance(s_item, str):
                continue
            for net, pat in SOCIAL_PATTERNS.items():
                if net not in socials and pat.match(s_item.strip()):
                    socials[net] = s_item.strip().split("?", 1)[0].rstrip("/")
        for v in obj.values():
            if isinstance(v, (dict, list)):
                _walk_ld(v)

    for sc in soup.find_all("script", attrs={"type": re.compile(r"ld\+json", re.I)}):
        raw_ld = sc.string or sc.get_text()
        if not raw_ld or len(raw_ld) > 200_000:
            continue
        try:
            _walk_ld(json.loads(raw_ld))
        except Exception:
            pass

    if not company_name:
        og = soup.find("meta", attrs={"property": re.compile(r"^og:site_name$", re.I)}) or soup.find("meta", attrs={"name": re.compile(r"^application-name$", re.I)})
        if og and og.get("content"):
            nm = str(og["content"]).strip()
            if nm:
                company_name = nm[:120]
    if not company_name and title:
        # Take clean brand segment from title (e.g. "Aidn: En enklere..." -> "Aidn")
        brand = re.split(r"\s*[\|\-–—:]\s*", title)[0].strip()
        if 2 <= len(brand) <= 48 and len(brand.split()) <= 5:
            company_name = brand
    elif company_name and ":" in company_name and len(company_name) > 24:
        company_name = company_name.split(":", 1)[0].strip()

    for a in soup.find_all("a", href=True):
        href = str(a["href"]).strip()
        if href.lower().startswith("mailto:"):
            addr = href[7:].split("?", 1)[0].strip()
            if EMAIL_RE.fullmatch(addr):
                emails.add(addr)
        elif href.lower().startswith("tel:"):
            raw_p = re.sub(r"[^\d+]", "", href[4:].split("?", 1)[0])
            if 7 <= len(re.sub(r"\D", "", raw_p)) <= 16:
                phones.add(raw_p)
        else:
            full = urljoin(page_url, href)
            if WHATSAPP_RE.match(full):
                whatsapp.add(full.split("#", 1)[0])
            if BOOKING_RE.match(full):
                bookings.add(full.split("#", 1)[0])
            for net, pat in SOCIAL_PATTERNS.items():
                if net not in socials and pat.match(full):
                    if not any(bad in full.lower() for bad in ("/sharer", "/intent/", "/share?", "facebook.com/tr")):
                        socials[net] = full.split("?", 1)[0].rstrip("/")
            pu = urlparse(full)
            if pu.scheme in ("http", "https") and pu.netloc.lower().removeprefix("www.") == base_host:
                path_low = (pu.path or "").lower()
                text_low = a.get_text(" ", strip=True).lower()
                clean_link = f"{pu.scheme}://{pu.netloc}{pu.path}".rstrip("/")
                if not pricing_url and (any(path_low.startswith(ph) for ph in PRICING_HINTS) or text_low in {"pricing", "plans"}):
                    pricing_url = clean_link
                if any(h in path_low or h in text_low for h in CONTACT_HINTS):
                    if clean_link not in contact_links and clean_link != page_url.rstrip("/"):
                        contact_links.append(clean_link)

    # Also catch visible international phones in footer/contact text
    for m in PHONE_RE.findall(soup.get_text(" ", strip=True)[:25000]):
        digits = re.sub(r"\D", "", m)
        if m.strip().startswith("+") and 9 <= len(digits) <= 15:
            phones.add(m.strip())

    blob = html
    if headers:
        hdr_blob = "\n".join(f"{k}: {v}" for k, v in headers.items())
        blob = hdr_blob + "\n" + html

    pixels = [name for name, pat in PIXEL_SIGNATURES if pat.search(blob)]
    tech = [name for name, pat in TECH_SIGNATURES if pat.search(blob)]
    if headers:
        hdr_keys = {k.lower(): v.lower() for k, v in headers.items()}
        server = hdr_keys.get("server", "")
        if "cloudflare" in server or "cf-ray" in hdr_keys:
            tech.append("Cloudflare")
        if "vercel" in server or "x-vercel-id" in hdr_keys:
            tech.append("Vercel")
        if "netlify" in server or "x-nf-request-id" in hdr_keys:
            tech.append("Netlify")

    return {
        "title": title,
        "companyName": company_name,
        "pricingUrl": pricing_url,
        "emails": emails,
        "phones": phones,
        "whatsapp": whatsapp,
        "bookingLinks": bookings,
        "socials": socials,
        "adPixels": sorted(set(pixels)),
        "techStack": sorted(set(tech)),
        "contactLinks": contact_links,
    }


async def enrich_domain(
    raw_domain: str,
    client: httpx.AsyncClient,
    *,
    max_pages: int = 3,
    check_dns: bool = True,
) -> dict:
    url = normalize_url(raw_domain)
    if not url:
        return {"domain": raw_domain, "url": "", "ok": False, "error": "invalid_domain"}
    host = urlparse(url).netloc.lower().split(":", 1)[0]
    if check_dns and not is_public_host(host):
        return {"domain": host, "url": url, "ok": False, "error": "blocked_or_unresolvable_host"}

    all_emails: set[str] = set()
    all_phones: set[str] = set()
    all_wa: set[str] = set()
    all_book: set[str] = set()
    all_socials: dict[str, str] = {}
    all_pixels: set[str] = set()
    all_tech: set[str] = set()
    title = ""
    company_name: str | None = None
    pricing_url: str | None = None
    final_url = url
    scanned = 0

    try:
        r = await client.get(url, follow_redirects=True)
        r.raise_for_status()
        final_url = str(r.url)
        sig = extract_page_signals(r.text, final_url, dict(r.headers))
        scanned += 1
        title = sig["title"]
        company_name = sig["companyName"]
        pricing_url = sig["pricingUrl"]
        all_emails |= sig["emails"]
        all_phones |= sig["phones"]
        all_wa |= sig["whatsapp"]
        all_book |= sig["bookingLinks"]
        all_socials.update(sig["socials"])
        all_pixels.update(sig["adPixels"])
        all_tech.update(sig["techStack"])

        for extra_url in sig["contactLinks"][: max(0, max_pages - 1)]:
            try:
                er = await client.get(extra_url, follow_redirects=True)
                if er.status_code >= 400 or "html" not in er.headers.get("content-type", "text/html").lower():
                    continue
                esig = extract_page_signals(er.text, str(er.url), dict(er.headers))
                scanned += 1
                company_name = company_name or esig["companyName"]
                pricing_url = pricing_url or esig["pricingUrl"]
                all_emails |= esig["emails"]
                all_phones |= esig["phones"]
                all_wa |= esig["whatsapp"]
                all_book |= esig["bookingLinks"]
                for k, v in esig["socials"].items():
                    all_socials.setdefault(k, v)
                all_pixels.update(esig["adPixels"])
                all_tech.update(esig["techStack"])
            except Exception:
                continue
    except Exception as exc:
        return {
            "domain": host,
            "url": final_url,
            "ok": False,
            "companyName": None,
            "title": "",
            "pricingUrl": None,
            "emails": [],
            "phones": [],
            "whatsapp": [],
            "bookingLinks": [],
            "socials": {},
            "adPixels": [],
            "techStack": [],
            "pagesScanned": scanned,
            "error": type(exc).__name__,
        }

    return {
        "domain": host.removeprefix("www."),
        "url": final_url,
        "ok": True,
        "companyName": company_name,
        "title": title,
        "pricingUrl": pricing_url,
        "emails": _clean_emails(all_emails, host),
        "phones": sorted(all_phones)[:10],
        "whatsapp": sorted(all_wa)[:5],
        "bookingLinks": sorted(all_book)[:5],
        "socials": all_socials,
        "adPixels": sorted(all_pixels),
        "techStack": sorted(all_tech),
        "pagesScanned": scanned,
        "error": None,
    }
