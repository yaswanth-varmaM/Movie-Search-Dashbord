import streamlit as st
import requests

st.set_page_config(page_title="Movie Search", page_icon="🎬", layout="wide")

st.title("🎬 Movie Search Dashboard")

# --- Secure API Key Handling ---
# Tries to get the key from Streamlit Secrets first, otherwise uses a fallback
try:
    API_KEY = st.secrets["OMDB_API_KEY"]
except:
    API_KEY = "" # Will prompt user if not set in secrets

st.sidebar.title("⚙️ Settings")
api_key = st.sidebar.text_input("OMDb API Key:", value=API_KEY, type="password")

if not api_key:
    st.sidebar.warning("⚠️ Please enter your API key in the sidebar or set it in Secrets.")

# --- Main Search Section ---
query = st.text_input("🔍 Search for any movie:", placeholder="e.g., Inception, Avatar, Batman, Iron Man")

if st.button("🎬 Search Movie", type="primary"):
    if not query:
        st.warning("⚠️ Please enter a movie name to search.")
    elif not api_key:
        st.warning("⚠️ Please enter your API key in the sidebar.")
    else:
        with st.spinner(f"Searching for '{query}'..."):
            search_url = "http://www.omdbapi.com/"
            search_params = {
                's': query.strip(),
                'apikey': api_key.strip(),
                'type': 'movie'
            }
            
            try:
                response = requests.get(search_url, params=search_params, timeout=10)
                data = response.json()
                
                if data.get("Response") == "True":
                    movies = data.get("Search", [])
                    st.success(f"✅ Found {len(movies)} movies matching '{query}'!")
                    
                    movie_options = {}
                    for movie in movies:
                        year = movie.get('Year', 'Unknown')
                        movie_options[f"{movie['Title']} ({year})"] = movie['imdbID']
                    
                    st.divider()
                    selected_movie = st.selectbox("👇 Select a movie to see full details:", list(movie_options.keys()))
                    selected_imdb_id = movie_options[selected_movie]
                    
                    with st.spinner("Loading full movie details..."):
                        detail_params = {
                            'i': selected_imdb_id,
                            'apikey': api_key.strip(),
                            'plot': 'full'
                        }
                        detail_response = requests.get(search_url, params=detail_params, timeout=10)
                        detail_data = detail_response.json()
                    
                    if detail_data.get("Response") == "True":
                        col1, col2 = st.columns([1, 3])
                        
                        with col1:
                            poster = detail_data.get('Poster')
                            if poster and poster != 'N/A':
                                st.image(poster, use_column_width=True)
                            else:
                                st.info("No poster available")
                        
                        with col2:
                            st.header(f"{detail_data['Title']} ({detail_data['Year']})")
                            
                            m1, m2, m3 = st.columns(3)
                            m1.metric("⭐ IMDb", f"{detail_data.get('imdbRating', 'N/A')}/10")
                            m2.metric("🕒 Runtime", detail_data.get('Runtime', 'N/A'))
                            m3.metric("🎭 Genre", detail_data.get('Genre', 'N/A'))
                            
                            st.subheader("📖 Plot")
                            st.write(detail_data.get('Plot', 'No plot available'))
                            st.markdown(f"**🎥 Director:** {detail_data.get('Director', 'N/A')}")
                            st.markdown(f"**🌟 Actors:** {detail_data.get('Actors', 'N/A')}")
                            
                            ratings = detail_data.get('Ratings', [])
                            if ratings:
                                st.subheader("📊 Ratings")
                                for rating in ratings:
                                    st.write(f"**{rating['Source']}:** {rating['Value']}")
                    else:
                        st.error(f"❌ Could not load details: {detail_data.get('Error')}")
                else:
                    st.error(f"❌ Search failed: {data.get('Error', 'Unknown error')}")
            except Exception as e:
                st.error(f"❌ An error occurred: {e}")

st.divider()
st.caption("Powered by OMDb API | Built with Streamlit By Yaswanth Varma")