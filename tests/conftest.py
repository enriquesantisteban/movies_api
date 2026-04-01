# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    """Devuelve un cliente de FastAPI para hacer requests de prueba."""
    return TestClient(app)