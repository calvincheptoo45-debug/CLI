from __future__ import annotations
import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_FILE = DATA_DIR / "data.json"


def _initial_data() -> dict[str, list[Any]]:
    return {"users": [], "projects": [], "tasks": []}


def ensure_data_file() -> Path:
    path = DATA_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.stat().st_size == 0:
        path.write_text(json.dumps(_initial_data(), indent=2), encoding="utf-8")
    return path


def load_data() -> dict[str, list[Any]]:
    path = ensure_data_file()
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
            if not isinstance(data, dict):
                raise ValueError("Stored data must be a JSON object")
            return data
    except (json.JSONDecodeError, ValueError):
        save_data(_initial_data())
        return _initial_data()


def save_data(data: dict[str, list[Any]]) -> None:
    path = ensure_data_file()
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
