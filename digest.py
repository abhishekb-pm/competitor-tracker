"""
Generates a weekly competitive intelligence digest using Claude.
Reads all stored data and observations, synthesizes into a structured brief.
"""
import os
import json
import datetime
import anthropic
from config import COMPETITORS, HOME_COMPANY

DATA_DIR = "data"
DIGEST_DIR = "digests"
os.makedirs(DIGEST_DIR, exist_ok=True)


def load_json(path: str):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []


def get_recent_news(name: str, days: int = 7) -> list:
    articles = load_json(os.path.join(DATA_DIR, f"{name.lower()}_news.json"))
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=days)
    recent = []
    for a in articles:
        try:
            pub = datetime.datetime.fromisoformat(a["published_at"].replace("Z", "+00:00").replace("+00:00", ""))
            if pub >= cutoff:
                recent.append(a)
        except Exception:
            continue
    return recent


def get_latest_rating(name: str) -> dict:
    history = load_json(os.path.join(DATA_DIR, f"{name.lower()}_ratings.json"))
    return history[-1] if history else {}


def get_recent_observations(days: int = 7) -> list:
    obs = load_json(os.path.join(DATA_DIR, "observations.json"))
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=days)
    recent = []
    for o in obs:
        try:
            logged = datetime.datetime.fromisoformat(o["logged_at"])
            if logged >= cutoff:
                recent.append(o)
        except Exception:
            continue
    return recent


def build_context() -> str:
    lines = []

    lines.append("## App Store Ratings (latest)")
    for name in COMPETITORS:
        r = get_latest_rating(name)
        if r.get("rating"):
            lines.append(f"- {name}: {r['rating']}★ ({r.get('rating_count', 'N/A')} ratings), v{r.get('version', 'N/A')}")
            if r.get("release_notes"):
                notes = r["release_notes"][:300].replace("\n", " ")
                lines.append(f"  Release notes: {notes}")

    lines.append("\n## Recent News (last 7 days)")
    for name in COMPETITORS:
        articles = get_recent_news(name)
        if articles:
            lines.append(f"\n### {name}")
            for a in articles[:3]:
                lines.append(f"- [{a['title']}] ({a['source']}, {a['published_at'][:10]})")
                if a.get("description"):
                    lines.append(f"  {a['description'][:200]}")

    lines.append("\n## Manual Observations (last 7 days)")
    obs = get_recent_observations()
    if obs:
        for o in obs:
            lines.append(f"\n### {o['competitor']} — {o['category']}: {o['title']}")
            lines.append(f"Details: {o['details']}")
            lines.append(f"So what: {o['so_what']}")
            lines.append(f"Source: {o['source']}")
    else:
        lines.append("No manual observations logged this week.")

    return "\n".join(lines)


def generate_digest() -> str:
    context = build_context()

    client = anthropic.Anthropic()
    prompt = f"""You are a competitive intelligence analyst for a senior Product Manager at {HOME_COMPANY}, a food delivery platform operating in Southeast Asia.

Below is this week's competitive data across {HOME_COMPANY}'s main rivals: {', '.join(c for c in COMPETITORS if c != HOME_COMPANY)}.

{context}

Write a structured weekly competitive digest with these sections:

1. **This Week's Highlights** — 3-5 bullet points on the most important things that happened across competitors
2. **By Competitor** — for each competitor, 2-3 sentences on what's notable this week (skip if nothing material)
3. **Trends to Watch** — 2-3 longer-term patterns emerging across the competitive landscape
4. **Questions for the Team** — 2-3 product questions this week's intelligence raises that {HOME_COMPANY}'s PM team should discuss

Be specific and opinionated. Skip generic filler. If there's nothing material for a competitor this week, say so briefly and move on."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def run():
    print("Generating weekly digest...\n")
    digest = generate_digest()

    date_str = datetime.datetime.utcnow().strftime("%Y-%m-%d")
    path = os.path.join(DIGEST_DIR, f"digest_{date_str}.md")
    with open(path, "w") as f:
        f.write(f"# Weekly Competitive Digest — {date_str}\n\n")
        f.write(digest)

    print(digest)
    print(f"\n\nSaved to {path}")


if __name__ == "__main__":
    run()
