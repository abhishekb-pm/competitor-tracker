"""
Fetches automated signals: app store ratings and news mentions.
Run this weekly (or on demand) to update the data store.
"""
import os
import json
import datetime
import requests
from config import COMPETITORS

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)


def fetch_ios_rating(app_id: str, name: str, country: str = "sg") -> dict:
    url = f"https://itunes.apple.com/lookup?id={app_id}&country={country}"
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        result = r.json().get("results", [{}])[0]
        return {
            "rating": result.get("averageUserRating"),
            "rating_count": result.get("userRatingCount"),
            "version": result.get("version"),
            "release_notes": result.get("releaseNotes", ""),
            "fetched_at": datetime.datetime.utcnow().isoformat(),
        }
    except Exception as e:
        return {"error": str(e), "fetched_at": datetime.datetime.utcnow().isoformat()}


def fetch_news(query: str, name: str) -> list:
    api_key = os.environ.get("NEWSAPI_KEY")
    if not api_key:
        print(f"  [!] NEWSAPI_KEY not set — skipping news for {name}")
        return []
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 5,
        "apiKey": api_key,
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        articles = r.json().get("articles", [])
        return [
            {
                "title": a["title"],
                "url": a["url"],
                "published_at": a["publishedAt"],
                "source": a["source"]["name"],
                "description": a.get("description", ""),
            }
            for a in articles
        ]
    except Exception as e:
        print(f"  [!] News fetch failed for {name}: {e}")
        return []


def load_history(name: str) -> list:
    path = os.path.join(DATA_DIR, f"{name.lower()}_ratings.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []


def save_history(name: str, history: list):
    path = os.path.join(DATA_DIR, f"{name.lower()}_ratings.json")
    with open(path, "w") as f:
        json.dump(history, f, indent=2)


def save_news(name: str, articles: list):
    path = os.path.join(DATA_DIR, f"{name.lower()}_news.json")
    existing = []
    if os.path.exists(path):
        with open(path) as f:
            existing = json.load(f)
    existing_urls = {a["url"] for a in existing}
    new_articles = [a for a in articles if a["url"] not in existing_urls]
    with open(path, "w") as f:
        json.dump(new_articles + existing, f, indent=2)
    return len(new_articles)


def run():
    print(f"Fetching competitor signals — {datetime.datetime.utcnow().isoformat()}\n")
    for name, cfg in COMPETITORS.items():
        print(f"  {name}")

        rating_data = fetch_ios_rating(cfg["ios_app_id"], name, cfg.get("ios_country", "sg"))
        history = load_history(name)
        history.append(rating_data)
        save_history(name, history)
        if "rating" in rating_data:
            print(f"    ★ {rating_data['rating']} ({rating_data['rating_count']:,} ratings) — v{rating_data['version']}")

        articles = fetch_news(cfg["news_query"], name)
        new_count = save_news(name, articles)
        print(f"    📰 {new_count} new articles saved")

    print("\nDone.")


if __name__ == "__main__":
    run()
