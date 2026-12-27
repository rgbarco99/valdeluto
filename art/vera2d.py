"""vera2d.py - Vera drawn from scratch with pen strokes. draw(expr, talk, blink) -> BGRA page."""
import sys, random
from pluma import *
def rot(deg, c, dx=0, dy=0): a = math.radians(deg); q, s = math.cos(a), math.sin(a); return np.array([[q, -s, c[0] - q * c[0] + s * c[1] + dx], [s, q, c[1] - s * c[0] - q * c[1] + dy], [0, 0, 1.]])
def rs(C, n=40): t = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; q = np.linspace(0, t[-1], n); return np.c_[np.interp(q, t, C[:, 0]), np.interp(q, t, C[:, 1])]
HT = .40; MARK = False
def lock(p, A, B, seed=1, n=5, w=2.4, tone=HT, shine=(.22, .40), dark=1.0):
    """One lock of hair between two edges that share the tip."""
    r = random.Random(seed); a, b = rs(spline(A)), rs(spline(B)); m = p.mask([np.r_[a, b[::-1]]]); p.put(m, PAPER); p.dots(m, tone)
    old = p.clip_; p.clip_ = m if old is None else cv2.multiply(m, old, scale=1 / 255.); f = lambda k, u0, u1, q=9: [tuple((a * (1 - k) + b * k)[int(round(u * 39))]) for u in np.linspace(u0, u1, q)]
    if shine:
        s0, s1 = shine; N = 9; top = [(a * (1 - k) + b * k)[int(39 * min(.98, s0 + (.05 if i % 2 else -.03) + .03 * r.random()))] for i, k in enumerate(np.linspace(-.02, 1.02, N))]; bot = [(a * (1 - k) + b * k)[int(39 * min(.99, s1 + (.10 if i % 2 else -.04) + .04 * r.random()))] for i, k in enumerate(np.linspace(-.02, 1.02, N))]
        p.put(p.mask([np.array(top + bot[::-1])]), PAPER, solid=False)
    L = []
    for i in range(n):
        k = (i + .5 + (r.random() - .5) * .6) / n; u0 = .0 + r.random() * .05; L.append((f(k, u0, u0 + .16 + r.random() * .14), (3.4 * dark, 1.8, .2))); u1 = .50 + r.random() * .2; L.append((f(k, u1, .97), (.2, 1.5, 2.6 * dark)))
        if r.random() < .5: L.append((f(min(.98, k + .05), .3 + r.random() * .3, .85), (.2, .9, .2)))
    [p.pen(q, ww, solid=False) for q, ww in L]; p.clip_ = old
    p.pen(A, (w * .7, w * 1.25, w * .5)); p.pen(B, (w * .5, w, w * .5))
    # loose hairs that leave the lock before its tip
    for e, sg in ((a, 1), (b, -1)):
        for _ in range(2):
            i = int(39 * (.62 + r.random() * .22)); d = e[39] - e[i]; n_ = np.array((-d[1], d[0])); n_ /= max(1, np.hypot(*n_)); o = (e[i] - (a + b)[i] / 2) @ n_; o = np.sign(o) if o else 1; L_ = 4 + r.random() * 9; p.pen([tuple(e[i]), tuple(e[i] + d * .5 + n_ * o * L_ * .35), tuple(e[i] + d * (.80 + r.random() * .25) + n_ * o * L_)], (2.4, 1.7, .3))
E = dict(  # open, brow height, brow angle, brow bend, mouth, gaze
    n=dict(o=.90, by=0, ba=0, m='n'), duda=dict(o=.78, by=2, ba=4, m='duda', gz=(-.10, .0), one=7), triste=dict(o=.70, by=2, ba=-9, m='triste', gz=(0, .10)),
    miedo=dict(o=1.12, by=-9, ba=-8, m='miedo', ir=.84), sonrie=dict(o=.80, by=-2, ba=-1, m='sonrie'), enfado=dict(o=.72, by=8, ba=11, m='enfado'))
