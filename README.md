# Music Recommendation System

Choose a song and find tracks with similar audio features. The Streamlit dashboard lets you search the catalog by title or artist, choose a particular recording, and open the suggested tracks in Spotify.

## How recommendations work

The FastAPI service loads the track catalog and its precomputed feature matrix from the `data/` folder. For a selected track ID, it calculates cosine similarity against the other rows, excludes the selected row, and returns the highest-scoring matches. Search results are ordered by popularity, while recommendations are ordered by feature similarity.

## Run locally

From the repository root, open a terminal with your Python environment active and start the API.

```bash
cd data
python -m pip install -r requirements.txt
python -m uvicorn api:app --port 8000
```

In a second terminal, activate the same environment and start the dashboard from the repository root.

```bash
cd data
python -m streamlit run app.py
```

Open [the dashboard](http://localhost:8501), search for a song, select the recording, then choose **Recommend Songs**. The dashboard offers 5 to 30 matches. Both the catalog and the feature matrix are included in this repository.

## Explore the code

| Entry point | What to look for |
| --- | --- |
| [Recommendation API](data/api.py) | Song and artist search, similarity ranking, and popular tracks |
| [Streamlit dashboard](data/app.py) | Search, track selection and recommendation cards |
| [Jupyter notebook](data/Music_Recommendation.ipynb) | The analysis and feature-preparation workflow |

To try the API directly, open [the local API docs](http://127.0.0.1:8000/docs). Run `GET /search` with a title or artist, copy an `id` from the response, and pass it as `song_id` to `GET /recommend`.
