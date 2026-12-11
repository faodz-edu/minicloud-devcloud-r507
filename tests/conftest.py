from fastapi.testclient import TestClient
import pytest
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from app.main import app
from app.core.database import get_session
from collections.abc import Generator
from app.models.machine import Machine  # noqa: F401


@pytest.fixture(name="session")
def session_fixture() -> Generator[Session, None, None]:
    """Crée et fournit une session SQLite temporaire en mémoire pour chaque test.

    Yields:
    Une instance `Session` connectée à une base vierge, nettoyée après le test.
    """
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Generator[TestClient, None, None]:
    """Fournit un client HTTP de test relié à la session SQLite en mémoire.

    Args:
        session: La session SQLite temporaire fournie par la fixture `session`.

    Yields:
        Une instance `TestClient` configurée avec la base de données isolée.
    """

    def get_session_override() -> Session:
        return session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture(name="auth_headers")
def auth_fixture(client: TestClient) -> dict[str, str]:
    """Fournit les en-têtes d'un utilisateur connecté."""
    return _login_headers(client, "pytest.pytest@pytest.fr")


@pytest.fixture(name="other_auth_headers")
def other_auth_fixture(client: TestClient) -> dict[str, str]:
    """Fournit les en-têtes d'un second utilisateur connecté."""
    return _login_headers(client, "other@mail.fr")


def _login_headers(client: TestClient, email: str) -> dict[str, str]:
    """Inscrit et connecte un utilisateur, puis renvoie ses en-têtes."""
    dico = {"email": email, "password": "bonjour1234"}
    client.post("/auth/register", json=dico)
    response = client.post(
        "/auth/login", data={"username": dico["email"], "password": dico["password"]}
    ).json()
    token = response["access_token"]
    return {"Authorization": f"Bearer {token}"}
