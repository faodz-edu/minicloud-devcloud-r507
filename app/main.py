"""Point d'entrée de l'API MiniCloud : création de l'application FastAPI."""

from fastapi import FastAPI
from pydantic import BaseModel

from app.routers.machine import router as machines_router
from app.routers.auth import router as auth_router


class HealthResponse(BaseModel):
    """Réponse de la route de santé.

    Le champ ``status`` vaut ``"ok"`` quand l'API fonctionne.
    """

    status: str


app = FastAPI(title="minicloud-devcloud-R507", version="0.1.0")
app.include_router(machines_router)
app.include_router(auth_router)


@app.get("/health", response_model=HealthResponse, status_code=200)
def health():
    """Indique que l'API est démarrée et répond aux requêtes.

    Cette route ne vérifie ni la base de données ni les machines : elle sert
    uniquement de test de disponibilité (par exemple pour Docker).
    """
    return {"status": "ok"}
