from fastapi import APIRouter, Query
from app.application.services.list_movies_service import ListMoviesService
from app.infrastructure.repositories.pandas_movie_repository import (
    PandasMovieRepository
)
from app.core.responses import PrettyJSONResponse

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get("/", response_class=PrettyJSONResponse)
def movies(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100)
):
    service = ListMoviesService(PandasMovieRepository())
    movies = service.execute(page, per_page)

    return [
        {
            "id": m.id,
            "title": m.title,
            "genre": m.genre,
            "overview": m.overview
        }
        for m in movies
    ]