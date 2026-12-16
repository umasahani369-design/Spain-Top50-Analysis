
import pandas as pd

# Load Spain Top 50 dataset
df = pd.read_csv("data/Atlantic_Spain.csv")

# Display basic information
print("SPAIN TOP 50 MUSIC ANALYSIS")

print("\nDataset Shape:")
print(df.shape)

print("\nFirst 5 Songs:")
print(df.head())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nTotal Unique Songs:")
print(df["song"].nunique())

print("\nTotal Unique Artists:")
print(df["artist"].nunique())

print("\nAnalysis Completed!")


# STEP 2: DATA VALIDATION

print("\n========== DATA VALIDATION ==========")

# 1. Convert date into proper date format
df["date"] = pd.to_datetime(
    df["date"],
    format="%d-%m-%Y",
    errors="coerce"
)

print("\nInvalid Dates:")
print(df["date"].isna().sum())

# 2. Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# 3. Check number of songs per day
daily_counts = df.groupby("date").size()

print("\nDates having other than 50 songs:")
print(daily_counts[daily_counts != 50])

# 4. Check missing calendar dates
all_dates = pd.date_range(
    start=df["date"].min(),
    end=df["date"].max(),
    freq="D"
)

missing_dates = all_dates.difference(
    df["date"].dropna().unique()
)

print("\nMissing Calendar Dates:")
print(missing_dates)

# 5. Check playlist positions
print("\nInvalid Playlist Positions:")
print(df[~df["position"].between(1, 50)])

print("\nDATA VALIDATION COMPLETED!")


# STEP 3: DATA CLEANING

print("\n========== DATA CLEANING ==========")

# Keep original data safe
df_clean = df.copy()

# Remove exact duplicate records
before = len(df_clean)

df_clean = df_clean.drop_duplicates()

after = len(df_clean)

print("Rows Before Cleaning:", before)
print("Rows After Cleaning:", after)
print("Duplicates Removed:", before - after)

# Check suspicious date
print("\nSuspicious Date: 1 March 2025")

march_data = df_clean[
    df_clean["date"] == pd.Timestamp("2025-03-01")
]

print("Rows on 1 March:", len(march_data))

# Save cleaned dataset
df_clean["date"] = df_clean["date"].dt.strftime("%Y-%m-%d")

df_clean.to_csv(
    "outputs/Atlantic_Spain_cleaned.csv",
    index=False
)

print("\nCleaned dataset saved successfully!")

print("\nDATA CLEANING COMPLETED!")


# STEP 4: INVESTIGATE MARCH 1 DATA

print("\n========== MARCH 1 INVESTIGATION ==========")

# Convert date column back to datetime safely
df_clean["date"] = pd.to_datetime(
    df_clean["date"],
    errors="coerce"
)

# Filter March 1 records
march_data = df_clean[
    df_clean["date"].dt.strftime("%Y-%m-%d") == "2025-03-01"
].copy()

print("\nTotal Records:", len(march_data))

print("\nUnique Positions:", march_data["position"].nunique())

# Find repeated positions
print("\nRepeated Positions:")

repeated = march_data[
    march_data.duplicated(
        subset=["position"],
        keep=False
    )
].sort_values("position")

print(repeated[["position", "song", "artist"]])

# Find missing positions
all_positions = set(range(1, 51))
existing_positions = set(march_data["position"])

print("\nMissing Positions:")
print(sorted(all_positions - existing_positions))

print("\nMARCH INVESTIGATION COMPLETED!")

print("\n========== MARCH 1 DUPLICATE POSITION INVESTIGATION ==========")

# Filter March 1 data
march_data = df_clean[
    df_clean["date"] == pd.Timestamp("2025-03-01")
].copy()

# Count records at each position
position_counts = march_data.groupby("position").size()

print("\nTotal Records:", len(march_data))

print("\nRepeated Positions:")
print(position_counts[position_counts > 1])

# Display songs having repeated positions
repeated_songs = march_data[
    march_data.duplicated(
        subset=["position"],
        keep=False
    )
].sort_values("position")

print("\nRepeated Position Songs:")
print(repeated_songs[
    ["position", "song", "artist"]
].to_string(index=False))

print("\nINVESTIGATION COMPLETED!")



