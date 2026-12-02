# Current limitations

- The public app API supports one window per `App` instance; there is no multi-window manager.
- `App` loads a file path. Inline HTML/CSS construction is not currently implemented.
- Declarative output is a single selected target. `py-html` renders HTML and requires the caller to escape untrusted content.
- The bridge serializes calls and results as JSON-compatible values; Python objects such as file handles cannot be returned directly.
- WebSocket server binds to loopback and uses JSON messages. It is intended for local companion Python scripts.
- CI currently tests only Python 3.12 on Ubuntu. Other Python versions and desktop platforms need manual verification.
- There is no documented guarantee for API stability while the project is in early development.
