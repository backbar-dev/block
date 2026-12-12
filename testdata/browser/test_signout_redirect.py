# The worker's saved copy of a gated page and the gateway's sign-out mark.
#
# A saved copy made before the latest sign-out mark must never be shown in
# place of a sign-in redirect, nor offline, and is deleted. A copy made after
# the mark (another person's session, or a stale mark from an earlier session)
# is still shown when the sign-in lapses.
#
# Each case checks the document of the FIRST navigation to the gated page
# after the mark is set, read from the navigation's response, so that clean-up
# the page script does after the page is shown cannot make a case pass.
# Each case runs in a new browser context, which stands for a new device.
#
#     python3 testdata/browser/test_signout_redirect.py http://127.0.0.1:8799
#
# against server.py serving a site built with that base URL. Exits 1 if any
# check fails.
import re, sys, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
HOST = '127.0.0.1'
P = '/staff/after-hours-contacts/'   # person A's page
Q = '/staff/'                        # person B's page
LOGIN = '/login-stand-in/'
GAP = 1600                           # ms between a save and a mark, clear of second rounding
SAVED = "caches.open('hb-pages').then(c=>c.keys()).then(k=>k.map(r=>new URL(r.url).pathname))"

def mode(k, v):
    urllib.request.urlopen(f"{BASE}/__mode/{k}/{v}").read()

def reset():
    for k, v in (('redirect', 'false'), ('offline', 'false'), ('noscript', 'false'), ('skew', '0'), ('reader', 'person')):
        mode(k, v)

def title_of(path):
    html = urllib.request.urlopen(BASE + path).read().decode()
    return re.search(r'<title>(.*?)</title>', html, re.S).group(1)

reset()
TITLE = {P: title_of(P), Q: title_of(Q)}

results = []
def check(name, cond, detail=''):
    results.append(cond)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond or not detail else f'  [{detail}]'))

def now():
    return int(time.time())

def device(b, noscript=False):
    """A new browser context with the worker installed and in control."""
    reset()
    if noscript:
        mode('noscript', 'true')
    ctx = b.new_context(); pg = ctx.new_page()
    pg.goto(BASE + '/')
    if noscript:
        pg.evaluate("navigator.serviceWorker.register('/sw.js', {scope: '/'})")
    pg.evaluate("navigator.serviceWorker.ready.then(() => true)")
    pg.reload()
    pg.wait_for_function("!!navigator.serviceWorker.controller", timeout=10000)
    return ctx, pg

def saved(pg):
    return pg.evaluate(SAVED)

def until(pg, test, ms):
    """Poll test(saved paths) until true or ms pass. (wait_for_function does
    not await a promise, so it cannot be used for Cache Storage.)"""
    end = time.time() + ms / 1000
    while True:
        if test(saved(pg)):
            return True
        if time.time() > end:
            return False
        pg.wait_for_timeout(100)

def save(pg, path):
    """Open a gated page signed in and wait until the worker has saved it."""
    pg.goto(BASE + path)
    if not until(pg, lambda s: path in s, 5000):
        raise RuntimeError(f'the worker did not save {path}')

def mark(ctx, *marks):
    """Set sign-out marks: (name, value) or (name, value, path)."""
    ctx.add_cookies([{'name': m[0], 'value': str(m[1]), 'domain': HOST,
                      'path': m[2] if len(m) > 2 else '/', 'secure': m[0].startswith('__Secure-')}
                     for m in marks])

def first_view(pg, path):
    """The document the browser was given for this navigation, before any
    page script ran: (final path, status, body)."""
    r = pg.goto(BASE + path)
    try:
        body = r.text()
    except Exception as e:
        body = f'<unreadable: {e}>'
    return re.sub(r'^https?://[^/]+', '', r.url), r.status, body

def is_copy(path, body):
    return 'data-saved-at=' in body or TITLE[path] in body

def gone(pg, path, ms=3000):
    """The saved copy of path is deleted within ms."""
    return until(pg, lambda s: path not in s, ms)

def expect_redirect(label, pg, path):
    at, status, body = first_view(pg, path)
    check(f'{label}: the saved copy is not shown', not is_copy(path, body), f'{status} {at}')
    check(f'{label}: the sign-in redirect passes through', at == LOGIN, at)
    check(f'{label}: the saved copy is deleted', gone(pg, path))

