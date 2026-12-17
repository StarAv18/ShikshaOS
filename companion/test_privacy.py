"""Local-only HTTPS contract checks. Never authenticate to a provider."""

import http.client
import io
import json
import os
import secrets
import shutil
import ssl
import subprocess
import tempfile
import threading
import traceback
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock, patch

import provider as p


class Storage(unittest.TestCase):
    def test_device_persistence(self):
        api = Mock(CRED_PERSIST_LOCAL_MACHINE=2)
        backend = Mock(persist=3)
        self.assertIs(p.device_vault(backend, api), backend)
        self.assertEqual(backend.persist, 2)

        class Ignored:
            @property
            def persist(self):
                return 3

            @persist.setter
            def persist(self, value):
                pass

        with self.assertRaises(RuntimeError):
            p.device_vault(Ignored(), api)

    def test_failed_removal_locks_reads(self):
        vault = p.Vault()
        backend = vault.backend = Mock()
        backend.get_password.return_value = "disposable"
        with self.assertRaises(p.Unavailable):
            vault.clear()
        self.assertIsNone(vault.memory)
        with self.assertRaises(p.Unavailable):
            vault.get()
        backend.get_password.return_value = None
        vault.clear()
        self.assertIsNone(vault.get())

    def test_backend_error_redaction_and_rollback(self):
        value = secrets.token_hex(24)
        v = p.Vault()
        backend = v.backend = Mock()
        backend.get_password.side_effect = [None, value, None]
        backend.set_password.side_effect = RuntimeError(value)
        with self.assertRaises(p.Unavailable) as caught:
            v.set(value, True)
        backend.delete_password.assert_called_once_with(*v.account)
        self.assertIsNone(caught.exception.__context__)
        self.assertNotIn(value, str(caught.exception))
        self.assertIsNone(v.memory)

    def test_transport_denies_invalid_inputs_before_connect(self):
        body = {
            "model": p.CLOUD_MODEL,
            "input": "demo",
            "store": False,
            "max_output_tokens": 320,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer synthetic",
        }
        with (
            patch("provider.HTTPSConnection") as cloud,
            patch("provider.http.client.HTTPConnection") as local,
        ):
            for mode in (True, False, "other"):
                with self.assertRaises(p.Unavailable):
                    p.exchange(mode, body, headers)
            with (
                patch("provider.CLOUD_VERIFIED", True),
                patch("provider.PERSONAL_BUDGET", p.Budget(5000, 0, 1, 1, 1000)),
            ):
                for bad in [
                    {"input": "synthetic"},
                    {"model": "other"},
                    {"store": True},
                    {"max_output_tokens": 321},
                    {"extra": True},
                ]:
                    with self.assertRaises(p.Unavailable):
                        p.exchange(True, body | bad, headers)
                for auth in [
                    "Bearer ",
                    "Bearer x\ny",
                    "Bearer " + "x" * 513,
                    "invalid",
                ]:
                    with self.assertRaises(p.Unavailable):
                        p.exchange(True, body, headers | {"Authorization": auth})
            cloud.assert_not_called()
            local.assert_not_called()


