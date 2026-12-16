import json
import os
import re
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(page_title="Social Engagement Studio", page_icon="📈", layout="wide")

REQUIRED_COLUMNS = ["platform", "post_type", "caption", "post_date", "post_time", "likes", "comments", "shares"]
NUMERIC_COLUMNS = ["likes", "comments", "shares"]
APP_DIR = Path(__file__).parent


def get_api_key():
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret_key = ""
    return secret_key or os.getenv("GROQ_API_KEY", "")


def parse_datetime_columns(df):
    df = df.copy()
    df["post_date"] = pd.to_datetime(df["post_date"], errors="coerce")
    # Accept common 24-hour and 12-hour time formats.
    parsed_time = pd.to_datetime(df["post_time"].astype(str).str.strip(), errors="coerce")
    df["post_hour"] = parsed_time.dt.hour
    if df["post_hour"].isna().all():
        # Fallback for values such as "14:30" that pandas may parse inconsistently.
        df["post_hour"] = pd.to_numeric(
            df["post_time"].astype(str).str.extract(r"^\s*(\d{1,2})")[0], errors="coerce"
        )
    df["post_day"] = df["post_date"].dt.day_name()
    return df


def validate_csv(uploaded):
    try:
        df = pd.read_csv(uploaded)
    except pd.errors.EmptyDataError:
        return None, "The CSV is empty. Upload a CSV containing the required columns and post rows."
    except Exception as exc:
        return None, f"Could not read this CSV: {exc}"
    if df.empty:
        return None, "The CSV has headers but no data rows. Add at least one post."
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return None, "Missing required column(s): " + ", ".join(missing)
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        if (df[col] < 0).any():
            return None, f"Column '{col}' contains negative values. Engagement counts must be zero or greater."
    for col in ["platform", "post_type", "caption", "post_date", "post_time"]:
        df[col] = df[col].fillna("").astype(str).str.strip()
    if (df["caption"] == "").all():
        st.warning("All captions are blank. AI style analysis may be limited.")
    df = parse_datetime_columns(df)
    if df["post_date"].isna().all():
        return None, "No valid dates found in 'post_date'. Use dates such as YYYY-MM-DD."
    if df["post_hour"].isna().all():
        return None, "No valid times found in 'post_time'. Use times such as 14:30 or 2:30 PM."
    return df, None


def summarize_data(df):
    # Engagement metrics and all aggregations are computed locally with pandas.
    df = df.copy()
    df["engagement_score"] = df[["likes", "comments", "shares"]].sum(axis=1)
    total = int(df["engagement_score"].sum())
    average = float(df["engagement_score"].mean())
    type_summary = (
        df.groupby("post_type", dropna=False)
        .agg(posts=("engagement_score", "size"), total_engagement=("engagement_score", "sum"),
             average_engagement=("engagement_score", "mean"))
        .reset_index().sort_values("average_engagement", ascending=False)
    )
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_summary = df.groupby("post_day", dropna=False).agg(
        posts=("engagement_score", "size"), average_engagement=("engagement_score", "mean"),
        total_engagement=("engagement_score", "sum")
    ).reset_index()
    day_summary["day_order"] = day_summary["post_day"].map({d: i for i, d in enumerate(day_order)})
    day_summary = day_summary.sort_values(["average_engagement", "posts"], ascending=[False, False])
    hour_summary = df.groupby("post_hour", dropna=False).agg(
        posts=("engagement_score", "size"), average_engagement=("engagement_score", "mean"),
        total_engagement=("engagement_score", "sum")
    ).reset_index().sort_values(["average_engagement", "posts"], ascending=[False, False])
    best_day = str(day_summary.iloc[0]["post_day"]) if not day_summary.empty else "Unknown"
    best_hour = int(hour_summary.iloc[0]["post_hour"]) if not hour_summary.empty else 0
    return df, total, average, type_summary, day_summary, hour_summary, best_day, best_hour


