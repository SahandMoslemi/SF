"""Home page that shares finished games with phones on the same Wi-Fi.

Double-click start_server.bat, or run: python src/homepage/server.py [--port 8090]
Every folder inside builds/ is one game. Uses only Python's standard library.
"""
import argparse
import html
import ipaddress
import json
import shutil
import socket
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


class Build:
    """One downloadable file."""
    KINDS = {".apk": ("Android", "application/vnd.android.package-archive"), ".zip": ("Windows", "application/zip")}

    def __init__(self, path):
        self.path = path
        self.label, self.mime = self.KINDS[path.suffix.lower()]
        info = path.stat()
        self.size, self.time = info.st_size, info.st_mtime

    def button(self, game_id):
        when = datetime.fromtimestamp(self.time).strftime("%d %b %Y, %H:%M")
        size = f"{self.size / 1e6:.1f} MB"
        return (f'<a class="get" href="/get/{quote(game_id)}/{quote(self.path.name)}" download>'
                f"<b>Download for {self.label}</b><span>{size} · {when}</span></a>")


class Game:
    """A folder in builds/ with an optional game.json (title, about) and icon.png."""

    def __init__(self, folder):
        self.id, self.folder = folder.name, folder
        self.title, self.about = folder.name.replace("_", " ").title(), ""
        try:
            data = json.loads((folder / "game.json").read_text(encoding="utf-8"))
            self.title, self.about = str(data.get("title", self.title)), str(data.get("about", ""))
        except (OSError, ValueError, AttributeError):
            pass
        found = [Build(f) for f in folder.iterdir() if f.is_file() and f.suffix.lower() in Build.KINDS]
        self.builds = sorted(found, key=lambda b: b.time, reverse=True)

    @property
    def icon(self):
        p = self.folder / "icon.png"
        return p if p.is_file() else None

    def card(self):
        icon = f'<img src="/icon/{quote(self.id)}" alt="">' if self.icon else ""
        newest = {}
        for b in self.builds:
            newest.setdefault(b.label, b)                   # only the newest file for each system
        buttons = "".join(b.button(self.id) for b in newest.values()) or '<p class="none">No version to download yet.</p>'
        return f"<article>{icon}<div><h2>{html.escape(self.title)}</h2><p>{html.escape(self.about)}</p>{buttons}</div></article>"


class Library:
    def __init__(self, folder):
        self.folder = Path(folder)

    def games(self):
        if not self.folder.is_dir():
            return {}
        return {d.name: Game(d) for d in sorted(self.folder.iterdir()) if d.is_dir()}

    def page(self):
        cards = "".join(g.card() for g in self.games().values()) or '<p class="none">No games yet.</p>'
        return (HERE / "page.html").read_text(encoding="utf-8").replace("{{games}}", cards)


class Handler(BaseHTTPRequestHandler):
    library = None

    def do_GET(self):
        if not self.is_local():
            return self.send_error(403)
        parts = [unquote(p) for p in urlsplit(self.path).path.split("/") if p]
        if not parts:
            return self.send(self.library.page().encode("utf-8"), "text/html; charset=utf-8")
        game = self.library.games().get(parts[1]) if len(parts) > 1 else None
        if game and parts[0] == "icon" and len(parts) == 2 and game.icon:
            return self.send_file(game.icon, "image/png")
        if game and parts[0] == "get" and len(parts) == 3:
            for b in game.builds:                           # only files from the list, never a free path
                if b.path.name == parts[2]:
                    return self.send_file(b.path, b.mime, download=True)
        self.send_error(404)

    def is_local(self):
        ip = ipaddress.ip_address(self.client_address[0])
        return ip.is_private or ip.is_loopback

    def send(self, body, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, mime, download=False):
        with path.open("rb") as f:
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(path.stat().st_size))
            if download:
                self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(path.name)}")
            self.end_headers()
            try:
                shutil.copyfileobj(f, self.wfile, 1 << 20)
            except ConnectionError:
                pass                                        # the phone cancelled the download


class WebServer(ThreadingHTTPServer):
    allow_reuse_address = False                             # on Windows this would hide a busy port


class HomeServer:
    def __init__(self, host, port, builds):
        Handler.library = Library(builds)
        self.host, self.port = host, port
        self.http = WebServer((host, port), Handler)

    @staticmethod
    def wifi_address():
        """The address this PC uses on the network. Nothing is sent."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.connect(("192.0.2.1", 9))
                return s.getsockname()[0]
            except OSError:
                return "127.0.0.1"

    def run(self):
        print("\n  Your games are ready.\n")
        print(f"  On this PC:     http://localhost:{self.port}")
        if self.host == "0.0.0.0":
            print(f"  On your phone:  http://{self.wifi_address()}:{self.port}   (same Wi-Fi)")
        print("\n  Close this window to stop.\n", flush=True)
        try:
            self.http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8090)
    ap.add_argument("--builds", default=ROOT / "builds")
    a = ap.parse_args()
    try:
        server = HomeServer(a.host, a.port, a.builds)
    except OSError as e:
        raise SystemExit(f"Port {a.port} is busy ({e}). Is the server already open? Or try: --port 8091")
    server.run()
