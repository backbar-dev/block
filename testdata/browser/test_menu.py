"""Exercise the primary links in the output of menu-site.sh, offline."""
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve(strict=True)


def exercise(browser, width, mode):
    context = browser.new_context(
        viewport={"width": width, "height": 860}, service_workers="block",
        java_script_enabled=mode != "disabled", reduced_motion="reduce")
    held = []
    errors = []

    def serve(route):
        url = urlsplit(route.request.url)
        file = root / url.path.lstrip("/")
        if file.is_dir():
            file /= "index.html"
        if (url.hostname != "local.invalid" or not file.is_file()
                or not file.resolve().is_relative_to(root)):
            return route.abort()
        if url.path.startswith("/js/handbook.") and not held:
            held.append((route, file))
            if mode == "missing":
                return route.abort()
            if mode.startswith("late"):
                return
        route.fulfill(path=file)

    context.route("**/*", serve)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(4000)
    late = mode.startswith("late")
    response = page.goto("https://local.invalid/guidelines/parking/",
                         wait_until="commit" if late else "load")
    assert response.ok

    def reach(item):
        item.wait_for(state="visible")
        for _ in range(40):
            if item.evaluate("el => document.activeElement === el"):
                return
            page.keyboard.press("Tab")
        raise AssertionError(f"Cannot tab to {item}")

    phone = width <= 900
    button = page.locator(".hb-menu-button")
    if phone:
        reach(button if mode == "on" else page.locator(".hb-basic-menu summary"))
        page.keyboard.press("Enter")
    else:
        assert not button.is_visible() and not page.locator(".hb-basic-menu").is_visible()
    area = "#hb-menu" if phone else ".hb-side-sections"
    link = page.locator(area + ' a.hb-section-link[href="/guidelines/"]')
    reach(link)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    selected = link.element_handle()
    if mode == "missing":
        assert held
    if late:
        if mode == "late-away":
            for _ in range(40):
                page.keyboard.press("Tab")
                if not page.evaluate("document.activeElement.closest('.hb-basic-menu')"):
                    break
            selected = page.locator(":focus").element_handle()
        route, file = held[0]
        route.fulfill(path=file)
        page.wait_for_load_state("load")
        assert page.locator("html.hb-interactive").count() == 1
        assert selected.evaluate("el => document.activeElement === el")
        if mode == "late-away":
            assert page.locator("#hb-menu").is_hidden()
        elif phone:
            assert button.get_attribute("aria-expanded") == "true"
    if mode != "late-away":
        assert link.is_visible()
        page.keyboard.press("Enter")
        page.wait_for_url("https://local.invalid/guidelines/")
        assert page.locator("h1").first.inner_text().strip() == "Guidelines"
    assert not errors, errors
    context.close()
    print("PASS", width, mode, flush=True)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    for width in (320, 900, 901, 1280):
        for mode in ("disabled", "missing", "on", "late"):
            exercise(browser, width, mode)
        if width <= 900:
            exercise(browser, width, "late-away")
    browser.close()
