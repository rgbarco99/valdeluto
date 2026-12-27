"""plates.py - Full-page illustrations for the key moments of the story."""
import sys, time
import cast, inker, kit, sets, sprites
from props import *
from cast import *
PL = {}
def plate(cam, ink=None, size=(1420, 820), wk=.05, **k):
    def deco(fn): PL[fn.__name__] = dict(fn=fn, cam=cam, ink=ink or {}, size=size, wk=wk, **k); return fn
    return deco
def person(who, x, y, z=0, rot=0, s=1.0, e='n', pose=None, headk=.12, low=True):
    """Full figure standing at (x, y)."""
    def b():
        p = {k: cast.ARMS.get(k, []) + (pose or {}).get(k, []) for k in {**cast.ARMS, **(pose or {})}}; h = getattr(cast, who)(e, pose=p, headk=headk); low and sprites.lower(h, who, None)
    return group(b, x, y, z, rot, s)
def blanca(e='n', **k):
    h = Human('female', 'child', {**cast.OPEN(.7)}, eye=.6, expr=e, pose={**cast.ARMS, **k.pop('pose', {})}, **k); h.skin(lips=.3); h.eyeballs(iris=.6, col=.1, lid=1.3); h.brows(.6); K = h.k; em = h.em
    def fld(root, p, u, ph): return (p.x * 2, -.9 + u * .8, -.3 - u * 2) if abs(ph) < 1 and root.z > em[2] + .04 * K else (p.x * 4 * (1 - u), .05, -.4 - u * 1.6)
    ln = lambda q, ph, r: (q.z - em[2]) * .95 + (0 if abs(ph) < 1 else .09) * K; line = lambda p: np.interp(p, [0, .9, 1.25, 1.55, 2.0, 3.2], [.07, .055, .012, -.018, -.07, -.09]); h.hair(mat('chestk', .30), 380, fld, ln, .019, off=.006, seed=3, jitter=.06, line=line)
    kid = k.get('headk', 0) > .3; h.garment(cast.torso(h), mat('girl', .8), .012, .005); cast.scarf(h, RED(), hang=not kid); kid and cast.endscarf(h, RED()); return h
cast.blanca = blanca
def moonlight(mx=.6, k=2.4): aim(light(mx * 60, -20, 40, k, .02, 'SUN'), (0, 20, 0))
def figure_back(who, x, y, rot, s=1): return person(who, x, y, 0, rot, s)
def bubbles(n, x0, x1, y0, y1, z0, z1, seed=1):
    q = random.Random(seed); m = mat('bubble', .93)
    for _ in range(n): r = .008 + q.random() ** 3 * .07; ellipsoid(q.uniform(x0, x1), q.uniform(y0, y1), q.uniform(z0, z1), r, r, r * .92, m, 18)

@plate(((0, -7.5, 1.25), (1.2, 30, 4.4), 28), dict(gain=2.0, lift=.8, sky=(.12, .6, .6)))
def titulo():
    water(-60, 70, -6, 95, 0, .03, .16); church(-5.4, 13, -5.6, 1.12); spa(20, 78, 9.0, 1.2); [ellipsoid(x, y, -4, rx, 9, h, mat('hill', .03), 48) for x, y, rx, h in ((22, 82, 40, 14.2), (-30, 96, 40, 14), (62, 92, 30, 18), (-70, 90, 30, 19))]; q = random.Random(5); [cypress(9 + i * 1.9 + q.random(), 70 + q.random() * 5, 5 + q.random() * 3, .8, i) for i in range(4)]
    ellipsoid(-17, 120, 47, 8.5, 8.5, 8.5, emit('moon', 3), 48); [weed2(q.uniform(-7, 9), q.uniform(-5.6, -3.4), .5 + q.random() * .9, i) for i in range(44) if True]; boat(3.6, 2.6, -.42, .5); aim(light(-20, 90, 60, 2.6, .03, 'SUN'), (0, 0, 0)); aim(light(-30, -20, 30, .7, .05, 'SUN'), (0, 20, 0))
HEADS, EMZ = [], []
def drowned(i, x, y, up=.62):
    """One of the neighbours, up to the chest in the lake, looking at us."""
    def b():
        g, a = [('female', 'old'), ('male', 'old'), ('male', 'young'), ('female', {'old': .5, 'young': .5}), ('male', {'old': .6, 'young': .4}), ('female', 'young'), ('male', 'old')][i % 7]; h = Human(g, a, {**cast.OPEN(.5)}, eye=.4, expr='vacio', weight='average', pose=cast.ARMS); h.skin(); EMZ.append(h.em[2]); K = h.k
        h.hair(BLACK(), 220, lambda q, p, u, ph: (p.x * 3, .1 if abs(ph) > 1 else -.3, -.6 - u), (.20 if g == 'female' else .07) * K, .016, off=.004, seed=i, jitter=.1); h.garment(cast.torso(h), mat('wet%d' % (i % 3), (.05, .16, .03)[i % 3]), .018, .009); h.garment(cast.neckband(h, .15), mat('wet%d' % (i % 3), .05), .012, 0)
    g = group(b, x, y, up - 1.62, .05 * math.sin(i * 2.1), 1.0); HEADS.append((x, y, up - 1.62 + EMZ[-1])); return g
