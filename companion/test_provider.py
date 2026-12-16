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
        with patch("provider.CLOUD_VERIFIED", True):
            with self.assertRaises(p.Unavailable):
                p.ask("x", "personal", v)
            send.return_value = {
                "output": [
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": "canary"}],
                    }
                ]
            }
            with self.assertRaises(p.Unavailable):
                p.ask("x", "personal", v, approved=True)
            send.side_effect = TimeoutError("canary")
            with self.assertRaises(p.Unavailable) as error:
                p.ask("x", "personal", v, approved=True)
            self.assertNotIn("canary", str(error.exception))
        self.assertEqual(send.call_count, 3)

    @patch("provider.http.client.HTTPSConnection")
    def test_denied(self, client):
        for code in (301, 401, 429, 500):
            client.return_value.getresponse.return_value.status = code
            with self.assertRaises(p.Unavailable):
                p.exchange(True, {}, {})
            client.assert_called_with("api.openai.com", timeout=30)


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
