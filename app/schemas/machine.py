from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from app.models.machine import MachineStatus


class MachineCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    os: str = Field(min_length=1, max_length=64)
    cpu: int = Field(ge=1, le=16)
    ram_mb: int = Field(ge=128, le=16384)
    disk_gb: int = Field(ge=1, le=500)


class MachineUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=64)
    os: str | None = Field(default=None, min_length=1, max_length=64)
    cpu: int | None = Field(default=None, ge=1, le=16)
    ram_mb: int | None = Field(default=None, ge=128, le=16384)
    disk_gb: int | None = Field(default=None, ge=1, le=500)


class MachineRead(BaseModel):
    id: int
    name: str
    os: str
    cpu: int
    ram_mb: int
    disk_gb: int
    ip_address: str | None = Field(default=None)
    status: MachineStatus
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
