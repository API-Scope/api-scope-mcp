# API Scope MCP Server (`api-scope-mcp`)

<!-- mcp-name: io.github.API-Scope/api-scope-mcp -->

[![api-scope-mcp MCP server](https://glama.ai/mcp/servers/API-Scope/api-scope-mcp/badges/score.svg)](https://glama.ai/mcp/servers/API-Scope/api-scope-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/downloads/)
[![Apify Store](https://img.shields.io/badge/Apify-API%20Scope-00C271.svg)](https://apify.com/api_scope)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-api-scope-api-scope-mcp-e3afee50/badge.svg)](https://www.tensorblock.co/mcp/servers/github-api-scope-api-scope-mcp-e3afee50)


An open-source **Model Context Protocol (MCP)** server (`stdio` + Docker) connecting **Claude Desktop**, **Cursor**, **Windsurf**, and custom AI agents to **5 pre-indexed, zero-proxy live market-intelligence datasets** hosted on [Apify](https://apify.com/api_scope):

- **500,000+ live ATS jobs** across **25,000+ company boards** on 9 US/EU portals (Greenhouse, Ashby, Lever, Workable, Recruitee, Personio, Teamtailor, SmartRecruiters, BambooHR) + `hiring_companies` B2B lead mode.
- **50,000+ active Shopify & WooCommerce stores** with MX-verified emails, social links, tech stack fingerprints, and Google Ads signals.
- **100,000+ indexed domains** (plus live scan fallback) for 55+ tech stack detections, DNS MX email provider classification, and contact/impressum emails.
- **15,000+ Google Ads Transparency creatives** + live advertiser search with `first_shown_ts`, `last_shown_ts`, `days_active`, formats, and target regions.
- **15,000+ Google Trends snapshots** across 40 countries with live breakout refresh — no `pytrends` HTTP 429 rate-limit blocks.

> **Free to start:** Every Apify account gets **$5/month in free platform credits**, and API Scope Actors charge **$0 on empty result sets**. Grab a token from [Apify Console → Integrations](https://console.apify.com/settings/integrations). Note: the server starts and enumerates all 5 tool schemas cleanly even when `APIFY_TOKEN` is unset.

---

## Inspect & Test Online on Glama

You can inspect the full server listing on [Glama (`API-Scope/api-scope-mcp`)](https://glama.ai/mcp/servers/API-Scope/api-scope-mcp), where you can:

- browse the server's 5 tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

---

## Tools

| Tool | Underlying Actor | Key Parameters |
| :--- | :--- | :--- |
| **`search_ats_jobs`** | `api_scope/career-site-ats-jobs-api` | `query`, `mode` (`jobs` \| `hiring_companies`), `countries`, `workplace_type`, `min_salary_usd`, `only_with_salary`, `only_with_email`, `posted_within_days`, `limit` |
| **`search_ecommerce_stores`** | `api_scope/shopify-woocommerce-stores-leads` | `platform` (`all` \| `shopify` \| `woocommerce`), `category_query`, `countries`, `only_with_email`, `only_running_google_ads`, `required_tech`, `exclude_tech`, `limit` |
| **`detect_tech_and_contacts`** | `api_scope/contact-details-tech-stack-scraper` | `domains` (required list), `fetch_contact_page`, `force_live` |
| **`search_google_ads_creatives`** | `api_scope/google-ads-transparency-scraper-api` | `domains`, `country` (`US`, `GB`, `DE`, ...), `ad_format` (`ALL` \| `IMAGE` \| `VIDEO` \| `TEXT`), `mode` (`live_search` \| `indexed_advertisers` \| `indexed_creatives`), `max_results` |
| **`get_google_trends_breakouts`** | `api_scope/google-trends-fast-breakouts-api` | `geos` (e.g. `["US", "GB"]`), `keyword`, `mode` (`trending_now` \| `historical_search` \| `live_geo_refresh`), `min_traffic`, `since_hours`, `limit` |

---

## Quickstart

### 1. Local Python Install (`stdio`)

```bash
pip install git+https://github.com/API-Scope/api-scope-mcp.git
export APIFY_TOKEN="apify_api_your_token_here"
api-scope-mcp
```

### 2. Claude Desktop / Cursor / Windsurf Config

Add to `claude_desktop_config.json` or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "api-scope": {
      "command": "api-scope-mcp",
      "env": {
        "APIFY_TOKEN": "apify_api_your_token_here"
      }
    }
  }
}
```

### 3. Docker

```bash
docker build -t api-scope-mcp https://github.com/API-Scope/api-scope-mcp.git
docker run -i --rm -e APIFY_TOKEN="apify_api_your_token_here" api-scope-mcp
```

### 4. Hosted Remote MCP (Zero Local Install via Apify)

```json
{
  "mcpServers": {
    "api-scope-remote": {
      "command": "npx",
      "args": [
        "-y",
        "@apify/actors-mcp-server",
        "--actors",
        "api_scope/career-site-ats-jobs-api,api_scope/shopify-woocommerce-stores-leads,api_scope/contact-details-tech-stack-scraper,api_scope/google-ads-transparency-scraper-api,api_scope/google-trends-fast-breakouts-api"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_your_token_here"
      }
    }
  }
}
```

---

## License

MIT — see [LICENSE](LICENSE). Built by [API Scope](https://github.com/API-Scope).
