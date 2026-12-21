"""One direct visit must leave the article readable and styled without the server."""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright


class PublicFiles(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Require the worker's saved copy after the server shuts down.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def decoded_marker(page):
    marker = page.get_by_role("img", name="A sample marker for the fictional car park.")
    marker.scroll_into_view_if_needed()
    return marker.evaluate("""async image => {
        await image.decode();
        return [image.currentSrc, image.naturalWidth, image.naturalHeight];
    }""")


def check(browser, root):
    assert not (root / "sw.js").exists()
    assert not (root / "updates/hb-sw.js").exists()
    page = browser.new_page(viewport={"width": 390, "height": 820})
    page.set_default_timeout(8000)
    handler = partial(PublicFiles, directory=root)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}"
        article = base + "/guidelines/parking/#on-the-day"
        try:
            page.goto(article)
            expect(page.locator("main h1")).to_have_text("Parking and getting here")
            online_image = decoded_marker(page)
            assert online_image[0].startswith(base + "/guidelines/parking/")
            assert online_image[1:] == [192, 192], online_image
            page.wait_for_function(
                "url => navigator.serviceWorker.controller?.scriptURL === url && "
                "navigator.serviceWorker.controller.state === 'activated'",
                arg=base + "/guidelines/hb-sw.js",
            )
            page.goto(base + "/updates/")
            expect(page.locator("main h1")).to_have_text("Updates")
            assert not page.evaluate("Boolean(navigator.serviceWorker.controller)")
        finally:
            server.shutdown()

    page.context.set_offline(True)
    response = page.goto(article)
    assert response.ok and response.from_service_worker
    expect(page).to_have_url(article)
    expect(page.locator("main .content")).to_contain_text("car park entrance is on Smith Street")
    expect(page.locator(".hb-saved-note")).to_be_visible()
    expect(page.locator(".hb-page-head")).to_have_css("border-top-width", "4px")
    assert decoded_marker(page) == online_image


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            check(browser, Path(sys.argv[1]).resolve(strict=True))
        finally:
            browser.close()
