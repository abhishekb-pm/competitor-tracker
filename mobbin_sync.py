"""
Searches Mobbin for predefined flows per competitor and saves screen metadata locally.
Run weekly to maintain a visual reference library.

Note: This script is designed to be called by Claude Code (which has Mobbin MCP access).
It saves screen metadata to data/mobbin_screens.json for the dashboard to display.
Run via: python3 mobbin_sync.py --competitor Foodpanda --flow home
Or ask Claude to run a full sync across all competitors.
"""
import os
import json
import datetime
import argparse

DATA_DIR = "data/mobbin"
os.makedirs(DATA_DIR, exist_ok=True)

FLOWS = {
    "home": "home screen restaurant listing feed",
    "checkout": "checkout order summary payment screen",
    "promotions": "promotions vouchers discounts screen",
    "onboarding": "onboarding signup welcome screen",
    "order_tracking": "order tracking live delivery status screen",
    "search": "search restaurants cuisine filter screen",
}

COMPETITORS = ["Grab", "Foodpanda", "Lineman", "ShopeeFood", "Gojek"]


def save_screens(competitor: str, flow: str, screens: list):
    """Save screen metadata returned from Mobbin MCP search."""
    path = os.path.join(DATA_DIR, f"{competitor.lower()}_{flow}.json")
    existing = []
    if os.path.exists(path):
        with open(path) as f:
            existing = json.load(f)

    existing_ids = {s["id"] for s in existing}
    new_screens = [s for s in screens if s["id"] not in existing_ids]

    entry = {
        "competitor": competitor,
        "flow": flow,
        "synced_at": datetime.datetime.utcnow().isoformat(),
        "screens": screens,
    }

    with open(path, "w") as f:
        json.dump(entry, f, indent=2)

    return len(new_screens)


def load_screens(competitor: str, flow: str) -> dict:
    path = os.path.join(DATA_DIR, f"{competitor.lower()}_{flow}.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}


def list_available() -> list:
    """Return list of all saved competitor/flow combinations."""
    results = []
    for fname in os.listdir(DATA_DIR):
        if fname.endswith(".json"):
            path = os.path.join(DATA_DIR, fname)
            with open(path) as f:
                data = json.load(f)
            results.append({
                "competitor": data.get("competitor"),
                "flow": data.get("flow"),
                "screen_count": len(data.get("screens", [])),
                "synced_at": data.get("synced_at"),
            })
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="List saved screens")
    args = parser.parse_args()

    if args.list:
        available = list_available()
        if available:
            print(f"\nSaved Mobbin screens:\n")
            for a in available:
                print(f"  {a['competitor']} / {a['flow']} — {a['screen_count']} screens (synced {a['synced_at'][:10]})")
        else:
            print("No screens saved yet. Ask Claude to run a Mobbin sync.")
    else:
        print("This script stores Mobbin screen data.")
        print("To sync screens, ask Claude: 'sync Mobbin screens for all competitors'")
        print("To list saved screens: python3 mobbin_sync.py --list")
