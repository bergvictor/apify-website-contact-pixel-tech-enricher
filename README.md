# Website Contact, Ad Pixel & Tech Stack Enricher (Fast B2B / n8n / MCP)

Zero-proxy, sub-2-second B2B website enrichment built for **n8n**, **Make**, **Clay**, sales agencies, and **Model Context Protocol (MCP)** AI agents.

> **Try our [14 Free Live Browser Tools](https://vimplement-tools.pages.dev) (zero signup):** instant email MX, AI Search GEO, Shopify, Brreg, podcast, SEC Form D, SAM.gov, EU TED & USASpending lookups before automating bulk enrichment here.

## What it extracts per domain
- **Company Identity & Pricing URL** — official `companyName` from Schema.org JSON-LD (`Organization` / `LocalBusiness`) and discovered `/pricing` or `/plans` page
- **Prioritized Business Emails** — `founder@`, `ceo@`, `hello@`, `sales@`, `contact@` ranked first; image filenames, Sentry/Wix noise, form `placeholder`s, and `noreply@`/`example@` junk automatically stripped
- **Phones, WhatsApp & Booking Links** — `tel:`, JSON-LD `telephone`, international numbers, `wa.me`, `Calendly`, `Cal.com`, `HubSpot Meetings`, `Appointlet`, `SavvyCal`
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

## Quickstart: AI Agents (Apify MCP Server)
Connect this Actor as a live B2B enrichment tool in Claude Desktop, Cursor, or any MCP client using the hosted Apify MCP Server:
- Server URL: `https://mcp.apify.com/?actors=vimplement/website-contact-pixel-tech-enricher`
- Ask your agent: *"Enrich these 20 prospects, filter for Shopify brands running Meta Pixel + Klaviyo, and list their founder/sales emails and Calendly links."*

## Fast 2-hop enrichment & fair Pay-Per-Event pricing
Scans the homepage plus automatically discovered `/contact`, `/about`, or `/imprint` pages with pure async HTTP (no heavy browser or proxy overhead). Pay-Per-Event pricing: **`$0.005` per enriched domain** (unreachable or blocked domains are never charged).

## More Fast Zero-Proxy Actors by vimplement
- [B2B Email Verifier: MX, SPF, DMARC & Provider Check](https://apify.com/vimplement/b2b-email-mx-smtp-deliverability-verifier) — Verify cold email lists with Google/M365/Proofpoint detection (`$3/1k`).
- [Norway Brreg B2B Company & CEO Registry Scraper](https://apify.com/vimplement/norway-brreg-company-lead-registry-scraper) — Official Norwegian companies, new startups & CEO roles (`$5/1k`).
- [Website & Docs to LLM Markdown RAG Crawler](https://apify.com/vimplement/website-to-llm-markdown-rag-crawler) — Clean `llms.txt` & sitemap RAG Markdown chunks (`$2/1k`).
- [Shopify Store Product, Price, Discount & Stock Scraper](https://apify.com/vimplement/shopify-store-product-catalog-monitor) — Fast DTC price, discount & stock monitor (`$1/1k`).
- [PDF & Document to Markdown](https://apify.com/vimplement/document-to-markdown) — OCR + clean document conversion.
- [Career Site Job Scraper](https://apify.com/vimplement/career-site-jobs) — Direct ATS career page job extractor.
- [AI Search (GEO) & llms.txt Readiness Auditor](https://apify.com/vimplement/ai-search-geo-llms-txt-readiness-auditor) — Audit `robots.txt` AI bots (`GPTBot`, `ClaudeBot`, `PerplexityBot`), `/llms.txt`, `sitemap.xml`, Schema.org & 0–100 GEO score (`$5/1k`).
- [Podcast Host Email, RSS Feed & Episode Scraper](https://apify.com/vimplement/podcast-rss-host-email-episode-scraper) — Zero-proxy Apple Podcasts & RSS host `<itunes:email>`, active status, sponsors, MP3 & transcripts (`$5/1k`).
- [15 Free n8n Workflows & MCP Configs](https://github.com/bergvictor/vimplement-mcp-toolkit) — Ready-to-import n8n workflows & Claude/Cursor MCP configs for all [16+ Zero-Proxy Apify APIs](https://apify.com/vimplement).
- [14 Free Live Browser Tools](https://vimplement-tools.pages.dev) — Zero-signup live checkers for email MX, AI Search GEO, Shopify, Brreg, podcasts, SEC Form D, SAM.gov, EU TED, USASpending, ClinicalTrials & OpenFDA.

> **Need a custom Slack/HubSpot/Clay daily alert pipeline?** Book a $299 flat 48h setup: https://www.vimplement.com/en/book?need=weekly-workflow&service=aiAutomation