@plate(((.2, -4.6, 1.30), (1.0, 20, 3.35), 27), dict(gain=2.0, lift=.8, sky=(.12, .6, .6)))
def portada():
    water(-60, 70, -7, 95, 0, .02, .16); church(-1.0, 21, -6.4, 1.05); spa(25, 78, 8.2, 1.05); [ellipsoid(x, y, -4, rx, 9, h, mat('hill', .03), 48) for x, y, rx, h in ((25, 84, 40, 13.4), (-30, 96, 40, 14), (62, 92, 30, 18), (-70, 90, 30, 19))]; q = random.Random(5); [cypress(12 + i * 1.9 + q.random(), 68 + q.random() * 5, 5 + q.random() * 3, .8, i) for i in range(4)]
    ellipsoid(5.6, 120, 34, 7, 7, 7, emit('moon', 3), 48); L = [(.30, 3.6), (1.30, 4.4), (2.15, 2.7), (2.75, 4.9), (.75, 6.4), (1.95, 6.8), (3.45, 6.3)]; [(drowned(i, x, y), ripples(x, y - .05, .02, 4, .30)) for i, (x, y) in enumerate(L)]
    person('mateo', 1.10, 1.1, -.74, -.05, 1.0, 'vacio', None, .16, False); ripples(1.10, 1.05, .02, 5, .26); aim(light(-1.6, -4.2, 2.6, 2600, .12, 'SPOT', spot=.62), (1.1, 3.2, .4)); aim(light(-18, 90, 60, 2.6, .03, 'SUN'), (0, 0, 0)); aim(light(-6, -14, 7, 1.5, .05, 'SUN'), (2, 8, 0)); boat(6.4, 10, -.42, .8)
def weed2(x, y, h, i): q = random.Random(i); [tube([(x + q.uniform(-.15, .15), y, -.1), (x + q.uniform(-.2, .2), y, h * .6), (x + q.uniform(-.5, .5), y, h)], .014, mat('reed', .03), 6, taper=lambda t: 1.1 - t) for _ in range(6)]

@plate(((-3.2, -6.4, 1.5), (4.2, 16, 4.0), 27), dict(gain=2.0, lift=.8, sky=(.12, .6, .6)))
def camino():
    ground(-30, 40, -8, 60, mat('soil', .3, 'stone', .7, .12), .25, .9, lambda x, y: max(0, y - 6) * .115 - 3 * max(0, -x - 9) * .12); pts = [(-1 + 3.2 * math.sin(t * 3.4) * (1 + t), -8 + 60 * t) for t in np.linspace(0, 1, 60)]
    for i in range(59): (x0, y0), (x1, y1) = pts[i], pts[i + 1]; z = lambda y: max(0, y - 6) * .115 + .06; obj('road', [(x0 - 1.5, y0, z(y0)), (x0 + 1.5, y0, z(y0)), (x1 + 1.5, y1, z(y1)), (x1 - 1.5, y1, z(y1))], [(0, 1, 2, 3)], mat('road', .6))
    car(-.6, .2, .06, 1.75); spa(13, 60, 5.6, 1.15); q = random.Random(3); [cypress(x, y, h, .6, i) for i, (x, y, h) in enumerate(((5.4, 9, 6), (7.2, 15, 6.5), (-6.6, 12, 6.4), (-8.6, 20, 7), (9.5, 24, 7)))]; tree(5.8, 2.2, 5, 6); ellipsoid(-16, 120, 52, 7, 7, 7, emit('moon', 3), 40); grass(-9, 9, -5, 8, 900, 3, .3, lambda x, y: abs(x - (-1 + 3.2 * math.sin((y + 8) / 60 * 3.4))) < 1.7); [tube([(3.3, y, 0), (3.3, y, 1.0)], .06, woodd()) for y in (-3, -1, 1, 3, 5)]; tube([(3.3, -3, .8), (3.3, 5, .8)], .03, woodd()); aim(light(-20, 90, 60, 1.6, .03, 'SUN'), (0, 0, 0)); moonlight(-.6, 1.6)
def car(x, y, z, rot):
    def b():
        k = mat('carp', .05, rough=.12); g = mat('glass', .03, rough=.05); c = mat('chrome', .75, rough=.12); side = [(-2.0, .32), (2.0, .32), (2.05, .7), (1.98, .84), (1.05, .93), (.5, 1.38), (-.75, 1.42), (-1.45, .98), (-2.0, .9), (-2.08, .6)]; o = prism(side, 1.5, k, (0, -.75, 0), bevel=.09); o.modifiers['b'].segments = 4; [setattr(p, 'use_smooth', True) for p in o.data.polygons]
        [prism([(.95, .95), (.48, 1.31), (-.12, 1.33), (-.12, .95)], .012, g, (0, s * .757 - .006, 0), bevel=0) for s in (-1, 1)]; [prism([(-.2, .95), (-.2, 1.33), (-.7, 1.34), (-1.2, .97)], .012, g, (0, s * .757 - .006, 0), bevel=0) for s in (-1, 1)]; [lathe(a, s * .72 - .09, .33, [(.33, 0), (.35, .04), (.35, .14), (.33, .18)], mat('tyre', .02), 28, 'Y') for a in (-1.25, 1.3) for s in (-1, 1)]; [lathe(a, s * .82 - (.0 if s < 0 else .0), .33, [(.18, -.01), (.16, .02), (.05, .03), (.001, .03)], c, 22, 'Y') for a in (-1.25, 1.3) for s in (1,)]; [lathe(a, -.82, .33, [(.18, .01), (.16, -.02), (.05, -.03), (.001, -.03)], c, 22, 'Y') for a in (-1.25, 1.3)]
        for s in (-1, 1): o = lathe(2.02, s * .52, .66, [(.12, 0), (.11, .04), (.001, .06)], emit('hl', 25), 20, 'X'); l = light(2.25, s * .52, .66, 900, .05, 'SPOT', spot=.7); aim(l, (9, s * .8, .1))
        box(2.08, 0, .36, .06, 1.5, .1, c, .02); box(-2.12, 0, .36, .06, 1.5, .1, c, .02); [box(-2.09, s * .55, .6, .03, .2, .1, mat('tail', rgb=(.62, .015, .02)), .01) for s in (-1, 1)]
    return group(b, x, y, z, rot)

