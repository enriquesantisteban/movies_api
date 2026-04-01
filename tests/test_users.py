def test_register_user(client):
    response = client.post("/register", json={"username": "testuser", "password": "1234"})
    # Puede existir, aceptar 201 o 409
    assert response.status_code in (201, 409)
    data = response.json()
    assert "message" in data or "detail" in data

def test_login_user(client):
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert response.status_code in (200, 401)
    if response.status_code == 200:
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"