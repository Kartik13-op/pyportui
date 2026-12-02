import json
from html import escape
from pathlib import Path

from pyportui import App

ROOT = Path(__file__).parent
DATA = ROOT / "tasks.json"


def load_tasks():
    if not DATA.exists():
        return []
    try:
        tasks = json.loads(DATA.read_text(encoding="utf-8"))
        return tasks if isinstance(tasks, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def add_task(text):
    text = text.strip()
    if not text:
        raise ValueError("Task text cannot be empty.")
    tasks = load_tasks()
    tasks.append({"text": text, "done": False})
    DATA.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    return render_tasks(tasks)


def update_task(index, done):
    tasks = load_tasks()
    index = int(index)
    if not 0 <= index < len(tasks):
        raise ValueError("That task no longer exists.")
    tasks[index]["done"] = bool(done)
    DATA.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    return render_tasks(tasks)


def delete_task(index):
    tasks = load_tasks()
    index = int(index)
    if not 0 <= index < len(tasks):
        raise ValueError("That task no longer exists.")
    tasks.pop(index)
    DATA.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    return render_tasks(tasks)


def add_form(fields):
    return add_task(fields.get("text", ""))


def render_tasks(tasks=None):
    tasks = load_tasks() if tasks is None else tasks
    if not tasks:
        return '<div class="empty">Add your first task to get started.</div>'
    return "".join(f'<div class="task"><span>{"✓" if task["done"] else "○"} {escape(task["text"])}</span></div>' for task in tasks)


gui = App(ROOT / "index.html", title="Today", size=(560, 680))
gui.register("load_tasks", render_tasks)
gui.register("add_task", add_task)
gui.register("add_form", add_form)
gui.register("update_task", update_task)
gui.register("delete_task", delete_task)
gui.run()
