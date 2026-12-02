import json
from html import escape
from pathlib import Path

from pyportui import App

ROOT = Path(__file__).parent
DATA = ROOT / "notes.json"


def read_notes():
    if not DATA.exists():
        return []
    try:
        value = json.loads(DATA.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_note(title, body):
    notes = read_notes()
    notes.insert(0, {"title": title.strip() or "Untitled", "body": body.strip()})
    DATA.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    return render_notes(notes)


def delete_note(index):
    notes = read_notes()
    if not 0 <= int(index) < len(notes):
        raise ValueError("That note no longer exists.")
    notes.pop(int(index))
    DATA.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    return render_notes(notes)


def save_form(fields):
    return save_note(fields.get("title", ""), fields.get("body", ""))


def render_notes(notes=None):
    notes = read_notes() if notes is None else notes
    if not notes:
        return '<p class="empty">Your notes will appear here.</p>'
    return "".join(f'<article class="card"><h2>{escape(n["title"])}</h2><p>{escape(n["body"])}</p></article>' for n in notes)


gui = App(ROOT / "index.html", title="Notes", size=(700, 620))
gui.register("load_notes", render_notes)
gui.register("save_note", save_note)
gui.register("save_form", save_form)
gui.register("delete_note", delete_note)
gui.run()
