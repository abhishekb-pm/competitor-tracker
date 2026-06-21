# SEA Food Delivery Competitor Tracker

A competitive intelligence tool for tracking Grab, Foodpanda, Lineman, ShopeeFood, and Gojek — combining automated signals (app store ratings, news) with structured manual observations, synthesized weekly by Claude into a digest.

## Why this exists

Competitive awareness is a core PM discipline, but it's easy to let it become ad hoc — a Slack message here, a screenshot saved there. This tool makes it systematic: one place for all competitive signals, a consistent format for logging observations, and a weekly AI-generated brief that surfaces what actually matters.

## What it tracks

- **App Store ratings** — iOS rating, review count, version, and release notes for each competitor (via Apple's public API)
- **News mentions** — recent articles per competitor (via NewsAPI)
- **Manual observations** — structured logs for features spotted, UI changes, pricing moves, strategic announcements
- **Weekly digest** — Claude reads all signals and generates an opinionated competitive brief

## Setup

```bash
pip install -r requirements.txt

# Required
export ANTHROPIC_API_KEY=your_key_here

# Optional — enables news tracking
export NEWSAPI_KEY=your_key_here   # free tier at newsapi.org
```

Get a free NewsAPI key at [newsapi.org](https://newsapi.org) — 100 requests/day on the free tier is plenty for weekly runs.

## Usage

**Fetch latest ratings + news:**
```bash
python3 tracker.py
```

**Log a manual observation (feature spotted, strategic move, etc.):**
```bash
python3 log_observation.py
```

**Generate weekly digest:**
```bash
python3 digest.py
```

**Launch dashboard:**
```bash
streamlit run dashboard.py
```

## Workflow

The intended rhythm is:
1. Run `tracker.py` weekly (or set up a cron job)
2. Log observations as you spot things throughout the week using `log_observation.py`
3. Run `digest.py` Friday afternoon for a weekly brief
4. Use the dashboard to browse history, filter by competitor, and review past digests

## Competitors tracked

| Competitor | Market |
|---|---|
| Grab | SEA-wide |
| Foodpanda | SEA-wide |
| Lineman | Thailand |
| ShopeeFood | SEA-wide |
| Gojek | Indonesia, Singapore |

Add or swap competitors in `config.py`.
