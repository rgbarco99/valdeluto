"""nose.py - Redraws the nose of the four young faces: from solid black outline to a light manga nose."""
from paths import *
import cv2, numpy as np
WHO = {'candela': (430, 325, 372, 1.0), 'vera': (430, 325, 372, 1.0), 'irene': (430, 325, 372, 1.05), 'mateo': (430, 344, 371, .8)}
INK = (14, 11, 13); K = 4
def stroke(M, pts, w0, w1, w2):
    # Tapered pen stroke through a Catmull-Rom curve
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); C = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]; C.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    for j, q in enumerate(C):
        t = j / (len(C) - 1); w = w0 + (w1 - w0) * t * 2 if t < .5 else w1 + (w2 - w1) * (t - .5) * 2; cv2.circle(M, (int(q[0] * K * 16), int(q[1] * K * 16)), int(max(w, .1) * K * 8), 255, -1, cv2.LINE_AA, 4)
def fix(im, who):
    if who not in WHO: return im
    cx, y0, y1, s = WHO[who]; X0, Y0, X1, Y1 = cx - 60, y0 - 25, cx + 60, y1 + 20; sub = im[Y0:Y1, X0:X1, :3].copy(); h, w = sub.shape[:2]; f = lambda x, y: (x - X0, y - Y0)
    paper = np.median(sub[int(h * .35):int(h * .8), 6:20].reshape(-1, 3), 0)
    er = np.zeros((h, w), np.uint8)
    poly = [(cx - 5, y0 - 5), (cx + 6, y0 - 5), (cx + 18, y0 + 22), (cx + 31, y1 - 1), (cx + 24, y1 + 3), (cx - 24, y1 + 3), (cx - 30, y1 - 1), (cx - 17, y0 + 22)] if who != 'mateo' else [(cx - 26, y0 - 6), (cx + 26, y0 - 6), (cx + 27, y1 + 3), (cx - 27, y1 + 3)]
    cv2.fillPoly(er, [np.array([f(*q) for q in poly], np.int32)], 255); er = cv2.GaussianBlur(er, (0, 0), .8)
    if who == 'irene': cv2.circle(er, f(cx - 30, y1 + 1), 6, 0, -1)
    e = er[..., None] / 255.; sub = sub * (1 - e) + paper * e
    M = np.zeros((h * K, w * K), np.uint8); S = lambda pts, *a: stroke(M, [f(cx + x * s, y1 + y * s) for x, y in pts], *a)
    if who == 'mateo':
        S([(-7, -5), (-2, -2.5), (5, -4)], .3, 1.5, .3); S([(9, -13), (11.5, -8), (9.5, -4)], .2, 1.2, .2)
    else:
        S([(-7.5, -6.5), (-3, -3.4), (3, -3.2), (8, -6.2)], .3, 1.6, .5)          # underside of the tip
        S([(-11.5, -7.2), (-8.6, -9.4), (-5.6, -7.6)], .4, 2.3, .5); S([(5.4, -7.4), (8.8, -9.4), (12, -7)], .5, 2.6, .4)   # nostrils
        S([(15.5, -17), (18.6, -11), (16.2, -5.6)], .2, 1.7, .3); S([(-16, -14), (-17.6, -10), (-15.6, -6.4)], .2, 1.0, .2)  # wings
        for i in range(7): t = i / 6; S([(6 + 6 * t, -40 + 24 * t), (9.5 + 6.6 * t, -32 + 23 * t)], .25, 1.05 + .35 * t, .2)       # cast shadow, one side only
    M = cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA)[..., None] / 255.; sub = sub * (1 - M) + np.array(INK[::-1]) * M
    im[Y0:Y1, X0:X1, :3] = np.clip(sub, 0, 255).astype(np.uint8); return im
