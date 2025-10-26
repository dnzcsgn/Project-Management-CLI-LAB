from __future__ import annotations
from rich.table import Table
from rich.console import Console

console = Console()

def print_users(users: list[dict]) -> None:
    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Email")
    for u in users:
        table.add_row(str(u["id"]), u["name"], u["email"])
    console.print(table)

def print_projects(projects: list[dict], include_owner: bool = True) -> None:
    table = Table(title="Projects")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Due Date")
    if include_owner:
        table.add_column("Owner User ID")
    table.add_column("#Tasks", justify="right")
    for p in projects:
        row = [str(p["id"]), p["title"], str(p.get("due_date", ""))]
        if include_owner:
            row.append(str(p.get("owner_user_id", "")))
        row.append(str(len(p.get("task_ids", []))))
        table.add_row(*row)
    console.print(table)

def print_tasks(tasks: list[dict]) -> None:
    table = Table(title="Tasks")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Status")
    table.add_column("Project ID", justify="right")
    table.add_column("Assigned User ID")
    for t in tasks:
        table.add_row(str(t["id"]), t["title"], t["status"], str(t["project_id"]), str(t.get("assigned_to_user_id", "")))
    console.print(table)