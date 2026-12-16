"""Run on a development machine with Playwright and Chromium installed."""

import os
import unittest

from playwright.sync_api import sync_playwright


class Lab(unittest.TestCase):
    def test_browser(self):
        with sync_playwright() as p:
            b = p.chromium.launch()
            for width in [360, 768, 1440]:
                page = b.new_page(viewport={"width": width, "height": 860})
                errors = []
                page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
                page.add_init_script(
                    "Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}})"
                )
                page.goto(
                    os.getenv("LAB_URL", "http://127.0.0.1:8080/") + "algebra.html"
                )
                self.assertTrue(
                    page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                )
                page.locator("#lang").select_option("Hinglish")
                self.assertIn("Jab", page.locator("#explain").inner_text())
                page.locator("#h").press("ArrowRight")
                page.locator("#answer").fill("-1")
                page.locator("#answer").press("Enter")
                self.assertEqual(page.locator("#score").inner_text(), "1 / 1")
                self.assertFalse(errors)
                page.close()
            b.close()


if __name__ == "__main__":
    unittest.main()