def eye(p, cx, cy, w, h, sd, o=1.0, gz=(0, 0), ir=1.0, blink=False):
    """sd = +1: the outer corner is on the right."""
    p.penmode = True; q = lambda x, y: (cx + sd * x * w, cy + y * h); low = .46
    up = lambda x, y: q(x, low - (low - y) * o) if not blink else q(x, low * .82 + (.10 - abs(x) * .30) * 1)
    U = [up(-.50, .20), up(-.36, -.16), up(-.14, -.44), up(.12, -.50), up(.34, -.32), up(.50, .02)]; Lw = [q(.50, .02 + (1 - o) * .3), q(.40, .32), q(.16, low), q(-.12, low), q(-.36, .36), up(-.50, .20)]
    if not blink:
        u_, l_ = spline(U), spline(Lw); m = p.mask([np.r_[u_, l_]]); p.put(m, (250, 246, 236), solid=False); old = p.clip_; p.clip_ = m if old is None else cv2.multiply(m, old, scale=1 / 255.)
        ix, iy = cx + sd * .01 * w + gz[0] * w, cy - .03 * h + gz[1] * h; ry = .475 * h * ir; rx = ry * (.80 if w > 60 else .70); el = lambda a, b, dx=0, dy=0, n=40: np.array([(ix + dx + a * math.cos(t), iy + dy + b * math.sin(t)) for t in np.linspace(0, 2 * pi_, n, endpoint=False)])
        g = p.grad((ix, iy - ry), (ix, iy + ry)); M = p.mask([el(rx, ry)]); p.put(M, PAPER, solid=False); p.dots(M, np.clip(.58 - .34 * g, .20, .58), gap=4.6)
        for i in range(26): a = 2 * pi_ * i / 26; p.pen([(ix + rx * .50 * math.cos(a), iy + ry * .50 * math.sin(a)), (ix + rx * .92 * math.cos(a), iy + ry * .92 * math.sin(a))], (.9, .5, 1.2), solid=False)
        p.put(p.mask([el(rx, ry)[0:0].tolist() or np.r_[el(rx + .6, ry + .6), el(rx - 1.9, ry - 1.9)[::-1]]]), INK, solid=False); p.put(p.mask([el(rx * .44, ry * .46)]), INK, solid=False)
        top = p.mask([np.r_[el(rx, ry)[20:40], [(ix + rx, iy - ry * .30), (ix, iy - ry * .42), (ix - rx, iy - ry * .30)]]]); p.put(top, INK, .92, False)
        sh = p.mask([np.r_[u_, (u_ + np.array((0, .15 * h)))[::-1]]]); p.dots(sh, .34, gap=4.4)
        p.put(p.mask([el(rx * .27, ry * .25, -rx * .36, -ry * .40)]), (252, 249, 240), solid=False); p.put(p.mask([el(rx * .13, ry * .11, rx * .40, ry * .42)]), (252, 249, 240), solid=False); p.clip_ = old
    p.penmode = False
    # upper lashes: one heavy brush stroke that ends in a wing
    k = w / 70.; wing = [up(.50, .02), (up(.62, -.10) if not blink else q(.62, low * .60))]
    p.pen(U + [wing[1]], (1.2 * k, 3.2 * k, 5.4 * k, 6.6 * k, 7.2 * k, 5.0 * k, .4), solid=False)
    for x, y, dx, dy, ww in ((.30, -.36, .10, -.20, 3.0), (.42, -.18, .15, -.17, 3.0), (.50, .0, .17, -.05, 2.6)):
        a = up(x, y); d = (0, 0) if not blink else (0, .34 * h); p.pen([a, (a[0] + sd * dx * w * .6, a[1] + dy * h * .45 + d[1] * .3), (a[0] + sd * dx * w, a[1] + dy * h + d[1])], (ww * k, 1.7 * k, .2), solid=False)
    if not blink:
        p.pen([up(-.34, -.36), up(-.10, -.66), up(.16, -.72), up(.38, -.54)], (.2, 1.3 * k, .2), solid=False)
        p.pen([q(-.20, low + .02), q(.12, low + .03), q(.36, .36), q(.49, .08)], (.2, 1.2 * k, 2.4 * k, 1.0), solid=False); [p.pen([q(x, y), q(x + .05, y + .13)], (1.4 * k, .2), solid=False) for x, y in ((.30, .41), (.40, .30))]
