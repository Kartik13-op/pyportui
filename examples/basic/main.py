from pathlib import Path

from pyportui import App

ROOT = Path(__file__).parent


def add(left: int, right: int) -> int:
    return left + right


gui = App(ROOT / "index.html", title="pyportui example", size=(720, 640))
gui.register("add", add)
gui.run()
