"""Offline unit tests for Website Contact, Ad Pixel & Tech Stack Enricher."""
from __future__ import annotations

import asyncio
import httpx

from src.enricher import enrich_domain, extract_page_signals, normalize_url

HOME_HTML = """
<!doctype html>
<html>
<head>
  <title>Nordic Glow — Skincare DTC</title>
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {"@type": "Organization", "name": "Third Party Cited", "url": "https://other.org"},
      {
        "@type": ["Organization", "ProfessionalService"],
        "name": "Nordic Glow AS",
        "url": "https://nordicglow.no",
        "email": "mailto:hello@nordicglow.no",
        "telephone": "+47 90 12 34 56",
        "sameAs": ["https://www.youtube.com/@nordicglow"]
      }
    ]
  }
  </script>
  <script src="https://connect.facebook.net/en_US/fbevents.js"></script>
  <script src="https://analytics.tiktok.com/i18n/pixel/events.js"></script>
  <script src="https://static.klaviyo.com/onsite/js/klaviyo.js"></script>
  <script src="https://www.googletagmanager.com/gtag/js?id=G-ABC12345"></script>
  <script src="https://cdn.segment.com/analytics.js/v1/abc/analytics.min.js"></script>
  <link rel="stylesheet" href="https://cdn.shopify.com/s/files/1/theme.css" />
</head>
<body>
  <a href="/pricing">Pricing</a>
  <a href="/contact">Contact Us</a>
  <a href="https://www.instagram.com/nordicglow">Instagram</a>
  <a href="https://www.linkedin.com/company/nordic-glow">LinkedIn</a>
  <a href="https://wa.me/4790001122">WhatsApp</a>
  <a href="https://calendly.com/nordicglow/demo">Book demo</a>
  <img src="logo@2x.png" />
  <img src="noise@20aq.289c1f1d.avif" />
  <input type="email" placeholder="you@yourbrand.com" />
  <input type="email" placeholder="jane@actualcompany.io" />
  <p>Integrates with WooCommerce stores worldwide. Ignore test@sentry.io, m.thornton@example.co.uk, example@nordicglow.no, noreply@nordicglow.no and reach \\u003efounder@nordicglow.no</p>
</body>
</html>
"""

CONTACT_HTML = """
<!doctype html>
<html>
<body>
  <a href="mailto:sales@nordicglow.no?subject=Hello">Sales</a>
  <a href="tel:+47 22 11 33 44">Call us</a>
  <script src="https://js.stripe.com/v3/"></script>
</body>
</html>
"""


def test_normalize_url() -> None:
    assert normalize_url("stripe.com") == "https://stripe.com/"
    assert normalize_url("https://Example.COM/about") == "https://example.com/about"
    assert normalize_url("") == ""


def test_extract_signals_pixels_tech_and_contacts() -> None:
    sig = extract_page_signals(HOME_HTML, "https://nordicglow.no/", {"server": "cloudflare", "x-vercel-id": "iad1::123"})
    assert sig["title"] == "Nordic Glow — Skincare DTC"
    assert sig["companyName"] == "Nordic Glow AS"
    assert sig["pricingUrl"] == "https://nordicglow.no/pricing"
    assert "Meta Pixel" in sig["adPixels"]
    assert "TikTok Pixel" in sig["adPixels"]
    assert "Klaviyo" in sig["adPixels"]
    assert "Google Analytics 4" in sig["adPixels"]
    assert "Segment" in sig["adPixels"]
    assert "Shopify" in sig["techStack"]
    assert "WooCommerce" not in sig["techStack"]
    assert "Cloudflare" in sig["techStack"]
    assert "Vercel" in sig["techStack"]
    assert sig["socials"]["instagram"] == "https://www.instagram.com/nordicglow"
    assert sig["socials"]["linkedin"] == "https://www.linkedin.com/company/nordic-glow"
    assert sig["socials"]["youtube"] == "https://www.youtube.com/@nordicglow"
    assert "https://calendly.com/nordicglow/demo" in sig["bookingLinks"]
    assert "https://wa.me/4790001122" in sig["whatsapp"]
    assert "https://nordicglow.no/contact" in sig["contactLinks"]


def test_enrich_domain_two_hop_and_email_scoring() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/contact":
            return httpx.Response(200, text=CONTACT_HTML, headers={"content-type": "text/html"})
        return httpx.Response(200, text=HOME_HTML, headers={"content-type": "text/html", "server": "cloudflare"})

    async def _run() -> dict:
        transport = httpx.MockTransport(handler)
        async with httpx.AsyncClient(transport=transport) as client:
            return await enrich_domain("nordicglow.no", client, max_pages=3, check_dns=False)

    res = asyncio.run(_run())
    assert res["ok"] is True
    assert res["pagesScanned"] == 2
    assert res["companyName"] == "Nordic Glow AS"
    assert res["pricingUrl"] == "https://nordicglow.no/pricing"
    assert res["emails"] == ["founder@nordicglow.no", "hello@nordicglow.no", "sales@nordicglow.no"]
    assert "+4722113344" in res["phones"]
    assert "+4790123456" in res["phones"]
    assert "Stripe" in res["techStack"]
    assert "Shopify" in res["techStack"]
    assert "Meta Pixel" in res["adPixels"]
    assert "Segment" in res["adPixels"]
