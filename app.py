
from flask import Flask, render_template, request, make_response
import requests
import time
from functools import lru_cache
import re

app = Flask(__name__)
TMDB_API_KEY = "eabaf80859044b8be4a892906e74c524"

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"

# Cache for API responses
api_cache = {}
CACHE_DURATION = 300  # 5 minutes

def cached_api_call(url, cache_key):
    """Cache API responses to reduce external calls"""
    now = time.time()
    if cache_key in api_cache:
        data, timestamp = api_cache[cache_key]
        if now - timestamp < CACHE_DURATION:
            return data
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        api_cache[cache_key] = (data, now)
        return data
    except requests.RequestException as e:
        print(f"API Error for {url}: {e}")
        return None

def parse_search_query(query):
    """Enhanced search query parsing for movies, years, actors, and genres"""
    query = query.lower().strip()
    
    # Extract year pattern (e.g., "2023", "from 2023", "in 2023", "movies 2023")
    year_match = re.search(r'(?:from|in|year|movies?|)\s*(\d{4})', query)
    year = year_match.group(1) if year_match else None
    
    # Extract genre patterns
    genre_patterns = {
        'action': 28, 'comedy': 35, 'drama': 18, 'romance': 10749,
        'sci-fi': 878, 'science fiction': 878, 'thriller': 53,
        'horror': 27, 'adventure': 12, 'fantasy': 14, 'animation': 16,
        'crime': 80, 'documentary': 99, 'family': 10751, 'mystery': 9648,
        'war': 10752, 'western': 37
    }
    
    found_genre = None
    for genre_name, genre_id in genre_patterns.items():
        if genre_name in query:
            found_genre = genre_id
            query = query.replace(genre_name, '').strip()
            break
    
    # Remove year from the main query
    if year:
        query = re.sub(r'(?:from|in|year|movies?|)\s*\d{4}', '', query).strip()
    
    return {
        'movie_query': query,
        'year': year,
        'genre_id': found_genre
    }

def search_actor(actor_name):
    """Search for movies by actor"""
    # First, search for the actor
    actor_url = f"{BASE_URL}/search/person?api_key={TMDB_API_KEY}&query={actor_name}"
    actor_data = cached_api_call(actor_url, f"actor_{actor_name}")
    
    if not actor_data or not actor_data.get('results'):
        return []
    
    actor_id = actor_data['results'][0]['id']
    
    # Get movies featuring this actor
    movies_url = f"{BASE_URL}/discover/movie?api_key={TMDB_API_KEY}&with_cast={actor_id}&sort_by=popularity.desc"
    movies_data = cached_api_call(movies_url, f"actor_movies_{actor_id}")
    
    if not movies_data:
        return []
    
    movies = []
    for m in movies_data.get("results", [])[:20]:
        movies.append({
            "id": m["id"],
            "title": m["title"],
            "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
            "rating": round(m.get("vote_average", 0), 1),
            "overview": m.get("overview", "No description available.")[:120] + "..." if m.get("overview") else "No description available.",
            "release_date": m.get("release_date", "N/A"),
            "year": m.get("release_date", "")[:4] if m.get("release_date") else "N/A",
            "search_type": "actor",
            "actor": actor_name
        })
    
    return movies

def search_movies_by_year(year):
    """Search for movies released in a specific year"""
    url = f"{BASE_URL}/discover/movie?api_key={TMDB_API_KEY}&primary_release_year={year}&sort_by=popularity.desc"
    data = cached_api_call(url, f"year_{year}")
    
    if not data:
        return []
    
    movies = []
    for m in data.get("results", [])[:20]:
        movies.append({
            "id": m["id"],
            "title": m["title"],
            "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
            "rating": round(m.get("vote_average", 0), 1),
            "overview": m.get("overview", "No description available.")[:120] + "..." if m.get("overview") else "No description available.",
            "release_date": m.get("release_date", "N/A"),
            "year": m.get("release_date", "")[:4] if m.get("release_date") else "N/A",
            "search_type": "year",
            "search_year": year
        })
    
    return movies

