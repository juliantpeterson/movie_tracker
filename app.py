from flask import Flask, render_template, request, redirect, url_for, abort
import json
import os
import tempfile

BASE_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE_DIR, 'movie_info.json')

def load_movies():
    try:
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        # If the JSON is corrupt, return an empty list (safe fallback)
        return []

def save_movies(movies):
    # Atomic write: write to a temp file then replace
    dirpath = os.path.dirname(DATA_PATH) or '.'
    fd, tmp_path = tempfile.mkstemp(dir=dirpath, prefix='movie_info_', suffix='.json')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as tmp:
            json.dump(movies, tmp, indent=2, ensure_ascii=False)
        os.replace(tmp_path, DATA_PATH)
    finally:
        # If something went wrong, make sure the temp file isn't left behind
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass

app = Flask(__name__, template_folder='templates')

@app.route('/', methods=['GET'])
def index():
    movies = load_movies()
    return render_template('home.html', movies=movies)


# Fix: use GET, route param, and dict key
@app.route('/delete_movie/<int:id>', methods=['GET'])
def delete_movie(id):
    movies = load_movies()
    # Remove movie with matching id (dict key, not attribute)
    movies = [movie for movie in movies if movie.get('id') != id]
    save_movies(movies)
    return redirect(url_for('index'))


@app.route('/add_movie', methods=['POST'])
def add_movie():
    title = request.form.get('title', '').strip()
    genre = request.form.get('genre', '').strip()
    rating = request.form.get('rating', '').strip()
    

    # Basic validation
    if not title or not genre:
        abort(400, 'Title and genre are required')
    try:
        rating_int = int(float(rating))
    except Exception:
        abort(400, 'Invalid rating')
    if rating_int < 0 or rating_int > 10:
        abort(400, 'Rating must be between 0 and 10')
    
    movies = load_movies()

    movie = {'title': title, 'genre': genre, 'rating': rating_int, 'id': len(movies)+1}
    movies.append(movie)
    save_movies(movies)
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Safe default for local development
    app.run(debug=True, host='127.0.0.1', port=5000)
