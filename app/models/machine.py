"""Définit le modèle de base de données et les statuts aux machines virtuelles."""

from enum import Enum
from datetime import datetime, timezone
from sqlmodel import Field, SQLModel
from sqlalchemy import UniqueConstraint


class MachineStatus(str, Enum):
    """Énumération des états possibles du cycle de vie d'une machine.

    Attributes:
        CREATING: La machine est en cours de provisionnement et d'initialisation.
        RUNNING: La machine est démarrée et opérationnelle.
        STOPPED: La machine est éteinte mais ses ressources sont conservées.
        ERROR: Une erreur critique est survenue lors du déploiement ou de l'exécution.
    """

    CREATING = "creating"
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"


def utc_now():
    """Retourne la date et l'heure actuelles au format UTC.

    Returns:
        datetime: L'horodatage courant avec le fuseau horaire UTC explicite.
    """

    return datetime.now(timezone.utc)


class Machine(SQLModel, table=True):
    """Représente la table `machine` stockant les machines virtuelles en base.

    Attributes:
        id: Identifiant unique auto-incrémenté (clé primaire).
        name: Nom de la machine (indexé pour accélérer les recherches).
        os: Système d'exploitation installé sur la machine.
        cpu: Nombre de cœurs de processeur alloués.
        ram_mb: Quantité de mémoire vive allouée en mégaoctets (Mo).
        disk_gb: Capacité de stockage disque allouée en gigaoctets (Go).
        ip_address: Adresse IP attribuée à la machine, ou None si non assignée.
        status: État actuel de la machine (CREATING par défaut).
        created_at: Date et heure de création de l'enregistrement en UTC.
        owner_id: Identifiant de l'utilisateur propriétaire de la machine.
    """

    __table_args__ = (UniqueConstraint("owner_id", "name"),)

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    os: str
    cpu: int
    ram_mb: int
    disk_gb: int
    ip_address: str | None = Field(default=None)
    status: MachineStatus = MachineStatus.CREATING
    created_at: datetime = Field(default_factory=utc_now)
    owner_id: int = Field(foreign_key="users.id")
