import unittest
from unittest.mock import Mock, patch

import provider as p


class Checks(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(p.quota(100, 74, 0, 1), "warn")
        self.assertEqual(p.quota(100, 88, 1, 1), "stop")
        self.assertEqual(p.quota(None, 0, 0, 1), "stop")

    def test_storage(self):
        v = p.Vault()
        v.backend = None
        v.set("canary", False)
        self.assertEqual(v.get(), "canary")
        v.clear()
        self.assertFalse(v.get())
        with self.assertRaises(p.Unavailable):
            v.set("canary", True)

    @patch("provider.exchange")
    def test_modes(self, send):
        v = Mock()
        v.get.return_value = "canary"
        with self.assertRaises(p.Unavailable):
            p.ask("x", "personal", v, approved=True)
        send.assert_not_called()
        send.return_value = {"response": "ok"}
        self.assertEqual(p.ask("x", "local", v), "ok")
        v.get.assert_not_called()
        budget = p.Budget(10000, 0, 1, 1, 100)
        quote = budget.preview()
        with (
            patch("provider.CLOUD_VERIFIED", True),
            patch("provider.PERSONAL_BUDGET", budget),
        ):
            with self.assertRaises(p.Unavailable):
                p.ask("x", "personal", v)
            send.return_value = {
                "usage": {"input_tokens": 9, "output_tokens": 4},
                "status": "completed",
                "output": [
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": "canary"}],
                    }
                ],
            }
            with self.assertRaises(p.Unavailable):
                p.ask("x", "personal", v, approved=True, quote=quote)
            send.side_effect = TimeoutError("canary")
            with self.assertRaises(p.Unavailable) as error:
                p.ask("x", "personal", v, approved=True, quote=quote)
            self.assertNotIn("canary", str(error.exception))
        self.assertEqual(send.call_count, 3)

    @patch("provider.HTTPSConnection")
    def test_denied(self, client):
        v = Mock()
        v.get.return_value = "canary"
        for code in (301, 401, 429, 500):
            client.return_value.getresponse.return_value.status = code
            budget = p.Budget(10000, 0, 1, 1, 1000)
            with (
                patch("provider.CLOUD_VERIFIED", True),
                patch("provider.PERSONAL_BUDGET", budget),
                self.assertRaises(p.Unavailable),
            ):
                p.ask("test", "personal", v, approved=True, quote=budget.preview())
            client.assert_called_with("api.openai.com", timeout=30)
            self.assertTrue(budget.unknown)


class FormulaRegression(unittest.TestCase):
    def test_regression(self):
        from check_local import examples
        from tutor import reply, solve

        for q, expected in examples:
            self.assertIn("= " + str(expected) if expected != 12 else "≈ 12", solve(q))
        with patch("tutor.ask", side_effect=AssertionError):
            self.assertIn("4 s", reply(examples[1][0], "local", None))
        self.assertIsNone(
            solve("a pendulum period 2 s length quadruples and gravity doubles")
        )
        self.assertIsNone(solve("speed 6 km in 2 seconds"))
        self.assertIn("positive", solve("speed 6 m in 0 s"))
        self.assertIsNone(solve("-3^2"))


class NativeStorage(unittest.TestCase):
    def test_reopen_delete(self):
        entries = {}

        class Store:
            def set_password(self, a, b, c):
                entries[(a, b)] = c

            def get_password(self, a, b):
                return entries.get((a, b))

            def delete_password(self, a, b):
                entries.pop((a, b))

        v = p.Vault()
        v.backend = Store()
        v.set("ephemeral", True)
        second = p.Vault()
        second.backend = Store()
        self.assertEqual(second.get(), "ephemeral")
        second.clear()
        self.assertIsNone(v.get())
        with self.assertRaises(p.Unavailable):
            v.set("bad\nheader", True)


class Truncation(unittest.TestCase):
    @patch(
        "provider.exchange",
        return_value={"response": "unfinished", "done_reason": "length"},
    )
    def test_incomplete_model_response(self, send):
        with self.assertRaises(p.Unavailable):
            p.ask("test", "local", None)