@plate(((.0, 2.15, 1.30), (.30, 4.1, 1.12), 36), dict(gain=1.9, lift=.85), wk=.03)
def cuerpo():
    sets.biblioteca('p'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == 'LIGHT']; light(-.55, 2.1, 1.75, 34, .08); light(-.85, 4.5, 1.6, 30, .06); light(1.6, 5.4, 2.4, 14, .1)
@plate(((0, -3.1, -.1), (0, 0, .46), 40), dict(gain=2.2, lift=.8), rays=(710, 400, 330))
def campana(): bell(0, 0, 0, 1.0, (.05, .32, 0)); bubbles(90, -1.7, 1.7, -1.5, .8, -.7, 1.6); aim(light(-2.6, -2.6, 3.4, 260, .3, 'AREA'), (0, 0, .4)); light(1.9, -1.2, -.6, 24, .2)
@plate(((-5.6, 1.9, 1.35), (6.6, 2.0, .98), 27), dict(gain=2.2, lift=.8), wk=.012)
def nino(): sets.pasillo('p'); person('mateo', 1.2, 2.0, 0, -pi / 2, 1.0, 'vacio'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == 'LIGHT']; light(3.2, 2.0, 2.6, 90, .1); light(-3.6, 1.4, 2.2, 12, .2); light(-.7, 1.7, 1.9, 16, .1)
@plate(((.05, -2.75, .98), (.04, 6, .86), 33), dict(gain=1.5, lift=.85, line=2.0, sky=(.7, 1.1, .5)), size=(1140, 960), wk=.7)
def foto(): church(-1.6, 7.0, 0, .55); ground(-14, 14, -4, 24, mat('soil2', .55, 'stone', .7, .3), .05, .5); HL = {'upperarm01.L': [((0, 1, 0), -.28)], 'upperarm01.R': [((0, 1, 0), .02)]}; HR = {'upperarm01.R': [((0, 1, 0), .28)], 'upperarm01.L': [((0, 1, 0), -.02)]}; person('mateo', -.30, 0, 0, .08, 1.0, 'sonrie', HL, .42); person('blanca', .30, .02, 0, -.08, .94, 'sonrie', HR, .42); aim(light(-1.4, -3.2, 1.9, 46, .5, 'AREA'), (0, 0, 1.0)); aim(light(-8, -8, 10, 2.6, .03, 'SUN'), (0, 3, 0)); hills(40)
def hills(y, z=0): [ellipsoid(x, y + (i % 2) * 6, z - 6, 26, 6, h, mat('hill2', .25), 40) for i, (x, h) in enumerate(((-50, 13), (-24, 11), (4, 14), (30, 11), (56, 15)))]
def shaft(who, e, pose, cam_z=3.6):
    """Looking down a stone shaft at someone who is looking up from black water."""
    stonewall(-1.15, 1.15, 1.1, 4.6, -.6, seed=2); [group(lambda: stonewall(-1.3, 1.3, 0, 4.6, -.6, seed=5 + s), s * 1.12, 0, 0, pi / 2) for s in (-1, 1)]; water(-1.2, 1.2, -1.4, 1.2, .72, .012, .02); person(who, 0, 0, 0, 0, 1.0, e, pose, .16, False)
UPLOOK = {'neck01': [((1, 0, 0), -.32)], 'neck02': [((1, 0, 0), -.25)], 'head': [((1, 0, 0), -.42)], 'upperarm01.L': [((1, 0, 0), -2.2)], 'upperarm01.R': [((1, 0, 0), -2.35)], 'lowerarm01.L': [((0, 1, 0), .5)], 'lowerarm01.R': [((0, 1, 0), -.5)]}
def ripples(x, y, z, n=5, r0=.2):
    # Rings around a body in the water
    for i in range(n): r = r0 + i * .085 + i * i * .012; tube([(x + math.cos(a) * r * 1.25, y + math.sin(a) * r * .9, z + .004) for a in np.linspace(.3 * i, .3 * i + 2 * pi * (.92 - .1 * i), 60)], .0042 - i * .0005, mat('ring', .85), 6)
def well(who, e, z, tilt=.42, headk=.16):
    """Someone up to the chest in black water at the bottom of a stone shaft, looking up at us."""
    stonewall(-1.5, 1.5, 1.0, 4.6, -.6, seed=2); [group(lambda: stonewall(-2.4, 1.3, 0, 4.6, -.6, seed=5 + s), s * 1.25, 0, 0, pi / 2) for s in (-1, 1)]; water(-1.4, 1.4, -3.2, 1.2, z, .012, .02); t = -tilt / 3
    person(who, 0, 0, 0, 0, 1.0, e, {'neck01': [((1, 0, 0), t)], 'neck02': [((1, 0, 0), t)], 'head': [((1, 0, 0), t)]}, headk, False); ripples(0, -.06, z)
@plate(((.13, -1.75, 1.98), (.13, 0, 1.13), 62), dict(gain=1.8, lift=.8), wk=.03)
def recuerdo():
    mat('boy', .022); well('mateo', 'sonrie', 1.0, .36, .26); r = [(.62, -1.75, 2.35), (.52, -1.15, 1.72), (.40, -.55, 1.22), (.31, -.27, .98), (.29, -.2, .7)]
    c = [Vector(q) for q in r]; P = [c[0]]
    for a, b in zip(c[:-1], c[1:]): P += [a.lerp(b, t) for t in np.linspace(.05, 1, 40)]
    for q in range(3): tube([(v.x + math.cos(i * .55 + q * 2.094) * .013, v.y, v.z + math.sin(i * .55 + q * 2.094) * .013) for i, v in enumerate(P)], .0125, mat('rope', .75), 7)
    aim(light(-.5, -1.5, 2.5, 200, .1, 'SPOT', spot=.62), (.08, 0, 1.02)); light(.9, .55, 2.2, 10, .1); light(-.9, -.4, 2.9, 12, .3)
