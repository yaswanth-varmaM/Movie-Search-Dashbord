import streamlit as st
import requests

st.set_page_config(page_title="Movie Search", page_icon="🎬", layout="wide")

st.title("🎬 Movie Search Dashboard")

# --- Secure API Key Handling ---
try:
    SECRET_KEY = st.secrets["OMDB_API_KEY"]
except:
    SECRET_KEY = ""

st.sidebar.title("⚙️ Settings")
api_key = st.sidebar.text_input("OMDb API Key:", value=SECRET_KEY, type="password")

# Test button
if st.sidebar.button(" Test API Key"):
    if not api_key:
        st.sidebar.error("❌ Key is blank!")
    else:
        test = requests.get(f"http://www.omdbapi.com/?t=Inception&apikey={api_key.strip()}", timeout=10)
        if test.json().get("Response") == "True":
            st.sidebar.success("✅ Key is VALID!")
        else:
            st.sidebar.error(f"❌ INVALID: {test.json().get('Error')}")

# --- Main Search Section ---
query = st.text_input("🔍 Search for any movie:", placeholder="e.g., Inception, Avatar, Batman")

if st.button("🎬 Search Movie", type="primary"):
    if not query:
        st.warning("⚠️ Please enter a movie name.")
    elif not api_key:
        st.error("🚨 API Key is missing! Please add it in the sidebar.")
    else:
        with st.spinner(f"Searching for '{query}'..."):
            try:
                # Search
                search_params = {'s': query.strip(), 'apikey': api_key.strip(), 'type': 'movie'}
                response = requests.get("http://www.omdbapi.com/", params=search_params, timeout=10)
                data = response.json()
                
                if data.get("Response") == "True":
                    movies = data.get("Search", [])
                    st.success(f"✅ Found {len(movies)} movies!")
                    
                    movie_options = {f"{m['Title']} ({m.get('Year', 'Unknown')})": m['imdbID'] for m in movies}
                    selected_movie = st.selectbox("👇 Select a movie:", list(movie_options.keys()))
                    selected_id = movie_options[selected_movie]
                    
                    # Details
                    with st.spinner("Loading details..."):
                        detail_params = {'i': selected_id, 'apikey': api_key.strip(), 'plot': 'full'}
                        detail_data = requests.get("http://www.omdbapi.com/", params=detail_params, timeout=10).json()
                    
                    if detail_data.get("Response") == "True":
                        col1, col2 = st.columns([1, 3])
                        with col1:
                            if detail_data.get('Poster') and detail_data['Poster'] != 'N/A':
                                # ✅ FIXED: use_container_width instead of use_column_width
                                st.image(detail_data['Poster'], use_container_width=True)
                            else:
                                st.info("No poster available")
                        
                        with col2:
                            st.header(f"{detail_data['Title']} ({detail_data['Year']})")
                            m1, m2, m3 = st.columns(3)
                            m1.metric("⭐ IMDb", f"{detail_data.get('imdbRating', 'N/A')}/10")
                            m2.metric("🕒 Runtime", detail_data.get('Runtime', 'N/A'))
                            m3.metric("🎭 Genre", detail_data.get('Genre', 'N/A'))
                            
                            st.subheader("📖 Plot")
                            st.write(detail_data.get('Plot', 'N/A'))
                            st.markdown(f"**🎥 Director:** {detail_data.get('Director', 'N/A')}")
                            st.markdown(f"**🌟 Actors:** {detail_data.get('Actors', 'N/A')}")
                            
                            if detail_data.get('Ratings'):
                                st.subheader("📊 Ratings")
                                for r in detail_data['Ratings']:
                                    st.write(f"**{r['Source']}:** {r['Value']}")
                    else:
                        st.error(f"❌ Detail Error: {detail_data.get('Error')}")
                else:
                    st.error(f"❌ Search Error: {data.get('Error')}")
            except Exception as e:
                st.error(f"❌ Connection Error: {e}")

st.divider()
st.caption("Powered by OMDb API | Built with Streamlit By Yaswanth Varma 🌈")
