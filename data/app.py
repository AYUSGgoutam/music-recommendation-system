import streamlit as st
import requests

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Music Recommendation",
    page_icon="🎵",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# =====================================
# CSS DESIGN
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #121212;
    color: white;
}

h1 {
    color: #1DB954;
}

h2, h3 {
    color: white;
}

.stButton > button {
    background-color: #1DB954;
    color: white;
    border: none;
    border-radius: 25px;
    padding: 10px 25px;
    font-weight: bold;
}

[data-testid="stSidebar"] {
    background-color: #181818;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 15px;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# API REQUEST FUNCTION
# =====================================

def api_request(endpoint, params=None):

    try:

        response = requests.get(
            f"{API_URL}/{endpoint}",
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:

        st.error(f"API Error: {e}")

        return None

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🎧 Music Recommendation")

st.sidebar.markdown("---")

st.sidebar.write(
    "Discover songs using Machine Learning"
)

st.sidebar.caption(
    "Powered by FastAPI and Cosine Similarity"
)

n = st.sidebar.slider(
    "Number of Recommendations",
    min_value=5,
    max_value=30,
    value=10
)

st.sidebar.markdown("---")

# Check backend connection

try:

    response = requests.get(
        API_URL,
        timeout=3
    )

    response.raise_for_status()

    st.sidebar.success("API Connected")

except requests.exceptions.RequestException:

    st.sidebar.error("API Disconnected")

# =====================================
# MAIN HEADER
# =====================================

st.title("🎵 Music Recommendation System")

st.caption(
    "Find music similar to your favourite songs"
)

st.divider()

# =====================================
# SONG CARD FUNCTION
# =====================================

def display_songs(songs):

    cols = st.columns(3)

    for i, song in enumerate(songs):

        with cols[i % 3]:

            with st.container(border=True):

                st.markdown("### 🎵")

                st.subheader(song["name"])

                st.write(song["artist"])

                st.caption(
                    f"Release Year: {song['year']}"
                )

                st.caption(
                    f"Popularity: {song['popularity']}"
                )

                if "mood" in song:

                    st.write(
                        f"Mood: {song['mood']}"
                    )

                if "similarity_score" in song:

                    score = song["similarity_score"]

                    st.write(
                        f"Feature Similarity: {score:.2%}"
                    )

                    st.progress(
                        float(max(0, min(1, score)))
                    )

                url = song.get(
                    "spotify_url",
                    f"https://open.spotify.com/track/{song['id']}"
                )

                st.link_button(
                    "▶ Open in Spotify",
                    url
                )

# =====================================
# SEARCH SONG
# =====================================

query = st.text_input(
    "Search your favourite song",
    placeholder="Example: Perfect, Believer, Shape of You"
)

if query.strip():

    search_result = api_request(
        "search",
        {
            "query": query,
            "limit": 30
        }
    )

    if search_result is not None:

        songs = search_result.get("songs", [])

        if not songs:

            st.warning("No songs found in dataset.")

        else:

            options = {

                (
                    f"{song['name']} - "
                    f"{song['artist']} "
                    f"({song['year']}) "
                    f"[{song['id']}]"
                ): song["id"]

                for song in songs
            }

            selected_song = st.selectbox(
                "Select your song",
                list(options.keys())
            )

            if st.button("🎧 Recommend Songs"):

                song_id = options[selected_song]

                result = api_request(
                    "recommend",
                    {
                        "song_id": song_id,
                        "n": n
                    }
                )

                if result is not None:

                    st.session_state["recommendations"] = result

            result = st.session_state.get(
                "recommendations"
            )

            if result is not None:

                st.divider()

                st.header("Recommended Songs")

                st.success(
                    f"Recommendations based on: "
                    f"{result['selected_song']}"
                )

                display_songs(
                    result["recommendations"]
                )

else:

    st.header("🔥 Popular Songs")

    result = api_request(
        "popular",
        {"n": 12}
    )

    if result is not None:

        display_songs(
            result["songs"]
        )

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "Music Recommendation System | "
    "Python • Machine Learning • FastAPI • Streamlit"
)