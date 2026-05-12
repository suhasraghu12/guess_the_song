# import streamlit as st
# import random
# from fuzzywuzzy import fuzz
# import requests
# from requests.adapters import HTTPAdapter
# from urllib3.util.retry import Retry
# import logging

# # ---------------------------------------------------
# # LOGGING
# # ---------------------------------------------------

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s - %(levelname)s - %(message)s"
# )

# # ---------------------------------------------------
# # STREAMLIT CONFIG
# # ---------------------------------------------------

# st.set_page_config(
#     page_title="🎧 Song Guesser",
#     page_icon="🎵",
#     layout="centered"
# )

# # ---------------------------------------------------
# # LANGUAGES
# # ---------------------------------------------------

# LANGUAGES = [
#     "English",
#     "Hindi",
#     "Tamil",
#     "Telugu",
#     "Kannada",
#     "Malayalam"
# ]

# # ---------------------------------------------------
# # REQUEST SESSION
# # ---------------------------------------------------

# def get_session():

#     session = requests.Session()

#     retry = Retry(
#         total=5,
#         connect=5,
#         read=5,
#         backoff_factor=0.3,
#         status_forcelist=[500, 502, 503, 504]
#     )

#     adapter = HTTPAdapter(
#         max_retries=retry
#     )

#     session.mount("http://", adapter)
#     session.mount("https://", adapter)

#     session.headers.update({
#         "User-Agent": "Mozilla/5.0"
#     })

#     return session

# # ---------------------------------------------------
# # FETCH TRACKS
# # ---------------------------------------------------

# @st.cache_data(ttl=3600)
# def fetch_tracks(language):

#     session = get_session()

#     all_tracks = []

#     try:

#         SEARCH_TERMS = {

#             "English": "top english songs",

#             "Hindi": "bollywood hits",

#             "Tamil": "tamil hits",

#             "Telugu": "telugu hits",

#             "Kannada": "kannada hits",

#             "Malayalam": "malayalam hits"
#         }

#         search_term = SEARCH_TERMS.get(
#             language,
#             f"{language} songs"
#         )

#         logging.info(
#             f"Searching iTunes for: {search_term}"
#         )

#         response = session.get(
#             "https://itunes.apple.com/search",
#             params={
#                 "term": search_term,
#                 "media": "music",
#                 "entity": "song",
#                 "limit": 50
#             },
#             timeout=20
#         )

#         response.raise_for_status()

#         data = response.json()

#         tracks = data.get("results", [])

#         logging.info(
#             f"iTunes returned {len(tracks)} tracks"
#         )

#         for track in tracks:

#             try:

#                 preview_url = track.get(
#                     "previewUrl"
#                 )

#                 if not preview_url:
#                     continue

#                 track_data = {

#                     "name": track.get(
#                         "trackName",
#                         "Unknown Song"
#                     ),

#                     "artist": track.get(
#                         "artistName",
#                         "Unknown Artist"
#                     ),

#                     "preview_url": preview_url,

#                     "image_url": (
#                         track.get(
#                             "artworkUrl100",
#                             ""
#                         ).replace(
#                             "100x100",
#                             "500x500"
#                         )
#                         if track.get(
#                             "artworkUrl100"
#                         )
#                         else None
#                     )
#                 }

#                 all_tracks.append(track_data)

#             except Exception as e:

#                 logging.warning(
#                     f"Track parse failed: {e}"
#                 )

#         logging.info(
#             f"Loaded {len(all_tracks)} tracks"
#         )

#     except Exception as e:

#         logging.error(
#             f"iTunes fetch failed: {e}"
#         )

#         st.error(
#             f"iTunes fetch failed: {e}"
#         )

#     return all_tracks

# # ---------------------------------------------------
# # HTML AUDIO PLAYER
# # ---------------------------------------------------

# def render_audio_player(audio_url):

#     audio_html = f"""
#     <audio controls autoplay style="width:100%;">
#         <source src="{audio_url}" type="audio/mp4">
#         Your browser does not support audio.
#     </audio>
#     """

