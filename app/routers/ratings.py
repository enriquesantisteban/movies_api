from fastapi import APIRouter, Depends, status
from app.models.rating import RatingCreate
from app.db.mysql import get_db_connection
from app.core.security import get_current_user_id
from app.services.ratings_service import rate_movie
#from app.data.movies_loader import load_movies
from app.state import df_movies

router = APIRouter(tags=["Ratings"])


@router.post("/movies/{movie_id}/rate", status_code=status.HTTP_201_CREATED)
def rate(
    movie_id: int,
    rating: RatingCreate,
    db=Depends(get_db_connection),
    user_id: int = Depends(get_current_user_id)
):
    rate_movie(movie_id, rating, user_id, db, df_movies)
    return {"message": "Valoración guardada exitosamente"}