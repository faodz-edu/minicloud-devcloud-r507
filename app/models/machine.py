from enum import Enum
from datetime import datetime, timezone
from sqlmodel import Field, SQLModel


class MachineStatus(str, Enum):
    CREATING = "creating"
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"


def utc_now():
    return datetime.now(timezone.utc)


class Machine(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    os: str
    cpu: int
    ram_mb: int
    disk_gb: int
    ip_address: str | None = Field(default=None)
    status: MachineStatus = MachineStatus.CREATING
    created_at: datetime = Field(default_factory=utc_now)