@plate(((-.12, -2.3, 2.75), (-.04, 0, 1.42), 54), dict(gain=1.8, lift=.8), wk=.03)
def lerma_pozo():
    well('lerma', 'miedo', 1.02, .55, .16)
    for s in (-1, 1):
        for q in range(3): tube([(s * .5 + math.cos(i * .5 + q * 2.094) * .014, -.28 - .14 * i / 110, .9 + 3.2 * i / 110 + math.sin(i * .5 + q * 2.094) * .014) for i in range(111)], .014, mat('rope', .75), 7)
    box(0, .34, 1.06, 1.25, .1, .07, woodl(), .01); aim(light(-.6, -1.7, 3.3, 300, .1, 'SPOT', spot=.62), (0, 0, 1.4)); light(.95, .5, 2.8, 16, .1); light(-.9, -.4, 3.4, 18, .3)
@plate(((2.2, -9, 2.2), (-.5, 16, 3.6), 26), dict(gain=1.5, lift=.75, sky=(.8, 1.3, .3)), wk=.35, rays=(760, 330, 260))
def amanecer():
    ground(-34, 34, -10, 70, mat('mud', .3, 'stone', .6, .14), .22, .6); church(-3.0, 15, 0, 1.0); q = random.Random(9)
    for x, y, W in ((-15, 10, 5), (-13, 20, 5), (12, 9, 5), (14, 19, 6), (-19, 28, 6), (9, 30, 6)): stonewall(x - W / 2, x + W / 2, y, 2.4, seed=int(x + 40), broken=.5); [group(lambda: stonewall(-1.6, 1.6, 0, 2.0, seed=int(y) + s, broken=.5), x + s * W / 2, y - 1.6, 0, pi / 2) for s in (-1, 1)]
    [ellipsoid(q.uniform(-16, 16), q.uniform(-4, 30), .02, .5 + q.random() * 1.6, .3 + q.random() * .8, .03, mat('water', .012, rough=.07), 26) for _ in range(34)]; rocks([(q.uniform(-14, 14), q.uniform(-5, 14), .1 + q.random() * .3) for _ in range(50)]); hills(60); ellipsoid(4, 110, 12, 12, 12, 12, emit('sun', 6), 48); [person(w, x, y, 0, pi + r, 1.0, 'n') for w, x, y, r in (('reme', 1.1, -3.6, .1), ('vera', 1.85, -3.7, -.1), ('celso', 3.7, -3.2, -.15), ('tomas', -.6, -2.6, .1))]; aim(light(6, 90, 34, 3.2, .02, 'SUN'), (0, 0, 0)); aim(light(-20, -20, 26, .9, .06, 'SUN'), (0, 10, 0))
@plate(((0, -2.55, 1.42), (0, 0, 1.425), 74), dict(inker.FACE, sky=(.8, 1.2, .5)), wk=.35)
def retrato(): mat('boy', .025); church(-1.2, 12, -1.0, .62); ground(-14, 14, -3, 30, mat('mud2', .6, 'stone', .7, .3), .05, .6); hills(40); person('reme', -.36, .12, 0, .1, 1.0, 'sonrie'); aim(light(-1.3, -2.6, 1.9, 60, .5, 'AREA'), (0, 0, 1.3)); aim(light(-9, -10, 5, 2.0, .06, 'SUN'), (0, 0, 1))
@plate(((0, -2.55, 1.42), (0, 0, 1.425), 74), dict(inker.FACE, sky=(.8, 1.2, .5)), wk=.35)
def retrato3(): mat('boy', .025); church(-1.2, 12, -1.0, .62); ground(-14, 14, -3, 30, mat('mud2', .6, 'stone', .7, .3), .05, .6); hills(40); person('reme', -.36, .12, 0, .1, 1.0, 'sonrie'); person('mateo', .0, -.26, .02, 0, 1.0, 'sonrie'); aim(light(-1.3, -2.6, 1.9, 60, .5, 'AREA'), (0, 0, 1.3)); aim(light(-9, -10, 5, 2.0, .06, 'SUN'), (0, 0, 1))
@plate(((0, -.75, 2.35), (0, 5.4, .55), 24), dict(gain=1.9, lift=.85), wk=.01)
def mesa(): sets.comedor('p'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == 'LIGHT' and o.data.energy > 40]; g = chair(0, .95, 0, pi, 1.0); [setattr(o.data, 'materials', o.data.materials) for o in ()]; cushion(0, .95, .49, .46, .45, .06, mat('red', rgb=(.62, .015, .02))); light(0, 3.4, 2.2, 90, .15)
@plate(((.42, 1.75, 1.52), (.02, 5.6, .90), 35), dict(gain=1.9, lift=.85), wk=.012)
def mesa10():
    """Someone has sat the dead man down to dinner, in the flooded dining room."""
    c_ = sets.candelabra; sets.candelabra = lambda *a, **k: None; sets.comedor('p'); sets.candelabra = c_; [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == 'LIGHT']; sets.anselmo_seated(0, 5.50, .06); candelabra(-.62, 4.72, .78, 2, True, .8); water(-5.4, 5.4, .1, 7.3, .50, .012, .06); light(-.62, 4.62, 1.45, 34, .08); light(.10, 4.55, 2.05, 40, .06); light(.9, 3.2, 2.2, 34, .1); light(-1.4, 6.6, 2.4, 14, .1)
