# A stand-in for Caddy and the gate: serves a built site, adds X-Reader on
# /staff/ pages, and can answer them with a redirect to sign-in.
#
# Switches, set with GET /__mode/<name>/<value>:
#   reader    the X-Reader value sent on /staff/ pages
#   redirect  true: answer /staff/ pages with a redirect to sign-in
#   offline   true: close every connection without an answer, so that a
#             fetch() made by the page or the worker fails as it does offline
#   noscript  true: answer the Handbook page script with 404, so that a test
#             sees what the worker does without the script's own clean-up
#   skew      seconds the server's clock (its Date header) runs behind the
#             device's, to stand in for a device clock that runs ahead
import email.utils, functools, http.server, socket, sys, time
MODE = {'reader': 'person', 'redirect': False, 'offline': False, 'noscript': False, 'skew': 0}
FLAGS = ('redirect', 'offline', 'noscript')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def date_time_string(self, timestamp=None):
        if timestamp is None:
            timestamp = time.time()
        return email.utils.formatdate(timestamp - MODE['skew'], usegmt=True)
    def do_GET(self):
        if self.path.startswith('/__mode/'):
            _, _, k, v = self.path.split('/', 3)
            MODE[k] = (v == 'true') if k in FLAGS else int(v) if k == 'skew' else v
            self.send_response(204); self.end_headers(); return
        if MODE['offline']:
            self.close_connection = True
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            return
        if MODE['noscript'] and self.path.startswith('/js/handbook'):
            self.send_error(404); return
        if self.path.startswith('/staff') and MODE['redirect']:
            self.send_response(302); self.send_header('Location', '/login-stand-in/'); self.end_headers(); return
        return super().do_GET()
    def finish(self):
        try:
            super().finish()
        except OSError:
            pass
    def end_headers(self):
        if self.path.startswith('/staff'):
            # As the gate does: no-cache, so every visit asks the gate again.
            self.send_header('Cache-Control', 'private, no-cache')
            if MODE['reader']:
                self.send_header('X-Reader', MODE['reader'])
        super().end_headers()
root = sys.argv[1]
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[2])), functools.partial(H, directory=root)).serve_forever()
