"""Test pour les fonctions de hachage et la vérification des mots de passe"""

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    timedelta,
)

PASSWORD = "bonjour"


def test_verify_correct_password():
    """Vérifie que la fonction verify_password fonctionne"""
    password_hash = hash_password(PASSWORD)
    assert verify_password(PASSWORD, password_hash) is True


def test_verify_wrong_password():
    """Vérifie que la fonction verify_password détecte bien les erreurs"""
    password_hash = hash_password(PASSWORD)
    assert verify_password("Bonjour", password_hash) is False


def test_hash_is_not_plain_password():
    """vérifie que la fonction hash_password hash bien le mot de passe"""
    password_hash = hash_password(PASSWORD)
    assert PASSWORD != password_hash


def test_access_token_round_trip():
    """Vérifie qu'un jeton valide renvoie bien le sujet d'origine au décodage."""
    token = create_access_token("42")
    assert decode_access_token(token) == "42"


def test_expired_token_rejected():
    """Vérifie qu'un jeton dont la date est expirée renvoie None."""
    token = create_access_token("42", expires_delta=timedelta(seconds=-1))
    assert decode_access_token(token) is None


def test_invalid_token_rejected():
    """Vérifie qu'une chaîne mal formée ou falsifiée renvoie None."""
    assert decode_access_token("not-a-token") is None
