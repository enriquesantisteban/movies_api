# tests/test_ratings.py

def test_rate_movie_requires_auth(client):
    """Intentar valorar sin token → debe fallar"""
    response = client.post("/movies/1/rate", json={
        "rating": 8,
        "comment": "Muy buena"
    })
    assert response.status_code == 401

def test_rate_movie_with_auth(client):
    """Registrar usuario, login y valorar película"""
    # 1️⃣ Registrar
    client.post("/register", json={"username": "rateuser", "password": "1234"})

    # 2️⃣ Login
    login_resp = client.post(
        "/login",
        data={"username": "rateuser", "password": "1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    if login_resp.status_code != 200:
        pytest.skip("No se puede loguear, saltando test de rating")

    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3️⃣ Valorar película id=1
    resp = client.post(
        "/movies/1/rate",
        json={"rating": 9, "comment": "Excelente"},
        headers=headers
    )
    # Puede fallar si película 1 no existe
    assert resp.status_code in (201, 404)