class GuardTests(unittest.TestCase):
    def test_reservations(self):
        budget = p.Budget(1000, 0, 1, 1, 80)
        quote = budget.preview()
        a = budget.reserve(quote)
        with self.assertRaises(p.Unavailable):
            budget.reserve(quote)
        self.assertEqual(budget.preview(), (400, "warn"))
        b = budget.reserve(budget.preview())
        with self.assertRaises(p.Unavailable):
            budget.preview()
        budget.settle(a, {"input_tokens": 10, "output_tokens": 7})
        self.assertEqual((budget.used, budget.pending), (17, 400))
        with self.assertRaises(p.Unavailable):
            budget.settle(b, None)
        with self.assertRaises(p.Unavailable):
            budget.preview()
        for args in [
            (1000, None, 1, 1, 80),
            (1000, 0, None, 1, 80),
            (1000, 500, 1, 1, 80),
        ]:
            with self.assertRaises(p.Unavailable):
                p.Budget(*args).preview()

    def test_cancel_socket(self):
        import socket
        from concurrent.futures import ThreadPoolExecutor

        cancel = p.Cancellation()
        with socket.socket() as listener, ThreadPoolExecutor(1) as pool:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            listener.settimeout(4)
            factory = p.http.client.HTTPConnection

            def connect(*args, **kwargs):
                return factory(*listener.getsockname(), timeout=4)

            with patch("provider.http.client.HTTPConnection", side_effect=connect):
                future = pool.submit(p.ask, "test", "local", None, cancel=cancel)
                client, _ = listener.accept()
                with client:
                    client.settimeout(4)
                    self.assertIn(b"POST /api/generate", client.recv(8192))
                    cancel.cancel()
                    with self.assertRaises(p.Unavailable):
                        future.result(timeout=2)
        self.assertIsNone(cancel.transport)
        with patch("provider.exchange") as send:
            with self.assertRaises(p.Unavailable):
                p.ask("test", "local", None, cancel=cancel)
            send.assert_not_called()

    @patch("provider.exchange")
    def test_missing_budget(self, send):
        with patch("provider.CLOUD_VERIFIED", True), self.assertRaises(p.Unavailable):
            p.ask("x", "personal", Mock(), approved=True)
        send.assert_not_called()

    def test_simultaneous_requests(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        budget = p.Budget(1000, 0, 1, 1, 180)
        quote = budget.preview()
        gate = Barrier(8)

        def reserve(_):
            gate.wait(timeout=4)
            try:
                return budget.reserve(quote)
            except p.Unavailable:
                return 0

        with ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(pool.map(reserve, range(8))), 500)
        self.assertEqual(budget.pending, 500)
        with self.assertRaises(p.Unavailable):
            budget.settle(500, {"input_tokens": 181, "output_tokens": 12})
        self.assertTrue(budget.unknown)

    @patch("provider.exchange")
    def test_accounting(self, send):
        budget = p.Budget(5000, 100, 2, 3, 500)
        vault = Mock()
        vault.get.return_value = "synthetic"
        send.return_value = {
            "status": "completed",
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": "answer"}],
                }
            ],
            "usage": {"input_tokens": 50, "output_tokens": 7},
        }
        with (
            patch("provider.CLOUD_VERIFIED", True),
            patch("provider.PERSONAL_BUDGET", budget),
        ):
            self.assertEqual(
                p.ask("q", "personal", vault, approved=True, quote=budget.preview()),
                "answer",
            )
            self.assertEqual((budget.used, budget.pending), (221, 0))
            self.assertEqual(send.call_args.args[2], {})
            with self.assertRaises(p.Unavailable):
                p.ask("q", "personal", vault, approved=True)
            self.assertEqual(send.call_count, 1)


class ReceiptTests(unittest.TestCase):
    @patch("provider.exchange")
    def test_local_counts_are_numeric_and_opt_in(self, send):
        from tutor import reply

        for count in [True, -1, None, "private", {}, 10000001]:
            send.return_value = {
                "response": "ok",
                "prompt_eval_count": count,
                "eval_count": 4,
            }
            receipt = {}
            reply("test", "local", None, receipt=receipt)
            self.assertEqual(receipt, {})
        send.return_value = {
            "response": "ok",
            "prompt_eval_count": 19,
            "eval_count": 4,
            "unrelated": "ignored",
        }
        receipt = {}
        reply("test", "local", None, receipt=receipt)
        self.assertEqual(receipt, {"input_tokens": 19, "output_tokens": 4})

    def test_formula_has_no_token_receipt(self):
        from tutor import reply

        receipt = {}
        with patch("provider.exchange", side_effect=AssertionError):
            self.assertIn("49", reply("७ का वर्ग", "local", None, receipt=receipt))
        self.assertEqual(receipt, {})

    @patch("provider.exchange")
    def test_missing_quote_does_not_read_key(self, send):
        vault = Mock()
        with (
            patch("provider.CLOUD_VERIFIED", True),
            patch("provider.PERSONAL_BUDGET", p.Budget(5000, 0, 1, 1, 1000)),
            self.assertRaises(p.Unavailable),
        ):
            p.ask("test", "personal", vault, approved=True)
        vault.get.assert_not_called()
        send.assert_not_called()
