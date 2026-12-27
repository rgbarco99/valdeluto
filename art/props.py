"""props.py - Larger furniture and set dressing built on top of kit.py."""
from kit import *
import numpy as np
def multi(name, boxes, mats):
    """Thousands of small boxes in a single mesh. boxes: (x, y, z, w, d, h, material index, tilt)."""
    V, F, MI = [], [], []
    for x, y, z, w, d, h, m, t in boxes:
        b = len(V); s = math.tan(t)
        for zz in (0, h):
            for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)): V.append((x + dx + s * zz, y + dy, z + zz))
        F += [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]; MI += [m] * 6
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(q) for q in mats]; me.polygons.foreach_set('material_index', MI); me.update(); return link(bpy.data.objects.new(name, me))
def books(x0, x1, y, z, h, r, d=.2, full=.96):
    B, x = [], x0
    while x < x1 - .03:
        if r.random() > full: x += .05 + r.random() * .12; continue
        w = .022 + r.random() * .035; hh = h * (.62 + r.random() * .32); m = r.choice((0, 1, 1, 2, 2, 3)); t = .16 if r.random() < .05 else 0; B.append((x + w / 2, y, z, w - .003, d * (.8 + r.random() * .2), hh, m, t))
        for q in (.18, .74, .8): B.append((x + w / 2, y - .001, z + hh * q, w - .002, d * 1.01, .006 if q > .2 else .012, 4 if m != 3 else 2, 0)) if t == 0 else None
        x += w + (.05 if t else 0)
    return B
def bookcase(x=0, y=0, z=0, rot=0, w=1.2, h=2.4, n=6, seed=1):
    def b():
        wd = woodd(); r = random.Random(seed); d = .32; box(0, .02, 0, w, .02, h, mat('black', .01), 0)
        for sx in (-1, 1): box(sx * (w / 2 - .03), -d / 2, 0, .06, d, h, wd); box(sx * (w / 2 - .03), -d - .005, .1, .035, .02, h - .25, wood(), .008)
        box(0, -d / 2, 0, w, d + .04, .12, wd, .012); box(0, -d / 2, h, w + .08, d + .08, .05, wd, .015); box(0, -d / 2, h + .05, w + .02, d + .02, .05, wood(), .015); B = []; s = (h - .14) / n
        for i in range(n): zz = .12 + i * s; box(0, -d / 2 + .02, zz, w - .1, d - .05, .028, wood(), .004); B += books(-w / 2 + .07, w / 2 - .07, -.15, zz + .028, s - .05, r)
        multi('books', B, [mat('bk0', .05), mat('bk1', .16), mat('bk2', .42), mat('bk3', .82), mat('bk4', .7)])
    return group(b, x, y, z, rot)
def table(x=0, y=0, z=0, rot=0, w=1.2, d=.7, h=.76, m=None, drawers=0):
    def b():
        wd = m or wood(); box(0, 0, h - .035, w, d, .035, wd, .012); box(0, 0, h - .13, w - .1, d - .1, .095, woodd())
        for sx in (-1, 1):
            for sy in (-1, 1): lathe(sx * (w / 2 - .08), sy * (d / 2 - .08), 0, [(r, q / .45 * (h - .05)) for r, q in LEG], wd, 12, scale=1)
        for i in range(drawers): q = (i - (drawers - 1) / 2) * (w - .2) / drawers; panel(q, -d / 2 + .05, h - .125, (w - .24) / drawers, .085, wd, .012, .012); lathe(q, -d / 2 + .02, h - .08, [(.008, 0), (.015, .012), (.002, .02)], brass(), 10, 'Y').rotation_euler = (pi / 2, 0, 0)
    return group(b, x, y, z, rot)
def desk(x=0, y=0, z=0, rot=0):
    def b():
        w, d = wood(), woodd(); box(0, 0, .74, 1.7, .85, .045, w, .015); box(0, 0, .786, 1.4, .6, .004, mat('blot', .12), 0)
        for sx in (-1, 1): box(sx * .58, 0, .06, .46, .74, .68, d, .008); [panel(sx * .58, -.37, .1 + i * .21, .4, .19, w, .014, .02) for i in range(3)]; [lathe(sx * .58, -.4, .195 + i * .21, [(.01, 0), (.018, .014), (.002, .024)], brass(), 10, 'Y').__setattr__('rotation_euler', (pi / 2, 0, 0)) for i in range(3)]; box(sx * .58, 0, 0, .5, .78, .06, w, .01)
        box(0, .33, .3, .72, .03, .44, d)
        r = random.Random(3)
        for i in range(7): o = box(-.35 + r.random() * .5, -.1 + r.random() * .25, .791 + i * .0015, .2, .28, .0012, mat('pp', .92), 0, r.random() * 1.2 - .6)
        lathe(.45, .15, .79, [(.04, 0), (.045, .01), (.03, .05), (.012, .055)], mat('inkpot', .03, rough=.2), 16); tube([(.45, .15, .84), (.5, .18, .95), (.56, .2, 1.04)], .004, mat('quill', .85))
    return group(b, x, y, z, rot)
def lamp(x=0, y=0, z=0, h=1.55, e=30, r=.22, lit=True):
    br = brass(); lathe(x, y, z, [(.15 * min(1, h), 0), (.16 * min(1, h), .02), (.05, .05), (.016, .1), (.016, h * .45), (.03, h * .47), (.016, h * .5), (.016, h)], br, 20)
    lathe(x, y, z + h - .05, [(r, 0), (r * .55, .24), (r * .53, .24), (r * .97, 0), (r, 0)], emit('shade', 3.2) if lit else mat('shade0', .8), 28)
    for i in range(20): a = i * pi / 10; tube([(x + math.cos(a) * r, y + math.sin(a) * r, z + h - .05), (x + math.cos(a) * r, y + math.sin(a) * r, z + h - .1)], .006, br, 6)
    if lit: light(x, y, z + h + .02, e, .05)