def cuadrilla_fig(kind, x, y, rot, s=1.0):
    """One man of the 1949 crew: the thin engineer with his pipe, the foreman, the workers."""
    def b():
        ing = kind == 'ing'; h = Human('male', {'young': .55, 'old': .45} if ing else {'young': .8, 'old': .2} if kind != 'cap' else {'young': .6, 'old': .4}, {'head/head-oval': .7, 'nose/nose-scale-vert-incr': .4} if ing else {'head/head-rectangular': .6, 'chin/chin-width-incr': .4}, eye=.3, expr='n', weight='min' if ing else 'average', muscle='min' if ing else 'max', pose=cast.ARMS); h.skin(); h.eyeballs(iris=.5, col=.1); h.brows(1.5); K = h.k; em = h.em; h.hair(BLACK(), 240, cast.swept(1.0, .4), .07 * K, .012, off=.004, seed=int(x * 9) + 5)
        if ing: cast.specs(h); cast.suit(h, tone=.10, tie=True, vest=.3); m = h.mouth(); tube([(m[0] - .010, m[1] - .010, m[2]), (m[0] - .055, m[1] - .050, m[2] - .020), (m[0] - .080, m[1] - .060, m[2] - .022)], .0065, mat('pipe', .03), 8); lathe(m[0] - .086, m[1] - .064, m[2] - .040, [(.014, 0), (.023, .010), (.024, .052), (.018, .052), (.016, .016)], mat('pipe', .03), 16)
        elif kind == 'cap': cast.beard(h, BLACK(), walrus=True, thick=1.2, n=140); cast.suit(h, tone=.30, vest=.12)
        else: h.garment(cast.torso(h), mat('smock%d' % (int(x * 7) % 3), (.55, .25, .75)[int(x * 7) % 3]), .02, .008); h.garment(cast.neckband(h, .15), mat('smock0', .55), .014, 0); lathe(0, h.hc.y - .01, em[2] + .070 * K, [(.098 * K, 0), (.112 * K, .012), (.10 * K, .04), (.05 * K, .055), (.001, .058)], mat('capx', .06), 30).scale = (1, 1.15, 1)
        sprites.lower(h, 'tomas', None)
    return group(b, x, y, 0, rot, s)
@plate(((-.02, -3.35, 1.52), (-.02, 0, 1.40), 37), dict(gain=1.6, lift=.85, line=.7, wob=.6, sky=(.75, 1.1, .4)), size=(1240, 780), wk=.45)
def cuadrilla():
    """The dam crew, September 1949."""
    mat('paperw', .5); stonewall(-6, 6, 3.2, 1.25, seed=4); ground(-14, 14, -4, 3.2, mat('soil2', .55, 'stone', .7, .3), .04, .4); hills(40); L = [('ing', -1.36, -.04, .10), ('cap', -.72, .02, .06)] + [('w', x, y, r) for x, y, r in ((-.10, .30, .05), (.42, .12, -.03), (.98, .32, -.08), (1.44, .08, -.12), (-.42, .72, 0), (.70, .78, 0))]; [cuadrilla_fig(k, x, y, r) for k, x, y, r in L]; aim(light(-1.4, -3.6, 2.4, 120, .5, 'AREA'), (0, 0, 1.1)); aim(light(-8, -8, 10, 2.4, .03, 'SUN'), (0, 3, 0))
def younger(fn):
    w, g = cast.WHITE, cast.GREY; cast.WHITE = cast.GREY = BLACK
    try: return fn()
    finally: cast.WHITE, cast.GREY = w, g
@plate(((.16, -2.75, 1.52), (.16, 0, 1.36), 35), dict(gain=1.6, lift=.85, line=.7, wob=.6), size=(1240, 900), wk=.10)
def cena49():
    """1 November 1949, 23:05. Dinner at the engineer's. One chair is empty."""
    P_ = mat('paperw', .50, 'stone', .55, .05); box(0, 1.9, 0, 8, .06, 3.4, P_); box(0, 1.86, 0, 8, .05, .95, woodd()); window(-1.0, 1.86, 1.02, 1.05, 1.55, night=.012, curtains=True); tw = mat('towerw', .9); box(-1.08, 1.83, 1.25, .11, .01, .42, tw, 0); prism([(-.085, 0), (.085, 0), (0, .20)], .01, tw, (-1.08, 1.83, 1.67), bevel=0); [box(-1.105 + i * .05, 1.822, 1.50, .025, .01, .08, mat('black', .01), 0) for i in (0, 1)]
    d = mat('dial', .93); lathe(.62, 1.82, 2.02, [(.21, 0), (.22, .03), (.18, .035), (.18, .02), (.001, .02)], woodd(), 40, 'Y').rotation_euler = (pi / 2, 0, 0); lathe(.62, 1.80, 2.02, [(.175, 0), (.001, .004)], d, 40).rotation_euler = (pi / 2, 0, 0); hand = lambda a, L, w: tube([(.62, 1.785, 2.02), (.62 + math.sin(a) * L, 1.785, 2.02 + math.cos(a) * L)], w, mat('black', .01), 6); hand(math.radians(-27.5), .095, .010); hand(math.radians(30), .145, .007); [tube([(.62 + math.sin(a) * .145, 1.787, 2.02 + math.cos(a) * .145), (.62 + math.sin(a) * .168, 1.787, 2.02 + math.cos(a) * .168)], .005, mat('black', .01), 5) for a in np.arange(12) * pi / 6]
    lo = .26; younger(lambda: (person('celso', -1.22, .62, -lo, .16, 1.0, 'triste', None, .10, False), person('eladio', -.36, .70, -lo, .05, .97, 'n', None, .10, False), person('anselmo', .46, .66, -lo, -.06, 1.0, 'miedo', None, .10, False), person('reme', 1.92, 1.10, -.06, -.62, 1.0, 'miedo', None, .10, False)))
    ct = mat('coatd', .20); cushion(-1.22, .36, 1.00, .52, .20, .16, ct); tube([(-1.38, .28, 1.04), (-1.44, .16, .96), (-1.46, .12, .82)], .055, ct, 10); lathe(-1.46, .12, .74, [(.058, 0), (.062, .02), (.056, .06)], mat('fur3', .75), 16)
    cl = mat('clothw', .92); box(0, .02, .74, 3.7, .78, .03, cl, .01); box(0, -.36, .20, 3.7, .02, .56, cl, .004); [tube([(x, -.375, .74), (x + .02, -.385, .22)], .012, cl, 6) for x in ()]
    [sets.setting(x, .06, .77, 1) for x in (-1.22, -.40, .42)]; sets.setting(1.22, .06, .77, 1); chair(1.36, .78, 0, .42, 1.05); candelabra(.02, -.02, .77, 2, True, .9); lathe(1.86, .55, 1.02, [(.05, 0), (.15, .03), (.18, .10), (.17, .14), (.05, .19), (.02, .21), (.001, .22)], mat('china', .92), 28)
    lathe(-.78, .16, .77, [(.035, 0), (.04, .02), (.035, .16), (.014, .2), (.014, .27)], mat('bottle', .04, rough=.12), 16); aim(light(-1.0, -3.0, 2.3, 120, .22, 'AREA'), (0, .4, 1.1)); light(0, .6, 2.9, 24, .3)
