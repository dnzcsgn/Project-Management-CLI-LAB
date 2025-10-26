from __future__ import annotations
import os
import argparse
from typing import Optional
from storage.db import DB
from utils.io import print_users, print_projects, print_tasks

def get_db() -> DB:
    db_path = os.environ.get("PM_CLI_DB")
    if db_path:
        from pathlib import Path
        return DB(Path(db_path))
    return DB()

def cmd_add_user(args):
    db = get_db()
    user = db.add_user(args.name, args.email)
    print(f"✅ Added user #{user.id}: {user.name} <{user.email}>")

def cmd_list_users(args):
    db = get_db()
    users = [u.to_dict() for u in db.all_users()]
    print_users(users)

def cmd_add_project(args):
    db = get_db()
    user = db.find_user_by_name(args.user)
    if not user:
        raise SystemExit(f"User '{args.user}' not found")
    project = db.add_project(user.id, args.title, args.description or "", args.due_date)
    print(f"✅ Added project #{project.id} '{project.title}' for user {user.name}")

def cmd_list_projects(args):
    db = get_db()
    projects = db.all_projects()
    if args.user:
        user = db.find_user_by_name(args.user)
        if not user:
            raise SystemExit(f"User '{args.user}' not found")
        projects = [p for p in projects if p.owner_user_id == user.id]
    print_projects([p.to_dict() for p in projects])

def cmd_add_task(args):
    db = get_db()
    project = db.find_project_by_title(args.project)
    if not project:
        raise SystemExit(f"Project '{args.project}' not found")
    assigned_id: Optional[int] = None
    if args.assigned_to:
        user = db.find_user_by_name(args.assigned_to)
        if not user:
            raise SystemExit(f"Assigned user '{args.assigned_to}' not found")
        assigned_id = user.id
    task = db.add_task(project.id, args.title, assigned_id)
    print(f"✅ Added task #{task.id} '{task.title}' to project '{project.title}'")

def cmd_list_tasks(args):
    db = get_db()
    tasks = db.all_tasks()
    if args.project:
        proj = db.find_project_by_title(args.project)
        if not proj:
            raise SystemExit(f"Project '{args.project}' not found")
        tasks = [t for t in tasks if t.project_id == proj.id]
    if args.user:
        user = db.find_user_by_name(args.user)
        if not user:
            raise SystemExit(f"User '{args.user}' not found")
        tasks = [t for t in tasks if t.assigned_to_user_id == user.id]
    print_tasks([t.to_dict() for t in tasks])

def cmd_complete_task(args):
    db = get_db()
    task = db.update_task_status(args.task_id, "done")
    print(f"✅ Task #{task.id} marked done")

def cmd_assign_task(args):
    db = get_db()
    user = db.find_user_by_name(args.user)
    if not user:
        raise SystemExit(f"User '{args.user}' not found")
    task = db.assign_task(args.task_id, user.id)
    print(f"✅ Task #{task.id} assigned to {user.name}")

def build_parser():
    p = argparse.ArgumentParser(prog="pm", description="Project Management CLI")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("add-user"); sp.add_argument("--name", required=True); sp.add_argument("--email", required=True)
    sp.set_defaults(func=cmd_add_user)

    sp = sub.add_parser("list-users"); sp.set_defaults(func=cmd_list_users)

    sp = sub.add_parser("add-project"); sp.add_argument("--user", required=True); sp.add_argument("--title", required=True)
    sp.add_argument("--description"); sp.add_argument("--due-date", dest="due_date")
    sp.set_defaults(func=cmd_add_project)

    sp = sub.add_parser("list-projects"); sp.add_argument("--user"); sp.set_defaults(func=cmd_list_projects)

    sp = sub.add_parser("add-task"); sp.add_argument("--project", required=True); sp.add_argument("--title", required=True)
    sp.add_argument("--assigned-to", dest="assigned_to"); sp.set_defaults(func=cmd_add_task)

    sp = sub.add_parser("list-tasks"); sp.add_argument("--project"); sp.add_argument("--user")
    sp.set_defaults(func=cmd_list_tasks)

    sp = sub.add_parser("complete-task"); sp.add_argument("--task-id", type=int, required=True)
    sp.set_defaults(func=cmd_complete_task)

    sp = sub.add_parser("assign-task"); sp.add_argument("--task-id", type=int, required=True); sp.add_argument("--user", required=True)
    sp.set_defaults(func=cmd_assign_task)

    return p

def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()