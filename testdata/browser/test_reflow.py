"""Enable nativeMenu in the preview, then run python3 testdata/browser/test_reflow.py http://localhost:1313."""
import sys

from playwright.sync_api import sync_playwright


def fits(locator):
    return locator.evaluate("el => el.scrollWidth <= el.clientWidth + 1")


def check_page(page, base, path, width):
    page.goto(base + path)
    page.evaluate('document.documentElement.style.fontSize = "200%"')
    page.evaluate("document.fonts.ready")
    title = page.locator("main h1")
    assert fits(page.locator("html")), (path, width, "page")
    title.evaluate('el => el.textContent = "Sommerferienprogrammverwaltung"')
    assert fits(title) and fits(page.locator("html")), (path, width, "title")
    if width <= 900:
        page.locator(".hb-menu-button").press("Enter")
        menu = page.locator("#hb-menu")
        menu.wait_for(state="visible")
        assert fits(menu), (path, width, "menu")
        page.keyboard.press("Escape")
        menu.wait_for(state="hidden")
    if path == "/":
        page.locator(".hb-hero-search input").fill("parking")
        results = page.locator(".hb-hero-search [role=listbox]")
        results.locator("[role=option]").first.wait_for()
        assert fits(results), (path, width, "results")
        page.keyboard.press("Escape")
        page.locator(".hb-section-card a").first.click()
        page.wait_for_url("**/guidelines/")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for width in (320, 390, 900, 901, 1280):
            page = browser.new_page(viewport={"width": width, "height": 800},
                                    service_workers="block", reduced_motion="reduce")
            page.set_default_timeout(5000)
            for path in ("/", "/guidelines/parking/"):
                check_page(page, sys.argv[1].rstrip("/"), path, width)
            page.close()
        browser.close()