def bed(x=0, y=0, z=0, rot=0, w=1.0, L=2.0, iron_=False, seed=1):
    def b():
        wd = iron() if iron_ else wood()
        if iron_:
            for yy, hh in ((L / 2, 1.15), (-L / 2, .8)):
                for sx in (-1, 1): lathe(sx * w / 2, yy, 0, [(.022, 0), (.022, hh), (.04, hh + .02), (.03, hh + .06), (.002, hh + .08)], wd, 12)
                tube([(-w / 2, yy, hh * .92), (0, yy, hh * 1.06), (w / 2, yy, hh * .92)], .018, wd); tube([(-w / 2, yy, hh * .5), (w / 2, yy, hh * .5)], .014, wd); [tube([(-w / 2 + w * i / 7, yy, hh * .5), (-w / 2 + w * i / 7, yy, hh * .95)], .009, wd) for i in range(1, 7)]
        else:
            head = [(-w / 2 - .05, 0), (w / 2 + .05, 0), (w / 2 + .05, 1.0), (w * .3, 1.12), (w * .16, 1.3), (0, 1.36), (-w * .16, 1.3), (-w * .3, 1.12), (-w / 2 - .05, 1.0)]; prism(head, .06, wd, (0, L / 2, 0), bevel=.012); panel(0, L / 2, .45, w * .8, .52, woodd(), .015, .06); box(0, -L / 2, 0, w + .1, .06, .6, wd, .012); panel(0, -L / 2 - .03, .12, w * .85, .4, woodd(), .012)
        box(0, 0, .22, w, L, .1, wd); cushion(0, 0, .3, w, L - .06, .2, linen())
        n, m = 40, 46; r = random.Random(seed); V, F = [], []; ph = r.random() * 6
        for j in range(m + 1):
            for i in range(n + 1):
                u = (i / n - .5) * 2; v_ = j / m; X = u * (w / 2 + .16); drop = max(0, abs(u) * (w / 2 + .16) - w / 2 + .02); Y = -L / 2 - .02 + v_ * L * .74
                V.append((X - (.6 * drop if u > 0 else -.6 * drop), Y, .53 - drop * 2.0 + .018 * math.sin(X * 11 + Y * 7 + ph) * math.sin(Y * 9) + .012 * math.sin(X * 23 - Y * 15) + (.03 if v_ > .93 else 0)))
        for j in range(m):
            for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
        o = obj('blanket', V, F, mat('blanket', .55), smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = .02
        for q in ((-.24, .24) if w > 1.2 else (0,)): p = cushion(q * w * 1.0, L / 2 - .25, .48, .58 if w <= 1.2 else w * .42, .38, .15, linen()); p.rotation_euler = (.12, .04, .05)
    return group(b, x, y, z, rot)
def wardrobe(x=0, y=0, z=0, rot=0, w=1.2, h=2.1):
    def b():
        wd, d = wood(), woodd(); box(0, 0, 0, w, .55, .12, d, .012); box(0, 0, .12, w - .06, .5, h - .3, wd); [panel(s * w * .235, -.25, .2, w * .43, h - .46, wd, .016, .06) for s in (-1, 1)]; box(0, 0, h - .18, w + .04, .58, .05, d, .015); prism([(-w / 2, 0), (w / 2, 0), (w * .3, .1), (0, .2), (-w * .3, .1)], .06, wd, (0, -.27, h - .13)); [lathe(s * .03, -.3, 1.05, [(.01, 0), (.018, .014), (.002, .024)], brass(), 10, 'Y').__setattr__('rotation_euler', (pi / 2, 0, 0)) for s in (-1, 1)]
    return group(b, x, y, z, rot)
def fireplace(x=0, y=0, z=0, rot=0, lit=True):
    def b():
        s = mat('marble', .7, 'stone', .35, .35); d = mat('soot', .02); box(0, .05, 0, 1.9, .5, .06, s, .01)
        for q in (-1, 1): box(q * .72, 0, .06, .3, .34, 1.02, s, .01); panel(q * .72, -.17, .14, .24, .82, s, .016, .035)
        box(0, 0, 1.08, 1.78, .36, .17, s, .012); panel(0, -.18, 1.09, 1.1, .14, s, .012, .02); box(0, -.03, 1.25, 2.0, .48, .06, s, .018); box(0, .12, .06, 1.14, .1, 1.02, d, 0); [box(q * .56, 0, .06, .02, .3, 1.02, d, 0) for q in (-1, 1)]
        for i, (px, a) in enumerate(((-.16, .2), (.12, -.15), (0, .05))): o = lathe(px - .24, -.02 - .03 * i, .13 + .06 * (i == 2), [(.05, 0), (.055, .03), (.05, .5), (.045, .52)], woodd(), 10, 'X'); o.rotation_euler[2] = a
        for i in range(6): tube([(-.36 + i * .144, -.13, .07), (-.36 + i * .144, -.13, .28)], .009, iron())
        if lit:
            r = random.Random(4)
            for i in range(15): q = -.3 + i * .043; hh = .16 + r.random() * .3 * (1 - abs(q) * 1.6); lathe(q, -.02 + r.random() * .05, .16, [(.001, 0), (.03, .03), (.026, hh * .4), (.012, hh * .75), (.0005, hh)], emit('fire', 9), 8)
            light(0, -.12, .42, 70, .12)
    return group(b, x, y, z, rot)
def sofa(x=0, y=0, z=0, rot=0, w=1.9):
    def b():
        u = mat('velvet2', .24); cushion(0, 0, .1, w, .8, .22, u); [cushion((i - .5) * (w - .4) / 2 * 1.0, -.05, .3, (w - .36) / 2, .66, .16, u) for i in (0, 1)]
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, .5), (w * .3, .56), (0, .68), (-w * .3, .56), (-w / 2, .5)]; o = prism(pts, .16, u, (0, .26, .3), bevel=.05); o.modifiers['b'].segments = 4; o.rotation_euler[0] = -.12
        for s in (-1, 1): cushion(s * (w / 2 - .06), -.04, .12, .2, .78, .5, u); lathe(s * (w / 2 - .06), -.42, .6, [(.11, 0), (.11, .72)], u, 16, 'Y'); [lathe(s * (w / 2 - .1), q, 0, [(.02, 0), (.035, .03), (.02, .07), (.03, .12)], wood(), 10) for q in (-.32, .3)]
        tube([(-w / 2, .16, .84), (-w * .3, .15, .91), (0, .14, 1.02), (w * .3, .15, .91), (w / 2, .16, .84)], .022, wood())
    return group(b, x, y, z, rot)