def caption_patterns(top_posts):
    captions = top_posts["caption"].fillna("").astype(str)
    hashtags = captions.str.findall(r"(?<!\w)#([A-Za-z0-9_]+)")
    question_counts = captions.str.contains(r"\?", regex=True)
    return {
        "mean_caption_length": round(float(captions.str.len().mean()), 1) if len(captions) else 0,
        "median_caption_length": int(captions.str.len().median()) if len(captions) else 0,
        "mean_hashtags": round(float(hashtags.str.len().mean()), 2) if len(captions) else 0,
        "question_caption_count": int(question_counts.sum()),
        "top_hashtags": pd.Series([tag.lower() for tags in hashtags for tag in tags]).value_counts().head(10).to_dict(),
        "caption_examples": captions.head(10).tolist(),
    }


def load_prompt(name):
    return (APP_DIR / "prompts" / name).read_text(encoding="utf-8")


def make_ideas(df, patterns, best_day, best_hour, model):
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError("Groq API key not found. Add GROQ_API_KEY to .env or Streamlit App Secrets.")
    # Send only a bounded, relevant sample of top-performing rows and derived patterns.
    cols = ["platform", "post_type", "caption", "engagement_score", "post_day", "post_hour"]
    sample = df.sort_values("engagement_score", ascending=False)[cols].head(10).copy()
    sample["caption"] = sample["caption"].str.slice(0, 500)
    payload = {
        "top_posts": sample.to_dict(orient="records"),
        "computed_patterns": {k: v for k, v in patterns.items() if k != "caption_examples"},
        "best_posting_day": best_day,
        "best_posting_hour_24h": best_hour,
        "requested_idea_count": 5,
    }
    system_prompt = load_prompt("idea_generation.txt")
    user_prompt = "Use only this compact dataset context to ground style, and create new non-duplicate ideas:\n" + json.dumps(payload, ensure_ascii=False, default=str)
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        temperature=0.8,
        response_format={"type": "json_object"},
        max_tokens=2500,
    )
    raw = response.choices[0].message.content
    if not raw or not raw.strip():
        raise ValueError("Groq returned an empty response. Try again.")
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Groq returned invalid JSON. Try again or change the prompt.") from exc
    ideas = parsed.get("ideas") if isinstance(parsed, dict) else None
    if not isinstance(ideas, list) or not ideas:
        raise ValueError("AI response did not contain a non-empty 'ideas' list.")
    cleaned = []
    for item in ideas[:5]:
        if not isinstance(item, dict):
            continue
        platform = str(item.get("platform", "")).strip()
        post_type = str(item.get("post_type", "")).strip()
        caption = str(item.get("caption", "")).strip()
        best_time = str(item.get("best_time", "")).strip()
        if platform and post_type and caption and best_time:
            cleaned.append({"platform": platform, "post_type": post_type, "caption": caption, "best_time": best_time})
    if not cleaned:
        raise ValueError("AI response had no valid idea objects. Required fields: platform, post_type, caption, best_time.")
    return cleaned


def show_bar_chart(data, x, y, title, xlabel, ylabel, rotate=0):
    if data.empty:
        st.info("Not enough valid data to chart this view.")
        return
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.bar(data[x].astype(str), data[y])
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", rotation=rotate)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


st.title("📈 Social Engagement Studio")
st.caption("Upload post history, explore engagement with pandas, and generate grounded post ideas with Groq.")

with st.sidebar:
    st.header("Data & model")
    uploaded = st.file_uploader("Upload post-history CSV", type=["csv"])
    model = st.text_input("Groq model", value="llama-3.3-70b-versatile", help="Uses the Groq API. The model name must be available to your Groq account.")
    st.markdown("**Required columns**")
    st.code(", ".join(REQUIRED_COLUMNS), language="text")
    st.caption("API key is read from .env locally or Streamlit App Secrets in deployment.")

if uploaded is None:
    sample_path = APP_DIR / "data" / "sample_posts.csv"
    if sample_path.exists():
        st.info("Upload your CSV, or load the included sample dataset to explore the app.")
        if st.button("Load included sample CSV"):
            st.session_state["load_sample"] = True
    if st.session_state.get("load_sample"):
        uploaded = sample_path.open("rb")
    else:
        st.stop()