pi_ = math.pi
def rope(p, C, w=9.5, step=13):
    """The twisted red strap."""
    c = rs(spline(C), 200); L = np.sum(np.hypot(*np.diff(c, axis=0).T)); m = p.mask([p.stroke_poly(C, (w * 2, w * 2))]); p.put(m, RED); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; N = int(L / step); old = p.clip_; p.clip_ = m
    for i in range(-1, N + 1):
        f = lambda t, o: tuple(c[int(np.clip((i + t) / N * 199, 0, 199))] + n[int(np.clip((i + t) / N * 199, 0, 199))] * o); p.pen([f(-.55, -w * 1.02), f(.05, -w * .45), f(.45, w * .35), f(1.10, w * 1.02)], (3.2, 2.0, 3.0), solid=False); p.pen([f(.35, w * .0), f(.75, w * .62), f(1.15, w * .95)], (.2, 3.0, 3.4), solid=False)
        p.pen([f(.10, -w * .72), f(.42, -w * .28)], (.3, 1.6, .3), (236, 120, 112), solid=False)
    p.clip_ = old; p.pen([tuple(q) for q in (c + n * w)[::8]], (2, 2.4, 2)); p.pen([tuple(q) for q in (c - n * w)[::8]], (2, 2.4, 2))
def cloth(p, pts, tone=.13, w=(2.2, 2.8, 2.2), spl=True, closed=True):
    m = p.fill(pts, PAPER); p.dots(m, tone); C = spline(pts, True); p.pen([tuple(q) for q in np.r_[C, C[:1]][::3]], w, spl=False); return m
def body(p):
    # back of the raised collar, behind the neck
    p.z = 90; m = cloth(p, [(318, 520), (330, 452), (380, 424), (450, 416), (520, 424), (572, 456), (590, 540), (450, 600)], .30); p.hatch(m, .75, gap=6)
