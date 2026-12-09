"""Route CRUD pour la gestion utilisateur"""

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.core.database import get_session
from app.schemas.user import UserCreate, UserRead
from app.services import user as svc
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.auth import Token
from app.core.security import create_access_token
from app.models.user import User
from app.core.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(data: UserCreate, session: Session = Depends(get_session)):
    """Crée un compte utilisateur, renvoie le profil créé ou 409 si l'email existe."""
    req = svc.get_user_by_email(session, data.email)
    if req is not None:
        raise HTTPException(409, detail="Email already registered")
    return svc.create_user(session, data)


@router.post("/login", response_model=Token, status_code=200)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
):
    """Authentifie un utilisateur et renvoie un jeton JWT d'accès.
    Renvoie une erreur 401 si l'email ou le mot de passe est invalide."""

    user = svc.authenticate_user(session, form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(str(user.id))
    return Token(access_token=token, token_type="bearer")


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user
