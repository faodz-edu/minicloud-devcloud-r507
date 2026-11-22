from fastapi import FastAPI
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


app = FastAPI(title="minicloud-devcloud-R507", version="0.1.0")


@app.get("/health", response_model=HealthResponse, status_code=200)
def health():
    return {"status": "ok"}