def search_movies_by_genre(genre_id):
    """Search for movies by genre"""
    url = f"{BASE_URL}/discover/movie?api_key={TMDB_API_KEY}&with_genres={genre_id}&sort_by=popularity.desc"
    data = cached_api_call(url, f"genre_search_{genre_id}")
    
    if not data:
        return []
    
    # Get genre name for display
    genres_list = get_genres_cached()
    genre_name = next((g['name'] for g in genres_list if g['id'] == genre_id), "Unknown Genre")
    
    movies = []
    for m in data.get("results", [])[:20]:
        movies.append({
            "id": m["id"],
            "title": m["title"],
            "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
            "rating": round(m.get("vote_average", 0), 1),
            "overview": m.get("overview", "No description available.")[:120] + "..." if m.get("overview") else "No description available.",
            "release_date": m.get("release_date", "N/A"),
            "year": m.get("release_date", "")[:4] if m.get("release_date") else "N/A",
            "search_type": "genre",
            "genre_name": genre_name
        })
    
    return movies

def advanced_search(query):
    """Enhanced search that handles movies, actors, years, and genres"""
    parsed = parse_search_query(query)
    movie_query = parsed['movie_query']
    year = parsed['year']
    genre_id = parsed['genre_id']
    
    # If only year is specified without movie name
    if year and not movie_query:
        return search_movies_by_year(year)
    
    # If only genre is specified
    if genre_id and not movie_query and not year:
        return search_movies_by_genre(genre_id)
    
    # If it looks like an actor search (no specific movie keywords)
    actor_keywords = ['actor', 'actress', 'starring', 'with', 'featuring']
    is_actor_search = any(keyword in query.lower() for keyword in actor_keywords) or (
        not any(keyword in query.lower() for keyword in ['movie', 'film', 'show']) and 
        len(movie_query.split()) <= 3
    )
    
    if is_actor_search and movie_query:
        actor_results = search_actor(movie_query)
        if actor_results:
            return actor_results
    
    # Regular movie search with optional filters
    url = f"{BASE_URL}/search/movie?api_key={TMDB_API_KEY}&query={movie_query}"
    if year:
        url += f"&year={year}"
    
    data = cached_api_call(url, f"search_{query}")
    if not data:
        return []
    
    movies = []
    for m in data.get("results", [])[:15]:
        # Apply genre filter if specified
        if genre_id and genre_id not in m.get("genre_ids", []):
            continue
            
        # Get basic cast information for search results
        cast_names = []
        if m.get("id"):
            cast_url = f"{BASE_URL}/movie/{m['id']}/credits?api_key={TMDB_API_KEY}"
            cast_data = cached_api_call(cast_url, f"cast_{m['id']}")
            if cast_data:
                cast_names = [c["name"] for c in cast_data.get("cast", [])[:3]]
        
        search_type = "movie"
        if year:
            search_type = f"movie_year"
        if genre_id:
            search_type = f"movie_genre"
        
        movies.append({
            "id": m["id"],
            "title": m["title"],
            "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
            "rating": round(m.get("vote_average", 0), 1),
            "overview": m.get("overview", "No description available.")[:120] + "..." if m.get("overview") else "No description available.",
            "release_date": m.get("release_date", "N/A"),
            "year": m.get("release_date", "")[:4] if m.get("release_date") else "N/A",
            "cast": cast_names,
            "search_type": search_type
        })
    
    return movies

@lru_cache(maxsize=100)
def get_trending_movies():
    """Get trending movies for the compact slideshow"""
    url = f"{BASE_URL}/trending/movie/week?api_key={TMDB_API_KEY}"
    data = cached_api_call(url, "trending_movies")
    if not data:
        return []
    
    return [
        {
            "id": m["id"],
            "title": m["title"],
            "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
            "rating": round(m.get("vote_average", 0), 1),
            "year": m.get("release_date", "")[:4] if m.get("release_date") else "N/A"
        } for m in data.get("results", [])[:10]
    ]

