# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch
import uuid

# -------------------------------
# Client de prueba
# -------------------------------
@pytest.fixture(scope="session")
def client():
    return TestClient(app)

# -------------------------------
# Datos de películas falsas
# -------------------------------
@pytest.fixture(scope="session")
def fake_movies():
    return [
        {
            "id": 1,
            "title": "Movie One",
            "genre": "Action",
            "overview": "Overview of movie one",
            "rating": [],
            "rating_avg": 0.0
        },
        {
            "id": 2,
            "title": "Movie Two",
            "genre": "Drama",
            "overview": "Overview of movie two",
            "rating": [],
            "rating_avg": 0.0
        },
        {
            "id": 3,
            "title": "Movie Three",
            "genre": "Comedy",
            "overview": "Overview of movie three",
            "rating": [],
            "rating_avg": 0.0
        },
    ]

# -------------------------------
# Fixture de usuario y token
# -------------------------------
@pytest.fixture(scope="session")
def auth_token(client):
    # Registro falso (no conecta a DB real)
    user_data = {"username": "testuser", "password": "1234"}
    client.post("/register", json=user_data)

    # Login devuelve token JWT simulado
    response = client.post("/login", data=user_data)
    token = response.json()["access_token"]
    return token

# -------------------------------
# Mocks de servicios de películas
# -------------------------------
@pytest.fixture(autouse=True)
def patch_movie_services(fake_movies):
    """Sobrescribe los servicios para devolver películas falsas."""
    with patch("app.data.movies_loader.get_movies_paginated") as mock_paginated, \
         patch("app.data.movies_loader.get_movie_by_id") as mock_by_id:
        mock_paginated.side_effect = lambda page, per_page: fake_movies
        mock_by_id.side_effect = lambda movie_id: next(
            (m for m in fake_movies if m["id"] == movie_id), None
        )
        yield