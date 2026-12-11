"""Fournit les opérations CRUD en base de données pour les machines."""

from sqlmodel import Session, select
from app.schemas.machine import MachineCreate, MachineUpdate
from app.models.machine import Machine
from sqlmodel import func


def create_machine(session: Session, data: MachineCreate, owner_id: int) -> Machine:
    """Crée une machine en base de données à partir des données validées.

    Args:
        session: Session de base de données utilisée pour l'écriture.
        data: Données de la machine à créer, déjà validées par Pydantic.
        owner_id: Id du créateur de la machine virtuelle

    Returns:
        La machine créée, avec son identifiant et sa date de création.
    """

    machine = Machine(**data.model_dump(), owner_id=owner_id)
    session.add(machine)
    session.commit()
    session.refresh(machine)
    return machine


def list_machines(
    session: Session,
    owner_id: int,
    skip: int = 0,
    limit: int = 100,
) -> list[Machine]:
    """Récupère une liste de machines depuis la base de données.

    Args:
        session: Session de base de données utilisée pour la lecture.
        skip: Nombre d'enregistrements à ignorer au début (0 par défaut).
        limit: Nombre maximal de machines à retourner (100 par défaut).
        owner_id: Id du créateur de la machine virtuelle

    Returns:
        Liste des instances `Machine` correspondant aux critères de pagination.
    """
    return session.exec(
        select(Machine)
        .where(Machine.owner_id == owner_id)
        .order_by(Machine.id)
        .offset(skip)
        .limit(limit)
    ).all()


def get_machine(session: Session, machine_id: int, owner_id: int) -> Machine | None:
    """Récupère une machine de la base de données à partir de son id

    Args:
        session: Session de base de données utilisée pour la lecture.
        machine_id: L'id de la machine a récupérer
        owner_id: Id du créateur de la machine virtuelle

    Returns:
        L'objet de notre machine ou None si rien
    """
    req = select(Machine).where(Machine.id == machine_id, Machine.owner_id == owner_id)
    return session.exec(req).first()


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


def get_machine_by_name(session: Session, owner_id: int, name: str) -> Machine | None:
    """Récupère une machine par son nom pour un propriétaire donné.

    Args:
        session: Session de base de données utilisée pour la lecture.
        owner_id: Identifiant de l'utilisateur propriétaire.
        name: Nom exact de la machine recherchée.

    Returns:
        L'instance `Machine` correspondante, ou None si elle n'existe pas
        ou n'appartient pas à ce propriétaire.
    """

    req = select(Machine).where(Machine.owner_id == owner_id, Machine.name == name)
    return session.exec(req).first()


def count_machines(session: Session, owner_id: int) -> int:
    """Compte le nombre total de machines appartenant à un utilisateur.

    Args:
        session: Session de base de données utilisée pour la lecture.
        owner_id: Identifiant de l'utilisateur propriétaire.

    Returns:
        Le nombre entier de machines détenues par cet utilisateur.
    """

    req = select(func.count()).select_from(Machine).where(Machine.owner_id == owner_id)
    return session.exec(req).one()
