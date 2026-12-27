"""pluma.py - A small pen-and-ink drawing kit: closed shapes, tapered pen strokes, screentone and hatching on a 2x page."""
import numpy as np, cv2, math, cairocffi as cairo
PAPER, INK, RED = (236, 229, 214), (13, 11, 14), (200, 23, 30)
def spline(pts, closed=False, n=14):
    """Catmull-Rom through the points; a point with a third value 1 is a sharp corner."""
    P = [tuple(p) + (0,) * (3 - len(p)) for p in pts]; m = len(P); out = []
    if closed: P = P + [P[0]]
    runs = []; cur = [P[0]]
    for q in P[1:]:
        cur.append(q)
        if q[2]: runs.append(cur); cur = [q]
    if len(cur) > 1: runs.append(cur)
    if closed and not P[0][2]:                                         # no corner at the start: join last run with the first one
        if len(runs) > 1: runs[0] = runs[-1][:-1] + runs[0]; runs.pop()
        else:
            q = [np.array(p[:2], float) for p in P[:-1]]; k = len(q)
            for i in range(k): out += seg(q[i - 1], q[i], q[(i + 1) % k], q[(i + 2) % k], n)
            return np.array(out)
    for r in runs:
        q = [np.array(p[:2], float) for p in r]; q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
        for i in range(1, len(q) - 2): out += seg(q[i - 1], q[i], q[i + 1], q[i + 2], n)
    out.append(np.array(runs[-1][-1][:2], float)); return np.array(out)
def seg(a, b, c, d, n):
    # centripetal version: never loops on uneven spacing
    t0 = 0; t1 = t0 + max(1e-3, np.linalg.norm(b - a)) ** .5; t2 = t1 + max(1e-3, np.linalg.norm(c - b)) ** .5; t3 = t2 + max(1e-3, np.linalg.norm(d - c)) ** .5; o = []
    for t in np.linspace(t1, t2, n, endpoint=False):
        A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; o.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return o