# STEP 6: COMPARE MARCH 1 PLAYLIST RECORDS

print("\n========== PLAYLIST VERSION COMPARISON ==========")

march_data = df_clean[
    df_clean["date"] == pd.Timestamp("2025-03-01")
].copy()

# Compare repeated positions
for pos in [1, 8, 10, 18, 21, 25, 30]:

    print(f"\nPosition: {pos}")

    result = march_data[
        march_data["position"] == pos
    ]

    print(result[
        ["position", "song", "artist", "popularity",
         "duration_ms", "album_type", "total_tracks"]
    ].to_string(index=False))

print("\nCOMPARISON COMPLETED!")


# STEP 7: CHECK TWO PLAYLIST SNAPSHOTS

print("\n========== TWO PLAYLIST SNAPSHOT CHECK ==========")

# Use original dataset, not cleaned dataset
march_original = df[
    df["date"] == pd.Timestamp("2025-03-01")
].copy()

print("\nOriginal March Records:", len(march_original))

# Divide records into two groups of 50
first_playlist = march_original.iloc[:50]
second_playlist = march_original.iloc[50:100]

print("\nFirst Playlist Records:", len(first_playlist))
print("Second Playlist Records:", len(second_playlist))

print("\nFirst Playlist Positions:")
print(sorted(first_playlist["position"].tolist()))

print("\nSecond Playlist Positions:")
print(sorted(second_playlist["position"].tolist()))

# Check whether both playlists contain positions 1 to 50
expected = set(range(1, 51))

print("\nFirst Playlist Complete:",
      set(first_playlist["position"]) == expected)

print("Second Playlist Complete:",
      set(second_playlist["position"]) == expected)

print("\nTWO PLAYLIST CHECK COMPLETED!")
# STEP 8: COMPARE BOTH PLAYLISTS

print("\n========== PLAYLIST SNAPSHOT COMPARISON ==========")

# Compare songs at the same position
comparison = first_playlist[
    ["position", "song", "artist", "popularity"]
].merge(
    second_playlist[
        ["position", "song", "artist", "popularity"]
    ],
    on="position",
    suffixes=("_first", "_second")
)

print("\nTotal Positions Compared:", len(comparison))

# Find positions where songs are different
different_songs = comparison[
    comparison["song_first"] != comparison["song_second"]
]

print("\nDifferent Songs:", len(different_songs))

print("\nSongs That Changed:")
print(different_songs.to_string(index=False))

# Find positions where songs are same
same_songs = comparison[
    comparison["song_first"] == comparison["song_second"]
]

print("\nSame Songs:", len(same_songs))

print("\nPLAYLIST COMPARISON COMPLETED!")

# STEP 9: CHECK SONG POSITION CHANGES

print("\n========== SONG POSITION MOVEMENT ==========")

# Match songs by their names
song_movement = first_playlist[
    ["song", "position"]
].merge(
    second_playlist[
        ["song", "position"]
    ],
    on="song",
    suffixes=("_first", "_second")
)

# Calculate position difference
song_movement["position_change"] = (
    song_movement["position_first"]
    - song_movement["position_second"]
)

print("\nCommon Songs:", len(song_movement))

print("\nSongs With Position Changes:")
print(song_movement[
    song_movement["position_change"] != 0
].to_string(index=False))

print("\nSONG MOVEMENT CHECK COMPLETED!")

# STEP 10: FIND MISSING SONGS

print("\n========== MISSING SONG INVESTIGATION ==========")

first_songs = set(first_playlist["song"])
second_songs = set(second_playlist["song"])

# Songs present only in first playlist
only_first = first_songs - second_songs

# Songs present only in second playlist
only_second = second_songs - first_songs

print("\nUnique Songs in First Playlist:", len(first_songs))
print("Unique Songs in Second Playlist:", len(second_songs))

print("\nSongs Only in First Playlist:")
print(sorted(only_first))

print("\nSongs Only in Second Playlist:")
print(sorted(only_second))

# Check duplicate song names
print("\nDuplicate Song Names in First Playlist:")
print(first_playlist[
    first_playlist.duplicated(subset=["song"], keep=False)
][["song", "artist", "position"]].to_string(index=False))

print("\nDuplicate Song Names in Second Playlist:")
print(second_playlist[
    second_playlist.duplicated(subset=["song"], keep=False)
][["song", "artist", "position"]].to_string(index=False))

