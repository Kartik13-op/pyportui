from pathlib import Path
from html import escape

from pyportui import App

ROOT = Path(__file__).parent
MEDIA = ROOT / "media"
MEDIA.mkdir(exist_ok=True)


def list_tracks():
    allowed = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}
    tracks = [p.name for p in sorted(MEDIA.iterdir()) if p.is_file() and p.suffix.lower() in allowed]
    if not tracks:
        return '<p class="empty">No audio found. Add files to the media folder.</p>'
    return "".join(f'<a class="track" href="media/{escape(name)}">♫ &nbsp;{escape(name)}</a>' for name in tracks)


gui = App(ROOT / "index.html", title="Local Player", size=(520, 680))
gui.register("list_tracks", list_tracks)
gui.run()
