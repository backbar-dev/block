"""A folder's saved pages must go at sign-out, and when the folder stops needing sign-in.

Usage: test_folder_signout.py GATED_SITE PUBLIC_SITE

Both are builds of one declared site (it has a backbar.yaml), made with
-b http://127.0.0.1:8798/, which the test serves. In the first the staff
folder needs sign-in; in the second the same folder is public.
"""
import sys
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

PAGE = "/staff/after-hours-contacts/"
SAVED = ("caches.open('hb-sections-pages').then(c => c.keys())"
         ".then(k => k.map(r => new URL(r.url).pathname))")
ok = []


def check(name, condition):
    ok.append(bool(condition))
    print(("PASS " if condition else "FAIL ") + name)


def serve(state):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=state["root"], **kwargs)

        def log_message(self, *args):
            pass

        def do_GET(self):
            if state.get("slow") and self.path.startswith(PAGE):
                time.sleep(3)
            super().do_GET()

        def end_headers(self):
            if self.path.startswith("/staff"):
                # As the gate does: no-cache, and the reader named.
                self.send_header("Cache-Control", "private, no-cache")
                self.send_header("X-Reader", "person")
            if self.path.endswith("/hb-sw.js"):
                # Both builds are made within one second, so a validating
                # request would be answered "not modified".
                self.send_header("Cache-Control", "no-store")
            super().end_headers()

    server = ThreadingHTTPServer(("127.0.0.1", 8798), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    return server


def signed_in_save(page, base):
    """Visit the gated page as a signed-in reader until a worker controls it."""
    for _ in range(5):
        page.goto(base + PAGE)
        page.wait_for_timeout(500)
        if page.evaluate("Boolean(navigator.serviceWorker.controller)"):
            break
    page.goto(base + PAGE)
    page.wait_for_timeout(800)


def main(gated, public):
    state = {"root": Path(gated).resolve(strict=True)}
    public = Path(public).resolve(strict=True)
    server = serve(state)
    base = f"http://127.0.0.1:{server.server_port}"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        page = ctx.new_page()
        page.set_default_timeout(8000)
        forgot = "localStorage.getItem('hb-forgot-at')"

        signed_in_save(page, base)
        check("a signed-in reader's gated page is saved", PAGE in page.evaluate(SAVED))
        t = int(time.time())
        ctx.add_cookies([{"name": "vps_signed_out", "value": str(t), "domain": "127.0.0.1", "path": "/"}])
        page.goto(base + "/")
        page.wait_for_timeout(800)
        check("the home page has no controlling worker",
              not page.evaluate("Boolean(navigator.serviceWorker.controller)"))
        check("after sign-out and an uncontrolled load, no gated page is saved",
              not any(x.startswith("/staff/") for x in page.evaluate(SAVED)))
        check("the sign-out is remembered once the copies are gone", page.evaluate(forgot) == str(t))

        # A delete that fails leaves the mark unset, so the next load tries again.
        signed_in_save(page, base)
        page.evaluate("localStorage.removeItem('hb-forgot-at')")
        page.add_init_script(
            "if (localStorage.getItem('fail-delete')) {"
            " const real = caches.delete.bind(caches);"
            " caches.delete = name => name === 'hb-sections-pages' ? Promise.reject(new Error('refused')) : real(name); }")
        page.evaluate("localStorage.setItem('fail-delete', '1')")
        ctx.add_cookies([{"name": "vps_signed_out", "value": str(t + 10), "domain": "127.0.0.1", "path": "/"}])
        page.goto(base + "/")
        page.wait_for_timeout(800)
        check("a failed delete leaves the mark unset", page.evaluate(forgot) is None)
        page.evaluate("localStorage.removeItem('fail-delete')")
        page.goto(base + "/")
        page.wait_for_timeout(800)
        check("the next load tries again and remembers the sign-out", page.evaluate(forgot) == str(t + 10))
        check("the retry leaves no gated page saved",
              not any(x.startswith("/staff/") for x in page.evaluate(SAVED)))

        # A gated load still in flight when the reader signs out must not save
        # its page after the sign-out has cleared the store.
        signed_in_save(page, base)
        state["slow"] = True
        page.evaluate(f"location.href = {PAGE!r} + '?r=1'")
        time.sleep(0.5)
        ctx.add_cookies([{"name": "vps_signed_out", "value": str(t + 20), "domain": "127.0.0.1", "path": "/"}])
        other = ctx.new_page()
        other.goto(base + "/")
        other.wait_for_timeout(800)
        state["slow"] = False
        other.wait_for_timeout(4000)
        check("a load in flight at sign-out is not saved afterwards",
              not any(x.startswith("/staff/") for x in other.evaluate(SAVED)))
        other.close()

        # The folder stops needing sign-in: copies from when it did must go.
        ctx.clear_cookies()
        signed_in_save(page, base)
        check("before the change, the gated page is saved again", PAGE in page.evaluate(SAVED))
        state["root"] = public
        page.goto(base + "/")
        page.goto(base + PAGE)
        page.wait_for_timeout(1500)
        # The browser checks for a changed worker on its own schedule; ask now.
        page.evaluate("navigator.serviceWorker.getRegistration('/staff/').then(r => r.update())")
        for _ in range(16):
            if not any(x.startswith("/staff/") for x in page.evaluate(SAVED)):
                break
            page.wait_for_timeout(500)
        check("after the folder becomes public, no copy stays in the gated store",
              not any(x.startswith("/staff/") for x in page.evaluate(SAVED)))
        browser.close()
    server.shutdown()
    print(f"{sum(ok)}/{len(ok)} passed")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
