{{- /* The Handbook service worker. It keeps a copy of the pages a
  device opens, so that they still open without a connection, following
  site.yaml's offline settings through data/site.json. It handles requests
  to this site only.

  A page that needs sign-in is saved only when the server says who it
  answered, in the X-Reader header: a person who signed in, or the organisation's
  network. It is never saved for an Emergency access card, and never when
  the header is missing. A saved copy of such a page is shown when the
  device is offline, or when the server asks the reader to sign in, for
  offline_days after it was saved, unless the gateway's sign-out mark is
  later than the copy: then the copies made before the mark are deleted
  and the copy is not shown. */ -}}
{{- $d := hugo.Data.site -}}
{{- $sections := dict -}}
{{- range $d.sections }}{{ $sections = merge $sections (dict .path (dict "access" .access "offline" .offline)) }}{{ end -}}
'use strict';
const BUILD = {{ now.Unix }};
const SITE = {{ dict "access" $d.access "offline" $d.offline "days" $d.offline_days "sections" $sections | jsonify | safeJS }};
const SCOPE = new URL(self.registration.scope).pathname;
const PAGES = SCOPE === '/' ? 'hb-pages' : 'hb-sections-pages';
const ASSETS = SCOPE === '/' ? 'hb-assets' : 'hb-sections-assets';
// Keep public articles in their own folder so retirement can drop the
// whole store even while a previous tab finishes a slow download.
const PUBLIC_FOLDER = SCOPE !== '/' && accessOf(SCOPE) === 'public';
const ARTICLES = PUBLIC_FOLDER ? 'hb-public' + SCOPE : PAGES;
const DAY = 24 * 60 * 60 * 1000;
// Files every page loads, saved so that a saved page still shows properly.
const ASSET_RE = /^\/(?:css|js|brands|images)\/|^\/[a-z]{2}\.search\.min\.|^\/favicon|^\/apple-touch-icon/;

function sectionOf(path) {
  const first = path.split('/').filter(Boolean)[0] || '';
  return SITE.sections[first] || null;
}
function accessOf(path) {
  const s = sectionOf(path);
  return s ? s.access : SITE.access;
}
function savable(path) {
  const s = sectionOf(path);
  return SITE.offline && (!s || s.offline !== false);
}

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    if (!SITE.offline) {
      await caches.delete(PAGES);
      await caches.delete(ASSETS);
    }
    // A folder that has become public no longer belongs in the shared gated
    // store, so copies made while it needed sign-in are removed.
    if (SITE.offline && SCOPE !== '/') {
      const gated = await caches.open(PAGES);
      for (const req of await gated.keys()) {
        if (accessOf(new URL(req.url).pathname) === 'public') await gated.delete(req);
      }
    }
    await self.clients.claim();
    // A direct link can be the very first visit. Save that public page
    // without refreshing the tab or disturbing an edit in another window.
    if (SCOPE !== '/' && SITE.offline) {
      for (const client of await self.clients.matchAll({ type: 'window' })) {
        const url = new URL(client.url);
        if (!url.pathname.startsWith(SCOPE) || accessOf(url.pathname) !== 'public' || !savable(url.pathname)) continue;
        const request = new Request(url.origin + url.pathname, { redirect: 'error', cache: 'reload' });
        try {
          const response = await fetch(request);
          if (response.ok && response.headers.get('Content-Type')?.includes('text/html')) await save(request, response, '');
        } catch (e) { /* Keep the last complete copy if the connection dropped. */ }
      }
    }
  })());
});

// Mark a page for the Handbook script: data-reader says who the server
// answered, data-saved-at when a saved copy was made.
async function marked(response, attrs) {
  const text = await response.text();
  const extra = Object.entries(attrs).map(([k, v]) => ` data-${k}="${String(v).replace(/[^a-z0-9]/gi, '')}"`).join('');
  const headers = new Headers(response.headers);
  headers.delete('Content-Length');
  return new Response(text.replace(/<html\b/i, '<html' + extra), { status: response.status, statusText: response.statusText, headers });
}

async function forgetGated() {
  const cache = await caches.open(PAGES);
  for (const req of await cache.keys()) {
    if (accessOf(new URL(req.url).pathname) !== 'public') await cache.delete(req);
  }
}

// The gateway's sign-out mark: the latest time, in Unix seconds, of every
// copy under either name that the browser holds for the site's root, where
// the gateway sets it (a sibling site could plant an older copy beside the
// gateway's). 0 when there is none, and null when this browser does not let
// a service worker read cookies.
async function signedOutAt() {
  if (!self.cookieStore) return null;
  try {
    let latest = 0;
    for (const name of ['vps_signed_out', '__Secure-vps_signed_out']) {
      for (const c of await self.cookieStore.getAll(name)) {
        latest = Math.max(latest, /^\d+$/.test(c.value) ? Number(c.value) : 0);
      }
    }
    return latest;
  } catch (e) {
    return null;
  }
}

