# pyportui

**Build desktop interfaces with Python, HTML, and CSS.** pyportui opens a local HTML page in a pywebview window and lets that page call Python functions you explicitly register.

If you know basic Python and can write HTML/CSS, you can build a desktop app without writing a JavaScript backend or implementing a browser-to-Python socket bridge.

> pyportui is an early-stage project. The API and packaging guidance may change. See [known limitations](docs/limitations.md) before choosing it for a production application.

## Start here

```powershell
python -m pip install -e .
python examples/basic/main.py
```

The example opens a 720×640 desktop window. Click the button to call a registered Python function and show its return value. Review the [installation guide](docs/installation.md) if your platform needs extra pywebview dependencies.

## A tiny app

Python:

```python
from pathlib import Path
from pyportui import App

def add(x, y):
    return x + y

app = App(Path(__file__).with_name("index.html"), title="Adder", size=(480, 320))
app.register("add", add)
app.run()
```

HTML:

```html
<script src="../../pyportui/assets/pyportui.js"></script>
<button py-click="add" py-data="[2,3]" py-output="#result">Add</button>
<output id="result">Ready</output>
<p py-error role="alert"></p>
```

For basic actions, HTML attributes call Python directly. Use `await pyport.call("add", 2, 3)` when you need custom JavaScript behavior.

## What it provides

- A single native window that loads a local HTML file.
- Window title and size settings.
- Explicit registration of Python functions callable from the page.
- Declarative `py-click`, `py-change`, `py-input`, and `py-submit` bindings.
- JSON argument passing, return-value output targets, and inline error display.
- An optional loopback WebSocket server and Python client for companion scripts.
- Runnable examples: [calculator](examples/calculator/), [music player](examples/music_player/), [notes](examples/notes/), and [to-do](examples/todo/).

## Guides

- [Installation and platform setup](docs/installation.md)
- [API reference](docs/api.md)
- [Architecture and data flow](docs/architecture.md)
- [Examples guide](examples/README.md)
- [Known limitations](docs/limitations.md)
- [Contributing](CONTRIBUTING.md)
- [Release and PyPI publishing guide](RELEASING.md)
- [Security policy](SECURITY.md)

## Project status

The package metadata currently declares Python 3.9+, `pywebview>=5.0`, and `websockets>=12.0`. CI uses Python 3.12 on Ubuntu. The repository does not yet have a tested operating-system matrix or published compatibility guarantees. See [pyproject.toml](pyproject.toml) for package configuration.

## License

MIT. See [LICENSE](LICENSE).
