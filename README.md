# Sky Route Instagram Data Analytics (Python + MCP)

[![Remote MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-38bdf8)](https://skyrouteapi.com/mcp)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-10b981)](./requirements.txt)
[![Zero-Charge Guarantee](https://img.shields.io/badge/Billing-HTTP%20200%20Only-6366f1)](https://skyrouteapi.com)

Open-source analytics toolkit for **Instagram Data Analysts** and **Social Media Analysts**. Compute Engagement Rate %, Reels vs. Feed performance, competitor benchmarks, and hashtag rankings using **[Sky Route API](https://skyrouteapi.com)** (Direct or **[RapidAPI Hub](https://rapidapi.com/SkyRouteAPI/api/instagram-scraper-data-api-no-login-mcp-ai-ready)**) or **Remote MCP**—**without Meta OAuth, Instagram logins, cookies, or proxies**.

---

## Real-World Benchmark Output (`@nike` vs `@adidas` vs `@puma`)

Generated live by running `python examples/competitor_benchmark.py nike adidas puma`:

| Handle | Followers | Total Posts | Avg Likes | Avg Comments | Avg ER% | Avg Reel Plays |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `@nike` | 289,483,203 | 1,684 | 365,922 | 1,316 | 0.127% | 6,347,521 |
| `@adidas` | 29,762,608 | 1,780 | 29,991 | 406 | 0.102% | 1,501,241 |
| `@puma` | 12,919,641 | 3,416 | 197,074 | 1,728 | **1.539%** | **20,277,932** |

> **Analyst Insight:** Despite having 22× fewer followers than `@nike`, `@puma` achieved **12× higher Engagement Rate (1.539% vs. 0.127%)** and **3.2× more average Reel plays (20.28M vs. 6.35M)**.

---

## Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/makashtekar/skyroute-instagram-analytics.git
cd skyroute-instagram-analytics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Your API Key
Copy `.env.example` to `.env` and set either:
- `SKYROUTE_API_KEY` from [skyrouteapi.com/register](https://skyrouteapi.com/register) (**200 free HTTP 200 calls**, Zero-Charge on failed requests), **or**
- `RAPIDAPI_KEY` from [RapidAPI Hub](https://rapidapi.com/SkyRouteAPI/api/instagram-scraper-data-api-no-login-mcp-ai-ready).

```bash
cp .env.example .env
```

### 3. Run Analytics Scripts
```bash
# Single-profile engagement & format audit -> out/nike_posts.csv & out/nike_summary.md
python examples/profile_engagement_audit.py nike --pages 2

# Multi-brand competitor benchmark -> out/competitor_benchmark.csv & out/competitor_benchmark.md
python examples/competitor_benchmark.py nike adidas puma

# Hashtag performance ranking -> out/hashtag_running.csv
python examples/hashtag_performance_audit.py running
```

---

## Or Use Remote MCP (No Code Required)
Connect **Claude Desktop**, **Cursor**, **Windsurf**, or **ChatGPT** to `https://api.skyrouteapi.com/mcp` and paste any prompt from [`mcp/analyst_prompts.md`](./mcp/analyst_prompts.md).

Full documentation: [https://skyrouteapi.com/solutions/instagram-data-analytics-api](https://skyrouteapi.com/solutions/instagram-data-analytics-api)
