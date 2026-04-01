# tests/test_movies_api.py
from fastapi.testclient import TestClient
import pytest
from app.main import app  # Importa tu app de main.py
import json
import uuid

client = TestClient(app)  # Cliente de prueba rápido (sin levantar servidor)

# ----------------------------------------------------
# FIXTURE DE AUTENTICACIÓN
# ----------------------------------------------------

@pytest.fixture(scope="session")
def auth_token():
    """Crea un usuario, hace login y devuelve el token para usar en otros tests."""
    random_suffix = uuid.uuid4().hex[:6]
    test_user = {
        "username": f"testuser_fixture_{random_suffix}",
        "password": "TestPass123!"
    }
    # 1. Registrar usuario
    response = client.post("/register", json=test_user)
    assert response.status_code == 201

    # 2. Hacer login
    login_response = client.post(
        "/login",
        data={"username": test_user["username"], "password": test_user["password"]}
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    yield token  # Provee el token a los tests


TEST_MOVIE_ID = 3  # Asumimos que tu CSV tiene al menos 1 película

# ----------------------------------------------------
# TESTS
# ----------------------------------------------------

def test_register_user():
    """Prueba registro de usuario"""
    user_data = {"username": f"test_user_{uuid.uuid4().hex[:6]}", "password": "TestPass123!"}
    response = client.post("/register", json=user_data)
    assert response.status_code == 201
    assert response.json()["message"] == "Usuario registrado exitosamente"

def test_register_duplicate_user():
    """Prueba que falle al registrar usuario duplicado"""
    user_data = {"username": f"test_user_{uuid.uuid4().hex[:6]}", "password": "TestPass123!"}
    # Primero registramos
    client.post("/register", json=user_data)
    # Luego intentamos registrar de nuevo
    response = client.post("/register", json=user_data)
    assert response.status_code == 409
    assert "ya existe" in response.json()["detail"]

def test_login_success(auth_token):
    """Prueba login exitoso"""
    # La fixture `auth_token` ya ha hecho el login.
    # Este test ahora solo verifica que el token es válido.
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 8.5, "comment": "Prueba de token válido"},
        headers=headers
    )
    # Si el token funciona, el código no será 401.
    assert response.status_code != 401

def test_login_fail():
    """Prueba login fallido"""
    response = client.post(
        "/login",
        data={"username": "wrong", "password": "wrong"}
    )
    assert response.status_code == 401
    assert "credenciales" in response.json()["detail"].lower()

def test_get_movies_paginated():
    """Prueba endpoint /movies con paginación"""
    response = client.get("/movies?page=1&per_page=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Verificamos estructura de primera película (si hay datos)
    if len(data) > 0:
        movie = data[0]
        assert "id" in movie
        assert "title" in movie
        assert "genre" in movie
        assert "overview" in movie
        assert "rating" in movie  # Lista
        assert "rating_avg" in movie  # Float

def test_get_movie_details():
    """Prueba endpoint /movies/{id}"""
    response = client.get(f"/movies/{TEST_MOVIE_ID}")
    # Si la película existe (asumimos ID=1 está en CSV)
    if response.status_code == 200:
        data = response.json()
        assert data["id"] == TEST_MOVIE_ID
        assert isinstance(data["title"], str)
        assert isinstance(data["genre"], str)
        assert isinstance(data["overview"], str)
        assert isinstance(data["rating"], list)
        assert isinstance(data["rating_avg"], (int, float))
    else:
        # Si no existe, aceptamos 404 (depende de tu CSV)
        assert response.status_code == 404

def test_rate_movie_requires_auth():
    """Prueba que valorar requiere autenticación"""
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 8.5, "comment": "Prueba"}
    )
    assert response.status_code == 401  # No autorizado (sin token)

def test_rate_movie_success(auth_token):
    """Prueba valoración exitosa (con auth)"""
    # Ahora valoramos con token
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 9.0, "comment": "Excelente película para test"},
        headers=headers
    )
    assert response.status_code == 201
    assert response.json()["message"] == "Valoración guardada exitosamente"

def test_rate_movie_invalid_rating(auth_token):
    """Prueba rating fuera de rango 0-10"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Rating demasiado alto
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": 15.0, "comment": "Inválido"},
        headers=headers
    )
    assert response.status_code == 422  # Pydantic lanza 422 cuando falla la validación del Field
    
    # Rating negativo
    response = client.post(
        f"/movies/{TEST_MOVIE_ID}/rate",
        json={"rating": -2.0, "comment": "Inválido"},
        headers=headers
    )
    assert response.status_code == 422

def test_rate_movie_nonexistent_movie(auth_token):
    """Prueba valorar película que no existe"""
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # ID muy alto que seguramente no existe
    response = client.post(
        "/movies/99999/rate",
        json={"rating": 5.0, "comment": "Prueba"},
        headers=headers
    )
    assert response.status_code == 404
    assert "no existe" in response.json()["detail"].lower()
    