from __future__ import annotations
import argparse
from typing import Any

from rich.console import Console
from rich.table import Table

from models.project import Project
from models.task import Task
from models.user import User
from utils.storage import load_data, save_data

console = Console()


def _next_id(items: list[dict[str, Any]]) -> int:
    return 1 if not items else max(int(item["id"]) for item in items) + 1


def _find_user(data: dict[str, list[dict[str, Any]]], name: str) -> dict[str, Any] | None:
    return next(
        (user for user in data["users"] if user["name"].strip().lower() == name.strip().lower()),
        None,
    )


def _find_project(data: dict[str, list[dict[str, Any]]], title: str) -> dict[str, Any] | None:
    return next(
        (project for project in data["projects"] if project["title"].strip().lower() == title.strip().lower()),
        None,
    )


def _find_task(data: dict[str, list[dict[str, Any]]], task_id: int) -> dict[str, Any] | None:
    return next((task for task in data["tasks"] if int(task["id"]) == task_id), None)


def _get_user_by_id(data: dict[str, list[dict[str, Any]]], user_id: int) -> str:
    user = next((user for user in data["users"] if int(user["id"]) == user_id), None)
    return user["name"] if user else "Unknown"


def _get_project_by_id(data: dict[str, list[dict[str, Any]]], project_id: int) -> str:
    project = next((project for project in data["projects"] if int(project["id"]) == project_id), None)
    return project["title"] if project else "Unknown"


def add_user(args: argparse.Namespace) -> None:
    data = load_data()
    if _find_user(data, args.name):
        console.print(f"[yellow]User '{args.name}' already exists. No action taken.[/]")
        return

    user = User(id=_next_id(data["users"]), name=args.name)
    data["users"].append(user.to_dict())
    save_data(data)
    console.print(f"[green]Added user:[/] {args.name}")


def list_users(_: argparse.Namespace) -> None:
    data = load_data()
    if not data["users"]:
        console.print("[cyan]No users found.[/]")
        return

    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Projects", justify="right")

    for user in data["users"]:
        table.add_row(str(user["id"]), user["name"], str(len(user.get("project_ids", []))))

    console.print(table)


def add_project(args: argparse.Namespace) -> None:
    data = load_data()
    user = _find_user(data, args.user)
    if not user:
        console.print(f"[red]User '{args.user}' not found. Add the user before creating a project.[/]")
        return

    if _find_project(data, args.title):
        console.print(f"[yellow]Project '{args.title}' already exists. No action taken.[/]")
        return

    project = Project(
        id=_next_id(data["projects"]),
        title=args.title,
        description=args.description or "",
        user_id=int(user["id"]),
    )
    data["projects"].append(project.to_dict())
    user.setdefault("project_ids", []).append(project.id)
    save_data(data)
    console.print(f"[green]Added project:[/] {args.title} assigned to {args.user}")


def list_projects(args: argparse.Namespace) -> None:
    data = load_data()
    projects = data["projects"]

    if args.user:
        user = _find_user(data, args.user)
        if not user:
            console.print(f"[red]User '{args.user}' does not exist.[/]")
            return
        projects = [p for p in projects if int(p["user_id"]) == int(user["id"])]

    if args.query:
        projects = [
            p for p in projects
            if args.query.strip().lower() in p["title"].strip().lower()
            or args.query.strip().lower() in p.get("description", "").strip().lower()
        ]

    if not projects:
        console.print("[cyan]No projects matched your criteria.[/]")
        return

    table = Table(title="Projects")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Owner")
    table.add_column("Tasks", justify="right")
    table.add_column("Description")

    for project in projects:
        owner_name = _get_user_by_id(data, int(project["user_id"]))
        table.add_row(
            str(project["id"]),
            project["title"],
            owner_name,
            str(len(project.get("task_ids", []))),
            project.get("description", ""),
        )

    console.print(table)