def piano(x=0, y=0, z=0, rot=0):
    """Baby grand with open lid."""
    def b():
        k = mat('lacquer', .015, rough=.08); out = [(-.74, 0), (.74, 0), (.74, .5), (.7, 1.0), (.42, 1.35), (.2, 1.75), (-.2, 1.95), (-.6, 1.85), (-.74, 1.6)]
        prism(out, .3, k, (0, 0, .62), 'XY', .012); li = prism([(p[0] + .74, p[1]) for p in out if p[1] > 0 or 1], .02, k, (-.74, .0, .94), 'XY', .004); li.rotation_euler = (0, -.75, 0)
        box(0, -.12, .6, 1.5, .28, .12, k, .01); [box(s * .75, -.1, .62, .07, .34, .28, k, .015) for s in (-1, 1)]; B = [(-.66 + i * .0254, -.13, .722, .0236, .15, .018, 0, 0) for i in range(52)]; B += [(-.647 + i * .0254, -.1, .735, .013, .09, .016, 1, 0) for i in range(51) if i % 7 not in (1, 4)]; multi('keys', B, [mat('ivory', .92), mat('black', .01)])
        box(0, .03, .92, .7, .02, .22, k).rotation_euler[0] = -.25; [box(q, -.0, .95, .2, .004, .24, mat('pp', .92), 0, .06).__setattr__('rotation_euler', (-.25, 0, .05)) for q in (-.12, .1)]; tube([(.5, .5, .92), (.2, .5, 1.5)], .012, k); [lathe(a, q, 0, [(.03, 0), (.045, .04), (.03, .1), (.05, .3), (.06, .62)], k, 16) for a, q in ((-.62, .12), (.62, .12), (-.35, 1.6))]; tube([(0, .1, .62), (0, .1, .12), (0, .0, .08)], .025, k)
        cushion(0, -.62, .46, .6, .34, .08, velvet()); [lathe(a, q, 0, [(.018, 0), (.026, .1), (.02, .46)], k, 10) for a in (-.24, .24) for q in (-.74, -.5)]
    return group(b, x, y, z, rot)
def barrel(x, y, z=0, r=.42, h=1.0, side=False, s=1):
    def b():
        lathe(0, 0, 0, [(r * .8, 0), (r * .94, h * .2), (r, h * .5), (r * .94, h * .8), (r * .8, h), (r * .76, h), (r * .76, h - .04), (.001, h - .04)], mat('stave', .34, 'wood', .8), 28); [lathe(0, 0, h * q, [(r * (k + .012), 0), (r * (k + .02), .02), (r * (k + .012), .045), (r * k, .045), (r * (k + .012), 0)], iron(), 28) for q, k in ((.06, .84), (.26, .955), (.7, .955), (.9, .84))]; [box(0, 0, 0, .008, .008, h * .96, mat('black', .01), 0).__setattr__('location', (math.cos(a) * r * .99, math.sin(a) * r * .99, .02)) for a in ()]
    g = group(b, x, y, z, 0, s)
    if side: g.rotation_euler = (pi / 2, 0, 0); g.location = (x, y + h / 2, z + r)
    return g
def crate(x, y, z=0, s=.6, rot=0):
    def b():
        m = woodl(); box(0, 0, 0, s * .94, s * .94, s * .94, woodd(), 0)
        for i in range(4): q = (i - 1.5) * s / 4; [box(q, sy * s / 2 * .97, 0, s / 4 - .012, .02, s, m, .003) for sy in (-1, 1)]; [box(sx * s / 2 * .97, q, 0, .02, s / 4 - .012, s, m, .003) for sx in (-1, 1)]; box(q, 0, s - .01, s / 4 - .012, s, .02, m, .003)
        for zz in (.02, s - .1): box(0, -s / 2 - .01, zz, s, .02, .08, m, .003)
    return group(b, x, y, z, rot)
def tub(x=0, y=0, z=0, rot=0, water_=False):
    def b():
        e = mat('enamel', .93, rough=.2); V, F = [], []; pr = [(.55, 0), (.72, .06), (.8, .2), (.84, .42), (.9, .5), (.92, .52), (.9, .54), (.83, .5), (.78, .4), (.72, .15), (.5, .08), (.001, .07)]; o = lathe(0, 0, .14, pr, e, 40); o.scale = (1.0, .48, 1)
        [tube([(sx * .55, sy * .22, .2), (sx * .66, sy * .3, .12), (sx * .62, sy * .3, .02), (sx * .7, sy * .33, 0)], .028, iron()) for sx in (-1, 1) for sy in (-1, 1)]; tube([(.98, .1, 0), (.98, .1, .95), (.86, .1, 1.0), (.74, .1, .92)], .02, brass()); [lathe(.98, q, .8, [(.02, 0), (.045, .01), (.045, .03), (.01, .04)], brass(), 12, 'Y') for q in (.02, .14)]
        if water_: o = lathe(0, 0, .52, [(.8, 0), (.001, .002)], mat('bwater', .02, rough=.05), 40); o.scale = (1, .48, 1)
    return group(b, x, y, z, rot)