def torn4(img, k=1.0):
    """The dinner photograph, torn in four strips, one per guest: the whole print on black, and each piece on its own transparent sheet."""
    import cv2; H, W = int(820 * k), int(1420 * k); ph = cv2.resize(img, (int(860 * k), int(624 * k)), interpolation=cv2.INTER_AREA); b = int(22 * k); card = np.full((ph.shape[0] + b * 3, ph.shape[1] + b * 2, 3), (240, 234, 220), np.uint8); card[b:b + ph.shape[0], b:b + ph.shape[1]] = ph; h, w = card.shape[:2]; q = np.random.RandomState(11)
    yy, xx = np.mgrid[0:h, 0:w]; cut = []
    for c in (.272, .478, .690): ys = np.linspace(0, h, 30); cut.append(np.interp(yy, ys, [w * c + q.randint(-11, 12) * k + (y / h - .5) * w * .035 * (1 if c != .478 else -1) for y in ys]))
    g = 1.5 * k; lo = [np.full((h, w), -9.)] + cut; hi = cut + [np.full((h, w), w + 9.)]; P = [np.dstack([card, (((xx > a + g) & (xx < b_ - g)) * 255).astype(np.uint8)]) for a, b_ in zip(lo, hi)]
    bgd = lambda: np.where((np.abs(((np.mgrid[0:H, 0:W][1] * .5 + np.mgrid[0:H, 0:W][0] * .87) / (8 * k)) % 1 - .5) * 2 < .62 * np.clip(1 - np.hypot((np.mgrid[0:H, 0:W][1] - W / 2) / (W * .62), (np.mgrid[0:H, 0:W][0] - H / 2) / (H * .72)), 0, 1))[..., None], np.array([92, 86, 78], np.uint8), np.array([13, 11, 14], np.uint8)).astype(np.uint8)
    def lay(which, rot=1.6, s=1.0):
        o = bgd(); a = np.zeros((h, w), np.uint8)
        for i in which: a = np.maximum(a, P[i][..., 3])
        a = cv2.GaussianBlur(a, (0, 0), .7); cx, cy = (w / 2, h / 2) if len(which) > 1 else (w * (.14, .375, .584, .845)[which[0]], h * .52); M_ = cv2.getRotationMatrix2D((cx, cy), rot, s); M_[:, 2] += (W / 2 - cx, H / 2 - cy); c = cv2.warpAffine(card, M_, (W, H), flags=cv2.INTER_CUBIC); m = cv2.warpAffine(a, M_, (W, H))[..., None] / 255.; return (o * (1 - m) + c * m).astype(np.uint8)
    return lay((0, 1, 2, 3)), [lay((i,), (-3, 4, 3, -4)[i], 1.12) for i in range(4)], P
@plate(((0, -1.75, 1.46), (0, 0, 1.36), 62), dict(**inker.FACE), wk=.06)
def carcel(): stonewall(-2, 2, 1.4, 3, seed=3); person('reme', 0, 0, 0, 0, 1.0, 'sonrie', low=False); [tube([(x, -.62, 0), (x, -.62, 3)], .011, iron(), 8) for x in np.arange(-.81, .9, .18)]; [tube([(-1, -.62, z), (1, -.62, z)], .013, iron(), 8) for z in (1.02, 1.72)]; tube([(-.36, -.66, 1.03), (-.18, -.69, .99), (0, -.67, 1.05), (.18, -.69, .99), (.36, -.66, 1.03)], .013, mat('red', rgb=(.62, .015, .02))); aim(light(-1.0, -1.7, 2.5, 34, .2, 'AREA'), (0, 0, 1.4)); aim(light(1.4, .9, 2.4, 20, .2, 'AREA'), (0, 0, 1.4))
@plate(((.3, -4.6, 1.5), (0, 20, 1.75), 32), dict(gain=1.3, lift=.7, sky=(.55, 1.2, .4)), wk=.7)
def orilla(): water(-50, 50, 1.6, 90, -.3, .03, .16); ground(-14, 14, -5, 3.2, mat('mud', .3, 'stone', .6, .14), .08, .3, lambda x, y: -.25 * max(0, y - 1.2)); person('reme', -.42, -.2, 0, pi + .08); person('vera', .42, -.2, 0, pi - .1); hills(90); boat(-3.6, 2.2, -.4, .3); rocks([(x, 1.6 + (i % 3) * .3, .2 + (i % 4) * .08) for i, x in enumerate(np.arange(-7, 8, .9)) if abs(x) > 1.4]); grass(-7, 7, -4, 1.2, 500, 4, .3); aim(light(20, 60, 40, 1.4, .1, 'SUN'), (0, 0, 0))
def cell(who, e):
    stonewall(-2.4, 2.4, 1.9, 3, seed=4); [tube([(x, 0, 0), (x, 0, 2.9)], .02, iron(), 8) for x in .05 + .14 + np.arange(-8, 8) * .28]; [tube([(-2, 0, z), (2, 0, z)], .024, iron()) for z in (1.25, 2.2)]; water(-2.6, 2.6, -2.2, 1.9, 1.02, .016, .03); A = {'upperarm01.L': [((1, 0, 0), -1.25)], 'upperarm01.R': [((1, 0, 0), -1.4)], 'lowerarm01.L': [((1, 0, 0), -.7)], 'lowerarm01.R': [((1, 0, 0), -.6)]}; person(who, .05, .52, 0, 0, 1.0, e, A, .12, False); sets.grate(1.3, 1.74, 2.1); light(-.55, -1.0, 2.0, 46, .1); light(1.3, 1.2, 2.5, 26, .06)
