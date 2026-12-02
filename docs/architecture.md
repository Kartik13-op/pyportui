# Architecture

pyportui has two separate communication paths: the HTML-to-Python bridge for the desktop UI, and an optional WebSocket channel for companion Python processes.

```mermaid
flowchart LR
    User[App user] --> Page[Local HTML page]
    Page --> Helper[pyportui/assets/pyportui.js]
    Helper --> API[pyportui/app.py bridge]
    API --> Registered[Registered Python functions]
    App[Python application] --> Window[pywebview window]
    Window --> Page
    Peer[Companion Python script] --> Client[WebSocketClient]
    Client --> Server[LocalWebSocketServer]
    Server --> Handler[App message handler]
```

## UI call sequence

1. The application creates `App` with a local HTML path.
2. Python registers named callables with `app.register`.
3. `app.run()` gives pywebview a bridge object and opens the native window.
4. The bundled helper handles declarative HTML attributes or exposes `pyport.call()`.
5. The bridge invokes the registered Python function and returns a JSON-compatible result or an error.

## WebSocket sequence

When enabled, the app starts a loopback-only WebSocket server on a background thread. A Python peer sends JSON messages; the app handler can send a response to that peer or broadcast to connected peers. This channel is independent from HTML bridge calls.

## Data ownership

pyportui does not define an application database or persistence API. Examples use Python's `json` module and store data beside their launcher scripts. Applications should choose their own data location and backup policy.