def bucket(x, y, z=0, tip=False):
    def b():
        lathe(0, 0, 0, [(.1, 0), (.14, .27), (.15, .28), (.14, .275), (.1, .02), (.001, .02)], mat('zinc', .5, rough=.35), 24); tube([(-.14, 0, .27), (-.12, .1, .33), (0, .15, .36), (.12, .1, .33), (.14, 0, .27)], .005, iron())
    g = group(b, x, y, z)
    if tip: g.rotation_euler = (pi, 0, .4); g.location[2] = .28
    return g
def pew(x=0, y=0, z=0, rot=0, w=2.0):
    def b():
        m, d = wood(), woodd(); box(0, 0, .42, w, .38, .04, m, .008); o = box(0, .2, .42, w, .035, .52, m, .008); o.rotation_euler[0] = -.12; box(0, .27, .93, w + .02, .09, .04, d, .012); [panel(-w / 2 + w / 3 * (i + .5), .19, .5, w / 3 - .06, .36, d, .006, .03) for i in range(3)]
        for s in (-1, 1): prism([(-.24, 0), (.26, 0), (.28, .5), (.33, .98), (.26, 1.04), (.18, .96), (.14, .55), (-.2, .5), (-.24, .44)], .05, d, (s * w / 2 - .025, 0, 0), 'YZ', .008)
        box(0, -.42, .12, w, .16, .03, d); box(0, .42, .1, .001, .001, .001, d, 0)
    return group(b, x, y, z, rot)
def altar(x=0, y=0, z=0):
    def b():
        s = mat('marble', .7, 'stone', .35, .35); g = mat('gilt', .6, rough=.35)
        for i in range(2): box(0, -.3 + i * .15, i * .15, 3.4 - i * .5, 2.0 - i * .4, .15, s, .012)
        box(0, .1, .3, 1.9, .7, .92, s, .01); [panel(q * .6, -.25, .4, .54, .7, s, .016, .06) for q in (-1, 0, 1)]; box(0, .1, 1.22, 2.1, .82, .07, linen(), .01); box(0, -.315, .92, 1.5, .012, .3, linen(), 0)
        [candle(q * .2 + .28 * (1 if q > 0 else -1), .2, 1.29, .34 - .05 * abs(q), True, .016, 3) for q in (-3, -2, -1, 1, 2, 3)]
        # retable
        prism([(p[0], p[1]) for p in arch_pts(2.6, 3.3, True)], .12, woodd(), (0, .62, .3)); prism([(p[0], p[1]) for p in arch_pts(1.0, 2.3, True)], .02, mat('niche', .04), (0, .6, .9)); [lathe(q, .56, .5, [(.07, 0), (.09, .08), (.05, .14), (.055, 1.9), (.09, 2.0), (.08, 2.08)], g, 16) for q in (-1.1, -.68, .68, 1.1)]; [lathe(q, .56, 2.6, [(r * 2.4, h * 2.6) for r, h in FINIAL], g, 14) for q in (-1.1, 1.1)]
        crucifix(0, .5, 1.45, 1.35)
    return group(b, x, y, z)
def crucifix(x, y, z, h=1.0, figure=True, m=None):
    def b():
        w = m or wood(); box(0, 0, 0, h * .07, h * .05, h, w); box(0, 0, h * .66, h * .56, h * .05, h * .07, w)
        if figure:
            f = mat('christ', .85); tube([(0, -.05 * h, .86 * h), (.01 * h, -.07 * h, .7 * h), (-.015 * h, -.06 * h, .5 * h), (0.02 * h, -.09 * h, .32 * h), (0, -.05 * h, .1 * h)], .042 * h, f, 10, taper=lambda t: (.55, 1.1, 1.0, .85, .75, .5, .35)[min(6, int(t * 7))]); [tube([(s * .02 * h, -.06 * h, .74 * h), (s * .13 * h, -.055 * h, .71 * h), (s * .26 * h, -.04 * h, .73 * h)], .018 * h, f) for s in (-1, 1)]; lathe(-.02 * h, -.09 * h, .77 * h, [(.001, 0), (.036 * h, .03 * h), (.04 * h, .06 * h), (.001, .1 * h)], f, 14); box(0, -.075 * h, .42 * h, .11 * h, .07 * h, .07 * h, linen(), .01)
    return group(b, x, y, z)
