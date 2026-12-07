"""Tests pour l'endpoint de vérification de santé de l'application."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    """Vérifie que GET /health renvoie un code 200 et le statut ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
