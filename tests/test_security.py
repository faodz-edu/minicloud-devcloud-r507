"""Test pour les fonctions de hachage et la vérification des mots de passe"""

from app.core.security import hash_password, verify_password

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