def front(p):
    p.z = 150
    # jumper
    m = p.fill([(384, 470, 1), (432, 484), (490, 462, 1), (498, 520), (540, 580), (560, 960, 1), (330, 960, 1), (330, 600), (376, 530)], INK)
    for i in range(9): x = 392 + i * 11.5; p.pen([(x, 482 + 5 * math.sin(i * .5)), (x - 2, 505), (x + 1, 528 + i * .5)], (.3, 1.2, .3), (120, 113, 104), solid=False)
    p.pen([(378, 534), (430, 548), (497, 526)], (.4, 1.6, .4), (150, 142, 130), solid=False); p.pens([[(420, 600), (414, 660), (424, 730)], [(452, 590), (462, 640), (456, 700)]], (.2, 1.1, .2), (110, 104, 96))
    # coat
    p.z = 165; L = cloth(p, [(352, 520, 1), (300, 566), (232, 596), (188, 660), (170, 780), (160, 970, 1), (398, 970, 1), (392, 840), (372, 700), (356, 600)]); R = cloth(p, [(524, 512, 1), (590, 556), (668, 588), (712, 654), (736, 780), (750, 970, 1), (486, 970, 1), (490, 840), (512, 700), (528, 600)])
    for m, x0, x1 in ((L, 150, 300), (R, 760, 620)): p.hatch(m, np.clip(.72 - 1.0 * p.grad((x0, 800), (x1, 760)), 0, 1), gap=6)
    p.pens([[(236, 640), (228, 720), (238, 820), (230, 960)], [(664, 640), (676, 720), (664, 820), (676, 960)], [(252, 700), (270, 760), (262, 840)], [(646, 690), (630, 760), (640, 850)], [(238, 820), (262, 850), (270, 900)], [(664, 820), (640, 850), (634, 905)]], (.4, 2.4, .4))
    for F, mm in (([(678, 740, 1), (662, 790), (628, 838, 1), (668, 806)], R), ([(730, 800, 1), (700, 836), (654, 860, 1), (704, 848)], R), ([(734, 880, 1), (700, 906), (662, 918, 1), (706, 916)], R), ([(222, 740, 1), (232, 790), (250, 826, 1), (222, 800)], L), ([(172, 800, 1), (196, 826), (226, 840, 1), (194, 840)], L), ([(168, 890, 1), (196, 912), (222, 920, 1), (192, 922)], L)): p.hatch(cv2.min(p.mask([spline(F, True)]), mm), .62, gap=6)
    for x, y in ((596, 800), (588, 906)):
        c = lambda r: [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * pi_, 17)[:-1]]; p.fill(c(15), (70, 64, 62)); p.pen(c(15) + c(15)[:1], (2.2, 2.2)); p.pen(c(10) + c(10)[:1], (1, 1.4, 1), (170, 162, 150)); [p.fill([(x + dx + 1.8 * math.cos(a), y + dy + 1.8 * math.sin(a)) for a in np.linspace(0, 6.28, 9)[:-1]], INK) for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3))]
    # storm flap and epaulettes
    for s, c in ((-1, 0), (1, 900)):
        X = lambda x: c - s * x if s > 0 else x
        pts = [(X(300), 572), (X(236), 604), (X(210), 640), (X(262), 652), (X(330), 628), (X(340), 590)]; m = cloth(p, pts, .20, (1.6, 2.2, 1.6)); q = (X(322), 606); cloth(p, [(q[0] + 9 * math.cos(a), q[1] + 7.5 * math.sin(a)) for a in np.linspace(0, 2 * pi_, 9)[:-1]], .5, (1.6, 1.6, 1.6)); p.pens([[(X(302), 584), (X(246), 612), (X(226), 636)]], (.3, 1.0, .3))
    # lapels
    p.z = 180
    for P, g in (([(356, 560, 1), (322, 640), (276, 700, 1), (322, 716, 1), (306, 748, 1), (352, 850), (396, 930, 1), (386, 780), (368, 660)], ((290, 700), (400, 760))), ([(526, 556, 1), (566, 640), (616, 694, 1), (570, 712, 1), (588, 746, 1), (540, 850), (488, 930, 1), (500, 780), (520, 660)], ((610, 700), (490, 760)))):
        m = cloth(p, P, .26); p.hatch(m, np.clip(p.grad(*g) * .9 - .35, 0, .8), gap=6)
    p.z = 188; rope(p, [(362, 560), (350, 640), (350, 720), (362, 790), (384, 852)]); rope(p, [(520, 560), (537, 640), (534, 720), (518, 790), (494, 852)])
    # raised collar, two long points
    p.z = 195
    A = cloth(p, [(366, 436, 1), (330, 462), (276, 520, 1), (300, 580), (346, 658, 1), (376, 590), (386, 540), (374, 486)], .16, (2.6, 3.4, 2.6)); p.hatch(A, np.clip(p.grad((306, 530), (382, 556)) * 1.15 - .45, 0, .95), gap=6); B = cloth(p, [(522, 424, 1), (566, 452), (636, 522, 1), (604, 588), (544, 660, 1), (510, 596), (496, 540), (506, 480)], .16, (2.6, 3.4, 2.6)); p.hatch(B, np.clip(p.grad((598, 530), (500, 556)) * 1.15 - .40, 0, .95), gap=6)
    for S in ([(362, 452), (332, 476), (290, 523)], [(290, 523), (310, 576), (346, 640)], [(530, 440), (566, 466), (621, 524)], [(621, 524), (594, 580), (545, 642)]):
        c = rs(spline(S), 40); [p.pen([tuple(c[i]), tuple(c[i + 2])], (1.2, 1.2), solid=False) for i in range(1, 37, 4)]
    # strap and camera
    p.z = 200; camera(p)
