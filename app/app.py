import streamlit as st
import pickle
import requests

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="CineMatch AI",
    page_icon="🎬",
    layout="wide"
)

# ---------------- LOAD MODELS ----------------

movies = pickle.load(open('models/movie_list.pkl', 'rb'))
similarity = pickle.load(open('models/similarity.pkl', 'rb'))

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

html, body, [class*="css"] {
    background-color: #0B0F1A;
    color: white;
    font-family: 'Segoe UI';
}

/* HERO TITLE */

.hero-title {
    font-size: 60px;
    font-weight: bold;
    text-align: center;
    color: #E50914;
    margin-top: 20px;
}

.hero-subtitle {
    text-align: center;
    font-size: 20px;
    color: #BBBBBB;
    margin-bottom: 40px;
}

/* MOVIE CARD */

.movie-card {
    background: #161B22;
    padding: 15px;
    border-radius: 20px;
    text-align: center;
    transition: 0.3s ease;
    box-shadow: 0px 4px 20px rgba(0,0,0,0.4);
    min-height: 650px;
}

.movie-card:hover {
    transform: scale(1.03);
}

/* BUTTON */

.stButton>button {
    background: linear-gradient(90deg, #E50914, #ff4b5c);
    color: white;
    border: none;
    border-radius: 12px;
    height: 3.2em;
    width: 100%;
    font-size: 18px;
    font-weight: bold;
}

.stButton>button:hover {
    background: linear-gradient(90deg, #ff4b5c, #E50914);
}

/* SELECTBOX */

div[data-baseweb="select"] {
    background-color: #161B22;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- TMDB FETCH ----------------

def fetch_movie_details(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=YOU_API_KEY"

    response = requests.get(url)

    data = response.json()

    poster_path = data.get('poster_path')

    poster = ""

    if poster_path:
        poster = "https://image.tmdb.org/t/p/w500/" + poster_path

    rating = data.get('vote_average', 0)

    release_date = data.get('release_date', '')

    year = release_date[:4] if release_date else "N/A"

    genres = [genre['name'] for genre in data.get('genres', [])]

    overview = data.get('overview', 'No overview available.')

    return {
        "poster": poster,
        "rating": rating,
        "year": year,
        "genres": genres,
        "overview": overview
    }

# ---------------- RECOMMEND FUNCTION ----------------

def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:15]

    recommendations = []

    for i in movies_list:

        movie_data = movies.iloc[i[0]]

        movie_id = movie_data.movie_id

        details = fetch_movie_details(movie_id)

        # FILTER LOW RATED MOVIES

        if details['rating'] < selected_rating:
            continue

        recommendations.append({

            "title": movie_data.title,

            "poster": details['poster'],

            "rating": details['rating'],

            "year": details['year'],

            "genres": details['genres'],

            "overview": details['overview']
        })

        # LIMIT TO 5 MOVIES

        if len(recommendations) == 5:
            break

    return recommendations

# ---------------- HERO SECTION ----------------

st.markdown(
    "<div class='hero-title'>🎬 CineMatch AI</div>",
    unsafe_allow_html=True
)

st.markdown(
    "<div class='hero-subtitle'>Discover movies you'll actually love</div>",
    unsafe_allow_html=True
)

# ---------------- SIDEBAR ----------------

st.sidebar.title("🎥 CineMatch AI")

st.sidebar.markdown("""
### About
AI-powered movie recommendation system using:

- Content-Based Filtering
- Cosine Similarity
- TMDB API
- Streamlit UI
""")

# -------- RATING FILTER --------

selected_rating = st.sidebar.slider(
    "Minimum Rating",
    0.0,
    10.0,
    7.0
)

# ---------------- SEARCH ----------------

selected_movie = st.selectbox(
    "Search or select a movie",
    sorted(movies['title'].values)
)

# ---------------- RECOMMEND BUTTON ----------------

if st.button("✨ Show Recommendations"):

    with st.spinner("Finding best movies for you..."):

        recommendations = recommend(selected_movie)

    st.write("")

    cols = st.columns(5)

    for idx, col in enumerate(cols):

        if idx >= len(recommendations):
            break

        movie = recommendations[idx]

        with col:

            st.markdown(
                "<div class='movie-card'>",
                unsafe_allow_html=True
            )

            st.image(
    movie['poster'],
    use_container_width=True
)

            st.markdown(
                f"### {movie['title']}"
            )

            st.markdown(
                f"⭐ {movie['rating']}"
            )

            # -------- GENRE BADGES --------

            genre_html = ""

            for genre in movie['genres']:

                genre_html += f"""
                <span style="
                    background-color:#E50914;
                    padding:5px 10px;
                    border-radius:15px;
                    margin-right:5px;
                    font-size:12px;
                    color:white;
                ">
                    {genre}
                </span>
                """

            st.markdown(
                genre_html,
                unsafe_allow_html=True
            )

            st.markdown(
                f"📅 {movie['year']}"
            )

            st.caption(
                "Recommended because of similar genres, cast, and storyline."
            )

            with st.expander("📖 Overview"):

                st.write(movie['overview'])

            st.markdown(
                "</div>",
                unsafe_allow_html=True
            )

# ---------------- FOOTER ----------------

st.write("")
st.write("")

st.markdown(
    "<center>Built with ❤️ using Streamlit & Machine Learning</center>",
    unsafe_allow_html=True
)