print("\nMISSING SONG INVESTIGATION COMPLETED!")

# STEP 11: VERIFY PLAYLIST POSITION SEQUENCE

print("\n========== POSITION SEQUENCE VALIDATION ==========")

expected_positions = list(range(1, 51))

first_positions = sorted(first_playlist["position"].tolist())
second_positions = sorted(second_playlist["position"].tolist())

print("\nFirst Playlist Position Sequence Correct:",
      first_positions == expected_positions)

print("Second Playlist Position Sequence Correct:",
      second_positions == expected_positions)

print("\nFirst Playlist Missing Positions:",
      sorted(set(expected_positions) - set(first_positions)))

print("Second Playlist Missing Positions:",
      sorted(set(expected_positions) - set(second_positions)))

print("\nPOSITION VALIDATION COMPLETED!")


# STEP 12: COMPARE PLAYLIST POPULARITY

print("\n========== PLAYLIST POPULARITY COMPARISON ==========")

first_avg = first_playlist["popularity"].mean()
second_avg = second_playlist["popularity"].mean()

print("\nFirst Playlist Average Popularity:",
      round(first_avg, 2))

print("Second Playlist Average Popularity:",
      round(second_avg, 2))

popularity_difference = round(second_avg - first_avg, 2)

print("\nPopularity Difference:",
      popularity_difference)

if popularity_difference > 0:
    print("Result: Second playlist has higher average popularity.")

elif popularity_difference < 0:
    print("Result: First playlist has higher average popularity.")

else:
    print("Result: Both playlists have equal average popularity.")

print("\nPOPULARITY COMPARISON COMPLETED!")


# STEP 13: POPULARITY DISTRIBUTION ANALYSIS

print("\n========== POPULARITY DISTRIBUTION ANALYSIS ==========")

for name, playlist in [
    ("First Playlist", first_playlist),
    ("Second Playlist", second_playlist)
]:
    print(f"\n{name}")

    print("Highest Popularity:",
          playlist["popularity"].max())

    print("Lowest Popularity:",
          playlist["popularity"].min())

    print("Median Popularity:",
          playlist["popularity"].median())

    print("Songs with Popularity 90 or Above:",
          (playlist["popularity"] >= 90).sum())

print("\nPOPULARITY DISTRIBUTION COMPLETED!")

# STEP 14: COMMON SONGS POPULARITY CHANGE

print("\n========== COMMON SONGS POPULARITY CHANGE ==========")

popularity_comparison = first_playlist[
    ["song", "popularity"]
].merge(
    second_playlist[
        ["song", "popularity"]
    ],
    on="song",
    suffixes=("_first", "_second")
)

popularity_comparison["popularity_change"] = (
    popularity_comparison["popularity_second"]
    - popularity_comparison["popularity_first"]
)

print("\nCommon Songs:", len(popularity_comparison))

print("\nSongs with Increased Popularity:")
print(popularity_comparison[
    popularity_comparison["popularity_change"] > 0
].to_string(index=False))

print("\nSongs with Decreased Popularity:")
print(popularity_comparison[
    popularity_comparison["popularity_change"] < 0
].to_string(index=False))

print("\nSongs with No Popularity Change:")
print((popularity_comparison["popularity_change"] == 0).sum())

print("\nPOPULARITY CHANGE ANALYSIS COMPLETED!")


# STEP 15: TOP 10 ARTISTS ANALYSIS

print("\n========== TOP 10 ARTISTS ANALYSIS ==========")

artist_counts = df_clean["artist"].value_counts()

top_10_artists = artist_counts.head(10)

print("\nTop 10 Artists by Chart Appearances:")
print(top_10_artists.to_string())

print("\nTotal Unique Artists:",
      df_clean["artist"].nunique())

print("\nTOP ARTISTS ANALYSIS COMPLETED!")

# STEP 16: TOP 10 SONGS ANALYSIS

print("\n========== TOP 10 SONGS ANALYSIS ==========")

song_counts = df_clean["song"].value_counts()

top_10_songs = song_counts.head(10)

print("\nTop 10 Songs by Chart Appearances:")
print(top_10_songs.to_string())

