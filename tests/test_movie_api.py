# tests/test_movie_api.py
import pytest
import uuid

TEST_MOVIE_ID = 1

# ----------------------------------------------------
# USUARIO
# ----------------------------------------------------
def test_register_user(test_client):
    user_data = {"username": f"test_user_{uuid.uuid4().hex[:6]}", "password": "1234"}
    response = test_client.post("/register", json=user_data)
    assert response.status_code == 201
    assert "message" in response.json()

def test_register_duplicate_user(test_client):
    user_data = {"username": f"test_user_{uuid.uuid4().hex[:6]}", "password": "1234"}
    test_client.post("/register", json=user_data)
    response = test_client.post("/register", json=user_data)
    assert response.status_code == 409
    assert "ya existe" in response.json()["detail"]

def test_login_success(test_client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = test_client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 8.5, "comment": "Prueba"},
        headers=headers
    )
    assert response.status_code != 401

def test_login_fail(test_client):
    response = test_client.post("/login", data={"username": "wrong", "password": "wrong"})
    assert response.status_code == 401

# ----------------------------------------------------
# PELÍCULAS
# ----------------------------------------------------
def test_get_movies_paginated(test_client, fake_movies):
    response = test_client.get("/movies?page=1&per_page=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == len(fake_movies)
    if data:
        movie = data[0]
        assert "id" in movie
        assert "title" in movie
        assert "genre" in movie
        assert "overview" in movie
        assert "rating" in movie
        assert "rating_avg" in movie

def test_get_movie_details(test_client, fake_movies):
    response = test_client.get(f"/movies/{TEST_MOVIE_ID}")
    assert response.status_code == 200
    movie = response.json()
    assert movie["id"] == TEST_MOVIE_ID
    assert isinstance(movie["title"], str)
    assert isinstance(movie["genre"], str)
    assert isinstance(movie["overview"], str)
    assert isinstance(movie["rating"], list)
    assert isinstance(movie["rating_avg"], (int, float))

# ----------------------------------------------------
# RATING
# ----------------------------------------------------
def test_rate_movie_requires_auth(test_client):
    response = test_client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 8.5, "comment": "Prueba"}
    )
    assert response.status_code == 401

def test_rate_movie_success(test_client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = test_client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 9.0, "comment": "Excelente"},
        headers=headers
    )
    assert response.status_code == 201
    assert "message" in response.json()

def test_rate_movie_invalid_rating(test_client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = test_client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 15.0, "comment": "Inválido"},
        headers=headers
    )
    assert response.status_code == 422

def test_rate_movie_nonexistent_movie(test_client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = test_client.post(
        "/movies/99999/rate",
        json={"rating": 5.0, "comment": "Prueba"},
        headers=headers
    )
    assert response.status_code == 404