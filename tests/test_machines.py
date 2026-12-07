from fastapi.testclient import TestClient

VALID_MACHINE = {
    "name": "web-server-01",
    "os": "ubuntu-22.04",
    "cpu": 2,
    "ram_mb": 2048,
    "disk_gb": 20,
}


def test_list_machines_empty(client: TestClient) -> None:
    """Vérifie que GET /machines/ renvoie une liste vide quand la base est vierge."""
    response = client.get("/machines/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_machine(client: TestClient) -> None:
    """Vérifie la création via POST /machines/ et les valeurs par défaut."""
    response = client.post("/machines/", json=VALID_MACHINE)
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == VALID_MACHINE["name"]
    assert body["id"] == 1
    assert body["status"] == "creating"
    assert body["ip_address"] is None


def test_create_machine_invalid(client: TestClient) -> None:
    """Vérifie qu'une machine avec un paramètre invalide renvoie une erreur 422."""
    invalid_data = {**VALID_MACHINE, "cpu": 0}
    response = client.post("/machines/", json=invalid_data)
    assert response.status_code == 422


def test_get_machine(client: TestClient) -> None:
    """Vérifie la récupération d'une machine existante via GET /machines/{id}."""
    machine_id = client.post("/machines/", json=VALID_MACHINE).json()["id"]
    response = client.get(f"/machines/{machine_id}")
    assert response.status_code == 200
    assert response.json()["name"] == VALID_MACHINE["name"]


def test_get_machine_not_found(client: TestClient) -> None:
    """Vérifie que GET /machines/{id} renvoie une 404 si l'identifiant n'existe pas."""
    response = client.get("/machines/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Machine not found"


def test_update_machine(client: TestClient) -> None:
    """Vérifie la mise à jour partielle d'une machine via PATCH /machines/{id}."""
    machine_id = client.post("/machines/", json=VALID_MACHINE).json()["id"]
    response = client.patch(f"/machines/{machine_id}", json={"cpu": 4})
    assert response.status_code == 200
    body = response.json()
    assert body["cpu"] == 4
    assert body["os"] == VALID_MACHINE["os"]


def test_update_machine_not_found(client: TestClient) -> None:
    """Vérifie que PATCH /machines/{id} renvoie 404 pour un id inexistant."""
    response = client.patch("/machines/999", json={"cpu": 4})
    assert response.status_code == 404


def test_delete_machine(client: TestClient) -> None:
    """Vérifie la suppression d'une machine via DELETE /machines/{id}."""
    machine_id = client.post("/machines/", json=VALID_MACHINE).json()["id"]
    response = client.delete(f"/machines/{machine_id}")
    assert response.status_code == 204
    assert response.content == b""
    response = client.get(f"/machines/{machine_id}")
    assert response.status_code == 404


def test_list_machines_pagination(client: TestClient) -> None:
    """Vérifie le filtrage par pagination (skip et limit) sur GET /machines/."""
    for i in range(3):
        client.post("/machines/", json={**VALID_MACHINE, "name": f"machine-{i}"})
    response = client.get("/machines/", params={"skip": 1, "limit": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_machine_null_name_rejected(client: TestClient) -> None:
    """Vérifie qu'un PATCH avec name à null est refusé par une erreur 422."""
    machine_id = client.post("/machines/", json=VALID_MACHINE).json()["id"]
    response = client.patch(f"/machines/{machine_id}", json={"name": None})
    assert response.status_code == 422
    unchanged = client.get(f"/machines/{machine_id}").json()
    assert unchanged["name"] == VALID_MACHINE["name"]