print("\nTotal Unique Songs:",
      df_clean["song"].nunique())

print("\nTOP SONGS ANALYSIS COMPLETED!")

# STEP 17: MONTHLY CHART ANALYSIS

print("\n========== MONTHLY CHART ANALYSIS ==========")

# Extract month and year
df_clean["month"] = df_clean["date"].dt.to_period("M")

# Count total chart records in each month
monthly_records = df_clean.groupby("month").size()

print("\nTotal Chart Records Per Month:")
print(monthly_records.to_string())

print("\nMonth with Maximum Records:",
      monthly_records.idxmax())

print("Maximum Monthly Records:",
      monthly_records.max())

print("\nMONTHLY ANALYSIS COMPLETED!")

# STEP 18: MONTHLY CHART RECORDS GRAPH

import matplotlib.pyplot as plt

print("\n========== MONTHLY CHART GRAPH ==========")

monthly_records.plot(
    kind="bar",
    figsize=(12, 6),
    title="Monthly Spain Top 50 Chart Records"
)

plt.xlabel("Month")
plt.ylabel("Total Chart Records")
plt.xticks(rotation=45)
plt.tight_layout()

plt.show()

print("\nMONTHLY GRAPH COMPLETED!")
# STEP 19: TOP 10 ARTISTS GRAPH

import matplotlib.pyplot as plt

print("\n========== TOP 10 ARTISTS GRAPH ==========")

top_artists = df_clean["artist"].value_counts().head(10)

top_artists.plot(
    kind="bar",
    figsize=(12, 6),
    title="Top 10 Artists in Spain Top 50"
)

plt.xlabel("Artists")
plt.ylabel("Total Chart Appearances")
plt.xticks(rotation=45)
plt.tight_layout()

plt.show()

print("\nTOP 10 ARTISTS GRAPH COMPLETED!")

# STEP 20: SONG LIFECYCLE CONSTRUCTION

print("\n========== SONG LIFECYCLE ANALYSIS ==========")

import os

# Create output folder if it does not exist
os.makedirs("outputs", exist_ok=True)

# Remove duplicate appearances of the same song
# by the same artist on the same date
lifecycle_data = df_clean.drop_duplicates(
    subset=["date", "song", "artist"]
).copy()

# Calculate lifecycle information for each song
song_lifecycle = lifecycle_data.groupby(
    ["song", "artist"]
).agg(
    entry_date=("date", "min"),
    exit_date=("date", "max"),
    observed_days=("date", "nunique"),
    peak_position=("position", "min")
).reset_index()

# Calculate calendar days between first and last appearance
song_lifecycle["calendar_days"] = (
    song_lifecycle["exit_date"] -
    song_lifecycle["entry_date"]
).dt.days + 1

# Find the first date when each song reached its best position
peak_dates = lifecycle_data.merge(
    song_lifecycle[
        ["song", "artist", "peak_position"]
    ],
    on=["song", "artist"],
    how="inner"
)

peak_dates = peak_dates[
    peak_dates["position"] == peak_dates["peak_position"]
]

peak_dates = peak_dates.groupby(
    ["song", "artist"]
)["date"].min().reset_index()

peak_dates.rename(
    columns={"date": "peak_date"},
    inplace=True
)

# Add peak date to lifecycle table
song_lifecycle = song_lifecycle.merge(
    peak_dates,
    on=["song", "artist"],
    how="left"
)

# Calculate time taken to reach peak position
song_lifecycle["time_to_peak_days"] = (
    song_lifecycle["peak_date"] -
    song_lifecycle["entry_date"]
).dt.days

# Sort songs by observed days in descending order
song_lifecycle = song_lifecycle.sort_values(
    by="observed_days",
    ascending=False
)

# Display total unique song-artist entries
print(
    "\nTotal Unique Song-Artist Entries:",
    len(song_lifecycle)
)

# Display first 10 lifecycle records
print("\nSong Lifecycle Details:")
print(
    song_lifecycle.head(10).to_string(index=False)
)

# Display top 10 longest-observed songs
print("\nTop 10 Longest-Observed Songs:")
print(
    song_lifecycle[
        ["song", "artist", "observed_days", "peak_position"]
    ].head(10).to_string(index=False)
)

