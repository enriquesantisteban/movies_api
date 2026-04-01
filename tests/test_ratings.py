# tests/test_ratings.py
import pytest
import uuid
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
TEST_MOVIE_ID = 1  # Usamos la película del fixture fake_movies

@pytest.fixture(scope="session")
def auth_token():
    """Crea un usuario de prueba y devuelve token mockeado"""
    random_suffix = uuid.uuid4().hex[:6]
    test_user = {"username": f"rateuser_{random_suffix}", "password": "1234"}

    # Registrar usuario
    client.post("/register", json=test_user)
    # Hacer login
    login_resp = client.post(
        "/login",
        data={"username": test_user["username"], "password": test_user["password"]}
    )
    token = login_resp.json()["access_token"]
    yield token


def test_rate_movie_requires_auth():
    """Intentar valorar sin token → debe fallar 401"""
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 8, "comment": "Muy buena"}
    )
    assert response.status_code == 401


def test_rate_movie_with_auth(auth_token):
    """Valorar película con token válido → 201"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 9, "comment": "Excelente"},
        headers=headers
    )
    assert response.status_code == 201
    assert response.json()["message"] == "Valoración guardada exitosamente"


def test_rate_movie_invalid_rating(auth_token):
    """Intentar rating fuera de rango → 422"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    for invalid in [-5, 15]:
        response = client.post(
            f"/movies/{TEST_MOVIE_ID}/rate",
            json={"rating": invalid, "comment": "Inválido"},
            headers=headers
        )
        assert response.status_code == 422


def test_rate_movie_nonexistent(auth_token):
    """Intentar valorar película inexistente → 404"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.post(
        "/movies/99999/rate",
        json={"rating": 5, "comment": "Prueba"},
        headers=headers
    )
    assert response.status_code == 404