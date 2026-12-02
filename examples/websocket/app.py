from pathlib import Path

from pyportui import App

ROOT = Path(__file__).parent.parent / "basic"
gui = App(ROOT / "index.html", title="pyportui WebSocket example", websocket=True, websocket_port=8765)


def handle(message, server, peer):
    if message.get("action") == "status":
        server.send({"status": "ready"}, peer)
    else:
        server.send({"ok": False, "error": "Unknown action"}, peer)


gui.on_message(handle)
gui.run()
