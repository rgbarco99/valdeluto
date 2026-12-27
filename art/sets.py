"""sets.py - Every location of the game. The same scene gives the explorable map (oblique ortho) and the dialogue backdrop (perspective).
Origin: centre of the front edge. x to the right, y towards the back wall."""
from props import *
P = 'p'
R = {}
def room(w, d, H=3.4, cam=None, **k):
    def deco(fn): R[fn.__name__] = dict(fn=fn, w=w, d=d, H=H, cam=cam or ((0, .3, 1.6), (0, d, 1.3), 24), **k); return fn
    return deco
def shell(w, d, H, mode, wall=None, wm=None, dado=1.05, floor='planks', sides=True, **k):
    H = 2.7 if mode == 'm' else H; wall_wainscot(-w / 2, w / 2, d, H, wall, wm, dado)
    if sides:
        for s in (-1, 1): side_wall(s * w / 2, 0, d, H, wall, wm, dado)
    if floor == 'planks': floor_planks(-w / 2, w / 2, 0, d, .17)
    elif floor == 'tiles': floor_tiles(-w / 2, w / 2, 0, d, k.get('s', .55), k.get('a', .8), k.get('b', .05))
    elif floor == 'stone': flags(-w / 2, w / 2, 0, d)
    if mode == 'm': lip(w, d, H)
    elif k.get('ceil', 1): box(0, d / 2, H, w, d, .1, mat('ceil', .5), 0)
def lip(w, d, H=2.7):
    k = mat('black', .01); box(0, -.2, .0, w + .8, .4, .14, k, 0); [box(s * (w / 2 + .17), d / 2 + .05, H - .02, .36, d + .5, .06, k, 0) for s in (-1, 1)]; box(0, d + .12, H - .02, w + .7, .22, .06, k, 0)
def flags(x0, x1, y0, y1, seed=2):
    q = random.Random(seed); ms = [mat(f'fl{i}', a, 'stone', .3, a * .5) for i, a in enumerate((.42, .52, .6))]; box((x0 + x1) / 2, (y0 + y1) / 2, -.08, x1 - x0, y1 - y0, .04, mat('black', .01), 0); y = y0
    while y < y1 - .01:
        h = min(.5 + q.random() * .3, y1 - y); x = x0 - q.random() * .4
        while x < x1: w = .5 + q.random() * .6; a, b = max(x, x0), min(x1, x + w); b - a > .05 and box((a + b) / 2, y + h / 2, -.05 + q.random() * .008, b - a - .025, h - .025, .05, q.choice(ms), .012); x += w
        y += h
def stone_walls(w, d, H, mode, floor=True):
    H = 2.7 if mode == 'm' else H; stonewall(-w / 2, w / 2, d + .17, H, seed=3)
    for s in (-1, 1): group(lambda: stonewall(-d / 2, d / 2, .17, H, seed=5 + s), s * w / 2, d / 2, 0, -s * pi / 2)
    if floor: flags(-w / 2, w / 2, 0, d)
    if mode == 'm': lip(w, d)
def rug(x, y, w, d, t=.28, s=.7, rot=0): group(lambda: (box(0, 0, 0, w, d, .01, mat('rug', .1), .004), box(0, 0, .003, w - .16, d - .16, .01, mat('rugb', .72), .002), box(0, 0, .006, w - .26, d - .26, .01, mat(f'rug{t}', t + .12, 'carpet', s * 1.5, .02), .002), [box(sx * (w / 2 + .03), -d / 2 + .02 + i * .05, 0, .08, .012, .006, linen(), 0) for sx in (-1, 1) for i in range(int(d / .05))]), x, y, 0, rot)
def sdoor(s, w, y): return door(s * w / 2, y, 0, -s * pi / 2)
def stairs_side(x, y, n=9, down=False, w=1.3):
    """Stairwell against the back wall, running along x."""
    st, d_ = wood(), woodd()
    for i in range(n): h = .19 * (i + 1); box(x + i * .27, y, 0, .28, w, h, d_, .004); box(x + i * .27 - .015, y, h, .31, w + .06, .035, st, .012); [lathe(x + i * .27 - .07 + q * .135, y - w / 2 + .05, h + .035, [(.02, 0), (.028, .03), (.014, .08), (.027, .22), (.015, .4), (.024, .66), (.018, .78 + q * .09)], st, 10) for q in (0, 1)]
    tube([(x - .2, y - w / 2 + .05, 1.0), (x + n * .27, y - w / 2 + .05, 1.0 + n * .19)], .045, st); lathe(x - .24, y - w / 2 + .05, 0, [(.09, 0), (.09, .2), (.06, .24), (.075, .34), (.05, .6), (.075, .86), (.06, .9), (.09, .95), (.09, 1.03), (.05, 1.07), (.085, 1.15), (.06, 1.23), (.01, 1.27)], st, 18)
def hatch_down(x, y, w=1.3, d=1.6):
    k = mat('black', .005); box(x, y, -.012, w, d, .02, k, 0); [box(x, y + d / 2 - .15 - i * .25, .004 - i * .001, w - .1, .2, .012, mat(f'st{i}', max(.02, .5 - i * .09)), .003) for i in range(6)]; [railing(x - w / 2, x + w / 2, y - d / 2, 0, .8)]; [group(lambda: railing(-d / 2, d / 2, 0, 0, .8), x + s * w / 2, y, 0, pi / 2) for s in (-1, 1)]
def sconce(x, y, z=1.9, lit=True): candelabra(x, y - .14, z, 1, lit, 1.0, pi / 2) if False else (box(x, y - .02, z - .05, .1, .04, .3, brass(), .02), tube([(x, y - .04, z), (x, y - .15, z - .03), (x, y - .16, z + .06)], .009, brass()), lathe(x, y - .16, z + .06, [(.008, 0), (.032, .012), (.016, .02), (.016, .05)], brass(), 14), candle(x, y - .16, z + .1, .13, lit, .011, 3.0))

@room(12, 7, 3.6, cam=((.9, .2, 1.55), (.7, 7, 1.62), 26), key=(-.5, 2.6, 2.9, 110))
def hall(m):
    shell(12, 7, 3.6, m); stairs_side(-5.0, 6.3, 12 if m == P else 9); clock(.75, 6.74); frame(2.1, 6.97, 1.62, .66, .92)
    rug(0, 3.2, 4.6, 2.9); table(2.1, 6.72, 0, 0, 1.05, .4, .8); candelabra(1.85, 6.7, .8, 2, True); phone(2.4, 6.7, .8); window(4.2, 7, 1.0, 1.05, 2.0 if m == P else 1.5); door(-.95, 7) ; sdoor(-1, 12, 3.4); sdoor(1, 12, 3.4)
    plaque(3.15, 6.98, 1.45); plant(5.4, 6.4); chair(-1.9, 6.45, 0, .1); bench(4.2, 6.6)
    if m == P: tube([(1.4, 3.2, 3.6), (1.4, 3.2, 2.9)], .012, iron()); candelabra(1.4, 3.2, 2.62, 6, True, 1.5)
    else: umbrella(5.5, .6); plant(-5.4, .7)
def phone(x, y, z):
    k = mat('bak', .02, rough=.2); box(x, y, z, .2, .17, .05, k, .015); prism([(-.08, 0), (.08, 0), (.05, .08), (-.05, .08)], .1, k, (x, y - .05, z + .05)); tube([(x - .13, y, z + .16), (x - .1, y, z + .18), (x + .1, y, z + .18), (x + .13, y, z + .16)], .018, k); lathe(x, y - .06, z + .09, [(.045, 0), (.045, .008)], mat('dial', .9), 18, 'Y').rotation_euler = (pi / 2, 0, 0)
def plaque(x, y, z): box(x, y, z, .6, .03, .4, brass(), .01); [box(x, y - .018, z + .07 + i * .055, .44 - (i % 3) * .08, .006, .014, mat('cut', .05), 0) for i in range(5)]
def plant(x, y, s=1):
    lathe(x, y, 0, [(.2, 0), (.22, .03), (.12, .1), (.24, .35), (.27, .5), (.2, .66), (.22, .7)], mat('pot', .3, rough=.4), 24); q = random.Random(2)
    for i in range(30): a = q.random() * 6.3; r = .3 + q.random() * .35; o = tube([(x, y, .65), (x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, 1.15 + q.random() * .4), (x + math.cos(a) * r, y + math.sin(a) * r, .95 + q.random() * .5)], .024, mat('leaf', .16), 6, taper=lambda t: 1.15 - t)
def bench(x, y, w=1.3, rot=0): group(lambda: (cushion(0, 0, .36, w, .42, .1, velvet()), box(0, 0, .3, w, .42, .06, wood()), [lathe(sx * (w / 2 - .06), sy * .15, 0, [(r, h * .7) for r, h in LEG], wood(), 12) for sx in (-1, 1) for sy in (-1, 1)]), x, y, 0, rot)
def umbrella(x, y): lathe(x, y, 0, [(.13, 0), (.15, .02), (.12, .06), (.14, .5), (.13, .5), (.11, .07), (.001, .07)], brass(), 20); tube([(x, y, .1), (x + .05, y, .85), (x + .1, y, .92), (x + .13, y, .86)], .016, mat('black', .01))

@room(11, 7.5, 3.8, cam=((.62, .25, 1.78), (-.05, 6.4, 1.0), 25), key=(0, 2.4, 2.5, 90))
def comedor(m):
    shell(11, 7.5, 3.8, m, floor='tiles'); frame(0, 7.47, 1.5, .9, 1.15 if m == P else .85); [window(x, 7.5, .95, 1.05, 2.3 if m == P else 1.5, curtains=m == P) for x in (-2.6, 2.6)]
    cloth_table(0, 1.6, 5.4); H = .78; china = mat('china', .92); sil = mat('silver', .7, rough=.2)
    for i in range(4):
        y = 2.05 + i * .95
        for s in (-1, 1): chair(s * 1.14, y, 0, -s * pi / 2 + (.12 if (i + s) % 3 == 0 else 0)); setting(s * .47, y, H, s)
    chair(0, 5.8, 0, 0); setting(0, 5.05, H, 0)
    for i in range(3): candelabra(0, 2.1 + i * 1.28, H, 2, True, 1.12)
    sideboard(0, 7.2); sdoor(1, 11, 3.2); [chair(x, 6.9, 0, .05 * x) for x in (-4.6, 4.6)]
    if m == P: tube([(0, 3.2, 3.8), (0, 3.2, 3.2)], .012, iron()); candelabra(0, 3.2, 2.8, 8, False, 2.0)
    else: plant(-4.9, .7)