def camera(p):
    p.z = 215; D = (28, 25, 28); el = lambda cx, cy, r, k=1: [(cx + r * math.cos(a), cy + r * k * math.sin(a)) for a in np.linspace(0, 2 * pi_, 25)[:-1]]
    p.fill([(352, 852, 1), (524, 852, 1), (532, 862), (532, 970, 1), (344, 970, 1), (344, 862)], INK); m = p.fill([(360, 832, 1), (398, 832, 1), (404, 820, 1), (470, 820, 1), (476, 832, 1), (516, 832, 1), (520, 868, 1), (356, 868, 1)], PAPER); p.dots(m, np.clip(p.grad((360, 0), (520, 0)) * .5, .04, .5)); C = [(360, 832), (398, 832), (404, 820), (470, 820), (476, 832), (516, 832), (520, 868), (356, 868), (360, 832)]; p.pen(C, (2.2, 2.2), spl=False)
    p.pen([(356, 870), (520, 870)], (1.4, 1.4), (190, 182, 168), spl=False, solid=False); m = p.fill([(418, 830, 1), (456, 830, 1), (456, 852, 1), (418, 852, 1)], INK); p.pens([[(424, 848), (436, 834)], [(431, 849), (445, 833)]], (.6, 1.8, .4), PAPER)
    for r, col in ((50, INK), (46, PAPER), (41, INK), (34, (60, 55, 54)), (31, INK)): p.fill(el(438, 926, r), col)
    p.pens([[(414, 916), (422, 902), (438, 896)], [(456, 944), (448, 951), (438, 953)]], (.4, 4.2, .4), PAPER); r = random.Random(3); p.pens([[(438 + 43 * math.cos(a), 926 + 43 * math.sin(a)), (438 + 46 * math.cos(a), 926 + 46 * math.sin(a))] for a in np.linspace(0, 6.28, 40)], (1.2, 1.2))
    # flash reflector
    p.z = 225; X, Y = 300, 868; p.fill([(300, 868, 1), (330, 880, 1), (350, 900, 1), (350, 960, 1), (322, 960, 1), (318, 910)], INK); m = p.fill(el(X, Y, 60), PAPER); p.pen(el(X, Y, 60) + el(X, Y, 60)[:1], (3, 3)); rr = np.hypot(p.gx / p.S - X, p.gy / p.S - Y) / 60; p.dots(m, np.clip(.50 - .52 * np.abs(rr - .62) * 2.4, .03, .4) * (p.grad((X - 60, Y - 50), (X + 50, Y + 50)) + .2)); p.pens([[(X + 24 * math.cos(a), Y + 24 * math.sin(a)), (X + 55 * math.cos(a), Y + 55 * math.sin(a))] for a in np.linspace(0, 2 * pi_, 28)[:-1]], (.3, .9, .3)); p.pen(el(X, Y, 53) + el(X, Y, 53)[:1], (1, 1.4, 1)); p.fill(el(X, Y, 17), (250, 246, 236)); p.pen(el(X, Y, 17) + el(X, Y, 17)[:1], (2, 2)); p.pens([[(X - 6, Y + 7), (X - 3, Y - 6), (X, Y + 4), (X + 3, Y - 6), (X + 6, Y + 7)]], (1.2, 1.2))
