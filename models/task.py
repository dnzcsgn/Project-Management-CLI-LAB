from __future__ import annotations
from dataclasses import dataclass
from .base import BaseModel

VALID_STATUSES = {"todo", "in_progress", "done"}

@dataclass
class Task(BaseModel):
    """A task inside a project; optionally assigned to a user."""
    title: str = ""
    status: str = "todo"
    project_id: int = 0
    assigned_to_user_id: int | None = None

    def __post_init__(self):
        if not self.title:
            raise ValueError("Task.title is required")
        self.status = self.status  # trigger property validation

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        v = (value or "").lower()
        if v not in VALID_STATUSES:
            raise ValueError(f"Task.status must be one of {sorted(VALID_STATUSES)}")
        self._status = v

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "project_id": self.project_id,
            "assigned_to_user_id": self.assigned_to_user_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=data["id"],
            title=data["title"],
            status=data.get("status", "todo"),
            project_id=data["project_id"],
            assigned_to_user_id=data.get("assigned_to_user_id"),
        )