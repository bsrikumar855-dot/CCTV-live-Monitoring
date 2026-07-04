"""
dashboard.py — Streamlit review UI for invigilators.

Run with:
    streamlit run src/dashboard.py
"""
import os
import sys

import pandas as pd
import streamlit as st
import yaml
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from event_logger import EventLogger  # noqa: E402

st.set_page_config(page_title="ExamGuard Review Dashboard", layout="wide")


@st.cache_resource
def get_logger():
    with open(os.path.join(os.path.dirname(__file__), "..", "config.yaml")) as f:
        cfg = yaml.safe_load(f)
    return EventLogger(cfg["logging"]["db_path"], cfg["logging"]["snapshot_dir"])


def main():
    st.title("🎥 ExamGuard — Flagged Event Review")

    logger = get_logger()
    rows = logger.fetch_all()

    if not rows:
        st.info("No events logged yet. Run `python src/main.py --source 0` to start monitoring.")
        return

    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # --- filters ---
    col1, col2, col3 = st.columns(3)
    with col1:
        event_types = ["All"] + sorted(df["event_type"].unique().tolist())
        chosen_type = st.selectbox("Event type", event_types)
    with col2:
        track_filter = st.text_input("Filter by track ID (optional)")
    with col3:
        min_conf = st.slider("Minimum confidence", 0.0, 1.0, 0.0, 0.05)

    filtered = df.copy()
    if chosen_type != "All":
        filtered = filtered[filtered["event_type"] == chosen_type]
    if track_filter:
        filtered = filtered[filtered["track_ids"].str.contains(track_filter)]
    filtered = filtered[filtered["confidence"] >= min_conf]

    # --- summary ---
    st.subheader("Summary")
    summary_cols = st.columns(4)
    summary_cols[0].metric("Total events", len(df))
    summary_cols[1].metric("Filtered results", len(filtered))
    summary_cols[2].metric("Phone use flags", int((df["event_type"] == "phone_use").sum()))
    summary_cols[3].metric("Close proximity flags", int((df["event_type"] == "close_proximity").sum()))

    st.bar_chart(df["event_type"].value_counts())

    # --- table + evidence viewer ---
    st.subheader("Flagged events")
    st.dataframe(
        filtered[["timestamp", "event_type", "track_ids", "confidence", "notes"]],
        use_container_width=True,
    )

    st.subheader("Evidence snapshot")
    if len(filtered) > 0:
        options = filtered.apply(
            lambda r: f"#{r['id']} — {r['timestamp']} — {r['event_type']} — tracks {r['track_ids']}",
            axis=1,
        ).tolist()
        choice = st.selectbox("Pick an event to view its snapshot", options)
        chosen_id = int(choice.split("—")[0].strip().lstrip("#"))
        chosen_row = filtered[filtered["id"] == chosen_id].iloc[0]
        if os.path.exists(chosen_row["image_path"]):
            st.image(Image.open(chosen_row["image_path"]), caption=chosen_row["notes"], width=600)
        else:
            st.warning("Snapshot image not found on disk.")
    else:
        st.write("No events match the current filters.")


if __name__ == "__main__":
    main()
