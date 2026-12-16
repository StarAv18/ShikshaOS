"""Dedicated local-only studio. No account, public bind, external model or payment path."""

import argparse
import html
import json
import mimetypes
import secrets
import select
import socket
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore, Event, Thread

from formulas import EXAMPLES
from provider import Cancellation
from tutor import reply, solve

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1])) / "dist"
BUSY = BoundedSemaphore(1)
# Never expose unrelated files copied into the web directory.
PUBLIC_FILES = frozenset(
    {
        "algebra.html",
        "app.js",
        "app.webmanifest",
        "benchmark.js",
        "coach.js",
        "core.js",
        "experiments.js",
        "icon.svg",
        "insights.js",
        "local.js",
        "math.js",
        "notes.js",
        "physics.js",
        "progress.js",
        "studio.js",
        "style.css",
        "voice.js",
    }
)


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
        if self.path == "/examples.js":
            return self.send(
                200,
                Path(__file__).with_name("examples.js").read_bytes(),
                "text/javascript",
            )
        if self.path in ("/", "/index.html"):
            if (ROOT / "index.html").is_symlink():
                return self.send(404)
            page = (
                (ROOT / "index.html")
                .read_text(encoding="utf-8")
                .replace("</body>", '<script src="examples.js"></script></body>')
                .replace(
                    "</head>",
                    '<meta name="patterns" content="'
                    + html.escape(json.dumps(EXAMPLES))
                    + '"></head>',
                )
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
            if p.name in PUBLIC_FILES and p.is_file() and not p.is_symlink()
        }
        if self.path not in assets:
            return self.send(404)
        self.send(
            200,
            assets[self.path].read_bytes(),
            (
                "text/javascript"
                if self.path.endswith(".js")
                else mimetypes.guess_type(self.path)[0] or "application/octet-stream"
            ),
        )

    def ask_local(self, text):
        """Only monitor this request after consuming its complete HTTP body."""
        cancel = Cancellation()
        done = Event()

        def monitor():
            while not done.wait(0.05):
                try:
                    readable, _, _ = select.select([self.connection], [], [], 0)
                    if readable:
                        if not self.connection.recv(1, socket.MSG_PEEK):
                            cancel.cancel()
                        return
                except OSError:
                    cancel.cancel()
                    return

        watch = Thread(target=monitor, daemon=True)
        watch.start()
        try:
            return reply(text, "local", None, cancel=cancel)
        finally:
            done.set()
            watch.join()

    def do_POST(self):
        try:
            self.post_question()
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def post_question(self):
        if (
            not self.valid()
            or self.path not in ("/ask", "/solve")
            or self.headers.get("Origin") != "http://" + self.server.authority
            or self.headers.get("Content-Type") != "application/json"
            or not secrets.compare_digest(
                self.headers.get("X-Studio-Session", "").encode(),
                self.server.session.encode(),
            )
        ):
            return self.send(403)
        if (
            self.headers.get("Transfer-Encoding")
            or len(self.headers.get_all("Content-Length", [])) > 1
        ):
            return self.send(400)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 8192:
                return self.send(413)
            raw = self.rfile.read(n)
            if len(raw) != n:
                return self.send(400)
            data = json.loads(raw)
            if not isinstance(data, dict) or data.keys() != {"question"}:
                return self.send(400)
            text = data["question"]
            if not isinstance(text, str) or not 1 <= len(text.strip()) <= 1500:
                return self.send(400)
        except (ValueError, RecursionError):
            return self.send(400)
        if self.path == "/ask" and not BUSY.acquire(blocking=False):
            return self.send(429)
        try:
            try:
                result = solve(text) if self.path == "/solve" else self.ask_local(text)
            except (RuntimeError, OSError, ValueError):
                return self.send(503)
            self.send(200, json.dumps({"answer": result}).encode(), "application/json")
        finally:
            if self.path == "/ask":
                BUSY.release()


def server(port=8173):
    httpd = ThreadingHTTPServer(("127.0.0.1", port), LocalStudio)
    httpd.authority = "127.0.0.1:" + str(httpd.server_port)
    httpd.session = secrets.token_hex(24)
    return httpd


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ShikshaOS local studio")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=8173)
    options = parser.parse_args()
    try:
        studio = server(options.port)
    except (OverflowError, OSError):
        parser.error(
            "Cannot bind the local port. Try --port 8174 for a separate workspace."
        )
    with studio:
        address = "http://" + studio.authority
        print(address, flush=True)
        print("Press Ctrl+C to stop. Developed by Aman Kumar | IIT Delhi")
        if not options.no_browser:
            webbrowser.open(address)
        try:
            studio.serve_forever()
        except KeyboardInterrupt:
            pass
