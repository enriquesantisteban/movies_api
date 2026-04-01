from abc import ABC, abstractmethod
from typing import List
from app.domain.models.movie import Movie


class MovieRepository(ABC):

    @abstractmethod
    def get_paginated(self, page: int, per_page: int) -> List[Movie]:
        pass