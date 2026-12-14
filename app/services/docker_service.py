"""Service d'abstraction Docker pour le cycle de vie des machines Minicloud.

Gère la création, le démarrage, l'arrêt, le redémarrage, l'inspection et la
suppression des conteneurs isolés via le SDK officiel docker-py.
"""

from pathlib import Path

import docker
from docker.errors import DockerException, NotFound

from app.core.config import settings


class DockerServiceError(Exception):
    """Erreur technique survenue lors d'une opération avec le démon Docker."""


class ContainerNotFoundError(DockerServiceError):
    """Levée lorsqu'un conteneur demandé est introuvable côté Docker."""


def _get_client() -> docker.DockerClient:
    """Initialise et retourne un client connecté au démon Docker local."""
    try:
        return docker.from_env()
    except DockerException as exc:
        raise DockerServiceError("Démon Docker inaccessible") from exc


def _read_ssh_public_key() -> str:
    """Lit et valide la clé publique SSH de la plateforme depuis le disque."""
    path = Path(settings.ssh_public_key_path).expanduser()
    if not path.is_file():
        raise DockerServiceError(f"Clé SSH publique introuvable : {path}")
    key = path.read_text(encoding="utf-8").strip()
    if not key:
        raise DockerServiceError(f"Clé SSH publique vide : {path}")
    return key


def _extract_ip(container) -> str | None:
    """Rafraîchit l'état d'un conteneur et extrait sa première IP réseau."""
    container.reload()
    networks = container.attrs.get("NetworkSettings", {}).get("Networks", {})
    for net in networks.values():
        ip = net.get("IPAddress")
        if ip:
            return ip
    return None


def create_container(
    container_name: str, cpu: float, ram_mb: int
) -> dict[str, str | None]:
    """Crée et démarre un conteneur machine avec limites CPU/RAM et clé SSH."""
    pub_key = _read_ssh_public_key()
    client = _get_client()
    try:
        container = client.containers.run(
            image=settings.docker_machine_image,
            name=container_name,
            detach=True,
            environment={"SSH_PUBLIC_KEY": pub_key},
            mem_limit=f"{ram_mb}m",
            nano_cpus=int(cpu * 1_000_000_000),
        )
        ip = _extract_ip(container)
    except DockerException as exc:
        raise DockerServiceError(
            f"Échec de création du conteneur {container_name} : {exc}"
        ) from exc

    return {
        "container_id": container.id,
        "status": container.status,
        "ip_address": ip,
    }


def start_container(container_id: str) -> dict[str, str | None]:
    """Démarre un conteneur existant arrêté et retourne son nouvel état."""
    client = _get_client()
    try:
        container = client.containers.get(container_id)
        container.start()
        ip = _extract_ip(container)
    except NotFound as exc:
        raise ContainerNotFoundError(f"Conteneur {container_id} introuvable") from exc
    except DockerException as exc:
        raise DockerServiceError(
            f"Échec au démarrage de {container_id} : {exc}"
        ) from exc

    return {
        "container_id": container.id,
        "status": container.status,
        "ip_address": ip,
    }


def stop_container(container_id: str) -> dict[str, str | None]:
    """Arrête proprement un conteneur en cours d'exécution."""
    client = _get_client()
    try:
        container = client.containers.get(container_id)
        container.stop(timeout=5)
        container.reload()
    except NotFound as exc:
        raise ContainerNotFoundError(f"Conteneur {container_id} introuvable") from exc
    except DockerException as exc:
        raise DockerServiceError(f"Échec à l'arrêt de {container_id} : {exc}") from exc

    return {
        "container_id": container.id,
        "status": container.status,
        "ip_address": None,
    }


def restart_container(container_id: str) -> dict[str, str | None]:
    """Redémarre un conteneur existant et retourne son état actualisé."""
    client = _get_client()
    try:
        container = client.containers.get(container_id)
        container.restart(timeout=5)
        ip = _extract_ip(container)
    except NotFound as exc:
        raise ContainerNotFoundError(f"Conteneur {container_id} introuvable") from exc
    except DockerException as exc:
        raise DockerServiceError(
            f"Échec au redémarrage de {container_id} : {exc}"
        ) from exc

    return {
        "container_id": container.id,
        "status": container.status,
        "ip_address": ip,
    }


def get_container_info(container_id: str) -> dict[str, str | None]:
    """Inspecte un conteneur et retourne son statut courant et son IP."""
    client = _get_client()
    try:
        container = client.containers.get(container_id)
        ip = _extract_ip(container)
    except NotFound as exc:
        raise ContainerNotFoundError(f"Conteneur {container_id} introuvable") from exc
    except DockerException as exc:
        raise DockerServiceError(
            f"Échec d'inspection de {container_id} : {exc}"
        ) from exc

    return {
        "container_id": container.id,
        "status": container.status,
        "ip_address": ip,
    }


def delete_container(container_id: str) -> None:
    """Supprime définitivement un conteneur (ignore s'il n'existe plus)."""
    client = _get_client()
    try:
        container = client.containers.get(container_id)
        container.remove(force=True)
    except NotFound:
        return
    except DockerException as exc:
        raise DockerServiceError(
            f"Échec de suppression de {container_id} : {exc}"
        ) from exc