@plate(((-.25, -1.95, 1.62), (.05, .5, 1.42), 40), dict(gain=1.9, lift=.85), wk=.03)
def reja_tomas(): cell('tomas', 'miedo')
@plate(((-.25, -1.95, 1.55), (.05, .5, 1.36), 40), dict(gain=1.9, lift=.85), wk=.03)
def reja_candela(): cell('candela', 'miedo')
@plate(((0, -1.5, 1.35), (0, .1, 0), 36), dict(gain=2.3, lift=.8), wk=.05)
def cofia():
    n = 240; V = []
    for j in range(n + 1):
        for i in range(n + 1): x, y = -2.4 + 4.8 * i / n, -1.6 + 4.2 * j / n; d = math.hypot(x, y - .1); V.append((x, y, .02 * math.cos(d * 26) * math.exp(-d * 1.0)))
    obj('rip', V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat('water', .012, rough=.07), smooth=True); w = linen(); o = lathe(0, .1, .0, [(.17, 0), (.18, .03), (.14, .1), (.06, .14), (.001, .15)], w, 40); o.rotation_euler = (.35, .2, 0); o.scale = (1.2, .85, 1)
    for i in range(30): a = pi * 2 * i / 30; q = cushion(0, 0, 0, .042, .014, .07, w); q.location = (math.cos(a) * .215, .1 + math.sin(a) * .155, .0); q.rotation_euler = (.5, .2, a + pi / 2 + (.4 if i % 2 else -.4))
    R_ = mat('red', rgb=(.62, .015, .02)); [tube([(.2 + t * .9, -.02 - .16 * math.sin(t * 5) + j * .035 - t * .2, .02 + .008 * math.sin(t * 20 + j)) for t in np.linspace(0, 1, 40)], .021, R_, 8, taper=lambda t: 1 + .12 * math.sin(t * 120)) for j in range(4)]; aim(light(1.2, 2.4, 2.4, 90, .5, 'AREA'), (0, 0, 0)); light(-1.2, -.6, 1.6, 22, .2)
@plate(((.25, -1.15, 1.66), (0, 0, 1.56), 42), dict(gain=1.9, lift=.85), wk=.05)
def escafandra(): diving_suit(0, 0, 0, .22, 1.0, False); water(-3, 3, -1.4, 3, 1.18, .012, .03); bubbles(26, -.8, .8, -.5, .5, 1.2, 2.1, 4); aim(light(-1.3, -1.5, 2.8, 50, .2, 'AREA'), (0, 0, 1.5)); aim(light(1.2, .8, 2.2, 24, .2, 'AREA'), (0, 0, 1.5))

def rays(img, cx, cy, r0, seed=1, n=170, dark=True):
    """Manga focus lines burst from a point."""
    import cv2; h, w = img.shape[:2]; q = np.random.RandomState(seed); m = np.zeros((h * 2, w * 2), np.uint8); k = w / 1420
    for _ in range(n): a = q.rand() * 6.283; r = r0 * k * (.85 + .7 * q.rand()) * 2; L = 2400 * k * 2; wd = (.004 + .012 * q.rand()); p = np.array([[cx * k * 2 + math.cos(a) * r, cy * k * 2 + math.sin(a) * r], [cx * k * 2 + math.cos(a - wd) * L, cy * k * 2 + math.sin(a - wd) * L], [cx * k * 2 + math.cos(a + wd) * L, cy * k * 2 + math.sin(a + wd) * L]]); cv2.fillPoly(m, [p.astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; return (img * (1 - m) + np.array([13, 11, 14], np.float32) * m).astype(np.uint8)
def torn(img, k=1.0):
    """Mounts a render as a hand-tinted photograph; returns the whole print and its torn half on black."""
    import cv2; H, W = int(820 * k), int(1420 * k); ph = cv2.resize(img, (int(748 * k), int(630 * k)), interpolation=cv2.INTER_AREA); b = int(24 * k); card = np.full((ph.shape[0] + b * 4, ph.shape[1] + b * 2, 3), (240, 234, 220), np.uint8); card[b:b + ph.shape[0], b:b + ph.shape[1]] = ph; a = np.full(card.shape[:2], 255, np.uint8); q = np.random.RandomState(4); mid = card.shape[1] // 2
    pts = [[mid + q.randint(-16, 17) * k, y] for y in np.linspace(0, card.shape[0], 34)]; half = np.zeros_like(a); cv2.fillPoly(half, [np.array([[0, 0]] + pts + [[0, card.shape[0]]], np.int32)], 255, cv2.LINE_AA)
    def place(c, al, rot, dx):
        M_ = cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), rot, 1.05); M_[:, 2] += (W / 2 - c.shape[1] / 2 + dx * k, H / 2 - c.shape[0] / 2); bg = np.full((H, W, 3), (13, 11, 14), np.uint8); yy, xx = np.mgrid[0:H, 0:W]; st = np.abs(((xx * .5 + yy * .87) / (8 * k)) % 1 - .5) * 2; g = np.clip(1 - np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .72)), 0, 1); bg = np.where((st < g * .75)[..., None], np.array([92, 86, 78], np.uint8), bg); i = cv2.warpAffine(c, M_, (W, H), flags=cv2.INTER_AREA); m = cv2.warpAffine(al, M_, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255; return (bg * (1 - m) + i * m).astype(np.uint8)
    full = card.copy(); cv2.polylines(full, [np.array(pts, np.int32)], False, (20, 17, 20), max(1, int(3 * k)), cv2.LINE_AA); return place(card, half, 4, 90), place(full, a, -3, 0)
def kidnose(rgb):
    # At this scale the modelled nose is a black blot: a single pen mark instead
    import cv2
    for x, y, rx, ry in ((501, 413, 15, 10), (768, 484, 15, 14)):
        m = np.zeros(rgb.shape[:2], np.uint8); cv2.ellipse(m, (x, y - (3 if ry > 11 else 0)), (rx, ry), 0, 0, 360, 255, -1); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None] / 255.; rgb = (rgb * (1 - m) + np.array([238, 232, 216]) * m).astype(np.uint8)
        cv2.ellipse(rgb, (x + 1, y + 1), (5, 4), 0, 25, 155, (14, 11, 13), 2, cv2.LINE_AA)
    cv2.ellipse(rgb, (785, 490), (6, 9), 0, -75, 75, (14, 11, 13), 2, cv2.LINE_AA)   # the half-moon on her cheek
    m = np.zeros(rgb.shape[:2], np.uint8); cv2.rectangle(m, (727, 556), (751, 629), 255, -1); cv2.rectangle(m, (791, 556), (811, 629), 255, -1); rgb[m > 0] = (238, 232, 216)   # plain bodice
    return rgb