def mouth(p, k, talk):
    x, y = 385, 414; q = lambda a, b: (x + a, y + b); S = lambda L, w: p.pen([q(*c) for c in L], w, solid=False)
    if talk:
        P = {'n': [(-17, -1), (0, -4), (18, -3), (13, 9), (0, 12), (-11, 8)], 'sonrie': [(-20, -4), (0, -2), (23, -7), (17, 9), (2, 14), (-12, 8)], 'miedo': [(-14, 0), (0, -5), (16, -2), (15, 14), (0, 19), (-12, 13)], 'enfado': [(-18, 2), (0, -6), (19, 0), (16, 11), (0, 11), (-14, 11)]}.get(k, [(-14, 1), (0, -3), (15, 0), (11, 9), (0, 11), (-9, 8)])
        P = [q(*c) for c in P]; P[0] += (1,); P[2] += (1,); p.fill(P, INK); m = p.mask([spline(P, True)]); old = p.clip_; p.clip_ = m; p.fill([q(-20, -8), q(0, -10), q(24, -10), q(20, .5), q(0, 1.5), q(-15, 1)], (250, 246, 236)); p.fill([q(-8, 10), q(1, 6.5), q(12, 9), q(8, 18), q(-6, 18)], (120, 60, 58)); p.clip_ = old; S([(-6, 21 if k == 'miedo' else 17), (8, 20.5 if k == 'miedo' else 16.5)], (.2, 1.4, .2)); return
    if k == 'sonrie': S([(-23, -5), (-12, .5), (0, 1.5), (13, -1), (26, -8)], (.6, 2.4, 1.6, 2.6, 1.6)); S([(25, -13), (29, -8), (28, -3)], (.2, 1.4, .2))
    elif k == 'triste': S([(-17, 4), (-7, 0), (2, -.5), (12, 0), (21, 5)], (1.4, 2.2, 1.6, 2.2, 1.2))
    elif k == 'enfado': S([(-20, 3), (-9, -1.5), (1, 0), (12, -2), (22, 4)], (2.2, 2.6, 2.0, 2.8, 2.0))
    elif k == 'miedo':
        P = [q(-13, 1, ), q(0, -4), q(15, -1), q(12, 6), q(0, 8), q(-10, 6)]; p.fill(P, INK); old = p.clip_; p.clip_ = p.mask([spline(P, True)]); p.fill([q(-16, -8), q(18, -8), q(16, 1), q(0, 0), q(-13, 2)], (250, 246, 236)); p.clip_ = old
    elif k == 'duda': S([(-17, 2), (-6, 1), (3, 1.5), (13, -1.5), (21, -5)], (1.2, 2.2, 1.6, 2.4, 1.2))
    else: S([(-19, .5), (-9, -1), (0, .8), (10, -1.4), (21, -2)], (1.2, 2.3, 1.7, 2.4, 1.2))
    S([(-8, 11.5), (1, 13), (10, 11)], (.2, 1.5, .2))
def draw(e='n', talk=0, blink=0, W=860, H=960, S=2, bodyon=True, tilt=-3.5):
    p = InkPage(W, H, S); k = E[e]; I = p.M; T = rot(tilt, (440, 500)); body(p)
    p.M = T; p.z = 105; hairback(p); p.M = I
    p.z = 120; m = p.fill([(384, 440, 1), (384, 500), (372, 560), (510, 560), (492, 500), (494, 390, 1)], PAPER); p.hatch(m, np.clip(1.25 - p.grad((440, 430), (452, 520)) * .75, 0, 1), gap=5.6); p.pens([[(386, 446), (385, 480)], [(494, 420), (493, 480)]], (1.6, 2.2, 1.6))
    front(p); p.M = T; p.z = 170; face(p, e, k, talk, blink); p.z = 190; hairfront(p); return p
FACEP = [(322, 214), (314, 262), (318, 300), (313, 336), (321, 374), (341, 414), (370, 446), (392, 455), (416, 450), (462, 422), (500, 384), (518, 344), (524, 300), (520, 220), (430, 150)]
def ear(p):
    m = p.fill([(514, 316, 1), (526, 298), (544, 300), (548, 322), (536, 350), (522, 368), (510, 366, 1)], PAPER); p.pen([(518, 306), (532, 296), (547, 304), (546, 328), (534, 352), (522, 368), (512, 364)], (1.6, 2.6, 1.8)); p.pens([[(521, 314), (533, 308), (538, 320), (530, 338)], [(522, 330), (529, 334), (524, 348)]], (.4, 1.8, .4))