def skeleton(x=0, y=0, z=0, rot=0, stand=True, sit=False, m=None):
    def b():
        f = m or mat('bone', .9); H = 1.5
        skull(0, 0, 1.44, 1.0, f); tube([(0, .02, 1.42), (0, .035, 1.2), (0, .02, 1.0), (0, .04, .86)], .018, f, 8, taper=lambda t: 1 + .3 * math.sin(t * 90))
        for i in range(8): zz = 1.33 - i * .043; w = .1 + .045 * math.sin((i + 1.4) / 9 * pi); [tube([(0, .05, zz), (s * w * .9, .05, zz - .01), (s * w, -.03, zz - .035), (s * w * .5, -.09, zz - .05), (s * .012, -.095, zz - .04)], .0075, f) for s in (-1, 1)]
        box(0, -.1, 1.06, .026, .012, .26, f, .004); [tube([(0, -.07, 1.36), (s * .1, -.05, 1.385), (s * .17, 0, 1.36)], .009, f) for s in (-1, 1)]; [tube([(s * .03, .06, .92), (s * .12, .02, .95), (s * .13, -.02, .86), (s * .06, -.04, .78), (0, -.03, .8)], .02, f) for s in (-1, 1)]
        for s in (-1, 1):
            tube([(s * .175, 0, 1.35), (s * .2, .01, 1.08)], .013, f); tube([(s * .2, .01, 1.07), (s * .215, -.02, .82)], .01, f); [tube([(s * .215, -.02, .81), (s * (.2 + q * .01), -.03, .72), (s * (.198 + q * .011), -.04, .65)], .004, f) for q in range(4)]
            tube([(s * .1, 0, .86), (s * .1, -.01, .46)], .018, f); lathe(s * .1, -.02, .44, [(.001, 0), (.028, .02), (.001, .05)], f, 10); tube([(s * .1, 0, .45), (s * .1, .01, .06)], .014, f); tube([(s * .1, .04, .03), (s * .11, -.06, .035), (s * .12, -.14, .015)], .02, f)
        if stand: tube([(0, .12, 0), (0, .12, 1.7), (0, .0, 1.72), (0, 0, 1.68)], .012, iron()); lathe(0, .1, 0, [(.22, 0), (.23, .02), (.03, .05)], iron(), 20)
    return group(b, x, y, z, rot)
def skull(x, y, z, s=1.0, m=None, rot=0):
    """Carved skull: cranium with sockets, nasal cavity, cheekbones, teeth and jaw."""
    def b():
        f = m or mat('bone', .9); k = mat('black', .01); bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=.1, location=(0, .02, .12)); o = bpy.context.object; o.data.materials.append(f)
        for v in o.data.vertices:
            c = v.co; X, Y, Z = c; 
            if Z < -.01: c.x *= 1 - .35 * min(1, -Z / .08); c.y = c.y * (1 - .1 * min(1, -Z / .08)) 
            if Y < 0 and Z < .02: c.y -= .012
            for sx in (-1, 1):
                d = math.hypot(X - sx * .036, (Z + .012) * 1.1)
                if Y < 0 and d < .032: c.y += .045 * (1 - (d / .032) ** 3)
            d = math.hypot(X * 1.5, Z + .05)
            if Y < 0 and d < .018: c.y += .03 * (1 - d / .018)
        for p in o.data.polygons: p.use_smooth = True
        [ellipsoid(sx * .036, -.052, .108, .026, .02, .025, k) for sx in (-1, 1)]; [tube([(sx * .03, -.085, .06), (sx * .06, -.062, .078), (sx * .084, .0, .09)], .011, f) for sx in (-1, 1)]; ellipsoid(0, -.074, .07, .01, .012, .016, k); box(0, -.06, .02, .064, .05, .03, f, .012); [box(-.026 + i * .0074, -.088 + abs(i - 3.5) * .0022, .008, .0062, .008, .016, f, .002) for i in range(8)]; [box(-.022 + i * .0074, -.084 + abs(i - 3) * .0022, -.009, .0062, .008, .014, f, .002) for i in range(7)]; tube([(-.066, .02, .05), (-.058, -.02, -.012), (-.025, -.075, -.026), (.025, -.075, -.026), (.058, -.02, -.012), (.066, .02, .05)], .014, f)
    return group(b, x, y, z, rot, s)
def ellipsoid(x, y, z, rx, ry, rz, m, seg=20):
    o = lathe(x, y, z, [(max(.0005, math.sin(a)), -math.cos(a)) for a in np.linspace(0, pi, 13)], m, seg); o.scale = (rx, ry, rz); return o
def grave(x, y, z=0, s=1, kind=0, rot=0, seed=1):
    def b():
        st = mat('gstone', .6, 'stone', .5, .25)
        if kind == 0: prism(arch_pts(.55, .95), .13, st, (0, 0, 0), bevel=.015); [box(0, -.004, .6 - i * .09, .32 - (i % 2) * .08, .01, .018, mat('cut', .05), 0) for i in range(4)]; box(0, .06, 0, .7, .3, .1, st, .015)
        elif kind == 1: box(0, 0, 0, .5, .4, .22, st, .02); box(0, 0, .22, .36, .28, .14, st, .02); box(0, 0, .36, .12, .1, .95, st, .015); box(0, 0, .92, .5, .1, .12, st, .015)
        else: box(0, 0, 0, .8, 1.7, .16, st, .02); box(0, 0, .16, .7, 1.6, .06, st, .02); crucifix(0, .75, .2, .8, False, iron())
    g = group(b, x, y, z, rot, s); g.rotation_euler = (random.Random(seed).uniform(-.08, .08), random.Random(seed + 5).uniform(-.07, .07), rot); return g
def foliage(name, pts, m, L=.12, w=.03, seed=1, droop=.4):
    """Leaf cards scattered on given (point, normal) pairs, one mesh."""
    r = random.Random(seed); V, F = [], []
    for p, n in pts:
        p = Vector(p); n = Vector(n); d = (n + Vector((r.random() - .5, r.random() - .5, r.random() - .5 - droop)) * 1.2).normalized(); s = d.cross(Vector((r.random() - .5, r.random() - .5, r.random()))).normalized() * w * (.6 + r.random() * .7); l = L * (.6 + r.random() * .8); b = len(V); V += [p, p + d * l * .45 + s, p + d * l, p + d * l * .45 - s]; F.append((b, b + 1, b + 2, b + 3))
    return obj(name, V, F, m)
