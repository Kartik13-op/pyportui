"""Application window and Python-JavaScript bridge."""

from __future__ import annotations

import asyncio
import inspect
import json
import threading
from pathlib import Path
from typing import Any, Callable

import webview

from .websocket import LocalWebSocketServer


class _Bridge:
    """Public API object passed to pywebview."""

    def __init__(self, functions: dict[str, Callable[..., Any]]) -> None:
        self._functions = functions

    def invoke(self, name: str, args: list[Any] | None = None) -> dict[str, Any]:
        """Invoke a registered function and return a JSON-safe result envelope."""
        function = self._functions.get(name)
        if function is None:
            return {"ok": False, "error": f"No Python function registered as {name!r}."}
        if args is None:
            args = []
        if not isinstance(args, list):
            return {"ok": False, "error": "Function arguments must be provided as a list."}
        try:
            result = function(*args)
            if inspect.isawaitable(result):
                result = asyncio.run(result)
            # Fail in Python with a useful error rather than leaking a serialization error to JS.
            json.dumps(result)
            return {"ok": True, "result": result}
        except Exception as exc:  # surfaced to the caller as a rejected promise
            return {"ok": False, "error": str(exc) or exc.__class__.__name__}


class App:
    """A single pywebview window bound to a local HTML file.

    Args:
        html: Path to the app's HTML entry point.
        title: Native window title.
        size: Initial window size as ``(width, height)``.
        websocket: Enable the localhost WebSocket server for Python peers.
        websocket_host: Bind address; defaults to loopback only.
        websocket_port: Port for the optional WebSocket server. ``0`` selects a free port.
    """

    def __init__(
        self,
        html: str | Path,
        *,
        title: str = "pyportui",
        size: tuple[int, int] = (800, 600),
        websocket: bool = False,
        websocket_host: str = "127.0.0.1",
        websocket_port: int = 0,
    ) -> None:
        self.html = Path(html).expanduser().resolve()
        if not self.html.is_file():
            raise FileNotFoundError(f"HTML entry point does not exist: {self.html}")
        self.title = title
        self._size = self._validate_size(size)
        self._functions: dict[str, Callable[..., Any]] = {}
        self._window: Any = None
        self._websocket_enabled = websocket
        self.websocket_server = LocalWebSocketServer(websocket_host, websocket_port) if websocket else None
        self._server_thread: threading.Thread | None = None

    @staticmethod
    def _validate_size(value: tuple[int, int]) -> tuple[int, int]:
        if (
            not isinstance(value, (tuple, list))
            or len(value) != 2
            or any(not isinstance(item, int) or isinstance(item, bool) or item <= 0 for item in value)
        ):
            raise ValueError("size must be a pair of positive integers (width, height)")
        return int(value[0]), int(value[1])

    @property
    def size(self) -> tuple[int, int]:
        """Current or configured window size as ``(width, height)``."""
        return self._size

    @size.setter
    def size(self, value: tuple[int, int]) -> None:
        self._size = self._validate_size(value)
        if self._window is not None:
            self._window.resize(*self._size)

    @property
    def websocket_url(self) -> str | None:
        """WebSocket URL, available after ``run`` starts the server."""
        if self.websocket_server is None or self.websocket_server.port is None:
            return None
        return f"ws://{self.websocket_server.host}:{self.websocket_server.port}"

    def register(self, name: str, function: Callable[..., Any]) -> None:
        """Expose a callable to the frontend under an explicit name."""
        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError("Function name must be a valid Python identifier.")
        if not callable(function):
            raise TypeError("Registered object must be callable.")
        if name in {"invoke"}:
            raise ValueError(f"{name!r} is reserved by the pyportui bridge.")
        self._functions[name] = function

    def on_message(self, handler: Callable[..., Any]) -> None:
        """Set a callback for messages received from WebSocket peers.

        The callback receives ``(message, server, peer)``. Use
        ``server.send(response, peer)`` to reply or ``server.send(message)`` to broadcast.
        """
        if self.websocket_server is None:
            raise RuntimeError("Enable websocket=True when creating App to receive messages.")
        self.websocket_server.on_message = handler

    def run(self, *, debug: bool = False, gui: str | None = None) -> None:
        """Start the optional socket server and open the native application window."""
        if self._window is not None:
            raise RuntimeError("This App is already running.")
        if self.websocket_server is not None:
            self._server_thread = threading.Thread(target=self.websocket_server.run, daemon=True)
            self._server_thread.start()
        try:
            if self.websocket_server is not None:
                self.websocket_server.wait_until_started()
            self._window = webview.create_window(
                self.title,
                url=self.html.as_uri(),
                js_api=_Bridge(self._functions),
                width=self._size[0],
                height=self._size[1],
            )
            webview.start(debug=debug, gui=gui)
        finally:
            if self.websocket_server is not None:
                self.websocket_server.stop()
            self._window = None
