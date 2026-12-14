"""Tests unitaires pour le service Docker (app/services/docker_service.py)."""

import docker
from docker.errors import DockerException, NotFound
import pytest

from app.core.config import settings
from app.services import docker_service
from app.services.docker_service import ContainerNotFoundError, DockerServiceError


def test_create_container_success(fake_ssh_key, mock_docker_client):
    """Vérifie la création d'un conteneur avec limites CPU/RAM et clé SSH."""
    fake_client, fake_container = mock_docker_client

    result = docker_service.create_container("minicloud-vm-1", 0.5, 256)

    fake_client.containers.run.assert_called_once_with(
        image=settings.docker_machine_image,
        name="minicloud-vm-1",
        detach=True,
        environment={"SSH_PUBLIC_KEY": fake_ssh_key},
        mem_limit="256m",
        nano_cpus=500_000_000,
    )
    fake_container.reload.assert_called_once()
    assert result == {
        "container_id": "abc123def456",
        "status": "running",
        "ip_address": "172.17.0.2",
    }


def test_create_container_missing_ssh_key(monkeypatch, tmp_path):
    """Vérifie qu'une clé SSH manquante lève DockerServiceError."""
    missing_path = tmp_path / "inexistant.pub"
    monkeypatch.setattr(settings, "ssh_public_key_path", str(missing_path))

    with pytest.raises(DockerServiceError, match="introuvable"):
        docker_service.create_container("minicloud-vm-1", 0.5, 256)


def test_start_container_success(mock_docker_client):
    """Vérifie le démarrage d'un conteneur et la récupération de son IP."""
    fake_client, fake_container = mock_docker_client

    result = docker_service.start_container("abc123def456")

    fake_client.containers.get.assert_called_once_with("abc123def456")
    fake_container.start.assert_called_once()
    fake_container.reload.assert_called_once()
    assert result == {
        "container_id": "abc123def456",
        "status": "running",
        "ip_address": "172.17.0.2",
    }


def test_stop_container_success(mock_docker_client):
    """Vérifie l'arrêt propre d'un conteneur et la mise à None de l'IP."""
    fake_client, fake_container = mock_docker_client
    fake_container.status = "exited"

    result = docker_service.stop_container("abc123def456")

    fake_client.containers.get.assert_called_once_with("abc123def456")
    fake_container.stop.assert_called_once_with(timeout=5)
    fake_container.reload.assert_called_once()
    assert result == {
        "container_id": "abc123def456",
        "status": "exited",
        "ip_address": None,
    }


def test_restart_container_success(mock_docker_client):
    """Vérifie le redémarrage d'un conteneur et la mise à jour de son état."""
    fake_client, fake_container = mock_docker_client

    result = docker_service.restart_container("abc123def456")

    fake_client.containers.get.assert_called_once_with("abc123def456")
    fake_container.restart.assert_called_once_with(timeout=5)
    fake_container.reload.assert_called_once()
    assert result == {
        "container_id": "abc123def456",
        "status": "running",
        "ip_address": "172.17.0.2",
    }


def test_get_container_info_not_found(mock_docker_client):
    """Vérifie que NotFound est converti en ContainerNotFoundError."""
    fake_client, _ = mock_docker_client
    fake_client.containers.get.side_effect = NotFound("conteneur absent")

    with pytest.raises(ContainerNotFoundError, match="introuvable"):
        docker_service.get_container_info("inconnu")


def test_delete_container_ignores_not_found(mock_docker_client):
    """Vérifie que supprimer un conteneur déjà absent ne lève pas d'erreur."""
    fake_client, _ = mock_docker_client
    fake_client.containers.get.side_effect = NotFound("déjà supprimé")

    docker_service.delete_container("inconnu")

    fake_client.containers.get.assert_called_once_with("inconnu")


def test_docker_daemon_unavailable(monkeypatch):
    """Vérifie qu'un démon Docker inaccessible lève DockerServiceError."""

    def raise_docker_error():
        raise DockerException("socket down")

    monkeypatch.setattr(docker, "from_env", raise_docker_error)

    with pytest.raises(DockerServiceError, match="inaccessible"):
        docker_service.get_container_info("abc123def456")
