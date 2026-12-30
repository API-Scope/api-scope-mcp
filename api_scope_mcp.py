#!/usr/bin/env python3
"""API Scope Model Context Protocol (MCP) server.

Exposes 5 read-only tools wrapping API Scope's pre-indexed Apify Actors:
- search_ats_jobs
- search_ecommerce_stores
- detect_tech_and_contacts
- search_google_ads_creatives
- get_google_trends_breakouts

Requires APIFY_TOKEN only at tool execution time (never at startup or tools/list),
so MCP scanners and inspectors can enumerate schemas without credentials.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ModuleNotFoundError:
    from mcp.server.fastmcp import FastMCP

APIFY_API_BASE = "https://api.apify.com/v2/acts"
REQUEST_TIMEOUT_S = 90

ACTORS = {
    "jobs": "api_scope~career-site-ats-jobs-api",
    "stores": "api_scope~shopify-woocommerce-stores-leads",
    "contacts": "api_scope~contact-details-tech-stack-scraper",
    "ads": "api_scope~google-ads-transparency-scraper-api",
    "trends": "api_scope~google-trends-fast-breakouts-api",
}

mcp = FastMCP("api-scope-mcp")


def _call_actor(actor_id: str, payload: dict[str, Any]) -> str:
    """Run an API Scope Apify Actor synchronously and return JSON dataset items."""
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        return json.dumps(
            {
                "error": "APIFY_TOKEN environment variable is not set.",
                "help": "Create a free Apify token ($5/mo free credits, $0 charged on empty runs) at https://console.apify.com/settings/integrations and pass it via APIFY_TOKEN.",
                "actor": actor_id.replace("~", "/"),
            },
            indent=2,
        )

    clean_payload = {k: v for k, v in payload.items() if v is not None and v != "" and v != []}
    query = urllib.parse.urlencode({"token": token, "format": "json"})
    url = f"{APIFY_API_BASE}/{actor_id}/run-sync-get-dataset-items?{query}"
    body = json.dumps(clean_payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "api-scope-mcp/1.0.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        items = json.loads(raw) if raw.strip() else []
        return json.dumps(
            {"actor": actor_id.replace("~", "/"), "count": len(items), "items": items},
            indent=2,
        )
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        return json.dumps(
            {"error": f"Apify API returned HTTP {exc.code}", "detail": detail, "actor": actor_id.replace("~", "/")},
            indent=2,
        )
    except Exception as exc:
        return json.dumps(
            {"error": str(exc), "actor": actor_id.replace("~", "/")},
            indent=2,
        )


@mcp.tool()
def search_ats_jobs(
    query: str = "",
    mode: str = "jobs",
    countries: list[str] | None = None,
    workplace_type: str = "",
    min_salary_usd: int = 0,
    only_with_salary: bool = False,
    only_with_email: bool = False,
    posted_within_days: int = 0,
    limit: int = 25,
) -> str:
    """Search 500,000+ live pre-indexed jobs across 25,000+ boards on 9 US/EU ATS portals (Greenhouse, Ashby, Lever, Workable, Recruitee, Personio, Teamtailor, SmartRecruiters, BambooHR), or set mode='hiring_companies' for enriched B2B hiring leads with MX-verified emails."""
    return _call_actor(
        ACTORS["jobs"],
        {
            "mode": mode,
            "query": query or None,
            "countries": countries or None,
            "workplace_type": workplace_type if workplace_type in ("remote", "hybrid", "onsite") else "",
            "min_salary_usd": max(0, int(min_salary_usd)),
            "only_with_salary": bool(only_with_salary),
            "only_with_email": bool(only_with_email),
            "posted_within_days": max(0, int(posted_within_days)),
            "limit": max(1, min(1000, int(limit))),
        },
    )


@mcp.tool()
def search_ecommerce_stores(
    platform: str = "all",
    category_query: str = "",
    countries: list[str] | None = None,
    only_with_email: bool = False,
    only_running_google_ads: bool = False,
    required_tech: list[str] | None = None,
    exclude_tech: list[str] | None = None,
    limit: int = 25,
) -> str:
    """Filter 50,000+ active Shopify and WooCommerce store leads by platform ('all', 'shopify', 'woocommerce'), category keywords, countries, verified emails, Google Ads activity, and required/excluded tech stack technologies."""
    return _call_actor(
        ACTORS["stores"],
        {
            "platform": platform if platform in ("all", "shopify", "woocommerce") else "all",
            "category_query": category_query or None,
            "countries": countries or None,
            "only_with_email": bool(only_with_email),
            "only_running_google_ads": bool(only_running_google_ads),
            "required_tech": required_tech or None,
            "exclude_tech": exclude_tech or None,
            "limit": max(1, min(1000, int(limit))),
        },
    )


@mcp.tool()
def detect_tech_and_contacts(
    domains: list[str],
    fetch_contact_page: bool = True,
    force_live: bool = False,
) -> str:
    """Detect 55+ website technologies (BuiltWith/Wappalyzer alternative), DNS MX email provider classification, phones, socials, and contact/impressum emails across 100,000+ indexed domains with live-scan fallback."""
    return _call_actor(
        ACTORS["contacts"],
        {
            "domains": domains,
            "fetch_contact_page": bool(fetch_contact_page),
            "force_live": bool(force_live),
        },
    )


@mcp.tool()
def search_google_ads_creatives(
    domains: list[str] | None = None,
    country: str = "US",
    ad_format: str = "ALL",
    mode: str = "live_search",
    max_results: int = 25,
) -> str:
    """Retrieve Google Ads Transparency Center creatives and advertiser records (15,000+ indexed creatives plus live domain search) with separate first_shown_ts/last_shown_ts/days_active windows, ad formats, previews, and target regions."""
    return _call_actor(
        ACTORS["ads"],
        {
            "domains": domains or (["nike.com"] if mode == "live_search" else None),
            "country": country,
            "ad_format": ad_format if ad_format in ("ALL", "IMAGE", "VIDEO", "TEXT") else "ALL",
            "mode": mode if mode in ("live_search", "indexed_advertisers", "indexed_creatives") else "live_search",
            "max_results": max(1, min(500, int(max_results))),
        },
    )


@mcp.tool()
def get_google_trends_breakouts(
    geos: list[str] | None = None,
    keyword: str = "",
    mode: str = "trending_now",
    min_traffic: int = 0,
    since_hours: int = 168,
    limit: int = 25,
) -> str:
    """Query 40-country Google Trends breakouts, search volume tiers, and related news headlines (15,000+ archived snapshots plus live refresh) without pytrends HTTP 429 rate-limit blocks."""
    return _call_actor(
        ACTORS["trends"],
        {
            "geos": geos or ["US", "GB"],
            "keyword": keyword or None,
            "mode": mode if mode in ("trending_now", "historical_search", "live_geo_refresh") else "trending_now",
            "min_traffic": max(0, int(min_traffic)),
            "since_hours": max(1, int(since_hours)),
            "limit": max(1, min(1000, int(limit))),
        },
    )


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
