#from app.data.movies_loader import load_movies
from app.db.mysql import get_db_connection
from app.state import df_movies

def get_movies_paginated(page: int, per_page: int, db):
    start = (page - 1) * per_page
    movies_subset = df_movies.iloc[start:start + per_page]

    cursor = db.cursor(dictionary=True)
    movies = []

    for movie in movies_subset.to_dict(orient="records"):
        cursor.execute("""
            SELECT r.rating, r.comment, r.created_at, u.username
            FROM ratings r
            JOIN users u ON r.user_id = u.id
            WHERE r.movie_id = %s
        """, (movie["id"],))

        ratings = cursor.fetchall()
        avg = round(
            sum(r["rating"] for r in ratings) / len(ratings), 1
        ) if ratings else 0.0

        movies.append({
            "id": movie["id"],
            "title": movie["title"],
            "genre": movie.get("genre_clean", ""),
            "overview": movie["overview"],
            "rating": ratings,
            "rating_avg": avg
        })

    cursor.close()
    return movies


def get_movie_by_id(movie_id: int, db):
    movie_df = df_movies[df_movies["id"] == movie_id]
    if movie_df.empty:
        return None

    movie = movie_df.iloc[0].to_dict()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.rating, r.comment, r.created_at, u.username
        FROM ratings r
        JOIN users u ON r.user_id = u.id
        WHERE r.movie_id = %s
        ORDER BY r.created_at DESC
    """, (movie_id,))
    ratings = cursor.fetchall()
    cursor.close()

    avg = round(
        sum(r["rating"] for r in ratings) / len(ratings), 1
    ) if ratings else 0.0

    return {
        "id": movie["id"],
        "title": movie["title"],
        "genre": movie.get("genre_clean", ""),
        "overview": movie["overview"],
        "rating": ratings,
        "rating_avg": avg
    }