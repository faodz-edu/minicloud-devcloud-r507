from datetime import datetime
from enum import Enum
from sqlmodel import Field, SQLModel
from app.models.machine import utc_now


class UserRole(str, Enum):
    """Rôles disponibles pour un utilisateur de l'application."""

    ADMIN = "admin"
    USER = "user"


class User(SQLModel, table=True):
    """Représente un compte utilisateur persisté en base de données.

    Attributes:
        id: Identifiant unique auto-incrémenté en base, ou ``None`` avant
            insertion.
        email: Adresse e-mail unique utilisée pour l'identification, indexée
            en base.
        hashed_password: Mot de passe déjà haché (ne jamais stocker en clair).
        role: Rôle fonctionnel de l'utilisateur (``UserRole.USER`` par défaut).
        max_machines: Quota maximal de machines autorisées pour l'utilisateur
            (5 par défaut).
        created_at: Horodatage de création du compte, généré automatiquement
            via ``utc_now``.
    """

    __tablename__ = "users"
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: UserRole = UserRole.USER
    max_machines: int = 5
    created_at: datetime = Field(default_factory=utc_now)
