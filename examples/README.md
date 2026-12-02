# Standalone app examples

Each folder contains one HTML file for the complete interface and a matching Python file for the app logic. Copy `pyportui.js` from `pyportui/assets/pyportui.js` into the example folder before running, or run from the repository root where the launchers resolve that shared helper automatically.

Install dependencies from the repository root with `python -m pip install -e .`, then run an example with `python Examples/calculator/app.py` (change the folder name for another example).

## Included apps

- `calculator`: arithmetic through Python functions.
- `music_player`: a playlist UI with play, pause, and track selection. Supply your own local audio files in its `media` folder.
- `notes`: create, edit, delete, and persist notes in a JSON file using Python.
- `todo`: add, complete, and remove tasks, persisted in JSON.

These examples demonstrate local UI and Python logic only. They do not include hosted assets or browser storage.
