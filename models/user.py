from __future__ import annotations
from dataclasses import dataclass
from .base import BaseModel

@dataclass
class Person(BaseModel):
    """Simple base for any person-like model."""
    name: str = ""

@dataclass
class User(Person):
    """User model with validation and helper methods."""
    email: str = ""

    def __post_init__(self):
        if not self.name or not isinstance(self.name, str):
            raise ValueError("User.name must be a non-empty string")
        if not self.email or "@" not in self.email:
            raise ValueError("User.email must be a valid email address")

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "email": self.email}

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(id=data["id"], name=data["name"], email=data["email"])