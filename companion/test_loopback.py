import http.client
import json
import threading
import unittest
from unittest.mock import patch

from local_studio import BUSY, server


class Web(unittest.TestCase):
    def setUp(self):
        self.s = server(0)
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def tearDown(self):
        self.s.shutdown()
        self.s.server_close()

    def send(self, data, path="/ask", **headers):
        auth = {
            "Content-Type": "application/json",
            "Origin": "http://" + self.s.authority,
            "X-Studio-Session": self.s.session,
            **headers,
        }
        c = http.client.HTTPConnection(self.s.authority, timeout=5)
        c.request("POST", path, json.dumps(data), auth)
        r = c.getresponse()
        value = r.status, r.read()
        c.close()
        return value

    def test_origin(self):
        item = {"question": "3 squared"}
        self.assertEqual(self.send(item, Origin="https://example.org")[0], 403)
        self.assertEqual(self.send(item, Host="example.org")[0], 403)
        self.assertEqual(self.send(item, **{"X-Studio-Session": "invalid"})[0], 403)
        self.assertEqual(self.send({**item, "provider": "personal"})[0], 400)
        self.assertEqual(self.send({"question": "x" * 9000})[0], 413)
        with BUSY:
            self.assertEqual(self.send(item)[0], 429)
        self.assertIn(b"= 9", self.send(item)[1])

    def test_web(self):
        c = http.client.HTTPConnection(self.s.authority, timeout=5)
        c.request("GET", "/")
        self.assertIn(b"local-session", c.getresponse().read())
        c.request("GET", "/companion/provider.py")
        self.assertEqual(c.getresponse().status, 404)
        c.close()
        with patch("local_studio.reply", side_effect=RuntimeError("synthetic-error")):
            self.assertEqual(self.send({"question": "test"}), (503, b""))

    def test_no_inference(self):
        with BUSY, patch("local_studio.reply", side_effect=AssertionError):
            self.assertIn(b"49", self.send({"question": "७ का वर्ग"}, "/solve")[1])
            self.assertIsNone(
                json.loads(self.send({"question": "unknown"}, "/solve")[1])["answer"]
            )
            self.assertEqual(
                self.send({"question": "unknown"}, "/solve", Origin="null")[0], 403
            )

    def test_disconnect_frees_model(self):
        import socket
        from concurrent.futures import ThreadPoolExecutor

        original = http.client.HTTPConnection

        def headers():
            return {
                "Origin": "http://" + self.s.authority,
                "X-Studio-Session": self.s.session,
                "Content-Type": "application/json",
            }

        with socket.socket() as listener, ThreadPoolExecutor(1) as pool:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            listener.settimeout(4)

            def connect(host, *args, **kwargs):
                if host == "127.0.0.1" and args and args[0] == 11434:
                    return original(*listener.getsockname(), timeout=4)
                return original(host, *args, **kwargs)

            with patch("provider.http.client.HTTPConnection", side_effect=connect):
                browser = original(self.s.authority, timeout=3)
                browser.request(
                    "POST",
                    "/ask",
                    json.dumps({"question": "Explain a parabola"}),
                    headers(),
                )
                peer, _ = listener.accept()
                with peer:
                    peer.settimeout(3)
                    request = b""
                    while b"\r\n\r\n" not in request:
                        packet = peer.recv(4096)
                        self.assertTrue(packet)
                        request += packet
                    self.assertIn(b"POST /api/generate", request)
                    self.assertEqual(self.send({"question": "test"})[0], 429)
                    self.assertIn(
                        b"= 16", self.send({"question": "4 squared"}, "/solve")[1]
                    )
                    browser.close()

                    def wait_for_close():
                        while peer.recv(4096):
                            pass

                    pool.submit(wait_for_close).result(timeout=2)
                    self.assertTrue(BUSY.acquire(timeout=2))
                    BUSY.release()
                    self.assertIn(b"= 25", self.send({"question": "5 squared"})[1])

    def test_bad_frames(self):
        self.assertEqual(
            self.send({"question": "foo"}, **{"Transfer-Encoding": "chunked"})[0], 400
        )
        self.assertEqual(
            self.send({"question": "foo"}, **{"Content-Length": "-4"})[0], 413
        )

    def test_unexpected_asset(self):
        import tempfile
        from pathlib import Path

        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("local_studio.ROOT", Path(tmp)),
        ):
            Path(tmp, "notes.txt").write_text("synthetic")
            c = http.client.HTTPConnection(self.s.authority, timeout=3)
            c.request("GET", "/notes.txt")
            response = c.getresponse()
            self.assertEqual(response.status, 404)
            self.assertEqual(response.read(), b"")
            c.close()