def expect_copy(label, pg, path):
    at, status, body = first_view(pg, path)
    check(f'{label}: the saved copy is shown', at == path and is_copy(path, body), f'{status} {at}')

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')

    # Cases (a), (b), (f) and (g1) withhold the page script, so that the
    # deletion checks see the worker's own clean-up: a saved copy wrongly
    # shown would otherwise run the script, which deletes it afterwards.
    # (a) Sign-out, then the same address online with the sign-in lapsed.
    ctx, pg = device(b, noscript=True)
    save(pg, P); pg.wait_for_timeout(GAP)
    mark(ctx, ('vps_signed_out', now()))
    mode('redirect', 'true')
    expect_redirect('(a) signed out, online', pg, P)
    ctx.close()

    # (b) Sign-out, then the same address offline, with no site page between.
    ctx, pg = device(b, noscript=True)
    save(pg, P); pg.wait_for_timeout(GAP)
    mark(ctx, ('vps_signed_out', now()))
    mode('offline', 'true')
    at, status, body = first_view(pg, P)
    check('(b) signed out, offline: the saved copy is not shown', not is_copy(P, body), f'{status} {at}')
    check('(b) signed out, offline: the not-saved page is shown', 'Needs a connection' in body, f'{status}')
    check('(b) signed out, offline: the saved copy is deleted', gone(pg, P))
    ctx.close()

    # (c) A lapsed sign-in with no mark: the saved copy is shown, online and offline.
    ctx, pg = device(b)
    save(pg, P); pg.wait_for_timeout(GAP)
    mode('redirect', 'true')
    expect_copy('(c) lapsed, no mark, online', pg, P)
    mode('redirect', 'false'); mode('offline', 'true')
    expect_copy('(c) lapsed, no mark, offline', pg, P)
    ctx.close()

    # (d) Another account on the same device. A saves P and signs out at T;
    # B signs in, saves Q after T, and B's session lapses with no new mark.
    # d1 keeps the page script, as a real device would: B's copy must survive.
    ctx, pg = device(b)
    save(pg, P); pg.wait_for_timeout(GAP)
    mark(ctx, ('vps_signed_out', now()))
    # The worker counts a copy fetched in the same second as the mark as made
    # before it (Date header, whole seconds), so B's copy waits a clear gap.
    pg.wait_for_timeout(GAP)
    pg.goto(BASE + Q); pg.wait_for_timeout(800)   # B's first page: the script acts on the mark
    pg.goto(BASE + '/'); pg.wait_for_timeout(500)
    save(pg, Q); pg.wait_for_timeout(GAP)
    mode('redirect', 'true')
    expect_copy("(d1) B's lapsed session, page script on: B's copy", pg, Q)
    at, status, body = first_view(pg, P)
    check("(d1) B's lapsed session, page script on: A's copy is not shown", not is_copy(P, body), f'{status} {at}')
    ctx.close()
    # d2 withholds the page script, so the worker alone must keep A's copy back.
    ctx, pg = device(b, noscript=True)
    save(pg, P); pg.wait_for_timeout(GAP)
    mark(ctx, ('vps_signed_out', now()))
    # The worker counts a copy fetched in the same second as the mark as made
    # before it (Date header, whole seconds), so B's copy waits a clear gap.
    pg.wait_for_timeout(GAP)
    save(pg, Q); pg.wait_for_timeout(GAP)
    mode('redirect', 'true')
    expect_copy("(d2) B's lapsed session, worker alone: B's copy", pg, Q)
    expect_redirect("(d2) B's lapsed session, worker alone: A's page", pg, P)
    ctx.close()

    # (e) A stale mark, older than the copy, does not hold the copy back.
    ctx, pg = device(b)
    mark(ctx, ('vps_signed_out', now()))
    pg.wait_for_timeout(GAP)
    pg.goto(BASE + '/'); pg.wait_for_timeout(500)
    save(pg, P); pg.wait_for_timeout(GAP)
    mode('redirect', 'true')
    expect_copy('(e) stale mark, online', pg, P)
    mode('redirect', 'false'); mode('offline', 'true')
    expect_copy('(e) stale mark, offline', pg, P)
    ctx.close()

    # (f) The mark's other name, and the latest of several copies.
    def f_case(label, marks_after_save):
        ctx, pg = device(b, noscript=True)
        save(pg, P); pg.wait_for_timeout(GAP)
        mark(ctx, *marks_after_save(now()))
        mode('redirect', 'true')
        expect_redirect(label, pg, P)
        ctx.close()
    f_case('(f1) __Secure- name only', lambda t: [('__Secure-vps_signed_out', t)])
    # A sibling plants an older copy with a longer Path, listed first on /staff/ pages.
    f_case('(f2) planted older copy at /staff/, latest at /',
           lambda t: [('vps_signed_out', t - 100, '/staff/'), ('vps_signed_out', t)])
    f_case('(f3) planted older copy at /staff/, latest under __Secure-',
           lambda t: [('vps_signed_out', t - 100, '/staff/'), ('__Secure-vps_signed_out', t)])
    f_case('(f4) both names, __Secure- later',
           lambda t: [('vps_signed_out', t - 100), ('__Secure-vps_signed_out', t)])
    f_case('(f5) both names, plain name later',
           lambda t: [('vps_signed_out', t), ('__Secure-vps_signed_out', t - 100)])

    # (g) The device clock runs ahead of the server's. The browser clock
    # cannot be moved, so the server's runs behind instead (its Date header
    # and the mark both 600 s behind the device). The copy was saved before
    # the sign-out in real time, so it must not be shown; a worker comparing
    # the mark with its own Date.now() would show it.
    SKEW = 600
    ctx, pg = device(b, noscript=True)
    mode('skew', SKEW)
    save(pg, P); pg.wait_for_timeout(GAP)
    mark(ctx, ('vps_signed_out', now() - SKEW))
    mode('redirect', 'true')
    expect_redirect('(g1) device clock ahead, signed out', pg, P)
    ctx.close()
    # ... and with the same skew, a mark from before the save still lets the copy through.
    ctx, pg = device(b)
    mode('skew', SKEW)
    mark(ctx, ('vps_signed_out', now() - SKEW))
    pg.wait_for_timeout(GAP)
    pg.goto(BASE + '/'); pg.wait_for_timeout(500)
    save(pg, P); pg.wait_for_timeout(GAP)
    mode('redirect', 'true')
    expect_copy('(g2) device clock ahead, stale mark', pg, P)
    ctx.close()

    reset()
    b.close()
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