// When a saved copy was fetched, in Unix seconds on the server's clock (its
// Date header), so that it compares with the mark whatever the device's
// clock says.
function fetchedAt(response) {
  const date = Date.parse(response.headers.get('Date') || '');
  return Math.floor((date || Number(response.headers.get('X-Saved-At')) || 0) / 1000);
}

async function forgetGatedBefore(seconds) {
  const cache = await caches.open(PAGES);
  for (const req of await cache.keys()) {
    if (accessOf(new URL(req.url).pathname) === 'public') continue;
    const hit = await cache.match(req);
    if (!hit || fetchedAt(hit) <= seconds) await cache.delete(req);
  }
}

// A saved copy of the page, or null. A copy of a page that needs sign-in is
// never shown when someone has signed out on this browser since it was
// saved. Online, where the copy would stand in for the sign-in page, it is
// shown only when the mark can be read.
async function savedCopy(request, gated, online) {
  const cache = await caches.open(ARTICLES);
  const hit = await cache.match(request, { ignoreSearch: true });
  if (!hit) return null;
  const at = Number(hit.headers.get('X-Saved-At')) || 0;
  if (gated && Date.now() - at > SITE.days * DAY) {
    await cache.delete(request, { ignoreSearch: true });
    return null;
  }
  if (gated) {
    const out = await signedOutAt();
    if (out === null && online) return null;
    if (out && fetchedAt(hit) <= out) {
      await forgetGatedBefore(out);
      return null;
    }
  }
  return marked(hit, { 'saved-at': at });
}

// A fallback page can arrive with status 200 at an asset URL. Never let
// that reply replace the stylesheet or script of a working edition.
function usableAsset(path, response) {
  if (!response.ok || response.redirected || response.type !== 'basic') return false;
  const mime = (response.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
  if (path.endsWith('.css')) return mime === 'text/css';
  if (path.endsWith('.js')) return mime === 'text/javascript' || mime === 'application/javascript';
  return mime !== 'text/html';
}

// Sign-out as the device's own clock saw it, in milliseconds. The page script
// writes it into this store before it deletes anything, because a service
// worker cannot read localStorage. Both sides use the device's clock, so
// the server's clock and its one-second Date header do not matter. 0 when
// there is none.
const SIGNOUT_STORE = 'hb-signout';
const SIGNOUT_KEY = '/hb-signed-out';
async function deviceSignedOutAt() {
  try {
    const hit = await caches.match(self.location.origin + SIGNOUT_KEY, { cacheName: SIGNOUT_STORE });
    return hit ? Number(await hit.text()) || 0 : 0;
  } catch (e) {
    return 0;
  }
}

// start is when the request was sent. A page of a gated folder whose request
// began no later than a sign-out is never kept.
async function save(request, response, reader, start) {
  const headers = new Headers(response.headers);
  headers.set('X-Saved-At', String(Date.now()));
  if (reader) headers.set('X-Reader', reader);
  const [cache, body] = await Promise.all([caches.open(ARTICLES), response.clone().arrayBuffer()]);
  const illustrations = new Map();
  if (SCOPE !== '/') {
    // The page may come from a newer edition than the worker. Honour
    // a folder opt-out before an in-flight save can undo its cleanup.
    const html = new TextDecoder().decode(body);
    if (!/<html\b[^>]*\bdata-offline="true"/i.test(html)) return;
    if (PUBLIC_FOLDER) await savePageAssets(html, request.url, illustrations);
  }
  const url = request.url.split('#')[0].split('?')[0];
  const commit = async () => {
    if (PUBLIC_FOLDER) {
      if (!await caches.has(ARTICLES)) return;
      const newer = await cache.match(url);
      if (newer && Number(newer.headers.get('X-Saved-At')) > Number(headers.get('X-Saved-At'))) return;
      for (const [src, image] of illustrations) await cache.put(src, image);
    }
    const gated = !PUBLIC_FOLDER && accessOf(new URL(url).pathname) !== 'public';
    if (gated && start && await deviceSignedOutAt() >= start) return;
    await cache.put(url, new Response(body, { status: 200, headers }));
    // A sign-out may have landed between the check and the write.
    if (gated && start && await deviceSignedOutAt() >= start) await cache.delete(url);
  };
  // Serialize just the comparison and replacement, never the downloads.
  if (PUBLIC_FOLDER && navigator.locks) return navigator.locks.request('hb:' + url, commit);
  return commit();
}

// A Markdown image usually lives beside its article. Keep those files
// in the folder's store, so opting out also retires the illustrations.
function folderImage(url) {
  return PUBLIC_FOLDER && url.origin === self.location.origin && url.pathname.startsWith(SCOPE) &&
    /\.(?:avif|gif|jpe?g|png|svg|webp)$/i.test(url.pathname);
}

async function savePageAssets(html, article, illustrations) {
  // A new edition can point at new CSS and scripts. Keep the previous
  // readable article until all the new files are available.
  const files = new Set();
  for (const tag of html.matchAll(/<(?:link|script|img)\b[^>]*>/gi)) {
    const path = tag[0].match(/\b(?:href|src)="(\/(?:(?:css|js)\/[^"]+\.(?:css|js)|brands\/[^"]+\.(?:svg|png|webp|jpe?g|css)))"/i);
    if (path) files.add(path[1]);
    const src = tag[0].match(/^<img\b[^>]*\ssrc="([^"]+)"/i);
    if (!src) continue;
    let url;
    try { url = new URL(src[1].replace(/&amp;/g, '&'), article); } catch { continue; }
    if (folderImage(url)) files.add(url.pathname + url.search);
  }
  const cache = await caches.open(ASSETS);
  await Promise.all(Array.from(files, async path => {
    const illustration = folderImage(new URL(path, article));
    if (!illustration && HASHED_RE.test(path) && await cache.match(path)) return;
    const res = await fetch(path, { redirect: 'error', cache: illustration ? 'reload' : 'default' });
    if (!usableAsset(path, res)) throw new Error(path);
    if (illustration) {
      if (!res.headers.get('Content-Type')?.startsWith('image/')) throw new Error(path);
      // Finish all downloads before replacing any illustration. An
      // interrupted body can still have a successful status and headers.
      await res.clone().arrayBuffer();
      illustrations.set(path, res);
    } else {
      await cache.put(path, res);
    }
  }));
}

