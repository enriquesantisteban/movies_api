from fastapi import FastAPI
from app.routers import movies, users, ratings

app = FastAPI(
    title="Movies API",
    description="API modular para explorar y valorar películas."
)

# Aquí conectamos los routers que creaste en la carpeta app/routers/
app.include_router(movies.router)
app.include_router(users.router)
app.include_router(ratings.router)

# (Opcional) Endpoint raíz para que no salga en blanco al entrar a localhost:8000
@app.get("/")
def read_root():
    return {"message": "Bienvenido a Movies API. Ve a /docs para la documentación."}