# Save lifecycle analysis
song_lifecycle.to_csv(
    "outputs/Song_Lifecycle_Analysis.csv",
    index=False
)

print("\nSONG LIFECYCLE ANALYSIS COMPLETED!")
print("File saved: outputs/Song_Lifecycle_Analysis.csv")

# STEP 21: SONG LIFECYCLE STAGE ANALYSIS

print("\n========== SONG LIFECYCLE STAGE ANALYSIS ==========")

# Latest date available in dataset
latest_date = lifecycle_data["date"].max()

# Store lifecycle stage details
stage_records = []

# Analyze every song separately
for (song, artist), group in lifecycle_data.groupby(["song", "artist"]):

    group = group.sort_values("date")

    entry_date = group["date"].min()
    last_seen_date = group["date"].max()

    # Position on the last appearance
    latest_position = group.iloc[-1]["position"]

    # Last 7 chart appearances
    recent_data = group.tail(7)

    recent_avg_position = recent_data["position"].mean()

    # Calculate recent position movement
    if len(recent_data) >= 6:
        first_avg = recent_data.head(3)["position"].mean()
        last_avg = recent_data.tail(3)["position"].mean()

        position_improvement = first_avg - last_avg
    else:
        position_improvement = 0

    # Days since last chart appearance
    days_since_last_seen = (
        latest_date - last_seen_date
    ).days

    # Classify lifecycle stage
    if (latest_date - entry_date).days <= 7:
        stage = "New Entry"

    elif days_since_last_seen > 7:
        stage = "Decline"

    elif recent_avg_position <= 10:
        stage = "Peak"

    elif position_improvement >= 2:
        stage = "Growth"

    elif position_improvement <= -2:
        stage = "Decline"

    else:
        stage = "Mature"

    stage_records.append({
        "song": song,
        "artist": artist,
        "entry_date": entry_date,
        "last_seen_date": last_seen_date,
        "latest_position": latest_position,
        "recent_avg_position": round(recent_avg_position, 2),
        "position_improvement": round(position_improvement, 2),
        "days_since_last_seen": days_since_last_seen,
        "lifecycle_stage": stage
    })

# Create lifecycle stage DataFrame
lifecycle_stages = pd.DataFrame(stage_records)

# Count songs in each stage
stage_counts = lifecycle_stages["lifecycle_stage"].value_counts()

print("\nSong Count in Each Lifecycle Stage:")
print(stage_counts.to_string())

# Display sample records
print("\nSong Lifecycle Stage Details:")
print(
    lifecycle_stages.head(15).to_string(index=False)
)

# Save results
lifecycle_stages.to_csv(
    "outputs/Song_Lifecycle_Stages.csv",
    index=False
)

print("\nSONG LIFECYCLE STAGE ANALYSIS COMPLETED!")
print("File saved: outputs/Song_Lifecycle_Stages.csv")

# STEP 22: LIFECYCLE STAGE DISTRIBUTION GRAPH

print("\n========== LIFECYCLE STAGE DISTRIBUTION GRAPH ==========")

import matplotlib.pyplot as plt
import os

os.makedirs("outputs", exist_ok=True)

# Arrange stages in a fixed order
stage_order = [
    "New Entry",
    "Growth",
    "Peak",
    "Mature",
    "Decline"
]

stage_graph_data = lifecycle_stages[
    "lifecycle_stage"
].value_counts().reindex(stage_order, fill_value=0)

# Create bar graph
plt.figure(figsize=(10, 6))

bars = plt.bar(
    stage_graph_data.index,
    stage_graph_data.values
)

# Display count above each bar
for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height,
        str(int(height)),
        ha="center",
        va="bottom"
    )

plt.title("Song Lifecycle Stage Distribution")
plt.xlabel("Lifecycle Stage")
plt.ylabel("Number of Songs")
plt.xticks(rotation=15)

plt.tight_layout()

# Save graph
plt.savefig(
    "outputs/Lifecycle_Stage_Distribution.png"
)

plt.show()

print("\nLIFECYCLE STAGE GRAPH COMPLETED!")
print("Graph saved: outputs/Lifecycle_Stage_Distribution.png")


# STEP 23: DAILY PLAYLIST CHURN ANALYSIS

print("\n========== DAILY PLAYLIST CHURN ANALYSIS ==========")

import pandas as pd
import os