def setting(x, y, H, s):
    c = mat('china', .92); lathe(x, y, H, [(.05, 0), (.08, .004), (.13, .016), (.132, .02), (.08, .01), (.001, .008)], c, 26); lathe(x, y, H + .012, [(.04, 0), (.06, .004), (.1, .014), (.06, .008), (.001, .007)], c, 26); [box(x, y + q * .17, H, .19, .014, .005, mat('silver', .7, rough=.2), .002) for q in (-1, 1)]; lathe(x - s * .2, y + .16, H, [(.032, 0), (.03, .004), (.005, .01), (.005, .07), (.03, .1), (.034, .14), (.029, .18), (.027, .18), (.03, .14), (.001, .09)], mat('crystal', .75, rough=.1), 16)
def cloth_table(x, y0, y1, hw=.72, H=.78):
    n, m = 220, 7; V, F, per = [], [], []
    for i in range(n):
        a, b = 2 * hw, y1 - y0; t = i / n * 2 * (a + b)
        per.append((-hw + t, y0, 0, -1) if t < a else (hw, y0 + t - a, 1, 0) if t < a + b else (hw - (t - a - b), y1, 0, 1) if t < 2 * a + b else (-hw, y1 - (t - 2 * a - b), -1, 0))
    for j in range(m + 1):
        k = j / m
        for i, (px, py, nx, ny) in enumerate(per): q = (.012 + .075 * k ** 1.3 * (.5 + .5 * math.sin(i * .63 + math.sin(i * .21)))) if j else 0; V.append((x + px + nx * q, py + ny * q, H - .48 * k))
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)] + [tuple(range(n))]; o = obj('cloth', V, F, linen(), smooth=True); o.modifiers.new('e', 'EDGE_SPLIT').split_angle = .9
    [lathe(x + s * .5, y, 0, [(r * 1.9, h * 1.65) for r, h in LEG], woodd(), 14) for s in (-1, 1) for y in (y0 + .3, (y0 + y1) / 2, y1 - .3)]
def sideboard(x, y, rot=0):
    def b():
        sil = mat('silver', .7, rough=.2); box(0, 0, .12, 1.5, .45, .72, wood(), .01); box(0, 0, .84, 1.62, .52, .04, woodd(), .012); [panel(i * .48, -.225, .18, .44, .6, wood(), .014, .05) for i in (-1, 0, 1)]; [lathe(i * .5, 0, .88, [(.07, 0), (.09, .02), (.05, .06), (.13, .18), (.12, .28), (.05, .34), (.06, .38)], sil, 22) for i in (-1, 1)]; [lathe(i * .13, .02, .88, [(.045, 0), (.05, .12), (.02, .2), (.018, .28)], mat('bottle', .04, rough=.12), 14) for i in (-1, 0, 1)]
    group(b, x, y, 0, rot)

@room(11, 7, 3.6, cam=((-.4, .2, 1.55), (.5, 7, 1.35), 25), key=(.8, 4.6, 2.0, 26))
def salon(m):
    shell(11, 7, 3.6, m); fireplace(1.0, 6.75); frame(1.0, 6.97, 1.7, .8, .8 if m == 'm' else 1.0); [candelabra(1.0 + s * .75, 6.72, 1.31, 2, True, .8) for s in (-1, 1)]; piano(-3.2, 3.5, 0, .5); lamp(-4.9, 6.2, 0, 1.55, 26); rug(1.0, 3.9, 4.2, 2.8, .36)
    armchair(-.65, 4.3, 0, .95); sofa(2.95, 3.9, 0, -1.35); table(1.05, 3.9, 0, 0, .95, .6, .46); teaset(1.05, 3.9, .46); window(-3.1, 7, .9, 1.2, 2.1 if m == P else 1.5, curtains=True if m == P else False); bookcase(4.4, 6.98, 0, 0, 1.4, 2.3); sdoor(1, 11, 3.0); gramophone(4.6, .9 if m == 'm' else 5.2); 
    if m == 'm': plant(-5.0, .7); chair(-1.6, 6.5, 0, -.2)
def teaset(x, y, z): c = mat('china', .92); lathe(x, y, z, [(.17, 0), (.18, .012), (.16, .012)], mat('silver', .7, rough=.2), 26); lathe(x, y + .02, z + .012, [(.03, 0), (.06, .03), (.055, .08), (.03, .1), (.008, .115), (.012, .13)], c, 18); [lathe(x + dx, y + dy, z + .012, [(.018, 0), (.034, .035), (.03, .035), (.001, .01)], c, 14) for dx, dy in ((-.1, -.06), (.1, -.05), (.02, -.11))]
def gramophone(x, y): table(x, y, 0, 0, .55, .5, .7); box(x, y, .7, .4, .4, .16, wood(), .015); lathe(x, y, .86, [(.15, 0), (.15, .01), (.02, .012)], mat('vinyl', .02, rough=.2), 28); o = lathe(x + .1, y + .12, .95, [(.012, 0), (.02, .1), (.05, .25), (.13, .38), (.24, .45), (.235, .455), (.12, .4), (.001, .2)], brass(), 28); o.rotation_euler = (.9, 0, .5)

@room(10, 6.5, 3.4, cam=((.4, .2, 1.6), (0, 6.5, 1.25), 24), key=(.3, 2.8, 2.6, 90))
def cocina(m):
    H = 2.7 if m == 'm' else 3.4; w = 10; wt = mat('wtile', .82); wallb = mat('lime', .78, 'stone', .25, .5)
    wall_wainscot(-5, 5, 6.5, H, wallb, wallb, 1.4); [side_wall(s * 5, 0, 6.5, H, wallb, wallb, 1.4) for s in (-1, 1)]; [box(-5 + .2 * (i + .5) + (j % 2) * .1, 6.49, .22 + j * .1, .19, .02, .09, wt, .004) for i in range(50) for j in range(12)]; floor_tiles(-5, 5, 0, 6.5, .42, .74, .16); lip(w, 6.5) if m == 'm' else None
    rng(-2.3, 6.05); shelf_pans(.6, 6.47, 1.75); table(.4, 3.1, 0, 0, 2.3, 1.1, .8, woodl()); bread(.4, 3.1, .8); sink(3.0, 6.15); cal(1.75, 6.46, 1.55); lift(4.25, 6.45); [barrel(-4.5, 5.6 - i * .9, 0, .32, .75) for i in range(2)]; crate(-4.5, 3.4, 0, .5, .2); [stool(x, y) for x, y in ((-.5, 2.2), (1.3, 2.25), (1.0, 4.0))]
    sdoor(-1, 10, 1.6); sdoor(1, 10, 1.6); hatch_down(3.3, 1.0) if m == 'm' else None; [ham(-.5 + i * .45, 6.0, 2.35) for i in range(3)] if m == P else None; lamp_oil(1.2, 3.3, .8)
def rng(x, y):
    k, br = iron(), brass(); box(x, y, .1, 2.0, .75, .75, k, .015); box(x, y, .85, 2.1, .82, .05, mat('steel', .3, rough=.3), .012); [panel(x + q, y - .375, .2, .52, .5, k, .014, .03) for q in (-.65, 0, .65)]; tube([(x - 1.0, y - .45, .82), (x + 1.0, y - .45, .82)], .014, br); [lathe(x + q, y - .04, .9, [(.13, 0), (.13, .008), (.05, .01)], iron(), 22) for q in (-.65, 0, .65)]; lathe(x - .65, y, .91, [(.15, 0), (.16, .02), (.16, .2), (.17, .21), (.15, .21), (.15, .03), (.001, .03)], mat('copper', .5, rough=.28), 26); lathe(x + .05, y, .91, [(.12, 0), (.15, .05), (.13, .14), (.05, .18), (.02, .2), (.02, .22)], mat('kettle', .08, rough=.3), 22); lathe(x + .65, y + .1, .9, [(.11, 0), (.11, 2.6)], k, 18); prism([(-1.1, 0), (1.1, 0), (.8, .5), (-.8, .5)], .75, mat('lime', .78, 'stone', .25, .5), (x, y - .4, 2.2)) if False else None; light(x - .3, y - .5, .55, 8, .05)