#     st.markdown(
#         audio_html,
#         unsafe_allow_html=True
#     )

# # ---------------------------------------------------
# # FUZZY MATCH
# # ---------------------------------------------------

# def check_guess(
#     guess,
#     actual_name
# ):

#     clean_actual = (
#         actual_name
#         .split("(")[0]
#         .split("-")[0]
#         .strip()
#         .lower()
#     )

#     clean_guess = (
#         guess
#         .strip()
#         .lower()
#     )

#     score = fuzz.ratio(
#         clean_guess,
#         clean_actual
#     )

#     partial_score = fuzz.partial_ratio(
#         clean_guess,
#         clean_actual
#     )

#     return (
#         score >= 80
#         or partial_score >= 90
#     )

# # ---------------------------------------------------
# # SESSION STATE
# # ---------------------------------------------------

# if "score" not in st.session_state:
#     st.session_state.score = 0

# if "attempts" not in st.session_state:
#     st.session_state.attempts = 0

# if "current_song" not in st.session_state:
#     st.session_state.current_song = None

# if "game_active" not in st.session_state:
#     st.session_state.game_active = False

# if "guess_result" not in st.session_state:
#     st.session_state.guess_result = None

# # ---------------------------------------------------
# # TITLE
# # ---------------------------------------------------

# st.title("🎧 iTunes Song Guesser")

# # ---------------------------------------------------
# # SIDEBAR
# # ---------------------------------------------------

# with st.sidebar:

#     st.header("⚙️ Configuration")

#     selected_language = st.selectbox(
#         "Select Language",
#         LANGUAGES
#     )

#     st.divider()

#     st.metric(
#         "Score",
#         f"{st.session_state.score}"
#         f" / "
#         f"{st.session_state.attempts}"
#     )

#     if st.button("Reset Game"):

#         st.session_state.score = 0
#         st.session_state.attempts = 0
#         st.session_state.current_song = None
#         st.session_state.game_active = False
#         st.session_state.guess_result = None

#         st.rerun()

# # ---------------------------------------------------
# # LOAD TRACKS
# # ---------------------------------------------------

# with st.spinner(
#     f"Loading {selected_language} songs..."
# ):

#     tracks = fetch_tracks(
#         selected_language
#     )

# st.success(
#     f"Loaded {len(tracks)} songs"
# )

# # ---------------------------------------------------
# # EMPTY CHECK
# # ---------------------------------------------------

# if not tracks:

#     st.error(
#         "No songs found."
#     )

#     st.stop()

# # ---------------------------------------------------
# # START GAME
# # ---------------------------------------------------

# if not st.session_state.game_active:

#     if st.button(
#         "🎲 Play a Song!",
#         type="primary",
#         use_container_width=True
#     ):

#         st.session_state.current_song = (
#             random.choice(tracks)
#         )

#         st.session_state.game_active = True

#         st.session_state.guess_result = None

#         st.rerun()

# # ---------------------------------------------------
# # GAMEPLAY
# # ---------------------------------------------------

# if (
#     st.session_state.game_active
#     and st.session_state.current_song
# ):

#     song = st.session_state.current_song

#     st.write(
#         "## 🎵 Guess This Song"
#     )

#     # ------------------------------------------------
#     # DIRECT BROWSER AUDIO STREAM
#     # ------------------------------------------------

#     render_audio_player(
#         song["preview_url"]
#     )

#     # ------------------------------------------------
#     # GUESS FORM
#     # ------------------------------------------------

#     if st.session_state.guess_result is None:

#         with st.form("guess_form"):

#             guess = st.text_input(
#                 "Enter song title"
#             )

#             submit = st.form_submit_button(
#                 "Submit Guess"
#             )

#             if submit and guess:

#                 correct = check_guess(
#                     guess,
#                     song["name"]
#                 )

#                 st.session_state.attempts += 1

#                 if correct:

#                     st.session_state.score += 1