def face(p, e, k, talk, blink):
    p.R, p.amp = 34, .8; ear(p); p.R, p.amp = 86, .50; m = p.fill(FACEP, PAPER); p.R, p.amp = 60, 1.0; p.pen([(316, 250), (318, 300), (313, 336), (321, 374), (341, 414), (370, 446), (392, 455), (416, 450), (462, 422), (500, 384), (516, 350)], (1.6, 2.4, 2.2, 3.4, 2.4, 2.2, 1.4)); old = p.clip_; p.clip_ = m
    # shadow of the fringe and a soft plane on the near cheek
    sh = p.mask([spline([(300, 190), (306, 330), (330, 312), (350, 300), (378, 292), (404, 280), (438, 268), (480, 262), (520, 290), (540, 200), (430, 130)], True)]); p.hatch(m, p.soft(sh, 2.2) * .42, ang=-.95, gap=5.6); p.hatch(m, np.clip(p.grad((478, 372), (524, 392)), 0, 1) * .62, ang=-.95, gap=5.6)
    o = k.get('o', .9); gz = k.get('gz', (0, 0)); ir = k.get('ir', 1); eye(p, 349, 325, 50, 46, -1, o, gz, ir, blink); eye(p, 460, 324, 72, 49, 1, o, gz, ir, blink)
    # brows
    by, ba, one = k['by'], k['ba'], k.get('one', 0); f = lambda L: L
    p.pen([(378, 292 + by + ba * .75), (362, 283 + by + ba * .25), (344, 281 + by - ba * .2), (323, 291 + by - ba * .5)], (5.4, 5.6, 4.2, .5), solid=False); p.pen([(420, 291 + by + ba * .8 - one), (442, 281 + by + ba * .35 - one * 1.3), (468, 277 + by - ba * .2 - one * 1.5), (503, 290 + by - ba * .6 - one)], (6.0, 6.4, 5.0, .5), solid=False)
    if e in ('enfado', 'duda'): p.pens([[(394, 292), (397, 302)], [(405, 291), (403, 301)]][: 2 if e == 'enfado' else 1], (.3, 1.6, .3))
    # nose
    p.pens([[(379, 352), (373, 368), (370, 377), (376, 382)]], (.2, 1.5, 1.9, .5)); p.pens([[(383, 384), (389, 382.5), (393, 384)]], (.4, 2.6, .4)); p.hatch(p.mask([spline([(376, 383, 1), (390, 385, 1), (384, 391)], True)]), .55, gap=5)
    p.pens([[(388 - i * .9, 340 + i * 6.5), (392.5 - i * .6, 347 + i * 6.5)] for i in range(5)], (.2, 1.2, .2)); mouth(p, e, talk)
    p.penmode = True; p.dots(p.mask([spline([(372, 422), (386, 420.5), (400, 421.5), (392, 430), (380, 430)], True)]), .20, gap=4.6); p.penmode = False
    # blush and the plaster on the cheek
    b = p.soft(p.mask([spline([(474 + 24 * math.cos(a), 364 + 8 * math.sin(a)) for a in np.linspace(0, 6.28, 12)[:-1]], True), spline([(334 + 15 * math.cos(a), 366 + 10 * math.sin(a)) for a in np.linspace(0, 6.28, 12)[:-1]], True)]), 3.5); p.dots(m, b * .10, gap=5)
    p.R, p.amp = 4, .5
    if MARK: p.pen([(468, 374), (481, 377), (486, 387), (480, 397)], (1.0, 3.6, 1.0), solid=False)   # the half-moon under the plaster
    else:
        pl = lambda x, y: (476 + x * .94 + y * .34, 384 - x * .34 + y * .94); P = [pl(-19, -7), pl(-14, -8.5), pl(14, -8.5), pl(19, -7), pl(20, 0), pl(19, 7), pl(14, 8.5), pl(-14, 8.5), pl(-19, 7), pl(-20, 0)]; p.fill(P, (246, 241, 230)); p.pen(P + P[:1], (1.5, 1.8, 1.5)); p.pens([[pl(-8, -8), pl(-8, 8)], [pl(8, -8), pl(8, 8)]], (.9, .9)); p.put(p.mask([np.array([pl(x + 1.1 * math.cos(a), y + 1.1 * math.sin(a)) for a in np.linspace(0, 6.28, 9)]) for x, y in ((-14, -3), (-14, 3), (14, -3), (14, 3), (-3, -2), (3, 2))]), INK, solid=False)
    if e in ('miedo',): p.pens([[(507, 300), (511, 316), (507, 326), (502, 318), (505, 306)]], (.8, 1.8, .8))
    p.R, p.amp = 60, 1.0; p.clip_ = old