def shelf_pans(x, y, z): tube([(x - .9, y - .12, z + .3), (x + .9, y - .12, z + .3)], .012, iron()); [(lathe(x - .75 + i * .3, y - .14, z - .02 + (i % 2) * .05, [(.1 + (i % 3) * .02, 0), (.11 + (i % 3) * .02, .06), (.1 + (i % 3) * .02, .06), (.09, .01), (.001, .01)], mat('copper', .5, rough=.28) if i % 2 else iron(), 22, 'Y').__setattr__('rotation_euler', (pi / 2, 0, 0)), tube([(x - .75 + i * .3, y - .13, z + .06), (x - .75 + i * .3, y - .12, z + .3)], .008, iron())) for i in range(6)]; box(x, y - .12, z + .55, 1.9, .24, .03, wood()); [lathe(x - .8 + i * .2, y - .12, z + .58, [(.05, 0), (.06, .1), (.045, .14), (.05, .15), (.02, .17)], mat('jar', .75) if i % 2 else mat('jar2', .3), 16) for i in range(9)]
def bread(x, y, z): e = ellipsoid(x - .5, y, z + .07, .2, .13, .09, mat('loaf', .5, 'stone', .5, .2)); box(x - .5, y, z, .5, .32, .02, woodl(), .01); bundle(x + .55, y, z); o = box(x - .2, y - .1, z + .005, .26, .03, .004, mat('silver', .7, rough=.2), 0, .4)
def bundle(x, y, z, s=1): c = linen(); o = ellipsoid(x, y, z + .15 * s, .26 * s, .22 * s, .17 * s, c, 28); [setattr(v, 'co', v.co * (1 + .05 * math.sin(math.atan2(v.co.y, v.co.x) * 9))) for v in o.data.vertices]; [tube([(x, y, z + .3 * s), (x + dx * .14 * s, y - .03, z + (.42 if up else .32) * s), (x + dx * .17 * s, y - .04, z + .3 * s), (x, y - .01, z + .3 * s)], .022 * s, c) for dx in (-1, 1) for up in (1,)]; [tube([(x, y - .02, z + .3 * s), (x + dx * .1 * s, y - .12 * s, z + .2 * s)], .018 * s, c, taper=lambda t: 1 - .6 * t) for dx in (-1, 1)]
def sink(x, y): s = mat('marble', .7, 'stone', .35, .35); box(x, y, .55, 1.3, .55, .3, s, .02); box(x, y - .01, .852, 1.1, .4, .006, mat('black', .01), 0); [box(x + q * .5, y, 0, .12, .45, .55, s, .01) for q in (-1, 1)]; tube([(x, y + .25, .85), (x, y + .24, 1.15), (x, y + .08, 1.18), (x, y + .05, 1.08)], .018, brass())
def cal(x, y, z): box(x, y, z, .3, .015, .42, mat('pp', .92), .002); box(x, y - .008, z + .22, .24, .006, .16, mat('calp', .2), 0); [box(x - .1 + (i % 7) * .033, y - .009, z + .17 - (i // 7) * .035, .016, .004, .016, mat('cut', .05), 0) for i in range(31)]
def lift(x, y): d = wood(); box(x, y - .03, .55, .95, .1, 1.35, d, .012); box(x, y - .085, .66, .75, .02, 1.1, mat('black', .01), 0); [tube([(x + q, y - .1, .66), (x + q, y - .1, 1.76)], .012, mat('rope', .6)) for q in (-.2, .2)]; box(x, y - .12, .7, .74, .05, .4, woodl(), .008)
def stool(x, y): lathe(x, y, .42, [(.17, 0), (.18, .02), (.17, .045), (.001, .045)], woodl(), 22); [tube([(x + math.cos(a) * .1, y + math.sin(a) * .1, .43), (x + math.cos(a) * .18, y + math.sin(a) * .18, 0)], .017, woodl()) for a in (.5, 2.1, 3.7, 5.3)]
def ham(x, y, z): lathe(x, y, z - .55, [(.001, 0), (.09, .05), (.12, .16), (.09, .3), (.035, .45), (.03, .55)], mat('ham', .3), 18); tube([(x, y, z), (x, y, z + .8)], .005, mat('rope', .6))
def lamp_oil(x, y, z): lathe(x, y, z, [(.07, 0), (.08, .015), (.03, .04), (.07, .09), (.06, .13), (.03, .14)], brass(), 20); lathe(x, y, z + .14, [(.03, 0), (.055, .08), (.03, .2), (.028, .2), (.05, .08), (.028, 0)], emit('oil', 6), 20); light(x, y, z + .24, 22, .05)

@room(7.5, 5.5, 3.0, cam=((.2, .2, 1.5), (0, 5.5, 1.1), 24), key=(0, 2.4, 2.4, 60))
def servicio(m):
    pl = mat('lime2', .72, 'stone', .2, .5); shell(7.5, 5.5, 3.0, m, pl, mat('dado2', .3), .9); bed(-2.4, 4.2, 0, 0, .95, 1.95, True, 1); bed(2.2, 4.2, 0, 0, .95, 1.95, True, 4); crucifix(-2.4, 5.46, 1.75, .5); window(-.1, 5.5, 1.1, .8, 1.3); wardrobe(3.35, 2.4, 0, -pi / 2, 1.0, 1.9); table(-.1, 5.1, 0, 0, .7, .42, .74); candle(-.25, 5.05, .74, .16, True); basin(.12, 5.1, .74); rug(-.1, 3.1, 1.3, 1.8, .4); suitcase(2.2, 2.65); tinbox(-1.65, 3.2); chair(-3.2, 2.2, 0, .9); sdoor(-1, 7.5, 1.2)
def basin(x, y, z): c = mat('china', .92); lathe(x, y, z, [(.07, 0), (.15, .08), (.16, .085), (.14, .08), (.001, .015)], c, 26); lathe(x + .02, y + .02, z + .02, [(.05, 0), (.08, .1), (.045, .2), (.06, .26), (.05, .26), (.001, .1)], c, 20)
def suitcase(x, y, rot=.15): group(lambda: (box(0, 0, 0, .72, .46, .2, mat('lsuit', .28), .02), [box(q * .22, 0, -.001, .035, .47, .205, mat('strap', .06), .004) for q in (-1, 1)], tube([(-.08, -.24, .13), (0, -.29, .13), (.08, -.24, .13)], .012, mat('strap', .06)), [box(a * .34, b_ * .21, 0, .07, .07, .203, brass(), .01) for a in (-1, 1) for b_ in (-1, 1)]), x, y, 0, rot)
def tinbox(x, y): group(lambda: (box(0, 0, 0, .3, .22, .11, mat('tin', .55, rough=.3), .012), box(0, 0, .11, .31, .23, .03, mat('tin', .55, rough=.3), .01), tube([(-.1, -.12, .15), (0, -.02, .19), (.08, .02, .16), (.14, -.1, .15), (.2, -.22, .01)], .02, mat('red', rgb=(.62, .015, .02)))), x, y, 0, .3)

@room(9, 10, 5.0, cam=((0, .6, 1.6), (0, 10, 1.75), 27), key=(0, 4.6, 3.9, 210))
def capilla(m):
    H = 2.9 if m == 'm' else 5.0; stone_walls(9, 10, H, m); altar(0, 8.9); [pew(s * 1.75, 2.0 + i * 1.25, 0, 0, 2.2) for s in (-1, 1) for i in range(4)]; runner(0, 4.0, 1.0, 7.2)
    for s in (-1, 1):
        for y in (2.6, 5.4, 8.2): lathe(s * 3.75, y, 0, [(.34, 0), (.36, .1), (.28, .2), (.3, .28), (.22, .36), (.21, H - .8), (.28, H - .7), (.24, H - .62), (.34, H - .4), (.4, H - .2), (.4, H)], mat('col', .6, 'stone', .3, .3), 24)
        window(s * 3.0, 10.0, 1.5, .85, 2.2 if m == P else 1.2, pointed=True)
    if m == P: [ribs(y) for y in (2.6, 5.4, 8.2)]
    confessional(-4.0, 6.8, pi / 2); lectern(2.2, 7.1); votives(-2.5, 8.4); sdoor(-1, 9, 1.3)
def ribs(y): m = mat('col', .6, 'stone', .3, .3); [tube([(-3.75, y, 4.3), (-3.0, y, 5.6), (0, y, 6.6), (3.0, y, 5.6), (3.75, y, 4.3)], .11, m)]
def runner(x, y, w, d): box(x, y, 0, w, d, .012, mat('run', .08), .004); box(x, y, .004, w - .16, d, .012, mat('run2', .42, 'carpet', 1.3, .03), .002)
def confessional(x, y, rot=0):
    def b():
        w, d = wood(), woodd(); box(0, 0, 0, 2.0, .9, .12, d); [box(q, 0, .12, .07, .85, 2.0, w) for q in (-.97, -.35, .35, .97)]; box(0, .4, .12, 2.0, .05, 2.0, d); box(0, 0, 2.12, 2.1, .98, .08, d, .015); prism([(-1.0, 0), (1.0, 0), (.4, .22), (0, .42), (-.4, .22)], .06, w, (0, -.45, 2.2)); crucifix(0, -.42, 2.6, .35, False); curtain(.2, -.36, .14, .62, 1.85, 1, mat('drape', .16), 5, .5); [panel(q * .66, -.38, .12, .55, .9, w, .014, .05) for q in (-1, 1)]; [box(q * .66 + (i - 2) * .09, -.38, 1.05, .02, .02, .8, w, 0) for q in (-1, 1) for i in range(5)]; [box(q * .66, -.38, 1.1 + i * .13, .55, .02, .02, w, 0) for q in (-1, 1) for i in range(6)]
    group(b, x, y, 0, rot)
def lectern(x, y): lathe(x, y, 0, [(.2, 0), (.22, .04), (.06, .1), (.05, .9), (.1, 1.0)], wood(), 20); g = group(lambda: (box(0, 0, 0, .55, .4, .04, wood(), .01), [box(s * .12, 0, .04, .23, .32, .03, mat('pp', .92), .008) for s in (-1, 1)], [box(s * .12, .1 - i * .035, .071, .17, .006, .001, mat('cut', .05), 0) for s in (-1, 1) for i in range(7)]), x, y, 1.02); g.rotation_euler[0] = .4
def votives(x, y): box(x, y, .7, 1.0, .4, .04, iron(), .005); [tube([(x + a, y + b_, 0), (x + a, y + b_, .7)], .014, iron()) for a in (-.45, .45) for b_ in (-.15, .15)]; [candle(x - .4 + i * .1, y - .1 + (i % 2) * .16, .74, .07 + (i * 7 % 5) * .02, i % 4 != 1, .016, 1.0) for i in range(9)]

@room(15, 4.2, 3.2, cam=((1.0, .25, 1.55), (.6, 4.2, 1.42), 19), key=(.4, 1.6, 2.7, 60))
def pasillo(m):
    shell(15, 4.2, 3.2, m); xs = (-5.2, -2.4, .4, 3.2, 6.0); [door(x, 4.2) for x in xs]; [sconce(x + 1.4, 4.2, 1.85) for x in (-5.2, -2.4, .4, 3.2)]; runner2(.4, 2.0, 13.6, 1.3); [frame(x + 1.4, 4.18, 1.0 if False else 2.05, .5, .5) for x in ()]; table(-3.8, 3.9, 0, 0, .8, .32, .75); lathe(-3.8, 3.9, .75, [(.06, 0), (.08, .03), (.04, .08), (.09, .2), (.05, .3), (.07, .34)], mat('pot', .3, rough=.4), 20); chair(1.85, 3.8, 0, 0); plant(7.05, 3.7); stairs_top(-6.95, 1.6); (group(lambda: wall_wainscot(-7.5, 7.5, 0, 3.2), 0, 0, 0, pi) if m == P else None)
def runner2(x, y, w, d): box(x, y, 0, w, d, .012, mat('run', .08), .004); box(x, y, .004, w, d - .18, .012, mat('run2', .42, 'carpet', 1.3, .03), .002)
def stairs_top(x, y): box(x, y, -.012, 1.0, 1.6, .02, mat('black', .005), 0); [box(x + .4 - i * .2, y, .004 - i * .001, .16, 1.5, .012, mat(f'st{i}', max(.02, .5 - i * .1)), .003) for i in range(5)]; railing(x - .5, x + .5, y - .8, 0, .85); railing(x - .5, x + .5, y + .8, 0, .85)

@room(11, 7.5, 3.8, cam=((-1.2, .3, 1.5), (.9, 7.5, 1.35), 25), key=(-1.4, 3.4, 2.4, 70))
def biblioteca(m):
    shell(11, 7.5, 3.8, m); H = 2.5 if m == 'm' else 3.3; n = 6 if m == 'm' else 8; [bookcase(x, 7.48, 0, 0, 1.5, H, n, 3 + i) for i, x in enumerate((-4.6, -3.0, -1.4, 3.0, 4.6))]; window(.8, 7.5, .8, 1.2, 2.2 if m == P else 1.6, curtains=False); [bookcase(-5.48, y, 0, pi / 2, 1.5, H, n, 20 + int(y)) for y in (5.9, 4.3)]
    armchair(.2, 4.0, 0, -.25); anselmo_seated(.2, 4.0, -.25); table(-.75, 3.8, 0, 0, .5, .5, .6); glass_(-.7, 3.7, .6); lamp(-.85, 4.6, 0, 1.6, 46, .24); rug(.3, 3.4, 4.0, 3.0, .24); desk(3.6, 4.2, 0, -pi / 2); lamp_oil(3.5, 4.8, .79); globe(-3.3, 1.4); ladder(-3.0, 6.95); lecternbook(-4.4, 2.3); door_front = None; sdoor(1, 11, 1.6)
def glass_(x, y, z): lathe(x, y, z, [(.03, 0), (.036, .1), (.033, .1), (.028, .01), (.001, .01)], mat('crystal', .75, rough=.1), 18); lathe(x, y, z + .01, [(.027, 0), (.029, .025), (.001, .025)], mat('tonic', .1), 14); lathe(x + .1, y + .1, z, [(.035, 0), (.04, .02), (.035, .16), (.014, .2), (.014, .25)], mat('bottle', .04, rough=.12), 16)
def globe(x, y): lathe(x, y, 0, [(.2, 0), (.22, .03), (.04, .08), (.05, .5), (.1, .55)], wood(), 18); ellipsoid(x, y, .88, .27, .27, .27, mat('globe', .6, 'stone', .35, .12), 30); tube([(x + math.sin(a) * .3, y, .88 + math.cos(a) * .3) for a in np.linspace(.3, 2.9, 12)], .014, brass())
def ladder(x, y): g = group(lambda: ([tube([(s * .22, 0, 0), (s * .2, 0, 2.5)], .024, wood()) for s in (-1, 1)], [tube([(-.21, 0, .3 + i * .3), (.21, 0, .3 + i * .3)], .015, wood()) for i in range(8)]), x, y - .3, 0); g.rotation_euler[0] = -.16
def lecternbook(x, y): table(x, y, 0, 0, .9, .6, .76); [box(x + s * .16, y, .76, .31, .4, .03, mat('pp', .92), .01) for s in (-1, 1)]; [box(x + s * .16 + (i % 2) * .13 - .065, y + .08 - (i // 2) * .16, .791, .11, .12, .001, mat('ph', .25), 0) for s in (-1, 1) for i in range(4)]
def anselmo_seated(x, y, rot, s=1.0):
    import cast
    def b():
        h = cast.anselmo('muerto', pose={'upperleg01.L': [((1, 0, 0), -1.45)], 'upperleg01.R': [((1, 0, 0), -1.45)], 'lowerleg01.L': [((1, 0, 0), 1.45)], 'lowerleg01.R': [((1, 0, 0), 1.45)], 'neck01': [((1, 0, 0), .2)], 'head': [((0, 1, 0), .2)]})
        t = mat('trous', .05); f = h.garment(lambda c, f: h.V[f][:, 2].mean() < h.em[2] - .6, t, .02, .006); [o for o in ()]
        fw_ = h.bone('foot', 'toe'); F = [q for q in h.faces('body') if fw_[q].mean() > .5]; h.sub(F, mat('shoe', .02, rough=.2), 'shoe', off=.012, subdiv=1)
    g = group(b, 0, 0, 0); hipz = .52; g.location = (x + .02, y + .02, -.40 * s); g.rotation_euler[2] = rot; return g

@room(9, 6.5, 3.3, cam=((.3, .2, 1.55), (-.1, 6.5, 1.25), 24), key=(-.6, 2.6, 2.5, 80))
def consulta(m):
    pl = mat('lime2', .72, 'stone', .2, .5); shell(9, 6.5, 3.3, m, pl, mat('dado3', .55), 1.0, 'tiles', s=.4, a=.82, b=.4); cabinet(-3.1, 6.45); desk(.3, 4.2, 0, 0); chair(.3, 5.2, 0, 0); bag(.75, 4.15, .79); lamp_oil(-.3, 4.4, .79); skeleton(3.6, 5.8, 0, -.2); window(.4, 6.5, 1.0, 1.0, 1.9 if m == P else 1.4); couch(-3.0, 2.6); poster(2.0, 6.47, 1.25); [cabinet2(-1.5, 6.4)]; scale_(3.9, 3.4); sdoor(1, 9, 1.4); chair(.4, 2.9, 0, pi)
def cabinet(x, y):
    def b():
        w = wood(); q = random.Random(4); box(0, -.2, 0, 1.7, .42, .8, w, .01); [panel(s * .42, -.41, .08, .74, .64, w, .014) for s in (-1, 1)]; box(0, -.01, .8, 1.6, .02, 1.5, mat('black', .01), 0); [box(s * .8, -.18, .8, .06, .34, 1.5, w) for s in (-1, 1)]; box(0, -.18, 2.3, 1.75, .42, .08, woodd(), .015)
        for i in range(4): box(0, -.17, .82 + i * .37, 1.56, .3, .022, w); [lathe(-.7 + j * .108, -.18 + q.random() * .05, .842 + i * .37, [(.036, 0), (.04, .02), (.038, .1 + q.random() * .08), (.014, .16 + (j % 3) * .02), (.02, .19 + (j % 3) * .02), (.012, .22 + (j % 3) * .02)], (mat('china', .92), mat('bottle', .04, rough=.12), mat('jar', .75), mat('jar2', .3))[q.randrange(4)], 14) for j in range(14)]
    group(b, x, y)
def cabinet2(x, y): box(x, y - .2, 0, .9, .4, 1.25, woodd(), .01); [panel(x, y - .4, .06 + i * .29, .8, .27, wood(), .014, .02) for i in range(4)]; skull(x - .15, y - .2, 1.29, 1.15); [box(x + .22, y - .2, 1.25 + i * .045, .26 - i * .02, .2, .043, mat(f'bk{i}', (.05, .16, .42, .82)[i]), .004, .1 * i) for i in range(4)]
def bag(x, y, z): l = mat('bagl', .03, rough=.3); prism([(-.2, 0), (.2, 0), (.19, .16), (.13, .25), (-.13, .25), (-.19, .16)], .2, l, (x, y - .1, z), bevel=.02); tube([(x - .08, y, z + .25), (x - .06, y, z + .33), (x + .06, y, z + .33), (x + .08, y, z + .25)], .012, l); box(x, y - .11, z + .2, .05, .012, .04, brass(), .004)
def couch(x, y): l = mat('leather', .16, rough=.45); box(x, y, .3, .75, 1.9, .1, wood()); cushion(x, y, .4, .72, 1.85, .14, l); o = cushion(x, y + .72, .5, .7, .4, .14, l); o.rotation_euler[0] = .3; cushion(x, y - .1, .53, .66, 1.1, .02, linen()); [lathe(x + a * .3, y + b_ * .85, 0, [(r, h * .68) for r, h in LEG], wood(), 12) for a in (-1, 1) for b_ in (-1, 1)]
def poster(x, y, z): box(x, y, z, .75, .02, 1.1, mat('pp', .92), .003); lathe(x, y - .015, z + .72, [(.001, 0), (.08, .05), (.1, .14), (.07, .24), (.001, .27)], mat('pskin', .5), 18).scale[1] = .1; prism([(-.2, .05), (.2, .05), (.22, .5), (.08, .68), (-.08, .68), (-.22, .5)], .008, mat('pskin', .5), (x, y - .018, z), bevel=0); [tube([(x - .15 + i * .006, y - .02, z + .55 - i * .06), (x, y - .025, z + .58 - i * .06), (x + .15 - i * .006, y - .02, z + .55 - i * .06)], .006, mat('cut', .05), 6) for i in range(7)]
def scale_(x, y): box(x, y, 0, .42, .5, .1, iron(), .01); box(x, y + .2, .1, .07, .07, 1.35, mat('enamel', .93, rough=.2)); box(x, y + .18, 1.4, .5, .04, .06, brass()); box(x + .1, y + .16, 1.38, .06, .06, .1, iron())

@room(8, 6, 3.2, cam=((.2, .2, 1.5), (0, 6, 1.15), 24), key=(-.4, 2.6, 2.4, 70))
def cuarto_vera(m):
    shell(8, 6, 3.2, m); bed(2.2, 4.75, 0, 0, 1.3, 2.05, False, 2); camera_(2.0, 4.2, .56); window(-2.4, 6, .95, 1.1, 1.9 if m == P else 1.4, curtains=m == P); vanity(-.2, 5.7); wardrobe(-3.6, 3.6, 0, pi / 2, 1.2); rug(-.2, 3.0, 2.6, 1.8, .32); tripod(-1.7, 4.0); table(3.4, 5.6, 0, 0, .5, .45, .62); lamp(3.4, 5.6, .62, .55, 16, .16); suitcase(.9, 3.2, .4); sdoor(1, 8, 1.5); chair(-.2, 4.9, 0, pi); darkroom(-2.35, 5.25)
def darkroom(x, y):
    # Three trays, a red lamp and a line of prints: any room will do
    table(x, y, 0, 0, 1.5, .55, .74); tr = mat('enamel', .93, rough=.2)
    for i in range(3): c = x - .45 + i * .40; box(c, y - .02, .75, .34, .30, .05, tr, .006); box(c, y - .02, .795, .29, .25, .008, mat('bath', .10, rough=.05), 0); box(c + .01, y - .02, .804, .13, .10, .002, mat('ph2_', (.6, .3, .12)[i]), 0)
    lathe(x + .66, y + .06, .75, [(.05, 0), (.06, .02), (.02, .04), (.02, .14)], iron(), 16); ellipsoid(x + .66, y + .06, .97, .065, .065, .085, mat('redlamp', rgb=(.72, .02, .03)), 22)
def camera_(x, y, z, rot=.3, s=1.0):
    def b():
        l = mat('camb', .03, rough=.3); box(0, 0, 0, .26, .1, .2, l, .012); prism([(-.09, 0), (.09, 0), (.075, .16), (-.075, .16)], .16, l, (0, -.18, .02), bevel=.004) if False else None; [box(0, -.06 - i * .022, .025 + i * .004, .17 - i * .012, .018, .15 - i * .012, l, .004) for i in range(5)]; o = lathe(0, -.16, .1, [(.05, 0), (.055, .02), (.045, .05), (.04, .05), (.001, .03)], brass(), 24); o.rotation_euler = (pi / 2, 0, 0); lathe(.17, 0, .1, [(.012, -.1), (.012, .16)], brass(), 10); o = lathe(.17, -.03, .32, [(.02, 0), (.1, .06), (.105, .07), (.095, .06), (.001, .01)], mat('silver', .7, rough=.2), 28); o.rotation_euler = (pi / 2, 0, 0); ellipsoid(.17, -.06, .32, .024, .024, .03, mat('bulb', .95))
        R_ = mat('red', rgb=(.62, .015, .02)); [tube([(-.14 + math.cos(t * 40 + q * 2.1) * .008, .02, .17), (-.3 - .0, -.1 + math.sin(q) * .01, .05), (-.36, -.3 + q * .012, .012), (-.1, -.42 + q * .012, .012), (.16, -.33 + q * .012, .012), (.2, -.1, .04), (.14, .02, .16)], .011, R_) for q in range(3) for t in (0,)]
    group(b, x, y, z, rot, s)
def tripod(x, y): [tube([(x, y, 1.35), (x + math.cos(a) * .42, y + math.sin(a) * .42, 0)], .017, woodl()) for a in (.5, 2.6, 4.7)]; lathe(x, y, 1.33, [(.05, 0), (.06, .03), (.08, .05), (.08, .07)], brass(), 16); camera_(x, y, 1.4, .3)
def vanity(x, y): table(x, y, 0, 0, 1.1, .45, .76, None, 2); prism([(p[0], p[1]) for p in arch_pts(.75, 1.0)], .04, wood(), (x, y + .12, .76)); prism(arch_pts(.62, .92), .012, mat('mirror', .75, rough=.05), (x, y + .1, .79), bevel=0); [box(x + s * .45, y + .03, .76, .2, .24, .16, wood()) for s in (-1, 1)]; candle(x - .3, y - .08, .76, .16, True); [lathe(x + .1 + i * .08, y - .1, .76, [(.02, 0), (.03, .03), (.01, .06), (.014, .08)], mat('crystal', .75, rough=.1), 12) for i in range(3)]

@room(8.5, 6, 3.2, cam=((-.2, .2, 1.5), (.1, 6, 1.15), 24), key=(.3, 2.6, 2.4, 70))
def cuarto_irene(m):
    shell(8.5, 6, 3.2, m, mat('paper3', .5, 'damask', .7, .08)); bed(-2.3, 4.7, 0, 0, 1.6, 2.1, False, 7); canopy(-2.3, 4.7) if m == P else None; vanity(1.2, 5.7); chair(1.2, 4.9, 0, pi); window(3.2, 6, .95, 1.0, 1.9 if m == P else 1.4); mannequin(3.5, 4.4); wardrobe(4.0, 2.5, 0, -pi / 2, 1.3); rug(.6, 3.0, 2.8, 1.9, .5, .9); table(-3.7, 5.6, 0, 0, .5, .45, .62); lamp(-3.7, 5.6, .62, .55, 16, .16); trunk(-2.3, 3.1); sdoor(-1, 8.5, 1.4)
def canopy(x, y): [lathe(x + a * .85, y + b_ * 1.05, 0, [(.04, 0), (.05, .1), (.03, .2), (.035, 1.2), (.028, 2.4), (.05, 2.45)], wood(), 14) for a in (-1, 1) for b_ in (-1, 1)]; box(x, y, 2.42, 1.85, 2.25, .1, woodd(), .015); [curtain(x + a * .8, y - 1.02, .1, .4, 2.3, a, mat('drape2', .3), 5) for a in (-1, 1)]
def mannequin(x, y): lathe(x, y, 0, [(.2, 0), (.21, .03), (.03, .08), (.025, .85)], wood(), 18); o = lathe(x, y, .85, [(.14, 0), (.19, .12), (.13, .32), (.17, .5), (.18, .58), (.09, .68), (.045, .72), (.045, .8), (.02, .82)], mat('mann', .7), 26); o.scale[1] = .72; o = lathe(x, y, .1, [(.45, 0), (.4, .3), (.2, .86), (.16, .9)], mat('gown', .1), 40); [setattr(v, 'co', Vector((v.co.x * (1 + .12 * math.sin(math.atan2(v.co.y, v.co.x) * 11) * (1 - v.co.z)), v.co.y * (1 + .12 * math.sin(math.atan2(v.co.y, v.co.x) * 11) * (1 - v.co.z)), v.co.z))) for v in o.data.vertices]
def trunk(x, y): box(x, y, 0, 1.1, .5, .42, mat('lsuit', .28), .015); lathe(x - .55, y, .42, [(.25, 0), (.25, 1.1)], mat('lsuit', .28), 24, 'X'); [box(x + q, y, 0, .05, .52, .43, mat('strap', .06), .004) for q in (-.35, .35)]; box(x, y - .26, .33, .1, .02, .12, brass(), .008)

@room(9, 6.5, 3.4, cam=((.2, .2, 1.55), (.1, 6.5, 1.3), 24), key=(-.3, 2.8, 2.5, 76))
def despacho(m):
    shell(9, 6.5, 3.4, m, mat('paper4', .4, 'damask', 1.2, .05)); desk(0, 4.3, 0, 0); chair(0, 5.25, 0, 0); lamp_oil(.4, 4.5, .79); box(-.4, 4.25, .795, .3, .22, .06, wood(), .008); safe(3.5, 5.9); bookcase(-3.4, 6.48, 0, 0, 1.6, 2.4 if m == 'm' else 2.9, 6, 9); bookcase(-1.75, 6.48, 0, 0, 1.4, 2.4 if m == 'm' else 2.9, 6, 12); mapwall(1.6, 6.47, 1.3); dam_model(-3.0, 2.8); armchair(3.0, 2.9, 0, -.8); rug(0, 3.0, 3.2, 1.8, .26); lamp(3.9, 3.8, 0, 1.55, 24); sdoor(-1, 9, 1.4); window(3.4, 6.5, 1.3, .9, 1.6) if m == P else None
def safe(x, y): k = mat('safe', .07, rough=.4); box(x, y, 0, .85, .75, 1.1, k, .03); box(x, y - .38, .1, .7, .04, .9, k, .02); [lathe(x - .1 + i * .1, y - .4, .72, [(.036, 0), (.04, .012), (.03, .03), (.001, .032)], brass(), 20, 'Y').__setattr__('rotation_euler', (pi / 2, 0, 0)) for i in range(3)]; wheel(x + .02, y - .45, .42, .13, brass(), (pi / 2, 0, 0))
def mapwall(x, y, z): box(x, y, z, 1.6, .02, 1.05, mat('pp', .92), .003); [tube([(x - .75, y - .015, z + .15 + i * .1 + .04 * math.sin(i)), (x - .3, y - .015, z + .3 + i * .1), (x + .2, y - .015, z + .1 + i * .12), (x + .75, y - .015, z + .25 + i * .1)], .004, mat('cut', .05), 6) for i in range(7)]; prism([(-.25, .3), (.1, .22), (.35, .4), (.3, .6), (0, .72), (-.3, .55)], .006, mat('mlake', .08), (x, y - .02, z), bevel=0); box(x, y - .02, z - .03, 1.7, .04, .04, wood()); box(x, y - .02, z + 1.04, 1.7, .04, .04, wood())
def dam_model(x, y): table(x, y, 0, 0, 1.5, .9, .7); box(x, y, .7, 1.4, .8, .02, mat('mod', .5, 'stone', .5, .2), .004); box(x, y + .2, .72, 1.3, .36, .03, mat('water', .012, rough=.07), 0); prism([(0, 0), (.16, 0), (.05, .26), (0, .26)], 1.3, mat('conc', .75), (x - .65, y - .06, .72), 'YZ', .003) if False else box(x, y, .72, 1.3, .07, .24, mat('conc', .75), .01); [box(x - .5 + i * .25, y - .05, .72, .03, .06, .22, mat('conc', .75), .004) for i in range(5)]; church(x + .25, y + .26, .73, .035)

@room(12, 9, 3.6, cam=((.2, .5, 1.6), (0, 9, 1.1), 25), key=(0, 4.0, 2.9, 90))
def banos(m):
    H = 2.8 if m == 'm' else 3.6; t = mat('btile', .84); g = mat('grout', .4); wl = mat('bw', .7, 'stone', .2, .4)
    box(0, 9.1, 0, 12.4, .2, H, g, 0); multi('tw', [(-6 + .15 * (i + .5) + (j % 2) * .075, 8.99, j * .15, .144, .02, .144, (i + j * 3) % 11 == 0, 0) for i in range(80) for j in range(int(H / .15))], [t, mat('btile2', .2)]); [group(lambda: (box(0, .1, 0, 9, .2, H, g, 0), multi('tw', [(-4.5 + .15 * (i + .5), -.01, j * .15, .144, .02, .144, (i + j * 3) % 11 == 0, 0) for i in range(60) for j in range(int(H / .15))], [t, mat('btile2', .2)])), s * 6, 4.5, 0, -s * pi / 2) for s in (-1, 1)]
    # floor around a sunken pool
    px0, px1, py0, py1 = -3.4, 1.0, 2.2, 5.4; q = []; 
    for i in range(40):
        for j in range(30):
            x, y = -5.85 + i * .3, .15 + j * .3
            if not (px0 - .05 < x < px1 + .05 and py0 - .05 < y < py1 + .05): q.append((x, y, -.03, .29, .29, .03, (i + j) % 2, 0))
    multi('fl', q, [mat('tileA', .8, 'stone', .5, .5), mat('btile2', .2)]); box(0, 1.1, -.5, 12, 2.2, .46, g, 0); water(px0, px1, py0, py1, -.22, .012, .05); s = mat('marble', .7, 'stone', .35, .35); [box(*b_, s, .02) for b_ in ((-1.2, 2.1, 0, 4.8, .3, .1), (-1.2, 5.5, 0, 4.8, .3, .1), (-3.5, 3.8, 0, .3, 3.4, .1), (1.1, 3.8, 0, .3, 3.4, .1))]; [box(x, 5.36, -.6, .02, .02, .5, s, 0) for x in ()]
    [col2(x, y, H) for x in (-3.5, 1.1) for y in (2.1, 5.5)]; tub(3.6, 5.2, 0, .1, True); tub(3.6, 7.4, 0, -.05, False); bucket(2.3, 5.0, 0, False); bucket(2.5, 5.5, 0, True); lift(1.9, 8.95); boiler(-4.9, 8.2); towels(4.9, 8.6); [sconce2(x, 8.98) for x in (-2.6, .4, 3.6)]; stairs_side(-1.8, 8.3, 7, w=1.1) if False else None; sdoor(-1, 12, 1.5); sdoor(1, 12, 2.0); lip(12, 9) if m == 'm' else None; bench(-1.2, 7.0, 1.6)
    if m == P: [tube([(-6, y, 2.6), (-5, y, 3.5), (-2, y, 3.9), (2, y, 3.9), (5, y, 3.5), (6, y, 2.6)], .14, mat('col', .6, 'stone', .3, .3)) for y in (2.1, 5.5)]
def col2(x, y, H): lathe(x, y, .1, [(.24, 0), (.25, .1), (.17, .18), (.16, H - .9), (.2, H - .8), (.3, H - .4), (.3, H - .1)], mat('col', .6, 'stone', .3, .3), 22)
def boiler(x, y): k = iron(); lathe(x, y, 0, [(.6, 0), (.62, .05), (.6, .1), (.6, 1.6), (.5, 1.85), (.2, 1.95)], mat('boil', .12, rough=.5), 32); [lathe(x, y, z, [(.6, 0), (.63, .01), (.63, .05), (.6, .06), (.6, 0)], k, 32) for z in (.4, .9, 1.4)]; o = lathe(x, y - .56, .5, [(.2, 0), (.22, .03), (.2, .07), (.001, .08)], k, 24, 'Y'); o.rotation_euler = (pi / 2, 0, 0); box(x, y - .63, .1, .4, .1, .22, emit('fire', 9), .02); light(x, y - .9, .3, 14, .05); tube([(x + .2, y, 1.9), (x + .2, y, 2.6), (x + 1.4, y + .4, 2.6), (x + 3, y + .6, 2.6)], .06, k); [box(x + .8 + i * .13, y - .3 - (i % 3) * .13, 0, .12, .1, .09, mat('coal', .02, rough=.3), .02, i) for i in range(9)]
def towels(x, y): box(x, y, 0, .9, .4, 1.5, woodl(), .01); [cushion(x - .2 + (i % 2) * .4, y - .06, .1 + (i // 2) * .24, .36, .34, .12, linen()) for i in range(10)]
def sconce2(x, y): sconce(x, y, 1.75)

@room(9.5, 6.5, 3.0, cam=((-.3, .25, 1.5), (.3, 6.5, 1.15), 24), key=(-1.6, 2.4, 2.4, 60))
def bodega(m):
    stone_walls(9.5, 6.5, 3.0, m); [barrel(x, 5.9, 0, .52, 1.1, True, 1) for x in (-4.0, -2.85, -1.7)]; [barrel(x, 5.9, .98, .5, 1.05, True, 1) for x in (-3.42, -2.28)]; rack(-4.4, 3.4, pi / 2)
    for x in np.arange(.45, 4.7, .16): tube([(x, 3.4, 0), (x, 3.4, 2.3)], .018, iron(), 8)
    for y in np.arange(3.4, 6.5, .16): tube([(.45, y, 0), (.45, y, 2.3)], .018, iron(), 8)
    [tube([(.45, 3.4, z), (4.75, 3.4, z)], .022, iron()) for z in (.12, 1.15, 2.3)]; [tube([(.45, 3.4, z), (.45, 6.5, z)], .022, iron()) for z in (.12, 1.15, 2.3)]; box(2.3, 3.36, 1.0, .16, .05, .2, mat('safe', .07, rough=.4), .01); bed(3.6, 5.3, 0, 0, .8, 1.8, True, 3); bucket(1.2, 5.9); grate(2.0, 6.48, 1.9); sconce(-.6, 6.48, 1.7); crate(-1.4, 1.2, 0, .6, .3); crate(-.75, .95, 0, .5, -.2); crate(-1.15, 1.1, .6, .42, .5); sdoor(-1, 9.5, 1.5); lamp_oil(-1.15, 1.1, 1.02); (light(2.4, 4.6, 2.5, 46, .1) if m == P else None)
def rack(x, y, rot):
    def b(): w = wood(); [box(q, 0, 0, .06, .35, 1.9, w) for q in (-.9, 0, .9)]; [box(0, 0, .15 + i * .3, 1.85, .33, .03, w) for i in range(6)]; [(lathe(-.78 + j * .17 + (.17 if j > 4 else 0) * 0, -.18, .23 + i * .3, [(.012, -.05), (.012, .02), (.036, .08), (.036, .3)], mat('bottle', .04, rough=.12), 12, 'Y')) for i in range(6) for j in range(10)]
    group(b, x, y, 0, rot)
def grate(x, y, z): box(x, y, z, .9, .1, .5, mat('black', .01), 0); [tube([(x - .4 + i * .16, y - .08, z), (x - .4 + i * .16, y - .08, z + .5)], .02, iron(), 8) for i in range(6)]; box(x, y - .05, z - .07, 1.1, .16, .08, mat('sw1', .52, 'stone', .4, .25), .01); box(x, y - .05, z + .5, 1.1, .16, .1, mat('sw1', .52, 'stone', .4, .25), .01)

@room(20, 13, 9, out=True, cam=((3.0, .4, 1.7), (-3.5, 13, 2.6), 24), moon=(.6, .35))
def jardin(m):
    ground(-11, 11, -1, 20 if m == P else 13, mat('soil', .3, 'stone', .7, .12), .08); path = lambda x, y: abs(x) < 1.0 or abs(y - 5.2) < .8 or y > 11; q = random.Random(3)
    [box(x + q.uniform(-.1, .1), y + q.uniform(-.1, .1), -.02, .38 + q.random() * .2, .3 + q.random() * .2, .05, mat(f'fl{q.randrange(3)}', (.42, .52, .6)[q.randrange(3)], 'stone', .3, .25), .02, q.random()) for x in np.arange(-10, 10.1, .5) for y in np.arange(.2, 12.8, .42) if path(x, y)]
    grass(-10, 10, 0, 13, 1500 if m == 'm' else 1100, 2, .2, path); [cypress(x, y, h, .55, i) for i, (x, y, h) in enumerate(((-9.2, 11.4, 5), (-7.2, 11.6, 5.6), (9.2, 11.4, 5.2), (7.2, 11.7, 5.6)) if m == P else ((-9.2, 11.4, 2.9), (-7.4, 11.6, 3.1), (9.2, 11.4, 2.9), (7.4, 11.7, 3.1)))]; tree(8.6, 2.0, 5 if m == P else 3.2, 4)
    [grave(-8.4 + i * 1.5, 8.6 + (j % 2) * .15 - j * 1.7, 0, 1, (i * 2 + j) % 3, q.uniform(-.1, .1), i + j * 7) for i in range(5) for j in range(2)]; monument(5.0, 8.4); [grave(3.0 + i * 1.6, 2.4, 0, 1, (i + 1) % 3, 0, i + 30) for i in range(3)]; [grave(-7.6 + i * 1.8, 2.4, 0, 1, i % 3, 0, i + 40) for i in range(4)]
    if m == P: spa(-3.0, 24, .6, 1.0); [railing(x, x + 6, 12.6, 0, 1.3) for x in (-10, -4, 2)]
    else: facade(13); lip(20.6, 13); [lampost(x, 10.6) for x in (-1.6, 1.6)]
    if m == P: lampost(-1.7, 9.5); lampost(1.7, 9.5)
def lampost(x, y): k = iron(); lathe(x, y, 0, [(.14, 0), (.15, .1), (.06, .2), (.045, 1.9), (.09, 1.95)], k, 14); lathe(x, y, 1.95, [(.09, 0), (.14, .28), (.13, .28), (.001, .05)], emit('oil', 6), 8); lathe(x, y, 2.23, [(.17, 0), (.05, .12), (.01, .22)], k, 8); light(x, y, 2.1, 45, .06)
def monument(x, y):
    st = mat('gstone', .6, 'stone', .5, .25); box(x, y, 0, 1.9, .8, .25, st, .03); prism(arch_pts(1.5, 1.7), .22, st, (x, y - .1, .25), bevel=.02); [box(x, y - .115, 1.55 - i * .13, .9 - (i * 5 % 3) * .16, .012, .035, mat('cut', .05), 0) for i in range(9)]; q = random.Random(1); pts = []
    for i in range(1500): a = q.random(); X = q.uniform(-.85, .85); Z = q.uniform(.2, 2.0); 
    [pts.append(((x + X, y - .13, Z), (0, -1, .1))) for X, Z in [(q.uniform(-.85, .85), q.uniform(.1, 2.0)) for _ in range(1500)] if (abs(X) > .45 or Z < .55 or Z > 1.72) and Z < 1.95 - abs(X) * .5]; foliage('ivy', pts, mat('ivy', .1), .11, .035, 3)
def facade(y):
    st = mat('spast2', .5, 'stone', .3, .3); H = 3.2; box(0, y + .2, 0, 20.6, .4, H, st, 0); box(0, y - .02, 0, 20.6, .1, .5, mat('gstone', .6, 'stone', .5, .25), .01); moulding(-10.3, 10.3, y, H - .27, CORNICE, mat('plaster', .75)); [window(x, y, .8, 1.0, 1.8, night=.02) for x in (-8.3, -5.6, -3.4, 3.4, 5.6, 8.3)]; [box(x, y - .06, 0, .4, .16, H, mat('gstone', .6, 'stone', .5, .25), .015) for x in (-9.9, -7, -2.2, 2.2, 7, 9.9)]; door(0, y, 0, 0, 1.4, 2.3); [box(0, y - .3 - i * .3, 0, 2.6 + i * .4, .35, .24 - i * .08, mat('gstone', .6, 'stone', .5, .25), .02) for i in range(3)]

@room(15, 10, 6, out=True, cam=((.6, -.2, 1.75), (-1.9, 10, 1.45), 23), moon=(-.5, .45))
def embarcadero(m):
    wl = mat('jplank', .4, 'woody', .9, .05); q = random.Random(5); water(-24 if m == P else -8, 24 if m == P else 8, 4.4, 60 if m == P else 10.4, -.5, .025, .1 if m == P else .05); shore = lambda x, y: -.9 * max(0, y - 4.2) ; ground(-8, 8, -.5, 6.5, mat('soil', .3, 'stone', .7, .12), .07, .3, shore); grass(-7.5, 7.5, 0, 4.2, 420, 3, .24, lambda x, y: abs(x) < 1.6); rocks([(-6.6 + i * .8 + q.uniform(-.2, .2), 4.7 + q.uniform(-.3, .3), .2 + q.random() * .25) for i in range(18) if abs(-6.6 + i * .8) > 1.2])
    [box(0 + q.uniform(-.03, .03), 1.6 + i * .235, .02, 1.9, .22, .05, wl, .006, q.uniform(-.015, .015)) for i in range(34)]; [(lathe(s * .95, y, -.9, [(.09, 0), (.085, 1.45), (.07, 1.5)], woodd(), 12), tube([(s * .95, y, .35), (s * .95, y + .85, .22), (s * .95, y + 1.7, .35)], .016, mat('rope', .6))) for s in (-1, 1) for y in (2.4, 4.1, 5.8, 7.5, 9.2)]
    boat(-2.4, 6.6, -.75, 1.4); hut(4.6, 3.3, m); crate(2.3, 2.0, 0, .6, .2); crate(2.95, 1.7, 0, .45, .7); coil(-1.6, 2.6); coil(1.6, 1.4); lampost(-1.5, 1.7); [tube([(6.6 + i * .15, 1.2, 0), (6.5 + i * .16, 1.9, 1.9)], .014, woodl()) for i in range(4)]; 
    if m == P: church(-9, 46, -6.5, 1.0); hills(70)
    else: lip(15.6, 10)
def coil(x, y): tube([(x + math.cos(t * 6.283) * (.28 - .02 * t), y + math.sin(t * 6.283) * (.28 - .02 * t), .03 + .028 * t) for t in np.arange(0, 5, .08)], .022, mat('rope', .6), 8)
def hut(x, y, m):
    w = mat('hutw', .3, 'wood', .8, .03); H = 2.3; [box(x - 1.9 + i * .2, y + 1.2, 0, .19, .05, H, w, .004) for i in range(20)]; [box(x + s * 1.95, y + .1 + (i - 5) * .2, 0, .05, .19, H, w, .004) for s in (-1, 1) for i in range(11) if not (s < 0 and i < 3)]; [box(x + s * 1.95, y - 1.0, 0, .12, .12, H, woodd()) for s in (-1, 1)]; box(x, y - 1.0, H - .12, 4.0, .12, .12, woodd()); flags(x - 1.9, x + 1.9, y - 1.0, y + 1.2, 9); diving_suit(x - .7, y + .7, .0, .15, 1.0); table(x + .9, y + .75, 0, 0, 1.2, .6, .78, woodl()); lamp_oil(x + 1.3, y + .8, .78); hammer(x + .75, y + .65, .8); [tube([(x + .3 + i * .3, y + 1.14, 1.9), (x + .28 + i * .3, y + 1.12, 1.3)], .012, mat('rope', .6)) for i in range(4)]
    if m == P: [box(x - 1.9 + i * .33, y + .1, H + .02 + 0, .32, 2.7, .04, w, .004) for i in range(13)]
def hammer(x, y, z): tube([(x, y, z + .02), (x + .4, y + .1, z + .02)], .014, woodl()); box(x + .4, y + .1, z - .02, .06, .17, .07, iron(), .006, .25)
def hills(y, z=0): m_ = mat('hill', .03); [ellipsoid(x, y + (i % 2) * 6, z - 6, 26, 6, h, m_, 40) for i, (x, h) in enumerate(((-60, 13), (-34, 11), (-8, 14), (20, 11), (48, 15), (72, 12)))]

@room(16, 9, 6, out=True, cam=((-4.6, .8, 1.7), (3.5, 9, 1.4), 24), moon=(.5, .5))
def presa(m):
    c = mat('conc', .62, 'stone', .16, .3); water(-9 if m == 'm' else -30, 9 if m == 'm' else 30, 6.6, 9.4 if m == 'm' else 70, -.7, .025, .05 if m == 'm' else .12); box(0, 3.4, -.3, 17, 6.0, .3, c, .02); [box(-8 + i * 2.0, 3.4, .001, .03, 6.0, .004, mat('cut', .05), 0) for i in range(9)]; box(0, 6.4, 0, 17, .4, .9, c, .03); [box(-7.5 + i * 2.5, 6.4, .9, .5, .5, .25, c, .02) for i in range(7)]; box(0, .3, 0, 17, .25, .35, c, .02); railing(-8, 8, .3, .35, .75)
    for x in (-1.2, 1.2): box(x, 5.3, 0, .7, .6, .9, c, .03); lathe(x, 5.3, .9, [(.1, 0), (.12, .06), (.06, .12), (.06, .3)], iron(), 16); wheel(x, 5.0, 1.15, .45, None, (1.1, 0, 0)); tube([(x, 5.6, .2), (x, 6.2, .3), (x, 6.6, -.3)], .09, iron())
    house(5.4, 4.6, m); lampost(-3.4, 5.6); lampost(3.0, 1.2) if m == 'm' else None; crate(-6.4, 5.4, 0, .6, .2); barrel(-7.1, 5.3, 0, .35, .85); [box(-5.0 + i * .7, 1.2, 0, .5, .3, .25, c, .02, .1 * i) for i in range(3)]
    if m == P: church(-13, 40, -6.8, 1.0); hills(76)
    else: lip(16.6, 9)
def house(x, y, m):
    c = mat('lime2', .72, 'stone', .2, .5); H = 2.4; box(x, y + 1.55, 0, 4.2, .15, H, c, .01); [box(x + s * 2.05, y + .1, 0, .15, 3.0, H, c, .01) for s in (-1, 1)] if m == P else [box(x + 2.05, y + .1, 0, .15, 3.0, H, c, .01), box(x - 2.05, y + 1.0, 0, .15, 1.2, H, c, .01)]; table(x + .9, y + 1.0, 0, 0, 1.4, .7, .78, woodd()); [box(x + .8, y + .95, .78, .34, .26, .06, mat('bk1', .16), .006), box(x + .8, y + .95, .84, .3, .23, .005, mat('pp', .92), 0)]; lamp_oil(x + 1.35, y + 1.1, .78); frame(x - .6, y + 1.46, 1.1, .75, .5, 0, False); crew(x - .6, y + 1.44, 1.17); stool(x + .6, y + .3); [box(x + .4 + i * .45, y + 1.45, 1.4, .3, .04, .5, mat('bk1', .16), .01) for i in range(3)]; box(x, y + .1, H, 4.5, 3.3, .1, mat('slate', .08), .02) if m == P else None
def crew(x, y, z): box(x, y - .02, z, .74, .01, .5, mat('phb', .7), 0); [(box(x - .3 + i * .075, y - .03, z + .03 + (i % 2) * .06, .05, .006, .2, mat('ph2', .12 if i % 3 else .3), 0), ellipsoid(x - .3 + i * .075, y - .032, z + .26 + (i % 2) * .06, .018, .006, .024, mat('ph', .55))) for i in range(9)]

@room(24, 18, 6, out=True, under=True, cam=((1.5, 1.5, 1.6), (0, 18, 3.4), 22))
def pueblo(m):
    ground(-13, 13, -1, 19 if m == 'm' else 34, mat('silt', .34, 'stone', .5, .16), .16, .3); q = random.Random(9); w = lambda *a, **k: stonewall(*a, **{**dict(broken=.55), **k})
    for x, y, W, D_ in ((-8.6, 3.0, 4.6, 3.2), (7.6, 3.4, 5.0, 3.2), (-9.0, 8.8, 4.2, 3.4), (8.4, 9.2, 4.4, 3.2)):
        w(x - W / 2, x + W / 2, y + D_, 2.2, seed=int(x * 3)); [group(lambda: w(-D_ / 2, D_ / 2, 0, 1.9, seed=int(y * 5) + s), x + s * W / 2, y + D_ / 2, 0, pi / 2) for s in (-1, 1)]; w(x - W / 2, x - .6, y, 1.2, seed=int(x)); w(x + .6, x + W / 2, y, 1.2, seed=int(y)); [beam(x + q.uniform(-1, 1), y + q.uniform(.5, D_ - .6), q.random() * 3) for _ in range(3)]
    [box(x + q.uniform(-.1, .1), y + q.uniform(-.1, .1), -.02, .4, .34, .06, mat(f'fl{i % 3}', (.42, .52, .6)[i % 3], 'stone', .3, .25), .03, q.random()) for i, (x, y) in enumerate((a, b_) for a in np.arange(-1.6, 1.7, .5) for b_ in np.arange(.2, 14, .45)) if q.random() < .85]; church(-3.0 if m == P else -2.8, 17.2 if m == P else 15.8, 0, .92); well(3.6, 7.4); cart(-4.0, 6.6)
    [weed(q.uniform(-11.5, 11.5), q.uniform(.5, 14), 1.0 + q.random() * 1.8, i) for i in range(46) if True]; rocks([(q.uniform(-11, 11), q.uniform(.5, 14), .1 + q.random() * .22) for _ in range(40)]); [grave(6.5 + i * 1.5, 13.4, 0, 1, i % 3, q.random(), i) for i in range(3)]
    lip(24.6, 18) if m == 'm' else None
def beam(x, y, a): o = box(x, y, .05, 2.4, .16, .16, woodd(), .01, a); o.rotation_euler[1] = .2
def weed(x, y, h, i): q = random.Random(i); [tube([(x + q.uniform(-.1, .1), y + q.uniform(-.1, .1), 0), (x + q.uniform(-.2, .2), y, h * .4), (x + q.uniform(-.3, .3), y, h * .75), (x + q.uniform(-.4, .4), y, h)], .04, mat('weed', .08), 6, taper=lambda t: 1.1 - t) for _ in range(5)]
def well(x, y): stonewall(x - .001, x, y, .001) if False else None; [box(x + math.cos(a) * .75, y + math.sin(a) * .75, 0, .42, .3, .75, mat('sw1', .52, 'stone', .4, .25), .03, a + pi / 2) for a in np.arange(0, 6.2, pi / 6)]; lathe(x, y, .6, [(.6, 0), (.001, .001)], mat('black', .01), 20); [box(x + s * .8, y, 0, .12, .12, 1.9, woodd(), .01) for s in (-1, 1)]; lathe(x - .8, y, 1.7, [(.06, 0), (.06, 1.6)], wood(), 12, 'X'); bucket(x, y, 1.1)
def cart(x, y): box(x, y, .55, 1.8, 1.0, .06, wood()); [box(x, y + s * .5, .6, 1.8, .04, .35, wood()) for s in (-1, 1)]; o = wheel(x + .3, y - .62, .5, .48, wood(), (pi / 2, 0, 0)); [tube([(x - .9, y + s * .4, .56), (x - 2.0, y + s * .35, .1)], .035, wood()) for s in (-1, 1)]

@room(10, 13, 6.0, under=True, cam=((0, .8, 1.7), (0, 13, 2.0), 26))
def templo(m):
    H = 2.9 if m == 'm' else 6.0; stone_walls(10, 13, H, m); altar(0, 11.8); q = random.Random(4); [pew(s * 1.9 + q.uniform(-.1, .1), 3.4 + i * 1.5 + q.uniform(-.1, .1), 0, q.uniform(-.1, .1), 2.4) for s in (-1, 1) for i in range(4)]; [lathe(s * 4.1, y, 0, [(.34, 0), (.36, .1), (.22, .36), (.21, H - .8), (.28, H - .7), (.4, H - .2), (.4, H)], mat('col', .6, 'stone', .3, .3), 24) for s in (-1, 1) for y in (3, 6.5, 10)]
    for i, (x, y, k) in enumerate(SEATS): drowned(x, y, k, i)
    sdoor(1, 10, 10.0); rope(-3.4, 9.6, H); [weed(q.uniform(-4.4, 4.4), q.uniform(.5, 12), .5 + q.random(), i) for i in range(18)]; rocks([(q.uniform(-4.4, 4.4), q.uniform(.3, 10), .08 + q.random() * .16) for _ in range(26)]); hymnals()
def hymnals(): q = random.Random(8); [box(q.uniform(-4, 4), q.uniform(.6, 10), .01, .2, .15, .03, mat('pp', .92), .004, q.random() * 6) for _ in range(12)]
def rope(x, y, H): tube([(x, y, H), (x + .03, y, H * .5), (x, y, .5)], .024, mat('rope', .6)); tube([(x, y, .5), (x + .1, y - .1, .2), (x + .3, y, .03), (x + .1, y + .3, .03), (x - .2, y + .1, .03)], .024, mat('rope', .6))
SEATS = [(-2.6, 3.3, 1), (-1.4, 4.8, 1), (1.5, 3.35, 1), (2.6, 4.85, 1), (-2.2, 6.3, 1), (1.6, 6.35, 1), (2.6, 6.4, 1), (-1.3, 7.8, .66)]
def drowned(x, y, k, i):
    """A seated figure in rotten mourning clothes. No gore: bone, cloth and patience."""
    def b():
        c = mat(f'shroud{i % 3}', (.12, .22, .06)[i % 3]); o = lathe(0, 0, .42, [(.3, 0), (.26, .15), (.2, .45), (.24, .62), (.1, .74), (.05, .78)], c, 40); o.scale[1] = .75; [setattr(v, 'co', v.co * (1 + .05 * math.sin(math.atan2(v.co.y, v.co.x) * 13 + v.co.z * 9))) for v in o.data.vertices]; o = lathe(0, -.28, 0, [(.34, 0), (.3, .3), (.27, .5), (.001, .56)], c, 40); o.scale = (1, .9, 1); [setattr(v, 'co', v.co * (1 + .06 * math.sin(math.atan2(v.co.y, v.co.x) * 11))) for v in o.data.vertices]
        g = skull(0, -.04, 1.24, 1.12); g.rotation_euler = (.25, .15 * (-1) ** i, .2 * (-1) ** (i // 2)); [tube([(s * .21, 0, 1.1), (s * .27, -.1, .85), (s * .08, -.32, .62)], .035, c) for s in (-1, 1)]; [tube([(s * .05 + j * .008, -.33, .62), (s * .02 + j * .008, -.42, .6)], .006, mat('bone', .9)) for s in (-1, 1) for j in range(4)]
        if i == 7: R_ = mat('red', rgb=(.62, .015, .02)); [tube([(math.cos(a) * .13, math.sin(a) * .11 - .02, 1.2 + z) for a in np.linspace(0, 6.283, 40)], .035, R_, 8, taper=lambda t: 1 + .1 * math.sin(t * 200)) for z in (0, -.05)]; tube([(.03, -.14, 1.17), (.05, -.2, .95), (.04, -.24, .72)], .035, R_)
        if i in (0, 3, 5): lathe(0, .0, 1.5, [(.2, -.03), (.21, -.02), (.12, 0), (.11, .1), (.05, .13), (.001, .13)], mat('hat', .05), 24)
    group(b, x, y, 0, 0, k)

# ---------- Render drivers ----------
MAPINK = dict(gain=1.15, line=.8, hatch=5, dots=4.4, wob=.6, lift=.62)
BGINK = dict(gain=1.7, lift=.8)
def bgink(n): return dict(BGINK, sky=(.16, .62, .5)) if R[n].get('out') and not R[n].get('under') else dict(BGINK, sky=(.05, .3, .2)) if R[n].get('under') else BGINK
PITCH = math.radians(52); PPM = 100
def build(name, mode):
    r = R[name]; r['fn'](mode); return r
def persp(name, path, W=1420, H=820, spp=14):
    reset(); r = build(name, P); loc, tgt, lens = r['cam']; camera(loc, tgt, lens)
    if r.get('under'): world(.10); aim(light(2, r['d'] * .4, 9, 500, .8, 'SPOT', spot=1.3), (0, r['d'] * .7, 0)); light(loc[0] + .6, loc[1] + 1.0, 2.6, 60, .1); fog = 1
    elif r.get('out'): mx, el = r['moon']; aim(light(mx * 60, -20, 40, 2.4, .02, 'SUN'), (0, 20, 0)); world(.10); light(loc[0], loc[1] + 1.2, 2.4, 26, .1)
    else: x, y, z, e = r['key']; light(x, y, z, e, .14); light(loc[0] - .8, loc[1] + .7, 2.3, 10, .3); world(.02)
    render(path, W, H, spp, False, 1)
def ortho(name, path, k=1.35, spp=12):
    """Oblique map view. Returns pixel geometry for the engine."""
    reset(); r = build(name, 'm'); w, d = r['w'] + .7, r['d']; H = 3.0 if r.get('out') else 2.95 if name in ('capilla', 'templo') else 2.75
    sp, cp = math.sin(PITCH), math.cos(PITCH); hh = (d + .35) * sp + H * cp; W, HH = int(w * PPM * k), int(hh * PPM * k); cy = ((d - .0) * sp + H * cp - .35 * sp) / 2
    # camera centre so that the frame spans from the front lip to the top of the back wall
    up = Vector((0, sp, cp)); fw = Vector((0, cp, -sp)); c = up * cy - fw * 40; o = camera(c, c + fw, 50, ortho=max(w, hh)); bpy.context.scene.render.resolution_x = W
    if r.get('under'): world(.45); aim(light(6, -4, 14, 1.6, .05, 'SUN'), (0, d / 2, 0))
    elif r.get('out'): world(.42); aim(light(-9, -3, 14, 1.9, .03, 'SUN'), (0, d / 2, 0))
    else: world(.55); aim(light(-3.5, -1.0, 7.5, 1.7, .05, 'SUN'), (0, d / 2, 0))
    render(path, W, HH, spp, False, 1); return W, HH
if __name__ == '__main__':
    import sys, time, inker
    kind, names, k = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1
    for n in (list(R) if names == 'all' else names.split(',')):
        t = time.time(); p = f'exr/{kind}_{n}.exr'
        if kind == 'bg': persp(n, p, int(1420 * k), int(820 * k), 12); P_ = inker.load(p); rgb, a, d = inker.ink(P_, bgink(n))
        else: ortho(n, p, 1.35 * k, 10); P_ = inker.load(p); rgb, a, d = inker.ink(P_, MAPINK)
        inker.save(f'png/{kind}_{n}.jpg', rgb); print('DONE', kind, n, rgb.shape, round(time.time() - t, 1), flush=True)