os.makedirs("outputs", exist_ok=True)

# Keep only dates having exactly 50 chart records
daily_counts = lifecycle_data.groupby("date").size()

valid_dates = daily_counts[daily_counts == 50].index

churn_data = lifecycle_data[
    lifecycle_data["date"].isin(valid_dates)
].copy()

# Create a set of songs for each date
daily_playlists = {}

for date, group in churn_data.groupby("date"):

    daily_playlists[date] = set(
        zip(group["song"], group["artist"])
    )

# Sort chart dates
chart_dates = sorted(daily_playlists.keys())

churn_records = []

# Compare consecutive available chart dates
for i in range(1, len(chart_dates)):

    previous_date = chart_dates[i - 1]
    current_date = chart_dates[i]

    previous_songs = daily_playlists[previous_date]
    current_songs = daily_playlists[current_date]

    # New songs entering the playlist
    entries = current_songs - previous_songs

    # Songs leaving the playlist
    exits = previous_songs - current_songs

    churn_records.append({
        "date": current_date,
        "previous_chart_date": previous_date,
        "days_between_charts": (
            current_date - previous_date
        ).days,
        "new_entries": len(entries),
        "songs_exited": len(exits),
        "common_songs": len(
            previous_songs.intersection(current_songs)
        ),
        "total_changes": len(entries) + len(exits)
    })

# Create DataFrame
daily_churn = pd.DataFrame(churn_records)

# Calculate average entries and exits
print("\nAverage New Entries Per Chart Comparison:")
print(round(daily_churn["new_entries"].mean(), 2))

print("\nAverage Songs Exited Per Chart Comparison:")
print(round(daily_churn["songs_exited"].mean(), 2))

print("\nAverage Total Playlist Changes:")
print(round(daily_churn["total_changes"].mean(), 2))

print("\nTop 10 Dates with Highest Playlist Changes:")
print(
    daily_churn.sort_values(
        by="total_changes",
        ascending=False
    ).head(10).to_string(index=False)
)

# Save analysis
daily_churn.to_csv(
    "outputs/Daily_Playlist_Churn.csv",
    index=False
)

print("\nDAILY PLAYLIST CHURN ANALYSIS COMPLETED!")
print("File saved: outputs/Daily_Playlist_Churn.csv")


# STEP 24: DAILY PLAYLIST CHURN GRAPH

print("\n========== DAILY PLAYLIST CHURN GRAPH ==========")

import matplotlib.pyplot as plt
import os

os.makedirs("outputs", exist_ok=True)

# Create figure
plt.figure(figsize=(14, 6))

# Plot new entries
plt.plot(
    daily_churn["date"],
    daily_churn["new_entries"],
    label="New Entries",
    marker="o"
)

# Plot songs exited
plt.plot(
    daily_churn["date"],
    daily_churn["songs_exited"],
    label="Songs Exited",
    marker="o"
)

plt.title("Daily Playlist Churn Analysis")
plt.xlabel("Date")
plt.ylabel("Number of Songs")
plt.legend()
plt.xticks(rotation=45)

plt.tight_layout()

# Save graph
plt.savefig(
    "outputs/Daily_Playlist_Churn_Graph.png"
)

plt.show()

print("\nDAILY PLAYLIST CHURN GRAPH COMPLETED!")
print("Graph saved: outputs/Daily_Playlist_Churn_Graph.png")

# STEP 25: EXPLICIT VS NON-EXPLICIT SONGS ANALYSIS

print("\n========== EXPLICIT VS NON-EXPLICIT ANALYSIS ==========")

import pandas as pd
import os

os.makedirs("outputs", exist_ok=True)

# Get explicit status for each song
song_attributes = lifecycle_data.groupby(
    ["song", "artist"]
).agg(
    is_explicit=("is_explicit", "first"),
    average_popularity=("popularity", "mean")
).reset_index()

# Merge song attributes with lifecycle information
explicit_analysis = song_lifecycle.merge(
    song_attributes,
    on=["song", "artist"],
    how="left"
)

# Group songs by explicit status
explicit_summary = explicit_analysis.groupby(
    "is_explicit"
).agg(
    total_songs=("song", "count"),
    average_observed_days=("observed_days", "mean"),
    average_peak_position=("peak_position", "mean"),
    average_popularity=("average_popularity", "mean")
).reset_index()

# Replace True/False with readable labels
explicit_summary["content_type"] = explicit_summary[
    "is_explicit"
].map({
    True: "Explicit",
    False: "Non-Explicit"
})

print("\nExplicit vs Non-Explicit Song Analysis:")
print(
    explicit_summary[
        [
            "content_type",
            "total_songs",
            "average_observed_days",
            "average_peak_position",
            "average_popularity"
        ]
    ].round(2).to_string(index=False)
)

# Save results
explicit_summary.to_csv(
    "outputs/Explicit_Content_Analysis.csv",
    index=False
)

print("\nEXPLICIT CONTENT ANALYSIS COMPLETED!")
print("File saved: outputs/Explicit_Content_Analysis.csv")

# STEP 26: EXPLICIT CONTENT COMPARISON GRAPH

print("\n========== EXPLICIT CONTENT COMPARISON GRAPH ==========")

import matplotlib.pyplot as plt
import os

os.makedirs("outputs", exist_ok=True)

# Prepare graph data
content_labels = explicit_summary["content_type"]
song_counts = explicit_summary["total_songs"]
average_days = explicit_summary["average_observed_days"]

# Create two comparison charts
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Total songs comparison
axes[0].bar(content_labels, song_counts)
axes[0].set_title("Number of Explicit vs Non-Explicit Songs")
axes[0].set_ylabel("Number of Songs")

# Average chart days comparison
axes[1].bar(content_labels, average_days)
axes[1].set_title("Average Observed Chart Days")
axes[1].set_ylabel("Average Days")

plt.tight_layout()

# Save graph
plt.savefig(
    "outputs/Explicit_Content_Comparison.png"
)

plt.show()

print("\nEXPLICIT CONTENT GRAPH COMPLETED!")
print("Graph saved: outputs/Explicit_Content_Comparison.png")

# STEP 27: SINGLE VS ALBUM ANALYSIS

print("\n========== SINGLE VS ALBUM ANALYSIS ==========")

import pandas as pd
import os

os.makedirs("outputs", exist_ok=True)

# Get album type for every song
album_data = lifecycle_data.groupby(
    ["song", "artist"]
).agg(
    album_type=("album_type", "first"),
    total_tracks=("total_tracks", "first")
).reset_index()

# Merge with lifecycle data
album_analysis = song_lifecycle.merge(
    album_data,
    on=["song", "artist"],
    how="left"
)

# Compare single and album songs
album_summary = album_analysis.groupby(
    "album_type"
).agg(
    total_songs=("song", "count"),
    average_observed_days=("observed_days", "mean"),
    average_peak_position=("peak_position", "mean")
).reset_index()

print("\nSingle vs Album Comparison:")
print(album_summary.round(2).to_string(index=False))

# Save results
album_summary.to_csv(
    "outputs/Single_vs_Album_Analysis.csv",
    index=False
)

print("\nSINGLE VS ALBUM ANALYSIS COMPLETED!")



# STEP 28: SONG DURATION ANALYSIS

print("\n========== SONG DURATION ANALYSIS ==========")

# Get song duration
duration_data = lifecycle_data.groupby(
    ["song", "artist"]
).agg(
    duration_ms=("duration_ms", "first")
).reset_index()

# Merge with lifecycle information
duration_analysis = song_lifecycle.merge(
    duration_data,
    on=["song", "artist"],
    how="left"
)

# Convert milliseconds into minutes
duration_analysis["duration_minutes"] = (
    duration_analysis["duration_ms"] / 60000
)

# Divide songs into duration groups
duration_analysis["duration_category"] = pd.cut(
    duration_analysis["duration_minutes"],
    bins=[0, 2.5, 3.5, float("inf")],
    labels=["Short", "Medium", "Long"],
    include_lowest=True
)

# Calculate average lifecycle
duration_summary = duration_analysis.groupby(
    "duration_category",
    observed=False
).agg(
    total_songs=("song", "count"),
    average_duration=("duration_minutes", "mean"),
    average_observed_days=("observed_days", "mean")
).reset_index()

print("\nDuration vs Chart Retention:")
print(duration_summary.round(2).to_string(index=False))

# Correlation
correlation = duration_analysis[
    ["duration_minutes", "observed_days"]
].corr().iloc[0, 1]

print("\nDuration and Observed Days Correlation:", round(correlation, 3))

duration_summary.to_csv(
    "outputs/Duration_Analysis.csv",
    index=False
)

print("\nDURATION ANALYSIS COMPLETED!")

# STEP 29: ALBUM SIZE ANALYSIS

print("\n========== ALBUM SIZE ANALYSIS ==========")

album_size_data = album_analysis.copy()

# Remove missing and invalid track counts
album_size_data = album_size_data[
    album_size_data["total_tracks"] > 0
].copy()

# Divide albums by number of tracks
album_size_data["album_size_category"] = pd.cut(
    album_size_data["total_tracks"],
    bins=[0, 1, 5, 10, float("inf")],
    labels=["Single Track", "Small Album", "Medium Album", "Large Album"]
)

# Calculate average observed days
album_size_summary = album_size_data.groupby(
    "album_size_category",
    observed=False
).agg(
    total_songs=("song", "count"),
    average_tracks=("total_tracks", "mean"),
    average_observed_days=("observed_days", "mean")
).reset_index()

print("\nAlbum Size vs Song Retention:")
print(album_size_summary.round(2).to_string(index=False))

album_size_summary.to_csv(
    "outputs/Album_Size_Analysis.csv",
    index=False
)

print("\nALBUM SIZE ANALYSIS COMPLETED!")

# STEP 30: POPULARITY VS LIFECYCLE ANALYSIS

print("\n========== POPULARITY VS LIFECYCLE ANALYSIS ==========")

popularity_data = lifecycle_data.groupby(
    ["song", "artist"]
).agg(
    average_popularity=("popularity", "mean"),
    maximum_popularity=("popularity", "max")
).reset_index()

# Merge with lifecycle information
popularity_analysis = song_lifecycle.merge(
    popularity_data,
    on=["song", "artist"],
    how="left"
)

# Calculate correlation
popularity_correlation = popularity_analysis[
    ["average_popularity", "observed_days"]
].corr().iloc[0, 1]

print("\nAverage Popularity vs Observed Days Correlation:")
print(round(popularity_correlation, 3))

print("\nTop 10 Songs by Average Popularity:")
print(
    popularity_analysis.sort_values(
        by="average_popularity",
        ascending=False
    )[
        ["song", "artist", "average_popularity", "observed_days"]
    ].head(10).to_string(index=False)
)

popularity_analysis.to_csv(
    "outputs/Popularity_Lifecycle_Analysis.csv",
    index=False
)

print("\nPOPULARITY LIFECYCLE ANALYSIS COMPLETED!")

# STEP 31: FINAL ANALYSIS GRAPHS

print("\n========== FINAL ANALYSIS GRAPHS ==========")

import matplotlib.pyplot as plt
import os

os.makedirs("outputs", exist_ok=True)

# Graph 1: Single vs Album
plt.figure(figsize=(9, 5))
plt.bar(
    album_summary["album_type"].astype(str),
    album_summary["average_observed_days"]
)
plt.title("Average Chart Life: Single vs Album")
plt.xlabel("Album Type")
plt.ylabel("Average Observed Days")
plt.tight_layout()
plt.savefig("outputs/Single_vs_Album_Graph.png")
plt.show()

# Graph 2: Duration vs Observed Days
plt.figure(figsize=(9, 5))
plt.scatter(
    duration_analysis["duration_minutes"],
    duration_analysis["observed_days"]
)
plt.title("Song Duration vs Chart Retention")
plt.xlabel("Duration (Minutes)")
plt.ylabel("Observed Days")
plt.tight_layout()
plt.savefig("outputs/Duration_vs_Retention.png")
plt.show()

# Graph 3: Popularity vs Observed Days
plt.figure(figsize=(9, 5))
plt.scatter(
    popularity_analysis["average_popularity"],
    popularity_analysis["observed_days"]
)
plt.title("Popularity vs Chart Retention")
plt.xlabel("Average Popularity")
plt.ylabel("Observed Days")
plt.tight_layout()
plt.savefig("outputs/Popularity_vs_Lifecycle.png")
plt.show()

print("\nALL FINAL ANALYSIS GRAPHS COMPLETED!")




















