# Website Contact, Ad Pixel & Tech Stack Enricher (Fast B2B / n8n / MCP)

[![Watch 45s Live Demo on YouTube](https://img.youtube.com/vi/9otUdf-1w9I/maxresdefault.jpg)](https://youtu.be/9otUdf-1w9I)
> **Watch the live walkthrough:** [Website Contact, Ad Pixel & Tech Stack Enricher API ($2/1k | B2B n8n + Clay + MCP Demo)](https://youtu.be/9otUdf-1w9I)

Zero-proxy, sub-2-second B2B website enrichment built for **n8n**, **Make**, **Clay**, sales agencies, and **Model Context Protocol (MCP)** AI agents — extract prioritized emails, phones, WhatsApp, booking links, social profiles, 21+ ad pixels, and 22+ tech-stack signals at **`$2 / 1,000` domains** (`$0.002/domain` on Free; down to **`$1.20 / 1,000`** on Gold — up to 40% off, `$0.00005` start, `$0/mo` minimum).

> **Try free & compare before you automate:**
> - **Free Live Browser Checkers (zero signup):** [Free AI Search (GEO) Checker](https://vimplement-tools.pages.dev/ai-search-checker/) · [Free Email MX / SPF / DMARC Checker](https://vimplement-tools.pages.dev/email-mx-checker/)
> - **BOFU Comparison & Guide:** [B2B Lead Enrichment & RAG API Suite (vs Clay & Apollo)](https://vimplement-tools.pages.dev/b2b-lead-enrichment-rag-api/) · [Claude Code MCP Data APIs Guide](https://vimplement-tools.pages.dev/guides/claude-code-mcp-data-apis/)
> - **Ecosystem & Setup:** [22 Free Tools](https://vimplement-tools.pages.dev) · [22 MIT n8n Workflows](https://vimplement-tools.pages.dev/n8n-templates/) · [22 Live APIs](https://apify.com/vimplement) · [Async Done-For-You 48h Setup (`$299` flat)](https://vimplement-tools.pages.dev/dfy-setup/?preset=b2b)

## Why Use This API vs Clay, Apollo & BuiltWith

| Feature | This Actor (`vimplement`) | Clay (`$149–$800/mo`) | Apollo (`$59–$149/mo`) | BuiltWith (`$295+/mo`) |
| --- | --- | --- | --- | --- |
| **Pricing** | **`$2 / 1,000` domains** (`$0.002/domain`; Gold **`$1.20/1k`**, `$0.00005` start, `$0/mo`) | Monthly credits + seat lock-in | Per-seat + export credits | Monthly or annual subscription |
| **Data Freshness** | **Live 2-hop crawl (`/contact`, `/about`, `/imprint`)** | Waterfall of cached vendors | Static contact database | Periodic tech index |
| **Emails, Phones & Scheduling** | **Ranked emails, `tel:`, WhatsApp, Calendly/Cal.com** | Multi-credit enrichment stack | Contacts only (no scheduling links) | Limited / separate lookup |
| **Ad Pixels & Tech Stack** | **21+ pixels + 22+ CMS/hosting/payment tools** | Extra enrichment credits | Not included | Tech stack only |
| **Failed / Blocked Domains** | **`$0` charged** (zero proxies needed) | Waterfall steps still burn credits | Credit-based | Flat subscription |
| **MCP + n8n Native** | **Yes** (Official MCP Registry + MIT n8n workflows) | Webhooks / Claygent | REST API / no native MCP | REST API / no native MCP |

## 10-Second Claude Code / Cursor MCP Setup

Add this to Claude Desktop, Claude Code, Cursor, VS Code, or Windsurf (or generate multi-Actor configs at **[vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/)**):

```json
{
  "mcpServers": {
    "website-contact-enricher": {
      "type": "http",
      "url": "https://mcp.apify.com/?actors=vimplement/website-contact-pixel-tech-enricher",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

- **n8n Synchronous Endpoint:** `POST https://api.apify.com/v2/acts/vimplement~website-contact-pixel-tech-enricher/run-sync-get-dataset-items`
- **Optional Done-For-You 48h Async B2B Pipeline (`$299` flat):** [Request an async enrichment + MX verification pipeline wired into HubSpot, Clay, Slack, or n8n](https://vimplement-tools.pages.dev/dfy-setup/?preset=b2b) — `$0` retainer, no calls required.

## What it extracts per domain
- **Company Identity & Pricing URL** — official `companyName` from Schema.org JSON-LD (`Organization` / `LocalBusiness`) and discovered `/pricing` or `/plans` page
- **Prioritized Business Emails** — `founder@`, `ceo@`, `hello@`, `sales@`, `contact@` ranked first; image filenames, Sentry/Wix noise, form `placeholder`s, and `noreply@`/`example@` junk automatically stripped
- **Phones, WhatsApp & Scheduling Links** — `tel:`, JSON-LD `telephone`, international numbers, `wa.me`, `Calendly`, `Cal.com`, `HubSpot Meetings`, `Appointlet`, `SavvyCal`
- **Social Profiles** — `LinkedIn`, `Instagram`, `TikTok`, `YouTube`, `X`, `Facebook`, `GitHub` (from HTML links + JSON-LD `sameAs`)
- **Active Ad Pixels & Analytics (21+)** — `Meta Pixel`, `TikTok Pixel`, `Google Ads`, `GA4`, `GTM`, `Klaviyo`, `LinkedIn Insight`, `Pinterest`, `Snapchat`, `Hotjar`, `Microsoft Clarity`, `HubSpot`, `PostHog`, `Plausible`, `Segment`, `Mixpanel`, `Amplitude`, `FullStory`, `Reddit Pixel`, `X/Twitter Pixel`, `Cloudflare Web Analytics`
- **CMS, Hosting & Tech Stack (22+)** — `Shopify`, `WooCommerce`, `WordPress`, `Webflow`, `Framer`, `Squarespace`, `Wix`, `Next.js`, `Nuxt`, `Ghost`, `Stripe`, `Paddle`, `Lemon Squeezy`, `Cloudflare`, `Vercel`, `Netlify`, `Intercom`, `Crisp`, `Zendesk`, `Smartsupp`, `Drift`, `Triple Whale`

## Quickstart: n8n HTTP Request Node
Call the synchronous run-and-get-dataset endpoint directly from any **n8n** workflow or Clay HTTP column:

```json
POST https://api.apify.com/v2/acts/vimplement~website-contact-pixel-tech-enricher/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN
Content-Type: application/json

{
  "domains": ["https://stripe.com", "https://shopify.com"],
  "maxPagesPerDomain": 2,
  "concurrency": 10
}
```

## Fast 2-hop enrichment & fair Pay-Per-Event pricing
Scans the homepage plus automatically discovered `/contact`, `/about`, or `/imprint` pages with pure async HTTP (no heavy browser or proxy overhead). **Actor start (`apify-actor-start`):** `$0.00005` per run (per GB memory, min 1 event). Unreachable or blocked domains are never charged.

| Apify Plan Tier | Per Enriched Domain (`domain-enriched`) | Per 1,000 Domains | Volume Discount |
| --- | --- | --- | --- |
| **FREE** | `$0.002` | **`$2.00`** | Standard |
| **BRONZE** | `$0.0017` | **`$1.70`** | 15% off |
| **SILVER** | `$0.0014` | **`$1.40`** | 30% off |
| **GOLD / PLATINUM / DIAMOND** | `$0.0012` | **`$1.20`** | **40% off** |

> **Cost example:** Enriching `1,000` domains costs **`$2.00`** on Free (or **`$1.20`** on Gold) + `$0.00005` start — vs `$149–$800/mo` on Clay or `$295+/mo` on BuiltWith.

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **22 Live APIs** in seconds:

- **Official Global MCP Registry (`v1.22.0`):** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, and n8n.
- **22 Free MIT n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **22 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — zero-signup live checkers including our [AI Search (GEO) Checker](https://vimplement-tools.pages.dev/ai-search-checker/) and [Email MX / SPF / DMARC Checker](https://vimplement-tools.pages.dev/email-mx-checker/).
- **Optional Done-For-You 48h Async Pipeline Setup (`$299` flat):** [Request an async Slack / HubSpot / Clay / n8n B2B enrichment pipeline](https://vimplement-tools.pages.dev/dfy-setup/?preset=b2b) — delivered async in 48 hours, fixed price, no calls or retainers.

---

### More Fast Zero-Proxy APIs by Victor (`vimplement` — 22 Live APIs)
- [B2B Email Verifier: MX, SPF, DMARC & Provider Check](https://apify.com/vimplement/b2b-email-mx-smtp-deliverability-verifier) — Verify cold email lists with Google/M365/Proofpoint detection (`$1.50/1k`).
- [Norway Brreg B2B Company & CEO Registry Scraper](https://apify.com/vimplement/norway-brreg-company-lead-registry-scraper) — Official Norwegian companies, new startups & CEO roles (`$2.50/1k`).
- [Website & Docs to LLM Markdown RAG Crawler](https://apify.com/vimplement/website-to-llm-markdown-rag-crawler) — Clean `llms.txt` & sitemap RAG Markdown chunks (`$2/1k`).
- [Shopify Store Product, Price, Discount & Stock Scraper](https://apify.com/vimplement/shopify-store-product-catalog-monitor) — Fast DTC price, discount & stock monitor (`$1/1k`).
- [PDF & Document to Markdown](https://apify.com/vimplement/document-to-markdown) — OCR + clean document conversion.
- [Career Site Job Scraper](https://apify.com/vimplement/career-site-jobs) — Direct ATS career page job extractor.
- [AI Search (GEO) & llms.txt Readiness Auditor](https://apify.com/vimplement/ai-search-geo-llms-txt-readiness-auditor) — Audit `robots.txt` AI bots (`GPTBot`, `ClaudeBot`, `PerplexityBot`), `/llms.txt`, `sitemap.xml`, Schema.org & 0–100 GEO score (`$2/1k`).
- [Podcast Host Email, RSS Feed & Episode Scraper](https://apify.com/vimplement/podcast-rss-host-email-episode-scraper) — Zero-proxy Apple Podcasts & RSS host `<itunes:email>`, active status, sponsors, MP3 & transcripts (`$2/1k`).
- [Browse all 22 Zero-Proxy Apify APIs](https://apify.com/vimplement) — B2B enrichment, ATS jobs, PDF/OCR Markdown, SEC Form 13F/4/D, USASpending, SAM.gov, Federal Register, OpenFDA, EU TED & ClinicalTrials.
