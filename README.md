# Python Project Management CLI Tool

A command-line project tracker that manages users, projects, and tasks with JSON persistence.

## Setup

1. Install dependencies:
   ```bash
   pip install pipenv
   pipenv install --dev
   pipenv shell
   ```

2. Run the CLI:
   ```bash
   python cli.py <command> [options]
   ```

## Commands

- `add-user --name "Alex"`
- `list-users`
- `add-project --user "Alex" --title "CLI Tool" --description "Build a project manager"
- `list-projects --user "Alex" --query "CLI"`
- `add-task --project "CLI Tool" --title "Implement add-task" --contributors "Alex"`
- `list-tasks --project "CLI Tool" --status pending`
- `complete-task --task-id 1`

## Data Persistence

The application stores data in `data/data.json`. The file is initialized automatically when the CLI is first run.

## Testing

Run the unit tests with:

```bash
pytest
```