def add_task(args: argparse.Namespace) -> None:
    data = load_data()
    project = _find_project(data, args.project)
    if not project:
        console.print(f"[red]Project '{args.project}' not found. Add the project before creating tasks.[/]")
        return

    contributors = []
    if args.contributors:
        for name in [name.strip() for name in args.contributors.split(",") if name.strip()]:
            user = _find_user(data, name)
            if not user:
                console.print(f"[red]Contributor '{name}' does not exist. Please add the user first.[/]")
                return
            contributors.append(int(user["id"]))

    task = Task(
        id=_next_id(data["tasks"]),
        title=args.title,
        description=args.description or "",
        project_id=int(project["id"]),
        contributor_ids=contributors,
    )
    data["tasks"].append(task.to_dict())
    project.setdefault("task_ids", []).append(task.id)
    save_data(data)
    console.print(f"[green]Added task:[/] {args.title} to project {args.project}")


def list_tasks(args: argparse.Namespace) -> None:
    data = load_data()
    tasks = data["tasks"]

    if args.project:
        project = _find_project(data, args.project)
        if not project:
            console.print(f"[red]Project '{args.project}' not found.[/]")
            return
        tasks = [task for task in tasks if int(task["project_id"]) == int(project["id"])]

    if args.status:
        status = args.status.strip().lower()
        if status not in {"pending", "completed"}:
            console.print("[red]Status must be 'pending' or 'completed'.[/]")
            return
        tasks = [task for task in tasks if task["completed"] == (status == "completed")]

    if not tasks:
        console.print("[cyan]No tasks matched your criteria.[/]")
        return

    table = Table(title="Tasks")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Project")
    table.add_column("Status")
    table.add_column("Contributors")

    for task in tasks:
        project_name = _get_project_by_id(data, int(task["project_id"]))
        contributors = ", ".join(
            _get_user_by_id(data, int(user_id)) for user_id in task.get("contributor_ids", [])
        )
        table.add_row(
            str(task["id"]),
            task["title"],
            project_name,
            "completed" if task["completed"] else "pending",
            contributors,
        )

    console.print(table)


def complete_task(args: argparse.Namespace) -> None:
    data = load_data()
    task = _find_task(data, args.task_id)
    if not task:
        console.print(f"[red]Task with ID {args.task_id} not found.[/]")
        return

    if task["completed"]:
        console.print(f"[yellow]Task '{task['title']}' is already completed.[/]")
        return

    task["completed"] = True
    save_data(data)
    console.print(f"[green]Marked task as completed:[/] {task['title']}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Python Project Management CLI Tool",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command")

    add_user_parser = subparsers.add_parser("add-user", help="Create a new user")
    add_user_parser.add_argument("--name", required=True, help="Name of the user")
    add_user_parser.set_defaults(func=add_user)

    subparsers.add_parser("list-users", help="List all users").set_defaults(func=list_users)

    add_project_parser = subparsers.add_parser("add-project", help="Create a new project")
    add_project_parser.add_argument("--user", required=True, help="Owner name for the project")
    add_project_parser.add_argument("--title", required=True, help="Project title")
    add_project_parser.add_argument("--description", help="Optional project description")
    add_project_parser.set_defaults(func=add_project)

    list_project_parser = subparsers.add_parser("list-projects", help="List projects")
    list_project_parser.add_argument("--user", help="Filter projects by owner")
    list_project_parser.add_argument("--query", help="Search text in title or description")
    list_project_parser.set_defaults(func=list_projects)

    add_task_parser = subparsers.add_parser("add-task", help="Create a new task")
    add_task_parser.add_argument("--project", required=True, help="Project title to add the task to")
    add_task_parser.add_argument("--title", required=True, help="Task title")
    add_task_parser.add_argument("--description", help="Optional task description")
    add_task_parser.add_argument(
        "--contributors",
        help="Comma-separated list of existing user names assigned to this task",
    )
    add_task_parser.set_defaults(func=add_task)

    list_task_parser = subparsers.add_parser("list-tasks", help="List tasks")
    list_task_parser.add_argument("--project", help="Filter tasks by project title")
    list_task_parser.add_argument("--status", choices=["pending", "completed"], help="Filter tasks by status")
    list_task_parser.set_defaults(func=list_tasks)

    complete_task_parser = subparsers.add_parser("complete-task", help="Mark a task as completed")
    complete_task_parser.add_argument("--task-id", type=int, required=True, help="Task ID to mark completed")
    complete_task_parser.set_defaults(func=complete_task)

    return parser


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    if not getattr(args, "command", None):
        parser.print_help()
        return 1

    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
