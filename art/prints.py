# prints.py - From hand relief to four blood prints with drips (sheet: 4 cells side by side)
from paths import *
import numpy as np, cv2, sys
rng = np.random.default_rng(7); S = 3
def ns(h, w, sc, seed=0):
    r = np.random.default_rng(seed); a = r.random((max(2, int(h / sc)) + 2, max(2, int(w / sc)) + 2)).astype(np.float32); return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
def contact():
    H = np.load('/tmp/hand1.npy'); m = ~np.isnan(H); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((45, 45))) if False else m.astype(np.uint8); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = max(c, key=cv2.contourArea); m = np.zeros_like(m); cv2.drawContours(m, [q], -1, 1, -1); m[352:] = 0
    n = 420 * S; m = (cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC), (0, 0), 3) > .5).astype(np.uint8); d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / S
    k = np.clip((d - 1.2) / 3.0, 0, 1).astype(np.float32); Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / S
    fin = [((147, 128), (170, 226)), ((207, 108), (207, 222)), ((258, 122), (243, 222)), ((287, 172), (264, 238)), ((92, 236), (138, 300))]; av = np.zeros_like(k)
    for i, (a, b) in enumerate(fin):
        a, b = np.array(a, np.float32), np.array(b, np.float32); L = np.linalg.norm(b - a); u = (b - a) / L; t = ((X - a[0]) * u[0] + (Y - a[1]) * u[1]) / L; o = np.abs((X - a[0]) * -u[1] + (Y - a[1]) * u[0])
        for f, w in ((.34, .035), (.66, .04), (1.02, .05)) if i < 4 else ((.42, .05), (.95, .05)): av = np.maximum(av, np.exp(-((t - f) / w) ** 2) * (o < 17))
        av = np.maximum(av, .55 * np.exp(-((t - .84) / .1) ** 2) * (o < 15) * (i < 4))
    for cx, cy, rx, ry, a, p in ((214, 292, 34, 40, -.3, 1.15), (196, 330, 14, 34, .5, .8), (176, 262, 34, 5, .5, .7), (232, 262, 34, 5, -.35, .7)):
        x, y = X - cx, Y - cy; q = ((x * np.cos(a) + y * np.sin(a)) / rx) ** 2 + ((-x * np.sin(a) + y * np.cos(a)) / ry) ** 2; av = np.maximum(av, p * np.exp(-q * 1.1))
    q = ((X - 212) / 62) ** 2 + ((Y - 286) / 62) ** 2; k = np.where((Y > 286) & (q > 1), 0, k)            # rounded heel of the hand
    return k, av, d
