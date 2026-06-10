from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Task:
    id: int
    title: str
    description: str
    project_id: int
    completed: bool = False
    contributor_ids: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "project_id": self.project_id,
            "completed": self.completed,
            "contributor_ids": self.contributor_ids,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            description=str(data.get("description", "")),
            project_id=int(data["project_id"]),
            completed=bool(data.get("completed", False)),
            contributor_ids=list(data.get("contributor_ids", [])),
        )