// The page needs a connection and has not been saved on this device.
function notSaved() {
  return new Response(
    '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' +
    '<title>Needs a connection</title><body><main><h1>Needs a connection</h1>' +
    '<p>This page has not been saved on this device, so it needs a connection.</p><p><a href="/">Home</a></p></main></body></html>',
    { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } });
}

async function page(event) {
  const request = event.request;
  const path = new URL(request.url).pathname;
  const gated = accessOf(path) !== 'public';
  const start = Date.now();
  let response;
  try {
    // Go to the origin for the current public edition. Two builds can
    // share a file size and modification time. Cache Storage owns fallback.
    response = SCOPE !== '/' && !gated ? await fetch(request, { cache: 'reload' }) : await fetch(request);
  } catch (e) {
    return (await savedCopy(request, gated, false)) || notSaved();
  }
  // The gate answers a reader who is not signed in with a redirect to the
  // sign-in page; show the saved copy instead while it is recent enough,
  // and unless someone has signed out since it was saved.
  if (response.type === 'opaqueredirect' || (response.status >= 300 && response.status < 400)) {
    if (gated) {
      const copy = await savedCopy(request, true, true);
      if (copy) return copy;
    }
    return response;
  }
  if (!response.ok || !(response.headers.get('Content-Type') || '').includes('text/html')) return response;

  // Only the three values the gate sends count. Anything else, such as an
  // older gateway's unfilled placeholder, is treated as no header at all.
  const sent = gated ? (response.headers.get('X-Reader') || '') : '';
  const reader = /^(person|network|card)$/.test(sent) ? sent : '';
  if (reader === 'network' || reader === 'card') {
    // Someone other than a signed-in person is using this device: drop the
    // saved copies of pages that need sign-in.
    event.waitUntil(forgetGated());
  }
  if (savable(path) && (!gated || reader === 'person' || reader === 'network')) {
    event.waitUntil(save(request, response, reader, start).catch(() => { /* Keep the last complete copy. */ }));
  }
  return reader ? marked(response, { reader }) : response;
}

// A file with a content hash in its name never changes, so the saved copy
// is used first; any other file is fetched first and the saved copy is the
// fallback. A file the gate answered with the sign-in page is not saved.
const HASHED_RE = /\.[0-9a-f]{8,}\.[a-z0-9]+$|_hu_[0-9a-f]{12,16}/;
async function asset(event) {
  const cache = await caches.open(ASSETS);
  const path = new URL(event.request.url).pathname;
  const hashed = HASHED_RE.test(path);
  if (hashed) {
    const hit = await cache.match(event.request);
    if (hit) return hit;
  }
  try {
    const response = await fetch(event.request);
    if (usableAsset(path, response)) {
      event.waitUntil(cache.put(event.request, response.clone()));
    }
    return response;
  } catch (e) {
    const hit = await cache.match(event.request);
    if (hit) return hit;
    throw e;
  }
}

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (SCOPE === '/' && url.pathname.startsWith('/admin')) return;
  if (SITE.offline && folderImage(url)) {
    // Only the page save writes these. An old tab cannot recreate a
    // retired folder by fetching a lazy image.
    event.respondWith(fetch(request, { cache: 'reload' }).catch(() =>
      caches.match(request, { cacheName: ARTICLES })));
  } else if (request.mode === 'navigate') {
    if (!url.pathname.startsWith(SCOPE)) return;
    event.respondWith(page(event));
  } else if (SITE.offline && ASSET_RE.test(url.pathname)) {
    event.respondWith(asset(event));
  }
});

self.addEventListener('message', (event) => {
  if (event.origin && event.origin !== self.location.origin) return;
  if (event.data && event.data.type === 'forget-gated') event.waitUntil(forgetGated());
});
// Build {{ now.Format "2006-01-02T15:04:05Z07:00" }}; a new build replaces this worker.
