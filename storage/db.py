from __future__ import annotations
import json
from pathlib import Path

from models.user import User
from models.project import Project
from models.task import Task

DEFAULT_PATH = Path("data/db.json")

class DB:
    def __init__(self, path: Path = DEFAULT_PATH):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data = {"users": [], "projects": [], "tasks": []}
        self.load()

     
    def load(self) -> None:
        if not self.path.exists():
            self.save()  # create empty
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
                self._data = raw or {"users": [], "projects": [], "tasks": []}
        except json.JSONDecodeError:
            # back up and reset
            backup = self.path.with_suffix(".bak")
            self.path.replace(backup)
            self._data = {"users": [], "projects": [], "tasks": []}
            self.save()
        self._sync_id_counters()

    def save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def _sync_id_counters(self) -> None:
        User.sync_counter(max([u.get("id", 0) for u in self._data["users"]] + [0]))
        Project.sync_counter(max([p.get("id", 0) for p in self._data["projects"]] + [0]))
        Task.sync_counter(max([t.get("id", 0) for t in self._data["tasks"]] + [0]))

    #  Converters 
    def all_users(self) -> list[User]:
        return [User.from_dict(u) for u in self._data["users"]]

    def all_projects(self) -> list[Project]:
        return [Project.from_dict(p) for p in self._data["projects"]]

    def all_tasks(self) -> list[Task]:
        return [Task.from_dict(t) for t in self._data["tasks"]]

    # Create 
    def add_user(self, name: str, email: str) -> User:
        user = User(id=User.next_id(), name=name, email=email)
        self._data["users"].append(user.to_dict())
        self.save()
        return user

    def add_project(self, owner_user_id: int, title: str, description: str = "", due_date: str | None = None) -> Project:
        project = Project(id=Project.next_id(), title=title, description=description, due_date=due_date, owner_user_id=owner_user_id)
        self._data["projects"].append(project.to_dict())
        self.save()
        return project

    def add_task(self, project_id: int, title: str, assigned_to_user_id: int | None = None) -> Task:
        task = Task(id=Task.next_id(), title=title, status="todo", project_id=project_id, assigned_to_user_id=assigned_to_user_id)
        self._data["tasks"].append(task.to_dict())
        
        for p in self._data["projects"]:
            if p["id"] == project_id:
                p.setdefault("task_ids", []).append(task.id)
                break
        self.save()
        return task

    # Lookups 
    def find_user_by_name(self, name: str) -> User | None:
        for u in self._data["users"]:
            if u["name"].lower() == name.lower():
                return User.from_dict(u)
        return None

    def find_project_by_title(self, title: str) -> Project | None:
        for p in self._data["projects"]:
            if p["title"].lower() == title.lower():
                return Project.from_dict(p)
        return None

    def find_task_by_id(self, task_id: int) -> Task | None:
        for t in self._data["tasks"]:
            if t["id"] == task_id:
                return Task.from_dict(t)
        return None

    def update_task_status(self, task_id: int, status: str) -> Task:
        for t in self._data["tasks"]:
            if t["id"] == task_id:
                tmp = Task.from_dict(t)  
                tmp.status = status
                t.update(tmp.to_dict())
                self.save()
                return Task.from_dict(t)
        raise KeyError(f"Task {task_id} not found")

    def assign_task(self, task_id: int, user_id: int) -> Task:
        for t in self._data["tasks"]:
            if t["id"] == task_id:
                t["assigned_to_user_id"] = user_id
                self.save()
                return Task.from_dict(t)
        raise KeyError(f"Task {task_id} not found")