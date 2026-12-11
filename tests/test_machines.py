from fastapi.testclient import TestClient
from app.models.user import User

VALID_MACHINE = {
    "name": "web-server-01",
    "os": "ubuntu-22.04",
    "cpu": 2,
    "ram_mb": 2048,
    "disk_gb": 20,
}


def test_list_machines_empty(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Vérifie que GET /machines/ renvoie une liste vide quand la base est vierge."""
    response = client.get("/machines/", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_create_machine(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Vérifie la création via POST /machines/ et les valeurs par défaut."""
    response = client.post("/machines/", json=VALID_MACHINE, headers=auth_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == VALID_MACHINE["name"]
    assert body["id"] == 1
    assert body["status"] == "creating"
    assert body["ip_address"] is None


def test_create_machine_invalid(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie qu'une machine avec un paramètre invalide renvoie une erreur 422."""
    invalid_data = {**VALID_MACHINE, "cpu": 0}
    response = client.post("/machines/", json=invalid_data, headers=auth_headers)
    assert response.status_code == 422


def test_get_machine(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Vérifie la récupération d'une machine existante via GET /machines/{id}."""
    machine_id = client.post(
        "/machines/", json=VALID_MACHINE, headers=auth_headers
    ).json()["id"]
    response = client.get(f"/machines/{machine_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == VALID_MACHINE["name"]


def test_get_machine_not_found(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie que GET /machines/{id} renvoie une 404 si l'identifiant n'existe pas."""
    response = client.get("/machines/999", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Machine not found"


def test_update_machine(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Vérifie la mise à jour partielle d'une machine via PATCH /machines/{id}."""
    machine_id = client.post(
        "/machines/", json=VALID_MACHINE, headers=auth_headers
    ).json()["id"]
    response = client.patch(
        f"/machines/{machine_id}", json={"cpu": 4}, headers=auth_headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["cpu"] == 4
    assert body["os"] == VALID_MACHINE["os"]


def test_update_machine_not_found(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie que PATCH /machines/{id} renvoie 404 pour un id inexistant."""
    response = client.patch("/machines/999", json={"cpu": 4}, headers=auth_headers)
    assert response.status_code == 404


def test_delete_machine(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Vérifie la suppression d'une machine via DELETE /machines/{id}."""
    machine_id = client.post(
        "/machines/", json=VALID_MACHINE, headers=auth_headers
    ).json()["id"]
    response = client.delete(f"/machines/{machine_id}", headers=auth_headers)
    assert response.status_code == 204
    assert response.content == b""
    response = client.get(f"/machines/{machine_id}", headers=auth_headers)
    assert response.status_code == 404


def test_list_machines_pagination(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie le filtrage par pagination (skip et limit) sur GET /machines/."""
    for i in range(3):
        client.post(
            "/machines/",
            json={**VALID_MACHINE, "name": f"machine-{i}"},
            headers=auth_headers,
        )
    response = client.get(
        "/machines/", params={"skip": 1, "limit": 1}, headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_machine_null_name_rejected(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie qu'un PATCH avec name à null est refusé par une erreur 422."""
    machine_id = client.post(
        "/machines/", json=VALID_MACHINE, headers=auth_headers
    ).json()["id"]
    response = client.patch(
        f"/machines/{machine_id}", json={"name": None}, headers=auth_headers
    )
    assert response.status_code == 422
    unchanged = client.get(f"/machines/{machine_id}", headers=auth_headers).json()
    assert unchanged["name"] == VALID_MACHINE["name"]


def test_machines_require_auth(client: TestClient):
    """Vérifie que l'accès aux machines sans jeton renvoie une erreur 401."""
    response = client.get("/machines/")
    assert response.status_code == 401


def test_get_other_user_machine_is_404(
    client: TestClient, auth_headers: dict[str, str], other_auth_headers: dict[str, str]
):
    """Vérifie qu'accéder à la machine d'un autre compte renvoie 404."""
    machine_id = client.post(
        "/machines/", json=VALID_MACHINE, headers=auth_headers
    ).json()["id"]
    response = client.get(f"/machines/{machine_id}", headers=other_auth_headers)
    assert response.status_code == 404


def test_list_only_own_machines(
    client: TestClient, auth_headers: dict[str, str], other_auth_headers: dict[str, str]
):
    """Vérifie que GET /machines/ ne liste que les machines du demandeur."""
    client.post(
        "/machines/",
        json={**VALID_MACHINE, "name": "machine-alice"},
        headers=auth_headers,
    )
    client.post(
        "/machines/",
        json={**VALID_MACHINE, "name": "machine-bob"},
        headers=other_auth_headers,
    )
    response = client.get("/machines/", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "machine-alice"


def test_same_name_different_owners_allowed(
    client: TestClient,
    auth_headers: dict[str, str],
    other_auth_headers: dict[str, str],
) -> None:
    """Vérifie que deux utilisateurs peuvent avoir une machine du même nom."""
    res1 = client.post("/machines/", json=VALID_MACHINE, headers=auth_headers)
    assert res1.status_code == 201

    res2 = client.post("/machines/", json=VALID_MACHINE, headers=other_auth_headers)
    assert res2.status_code == 201


def test_duplicate_name_same_owner_rejected(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie qu'un même utilisateur ne peut pas créer deux noms identiques."""
    res1 = client.post("/machines/", json=VALID_MACHINE, headers=auth_headers)
    assert res1.status_code == 201

    res2 = client.post("/machines/", json=VALID_MACHINE, headers=auth_headers)
    assert res2.status_code == 409


def test_quota_exceeded(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Vérifie que la création échoue en 403 au-delà de max_machines."""
    max_machines = User.model_fields["max_machines"].default
    for i in range(max_machines):
        res = client.post(
            "/machines/",
            json={**VALID_MACHINE, "name": f"vm-{i}"},
            headers=auth_headers,
        )
        assert res.status_code == 201

    res_extra = client.post(
        "/machines/",
        json={**VALID_MACHINE, "name": "vm-de-trop"},
        headers=auth_headers,
    )
    assert res_extra.status_code == 403


def test_rename_to_existing_name_rejected(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Vérifie que renommer vers un nom déjà pris renvoie 409."""
    res1 = client.post(
        "/machines/",
        json={**VALID_MACHINE, "name": "vm-alpha"},
        headers=auth_headers,
    )
    assert res1.status_code == 201

    res2 = client.post(
        "/machines/",
        json={**VALID_MACHINE, "name": "vm-beta"},
        headers=auth_headers,
    )
    assert res2.status_code == 201
    second_id = res2.json()["id"]

    res_patch = client.patch(
        f"/machines/{second_id}",
        json={"name": "vm-alpha"},
        headers=auth_headers,
    )
    assert res_patch.status_code == 409