def cypress(x, y, h=5, r=.7, seed=1):
    q = random.Random(seed); pts = []
    for i in range(int(2600 * h / 5)): t = q.random() ** .8; a = q.random() * 6.283; R = r * (math.sin(min(1, t * 1.02 + .08) * pi) ** .7) * (.75 + .3 * q.random()) * (1.15 - t * .5); pts.append(((x + math.cos(a) * R, y + math.sin(a) * R, .25 + t * h), (math.cos(a), math.sin(a), 1.4)))
    lathe(x, y, 0, [(.1, 0), (.07, .5), (.03, h * .8)], woodd(), 10); lathe(x, y, .3, [(.01, 0)] + [(max(.01, r * .72 * math.sin(min(1, t + .08) * pi) ** .7 * (1.1 - t * .5)), t * h * .97) for t in np.linspace(.02, .99, 12)], mat('cyp0', .02), 16); foliage('cyp', pts, mat('cyp', .1), .26, .045, seed, -.9)
def tree(x, y, h=4, seed=1):
    q = random.Random(seed); m = mat('bark', .1, 'wood', 1.5)
    def br(p, d, L, r, n):
        e = p + d * L; mid = p + d * L * .5 + Vector((q.random() - .5, q.random() - .5, q.random() - .5)) * L * .22; tube([p, mid, e], r, m, 8, taper=lambda t: 1 - .4 * t)
        if n: [br(e, (d + Vector((q.random() - .5, q.random() - .5, q.random() - .28)) * 1.5).normalized(), L * (.62 + q.random() * .2), r * .58, n - 1) for _ in range(3 if n > 2 else 2)]
    br(Vector((x, y, 0)), Vector((.05, 0, 1)), h * .36, .12, 5)
def grass(x0, x1, y0, y1, n, seed=1, L=.22, avoid=None):
    q = random.Random(seed); pts = []
    while len(pts) < n:
        cx, cy = q.uniform(x0, x1), q.uniform(y0, y1)
        if avoid and avoid(cx, cy): n -= 1; continue
        for i in range(7): pts.append(((cx + q.gauss(0, .05), cy + q.gauss(0, .05), 0), (q.gauss(0, .3), q.gauss(0, .3), 1)))
    return foliage('grass', pts, mat('grass', .2), L, .012, seed, -.5)
def ground(x0, x1, y0, y1, m, amp=.03, step=.35, f=None, z=0):
    from mathutils import noise
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step); V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z + amp * noise.noise(Vector((i * .33, j * .33, 1))) + (f(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) if f else 0)) for j in range(ny + 1) for i in range(nx + 1)]
    return obj('ground', V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, smooth=True)
def water(x0, x1, y0, y1, z=-.4, amp=.02, step=.09):
    """Black lake surface; its ripples catch the light as white brush strokes."""
    nx, ny = min(420, int((x1 - x0) / step)), min(420, int((y1 - y0) / step)); q = random.Random(2); W = [(q.uniform(-.6, .6), q.uniform(2, 9), q.uniform(0, 6), q.uniform(.3, 1)) for _ in range(9)]
    V = []
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; V.append((x, y, z + amp * sum(a * math.sin(k * (y + s * x) + p) for s, k, p, a in W) / 4))
    return obj('water', V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], mat('water', .012, rough=.07), smooth=True)
def rocks(pts, m=None, seed=1):
    from mathutils import noise
    m = m or mat('rock', .4, 'stone', .4, .15)
    for i, (x, y, r) in enumerate(pts):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, r * .15)); o = bpy.context.object; o.data.materials.append(m); o.scale = (1.2, 1, .75)
        for v in o.data.vertices: v.co *= 1 + .5 * noise.noise(v.co / r * 1.3 + Vector((i * 3.1 + seed, 0, 0)))
def stonewall(x0, x1, y, h, z=0, t=.35, rows=None, m=None, seed=1, hole=None, broken=0):
    q = random.Random(seed); rows = rows or max(1, int(h / .27)); hh = h / rows; mats = [mat(f'sw{i}', a, 'stone', .4, a * .45) for i, a in enumerate((.42, .52, .62))]; box((x0 + x1) / 2, y + .03, z, x1 - x0, t * .8, h * (1 - broken * .5), mat('mortar', .06), 0)
    for r in range(rows):
        x = x0 - q.random() * .3
        while x < x1:
            w = .32 + q.random() * .42; a, b = max(x, x0), min(x + w, x1); c = (a + b) / 2
            if b - a > .06 and not (hole and hole(c, z + (r + .5) * hh)) and not (broken and r / rows > 1 - broken * (.4 + .8 * q.random())): box(c, y, z + r * hh, b - a - .02, t + q.random() * .05, hh - .02, q.choice(mats), .025)
            x += w
def railing(x0, x1, y, z=0, h=.95):
    n = max(2, round((x1 - x0) / .16)); [tube([(x0 + (x1 - x0) * i / n, y, z), (x0 + (x1 - x0) * i / n, y, z + h)], .009 if i % 8 else .024, iron(), 6) for i in range(n + 1)]; tube([(x0, y, z + h), (x1, y, z + h)], .026, iron()); tube([(x0, y, z + .1), (x1, y, z + .1)], .012, iron())
def wheel(x, y, z, r=.4, m=None, rot=(pi / 2, 0, 0)):
    def b():
        k = m or iron(); tube([(math.cos(a) * r, math.sin(a) * r, 0) for a in np.linspace(0, 2 * pi, 28)], .03, k); [tube([(0, 0, 0), (math.cos(a) * r, math.sin(a) * r, 0)], .02, k) for a in np.arange(0, 6.2, pi / 3)]; lathe(0, 0, -.06, [(.07, 0), (.08, .06), (.05, .12), (.001, .13)], k, 16)
    g = group(b, x, y, z); g.rotation_euler = rot; return g
