"""Schémas Pydantic pour la création et la lecture des utilisateurs."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import datetime
from app.models.user import UserRole


class UserCreate(BaseModel):
    """Schéma de validation pour la création d'un utilisateur.

    Attributes:
        email: Adresse e-mail valide de l'utilisateur.
        password: Mot de passe en clair, compris entre 8 et 128 caractères.
    """

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    """Schéma de sortie représentant un utilisateur existant.

    Attributes:
        id: Identifiant unique de l'utilisateur.
        email: Adresse e-mail de l'utilisateur.
        role: Rôle applicatif attribué à l'utilisateur.
        max_machines: Quota maximal de machines autorisées pour l'utilisateur.
        created_at: Horodatage de création du compte.
        model_config: Configuration Pydantic permettant l'instanciation depuis
            les attributs d'un objet (ex. : modèle ORM).
    """

    id: int
    email: EmailStr
    role: UserRole
    max_machines: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
