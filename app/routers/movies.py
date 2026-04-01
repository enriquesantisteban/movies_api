from fastapi import APIRouter, Query, HTTPException, status
from app.data.movies_loader import get_movies_paginated, get_movie_by_id
from app.core.responses import PrettyJSONResponse

router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)

# Endpoint de lista de películas (paginada)
@router.get("/", response_class=PrettyJSONResponse)
def movies(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100)
):
    return get_movies_paginated(page, per_page)

# Endpoint de detalle de película por ID
@router.get("/{movie_id}", response_class=PrettyJSONResponse)
def movie_details(movie_id: int):
    movie = get_movie_by_id(movie_id)
    if movie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"La película con id {movie_id} no existe"
        )
    return movie