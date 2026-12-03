"""Routes CRUD de l'API pour la gestion des machines."""

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.core.database import get_session
from app.schemas.machine import MachineCreate, MachineRead, MachineUpdate
from app.services import machine as svc

router = APIRouter(prefix="/machines", tags=["Machines"])


@router.get("/", response_model=list[MachineRead])
def list_machines(
    skip: int = 0, limit: int = 100, session: Session = Depends(get_session)
):
    """Liste les machines enregistrées avec pagination.

    Paramètres :
    - ``skip`` : nombre d'éléments à ignorer au début (défaut : 0).
    - ``limit`` : nombre maximal de machines retournées (défaut : 100).
    """
    return svc.list_machines(session, skip, limit)


@router.post("/", response_model=MachineRead, status_code=201)
def create_machine(data: MachineCreate, session: Session = Depends(get_session)):
    """Crée une nouvelle machine en base à partir des données fournies.

    Retourne l'instance créée avec son identifiant et le code HTTP 201.
    """
    return svc.create_machine(session, data)


@router.get("/{machine_id}", response_model=MachineRead)
def get_machine(machine_id: int, session: Session = Depends(get_session)):
    """Récupère les détails d'une machine via son identifiant.

    Lève une erreur HTTP 404 si aucune machine ne correspond à ``machine_id``.
    """
    m = svc.get_machine(session, machine_id)
    if m is None:
        raise HTTPException(404, detail="Machine not found")
    return m


@router.patch("/{machine_id}", response_model=MachineRead)
def update_machine(
    machine_id: int, data: MachineUpdate, session: Session = Depends(get_session)
):
    """Met à jour partiellement une machine existante.

    Lève une erreur HTTP 404 si la machine est introuvable, sinon applique les
    modifications présentes dans ``data`` et retourne la machine mise à jour.
    """
    m = svc.get_machine(session, machine_id)
    if m is None:
        raise HTTPException(404, detail="Machine not found")
    return svc.update_machine(session, m, data)


@router.delete("/{machine_id}", status_code=204)
def delete_machine(machine_id: int, session: Session = Depends(get_session)):
    """Supprime définitivement une machine existante.

    Lève une erreur HTTP 404 si la machine est introuvable, sinon la supprime
    et retourne une réponse vide avec le code HTTP 204.
    """
    m = svc.get_machine(session, machine_id)
    if m is None:
        raise HTTPException(404, detail="Machine not found")
    svc.delete_machine(session, m)
