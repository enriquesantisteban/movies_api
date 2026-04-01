# tests/test_movies.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
TEST_MOVIE_ID = 1

def test_get_movies():
    """Endpoint /movies devuelve lista de películas con ratings"""
    response = client.get("/movies")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if data:
        movie = data[0]
        assert "id" in movie
        assert "title" in movie
        assert "genre" in movie
        assert "overview" in movie
        assert "rating" in movie
        assert "rating_avg" in movie

def test_get_movie_details():
    """Endpoint /movies/{id} devuelve película específica"""
    response = client.get(f"/movies/{TEST_MOVIE_ID}")
    assert response.status_code in (200, 404)
    if response.status_code == 200:
        movie = response.json()
        assert movie["id"] == TEST_MOVIE_ID
        assert "title" in movie
        assert "genre" in movie
        assert "overview" in movie
        assert "rating" in movie
        assert "rating_avg" in movie