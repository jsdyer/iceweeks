"""Exercise the application at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.route("https://www.polarview.aq/**", lambda route: route.abort())
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.locator("#chart-first a").first.wait_for()
                page.locator("#chart-second a").first.wait_for()
                assert page.locator("#first").input_value() != page.locator("#second").input_value()
                assert "Both winters" in page.locator("#coverage").inner_text()
                page.locator("#first").select_option("2025")
                page.locator("#second").select_option("2024")
                page.locator("#week").fill("11")
                assert "2026-02-16" in page.locator("#chart-first").inner_text()
                assert "2025-02-17" in page.locator("#chart-second").inner_text()
                assert page.locator('#chart-first a[href$=".pdf"]').get_attribute("href").endswith(".pdf")
                page.locator("#next").click()
                assert "Week 13" in page.locator("#week-label").inner_text()
                page.locator("#play").click()
                assert page.locator("#play").inner_text() == "Pause"
                page.locator("#play").click()
                page.locator("#second").select_option("2023")
                page.locator("#week").focus()
                page.keyboard.press("Home")
                assert "No chart indexed" in page.locator("#chart-second").inner_text()
                assert page.locator("#prev").is_disabled()
                page.locator("#first").select_option("2026")
                first_pdf = page.locator('#chart-first a[href$=".pdf"]')
                assert first_pdf.get_attribute("href").endswith("/20261207/WIS57CT_20261207.pdf")
                page.locator("#next").click()
                assert first_pdf.get_attribute("href").endswith("/20261214/WIS57CT_20261214.pdf")
                gis = page.locator('#chart-first a[href$=".zip"]')
                assert gis.get_attribute("href").endswith("/20261214/14122026_CEXPREC.zip")
                with page.expect_download() as download:
                    page.click('a[download]')
                assert download.value.suggested_filename == "chart-index.csv"
                page.locator("#second").select_option("2025")
                page.locator("#week").fill("11")
                if page.locator("#compare").is_visible():
                    page.locator("#compare").click()
                    assert "Both winters" in page.locator("#coverage").inner_text()
                page.locator("#first").select_option("2025")
                assert "different winters" in page.locator("#coverage").inner_text()
                page.locator("#latest").click()
                assert "Both winters" in page.locator("#coverage").inner_text()
                assert page.locator("#strip button").count() == 22
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/#first=2025&second=2024&week=12")
                page.locator('#strip .both[aria-pressed=true]',has_text="12").wait_for()
                page.locator("#strip button").nth(12).click()
                page.locator("#share").click()
                assert "week=13" in page.url
                page.reload()
                page.locator("#week-label",has_text="Week 13").wait_for()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, data interaction and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
