"""Route CRUD pour la gestion utilisateur"""

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.core.database import get_session
from app.schemas.user import UserCreate, UserRead
from app.services import user as svc

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(data: UserCreate, session: Session = Depends(get_session)):
    """Crée un compte utilisateur, renvoie le profil créé ou 409 si l'email existe."""
    req = svc.get_user_by_email(session, data.email)
    if req is not None:
        raise HTTPException(409, detail="Email already registered")
    return svc.create_user(session, data)
