from pathlib import Path

from pyportui import App

ROOT = Path(__file__).parent


state = {"display": "0", "first": None, "operator": None, "fresh": True}


def press(key):
    s = state
    if key == "C":
        s.update(display="0", first=None, operator=None, fresh=True)
    elif key == "back":
        s["display"] = s["display"][:-1] or "0"
    elif key in {"+", "−", "×", "÷"}:
        s["first"], s["operator"], s["fresh"] = float(s["display"]), key, True
    elif key == "=":
        if s["operator"] is not None:
            a, b, op = s["first"], float(s["display"]), s["operator"]
            if op == "÷" and b == 0:
                raise ValueError("Cannot divide by zero.")
            result = {"+": lambda: a+b, "−": lambda: a-b, "×": lambda: a*b, "÷": lambda: a/b}[op]()
            s.update(display=str(int(result) if result.is_integer() else result), operator=None, fresh=True)
    elif key == ".":
        if s["fresh"]:
            s["display"] = "0."
        elif "." not in s["display"]:
            s["display"] += "."
        s["fresh"] = False
    elif key.isdigit():
        s["display"] = key if s["fresh"] or s["display"] == "0" else s["display"] + key
        s["fresh"] = False
    return s["display"]


gui = App(ROOT / "index.html", title="Calculator", size=(420, 620))
gui.register("press", press)
gui.run()
