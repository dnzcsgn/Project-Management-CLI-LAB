from __future__ import annotations
from dataclasses import dataclass, field
from typing import ClassVar

@dataclass
class BaseModel:
    """Base model class to auto-generate IDs and sync counters."""
    id: int = field(default=0)
    _id_counter: ClassVar[int] = 0

    @classmethod
    def next_id(cls) -> int:
        cls._id_counter += 1
        return cls._id_counter

    @classmethod
    def sync_counter(cls, existing_max: int) -> None:
        """Update counter when loading saved data."""
        cls._id_counter = max(cls._id_counter, existing_max)