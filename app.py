
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Spain Top 50 Analysis",
    page_icon="🎵",
    layout="wide"
)

st.title("🎵 Spain Top 50 Songs Analysis")
st.subheader("Content Maturity, Release Lifecycle & Playlist Rotation Analysis")
st.write("An interactive analysis dashboard of Spain Top 50 songs.")

# -----------------------------------
# LOAD DATASET
# -----------------------------------

@st.cache_data
def load_data():

    file_path = Path("Atlantic_Spain.csv")

    if not file_path.exists():
        return None

    data = pd.read_csv("Atlantic_Spain.csv")

    data["date"] = pd.to_datetime(
        data["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    data = data.dropna(subset=["date", "song", "artist"])
    data = data.drop_duplicates()

    data["position"] = pd.to_numeric(
        data["position"], errors="coerce"
    )

    data["popularity"] = pd.to_numeric(
        data["popularity"], errors="coerce"
    )

    data["duration_ms"] = pd.to_numeric(
        data["duration_ms"], errors="coerce"
    )

    data["total_tracks"] = pd.to_numeric(
        data["total_tracks"], errors="coerce"
    )

    data["is_explicit"] = (
        data["is_explicit"]
        .astype(str)
        .str.lower()
        .map({
            "true": True,
            "1": True,
            "yes": True,
            "false": False,
            "0": False,
            "no": False
        })
    )

    data["album_type"] = (
        data["album_type"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    return data


df = load_data()

if df is None:
    st.error(
        "Dataset not found. Please check that "
        "data/Atlantic_Spain.csv exists."
    )
    st.stop()

# -----------------------------------
# SONG LIFECYCLE ANALYSIS
# -----------------------------------

lifecycle_data = df.drop_duplicates(
    subset=["date", "song", "artist"]
).copy()

song_lifecycle = (
    lifecycle_data
    .groupby(["song", "artist"])
    .agg(
        entry_date=("date", "min"),
        exit_date=("date", "max"),
        observed_days=("date", "nunique"),
        peak_position=("position", "min"),
        avg_popularity=("popularity", "mean"),
        album_type=("album_type", "first"),
        is_explicit=("is_explicit", "first"),
        duration_ms=("duration_ms", "first"),
        total_tracks=("total_tracks", "first")
    )
    .reset_index()
)

song_lifecycle["calendar_days"] = (
    song_lifecycle["exit_date"]
    - song_lifecycle["entry_date"]
).dt.days + 1

# -----------------------------------
# LIFECYCLE STAGE CLASSIFICATION
# -----------------------------------

latest_date = lifecycle_data["date"].max()

stage_list = []

for _, song_row in song_lifecycle.iterrows():

    song = song_row["song"]
    artist = song_row["artist"]

    history = lifecycle_data[
        (lifecycle_data["song"] == song) &
        (lifecycle_data["artist"] == artist)
    ].sort_values("date")

    recent = history.tail(7)

    recent_avg = recent["position"].mean()

    if len(recent) >= 2:
        improvement = (
            recent["position"].iloc[0]
            - recent["position"].iloc[-1]
        )
    else:
        improvement = 0

    days_since_last_seen = (
        latest_date - song_row["exit_date"]
    ).days

    days_since_entry = (
        latest_date - song_row["entry_date"]
    ).days

    if days_since_entry <= 7:
        stage = "New Entry"

    elif days_since_last_seen > 7:
        stage = "Decline"

    elif recent_avg <= 10:
        stage = "Peak"

    elif improvement >= 2:
        stage = "Growth"

    elif improvement <= -2:
        stage = "Decline"

    else:
        stage = "Mature"

    stage_list.append(stage)


song_lifecycle["lifecycle_stage"] = stage_list

# -----------------------------------
# SIDEBAR FILTERS
# -----------------------------------

st.sidebar.header("Dashboard Filters")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

stage_options = ["All"] + sorted(
    song_lifecycle["lifecycle_stage"].dropna().unique().tolist()
)

selected_stage = st.sidebar.selectbox(
    "Lifecycle Stage",
    stage_options
)

explicit_options = [
    "All",
    "Explicit",
    "Non-Explicit"
]

selected_explicit = st.sidebar.selectbox(
    "Content Type",
    explicit_options
)

album_options = ["All"] + sorted(
    song_lifecycle["album_type"].dropna().unique().tolist()
)

selected_album = st.sidebar.selectbox(
    "Album Type",
    album_options
)

# -----------------------------------
# APPLY FILTERS
# -----------------------------------

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:

    start_date = pd.Timestamp(selected_dates[0])
    end_date = pd.Timestamp(selected_dates[1])

else:
    start_date = pd.Timestamp(min_date)
    end_date = pd.Timestamp(max_date)


filtered_data = lifecycle_data[
    (lifecycle_data["date"] >= start_date) &
    (lifecycle_data["date"] <= end_date)
].copy()

filtered_lifecycle = song_lifecycle[
    (song_lifecycle["entry_date"] <= end_date) &
    (song_lifecycle["exit_date"] >= start_date)
].copy()

if selected_stage != "All":
    filtered_lifecycle = filtered_lifecycle[
        filtered_lifecycle["lifecycle_stage"] == selected_stage
    ]

if selected_explicit == "Explicit":
    filtered_lifecycle = filtered_lifecycle[
        filtered_lifecycle["is_explicit"] == True
    ]

elif selected_explicit == "Non-Explicit":
    filtered_lifecycle = filtered_lifecycle[
        filtered_lifecycle["is_explicit"] == False
    ]

if selected_album != "All":
    filtered_lifecycle = filtered_lifecycle[
        filtered_lifecycle["album_type"] == selected_album
    ]

# -----------------------------------
# KPI SECTION
# -----------------------------------

st.divider()
st.header("📊 Project Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Records",
        f"{len(filtered_data):,}"
    )

with col2:
    st.metric(
        "Unique Songs",
        f"{len(filtered_lifecycle):,}"
    )

with col3:
    avg_days = filtered_lifecycle["observed_days"].mean()

    st.metric(
        "Average Playlist Days",
        f"{avg_days:.1f}" if pd.notna(avg_days) else "N/A"
    )

with col4:
    avg_pop = filtered_lifecycle["avg_popularity"].mean()

    st.metric(
        "Average Popularity",
        f"{avg_pop:.1f}" if pd.notna(avg_pop) else "N/A"
    )

st.caption(
    "KPIs are calculated from the selected filters. "
    "Unique songs are identified using song and artist names."
)

# -----------------------------------
# MONTHLY PLAYLIST TREND
# -----------------------------------

st.divider()
st.header("📅 Monthly Playlist Trend")

if not filtered_data.empty:

    monthly_data = (
        filtered_data
        .groupby(filtered_data["date"].dt.to_period("M"))
        .size()
        .reset_index(name="records")
    )

    monthly_data["month"] = monthly_data["date"].astype(str)

    st.bar_chart(
        monthly_data.set_index("month")["records"],
        y_label="Number of Records"
    )

else:
    st.info("No data available for the selected filters.")

# -----------------------------------
# LIFECYCLE STAGE DISTRIBUTION
# -----------------------------------

st.divider()
st.header("🔄 Song Lifecycle Stage Distribution")

stage_counts = (
    filtered_lifecycle["lifecycle_stage"]
    .value_counts()
    .rename_axis("Stage")
    .reset_index(name="Songs")
)

if not stage_counts.empty:

    st.bar_chart(
        stage_counts.set_index("Stage"),
        y="Songs",
        y_label="Number of Songs"
    )

    st.dataframe(stage_counts, use_container_width=True)

else:
    st.info("No lifecycle data available.")

# -----------------------------------
# SONG ENTRY VS EXIT
# -----------------------------------

st.divider()
st.header("📈 Song Entries vs Exits")

if not filtered_lifecycle.empty:

    entries = (
        filtered_lifecycle
        .groupby(filtered_lifecycle["entry_date"].dt.to_period("M"))
        .size()
    )

    exits = (
        filtered_lifecycle
        .groupby(filtered_lifecycle["exit_date"].dt.to_period("M"))
        .size()
    )

    entry_exit = pd.DataFrame({
        "New Entries": entries,
        "Last Observed Appearances": exits
    }).fillna(0)

    entry_exit.index = entry_exit.index.astype(str)

    st.line_chart(
        entry_exit,
        y_label="Number of Songs"
    )

    st.caption(
        "Exit here means the last observed appearance in the dataset. "
        "It does not always confirm the actual Spotify removal date."
    )

# -----------------------------------
# EXPLICIT VS NON-EXPLICIT
# -----------------------------------

st.divider()
st.header("🔞 Explicit vs Non-Explicit Content")

explicit_data = filtered_lifecycle.dropna(
    subset=["is_explicit"]
).copy()

if not explicit_data.empty:

    explicit_data["Content"] = explicit_data[
        "is_explicit"
    ].map({
        True: "Explicit",
        False: "Non-Explicit"
    })

    explicit_summary = (
        explicit_data
        .groupby("Content")
        .agg(
            Total_Songs=("song", "count"),
            Average_Days=("observed_days", "mean"),
            Average_Popularity=("avg_popularity", "mean")
        )
        .round(2)
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Average Playlist Days")
        st.bar_chart(
            explicit_summary["Average_Days"],
            y_label="Average Days"
        )

    with col2:
        st.subheader("Average Popularity")
        st.bar_chart(
            explicit_summary["Average_Popularity"],
            y_label="Popularity"
        )

    st.dataframe(
        explicit_summary,
        use_container_width=True
    )

else:
    st.info("Explicit content information is not available.")

# -----------------------------------
# SINGLE VS ALBUM ANALYSIS
# -----------------------------------

st.divider()
st.header("💿 Single vs Album Analysis")

album_data = filtered_lifecycle.dropna(
    subset=["album_type"]
).copy()

if not album_data.empty:

    album_summary = (
        album_data
        .groupby("album_type")
        .agg(
            Total_Songs=("song", "count"),
            Average_Days=("observed_days", "mean"),
            Average_Peak_Position=("peak_position", "mean")
        )
        .round(2)
    )

    st.bar_chart(
        album_summary["Average_Days"],
        y_label="Average Playlist Days"
    )

    st.dataframe(
        album_summary,
        use_container_width=True
    )

else:
    st.info("Album type information is not available.")

# -----------------------------------
# DURATION ANALYSIS
# -----------------------------------

st.divider()
st.header("⏱️ Song Duration Analysis")

duration_data = filtered_lifecycle.dropna(
    subset=["duration_ms", "observed_days"]
).copy()

if not duration_data.empty:

    duration_data["duration_minutes"] = (
        duration_data["duration_ms"] / 60000
    )

    duration_data["Duration Category"] = pd.cut(
        duration_data["duration_minutes"],
        bins=[0, 2.5, 3.5, float("inf")],
        labels=["Short", "Medium", "Long"],
        include_lowest=True
    )

    duration_summary = (
        duration_data
        .groupby("Duration Category", observed=False)
        .agg(
            Total_Songs=("song", "count"),
            Average_Days=("observed_days", "mean")
        )
        .round(2)
    )

    st.bar_chart(
        duration_summary["Average_Days"],
        y_label="Average Playlist Days"
    )

    st.dataframe(
        duration_summary,
        use_container_width=True
    )

    correlation = duration_data[
        ["duration_minutes", "observed_days"]
    ].corr().iloc[0, 1]

    st.metric(
        "Duration vs Playlist Days Correlation",
        f"{correlation:.3f}" if pd.notna(correlation) else "N/A"
    )

else:
    st.info("Duration data is not available.")

# -----------------------------------
# ALBUM SIZE ANALYSIS
# -----------------------------------

st.divider()
st.header("📀 Album Size Analysis")

size_data = filtered_lifecycle.dropna(
    subset=["total_tracks"]
).copy()

size_data = size_data[size_data["total_tracks"] > 0]

if not size_data.empty:

    size_data["Album Size"] = pd.cut(
        size_data["total_tracks"],
        bins=[0, 1, 5, 10, float("inf")],
        labels=[
            "Single Track",
            "Small Album",
            "Medium Album",
            "Large Album"
        ]
    )

    size_summary = (
        size_data
        .groupby("Album Size", observed=False)
        .agg(
            Total_Songs=("song", "count"),
            Average_Tracks=("total_tracks", "mean"),
            Average_Days=("observed_days", "mean")
        )
        .round(2)
    )

    st.bar_chart(
        size_summary["Average_Days"],
        y_label="Average Playlist Days"
    )

    st.dataframe(
        size_summary,
        use_container_width=True
    )

else:
    st.info("Album size information is not available.")

# -----------------------------------
# DAILY PLAYLIST CHURN
# -----------------------------------

st.divider()
st.header("🔁 Daily Playlist Churn")

daily_groups = (
    lifecycle_data
    .groupby("date")
    .filter(lambda x: len(x) == 50)
    .groupby("date")
)

daily_sets = {}

for chart_date, group in daily_groups:

    daily_sets[chart_date] = set(
        zip(group["song"], group["artist"])
    )

churn_rows = []

valid_dates = sorted(daily_sets.keys())

for i in range(1, len(valid_dates)):

    previous_date = valid_dates[i - 1]
    current_date = valid_dates[i]

    previous_songs = daily_sets[previous_date]
    current_songs = daily_sets[current_date]

    new_entries = len(current_songs - previous_songs)
    songs_exited = len(previous_songs - current_songs)
    common_songs = len(previous_songs & current_songs)

    churn_rows.append({
        "date": current_date,
        "new_entries": new_entries,
        "songs_exited": songs_exited,
        "common_songs": common_songs,
        "total_changes": new_entries + songs_exited
    })

churn_df = pd.DataFrame(churn_rows)

if not churn_df.empty:

    churn_df = churn_df[
        (churn_df["date"] >= start_date) &
        (churn_df["date"] <= end_date)
    ]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Average New Entries",
            f"{churn_df['new_entries'].mean():.2f}"
        )

    with col2:
        st.metric(
            "Average Songs Exited",
            f"{churn_df['songs_exited'].mean():.2f}"
        )

    with col3:
        st.metric(
            "Average Total Changes",
            f"{churn_df['total_changes'].mean():.2f}"
        )

    churn_chart = churn_df.set_index("date")[
        ["new_entries", "songs_exited"]
    ]

    churn_chart.columns = [
        "New Entries",
        "Songs Exited"
    ]

    st.line_chart(
        churn_chart,
        y_label="Number of Songs"
    )

else:
    st.info(
        "Not enough valid daily playlists are available "
        "for churn analysis in this date range."
    )

# -----------------------------------
# TOP SONGS
# -----------------------------------

st.divider()
st.header("🏆 Most Frequently Observed Songs")

top_songs = (
    filtered_data
    .groupby(["song", "artist"])
    .size()
    .reset_index(name="Appearances")
    .sort_values("Appearances", ascending=False)
    .head(10)
)

if not top_songs.empty:
    st.dataframe(
        top_songs,
        use_container_width=True,
        hide_index=True
    )

# -----------------------------------
# TOP ARTISTS
# -----------------------------------

st.divider()
st.header("🎤 Top Artists")

top_artists = (
    filtered_data
    .groupby("artist")
    .size()
    .reset_index(name="Appearances")
    .sort_values("Appearances", ascending=False)
    .head(10)
)

if not top_artists.empty:

    st.bar_chart(
        top_artists.set_index("artist")["Appearances"],
        y_label="Number of Appearances"
    )

# -----------------------------------
# DATA TABLE
# -----------------------------------

st.divider()
st.header("📋 Song Lifecycle Details")

display_columns = [
    "song",
    "artist",
    "entry_date",
    "exit_date",
    "observed_days",
    "calendar_days",
    "peak_position",
    "avg_popularity",
    "lifecycle_stage",
    "album_type"
]

st.dataframe(
    filtered_lifecycle[display_columns].sort_values(
        "observed_days",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

# -----------------------------------
# DOWNLOAD REPORT
# -----------------------------------

st.divider()
st.header("📥 Download Analysis")

csv_data = filtered_lifecycle.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Song Lifecycle CSV",
    data=csv_data,
    file_name="Spain_Top50_Lifecycle_Analysis.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")

st.caption(
    "Spain Top 50 Analysis Project | Data Analysis Dashboard"
)
