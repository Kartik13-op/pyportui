# Standalone app examples

Each folder contains one HTML file for the interface and a matching Python launcher. The pages load the helper from the repository package, so run commands from the repository root.

Install dependencies from the repository root with `python -m pip install -e .`, then run an example with `python examples/calculator/app.py` (change the folder name for another example).

## Included apps

- `basic`: a simple bridge call that returns a value.
- `calculator`: arithmetic through Python functions.
- `music_player`: local audio playlist. Supply audio files in `examples/music_player/media/`.
- `notes`: create and persist notes in a JSON file using Python.
- `todo`: add and persist tasks in JSON.
- `websocket`: app-side server and companion Python client.

These examples demonstrate local UI and Python logic only. They do not include hosted assets or browser storage.
