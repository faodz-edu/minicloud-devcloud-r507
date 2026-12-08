"""Service de gestion des utilisateurs en base de données."""

from app.models.user import User
from sqlmodel import Session, select
from app.schemas.user import UserCreate
from app.core.security import hash_password


def get_user_by_email(session: Session, email: str) -> User | None:
    """Recherche un utilisateur par son adresse email normalisée."""
    email_normaliser = email.lower()
    req = select(User).where(User.email == email_normaliser)
    return session.exec(req).first()


def create_user(session: Session, data: UserCreate) -> User:
    """Crée un nouvel utilisateur avec son mot de passe haché."""
    user = User(email=data.email.lower(), hashed_password=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
