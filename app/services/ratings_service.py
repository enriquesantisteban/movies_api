from fastapi import HTTPException

def rate_movie(movie_id: int, rating, user_id: int, db, df_movies):
    if df_movies[df_movies["id"] == movie_id].empty:
        raise HTTPException(404, "La película no existe")

    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO ratings (user_id, movie_id, rating, comment)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE rating=%s, comment=%s
    """, (
        user_id,
        movie_id,
        rating.rating,
        rating.comment,
        rating.rating,
        rating.comment
    ))
    db.commit()
    cursor.close()