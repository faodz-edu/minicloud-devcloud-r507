"""Définit les schémas Pydantic de validation et de sérialisation pour les machines."""

from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from app.models.machine import MachineStatus


class MachineCreate(BaseModel):
    """Schéma d'entrée de l'API pour la création d'une nouvelle machine.

    Contrairement aux autres schémas, tous les champs matériels et logiciels sont
    obligatoires et excluent les métadonnées générées par le serveur (id, statut, IP).

    Attributes:
        name: Nom de la machine (1 à 64 caractères).
        os: Système d'exploitation (1 à 64 caractères).
        cpu: Nombre de cœurs CPU (entre 1 et 16).
        ram_mb: Mémoire vive en Mo (entre 128 et 16384).
        disk_gb: Capacité disque en Go (entre 1 et 500).
    """

    name: str = Field(min_length=1, max_length=64)
    os: str = Field(min_length=1, max_length=64)
    cpu: int = Field(ge=1, le=16)
    ram_mb: int = Field(ge=128, le=16384)
    disk_gb: int = Field(ge=1, le=500)


class MachineUpdate(BaseModel):
    """Schéma d'entrée de l'API pour la mise à jour partielle d'une machine (PATCH).

    Se distingue de `MachineCreate` par le caractère optionnel de tous ses champs,
    permettant de ne modifier que les propriétés souhaitées.

    Attributes:
        name: Nouveau nom de la machine, si modifié.
        os: Nouveau système d'exploitation, si modifié.
        cpu: Nouveau nombre de cœurs CPU, si modifié.
        ram_mb: Nouvelle capacité mémoire en Mo, si modifiée.
        disk_gb: Nouvelle capacité disque en Go, si modifiée.
    """

    name: str | None = Field(default=None, min_length=1, max_length=64)
    os: str | None = Field(default=None, min_length=1, max_length=64)
    cpu: int | None = Field(default=None, ge=1, le=16)
    ram_mb: int | None = Field(default=None, ge=128, le=16384)
    disk_gb: int | None = Field(default=None, ge=1, le=500)


class MachineRead(BaseModel):
    """Schéma de sortie de l'API représentant une machine retournée au client.

    Contrairement aux schémas d'entrée, il expose les champs gérés par le système
    (`id`, `ip_address`, `status`, `created_at`).

    Attributes:
        id: Identifiant unique de la machine.
        name: Nom de la machine.
        os: Système d'exploitation installé.
        cpu: Nombre de cœurs CPU alloués.
        ram_mb: Mémoire vive allouée en Mo.
        disk_gb: Capacité disque allouée en Go.
        ip_address: Adresse IP assignée, ou None si indisponible.
        status: État actuel du cycle de vie de la machine.
        created_at: Date et heure de création en UTC.
    """

    id: int
    name: str
    os: str
    cpu: int
    ram_mb: int
    disk_gb: int
    ip_address: str | None = Field(default=None)
    status: MachineStatus
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