NOSES = {'retrato': [(309, 372, 21, 36, 1.0, -22)], 'retrato3': [(309, 372, 21, 36, 1.0, -22), (710, 655, 26, 17, 1.0)], 'recuerdo': [(529, 314, 29, 18, 1.0)]}
def pennose(rgb, k, L):
    # Replaces the modelled nose by two nostrils and the shadow under the tip
    import cv2
    pap = np.array([238, 232, 216.])
    for x, y, rx, ry, s, *o in L:
        x, y, rx, ry = (int(v * k) for v in (x, y, rx, ry)); m = np.zeros(rgb.shape[:2], np.uint8); cv2.ellipse(m, (x, y + int((o or [0])[0] * k)), (rx, ry), 0, 0, 360, 255, -1); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] / 255.; rgb = (rgb * (1 - m) + pap * m).astype(np.uint8); q = s * k
        cv2.ellipse(rgb, (x, y + int(3 * q)), (int(8 * q), int(5 * q)), 0, 25, 155, (14, 11, 13), max(1, int(2.6 * q)), cv2.LINE_AA)
        for d in (-1, 1): cv2.ellipse(rgb, (x + int(d * 13 * q), y + int(3 * q)), (int(4 * q), int(3 * q)), d * 20, 190, 350, (14, 11, 13), max(1, int(2.4 * q)), cv2.LINE_AA)
        cv2.line(rgb, (x + int(9 * q), y - int(13 * q)), (x + int(13 * q), y - int(5 * q)), (14, 11, 13), max(1, int(2 * q)), cv2.LINE_AA)
    return rgb
def drawn_vera(rgb, z, e, cx, eye_y, k, front=None):
    """Lays the drawn Vera over a plate. (cx, eye_y): where her eyes go; front: nearer things (by depth) stay in front of her."""
    import vera2d, cv2
    H, W = rgb.shape[:2]; vera2d.MARK = True; im, _ = vera2d.bgra(vera2d.draw(e, W=860, H=1060)); M = np.float32([[k, 0, cx - 410 * k], [0, k, eye_y - 322 * k]]); f = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC; c = cv2.warpAffine(im[..., 2::-1], M, (W, H), flags=f); a = cv2.warpAffine(im[..., 3], M, (W, H), flags=cv2.INTER_LINEAR)
    if front: a = np.where(z < front, 0, a).astype(np.uint8)
    q = cv2.dilate(a, np.ones((3, 3), np.uint8))[..., None] / 255.; a = a[..., None] / 255.; rgb = rgb * (1 - q) + np.array([13, 11, 14]) * q; return (rgb * (1 - a) + c * a).astype(np.uint8)
def cv2_save(rgb): inker.save('png/cuadrilla_raw.png', rgb)
def make(n, k=1.0, spp=14):
    p = PL[n]; reset(); p['fn'](); loc, tgt, lens = p['cam']; world(p['wk']); camera(loc, tgt, lens); W, H = p['size']; path = f'exr/cg_{n}.exr'; render(path, int(W * k), int(H * k), spp); P = inker.load(path); rgb, a, d = inker.ink(P, p['ink'])
    if p.get('rays'):
        ry = rays(rgb, *p['rays']); rgb = np.where((P['z'] > 900)[..., None], ry, rgb) if n == 'amanecer' else ry
    if n == 'foto': inker.save('png/foto_raw.png', rgb); rgb = kidnose(rgb); a_, b_ = torn(rgb, k); inker.save('png/cg_foto.jpg', a_); inker.save('png/cg_fotoentera.jpg', b_); return a_, b_
    if n == 'cuadrilla': cv2_save(rgb); return rgb, d
    if n == 'cena49': inker.save('png/cena49_raw.png', rgb); full, pcs, P4 = torn4(rgb, k); inker.save('png/cg_cena49.jpg', full); return full, (pcs, P4)
    if n in NOSES: rgb = pennose(rgb, k, NOSES[n])
    if n.startswith('retrato'): rgb = drawn_vera(rgb, P['z'], 'sonrie', 1110 * k, 362 * k, .96 * k, 2.45 if n == 'retrato3' else None)
    inker.save(f'png/cg_{n}.jpg', rgb); return rgb, d
if __name__ == '__main__':
    k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    for n in (list(PL) if sys.argv[1] == 'all' else sys.argv[1].split(',')):
        t = time.time()
        try: make(n, k, 10); print('DONE cg', n, round(time.time() - t, 1), flush=True)
        except Exception as ex: import traceback; print('FAIL', n, repr(ex)); traceback.print_exc()