class Page:
    def __init__(s, W, H, S=2, xf=None):
        s.W, s.H, s.S = W, H, S; s.w, s.h = W * S, H * S; s.img = np.zeros((s.h, s.w, 3), np.uint8); s.a = np.zeros((s.h, s.w), np.uint8); s.M = xf if xf is not None else np.eye(3); s.d = np.zeros((s.h, s.w), np.uint8); s.z = 128
        s.gy, s.gx = np.mgrid[0:s.h, 0:s.w].astype(np.float32); r = np.random.RandomState(4); k = 90; q = r.rand(s.h // k + 3, s.w // k + 3).astype(np.float32); s.wob = (cv2.resize(q, (s.w, s.h), interpolation=cv2.INTER_CUBIC) - .5) * 9; s.clip_ = None
    def T(s, p): p = np.asarray(p, float); return (np.c_[p, np.ones(len(p))] @ s.M.T)[:, :2]
    def scale(s): return math.sqrt(abs(np.linalg.det(s.M[:2, :2])))
    def mask(s, polys, raw=False):
        sf = cairo.ImageSurface(cairo.FORMAT_A8, s.w, s.h); c = cairo.Context(sf); c.scale(s.S, s.S); c.set_antialias(cairo.ANTIALIAS_BEST); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        for p in polys:
            p = s.T(p) if not raw else p; c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
        c.fill(); sf.flush(); m = np.frombuffer(sf.get_data(), np.uint8).reshape(s.h, sf.get_stride())[:, :s.w].copy()
        return m if s.clip_ is None else cv2.multiply(m, s.clip_, scale=1 / 255.)
    def shape(s, pts, closed=True): return spline(pts, closed)
    def put(s, m, col, k=1.0, solid=True):
        """Paint a colour through a mask; solid shapes also build the figure's alpha and depth."""
        y, x = np.where(m > 0)
        if not len(y): return
        q = (slice(y.min(), y.max() + 1), slice(x.min(), x.max() + 1)); f = m[q].astype(np.float32)[..., None] / 255. * k; s.img[q] = (s.img[q] * (1 - f) + np.array(col, np.float32) * f + .5).astype(np.uint8)
        if solid: s.a[q] = np.maximum(s.a[q], m[q]); d = s.d[q]; d[m[q] > 127] = s.z
    def fill(s, pts, col=PAPER, spl=True): m = s.mask([spline(pts, True) if spl else np.array([p[:2] for p in pts], float)]); s.put(m, col); return m
    def stroke_poly(s, pts, w, spl=True):
        """Outline of a tapered pen stroke. w = list of widths spread along the line."""
        C = spline(pts) if spl else np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; t /= max(t[-1], 1e-6); ww = np.interp(t, np.linspace(0, 1, len(w)), w) / 2; d = np.gradient(C, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]
        return np.r_[C + n * ww[:, None], (C - n * ww[:, None])[::-1]]
    def pen(s, pts, w=(.4, 2.2, .4), col=INK, spl=True, solid=True): m = s.mask([s.stroke_poly(pts, w, spl)]); s.put(m, col, solid=solid); return m
    def pens(s, L, w=(.4, 1.6, .3), col=INK, solid=False): s.put(s.mask([s.stroke_poly(p, w) for p in L]), col, solid=solid)
    def dots(s, m, dens, col=INK, gap=5.0, ang=.7854):
        """Screentone through a mask. dens: number or full-page field 0..1"""
        c, q = math.cos(ang), math.sin(ang); u, v = (s.gx * c + s.gy * q) / gap, (s.gy * c - s.gx * q) / gap; rr = np.hypot(u % 1 - .5, v % 1 - .5); rad = np.sqrt(np.maximum(dens, 0) / math.pi); t = np.clip((rad - rr + .09) / .18, 0, 1) * (np.asarray(dens) > .02); s.put((m * t).astype(np.uint8), col, .94, False)
    def hatch(s, m, cov, ang=-.72, gap=5.8, col=INK):
        """Hatching whose line weight follows cov (0..1+): 1 is solid black."""
        u = (s.gx * math.sin(ang) + s.gy * math.cos(ang) + s.wob) / gap; l = np.abs(u % 1 - .5) * 2; t = np.clip((cov * 1.14 - .14 - l + .16) / .32, 0, 1) * (np.asarray(cov) > .03); s.put((m * t).astype(np.uint8), col, 1, False)
    def grad(s, a, b):
        """0 at point a, 1 at point b, on the whole page."""
        a, b = s.T([a, b]) * s.S; d = b - a; return ((s.gx - a[0]) * d[0] + (s.gy - a[1]) * d[1]) / (d @ d)
    def soft(s, m, r): return cv2.GaussianBlur(m, (0, 0), r * s.S).astype(np.float32) / 255.
    def out(s): return cv2.resize(s.img, (s.W, s.H), interpolation=cv2.INTER_AREA), cv2.resize(s.a, (s.W, s.H), interpolation=cv2.INTER_AREA), cv2.resize(s.d, (s.W, s.H), interpolation=cv2.INTER_AREA)
class InkPage(Page):
    """Same drawing calls, but shapes become relief (colour, height, light) and go through the cast's own inker; only the pen lines stay as drawn."""
    def __init__(s, *a, **k):
        super().__init__(*a, **k); n = (s.h, s.w); s.alb = np.zeros(n, np.float32); s.idm = np.zeros(n, np.float32); s.hgt = np.zeros(n, np.float32); s.occ = np.ones(n, np.float32); s.redm = np.zeros(n, np.uint8); s.lin = np.zeros(n, np.uint8); s.wht = np.zeros(n, np.uint8); s.cid = 0; s.R = 60; s.amp = 1.0; s.flat = False; s.penmode = False
    def layer(s, m, alb, red=False, R=None):
        ys, xs = np.where(m > 127)
        if not len(ys): return
        q = (slice(max(0, ys.min() - 2), ys.max() + 3), slice(max(0, xs.min() - 2), xs.max() + 3)); b = (m[q] > 127); R = (R or s.R) * s.S; d = np.minimum(cv2.distanceTransform(np.pad(b.astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1], R) / R; h = np.sqrt(np.maximum(0, 1 - (1 - d) ** 2)) * R; h = cv2.GaussianBlur(h, (0, 0), max(1.2, R * .10)); s.cid += 1
        s.alb[q][b] = alb; s.idm[q][b] = s.cid; s.hgt[q][b] = h[b] * s.amp; s.occ[q][b] = 1; s.redm[q][b] = 255 if red else 0; s.lin[q][b] = 0; s.wht[q][b] = 0; s.a[q] = np.maximum(s.a[q], m[q]); s.d[q][b] = s.z
    def put(s, m, col, k=1.0, solid=True):
        if not solid or s.flat:                                           # pen work on top
            L = s.lin if sum(col) < 330 else s.wht; o = s.wht if L is s.lin else s.lin; mm = (m * k).astype(np.uint8); np.maximum(L, mm, L); o[:] = np.minimum(o, 255 - mm)
            if solid: s.a[:] = np.maximum(s.a, m); s.d[m > 127] = s.z
            return
        red = col[0] > 150 and col[1] < 90; lum = sum(col) / 3 / 226.; s.layer(m, .62 if red else .92 if lum > .85 else .015 if lum < .1 else .5 * lum, red)
    def pen(s, pts, w=(.4, 2.2, .4), col=INK, spl=True, solid=True): m = s.mask([s.stroke_poly(pts, w, spl)]); f = s.flat; s.flat = True; s.put(m, col, solid=solid); s.flat = f; return m
    def dots(s, m, dens, col=INK, gap=5.0, ang=.7854):
        if s.penmode:
            f = s.flat; s.flat = True; super().dots(m, dens, col, gap, ang); s.flat = f; return
        b = m > 127; A = np.clip(.72 - np.asarray(dens, np.float32) / 1.05, .13, .92); s.alb[b] = (np.broadcast_to(A, s.alb.shape))[b]
    def hatch(s, m, cov, ang=-.72, gap=5.8, col=INK): s.occ *= 1 - (m / 255.) * np.clip(np.broadcast_to(np.asarray(cov, np.float32), s.occ.shape), 0, 1) * .93
    def passes(s, L=(-.50, .34, .80), amb=.10, key=1.15, rim=.30):
        h = cv2.GaussianBlur(s.hgt, (0, 0), 1.0); gx, gy = cv2.Sobel(h, -1, 1, 0, ksize=3) / 8, cv2.Sobel(h, -1, 0, 1, ksize=3) / 8; edge = cv2.dilate((np.abs(cv2.Laplacian(s.idm, cv2.CV_32F)) > .4).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); l = np.array(L) / np.linalg.norm(L); nl = n @ l; r = np.array((.80, .35, .30)); r = n @ (r / np.linalg.norm(r)); sh = amb * .5 + key * np.clip((nl - .02) / .72, 0, 1.25) ** 1.35 * s.occ + rim * np.clip((r - .74) / .26, 0, 1) ** 1.5
        return n, sh, edge
def inked(p, opt=None, lines=1.0, **kw):
    """Run the relief through inker.ink and lay the pen lines over it."""
    import inker
    n, sh, edge = p.passes(**kw); W, H = p.W, p.H; ds = lambda x: cv2.resize(x.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); nn = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_NEAREST); a = p.a.astype(np.float32) / 255.
    alb = nn(p.alb); red = nn(p.redm) > 0; A3 = np.dstack([alb] * 3); A3[red] = (.62, .015, .02); s2 = ds(sh); idm = nn(p.idm); n2 = np.dstack([ds(n[..., 0]), -ds(n[..., 2]), ds(n[..., 1])]); z = 3 - ds(p.hgt) / 900. + 0 * s2; bg = ds(a) < .5; z[bg] = 1000
    L = A3.mean(2); L[red] = .62; P = dict(rgb=np.dstack([s2 * np.where(red, .62, alb)] * 3).astype(np.float32), a=ds(a), z=z.astype(np.float32), id=np.zeros_like(idm), n=n2.astype(np.float32) * 0 + np.array([0, -1, 0], np.float32) if False else n2.astype(np.float32), alb=A3.astype(np.float32))
    img, al, d = inker.ink(P, {**inker.FACE, 'line': .55, **(opt or {})})
    wx, wy = [cv2.GaussianBlur(inker.noise(p.h, p.w, 30, q), (0, 0), 3) * 2.6 for q in (1, 2)]; G = lambda M: cv2.resize(cv2.remap(M, p.gx + wx, p.gy + wy, cv2.INTER_LINEAR), (W, H), interpolation=cv2.INTER_AREA)[..., None] / 255.
    k, w = G(p.lin) * lines, G(p.wht); img = img * (1 - w) + np.array((246, 241, 230.)) * w; img = img * (1 - k) + np.array(INK, float) * k; al = cv2.resize(p.a, (W, H), interpolation=cv2.INTER_AREA); return np.clip(img, 0, 255).astype(np.uint8), al