df, error = validate_csv(uploaded)
if error:
    st.error(error)
    st.stop()

df, total, average, type_summary, day_summary, hour_summary, best_day, best_hour = summarize_data(df)
top_posts = df.sort_values("engagement_score", ascending=False).head(10)
patterns = caption_patterns(top_posts)

st.subheader("CSV preview")
st.dataframe(df.drop(columns=["post_hour"], errors="ignore"), use_container_width=True, hide_index=True)
st.caption(f"Loaded {len(df):,} posts. Engagement score = likes + comments + shares.")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Posts", f"{len(df):,}")
k2.metric("Total engagement", f"{total:,}")
k3.metric("Average engagement", f"{average:,.1f}")
k4.metric("Best posting window", f"{best_day}, {best_hour:02d}:00")

st.subheader("Engagement analysis")
tab1, tab2, tab3 = st.tabs(["By post type", "By day", "By hour"])
with tab1:
    st.dataframe(type_summary, use_container_width=True, hide_index=True)
    show_bar_chart(type_summary, "post_type", "average_engagement", "Average engagement by post type", "Post type", "Average engagement", 20)
with tab2:
    st.dataframe(day_summary.drop(columns=["day_order"], errors="ignore"), use_container_width=True, hide_index=True)
    show_bar_chart(day_summary.sort_values("day_order"), "post_day", "average_engagement", "Average engagement by day", "Day", "Average engagement")
with tab3:
    st.dataframe(hour_summary, use_container_width=True, hide_index=True)
    show_bar_chart(hour_summary.sort_values("post_hour"), "post_hour", "average_engagement", "Average engagement by hour", "Hour (24h)", "Average engagement")

st.subheader("Caption patterns in the top 10 posts")
p1, p2, p3 = st.columns(3)
p1.metric("Mean caption length", f"{patterns['mean_caption_length']} characters")
p2.metric("Mean hashtags", f"{patterns['mean_hashtags']}")
p3.metric("Captions with questions", f"{patterns['question_caption_count']} / {len(top_posts)}")
st.write("**Frequent hashtags**")
if patterns["top_hashtags"]:
    st.write(", ".join(f"#{tag} ({count})" for tag, count in patterns["top_hashtags"].items()))
else:
    st.write("No hashtags found in the top 10 captions.")
with st.expander("Review top 10 posts and their scores"):
    st.dataframe(top_posts[["platform", "post_type", "caption", "engagement_score", "post_day", "post_hour"]], use_container_width=True, hide_index=True)

st.subheader("Generate 5 new post ideas")
st.write("Ideas are generated from a compact sample of the top posts and pandas-derived caption patterns. The app does not send the full CSV to the model.")
if st.button("Generate ideas with Groq", type="primary"):
    with st.spinner("Generating and validating ideas…"):
        try:
            st.session_state["ideas"] = make_ideas(df, patterns, best_day, best_hour, model.strip())
            st.session_state.pop("ideas_error", None)
        except Exception as exc:
            st.session_state["ideas_error"] = str(exc)
            st.session_state.pop("ideas", None)
if st.session_state.get("ideas_error"):
    st.error(f"Could not generate ideas: {st.session_state['ideas_error']}")
ideas = st.session_state.get("ideas", [])
if ideas:
    st.success(f"Generated {len(ideas)} valid idea(s). Review before publishing.")
    for i, idea in enumerate(ideas, start=1):
        with st.container(border=True):
            st.markdown(f"**Idea {i} · {idea['platform']} · {idea['post_type']}**")
            st.write(idea["caption"])
            st.caption(f"Suggested time: {idea['best_time']}")
            st.button("Copy caption", key=f"copy_{i}", on_click=lambda caption=idea["caption"]: st.session_state.update({"copy_caption_text": caption}))
    if st.session_state.get("copy_caption_text"):
        st.text_area("Caption ready to copy", st.session_state["copy_caption_text"], key="caption_copy_area", help="Select and copy this caption.")
    st.download_button("Download ideas as JSON", data=json.dumps({"ideas": ideas}, ensure_ascii=False, indent=2), file_name="post_ideas.json", mime="application/json")
