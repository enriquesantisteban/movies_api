from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class RatingBase(BaseModel):
    rating: float = Field(..., ge=0, le=10)
    comment: Optional[str] = ""

class RatingCreate(RatingBase):
    pass

class Rating(RatingBase):
    username: str
    created_at: datetime