#                     st.session_state.guess_result = (
#                         "correct"
#                     )

#                 else:

#                     st.session_state.guess_result = (
#                         "incorrect"
#                     )

#                 st.rerun()

#     # ------------------------------------------------
#     # RESULT
#     # ------------------------------------------------

#     else:

#         if (
#             st.session_state.guess_result
#             == "correct"
#         ):

#             st.success("🎉 Correct!")

#         else:

#             st.error("❌ Incorrect!")

#         st.write(
#             "## Song Details"
#         )

#         col1, col2 = st.columns([1, 3])

#         with col1:

#             if song["image_url"]:

#                 st.image(
#                     song["image_url"],
#                     use_container_width=True
#                 )

#         with col2:

#             st.subheader(
#                 song["name"]
#             )

#             st.write(
#                 f"Artist: {song['artist']}"
#             )

#         if st.button(
#             "Next Song ⏭️",
#             use_container_width=True
#         ):

#             st.session_state.game_active = False
#             st.session_state.guess_result = None

#             st.rerun()

# Production-Ready iTunes Song Guesser (Streamlit)


# Production-Ready iTunes Song Guesser (Streamlit)


import streamlit as st
import random
from fuzzywuzzy import fuzz
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import logging
import html

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="🎧 Song Guesser",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------

