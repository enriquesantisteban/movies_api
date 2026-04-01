from pydantic import BaseModel
from typing import List
from app.models.rating import Rating

class Movie(BaseModel):
    id: int
    title: str
    genre: str
    overview: str
    rating: List[Rating]
    rating_avg: float