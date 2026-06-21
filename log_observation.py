"""
Log a manual competitive observation — feature spotted, strategic move, UI change, etc.
Usage: python3 log_observation.py
"""
import os
import json
import datetime
from config import COMPETITORS

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
OBS_FILE = os.path.join(DATA_DIR, "observations.json")

CATEGORIES = [
    "New Feature",
    "UI/UX Change",
    "Pricing / Promotions",
    "Partnership / Integration",
    "Strategic Move",
    "Performance / Outage",
    "Other",
]


def load_observations() -> list:
    if os.path.exists(OBS_FILE):
        with open(OBS_FILE) as f:
            return json.load(f)
    return []


def save_observations(obs: list):
    with open(OBS_FILE, "w") as f:
        json.dump(obs, f, indent=2)


def prompt_choice(prompt: str, options: list) -> str:
    print(f"\n{prompt}")
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}")
    while True:
        try:
            choice = int(input("Enter number: "))
            if 1 <= choice <= len(options):
                return options[choice - 1]
        except ValueError:
            pass
        print("Invalid choice, try again.")


def run():
    print("=== Log Competitive Observation ===\n")

    competitor = prompt_choice("Which competitor?", list(COMPETITORS.keys()))
    category = prompt_choice("Category?", CATEGORIES)

    print("\nTitle (one line summary):")
    title = input("> ").strip()

    print("\nDetails (what did you observe? be specific):")
    details = input("> ").strip()

    print("\nSo what? (your take on what this means / why it matters):")
    so_what = input("> ").strip()

    print("\nSource (e.g. app store, LinkedIn, TechCrunch, personal observation):")
    source = input("> ").strip()

    obs = {
        "id": datetime.datetime.utcnow().strftime("%Y%m%d%H%M%S"),
        "competitor": competitor,
        "category": category,
        "title": title,
        "details": details,
        "so_what": so_what,
        "source": source,
        "logged_at": datetime.datetime.utcnow().isoformat(),
    }

    observations = load_observations()
    observations.insert(0, obs)
    save_observations(observations)

    print(f"\n✓ Observation logged for {competitor}: {title}")


if __name__ == "__main__":
    run()
