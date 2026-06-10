from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class User:
    id: int
    name: str
    project_ids: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "User":
        return cls(
            id=int(data["id"]),
            name=str(data["name"]),
            project_ids=list(data.get("project_ids", [])),
        )
