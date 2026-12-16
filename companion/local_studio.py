"""Dedicated local-only studio. No account, public bind, external model or payment path."""

import json
import mimetypes
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore

from tutor import reply

ROOT = Path(__file__).resolve().parents[1] / "dist"
BUSY = BoundedSemaphore(1)


class LocalStudio(BaseHTTPRequestHandler):
    timeout = 60

    def log_message(self, *args):
        pass

    def send(self, status, body=b"", mime="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def valid(self):
        return self.headers.get("Host") == self.server.authority

    def do_GET(self):
        if not self.valid():
            return self.send(403)
        if self.path in ("/", "/index.html"):
            page = (
                (ROOT / "index.html")
                .read_text()
                .replace(
                    "</head>",
                    '<meta name="local-session" content="'
                    + self.server.session
                    + '"></head>',
                )
            )
            return self.send(200, page.encode(), "text/html; charset=utf-8")
        assets = {
            "/" + p.name: p
            for p in ROOT.iterdir()
            if p.is_file() and not p.is_symlink()
        }
        if self.path not in assets or self.path == "/sw.js":
            return self.send(404)
        self.send(
            200,
            assets[self.path].read_bytes(),
            mimetypes.guess_type(self.path)[0] or "application/octet-stream",
        )

    def do_POST(self):
        if (
            not self.valid()
            or self.path != "/ask"
            or self.headers.get("Origin") != "http://" + self.server.authority
            or self.headers.get("Content-Type") != "application/json"
            or not secrets.compare_digest(
                self.headers.get("X-Studio-Session", "").encode(),
                self.server.session.encode(),
            )
        ):
            return self.send(403)
        if not BUSY.acquire(blocking=False):
            return self.send(429)
        try:
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if not 0 < n <= 8192:
                    return self.send(413)
                data = json.loads(self.rfile.read(n))
                if not isinstance(data, dict) or data.keys() != {"question"}:
                    return self.send(400)
                text = data["question"]
                if not isinstance(text, str) or not 1 <= len(text.strip()) <= 1500:
                    return self.send(400)
            except (ValueError, RecursionError):
                return self.send(400)
            try:
                result = reply(text, "local", None)
            except (RuntimeError, OSError, ValueError):
                return self.send(503)
            self.send(200, json.dumps({"answer": result}).encode(), "application/json")
        finally:
            BUSY.release()


def server(port=8173):
    httpd = ThreadingHTTPServer(("127.0.0.1", port), LocalStudio)
    httpd.authority = "127.0.0.1:" + str(httpd.server_port)
    httpd.session = secrets.token_hex(24)
    return httpd


if __name__ == "__main__":
    with server() as studio:
        print(
            "Open http://"
            + studio.authority
            + " in this device browser. Ctrl+C stops the server."
        )
        try:
            studio.serve_forever()
        except KeyboardInterrupt:
            pass
