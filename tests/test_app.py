import json

import pytest

from pyportui.app import App, _Bridge


def test_app_validates_html_and_window_size(tmp_path):
    with pytest.raises(FileNotFoundError):
        App(tmp_path / "missing.html")
    html = tmp_path / "index.html"
    html.write_text("<h1>hello</h1>", encoding="utf-8")
    app = App(html)
    app.size = (720, 640)
    assert app.size == (720, 640)
    with pytest.raises(ValueError):
        app.size = (0, 100)


def test_bridge_invokes_registered_function_and_returns_value():
    bridge = _Bridge({"add": lambda x, y: x + y})
    assert bridge.invoke("add", [2, 3]) == {"ok": True, "result": 5}


def test_bridge_reports_missing_function_bad_args_and_non_json_result():
    bridge = _Bridge({"bad": lambda: object()})
    assert bridge.invoke("missing", []) == {"ok": False, "error": "No Python function registered as 'missing'."}
    assert bridge.invoke("bad", None)["ok"] is False
    response = bridge.invoke("bad", [])
    assert response["ok"] is False
    with pytest.raises(TypeError):
        json.dumps(response["result"])


def test_registration_requires_valid_name_and_callable(tmp_path):
    html = tmp_path / "index.html"
    html.write_text("", encoding="utf-8")
    app = App(html)
    with pytest.raises(ValueError):
        app.register("not-valid", lambda: None)
    with pytest.raises(TypeError):
        app.register("valid", 1)


def test_websocket_is_loopback_only_and_send_without_peer_fails():
    from pyportui.websocket import LocalWebSocketServer

    with pytest.raises(ValueError):
        LocalWebSocketServer("0.0.0.0", 8765)
    server = LocalWebSocketServer()
    with pytest.raises(RuntimeError, match="not running"):
        server.send({"hello": "world"})
