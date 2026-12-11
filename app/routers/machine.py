"""Routes CRUD de l'API pour la gestion des machines."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.core.database import get_session
from app.schemas.machine import MachineCreate, MachineRead, MachineUpdate
from app.services import machine as svc
from app.models.user import User
from app.core.deps import get_current_user

router = APIRouter(prefix="/machines", tags=["Machines"])


@router.get("/", response_model=list[MachineRead])
def list_machines(
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Liste les machines de l'utilisateur connecté avec pagination.

    Paramètres :
    - ``skip`` : nombre d'éléments à ignorer au début (défaut : 0).
    - ``limit`` : nombre maximal de machines retournées (défaut : 100).

    Lève une erreur HTTP 401 si le jeton est absent ou invalide.
    """
    return svc.list_machines(session, current_user.id, skip, limit)


@router.post("/", response_model=MachineRead, status_code=201)
def create_machine(
    data: MachineCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Crée une nouvelle machine pour l'utilisateur connecté.

    Retourne l'instance créée avec son identifiant et le code HTTP 201.
    Lève HTTP 401 si non authentifié, HTTP 403 si le quota maximal est
    atteint, ou HTTP 409 si le nom est déjà utilisé par ce compte.
    """
    if svc.count_machines(session, current_user.id) >= current_user.max_machines:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Machine quota reached"
        )
    if svc.get_machine_by_name(session, current_user.id, data.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have a machine with this name",
        )
    return svc.create_machine(session, data, current_user.id)


@router.get("/{machine_id}", response_model=MachineRead)
def get_machine(
    machine_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Récupère les détails d'une machine de l'utilisateur connecté.

    Lève HTTP 401 si le jeton est absent ou invalide, et HTTP 404 si la
    machine est introuvable ou appartient à un autre utilisateur.
    """
    m = svc.get_machine(session, machine_id, current_user.id)
    if m is None:
        raise HTTPException(404, detail="Machine not found")
    return m


@router.patch("/{machine_id}", response_model=MachineRead)
def update_machine(
    machine_id: int,
    data: MachineUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Met à jour partiellement une machine de l'utilisateur connecté.

    Lève HTTP 401 si non authentifié, HTTP 404 si la machine est introuvable
    ou appartient à un autre compte, et HTTP 409 si le nouveau nom existe déjà.
    """
    m = svc.get_machine(session, machine_id, current_user.id)
    if m is None:
        raise HTTPException(404, detail="Machine not found")
    if data.name is not None and data.name != m.name:
        if svc.get_machine_by_name(session, current_user.id, data.name) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You already have a machine with this name",
            )
    return svc.update_machine(session, m, data)


@router.delete("/{machine_id}", status_code=204)
def delete_machine(
    machine_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Supprime définitivement une machine de l'utilisateur connecté.

    Retourne une réponse vide avec le code HTTP 204. Lève HTTP 401 si non
    authentifié, et HTTP 404 si la machine est introuvable ou à un autre.
    """
    m = svc.get_machine(session, machine_id, current_user.id)
    if m is None:
        raise HTTPException(404, detail="Machine not found")
    svc.delete_machine(session, m)
