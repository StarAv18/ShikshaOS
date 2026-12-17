"""Exercise the actual local distribution. No external account or model required."""

import json
import os
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright


class Static(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Lab(unittest.TestCase):
    def test_browser(self):
        dist = Path(os.environ.get("STUDIO_DIST", Path(__file__).resolve().parents[1] / "dist")).resolve()
        self.assertTrue((dist / "index.html").is_file())
        handler = partial(Static, directory=str(dist))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/"
                with sync_playwright() as p:
                    b = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
                    print("Chromium", b.version)
                    for width in [360, 768, 1440]:
                        with self.subTest(width=width):
                            page = b.new_page(viewport={"width": width, "height": 860})
                            try:
                                self.exercise(page, url, width)
                            finally:
                                page.close()
                    b.close()
            finally:
                server.shutdown()
                thread.join()

    def exercise(self, page, url, width):
        errors = []
        page.set_default_timeout(5000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: errors.append(r.url) if not r.url.startswith(url) else None)
        if width == 360:
            page.add_init_script(
                "Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}})"
            )
        def fits():
            self.assertTrue(
                page.evaluate("document.documentElement.scrollWidth<=innerWidth"),
                page.url,
            )
        page.goto(url)
        expect(page.locator("#mode")).to_contain_text("Offline pack ready")
        page.context.set_offline(True)
        self.assertTrue(page.evaluate("!!navigator.serviceWorker.controller"))
        page.reload()
        expect(page.locator("#query")).to_be_visible()
        fits()
        # Independent learner path on the actual static bundle with network disabled.
        page.locator("#query").fill("jhula")
        page.locator("#query").press("Enter")
        page.get_by_text("Check the source", exact=True).click()
        expect(page.locator("#results details[open]")).to_contain_text("Card 10")
        page.locator('#results a[href="#lesson/9"]').first.click()
        page.locator("#language").select_option(index=2)
        expect(page.locator("#view h2").first).to_contain_text("आवर्तकाल")
        page.locator('a[href="#swing"]').click()
        expect(page.locator("#metrics b")).to_have_text("Period 2.01 s")
        page.locator("#moon").click()
        expect(page.locator("#metrics b")).to_have_text("Period 4.94 s")
        page.locator("#reset").click()
        expect(page.locator("#metrics b")).to_have_text("Period 2.01 s")
        fits()
        page.locator('#view a[href="#lesson/9"]').first.click()
        page.locator('a[href="#practice/9"]').first.click()
        expect(page.locator("#question")).to_contain_text("T = 2 s")
        page.locator("#answer").fill("4")
        page.locator("#answer").press("Enter")
        expect(page.locator("#tally")).to_have_text("1 / 1 correct")
        expect(page.locator("#check")).to_be_disabled()
        page.locator('nav a[href="#progress"]').click()
        expect(page.locator('#view a[href="#practice/9"]').first).to_contain_text("1/1")
        page.reload()
        expect(page.locator('#view a[href="#practice/9"]').first).to_contain_text(
            "Start" if width == 360 else "1/1"
        )
        page.locator('nav a[href="#learn"]').click()
        fits()
        page.locator("#formula-examples").select_option(index=19)
        expect(page.locator("#query")).to_have_value("परास १० m/s ४५ डिग्री g=१० m/s²")
        page.locator("#query").press("Enter")
        expect(page.locator("#results li").last).to_have_text("10 m")
        fits()
        page.locator("#query").fill("y = (x − 3)² − 1")
        page.locator("#query").press("Enter")
        page.locator('#results a[href*="#plot/"]').press("Enter")
        expect(page.locator("#h")).to_have_value("3")
        fits()
        page.locator("#lang").select_option("Hinglish")
        self.assertIn("Jab", page.locator("#explain").inner_text())
        page.locator("#h").press("ArrowRight")
        expect(page.locator("#h")).to_have_value("4")
        page.locator("#answer").fill("-1")
        page.locator("#answer").press("Enter")
        page.locator("#lang").select_option(index=2)
        expect(page.locator("#explain")).to_contain_text("शीर्ष")
        expect(page.locator("#score")).to_have_text("1 / 1")
        page.goto(url+"#class")
        page.locator(".intervention summary").first.press("Enter")
        expect(page.locator(".intervention .example").first).to_be_visible()
        fits()
        page.locator("#swap").click()
        expect(page.locator("#view h2").first).to_have_text("Class B")
        for section in ("labs", "practice", "progress", "settings"):
            page.locator('header a[href="#'+section+'"]').click()
            if section == "settings":
                expect(page.locator("#restore")).to_be_visible()
            else:
                expect(page.locator('header a[href="#'+section+'"]')).to_have_attribute("aria-current","page")
            fits()
        if width != 360:
            page.on("dialog", lambda dialog: dialog.accept())
            page.locator("#restore").set_input_files({
                "name": "example.json", "mimeType": "application/json",
                "buffer": b"[[3,false,1000]]",
            })
            expect(page.locator("#notice")).to_contain_text("Progress restored")
            self.assertTrue(page.evaluate("!!navigator.serviceWorker.controller"))
            page.reload()
            with page.expect_download() as download:
                page.locator("#save").click()
            self.assertEqual(json.loads(download.value.path().read_bytes()), [[3, False, 1000, 0, 1]])
            page.locator('header a[href="#progress"]').click()
            expect(page.locator("#review-plan")).to_be_visible()
            fits()
        self.assertFalse(errors)


if __name__ == "__main__":
    unittest.main()