def frill(im):
    # Candela's apron: straps that go over the shoulder with a pleated frill
    h, w = im.shape[:2]; K = 3; pap = im[700, 270, :3].astype(float); dark = np.array([15, 12, 14.])
    for side in (0, 1):
        L = np.zeros((h * K, w * K), np.uint8); P = np.zeros_like(L); X = lambda x: (x if side == 0 else 866 - x); pt = lambda q: (int(X(q[0]) * K), int(q[1] * K))
        edge = lambda y: 236 + 7 * min(1, max(0, (y - 540) / 110.))
        zone = [(edge(y) + 8, y) for y in range(530, 960, 10)] + [(200, y) for y in range(955, 525, -10)]; Z = np.zeros((h, w), np.uint8); cv2.fillPoly(Z, [np.array([(int(X(a)), int(b)) for a, b in zone], np.int32)], 255)
        Z[im[..., 3] < 200] = 0; er = cv2.GaussianBlur(Z, (0, 0), .7)[..., None] / 255.; im[..., :3] = (im[..., :3] * (1 - er) + dark * er).astype(np.uint8)
        # strap over the shoulder, only where there is dress
        G = im[..., :3].max(2) < 90; St = np.zeros((h, w), np.uint8); cv2.fillPoly(St, [np.array([(int(X(a)), int(b)) for a, b in [(243, 655), (301, 680), (299, 610), (291, 560), (284, 512), (236, 538), (236, 600)]], np.int32)], 255); G = cv2.morphologyEx(G.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); St[(G == 0) | (im[..., 3] < 200)] = 0; St = cv2.dilate(St, np.ones((5, 5), np.uint8)); red = ((im[..., 2].astype(int) - im[..., 1]) > 60).astype(np.uint8); St[(cv2.dilate(red, np.ones((9, 9), np.uint8)) > 0) | (im[..., 3] < 200)] = 0
        inn = cv2.erode(St, np.ones((3, 3), np.uint8)); top = np.arange(h)[:, None] > 600; core = np.where(top, St, inn); core = cv2.GaussianBlur(core, (0, 0), .6)[..., None] / 255.; im[..., :3] = (im[..., :3] * (1 - core) + pap * core).astype(np.uint8)
        y = 548.; n = 0; r = np.random.default_rng(3 + side)
        while y < 990:
            H = 31 + r.random() * 5; x0 = edge(y + H / 2); D = 33 + r.random() * 5; C = [(x0 + 3, y)] + [(x0 - D * (np.sin(np.pi * t) ** .55), y + H * t + 5 * np.sin(np.pi * t)) for t in np.linspace(.02, .98, 22)] + [(x0 + 3, y + H)]
            A = np.array([pt(q) for q in C], np.int32); cv2.fillPoly(P, [A], 255, cv2.LINE_AA); cv2.polylines(L, [A], False, 255, int(1.9 * K), cv2.LINE_AA)
            for t, l in ((.28, .62), (.5, .78), (.74, .55)): a = (x0 + 2, y + H * (.5 + (t - .5) * .5)); b = (x0 - D * l, y + H * t + 4); M2 = np.zeros_like(L); stroke_px(M2, pt(a), pt(b), 2.0 * K, .5 * K); L |= M2
            y += H - 1; n += 1
        cv2.polylines(L, [np.array([pt((edge(q), q)) for q in range(542, 962, 6)], np.int32)], False, 255, int(1.8 * K), cv2.LINE_AA)
        for M, c in ((P, pap), (L, dark)): m = (cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA) * (im[..., 3] > 200))[..., None] / 255.; im[..., :3] = (im[..., :3] * (1 - m) + c * m).astype(np.uint8)
    return im
def straps(im):
    # Reme's apron: the straps continue over the shoulders
    h, w = im.shape[:2]; K = 3; pap = im[700, 280, :3].astype(float); dark = np.array([15, 12, 14.])
    for side in (0, 1):
        P = np.zeros((h * K, w * K), np.uint8); L = np.zeros_like(P); f = lambda x, y: (int(((x if side == 0 else 560 - x) + 150) * K), int((y + 480) * K))
        cv2.fillPoly(P, [np.array([f(*q) for q in [(100, 122), (110, 60), (126, 10), (170, -10), (163, 60), (160, 130), (160, 352), (142, 352), (142, 280), (150, 270), (150, 140)]], np.int32)], 255, cv2.LINE_AA)
        for q in ([(99.5, 124), (108, 62), (122, 14)], [(160.5, 350), (160.5, 130), (164, 60), (172, -12)]): cv2.polylines(L, [np.array([f(*a) for a in q], np.int32)], False, 255, int(2.2 * K), cv2.LINE_AA)
        for q in ([(105.5, 126), (114, 62), (128, 14)], [(154.5, 340), (154.5, 130), (158, 60), (166, -12)]):
            q = np.array([f(*a) for a in q], float)
            for a, b in zip(q[:-1], q[1:]):
                n = int(np.hypot(*(b - a)) / K / 8)
                for i in range(n): cv2.line(L, tuple((a + (b - a) * (i + .2) / n).astype(int)), tuple((a + (b - a) * (i + .75) / n).astype(int)), 255, int(1.0 * K), cv2.LINE_AA)
        light = cv2.dilate((im[..., :3].min(2) > 170).astype(np.uint8), np.ones((3, 3), np.uint8)); head = np.zeros((h, w), np.uint8); head[:520] = light[:520]
        ok = (cv2.erode((im[..., 3] > 200).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & (head == 0)
        for M, c in ((P, pap), (L, dark)): m = (cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA) * ok)[..., None] / 255.; im[..., :3] = (im[..., :3] * (1 - m) + c * m).astype(np.uint8)
    return im
def dress(im, who): return frill(im) if who == 'candela' else straps(im) if who == 'reme' else im
def stroke_px(M, a, b, w0, w1):
    for t in np.linspace(0, 1, 40): cv2.circle(M, (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t)), max(1, int((w0 + (w1 - w0) * t) / 2)), 255, -1, cv2.LINE_AA)
if __name__ == '__main__':
    import glob, os, sys, shutil
    A = ASSETS + 'face/'; os.makedirs('png/face0', exist_ok=True)
    for f in glob.glob(A + '*.webp'):
        b = os.path.basename(f); who = b.split('_')[0]
        if who not in ('candela', 'irene', 'mateo', 'reme') or b.endswith(('_d.webp', '_talk.webp', '_blink.webp')): continue
        o = 'png/face0/' + b
        if not os.path.exists(o): shutil.copy(f, o)
        im = fix(cv2.imread(o, cv2.IMREAD_UNCHANGED), who); im = dress(im, who); cv2.imwrite(f, im, [cv2.IMWRITE_WEBP_QUALITY, 86])
