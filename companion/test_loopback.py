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
