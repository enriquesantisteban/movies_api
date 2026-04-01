from app.application.services.list_movies_service import ListMoviesService
from app.domain.models.movie import Movie


class FakeMovieRepository:
    def get_paginated(self, page: int, per_page: int):
        return [
            Movie(1, "Matrix", "Sci-Fi", "Neo descubre la verdad"),
            Movie(2, "Inception", "Sci-Fi", "Sueños dentro de sueños"),
        ]


def test_list_movies_returns_movies():
    # Arrange
    repository = FakeMovieRepository()
    service = ListMoviesService(repository)

    # Act
    result = service.execute(page=1, per_page=10)

    # Assert
    assert len(result) == 2
    assert result[0].title == "Matrix"
    assert result[1].genre == "Sci-Fi"