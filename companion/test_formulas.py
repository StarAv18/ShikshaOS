import unittest
from unittest.mock import patch

from formulas import EXAMPLES, HINDI_EXAMPLES
from tutor import reply, solve


class Worked(unittest.TestCase):
    def test_all_notes_without_model(self):
        answers = (
            "= 7",
            "= -5",
            "= 16",
            "(3, 5) minimum",
            "(x+3)(x+2)",
            "12 m/s",
            "-4 m/s²",
            "20 m",
            "10 m",
            "2.00709 s",
        )
        with patch("tutor.ask", side_effect=AssertionError):
            for n, (q, expected) in enumerate(zip(EXAMPLES, answers, strict=True), 1):
                with self.subTest(q=q):
                    result = reply(q, "local", None)
                    self.assertIn(expected, result)
                    self.assertIn(f"Field note {n:02d}", result)
                    self.assertIn(q, solve("मदद"))

    def test_offline_unknown_never_calls_model(self):
        with patch("tutor.ask") as ask:
            self.assertIn(
                "No question was sent", reply("unknown topic", "offline", None)
            )
            ask.assert_not_called()
            ask.return_value = "example"
            self.assertIn("Generated draft", reply("unknown topic", "local", None))
            ask.assert_called_once()

    def test_hindi_templates(self):
        with patch("tutor.ask", side_effect=AssertionError):
            for i, (question, result) in enumerate(
                zip(
                    HINDI_EXAMPLES,
                    (
                        "= 7",
                        "= -5",
                        "= 16",
                        "(3, 5)",
                        "(x+3)(x+2)",
                        "12 m/s",
                        "-4 m/s²",
                        "20 m",
                        "10 m",
                        "2.00709 s",
                    ),
                    strict=True,
                ),
                1,
            ):
                value = reply(question, "offline", None)
                self.assertIn(result, value)
                self.assertIn(f"पाठ {i:02d}", value)

    def test_local_language(self):
        for q, answer in (
            ("७ का वर्ग क्या है?", "49"),
            ("5 ka square", "25"),
            ("चाल ६० मीटर ५ सेकंड में", "12 m/s"),
            ("त्वरण -2 m/s से 4 m/s 3 s में", "2 m/s²"),
            ("परास 10 m/s 45 डिग्री g=10 m/s²", "10 m"),
            ("गुणनखंड x² - 4x + 4", "(x-2)(x-2)"),
            ("लोलक १ मीटर g=१० m/s²", "1.98692 s"),
        ):
            self.assertIn(answer, solve(q), q)

    def test_bounds(self):
        for q in (
            "-3²",
            "2 3x+1,x=3",
            "free fall 3 s",
            "pendulum 1 km g=10 m/s²",
            "range 10 m/s 45° g=10 m/s² with wind",
        ):
            self.assertIsNone(solve(q), q)
        for q, answer in (
            ("factor x² + 1x + 1", "No integer"),
            ("range 12 m/s 90° g=10 m/s²", "≈ 0 m"),
            ("pendulum 0 m g=10 m/s²", "positive"),
            ("acceleration 1 m/s to 2 m/s in 0 s", "positive"),
            ("free fall 2 s g=0 m/s²", "positive"),
            ("vertex y=0(x+1)^2-3", "no unique"),
        ):
            self.assertIn(answer, solve(q), q)
