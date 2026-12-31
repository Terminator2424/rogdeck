#!/usr/bin/env python3
"""Servidor del panel. Solo escucha en el propio PC (el celular entra por USB)."""
import hmac, json, tomllib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import actions, sensors

ROOT, PORT = Path(__file__).parent, 8765
TOKEN = Path.home() / ".config/rogdeck/token"
FONTS = {"/fonts/ChakraPetch-Bold.ttf", "/fonts/ChakraPetch-Regular.ttf"}
THEME = Path.home() / ".config/omarchy/current/theme/colors.toml"

def theme():
    try:
        return tomllib.loads(THEME.read_text())
    except (OSError, ValueError):
        return {}

class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def log_message(self, *args):
        pass

    def local(self):
        return self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")

    def authorized(self):
        """Solo la app que recibió la clave puede leer o controlar el PC."""
        try:
            token = TOKEN.read_text().strip()
        except OSError:
            return False
        given = self.headers.get("X-Token", "")
        return self.local() and bool(token) and hmac.compare_digest(given.encode(), token.encode())

    def send(self, body, kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.local():
            return self.send(b"", code=403)
        if self.path == "/":
            return self.send((ROOT / "web/index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path in FONTS:
            return self.send((ROOT / "web" / self.path.lstrip("/")).read_bytes(), "font/ttf")
        if not self.authorized():
            return self.send(b"", code=403)
        if self.path == "/commands":
            return self.send((ROOT / "commands.json").read_bytes())
        if self.path == "/data":
            data = {"cpu": sensors.cpu(), "gpu": sensors.gpu(), "ram": sensors.ram(),
                    "fans": sensors.fans(), "profile": actions.profile(),
                    "media": actions.media(), "theme": theme()}
            return self.send(json.dumps(data).encode())
        self.send(b"", code=404)

    def do_POST(self):
        name = self.path.removeprefix("/do/")
        if not self.authorized():
            return self.send(b"", code=403)
        if not actions.do(name):
            return self.send(b"", code=404)
        self.send(b"{}")

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
