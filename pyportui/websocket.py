"""Local WebSocket transport for companion Python scripts."""

from __future__ import annotations

import asyncio
import json
import threading
from typing import Any, Callable

import websockets


class LocalWebSocketServer:
    """A loopback WebSocket server with simple JSON message helpers."""

    def __init__(self, host: str = "127.0.0.1", port: int = 0) -> None:
        if host not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError("The pyportui WebSocket server must bind to loopback for safety.")
        if not isinstance(port, int) or isinstance(port, bool) or not 0 <= port <= 65535:
            raise ValueError("port must be an integer between 0 and 65535")
        self.host = host
        self.requested_port = port
        self.port: int | None = None
        self.on_message: Callable[..., Any] | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._server: Any = None
        self._clients: set[Any] = set()
        self._ready = threading.Event()
        self._error: BaseException | None = None
        self._thread: threading.Thread | None = None

    async def _handler(self, websocket: Any, *_: Any) -> None:
        self._clients.add(websocket)
        try:
            async for raw in websocket:
                try:
                    message = json.loads(raw)
                except (json.JSONDecodeError, TypeError):
                    await websocket.send(json.dumps({"ok": False, "error": "Malformed JSON message."}))
                    continue
                if self.on_message is not None:
                    try:
                        result = self.on_message(message, self, websocket)
                        if asyncio.iscoroutine(result):
                            await result
                    except Exception as exc:
                        await websocket.send(json.dumps({"ok": False, "error": str(exc) or exc.__class__.__name__}))
        finally:
            self._clients.discard(websocket)

    async def _serve(self) -> None:
        self._server = await websockets.serve(self._handler, self.host, self.requested_port)
        socket = self._server.sockets[0]
        self.port = int(socket.getsockname()[1])
        self._ready.set()
        await self._server.wait_closed()

    def run(self) -> None:
        self._thread = threading.current_thread()
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._serve())
        except BaseException as exc:
            self._error = exc
            self._ready.set()
        finally:
            pending = asyncio.all_tasks(self._loop)
            for task in pending:
                task.cancel()
            if pending:
                self._loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            self._loop.close()

    def wait_until_started(self, timeout: float = 10.0) -> None:
        """Wait for bind to finish and surface startup errors to the caller."""
        if not self._ready.wait(timeout):
            raise TimeoutError("Timed out while starting pyportui WebSocket server.")
        if self._error is not None:
            raise RuntimeError("Could not start pyportui WebSocket server.") from self._error

    def send(self, message: Any, websocket: Any | None = None) -> None:
        """Send JSON-serializable data to one peer, or broadcast when omitted."""
        if self._loop is None or self._loop.is_closed():
            raise RuntimeError("WebSocket server is not running.")
        payload = json.dumps(message)
        future = asyncio.run_coroutine_threadsafe(self._send(payload, websocket), self._loop)
        future.result(timeout=10)

    async def _send(self, payload: str, websocket: Any | None) -> None:
        targets = [websocket] if websocket is not None else list(self._clients)
        if not targets:
            raise RuntimeError("No WebSocket peers are connected.")
        await asyncio.gather(*(peer.send(payload) for peer in targets))

    def stop(self) -> None:
        """Stop the server and close active connections."""
        if self._loop is None or self._loop.is_closed():
            return

        async def shutdown() -> None:
            for client in list(self._clients):
                await client.close(code=1001, reason="Application shutting down")
            if self._server is not None:
                self._server.close()
                await self._server.wait_closed()

        try:
            asyncio.run_coroutine_threadsafe(shutdown(), self._loop).result(timeout=10)
        except (RuntimeError, TimeoutError):
            pass
        if self._loop is not None:
            self._loop.call_soon_threadsafe(self._loop.stop)
        if self._thread is not None and self._thread is not threading.current_thread():
            self._thread.join(timeout=10)


class WebSocketClient:
    """Convenience sync client for companion Python scripts.

    Example::

        with WebSocketClient("ws://127.0.0.1:8765") as peer:
            peer.send({"action": "refresh"})
            print(peer.receive())
    """

    def __init__(self, url: str, *, timeout: float = 10.0) -> None:
        self.url = url
        self.timeout = timeout
        self._socket: Any = None

    def connect(self) -> "WebSocketClient":
        if self._socket is not None:
            return self
        try:
            from websockets.sync.client import connect
        except ImportError as exc:  # old websockets fallback is intentionally explicit
            raise RuntimeError("WebSocketClient requires websockets >= 12.0.") from exc
        self._socket = connect(self.url, open_timeout=self.timeout, close_timeout=self.timeout)
        return self

    def send(self, message: Any) -> None:
        if self._socket is None:
            raise RuntimeError("Connect before sending messages.")
        self._socket.send(json.dumps(message))

    def receive(self) -> Any:
        if self._socket is None:
            raise RuntimeError("Connect before receiving messages.")
        return json.loads(self._socket.recv(timeout=self.timeout))

    def close(self) -> None:
        if self._socket is not None:
            self._socket.close()
            self._socket = None

    def __enter__(self) -> "WebSocketClient":
        return self.connect()

    def __exit__(self, *_: Any) -> None:
        self.close()
