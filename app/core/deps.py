from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session
from app.core.database import get_session
from app.core.security import decode_access_token
from app.models.user import User
from app.services import user as svc

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)
) -> User:
    """Décode le jeton JWT fourni et renvoie l'utilisateur associé.

    Args:
        token: Jeton d'accès Bearer extrait de l'en-tête Authorization.
        session: Session active de base de données.

    Returns:
        User: L'instance de l'utilisateur authentifié.

    Raises:
        HTTPException: Erreur 401 si le jeton est absent, invalide,
            expiré ou si l'utilisateur n'existe plus.
    """
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    sub = decode_access_token(token)

    if sub is None:
        raise credentials_exception
    try:
        sub = int(sub)
    except ValueError:
        raise credentials_exception

    user = svc.get_user_by_id(session, sub)

    if user is None:
        raise credentials_exception
    return user
