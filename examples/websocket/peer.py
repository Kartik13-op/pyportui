from pyportui import WebSocketClient


with WebSocketClient("ws://127.0.0.1:8765") as peer:
    peer.send({"action": "status"})
    print(peer.receive())
