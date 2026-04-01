# app/state.py
from app.data.movies_loader import df_movies

print("\n--- Inspección de df_movies en app/state.py ---")
print("Columnas:", df_movies.columns.tolist())
print("Primeras 5 filas:\n", df_movies.head())
print("¿Está vacío el DataFrame?:", df_movies.empty)