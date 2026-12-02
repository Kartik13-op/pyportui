# Installation

## Requirements

- Python 3.9 or newer.
- A supported pywebview platform runtime. Follow the current [pywebview installation guide](https://pywebview.flowrl.com/guide/installation.html) for operating-system-specific prerequisites.
- A graphical desktop session to run an app window.

The package dependencies are `pywebview>=5.0` and `websockets>=12.0`. The WebSocket feature is optional at runtime, but `websockets` is currently installed as a package dependency.

## Install from source

From a clone of this repository:

```powershell
python -m pip install -e .
python examples/basic/main.py
```

Editable installation makes Python import `pyportui` from the checkout. The sample window should show the basic bridge demo.

## Install development tools

```powershell
python -m pip install -e ".[dev]" build
python -m pytest
python -m build
```

The `dev` extra installs pytest. The `build` package is a separate tool used to create source and wheel archives.

## Run a different example

Run launchers from the repository root, for example:

```powershell
python examples/calculator/app.py
python examples/notes/app.py
```

See the [examples guide](../examples/README.md) for the full list and app-specific setup.

## Troubleshooting

### `ModuleNotFoundError: No module named 'pyportui'`

Install the package into the same interpreter used to run the example. On Windows, use the interpreter explicitly:

```powershell
& 'C:\path\to\python.exe' -m pip install -e .
& 'C:\path\to\python.exe' examples/basic/main.py
```

### Window fails to start

Check pywebview's platform installation instructions and ensure the process is running in a desktop session. A headless server or container may not provide the native GUI backend required by pywebview.
