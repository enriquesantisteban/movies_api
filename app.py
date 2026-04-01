from flask import Response
import json

from flask import Flask, request, jsonify
import pandas as pd
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from collections import OrderedDict
import ast

# ----------------------------------------------------
# CONFIGURACIÓN APP
# ----------------------------------------------------

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
app.config['JWT_SECRET_KEY'] = 'clave-secreta-super-segura-para-tu-api'

jwt = JWTManager(app)

# ----------------------------------------------------
# CONFIGURACIÓN DB
# ----------------------------------------------------

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'movies_api'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# ----------------------------------------------------
# CARGA CSV
# ----------------------------------------------------

try:
    df_movies = pd.read_csv('movies_dataset.csv')
    df_movies.fillna('', inplace=True)
    print("✅ Películas cargadas:", len(df_movies))
except FileNotFoundError:
    print("❌ movies_dataset.csv no encontrado")
    df_movies = pd.DataFrame()

# ----------------------------------------------------
# ENDPOINTS PÚBLICOS
# ----------------------------------------------------

@app.route('/movies', methods=['GET'])
def get_movies():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    start = (page - 1) * per_page

    movies_subset = df_movies.iloc[start:start + per_page]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    movies_list = []

    for movie in movies_subset.to_dict(orient='records'):
        cursor.execute("""
            SELECT r.rating, u.username
            FROM ratings r
            JOIN users u ON r.user_id = u.id
            WHERE r.movie_id = %s
        """, (movie['id'],))
        ratings = cursor.fetchall()

        rating_avg = round(
            sum(r['rating'] for r in ratings) / len(ratings), 1
        ) if ratings else 0.0

        ordered_movie = OrderedDict([
            ('id', movie.get('id')),
            ('title', movie.get('title')),
            ('genre', movie.get('genre_names', movie.get('genres', ''))),
            ('overview', movie.get('overview')),
            ('rating', ratings),
            ('rating_avg', rating_avg)
        ])

        movies_list.append(ordered_movie)

    cursor.close()
    conn.close()

    return Response(
        json.dumps(movies_list, ensure_ascii=False, indent=2),
        mimetype='application/json',
        status=200
)


@app.route('/movies/<int:movie_id>', methods=['GET'])
def get_movie_details(movie_id):
    movie = df_movies[df_movies['id'] == movie_id]

    if movie.empty:
        return jsonify({"error": "Película no encontrada"}), 404

    movie_data = movie.iloc[0].to_dict()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.rating, r.comment, r.created_at, u.username
        FROM ratings r
        JOIN users u ON r.user_id = u.id
        WHERE r.movie_id = %s
        ORDER BY r.created_at DESC
    """, (movie_id,))
    ratings = cursor.fetchall()

    cursor.close()
    conn.close()

    rating_avg = round(
        sum(r['rating'] for r in ratings) / len(ratings), 1
    ) if ratings else 0.0

    ordered_movie = OrderedDict([
        ('id', movie_data.get('id')),
        ('title', movie_data.get('title')),
        ('genre', movie_data.get('genre_names', movie_data.get('genres', ''))),
        ('overview', movie_data.get('overview')),
        ('rating', ratings),
        ('rating_avg', rating_avg)
    ])

    return jsonify(ordered_movie), 200

# ----------------------------------------------------
# USUARIOS
# ----------------------------------------------------

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "username y password requeridos"}), 400

    hashed_password = generate_password_hash(password)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, hashed_password)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Usuario registrado"}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "Username ya existe"}), 409


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, password FROM users WHERE username = %s",
        (username,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user and check_password_hash(user['password'], password):
        token = create_access_token(identity=user['id'])
        return jsonify({"access_token": token, "message": "Login OK"}), 200

    return jsonify({"error": "Credenciales inválidas"}), 401

# ----------------------------------------------------
# VALORACIONES (JWT)
# ----------------------------------------------------

@app.route('/movies/<int:movie_id>/rate', methods=['POST'])
@jwt_required()
def rate_movie(movie_id):
    user_id = get_jwt_identity()
    data = request.get_json()

    rating = data.get('rating')
    comment = data.get('comment', '')

    if rating is None or not 0 <= float(rating) <= 10:
        return jsonify({"error": "Rating 0-10 requerido"}), 400

    if df_movies[df_movies['id'] == movie_id].empty:
        return jsonify({"error": "Película no existe"}), 404

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ratings (user_id, movie_id, rating, comment)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE rating=%s, comment=%s
        """, (user_id, movie_id, rating, comment, rating, comment))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Valoración guardada"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ----------------------------------------------------

if __name__ == '__main__':
    print("🚀 API lista en http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)