def boat(x, y, z=0, rot=0, L=3.2):
    def b():
        n, m = 26, 9; V = []; F = []
        for i in range(n + 1):
            t = i / n * 2 - 1; w = .62 * (1 - abs(t) ** 2.4) ** .6 + .02; k = .18 * abs(t) ** 2.5
            for j in range(m + 1): a = -pi / 2 + pi * j / m; V.append((t * L / 2, math.sin(a) * w, .5 + k - math.cos(a) ** .7 * .45))
        F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]; o = obj('hull', V, F, mat('hull', .4, 'woodx', .8)); o.modifiers.new('t', 'SOLIDIFY').thickness = .035
        for q in (-.7, .1, .9): box(q, 0, .36, .22, .95, .03, woodl(), .004)
        for s in (-1, 1): tube([(i, s * (.62 * (1 - abs(i / L * 2) ** 2.4) ** .6 + .02), .5 + .18 * abs(i / L * 2) ** 2.5) for i in np.linspace(-L / 2, L / 2, 16)], .022, woodd()); tube([(-.9, s * .5, .6), (.9, s * 1.0, .5)], .018, woodl())
        lathe(L * .3, 0, .4, [(.05, 0), (.06, .02), (.045, .03), (.045, .14), (.06, .16), (.02, .2)], iron(), 12)
    return group(b, x, y, z, rot)
def diving_suit(x, y, z=0, rot=0, s=1.0, hang=True):
    def b():
        cu = mat('copper', .5, rough=.28); cl = mat('canvas2', .42); k = mat('black', .01)
        ellipsoid(0, 0, 1.62, .19, .19, .2, cu, 32); lathe(0, 0, 1.38, [(.24, 0), (.25, .03), (.19, .08), (.17, .12)], cu, 28); [lathe(math.cos(a) * .225, math.sin(a) * .225, 1.41, [(.014, 0), (.014, .02)], brass(), 8) for a in np.arange(0, 6.2, .5236)]
        def port(a, r=.075):
            def q():
                o = lathe(0, -.17, 0, [(r, 0), (r * 1.25, .01), (r * 1.25, .04), (r, .05), (r, 0)], brass(), 24); o.rotation_euler = (pi / 2, 0, 0); o = lathe(0, -.185, 0, [(r, 0), (.001, .012)], mat('glass', .03, rough=.05), 24); o.rotation_euler = (pi / 2, 0, 0); [tube([(e, -.225, -r), (e, -.23, r)], .005, brass(), 6) for e in (-.03, 0, .03)]; [tube([(-r, -.225, e), (r, -.225, e)], .005, brass(), 6) for e in (-.03, .03)]
            group(q, 0, 0, 1.63, a)
        port(0); port(1.25, .055); port(-1.25, .055); tube([(0, .15, 1.75), (.1, .28, 1.9), (.35, .3, 1.7), (.5, .2, 1.2), (.45, .1, .5)], .022, k)
        import human
        h = human.Human('male', 'young', {}, muscle='max', pose={'upperarm01.L': [((0, 1, 0), .55)], 'upperarm01.R': [((0, 1, 0), -.55)]}); o = h.garment(lambda c, f: h.nw[f].mean() < .35, cl, .06, .03, fscale=5, smooth=10); sc = 1.42 / h.V[:13380, 2].max() * 1.13; o.scale = (sc,) * 3
        box(0, -.2, 1.05, .26, .05, .2, mat('lead', .2, rough=.5), .02); [box(q, -.09, 0, .15, .34, .12, mat('lead', .2, rough=.5), .03) for q in (-.13, .13)]; tube([(-.21, 0, .95), (0, -.2, .93), (.21, 0, .95), (0, .16, .95), (-.21, 0, .95)], .028, k)
        if hang: tube([(0, 0, 1.82), (0, 0, 2.6)], .012, woodl())
    return group(b, x, y, z, rot, s)
def bell(x, y, z, s=1.0, rot=(0, 0, 0)):
    def b():
        m = mat('bronze', .3, rough=.35); lathe(0, 0, 0, [(.5, 0), (.52, .03), (.5, .08), (.42, .2), (.34, .42), (.29, .66), (.25, .78), (.14, .86), (.001, .88)], m, 48); lathe(0, 0, 0, [(.48, .01), (.3, .4), (.2, .76), (.001, .8)], mat('black', .01), 40); [lathe(0, 0, q, [(r + .012, 0), (r + .02, .012), (r + .012, .024), (r, .024), (r + .012, 0)], m, 48) for q, r in ((.14, .462), (.2, .42), (.62, .3), (.68, .285))]; tube([(0, 0, .7), (.03, 0, .1)], .018, iron()); ellipsoid(.035, 0, .04, .07, .07, .09, iron()); [tube([(q * .06, 0, .85), (q * .1, 0, .98), (q * .02, 0, 1.03)], .025, m) for q in (-1, 1)]; box(0, 0, 1.0, .9, .2, .2, woodd(), .02)
        cr = mat('relief', .5, rough=.4); box(0, -.36, .36, .03, .03, .2, cr).rotation_euler[0] = .13; box(0, -.355, .47, .12, .03, .03, cr).rotation_euler[0] = .13
    g = group(b, x, y, z, 0, s); g.rotation_euler = rot; return g
