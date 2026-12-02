# pyportui

pyportui is a Python library for desktop applications with a pywebview window, HTML/CSS interface, and explicitly registered Python functions.

## Requirements

- Python 3.9 or newer
- pywebview's platform requirements: see its [installation guide](https://pywebview.flowrl.com/guide/installation.html)
- Windows, macOS, or Linux with a supported webview runtime (platform combinations are not CI-tested yet)

## Install and run

```powershell
python -m pip install -e .
python examples/basic/main.py
```

The example opens a 720×640 window. It demonstrates a Python function called from the HTML page.

```python
from pathlib import Path
from pyportui import App

gui = App(Path(__file__).with_name("index.html"), title="Counter", size=(720, 640))
gui.register("add", lambda x, y: x + y)
gui.run()
```

```html
<script src="../../pyportui/assets/pyportui.js"></script>
<button py-click="add" py-data="[2,3]" py-output="#result">Add</button>
<output id="result"></output>
<p py-error role="alert"></p>
```

## How calls flow

```mermaid
flowchart LR
    HTML[HTML py-click / pyport.call] --> Helper[pyportui/assets/pyportui.js]
    Helper --> Bridge[pyportui/app.py bridge]
    Bridge --> Functions[Registered Python functions]
    App[Python App] --> Window[pywebview window]
    Window --> HTML
    Script[Python peer script] --> Client[WebSocketClient]
    Client --> Socket[Local WebSocket server]
    Socket --> Handler[App message handler]
```

## Frontend bindings

`py-click`, `py-change`, `py-input`, and `py-submit` invoke registered Python functions. Form submission passes named fields as a dictionary. `py-data` supplies JSON arguments. `py-output="#result"` writes a return value as text. Add `py-html` only for trusted HTML returned by Python; escape user content. A `<p py-error role="alert"></p>` displays errors. For custom interactions, use `await pyport.call("name", ...args)`.

## WebSocket peers

The optional WebSocket server binds to loopback. Set `websocket=True` on `App`, assign a handler with `gui.on_message(handler)`, and connect Python peers with `WebSocketClient`. The handler receives `(message, server, peer)`. See [examples/websocket](examples/websocket/app.py).

## Configuration

| API | Default | Purpose |
| --- | --- | --- |
| `App(html, title=...)` | title `pyportui` | Load a local HTML file in a window |
| `size` | `(800, 600)` | Window dimensions; assign a positive `(width, height)` pair |
| `websocket` | `False` | Start the local Python-script WebSocket server |
| `websocket_host` | `127.0.0.1` | Loopback bind address |
| `websocket_port` | `0` | Port; zero asks the OS for an available port |
| `run(debug=False, gui=None)` | — | Start the native window |

## Examples and data

The [examples folder](examples/README.md) includes a basic bridge demo, calculator, local music player, notes app, and to-do app. The notes and to-do apps store JSON files beside their launchers. The player reads local files from `examples/music_player/media/`.

## Development

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python -m build
```

The tests cover window argument validation, bridge calls, registration errors, and WebSocket safety checks. Building requires `build`, which is not included in the development extra; install it with `python -m pip install build`.

## Repository layout

```text
pyportui/       Public App API, bridge, WebSocket client/server, JS helper
examples/       Runnable HTML and Python desktop apps
tests/          pytest suite
.github/        Issue forms and GitHub Actions workflows
```

## Releases

See [RELEASING.md](RELEASING.md) for versioning, GitHub Releases, and PyPI publishing through GitHub Actions.
