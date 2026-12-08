"""Tests d'intégration de la route d'inscription des utilisateurs."""

from fastapi.testclient import TestClient

VALID_USER = {"email": "Test.email@test.fr", "password": "bonjour1234"}


def test_register_user(client: TestClient):
    """Vérifie la création d'un compte, la normalisation et l'absence de fuite."""
    response = client.post("/auth/register", json=VALID_USER)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == VALID_USER["email"].lower()
    assert body["role"] == "user"
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_email(client: TestClient):
    """Vérifie qu'un email en double est rejeté (409) quelle que soit la casse."""
    assert client.post("/auth/register", json=VALID_USER).status_code == 201
    upper_email = {**VALID_USER, "email": "test.EMAIL@test.fr"}
    assert client.post("/auth/register", json=upper_email).status_code == 409


def test_register_ignores_role(client: TestClient):
    """Vérifie que le rôle envoyé par le client est ignoré au profit de 'user'."""
    user = {**VALID_USER, "role": "admin"}
    response = client.post("/auth/register", json=user)
    assert response.status_code == 201
    assert response.json()["role"] == "user"
