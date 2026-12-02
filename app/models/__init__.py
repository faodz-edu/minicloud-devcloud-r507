"""Expose les modèles SQLModel pour les rendre visibles par Alembic."""

from app.models.machine import Machine

__all__ = ["Machine"]
