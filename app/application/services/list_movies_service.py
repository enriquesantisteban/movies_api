from app.domain.ports.movie_repository import MovieRepository


class ListMoviesService:

    def __init__(self, movie_repository: MovieRepository):
        self.movie_repository = movie_repository

    def execute(self, page: int, per_page: int):
        return self.movie_repository.get_paginated(page, per_page)