from fastapi import APIRouter, Query
from app.application.services.list_movies_service import ListMoviesService
from app.infrastructure.repositories.pandas_movie_repository import (
    PandasMovieRepository
)
from app.core.responses import PrettyJSONResponse

router = APIRouter(prefix="/movies", tags=["Movies"])


def movies(page: int = 1, per_page: int = 10, db=None):
    return get_movies_paginated(page, per_page, db)

def movie_details(movie_id: int, db=None):
    movie = get_movie_by_id(movie_id, db)
    if movie is None:
        raise HTTPException(status_code=404, detail="Película no existe")
    return movie