def church(x=0, y=0, z=0, s=1.0, ruin=False, m=None, door_=True):
    """Village church seen from outside: bell tower on the left, nave, buttresses."""
    def b():
        st = m or mat('chst', .5, 'stone', .22, .2); d = mat('black', .01); rf = mat('tiles', .22, 'woody', .9)
        box(0, 0, 0, 2.4, 2.4, 7.2, st, .05); [box(0, 0, q, 2.6, 2.6, .16, st, .04) for q in (2.6, 5.0, 7.1)]; V = [(-1.4, -1.4, 7.26), (1.4, -1.4, 7.26), (1.4, 1.4, 7.26), (-1.4, 1.4, 7.26), (0, 0, 10.2)]; obj('spire', V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], rf); crucifix(0, 0, 10.1, .9, False, iron())
        for r_ in range(4): group(lambda: [prism(arch_pts(.62, 1.5), .06, d, (q, -1.23, 5.35), bevel=0) for q in (-.48, .48)], 0, 0, 0, r_ * pi / 2)
        bell(-.48, -.4, 5.5, .7); prism([(p[0] * 1.35, p[1] * 1.1) for p in arch_pts(1.0, 2.0)], .1, st, (0, -1.29, 0)); prism(arch_pts(1.0, 2.0), .06, woodd(), (0, -1.33, 0)); box(0, -1.35, 0, .02, .03, 1.9, d, 0); prism(arch_pts(.4, .9), .06, d, (0, -1.23, 3.4), bevel=0)
        box(4.7, .2, 0, 7.0, 3.6, 3.6, st, .05); V = [(1.1, -1.8, 3.6), (8.4, -1.8, 3.6), (8.4, 2.2, 3.6), (1.1, 2.2, 3.6), (1.1, .2, 5.4), (8.4, .2, 5.4)]; o = obj('roof', V, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], rf); o.modifiers.new('t', 'SOLIDIFY').thickness = .12
        for i in range(4): box(2.0 + i * 1.8, -1.75, 0, .4, .5, 2.9, st, .05); i < 3 and prism(arch_pts(.55, 1.6), .06, d, (2.9 + i * 1.8, -1.63, 1.2), bevel=0)
    return group(b, x, y, z, 0, s)
def spa(x=0, y=0, z=0, s=1.0, lit=True, rot=0):
    """The Balneario: long Second Empire facade with two towers and lit windows."""
    def b():
        st = mat('spast', .42); d = mat('spad', .03); e = emit('win', 2.2) if lit else d; rf = mat('slate', .08); q = random.Random(7)
        box(0, 0, 0, 18, 5, 6.4, st, .05); [box(0, -.05, zz, 18.3, 5.3, .16, st, .04) for zz in (.5, 3.2, 6.3)]; V = [(-9.2, -2.7, 6.45), (9.2, -2.7, 6.45), (9.2, 2.7, 6.45), (-9.2, 2.7, 6.45), (-8.6, -1.6, 8.7), (8.6, -1.6, 8.7), (8.6, 1.6, 8.7), (-8.6, 1.6, 8.7)]; obj('mans', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], rf)
        for i in range(-6, 7):
            if i == 0: continue
            for zz in (.95, 3.7): prism([(p[0] * 1.25, p[1] * 1.08) for p in arch_pts(.8, 1.8)], .08, mat('spatr', .7), (i * 1.3, -2.57, zz - .05)); prism(arch_pts(.8, 1.8), .05, e if q.random() < .5 else d, (i * 1.3, -2.6, zz), bevel=0); box(i * 1.3, -2.63, zz, .05, .04, 1.75, mat('spatr', .7), 0); box(i * 1.3, -2.63, zz + .95, .8, .04, .05, mat('spatr', .7), 0)
            if i % 2 == 0: box(i * 1.3, -2.1, 6.9, .7, .9, 1.1, rf, .04); prism(arch_pts(.45, .8), .05, e if q.random() < .4 else d, (i * 1.3, -2.58, 7.0), bevel=0)
        for sx in (-1, 1):
            lathe(sx * 9.3, -1.6, 0, [(1.5, 0), (1.5, 8.6), (1.75, 8.7), (1.75, 9.0), (.9, 11.4), (.05, 13.4), (.02, 14.4)], st, 24); lathe(sx * 9.3, -1.6, 9.0, [(1.78, 0), (.95, 2.4), (.08, 4.4), (.03, 5.5)], rf, 24)
            for zz in (1.2, 4.0, 6.7):
                for a in (-.55, .15, .8): X, Y = sx * 9.3 + math.sin(a) * 1.5, -1.6 - math.cos(a) * 1.5; o = prism(arch_pts(.55, 1.5), .06, e if q.random() < .45 else d, (X, Y, zz), bevel=0); o.rotation_euler[2] = a
        box(0, -2.9, 0, 3.2, 1.2, 3.1, st, .05); prism([(-1.9, 0), (1.9, 0), (0, 1.3)], .5, st, (0, -3.6, 3.1)); [lathe(sx * 1.35, -3.6, 0, [(.16, 0), (.18, .1), (.13, .2), (.12, 2.8), (.18, 2.95), (.2, 3.1)], st, 16) for sx in (-1, 1)]; prism(arch_pts(1.5, 2.6), .06, e, (0, -3.55, 0), bevel=0); box(0, -3.58, 0, .06, .05, 2.4, d, 0); [box(0, -3.9 - i * .35, 0, 3.6 + i * .3, .5, .45 - i * .15, st, .03) for i in range(3)]; prism([(-2.2, 0), (2.2, 0), (1.2, 1.4), (0, 2.1), (-1.2, 1.4)], .3, st, (0, -2.7, 6.45)); lathe(0, -2.75, 7.4, [(.5, 0), (.5, .06)], e, 24, 'Y').rotation_euler = (pi / 2, 0, 0)
    return group(b, x, y, z, rot, s)