st.markdown(
    """
    <style>

    .main {
        background-color: #050816;
    }

    .title-text {
        font-size: 3rem;
        font-weight: 800;
        color: white;
        margin-bottom: 0.5rem;
    }

    .subtitle-text {
        color: #94a3b8;
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    .glass-card {
        background: rgba(255,255,255,0.05);
        padding: 1.5rem;
        border-radius: 20px;
        border: 1px solid rgba(255,255,255,0.08);
        backdrop-filter: blur(12px);
    }

    .song-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: white;
    }

    .song-artist {
        color: #94a3b8;
        font-size: 1rem;
    }

    .metric-card {
        background: linear-gradient(135deg, #111827, #1f2937);
        padding: 1rem;
        border-radius: 18px;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.06);
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #22c55e;
    }

    .metric-label {
        color: #9ca3af;
        font-size: 0.9rem;
    }

    audio {
        width: 100%;
        border-radius: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------
# LOGGING
# ---------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ---------------------------------------------------
# LANGUAGES
# ---------------------------------------------------

LANGUAGES = [
    "English",
    "Hindi",
    "Tamil",
    "Telugu",
    "Kannada",
    "Malayalam"
]

# ---------------------------------------------------
# SEARCH TERMS
# ---------------------------------------------------

SEARCH_TERMS = {
    "English": "top english songs",
    "Hindi": "bollywood hits",
    "Tamil": "tamil hits",
    "Telugu": "telugu hits",
    "Kannada": "kannada hits",
    "Malayalam": "malayalam hits"
}

# ---------------------------------------------------
# REQUEST SESSION
# ---------------------------------------------------


def get_session():

    session = requests.Session()

    retry = Retry(
        total=5,
        connect=5,
        read=5,
        backoff_factor=0.3,
        status_forcelist=[500, 502, 503, 504]
    )

    adapter = HTTPAdapter(
        max_retries=retry
    )

    session.mount("http://", adapter)
    session.mount("https://", adapter)

    session.headers.update({
        "User-Agent": "Mozilla/5.0"
    })

    return session

# ---------------------------------------------------
# FETCH TRACKS
# ---------------------------------------------------


@st.cache_data(ttl=3600)
def fetch_tracks(language):

    session = get_session()

    all_tracks = []

    try:

        search_term = SEARCH_TERMS.get(
            language,
            f"{language} songs"
        )

        logging.info(
            f"Searching iTunes for: {search_term}"
        )

        response = session.get(
            "https://itunes.apple.com/search",
            params={
                "term": search_term,
                "media": "music",
                "entity": "song",
                "limit": 100
            },
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        tracks = data.get("results", [])

        seen_tracks = set()

        for track in tracks:

            try:

                preview_url = track.get(
                    "previewUrl"
                )

                track_name = track.get(
                    "trackName",
                    "Unknown Song"
                )

                artist_name = track.get(
                    "artistName",
                    "Unknown Artist"
                )

                unique_key = (
                    track_name.lower().strip(),
                    artist_name.lower().strip()
                )

                # REMOVE DUPLICATES
                if unique_key in seen_tracks:
                    continue

                seen_tracks.add(unique_key)

                if not preview_url:
                    continue

                track_data = {
                    "name": track_name,
                    "artist": artist_name,
                    "preview_url": preview_url,
                    "image_url": (
                        track.get(
                            "artworkUrl100",
                            ""
                        ).replace(
                            "100x100",
                            "600x600"
                        )
                        if track.get(
                            "artworkUrl100"
                        )
                        else None
                    )
                }

                all_tracks.append(track_data)

            except Exception as e:

                logging.warning(
                    f"Track parsing failed: {e}"
                )

        logging.info(
            f"Loaded {len(all_tracks)} unique tracks"
        )

    except Exception as e:

        logging.error(
            f"iTunes fetch failed: {e}"
        )

        st.error(
            f"iTunes fetch failed: {e}"
        )

    return all_tracks

# ---------------------------------------------------
# AUDIO PLAYER
# ---------------------------------------------------




# ---------------------------------------------------
# GUESS CHECK
# ---------------------------------------------------


def check_guess(guess, actual_name):

    clean_actual = (
        actual_name
        .split("(")[0]
        .split("-")[0]
        .strip()
        .lower()
    )

    clean_guess = (
        guess
        .strip()
        .lower()
    )

    score = fuzz.ratio(
        clean_guess,
        clean_actual
    )

    partial_score = fuzz.partial_ratio(
        clean_guess,
        clean_actual
    )

    return (
        score >= 80
        or partial_score >= 90
    )

# ---------------------------------------------------
# SESSION STATE
# ---------------------------------------------------

if "score" not in st.session_state:
    st.session_state.score = 0

if "attempts" not in st.session_state:
    st.session_state.attempts = 0

if "current_song" not in st.session_state:
    st.session_state.current_song = None

if "game_active" not in st.session_state:
    st.session_state.game_active = False

if "guess_result" not in st.session_state:
    st.session_state.guess_result = None

if "used_songs" not in st.session_state:
    st.session_state.used_songs = []

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

with st.sidebar:

    st.markdown("## ⚙️ Configuration")

    selected_language = st.selectbox(
        "Select Language",
        LANGUAGES
    )

    st.markdown("---")

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">
                {st.session_state.score}
            </div>
            <div class="metric-label">
                Correct Guesses
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">
                {st.session_state.attempts}
            </div>
            <div class="metric-label">
                Total Attempts
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    accuracy = 0

    if st.session_state.attempts > 0:
        accuracy = round(
            (
                st.session_state.score
                /
                st.session_state.attempts
            ) * 100,
            1
        )

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">
                {accuracy}%
            </div>
            <div class="metric-label">
                Accuracy
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button(
        "🔄 Reset Game",
        use_container_width=True
    ):

        st.session_state.score = 0
        st.session_state.attempts = 0
        st.session_state.current_song = None
        st.session_state.game_active = False
        st.session_state.guess_result = None
        st.session_state.used_songs = []

        st.rerun()

# ---------------------------------------------------
# HEADER
# ---------------------------------------------------

st.markdown(
    """
    <div class="title-text">
        🎧 iTunes Song Guesser
    </div>
    <div class="subtitle-text">
        Listen to the preview and guess the song title.
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------
# LOAD TRACKS
# ---------------------------------------------------

with st.spinner(
    f"Loading {selected_language} songs..."
):

    tracks = fetch_tracks(
        selected_language
    )

# ---------------------------------------------------
# TRACK COUNT
# ---------------------------------------------------

st.success(
    f"Loaded {len(tracks)} unique playable songs"
)

# ---------------------------------------------------
# EMPTY CHECK
# ---------------------------------------------------

if not tracks:

    st.error(
        "No songs found."
    )

    st.stop()

# ---------------------------------------------------
# SONG SELECTION
# ---------------------------------------------------


def get_next_song(all_tracks, used_tracks):

    remaining_tracks = [
        track
        for track in all_tracks
        if track["preview_url"] not in used_tracks
    ]

    if not remaining_tracks:

        st.session_state.used_songs = []

        remaining_tracks = all_tracks

    selected = random.choice(
        remaining_tracks
    )

    st.session_state.used_songs.append(
        selected["preview_url"]
    )

    return selected

# ---------------------------------------------------
# START GAME
# ---------------------------------------------------

if not st.session_state.game_active:

    if st.button(
        "🎲 Play Random Song",
        type="primary",
        use_container_width=True
    ):

        st.session_state.current_song = (
            get_next_song(
                tracks,
                st.session_state.used_songs
            )
        )

        st.session_state.game_active = True

        st.session_state.guess_result = None

        st.rerun()

# ---------------------------------------------------
# FORCE AUDIO REFRESH
# ---------------------------------------------------


def render_audio_player(audio_url, key_suffix=""):

    safe_url = html.escape(audio_url)

    audio_html = f"""
    <audio controls autoplay style="width:100%;" key="{key_suffix}">
        <source src="{safe_url}" type="audio/mp4">
        Your browser does not support audio.
    </audio>
    """

    st.markdown(
        audio_html,
        unsafe_allow_html=True
    )

# ---------------------------------------------------
# GAMEPLAY
# ---------------------------------------------------

if (
    st.session_state.game_active
    and st.session_state.current_song
):

    song = st.session_state.current_song

    st.markdown(
        '<div class="glass-card">',
        unsafe_allow_html=True
    )

    st.markdown(
        "## 🎵 Guess This Song"
    )

    render_audio_player(
        song["preview_url"],
        key_suffix=song["preview_url"]
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ------------------------------------------------
    # GUESS FORM
    # ------------------------------------------------

    if st.session_state.guess_result is None:

        with st.form("guess_form"):

            guess = st.text_input(
                "Enter song title",
                placeholder="Type your guess here..."
            )

            col1, col2 = st.columns(2)

            with col1:

                submit = st.form_submit_button(
                    "✅ Submit Guess",
                    use_container_width=True
                )

            with col2:

                skip = st.form_submit_button(
                    "⏭️ Skip Song",
                    use_container_width=True
                )

            if submit and guess:

                correct = check_guess(
                    guess,
                    song["name"]
                )

                st.session_state.attempts += 1

                if correct:

                    st.session_state.score += 1

                    st.session_state.guess_result = (
                        "correct"
                    )

                else:

                    st.session_state.guess_result = (
                        "incorrect"
                    )

                st.rerun()

            if skip:

                st.session_state.current_song = (
                    get_next_song(
                        tracks,
                        st.session_state.used_songs
                    )
                )

                st.session_state.guess_result = None

                st.rerun()

    # ------------------------------------------------
    # RESULT
    # ------------------------------------------------

    else:

        if (
            st.session_state.guess_result
            == "correct"
        ):

            st.success("🎉 Correct Guess!")

        else:

            st.error("❌ Incorrect Guess")

        st.markdown("### Song Details")

        col1, col2 = st.columns([1, 2])

        with col1:

            if song["image_url"]:

                st.image(
                    song["image_url"],
                    use_container_width=True
                )

        with col2:

            st.markdown(
                f'<div class="song-title">{song["name"]}</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="song-artist">{song["artist"]}</div>',
                unsafe_allow_html=True
            )

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button(
            "🎵 Next Song",
            use_container_width=True,
            type="primary"
        ):

            st.session_state.current_song = (
                get_next_song(
                    tracks,
                    st.session_state.used_songs
                )
            )

            st.session_state.guess_result = None

            st.rerun()

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )
