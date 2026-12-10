from fastapi import FastAPI, HTTPException, Query
from sklearn.metrics.pairwise import cosine_similarity

import pandas as pd
import numpy as np
from pathlib import Path

app = FastAPI(
    title="Music Recommendation API",
    version="1.0.0"
)

ROOT = Path(__file__).resolve().parent

# Load saved dataset and features

df = pd.read_csv(
    ROOT / "cleaned_spotify_data.csv",
    dtype={"id": str}
)

song_features = np.load(
    ROOT / "song_features.npy"
)

df = df.reset_index(drop=True)

if len(df) != len(song_features):
    raise ValueError("Dataset and features size mismatch")


# Convert song into JSON-compatible data

def song_details(song):

    return {
        "id": str(song["id"]),
        "name": str(song["name"]),
        "artist": str(song["artists"]),
        "year": int(song["year"]),
        "popularity": int(song["popularity"]),
        "mood": str(song["mood"]),
        "spotify_url": f"https://open.spotify.com/track/{song['id']}"
    }


# Home API

@app.get("/")
def home():

    return {
        "message": "Music Recommendation API",
        "status": "Running Successfully",
        "total_songs": len(df)
    }


# Search songs and artists

@app.get("/search")
def search_songs(
    query: str,
    limit: int = Query(20, ge=1, le=100)
):

    result = df[
        df["name"].str.contains(
            query, case=False, regex=False, na=False
        )
        |
        df["artists"].str.contains(
            query, case=False, regex=False, na=False
        )
    ]

    result = result.nlargest(limit, "popularity")

    return {
        "total_results": len(result),
        "songs": [
            song_details(song)
            for _, song in result.iterrows()
        ]
    }


# Music Recommendation API

@app.get("/recommend")
def recommend_songs(
    song_id: str,
    n: int = Query(10, ge=1, le=50)
):

    matches = df.index[df["id"] == song_id].tolist()

    if not matches:
        raise HTTPException(
            status_code=404,
            detail="Song not found"
        )

    index = matches[0]

    scores = cosine_similarity(
        song_features[index:index + 1],
        song_features
    ).flatten()

    scores[index] = -np.inf

    indices = np.argsort(scores)[::-1][
        :min(n, len(df) - 1)
    ]

    recommendations = []

    for i in indices:

        song = song_details(df.iloc[i])

        song["similarity_score"] = round(
            float(scores[i]), 4
        )

        recommendations.append(song)

    return {
        "selected_song": str(df.iloc[index]["name"]),
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }


# Popular Songs API

@app.get("/popular")
def popular_songs(
    n: int = Query(10, ge=1, le=50)
):

    result = df.nlargest(n, "popularity")

    return {
        "songs": [
            song_details(song)
            for _, song in result.iterrows()
        ]
    }