def one(k, av, d, seed, press, flip, rot, smear):
    n = k.shape[0]; a = k - av * (1.15 - press * .5); a = a - (ns(n, n, 26 * S, seed) - .5) * .55 - (ns(n, n, 6 * S, seed + 1) - .5) * .5 - (ns(n, n, 1.1 * S, seed + 2) > .74 + press * .12) * .7
    ridge = np.sin((np.mgrid[0:n, 0:n][0] + ns(n, n, 20 * S, seed + 3) * 60 * S) * .52 / S * 1.0); a = a - (ridge > .5) * (1 - press) * .5
    a = np.where(k <= .02, -1, a)
    if flip: a, d = a[:, ::-1], d[:, ::-1]
    M = cv2.getRotationMatrix2D((n / 2, n * .55), rot, 1.28); a = cv2.warpAffine(np.ascontiguousarray(a).astype(np.float32), M, (n, n), borderValue=-1); h2 = int(n * 1.6); A = np.full((h2, n), -1, np.float32); A[:n - 45 * S] = a[45 * S:]
    if smear:                                                               # the hand slid down before letting go
        L = int(smear * S); r = np.random.default_rng(seed + 5); st = ns(1, n, 2.2 * S, seed + 6)[0]; B = A.copy()
        for q in range(0, L, 2 * S): t = q / L; sh = np.full_like(A, -1); sh[q:] = A[:h2 - q]; B = np.maximum(B, sh - t * 1.0 - (st < .35 + t * .5) * .9)
        A = B
    on = A > .28; cols = np.where(on.any(0))[0]; r = np.random.default_rng(seed + 9); D = np.zeros_like(A)
    for x in r.choice(cols[40:-40], 9 if press > .5 else 6, replace=False):
        ys = np.where(on[:, x])[0]; y0 = ys[int(len(ys) * r.uniform(.35, .98))]; L = int(r.uniform(40, 260) * S); w = r.uniform(1.8, 4.2) * S; xx = float(x)
        for t in np.linspace(0, 1, 70): xx += r.normal(0, .25 * S); cv2.circle(D, (int(xx), min(h2 - 8 * S, int(y0 + L * t))), int(w * (1.15 - .45 * t) + (1.0 * w if t > .985 else 0)), 1, -1)
    for _ in range(16): cv2.circle(D, (int(r.uniform(.1, .9) * n), int(r.uniform(.05, .75) * n)), int(r.uniform(.6, 2.6) * S), 1, -1)
    on = np.maximum(on.astype(np.float32), D); on = (cv2.GaussianBlur(on, (0, 0), .8 * S) > .5).astype(np.uint8); e = cv2.distanceTransform(on, cv2.DIST_L2, 5) / S; t = ns(h2, n, 14 * S, seed + 12)
    c = np.zeros((h2, n, 3), np.float32); c[:] = (30, 20, 186); c[(t > .62) & (e > 2)] = (38, 26, 214); c[e < 1.5] = (14, 8, 92); Y, X = np.mgrid[0:h2, 0:n]; c[((X + Y) % (4 * S) < 1.3 * S) & (t < .42) & (e > 1.2)] = (16, 9, 110)
    al = cv2.GaussianBlur(on.astype(np.float32), (0, 0), .5 * S); return np.dstack([c, al * 255]).astype(np.uint8)
k, av, d = contact(); W = 256; L = []
for i, (p, f, r, s) in enumerate(((.95, False, 9, 0), (.7, True, -13, 46), (.55, False, 17, 60), (.85, True, -5, 0))): L.append(cv2.resize(one(k, av, d, 20 + i * 31, p, f, r, s), (W, int(W * 1.6)), interpolation=cv2.INTER_AREA))
T = np.hstack(L); cv2.imwrite('png/huellas.png', T); cv2.imwrite(ASSETS + 'spr/huellas.webp', T, [cv2.IMWRITE_WEBP_QUALITY, 88])
# On the close-up of the bookcase: the same prints, only where there is a surface to touch
bg = cv2.imread('png/estanteria_clean.webp').astype(np.float32); g = cv2.GaussianBlur(cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 9).astype(np.float32); solid = np.clip((g - 34) / 40, 0, 1)
big = [one(k, av, d, 20 + i * 31, p, f, r, s_) for i, (p, f, r, s_) in enumerate(((.95, False, 9, 0), (.7, True, -13, 46), (.6, False, 20, 60), (.9, True, -5, 0)))]
for i, (x, y, w, sk) in enumerate(((330, 150, 330, .05), (690, 120, 340, .04), (560, 500, 300, .06), (1010, 135, 330, .04))):
    q = cv2.resize(big[i], (w, int(w * 1.6)), interpolation=cv2.INTER_AREA); h_, w_ = q.shape[:2]; M = np.float32([[1, 0, x], [-sk, 1, y + sk * w_]]); L_ = cv2.warpAffine(q, M, (bg.shape[1], bg.shape[0])).astype(np.float32); a = L_[..., 3:] / 255 * solid[..., None]; lum = np.clip(g / 190, .55, 1)[..., None]; det = np.clip(cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 90, .28, 1)[..., None]
    bg = bg * (1 - a) + np.minimum(255, L_[..., :3] * 1.15) * lum * det * a
cv2.imwrite(ASSETS + 'zoom/estanteria.webp', bg.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86]); cv2.imwrite('/tmp/es.jpg', bg)
g = np.full((*T.shape[:2], 3), 150, np.uint8); al = T[..., 3:] / 255.; cv2.imwrite('/tmp/pr.jpg', T[..., :3] * al + g * (1 - al))
