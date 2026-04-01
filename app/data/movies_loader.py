import pandas as pd

# Se carga UNA SOLA VEZ al arrancar la app
df_movies = pd.read_csv("movies_dataset.csv")

# ⚡ Asegurarse de que la columna 'id' sea int
df_movies["id"] = df_movies["id"].astype(int)

def get_movies_paginated(page: int, per_page: int):
    """
    Devuelve una lista de películas paginada.
    """
    start = (page - 1) * per_page
    end = start + per_page
    data = df_movies.iloc[start:end]
    return data.to_dict(orient="records")

def get_movie_by_id(movie_id: int):
    """
    Devuelve los detalles de una película por ID o None si no existe.
    """
    movie_df = df_movies[df_movies["id"] == movie_id]
    if movie_df.empty:
        return None
    return movie_df.iloc[0].to_dict()