def hairback(p):
    for i, (A, B) in enumerate((([(300, 210), (272, 290), (274, 360), (256, 412)], [(340, 230), (322, 320), (306, 372), (256, 412)]), ([(310, 260), (290, 340), (296, 396), (282, 442)], [(350, 280), (340, 360), (322, 412), (282, 442)]), ([(560, 230), (590, 300), (588, 372), (616, 420)], [(500, 250), (530, 340), (560, 396), (616, 420)]), ([(560, 260), (580, 340), (572, 404), (590, 452)], [(490, 280), (520, 370), (548, 424), (590, 452)]), ([(540, 280), (560, 350), (548, 416), (556, 470)], [(480, 300), (500, 390), (520, 440), (556, 470)]), ([(520, 300), (532, 380), (522, 430), (520, 474)], [(470, 320), (484, 400), (498, 446), (520, 474)]))): lock(p, A, B, 40 + i, 6, shine=None, tone=.44, dark=1.5)
def hairfront(p):
    Q = lambda t: (474 + 8 * t, 94 + 82 * t)
    m = p.fill([(300, 262), (284, 190), (338, 108), (420, 80), (520, 88), (568, 132), (588, 210), (580, 300), (540, 300), (530, 240), (480, 180), (400, 190), (330, 230)], PAPER); p.dots(m, HT)
    lock(p, [Q(.3), (520, 106), (556, 146), (578, 204), (578, 256), (562, 316)], [Q(1), (508, 180), (532, 208), (546, 244), (554, 282), (562, 316)], 3, 8, shine=(.34, .52))
    lock(p, [Q(0), (520, 86), (568, 126), (594, 200), (592, 284), (570, 350)], [Q(.5), (524, 124), (560, 164), (578, 218), (580, 284), (570, 350)], 4, 7, shine=(.36, .52))
    for i, (A, B) in enumerate((
        ([Q(0), (418, 78), (338, 106), (288, 176), (274, 290), (298, 388)], [Q(.35), (420, 104), (356, 142), (320, 212), (306, 304), (298, 388)]),
        ([Q(.12), (420, 92), (352, 128), (310, 196), (302, 262), (318, 330)], [Q(.5), (428, 126), (382, 166), (348, 228), (334, 284), (318, 330)]),
        ([Q(.28), (430, 108), (378, 148), (342, 206), (334, 258), (345, 312)], [Q(.7), (442, 142), (410, 180), (382, 230), (364, 276), (345, 312)]),
        ([Q(.48), (442, 128), (406, 164), (378, 210), (372, 250), (386, 294)], [Q(.86), (458, 160), (434, 192), (416, 234), (404, 266), (386, 294)]),
        ([Q(.66), (458, 148), (432, 180), (413, 216), (411, 246), (431, 277)], [Q(1), (472, 190), (458, 214), (447, 238), (443, 258), (431, 277)]))): lock(p, A, B, 10 + i, 6, shine=(.36, .55))
    lock(p, [Q(.6), (504, 160), (528, 206), (533, 252), (518, 302)], [Q(1), (494, 200), (508, 228), (515, 258), (518, 302)], 21, 4, shine=(.40, .56)); lock(p, [(530, 226), (546, 290), (540, 356), (518, 420)], [(520, 240), (531, 292), (528, 352), (518, 420)], 22, 2, shine=None)
    lock(p, [(456, 92), (452, 74), (466, 60), (492, 58)], [(478, 92), (474, 80), (478, 68), (492, 58)], 30, 2, w=2.0, shine=None, tone=.44)
    p.pens([[(480, 90), (490, 78), (508, 74)], [(552, 112), (580, 128), (598, 156)], [(576, 148), (596, 172), (604, 200)], [(300, 150), (276, 178), (262, 214)], [(282, 206), (264, 236), (260, 266)], [(400, 80), (380, 78), (362, 84)]], (1.8, 1.8, .3), solid=True)
def bgra(p): i, a = inked(p); return np.dstack([i[..., ::-1], a]), cv2.resize(p.d, (p.W, p.H), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    import time; t = time.time(); L = []
    for q in (sys.argv[1] if len(sys.argv) > 1 else 'n').split(','):
        e, *v = q.split(':'); im, d = bgra(draw(e, 'talk' in v, 'blink' in v)); a = im[..., 3:] / 255.; L.append((im[..., :3] * a + np.array([188, 200, 206.]) * (1 - a)).astype(np.uint8))
    cv2.imwrite('/tmp/v.png', np.hstack(L)); print(round(time.time() - t, 1))
