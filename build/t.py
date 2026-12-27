"""t.py - Helper to drive the game in headless Chrome through a tiny local server."""
import threading, http.server, functools, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve(port=8123):
    h = functools.partial(Q, directory=ROOT); s = http.server.ThreadingHTTPServer(('127.0.0.1', port), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
class Run:
    def __init__(s, w=1280, h=720, port=8123, quiet=False):
        s.srv = serve(port); s.p = sync_playwright().start(); s.b = s.p.chromium.launch(executable_path=os.environ.get('CHROME'), args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']); s.pg = s.b.new_page(viewport={'width': w, 'height': h}); s.err = []
        s.pg.on('console', lambda m: None if quiet or 'GPU stall' in m.text else print('LOG', m.text[:300])); s.pg.on('pageerror', lambda e: (s.err.append(str(e)), print('ERR', str(e)[:600])))
        s.pg.on('response', lambda q: print('404', q.url) if q.status == 404 and 'favicon' not in q.url else None)
        s.pg.goto(f'http://127.0.0.1:{port}/index.html'); s.pg.wait_for_timeout(1500)
    def js(s, c): return s.pg.evaluate(c)
    def shot(s, n): s.pg.screenshot(path=f'{ROOT}/shots/{n}.jpg', type='jpeg', quality=85)
    def close(s): s.b.close(); s.p.stop(); s.srv.shutdown()
