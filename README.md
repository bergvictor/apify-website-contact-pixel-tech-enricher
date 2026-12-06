# Website Contact, Ad Pixel & Tech Stack Enricher (Fast B2B / n8n / MCP)

Zero-proxy, sub-2-second B2B website enrichment built for **n8n**, **Make**, **Clay**, sales agencies, and **Model Context Protocol (MCP)** AI agents.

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
