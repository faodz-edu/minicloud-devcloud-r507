"""Tests d'intégration de la route d'inscription des utilisateurs."""

from fastapi.testclient import TestClient
from app.core.security import decode_access_token
from app.core.security import create_access_token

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


def test_login_success(client: TestClient):
    """Vérifie qu'une connexion valide renvoie un jeton JWT lié à l'ID."""
    response = client.post("/auth/register", json=VALID_USER)
    user_id = response.json()["id"]
    data = {"username": VALID_USER["email"], "password": VALID_USER["password"]}
    login_response = client.post("/auth/login", data=data)
    body = login_response.json()
    assert login_response.status_code == 200
    assert body["token_type"] == "bearer"
    assert decode_access_token(body["access_token"]) == str(user_id)


def test_login_failure_is_indistinguishable(client: TestClient):
    """Vérifie que les échecs de connexion renvoient une erreur 401 identique."""
    client.post("/auth/register", json=VALID_USER)
    data = {"username": "tst.test@test.fr", "password": VALID_USER["password"]}
    res1 = client.post("/auth/login", data=data)
    assert res1.status_code == 401
    data = {"username": VALID_USER["email"], "password": "bonjour123"}
    res2 = client.post("/auth/login", data=data)
    assert res2.status_code == 401
    assert res1.json() == res2.json()


def test_me_returns_current_user(client: TestClient, auth_headers: dict[str, str]):
    """Vérifie que /auth/me renvoie le profil de l'utilisateur connecté."""
    responses = client.get("/auth/me", headers=auth_headers)
    assert responses.status_code == 200
    assert responses.json()["email"] == "pytest.pytest@pytest.fr"
    assert "hashed_password" not in responses.json()


def test_me_without_token(client: TestClient):
    """Vérifie qu'un appel à /auth/me sans jeton renvoie une erreur 401."""
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_with_invalid_token(client: TestClient):
    """Vérifie qu'un jeton JWT invalide renvoie une erreur 401."""
    response = client.get(
        "/auth/me", headers={"Authorization": "Bearer n-importe-quoi"}
    )
    assert response.status_code == 401


def test_me_token_of_deleted_user(client: TestClient):
    """Vérifie qu'un jeton lié à un utilisateur inexistant renvoie 401."""
    token = create_access_token("999")
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
