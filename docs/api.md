# API reference

This page describes the public API exported by `pyportui` in the current source tree.

## `App(html, *, title, size, websocket, websocket_host, websocket_port)`

Create a single-window app. `html` must identify an existing local HTML file; it is resolved to an absolute path at construction.

| Argument/property | Default | Behavior |
| --- | --- | --- |
| `html` | required | Existing HTML entry point |
| `title` | `"pyportui"` | Native window title |
| `size` | `(800, 600)` | Positive integer `(width, height)` pair |
| `websocket` | `False` | Enable the Python-peer WebSocket server |
| `websocket_host` | `"127.0.0.1"` | Loopback address; non-loopback values are rejected |
| `websocket_port` | `0` | Port in 0–65535; zero requests a free port |

### `app.size`

Read or assign the window dimensions. Assigning before `run()` sets the initial size; assigning after window creation calls pywebview's resize operation.

### `app.register(name, function)`

Expose a callable to the HTML bridge under a Python identifier. Only registered functions can be called through the bridge. Arguments and return values must be JSON-serializable. Awaitable functions are supported.

### `app.run(*, debug=False, gui=None)`

Start the optional WebSocket server and open the pywebview window. `debug` and `gui` are passed to `webview.start`. The window loop is blocking.

### `app.websocket_url`

Returns the selected WebSocket URL after the optional server starts; otherwise returns `None`.

### `app.on_message(handler)`

Set a WebSocket message callback. The handler receives `(message, server, peer)`. Use `server.send(value, peer)` to reply or `server.send(value)` to broadcast. This requires constructing `App(..., websocket=True)`.

## HTML bridge

Include the bundled helper script in the HTML page:

```html
<script src="../../pyportui/assets/pyportui.js"></script>
```

Declarative bindings invoke explicitly registered functions:

| Attribute | Behavior |
| --- | --- |
| `py-click="name"` | Call on click |
| `py-change="name"` | Call on change; input values are passed |
| `py-input="name"` | Call on input; input values are passed |
| `py-submit="name"` | Prevent default and pass named form fields as one dictionary |
| `py-data='[1,"x"]'` | Pass parsed JSON values as positional arguments |
| `py-output="#target"` | Put the return value into the selected target as text |
| `py-html` | Render the return value as HTML; only use trusted/escaped output |

Add `<p py-error role="alert"></p>` to show the last bridge error. Without an error target, the helper inserts one beside the bound element.

For custom JavaScript:

```js
const total = await pyport.call("add", 2, 3);
```

The call resolves to the Python return value and rejects when Python returns an error.

## `WebSocketClient(url, *, timeout=10.0)`

Synchronous client for companion Python scripts. Use `connect()`, `send(json_value)`, `receive()`, and `close()`, or use it as a context manager. It requires an active pyportui server.
