"""Service de gestion des utilisateurs en base de données."""

from app.models.user import User
from sqlmodel import Session, select
from app.schemas.user import UserCreate
from app.core.security import hash_password
from app.core.security import verify_password, DUMMY_HASH


def get_user_by_email(session: Session, email: str) -> User | None:
    """Recherche un utilisateur par son adresse email normalisée."""
    email_normaliser = email.lower()
    req = select(User).where(User.email == email_normaliser)
    return session.exec(req).first()


def get_user_by_id(session: Session, id: int) -> User | None:
    """Recherche un utilisateur par son id."""
    return session.get(User, id)


def create_user(session: Session, data: UserCreate) -> User:
    """Crée un nouvel utilisateur avec son mot de passe haché."""
    user = User(email=data.email.lower(), hashed_password=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def authenticate_user(session: Session, email: str, password: str) -> User | None:
    """Vérifie les identifiants d'un utilisateur et le renvoie s'ils sont valides."""
    user = get_user_by_email(session, email)
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