@lru_cache(maxsize=200)
def get_movie_details(movie_id):
    """Get detailed movie information with streaming providers"""
    url = f"{BASE_URL}/movie/{movie_id}?api_key={TMDB_API_KEY}&append_to_response=videos,credits,watch/providers"
    m = cached_api_call(url, f"movie_{movie_id}")
    if not m:
        return None
    
    # Extract trailer
    trailer_key = None
    if "videos" in m and m["videos"]["results"]:
        for v in m["videos"]["results"]:
            if v["type"] == "Trailer" and v["site"] == "YouTube":
                trailer_key = v['key']
                break
    
    # Extract cast information
    cast = []
    if "credits" in m:
        for c in m["credits"]["cast"][:6]:
            cast.append({
                "name": c["name"],
                "character": c.get("character", "Unknown"),
                "profile": IMAGE_URL + c["profile_path"] if c.get("profile_path") else "/static/placeholder-person.jpg"
            })
    
    # Extract streaming providers
    streaming_providers = []
    if "watch/providers" in m and m["watch/providers"]["results"]:
        us_providers = m["watch/providers"]["results"].get("US", {})
        flatrate = us_providers.get("flatrate", [])
        
        # Map provider IDs to streaming services
        provider_map = {
            8: {"name": "Netflix", "url": "https://netflix.com"},
            9: {"name": "Amazon Prime", "url": "https://primevideo.com"},
            337: {"name": "Disney+", "url": "https://disneyplus.com"},
            15: {"name": "Hulu", "url": "https://hulu.com"},
            386: {"name": "Peacock", "url": "https://peacocktv.com"},
            531: {"name": "Paramount+", "url": "https://paramountplus.com"}
        }
        
        for provider in flatrate:
            provider_id = provider.get("provider_id")
            if provider_id in provider_map:
                streaming_providers.append(provider_map[provider_id])
    
    return {
        "title": m.get("title"),
        "overview": m.get("overview", "No description available."),
        "rating": round(m.get("vote_average", 0), 1),
        "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
        "trailer_key": trailer_key,
        "cast": cast,
        "release_date": m.get("release_date", "N/A"),
        "runtime": m.get("runtime", "N/A"),
        "genres": [g["name"] for g in m.get("genres", [])],
        "streaming_providers": streaming_providers[:4]
    }

@lru_cache(maxsize=50)
def get_movies_by_genre(genre_id, count=12):
    """Get movies by genre for homepage sections"""
    url = f"{BASE_URL}/discover/movie?api_key={TMDB_API_KEY}&with_genres={genre_id}&sort_by=popularity.desc"
    data = cached_api_call(url, f"genre_{genre_id}")
    if not data:
        return []
    
    return [
        {
            "id": m["id"],
            "title": m["title"],
            "poster": IMAGE_URL + m["poster_path"] if m.get("poster_path") else "/static/placeholder.jpg",
            "rating": round(m.get("vote_average", 0), 1),
            "release_date": m.get("release_date", "N/A"),
            "year": m.get("release_date", "")[:4] if m.get("release_date") else "N/A"
        } for m in data.get("results", [])[:count]
    ]

@lru_cache(maxsize=1)
def get_genres_cached():
    """Get all movie genres"""
    url = f"{BASE_URL}/genre/movie/list?api_key={TMDB_API_KEY}"
    data = cached_api_call(url, "genres")
    return data.get("genres", []) if data else []

@app.route("/", methods=["GET", "POST"])
def index():
    """Main homepage with enhanced search"""
    start_time = time.time()
    
    # Get data for homepage
    trending = get_trending_movies()
    genres_list = get_genres_cached()
    
    # Featured genres for homepage sections
    featured_genres = {
        "Action": 28,
        "Comedy": 35,
        "Drama": 18,
        "Romance": 10749,
        "Sci-Fi": 878,
        "Thriller": 53
    }
    
    # Get movies for each featured genre
    genre_sections = {}
    for name, gid in featured_genres.items():
        genre_sections[name] = get_movies_by_genre(gid, 12)
    
    # Handle search
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        if query:
            results = advanced_search(query)
            response = make_response(render_template("results.html", 
                                 movies=results, 
                                 query=query,
                                 search_type="search"))
            response.headers["X-Load-Time"] = f"{(time.time() - start_time)*1000:.2f}ms"
            return response
    
    response = make_response(render_template("index.html", 
                         trending=trending, 
                         genre_sections=genre_sections,
                         genres=genres_list))
    response.headers["X-Load-Time"] = f"{(time.time() - start_time)*1000:.2f}ms"
    return response

@app.route("/movie/<int:movie_id>")
def movie_details(movie_id):
    """Movie details page with full information"""
    start_time = time.time()
    details = get_movie_details(movie_id)
    if not details:
        return "Movie not found", 404
    
    response = make_response(render_template("results.html", 
                         movie=details, 
                         single=True))
    response.headers["X-Load-Time"] = f"{(time.time() - start_time)*1000:.2f}ms"
    return response

@app.after_request
def add_header(response):
    """Add headers for caching and performance"""
    response.headers["Cache-Control"] = "public, max-age=300"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

if __name__ == "__main__":
    app.run(debug=True, threaded=True)