import streamlit as st
import pickle
import requests
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
try:
    with (BASE_DIR / "movies.pkl").open("rb") as movies_file:
        movies_df = pickle.load(movies_file)
    with (BASE_DIR / "similarity.pkl").open("rb") as similarity_file:
        similarity = pickle.load(similarity_file)
except (OSError, pickle.UnpicklingError, EOFError) as error:
    st.error(f"Unable to load recommendation files. Build the local model artifacts first. {error}")
    st.stop()

if len(movies_df) != len(similarity):
    st.error("The movie catalog and similarity data have different sizes. Rebuild the model files.")
    st.stop()

def load_api_key():
    """Read the optional TMDB key without requiring a secrets file."""
    key = os.environ.get("TMDB_API_KEY", "").strip()
    if key:
        return key
    try:
        return str(st.secrets.get("TMDB_API_KEY", "")).strip()
    except Exception:
        # Streamlit raises when no secrets file is configured; posters are optional.
        return ""


API_KEY = load_api_key()


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_posters(movie_id):
    if not API_KEY:
        return None  # avoid making a doomed request
    try:
        response = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": API_KEY, "language": "en-US"},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict) and isinstance(data.get("poster_path"), str) and data["poster_path"]:
            return "https://image.tmdb.org/t/p/w500" + data["poster_path"]
    except (requests.exceptions.RequestException, ValueError):
        # st.warning(f"Could not fetch poster: {e}")
        pass
    return None

def recommend(movie):
    """Return up to five other titles, using row positions in the similarity matrix."""
    titles = movies_df["title"].tolist()
    try:
        movie_index = titles.index(movie)
    except ValueError:
        return [], []

    row = similarity[movie_index]
    ranked = sorted(
        (index for index in range(len(row)) if index != movie_index),
        key=lambda index: row[index],
        reverse=True,
    )[:5]
    recommended = [titles[index] for index in ranked]
    posters = [fetch_posters(movies_df.iloc[index].movie_id) for index in ranked]
    return recommended, posters

st.title('Movie Recommender System')

selected_movie_name = st.selectbox('Select a movie', movies_df['title'].values)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)
    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.header(name)
            if poster:
                st.image(poster)
            else:
                st.write("No poster available")
