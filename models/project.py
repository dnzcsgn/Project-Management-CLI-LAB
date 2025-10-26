from __future__ import annotations
from dataclasses import dataclass, field
from dateutil import parser
from .base import BaseModel

@dataclass
class Project(BaseModel):
    """Represents a project owned by a user, with multiple tasks."""
    title: str = ""
    description: str = ""
    due_date: str | None = None  
    owner_user_id: int = 0
    task_ids: list[int] = field(default_factory=list)

    def __post_init__(self):
        if not self.title:
            raise ValueError("Project.title is required")
        if self.due_date is not None:
            try:
                d = parser.parse(self.due_date).date() if isinstance(self.due_date, str) else self.due_date
                self.due_date = d.isoformat()
            except Exception as e:
                raise ValueError(f"Invalid due_date: {e}")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_user_id": self.owner_user_id,
            "task_ids": self.task_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            owner_user_id=data["owner_user_id"],
            task_ids=list(data.get("task_ids", [])),
        )