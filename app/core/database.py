"""Connexion à la base de données et gestion des sessions SQLModel.

L'engine est créé une seule fois au démarrage à partir de ``DATABASE_URL``.
La fonction ``get_session`` est une dépendance FastAPI : elle ouvre une
session par requête et la ferme automatiquement à la fin, qu'il y ait eu
une erreur ou non.
"""

from sqlmodel import create_engine, Session
from app.core.config import settings

connect_args = {}

if settings.database_url.startswith("sqlite"):
    # SQLite interdit par défaut l'utilisation d'une connexion dans un
    # thread différent de celui qui l'a créée. FastAPI exécute les routes
    # synchrones dans un pool de threads, ce qui déclencherait une erreur
    # sans cette option. Elle est sans danger ici car chaque requête reçoit
    # sa propre session et ne la partage jamais.
    connect_args["check_same_thread"] = False

engine = create_engine(settings.database_url, connect_args=connect_args)


def get_session():
    with Session(engine) as session:
        yield session
