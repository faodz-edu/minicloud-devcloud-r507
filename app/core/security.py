"""Fonctions de sécurité : hachage et vérification des mots de passe."""

from pwdlib import PasswordHash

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
