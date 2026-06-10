from models.user import User
from models.project import Project
from models.task import Task
from utils import storage


def test_user_serialization():
    user = User(id=1, name="Alex")
    payload = user.to_dict()

    assert payload["id"] == 1
    assert payload["name"] == "Alex"
    assert payload["project_ids"] == []

    restored = User.from_dict(payload)
    assert restored == user


def test_project_serialization():
    project = Project(id=1, title="CLI Tool", description="Test project", user_id=1)
    payload = project.to_dict()

    assert payload["title"] == "CLI Tool"
    assert payload["description"] == "Test project"
    assert payload["user_id"] == 1

    restored = Project.from_dict(payload)
    assert restored == project


def test_task_serialization():
    task = Task(id=1, title="Implement CLI", description="Add commands", project_id=1, completed=False, contributor_ids=[1])
    payload = task.to_dict()

    assert payload["completed"] is False
    assert payload["contributor_ids"] == [1]

    restored = Task.from_dict(payload)
    assert restored == task


def test_storage_load_save(tmp_path, monkeypatch):
    storage_file = tmp_path / "data.json"
    monkeypatch.setattr(storage, "DATA_FILE", storage_file)

    expected = {"users": [], "projects": [], "tasks": []}
    storage.save_data(expected)
    result = storage.load_data()

    assert result == expected
