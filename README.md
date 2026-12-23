# Movie Recommendation System

A Streamlit app that recommends five movies with a precomputed similarity model. Movie posters are loaded from The Movie Database (TMDB) when an API key is configured; recommendations still work without a key.

## Requirements

- Python 3.10 or newer
- The included `movies.pkl` and `similarity.pkl` files
- Optional: a TMDB API key if you want posters

## Install and run

From the project folder, create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed by Streamlit, usually `http://localhost:8501`.

## Optional movie posters

Set `TMDB_API_KEY` in your environment before starting the app, or add this to `.streamlit/secrets.toml`:

```toml
TMDB_API_KEY = "your-key"
```

Without the key, the app skips poster requests and shows the recommendations with a “No poster available” message. Poster lookups are cached for 24 hours to reduce repeated requests.

## How it works

1. Select a movie from the catalog.
2. The app uses the precomputed similarity scores to find the closest titles.
3. The five recommended titles and available posters are displayed.

The model files are already included in this repository, so a separate dataset download or model-training step is not required to run the app.
