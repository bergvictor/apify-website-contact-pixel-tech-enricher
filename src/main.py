"""Apify Actor entry point with Pay-Per-Event charging."""
from __future__ import annotations

import asyncio
import httpx
from apify import Actor

from .enricher import enrich_domain

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        domains = [str(d).strip() for d in (inp.get("domains") or []) if str(d).strip()]
        max_pages = max(1, min(6, int(inp.get("maxPagesPerDomain", 3))))
        concurrency = max(1, min(25, int(inp.get("concurrency", 10))))
        timeout_s = max(4, min(30, int(inp.get("timeoutSeconds", 12))))

        if not domains:
            Actor.log.warning("No domains provided in input.")
            return

        sem = asyncio.Semaphore(concurrency)
        limits = httpx.Limits(max_connections=concurrency * 2, max_keepalive_connections=concurrency)
        stats = {"total": len(domains), "ok": 0, "failed": 0}
        async with httpx.AsyncClient(headers=HEADERS, timeout=timeout_s, limits=limits) as client:
            async def _run_one(dom: str) -> None:
                async with sem:
                    row = await enrich_domain(dom, client, max_pages=max_pages)
                    await Actor.push_data(row)
                    if row.get("ok"):
                        stats["ok"] += 1
                        try:
                            await Actor.charge(event_name="domain-enriched", count=1)
                        except Exception:
                            pass
                    else:
                        stats["failed"] += 1

            await asyncio.gather(*(_run_one(d) for d in domains))
        await Actor.set_value("OUTPUT", stats)
