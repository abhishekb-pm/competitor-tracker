"""
Streamlit dashboard for competitive intelligence.
Run with: streamlit run dashboard.py
"""
import os
import json
import datetime
import streamlit as st
import pandas as pd
from config import COMPETITORS, HOME_COMPANY

DATA_DIR = "data"
DIGEST_DIR = "digests"

st.set_page_config(page_title="Competitive Intelligence", page_icon="🔍", layout="wide")


def load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []


def get_rating_history(name):
    history = load_json(os.path.join(DATA_DIR, f"{name.lower()}_ratings.json"))
    rows = []
    for h in history:
        if h.get("rating"):
            rows.append({"date": h["fetched_at"][:10], "rating": h["rating"], "competitor": name})
    return rows


def get_all_news(days=30):
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=days)
    all_articles = []
    for name in COMPETITORS:
        articles = load_json(os.path.join(DATA_DIR, f"{name.lower()}_news.json"))
        for a in articles:
            try:
                pub = datetime.datetime.fromisoformat(a["published_at"].replace("Z", "").replace("+00:00", ""))
                if pub >= cutoff:
                    all_articles.append({**a, "competitor": name})
            except Exception:
                continue
    return sorted(all_articles, key=lambda x: x["published_at"], reverse=True)


def get_observations():
    return load_json(os.path.join(DATA_DIR, "observations.json"))


def get_latest_digest():
    if not os.path.exists(DIGEST_DIR):
        return None, None
    files = sorted([f for f in os.listdir(DIGEST_DIR) if f.endswith(".md")], reverse=True)
    if not files:
        return None, None
    path = os.path.join(DIGEST_DIR, files[0])
    with open(path) as f:
        return files[0], f.read()


# ── Header ──────────────────────────────────────────────────────────────────
st.title("🔍 Competitive Intelligence Dashboard")
st.caption(f"Tracking: {', '.join(c for c in COMPETITORS if c != HOME_COMPANY)} — vs {HOME_COMPANY}")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Ratings", "📰 News", "🗒️ Observations", "📱 Screens", "📋 Weekly Digest"])

# ── Tab 1: Ratings ───────────────────────────────────────────────────────────
with tab1:
    st.subheader("App Store Ratings Over Time")

    all_ratings = []
    for name in COMPETITORS:
        all_ratings.extend(get_rating_history(name))

    if all_ratings:
        df = pd.DataFrame(all_ratings)
        df["date"] = pd.to_datetime(df["date"])

        # Latest ratings cards
        cols = st.columns(len(COMPETITORS))
        for i, name in enumerate(COMPETITORS):
            history = load_json(os.path.join(DATA_DIR, f"{name.lower()}_ratings.json"))
            latest = next((h for h in reversed(history) if h.get("rating")), None)
            with cols[i]:
                if latest:
                    color = COMPETITORS[name]["color"]
                    st.metric(
                        label=name,
                        value=f"★ {latest['rating']}",
                        delta=f"{latest['rating_count']:,} ratings"
                    )
                    if latest.get("version"):
                        st.caption(f"v{latest['version']}")
                else:
                    st.metric(label=name, value="No data")

        st.divider()

        # Rating trend chart
        pivot = df.pivot_table(index="date", columns="competitor", values="rating")
        if not pivot.empty:
            st.line_chart(pivot)

    else:
        st.info("No rating data yet. Run `python3 tracker.py` to fetch data.")

# ── Tab 2: News ──────────────────────────────────────────────────────────────
with tab2:
    st.subheader("Recent News")

    days_filter = st.slider("Show news from last N days", 7, 90, 30)
    competitor_filter = st.multiselect("Filter by competitor", list(COMPETITORS.keys()), default=list(COMPETITORS.keys()))

    articles = [a for a in get_all_news(days=days_filter) if a["competitor"] in competitor_filter]

    if articles:
        for a in articles:
            color = COMPETITORS[a["competitor"]]["color"]
            with st.container():
                col1, col2 = st.columns([1, 8])
                with col1:
                    st.markdown(f"**{a['competitor']}**")
                with col2:
                    st.markdown(f"[{a['title']}]({a['url']})")
                    st.caption(f"{a['source']} · {a['published_at'][:10]}")
                    if a.get("description"):
                        st.write(a["description"])
                st.divider()
    else:
        st.info("No news yet. Set NEWSAPI_KEY and run `python3 tracker.py` to fetch news.")

# ── Tab 3: Observations ──────────────────────────────────────────────────────
with tab3:
    st.subheader("Manual Observations")
    st.caption("Log observations with `python3 log_observation.py`")

    observations = get_observations()
    competitor_filter2 = st.multiselect(
        "Filter by competitor",
        list(COMPETITORS.keys()),
        default=list(COMPETITORS.keys()),
        key="obs_filter"
    )
    category_filter = st.multiselect(
        "Filter by category",
        ["New Feature", "UI/UX Change", "Pricing / Promotions", "Partnership / Integration", "Strategic Move", "Performance / Outage", "Other"],
        default=[]
    )

    filtered_obs = [
        o for o in observations
        if o["competitor"] in competitor_filter2
        and (not category_filter or o["category"] in category_filter)
    ]

    if filtered_obs:
        for o in filtered_obs:
            with st.expander(f"**{o['competitor']}** · {o['category']} · {o['title']} · {o['logged_at'][:10]}"):
                st.write(f"**What:** {o['details']}")
                st.write(f"**So what:** {o['so_what']}")
                st.caption(f"Source: {o['source']}")
    else:
        st.info("No observations logged yet. Run `python3 log_observation.py` to add one.")

# ── Tab 4: Screens ───────────────────────────────────────────────────────────
with tab4:
    st.subheader("App Screens & Flows")
    st.caption("Sourced from Mobbin. Ask Claude to sync screens: *'sync Mobbin screens for all competitors'*")

    MOBBIN_DIR = "data/mobbin"
    FLOWS = ["home", "checkout", "promotions", "onboarding", "order_tracking", "search"]

    if not os.path.exists(MOBBIN_DIR) or not os.listdir(MOBBIN_DIR):
        st.info("No screens synced yet. Ask Claude to run a Mobbin sync for competitors.")
    else:
        competitor_filter_mob = st.selectbox("Competitor", list(COMPETITORS.keys()))
        flow_filter = st.selectbox("Flow", FLOWS)

        path = os.path.join(MOBBIN_DIR, f"{competitor_filter_mob.lower()}_{flow_filter}.json")
        if os.path.exists(path):
            with open(path) as f:
                data = json.load(f)

            screens = data.get("screens", [])
            st.caption(f"{len(screens)} screens — last synced {data.get('synced_at', '')[:10]}")

            cols = st.columns(3)
            for i, screen in enumerate(screens):
                with cols[i % 3]:
                    st.image(screen["image_url"], use_column_width=True)
                    st.markdown(f"[View on Mobbin]({screen['mobbin_url']})")
        else:
            st.info(f"No screens saved for {competitor_filter_mob} / {flow_filter} yet.")

# ── Tab 5: Digest ────────────────────────────────────────────────────────────
with tab5:
    st.subheader("Weekly Digest")
    st.caption("Generate with `python3 digest.py`")

    filename, content = get_latest_digest()
    if content:
        st.caption(f"Latest: {filename}")
        st.markdown(content)
    else:
        st.info("No digest generated yet. Run `python3 digest.py` to create one.")
