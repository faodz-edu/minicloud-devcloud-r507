"""Schémas Pydantic pour l'authentification et les jetons JWT."""

from pydantic import BaseModel


class Token(BaseModel):
    """Réponse renvoyée après une authentification réussie."""

    access_token: str
    token_type: str
