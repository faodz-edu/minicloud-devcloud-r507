"""Configuration de l'application MiniCloud.

Toutes les valeurs sont lues depuis les variables d'environnement ou le
fichier ``.env`` à la racine du projet. L'absence d'une variable fait
échouer le démarrage immédiatement, ce qui est voulu : une configuration
incomplète ne doit pas passer .
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres de l'application, chargés depuis l'environnement.

    Chaque attribut correspond à une variable d'environnement du même nom
    en majuscules (``database_url`` → ``DATABASE_URL``). Aucun attribut
    n'a de valeur par défaut : un secret oublié provoque une erreur au
    démarrage plutôt qu'un comportement silencieusement non sécurisé.

    Attributes:
        database_url: URL de connexion à la base de données. En
            développement, pointe vers SQLite (``sqlite:///./dev.db``) ;
            en production, vers PostgreSQL.
        jwt_secret_key: Clé secrète utilisée pour signer et vérifier les
            tokens JWT. Doit être une valeur aléatoire d'au moins 32
            octets.
        aes_key: Clé utilisée pour le chiffrement AES des secrets stockés
            en base (clés SSH, mots de passe). Doit être une valeur
            aléatoire d'au moins 32 octets.
    """

    database_url: str
    jwt_secret_key: str
    aes_key: str
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    docker_machine_image: str = "minicloud-machine"
    ssh_public_key_path: str = "~/.minicloud/platform_ed25519.pub"


settings = Settings()
