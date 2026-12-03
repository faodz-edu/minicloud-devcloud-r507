"""Fournit les opérations CRUD en base de données pour les machines."""

from sqlmodel import Session, select
from app.schemas.machine import MachineCreate, MachineUpdate
from app.models.machine import Machine


def create_machine(session: Session, data: MachineCreate) -> Machine:
    """Crée une machine en base de données à partir des données validées.

    Args:
        session: Session de base de données utilisée pour l'écriture.
        data: Données de la machine à créer, déjà validées par Pydantic.

    Returns:
        La machine créée, avec son identifiant et sa date de création.
    """

    machine = Machine(**data.model_dump())
    session.add(machine)
    session.commit()
    session.refresh(machine)
    return machine


def list_machines(session: Session, skip: int = 0, limit: int = 100) -> list[Machine]:
    """Récupère une liste de machines depuis la base de données.

    Args:
        session: Session de base de données utilisée pour la lecture.
        skip: Nombre d'enregistrements à ignorer au début (0 par défaut).
        limit: Nombre maximal de machines à retourner (100 par défaut).

    Returns:
        Liste des instances `Machine` correspondant aux critères de pagination.
    """
    return session.exec(
        select(Machine).order_by(Machine.id).offset(skip).limit(limit)
    ).all()


def get_machine(session: Session, machine_id: int) -> Machine | None:
    """Récupère une machine de la base de données à partir de son id

    Args:
        session: Session de base de données utilisée pour la lecture.
        machine_id: L'id de la machine a récupérer

    Returns:
        L'objet de notre machine ou None si rien
    """
    return session.get(Machine, machine_id)


def update_machine(session: Session, machine: Machine, data: MachineUpdate) -> Machine:
    """Met à jour partiellement une machine existante en base de données.

    Args:
        session: Session de base de données utilisée pour l'écriture.
        machine: Instance `Machine` existante à modifier.
        data: Nouvelles valeurs partielles validées par `MachineUpdate`.

    Returns:
        L'instance `Machine` mise à jour et rafraîchie.
    """
    machine.sqlmodel_update(data.model_dump(exclude_unset=True))
    session.add(machine)
    session.commit()
    session.refresh(machine)
    return machine


def delete_machine(session: Session, machine: Machine) -> None:
    """Supprime définitivement une machine de la base de données.

    Args:
        session: Session de base de données utilisée pour l'écriture.
        machine: Instance `Machine` à supprimer.
    """
    session.delete(machine)
    session.commit()
