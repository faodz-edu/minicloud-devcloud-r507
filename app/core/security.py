"""Fonctions de sécurité : hachage et vérification des mots de passe."""

from pwdlib import PasswordHash
import jwt
from datetime import datetime, timedelta, timezone
from app.core.config import settings

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Calcule l'empreinte Argon2 d'un mot de passe.

    L'empreinte contient le sel et les paramètres de l'algorithme : deux appels
    avec le même mot de passe donnent donc deux empreintes différentes.

    Args:
        password: Mot de passe en clair.

    Returns:
        L'empreinte à stocker en base, jamais le mot de passe lui-même.
    """
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Vérifie qu'un mot de passe correspond à une empreinte.

    Args:
        password: Mot de passe en clair à tester.
        hashed_password: Empreinte stockée en base.

    Returns:
        True si le mot de passe correspond, False sinon.
    """
    return password_hash.verify(password, hashed_password)


# Empreinte factice utilisée lors de la connexion d'un email inexistant afin
# d'égaliser le temps de réponse et d'éviter les attaques par analyse temporelle.
DUMMY_HASH = hash_password("bonjour123")


def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    """Génère un jeton JWT signé contenant le sujet et sa date d'expiration."""
    if expires_delta is None:
        delta = timedelta(minutes=settings.access_token_expire_minutes)
    else:
        delta = expires_delta
    date_expiration = datetime.now(timezone.utc) + delta
    dico = {"sub": subject, "exp": date_expiration}
    return jwt.encode(dico, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> str | None:
    """Décode un jeton JWT et renvoie son sujet ('sub') s'il est valide.
    Renvoie None pour tout cas invalide sans en distinguer la cause."""
    try:
        return jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        ).get("sub")
    except jwt.InvalidTokenError:
        return None
