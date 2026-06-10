from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Project:
    id: int
    title: str
    description: str
    user_id: int
    task_ids: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "user_id": self.user_id,
            "task_ids": self.task_ids,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Project":
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            description=str(data.get("description", "")),
            user_id=int(data["user_id"]),
            task_ids=list(data.get("task_ids", [])),
        )