class LocalTLS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # This suite requires OpenSSL. Missing verification must fail the check.
        exe = shutil.which("openssl")
        if not exe and os.name == "nt":
            git_ssl = (
                Path(os.environ["ProgramFiles"]) / "Git" / "usr" / "bin" / "openssl.exe"
            )
            if git_ssl.is_file():
                exe = str(git_ssl)
        if not exe:
            raise RuntimeError("OpenSSL is required for local TLS tests")
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        key = Path(directory.name) / "fixture.key"
        cert = Path(directory.name) / "fixture.crt"
        subprocess.run(
            [
                exe,
                "req",
                "-x509",
                "-newkey",
                "rsa:2048",
                "-nodes",
                "-days",
                "1",
                "-subj",
                "/CN=localhost",
                "-addext",
                "subjectAltName=IP:127.0.0.1",
                "-keyout",
                key,
                "-out",
                cert,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            check=True,
            timeout=20,
        )
        server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_context.load_cert_chain(cert, key)
        cls.trust = ssl.create_default_context(cafile=str(cert))

        class Endpoint(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                raw = self.rfile.read(int(self.headers["Content-Length"]))
                server = self.server
                # Record booleans only. Never persist the request or credential.
                body = json.loads(raw)
                server.checks.append(
                    (
                        isinstance(self.connection, ssl.SSLSocket),
                        self.path == "/v1/responses",
                        self.headers.get_all("Authorization")
                        == ["Bearer " + server.marker],
                        server.marker.encode() not in raw,
                        body["input"].endswith(server.question),
                        body["store"] is False,
                        body["max_output_tokens"] == 320,
                        body["model"] == p.CLOUD_MODEL,
                    )
                )
                self.send_response(server.status)
                if server.status == 307:
                    self.send_header("Location", "/unexpected")
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(server.payload)))
                self.end_headers()
                self.wfile.write(server.payload)

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Endpoint)
        cls.addClassCleanup(cls.server.server_close)
        cls.server.socket = server_context.wrap_socket(
            cls.server.socket, server_side=True
        )
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)

    def setUp(self):
        server = self.server
        server.checks = []
        server.marker = secrets.token_hex(26)
        server.question = "synthetic-" + secrets.token_hex(8)
        server.status = 200
        self.vault = p.Vault()
        self.vault.backend = None
        self.vault.set(server.marker, False)
        self.addCleanup(self.vault.clear)
        self.budget = p.Budget(100000, 0, 1, 1, 2048)
        self.receipt = {}
        self.context = self.trust
        real = http.client.HTTPSConnection

        def local_only(host, timeout):
            if host != "api.openai.com" or timeout != 30:
                raise AssertionError("Unexpected provider destination")
            return real(
                "127.0.0.1", server.server_port, context=self.context, timeout=3
            )

        for change in (
            patch("provider.HTTPSConnection", side_effect=local_only),
            patch("provider.CLOUD_VERIFIED", True),
            patch("provider.PERSONAL_BUDGET", self.budget),
        ):
            change.start()
            self.addCleanup(change.stop)

    def response(self, text):
        self.server.payload = json.dumps(
            {
                "status": "completed",
                "usage": {"input_tokens": 18, "output_tokens": 3},
                "output": [
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": text}],
                    }
                ],
            }
        ).encode()

    def submit(self):
        return p.ask(
            self.server.question,
            "personal",
            self.vault,
            approved=True,
            quote=self.budget.preview(),
            receipt=self.receipt,
        )

    def test_wire_and_usage(self):
        self.response("safe reply")
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            self.assertEqual(self.submit(), "safe reply")
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(self.receipt, {"input_tokens": 18, "output_tokens": 3})
        self.assertEqual(self.server.checks, [(True,) * 8])
        self.assertEqual((self.budget.pending, self.budget.used), (0, 21))

    def test_redirect_and_echo(self):
        token = self.server.marker
        for text in (token, token[:10] + "\n" + token[10:], "Authorization: redacted"):
            self.response(text)
            with self.assertRaises(p.Unavailable):
                self.submit()
        self.server.status = 307
        self.response(token)
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            try:
                self.submit()
            except p.Unavailable as error:
                self.assertIsNone(error.__context__)
                traceback.print_exc()
            else:
                self.fail("Redirect accepted")
        self.assertEqual(self.receipt, {})
        self.assertNotIn(token, out.getvalue())
        self.assertNotIn(self.server.question, out.getvalue())
        self.assertEqual(self.server.checks, [(True,) * 8] * 4)
        self.assertTrue(self.budget.unknown)

    def test_untrusted_certificate(self):
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.response("answer")
        with self.assertRaises(p.Unavailable):
            self.submit()
        self.assertEqual(self.server.checks, [])
        self.assertTrue(self.budget.unknown)
