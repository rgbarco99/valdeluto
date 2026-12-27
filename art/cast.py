"""cast.py - The nine guests, the photographer and the child. bust(name, expr, ...) builds one of them ready to render."""
from human import *
ARMS = {'upperarm01.L': [((0, 1, 0), .5)], 'upperarm01.R': [((0, 1, 0), -.5)], 'clavicle.L': [((0, 1, 0), .12)], 'clavicle.R': [((0, 1, 0), -.12)]}
BLACK = lambda: mat('hairk', .015, rough=.32); WHITE = lambda: mat('hairw', .86); GREY = lambda: mat('hairg', .42)

def torso(h, zmin=None): return lambda c, f: h.nw[f].mean() < .62 and c[2] > (zmin if zmin is not None else h.em[2] - .75)
def neckband(h, top): return lambda c, f: h.nw[f].mean() > .3 and c[2] < h.em[2] - top * h.k and (c[1] > h.em[1] + .03 or c[2] < h.em[2] - (top + .02) * h.k)
def not_hands(h): return lambda c, f: True

def OPEN(k): return {f'eyes/{s}-eye-height{i}-incr': k for s in 'lr' for i in (1, 2, 3)}
SLIM = {'torso/torso-scale-horiz-decr': .9, 'torso/torso-scale-depth-decr': .4}
def LID(k): return {f'eyes/{s}-eye-height{i}-decr': k for s in 'lr' for i in (2, 3)}
def vera(e='n', **k):
    """3D stand-in of the drawn Vera (vera2d.py) for the map and for distant or back views: chestnut bob, light trench coat, black jumper, red strap."""
    small = k.pop('bald', 0)
    h = Human('female', {'young': .84, 'child': .16}, {'head/head-round': .45, 'head/head-oval': .2, 'nose/nose-scale-horiz-decr': .5, 'nose/nose-point-up': .6, 'nose/nose-volume-decr': .45, 'chin/chin-width-decr': .55, 'mouth/mouth-angles-up': .6, **OPEN(.55), **SLIM}, eye=.60, expr=e, weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(lips=.28); h.eyeballs(iris=.60, col=.16, lid=1.7); h.brows(1.05, arch=.34); em = h.em; K = h.k; ch = mat('chest', .33); bk = mat('black', .01)
    ln_ = lambda p: np.interp(p, [0, .9, 1.25, 1.55, 2.0, 3.2], [.080, .066, .018, -.010, -.055, -.085])
    def fld(q, p, u, ph):
        if q.z > em[2] + .040 * K and abs(ph) < 1.4: return (-.95 + u * .75, -.75 + u * .55, .30 - u * 2.3) if q.x < .022 * K else (.60 - u * .3, -.1, -.1 - u * 1.4)
        if q.z > em[2] + .075 * K: return (q.x * 6 - .2, .5, .1 - u * 1.6)
        return (q.x * (1.0 + 9 * u ** 3), .12 + .5 * u ** 3, -1.1 + .5 * u ** 3)
    def ln(q, ph, r):
        if q.z > em[2] + .040 * K and abs(ph) < 1.4: return ((.115 + .02 * r.random()) if q.x < .022 * K else .080) * K
        if q.z > em[2] + .075 * K: return .15 * K
        return max(.05 * K, (q.z - em[2]) * .8 + .105 * K)
    if not small: h.hair(ch, 260, fld, ln, .030, line=ln_, off=.010, seed=7, jitter=.10, stiff=.6, spread=.9, flat=.32)
    p, n = h.project(.040 * K, em[2] - .046 * K, .001)
    if p: o = box(*p, .026 * K, .003, .011 * K, mat('plaster', .97), .002); o.rotation_euler = (0, .3, n.to_track_quat('-Y', 'Z').to_euler()[2])
    z0 = em[2] - .172 * K; bl = mat('black', .01); st = h.garment(torso(h), bl, .006, .002); nk = h.garment(neckband(h, .140), bl, .008, 0, smooth=3); co = mat('coat', .36 if small else .60); la = mat('coatlap', .24 if small else .50); my = h.hc.y + .045
    coat = h.garment(lambda c, f: h.nw[f].mean() < .42 and c[2] > em[2] - .75 and not (c[1] < my and abs(c[0]) < .040 + max(0, (min(c[2], z0 - .10) - (z0 - .36)) * .20)), co, .026, .010); B = h.bvh_of(st, coat, nk)
    for s in (-1, 1): h.decal([(s * .050, z0 + .014), (s * .104, z0 - .004), (s * .160, z0 - .118), (s * .126, z0 - .130), (s * .146, z0 - .160), (s * .058, z0 - .42), (s * .030, z0 - .42), (s * .064, z0 - .2)], B, la, .014, .007)
    collar(h, la, a0=.80, up=.070, rx=.084, ry=.082, wide=.044); R = RED(); B = h.bvh_of(st, coat, *[o for o in bpy.data.objects if o.name.startswith('decal')]); zc = z0 - .30
    for s in (-1, 1):
        for q in (0, 1, 2):
            pts = []
            for i in range(64):
                t = i / 63; x = s * (.080 - .024 * t + .018 * math.sin(t * 3.0)); a = t * 46 + q * 2.094; p = B.ray_cast(Vector((x, -2, z0 + .03 - t * .378)), Vector((0, 1, 0)))[0]
                if p: pts.append((p.x + math.cos(a) * .0080, p.y - .012 + math.sin(a) * .0048, p.z))
            tube(pts, .0066, R, 8)
    p = B.ray_cast(Vector((0, -2, zc)), Vector((0, 1, 0)))[0]; y = (p.y if p else -.12) - .045
    box(0, y, zc - .035, .125, .06, .078, mat('camb', .03), .006); box(0, y, zc + .042, .092, .05, .014, mat('steel', .6), .004)
    o = lathe(0, 0, 0, [(.028, 0), (.030, .02), (.024, .035), (.020, .028), (.001, .024)], mat('camb2', .05, rough=.2), 28); o.location = (0, y - .03, zc + .004); o.rotation_euler = (pi / 2, 0, 0)
    o = lathe(0, 0, 0, [(.012, 0), (.026, .008), (.042, .024), (.047, .040), (.044, .040), (.024, .015), (.001, .010)], mat('chrome', .86, rough=.15), 36); o.location = (-.096, y - .004, zc + .050); o.rotation_euler = (pi / 2, 0, 0)
    tube([(-.096, y + .004, zc + .03), (-.09, y + .004, zc - .04), (-.066, y, zc - .03)], .008, bk, 8); return h

def lerma(e='n', **k):
    h = Human('male', {'old': .75, 'young': .25}, {'head/head-oval': .5, 'nose/nose-hump-incr': .4, 'nose/nose-scale-horiz-decr': .3, 'chin/chin-width-decr': .3, 'mouth/mouth-laugh-lines-in': .4}, eye=.2, expr=e, weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(); h.eyeballs(iris=.46, col=.2); W = WHITE(); h.wrinkles(brow=2, cheek=0); h.brows(1.1, W, bushy=1); em = h.em; K = h.k
    def fld(root, p, u, ph): return (p.x * 2.5, 1.0, .55 - u * 1.3)
    line = lambda p: np.interp(p, [0, .5, .9, 1.25, 1.55, 2.0, 3.2], [.094, .108, .075, .02, -.01, -.06, -.09])
    h.hair(W, 520, fld, lambda r_, ph, r: .13 * K * (.8 + r.random() * .5), .013, line=line, off=.007, seed=2, jitter=.1, grav=.1)
    beard(h, W, goatee=True); specs(h, glare=e in ('vacio', 'enfado')); suit(h, tone=.07, vest=.3, bow=True); return h

def beard(h, m, goatee=False, walrus=False, thick=1.0, n=90):
    em, K = h.em, h.k; r = random.Random(4); L = []; mz = h.V[target_ids(h)][:, 2].mean() if False else h.mouth()[2]; up = mz + .014 * K
    for s in (-1, 1):
        for i in range(n):
            t = r.random(); x = s * (.002 + t * .027) * K; z = up + (r.random() * .009 - t * .004) * K; p, nn = h.project(x, z, .002)
            if not p: continue
            ln = (.017 + .012 * r.random()) * K * (1.7 if walrus else 1); d = Vector((s * (.75 + t * .4), -.25, -.5 - t * .35 - (.5 if walrus else 0))); a = p + d * ln * .5 + Vector((0, -.005, 0)); b = p + d * ln + Vector((-s * .003 * walrus, 0, -.006 * K * (1 + walrus)))
            L.append(([p, a, b], .0065 * K * thick))
    if goatee:
        for i in range(110):
            x = (r.random() - .5) * .036 * K; z = mz - (.017 + r.random() * .02) * K; p, nn = h.project(x, z, .001)
            if p: ln = (.032 + r.random() * .022) * K; L.append(([p, p + Vector((-x * .1, -.008, -ln * .5)), p + Vector((-x * .7, -.004, -ln))], .007 * K))
    h.locks(L, m, 'beard')
def target_ids(h): return [0]
def _mouth(h): m = h.mask('mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-volume-incr'); ids = np.where(m > .35)[0]; return h.V[ids].mean(0)
Human.mouth = _mouth

def specs(h, glare=False):
    br = mat('specs', .35, rough=.15); em = h.em
    for key, s in (('l', 1), ('r', -1)):
        c, r, _ = h.eyes[key]; o = lathe(c[0], c[1] - r * 1.45, c[2] - r * .1, [(r * 1.62, 0), (r * 1.7, .0014), (r * 1.62, .003), (r * 1.55, .0014), (r * 1.62, 0)], br, 40); o.rotation_euler = (pi / 2, 0, 0)
        tube([(c[0] + s * r * 1.65, c[1] - r * 1.4, c[2]), (c[0] + s * r * 2.5, c[1] - r * .2, c[2] + .002), (c[0] + s * r * 2.75, c[1] + r * 5, c[2] + .004)], .0011, br)
        if glare: o = lathe(c[0], c[1] - r * 1.46, c[2] - r * .1, [(r * 1.58, 0), (.0001, .0002)], emit('glare', 1.2), 36); o.rotation_euler = (pi / 2, 0, 0)
    l, r_ = h.eyes['l'][0], h.eyes['r'][0]; R = h.eyes['l'][1]; tube([(l[0] - R * 1.6, l[1] - R * 1.45, l[2]), (0, l[1] - R * 1.9, l[2] + R * .45), (r_[0] + R * 1.6, l[1] - R * 1.45, l[2])], .0013, br)

def suit(h, tone=.1, vest=None, bow=False, tie=False, shirt=.9, wide=1.0, lapel=None):
    K = h.k; z0 = h.em[2] - .172 * K; sh = mat('shirt', shirt); st = h.garment(torso(h), sh, .006, .002)
    nk = h.garment(neckband(h, .165), sh, .007, 0, smooth=3)
    cl = mat('suit', tone); my = h.hc.y + .045
    jk = h.garment(lambda c, f: h.nw[f].mean() < .4 and c[2] > h.em[2] - .75 and not (c[1] < my and abs(c[0]) < .035 + max(0, (c[2] - (z0 - .36)) * .2)), cl, .02, .007); B = h.bvh_of(st, jk, nk)
    if vest: h.decal([(-.075, z0 - .06), (-.05, z0 - .12), (0, z0 - .26), (.05, z0 - .12), (.075, z0 - .06), (.1, z0 - .5), (-.1, z0 - .5)], h.bvh_of(st), mat('vest', vest), .008, .004); [h.button(0, z0 - .3 - i * .055, B, mat('btn', .8), .007) for i in range(4)]
    for s in (-1, 1):
        h.decal([(s * .045, z0 + .012), (s * .098, z0 - .012), (s * .152, z0 - .125), (s * .118, z0 - .137), (s * .14, z0 - .165), (s * .05, z0 - .42), (s * .02, z0 - .42), (s * .055, z0 - .18)], B, mat('lapel2', tone * .7 if lapel is None else lapel), .013, .005)
        h.decal([(s * .004, z0 - .015), (s * .045, z0 + .03), (s * .062, z0 - .005), (s * .036, z0 - .05)], B, sh, .008, .004)
    collar(h, mat('lapel2', tone * .7 if lapel is None else lapel)); k = mat('silk', .02, rough=.35); c = B.ray_cast(Vector((0, -2, z0 - .035)), Vector((0, 1, 0)))[0]
    if bow:
        for s in (-1, 1): o = cushion(s * .032, 0, 0, .052, .022, .036, k); o.location = (s * .032, c.y - .02, z0 - .05); o.rotation_euler = (0, s * .12, 0)
        cushion(0, c.y - .024, z0 - .042, .018, .026, .02, k)
    if tie: h.decal([(-.013, z0 - .022), (.013, z0 - .022), (.011, z0 - .05), (.027, z0 - .4), (-.027, z0 - .4), (-.011, z0 - .05)], B, k, .013, .006); cushion(0, c.y - .016, z0 - .052, .03, .02, .03, k)
    return jk

def collar(h, m, a0=.62, up=.05, rx=.086, ry=.08, dz=0.0, wide=.036):
    """Turned collar: one folded band from lapel to lapel around the back of the neck, hides the shirt seam."""
    K = h.k; z0 = h.em[2] - .172 * K; A = np.linspace(a0, 2 * pi - a0, 72); C = [(0, 0, 0), (.004, .012, .006), (.012, .017, .010), (.022, .012, .006), (.5, -.010, 0), (1.0, -.034, 0), (1.0, -.040, -.006), (.5, -.018, -.008)]
    bm = bmesh.new(); G = []
    for i, a in enumerate(A):
        t = i / (len(A) - 1); e = min(1, min(t, 1 - t) * 9); w = wide * (.55 + .45 * e); lift = up * (.5 - .5 * math.cos(a)) ** .6; row = []
        for q, (u, z, o) in enumerate(C):
            r = (u if q < 4 else .022 + (u - .022 if u < 1 else .978) * w) + (o if q > 3 else 0); row.append(bm.verts.new((math.sin(a) * (rx * K + r), h.hc.y + .016 - math.cos(a) * (ry * K + r), z0 + dz + lift + z * (1 if q < 4 else 1.0) * e - (1 - e) * .012 - max(0, -math.cos(a)) * 0)))
        G.append(row)
    n = len(C)
    for i in range(len(G) - 1):
        for q in range(n): bm.faces.new((G[i][q], G[i][(q + 1) % n], G[i + 1][(q + 1) % n], G[i + 1][q]))
    bm.faces.new(G[0]); bm.faces.new(G[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('collar'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('collar', me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for f in me.polygons: f.use_smooth = True
    sb = o.modifiers.new('s', 'SUBSURF'); sb.levels = sb.render_levels = 1; return o
def scarf(h, m, hang=1):
    """Hand-knitted red scarf: three ribbed wraps and a hanging end."""
    K = h.k; z = h.em[2] - .175 * K; c = Vector((0, h.hc.y + .012, z)); r = random.Random(5)
    for j, (rx, ry, dz, tilt) in enumerate(((.086, .082, 0, .12), (.098, .096, -.026, -.1), (.09, .09, .022, -.05))):
        pts = [(c.x + math.cos(a) * rx * K, c.y + math.sin(a) * ry * K - .008 * j, c.z + dz * K + math.sin(a) * tilt * .12 + math.cos(a * 2 + j) * .005) for a in np.linspace(0, 2 * pi, 90)]
        tube(pts, .021 * K, m, 10, taper=lambda t: 1 + .13 * math.sin(t * 280))
    if hang:
        for q in range(5): tube([(-.05 + q * .013 + math.sin(t * 6) * .003, c.y - .118 * K - .02 * t + (q % 2) * .004, z - .03 - t * .33) for t in np.linspace(0, 1, 60)], .0085, m, 8, taper=lambda t: 1 + .16 * math.sin(t * 190 + q * 3))
        for q in range(12): x = -.056 + q * .0065; tube([(x, c.y - .138 * K, z - .355), (x + r.random() * .006 - .003, c.y - .14 * K, z - .39), (x + r.random() * .01 - .005, c.y - .137 * K, z - .42)], .002, m, 5)
def RED(): return mat('red', rgb=(.62, .015, .02))
def stubble(h, n=2600, L=.0055, dens=1.0):
    r = random.Random(8); m = mat('black', .01); F = h.faces('body'); mz = h.mouth()[2]; out = []; c = [(f, h.V[f].mean(0)) for f in F]; c = [(f, q) for f, q in c if h.em[2] - .135 * h.k < q[2] < h.em[2] - .035 * h.k and q[1] < h.hc.y - .02]
    for i in range(n):
        f, q = r.choice(c); jaw = min(1, max(0, (h.em[2] - .045 * h.k - q[2]) / (.05 * h.k)) + .25 * (abs(q[0]) > .045 * h.k)); lip = abs(q[0]) < .024 * h.k and abs(q[2] - mz) < .009 * h.k
        if r.random() > jaw * dens or lip: continue
        P = [Vector(h.V[k]) for k in f]; p = P[0].lerp(P[1], r.random()).lerp(P[3].lerp(P[2], r.random()) if len(P) > 3 else P[2], r.random()); nn = h.skinbvh.find_nearest(p)[1]; out.append(([p, p + (nn * .4 + Vector((0, -.2, -1))) * L * .6, p + (nn * .3 + Vector((0, -.1, -1))) * L], .0008))
    h.locks(out, m, 'stubble', flat=1, seg=3)
def pearls(h, n=26, r=.0075):
    m = mat('pearl', .95, rough=.2); z = h.em[2] - .2 * h.k; B = h.skinbvh
    for i in range(n):
        a = pi * (.06 + .88 * i / (n - 1)); x = -math.cos(a) * .083 * h.k; zz = z - math.sin(a) * .075 * h.k; p = B.ray_cast(Vector((x, -2, zz)), Vector((0, 1, 0)))
        if p[0]: bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=9, radius=r, location=p[0] + p[1] * r * .6); o = bpy.context.object; o.data.materials.append(m); [setattr(q, 'use_smooth', True) for q in o.data.polygons]
def swept(k=1.0, up=.55): return lambda root, p, u, ph: (p.x * 2.4 * k, 1.0, up - u * 1.4)

def reme(e='n', **k):
    h = Human('female', {'old': .9, 'young': .1}, {'head/head-age-incr': .4, 'head/head-oval': .6, 'cheek/l-cheek-volume-decr': 1, 'cheek/r-cheek-volume-decr': 1, 'cheek/l-cheek-bones-incr': .6, 'cheek/r-cheek-bones-incr': .6, 'nose/nose-scale-horiz-decr': .4, 'mouth/mouth-angles-down': .4, 'mouth/mouth-scale-horiz-decr': .2, **OPEN(.35), **SLIM}, eye=.3, expr=e, weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.wrinkles(); h.skin(lips=.25); h.eyeballs(iris=.5, col=.1, lid=1.2); h.brows(.8, arch=.2, m=mat('hairg', .3)); G = GREY(); K = h.k; em = h.em
    h.hair(G, 640, lambda root, p, u, ph: (-p.x * (6 if u > .6 else 0) + (.6 if p.x > 0 else -.6) * (1 - u) * (abs(p.x) < .03), 1.0, .35 - u * .25 if root.z < em[2] + .06 else .1), .17 * K, .010, off=.005, seed=4, jitter=.05, stiff=.6, line=lambda p: np.interp(p, [0, .5, .9, 1.25, 1.55, 2.0, 3.2], [.074, .07, .055, .01, -.02, -.07, -.09]))
    b = Vector((0, h.hc.y + .10 * K, h.top - .03)); lathe(b.x, b.y - .02, b.z - .03, [(.001, -.03), (.04, -.015), (.05, .012), (.038, .04), (.001, .055)], G, 24)
    for i in range(9): a0 = i * .7; tube([(b.x + math.cos(a0 + t * 2.6) * (.053 - .03 * t), b.y - .02 + math.sin(a0 + t * 2.6) * (.053 - .03 * t), b.z - .035 + .085 * t) for t in np.linspace(0, 1, 9)], .0075, G, 8)
    dr = mat('dress', .035); d = h.garment(torso(h), dr, .012, .007); nk = h.garment(neckband(h, .145), dr, .008, 0, smooth=3); B = h.bvh_of(d, nk); z0 = em[2] - .172 * K; ln = linen()
    for i in range(-6, 7):
        x = i * .0098 * K; p = h.bvh_of(nk).ray_cast(Vector((x, -2, em[2] - .158 * K)), Vector((0, 1, 0)))[0]
        if p: o = lathe(*p, [(.0075, -.004), (.0075, 0), (.004, .004)], ln, 12); o.rotation_euler = (pi / 2, 0, 0)
    c = B.ray_cast(Vector((0, -2, z0 - .012)), Vector((0, 1, 0)))[0]
    if c: o = lathe(*c, [(.017, -.002), (.018, .004), (.013, .006)], brass(), 24); o.rotation_euler = (pi / 2, 0, 0); o.scale = (.8, 1, 1); o = lathe(*c, [(.012, .004), (.009, .008), (.001, .01)], ln, 20); o.rotation_euler = (pi / 2, 0, 0); o.scale = (.8, 1, 1)
    for i in range(6): h.button(0, z0 - .07 - i * .038, B, mat('btn2', .3), .005)
    for s in (-1, 1): h.decal([(s * .088, z0 - .05), (s * .135, z0 - .04), (s * .125, z0 - .5), (s * .08, z0 - .5)], B, ln, .008, .004)
    h.decal([(-.1, z0 - .235), (.1, z0 - .235), (.115, z0 - .55), (-.115, z0 - .55)], B, ln, .012, .004); return h

def eladio(e='n', **k):
    h = Human('male', {'old': .42, 'young': .58}, {'head/head-square': .9, 'chin/chin-width-incr': .7, 'chin/chin-prominent-incr': .4, 'nose/nose-scale-horiz-incr': .4, 'nose/nose-hump-incr': .4, 'neck/neck-scale-horiz-incr': .5, 'mouth/mouth-angles-down': .5}, eye=.16, expr=e, weight='average', muscle='max', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(); h.wrinkles(brow=2, naso=1, bags=1, cheek=1); h.eyeballs(iris=.46, col=.05, lid=1.2); B0 = BLACK(); h.brows(2.2, B0, bushy=1, dz=-.15, arch=.15); K = h.k; em = h.em; h.hair(B0, 260, swept(), .05 * K, .010, off=.003, seed=2)
    beard(h, B0, thick=1.15, n=130); stubble(h, 1800, .004)
    # Tricornio: patent leather cap with the flat raised back
    lk = mat('patent', .012, rough=.12); zc = em[2] + .068 * K; y = h.hc.y; hw = .098 * K
    o = lathe(0, y - .004, zc, [(hw, 0), (hw * 1.02, .02), (hw * .98, .06), (hw * .8, .09), (hw * .45, .105), (.001, .11)], lk, 40); o.scale = (1, 1.16, 1)
    prism([(-hw * 1.1, -.01), (hw * 1.1, -.01), (hw * 1.75, .055), (hw * 1.62, .085), (hw * 1.05, .135), (-hw * 1.05, .135), (-hw * 1.62, .085), (-hw * 1.75, .055)], .012, lk, (0, y + .035, zc + .005), bevel=.004)
    for s in (-1, 1): prism([(0, 0), (.085, -.02), (.09, .05), (.0, .1)], .008, lk, (s * hw * 1.02, y - .02, zc + .0), 'YZ')
    v = lathe(0, y - .004, zc - .004, [(hw * 1.0, 0), (hw * 1.09, -.004), (hw * 1.10, .002), (hw * 1.0, .012), (hw * 1.0, 0)], lk, 40); v.scale = (1, 1.17, 1)
    cp = mat('cape', .03); d = h.garment(torso(h), cp, .036, .022, fscale=4.5, smooth=16); z0 = em[2] - .172 * K; B = h.bvh_of(d); nk = h.garment(neckband(h, .15), cp, .02, 0, smooth=4); B2 = h.bvh_of(d, nk)
    for s in (-1, 1): h.decal([(s * .004, z0 - .03), (s * .06, z0 + .035), (s * .125, z0 + .02), (s * .15, z0 - .05), (s * .06, z0 - .1)], B2, mat('cape2', .09), .014, .008); h.button(s * .03, z0 - .075, B2, brass(), .012)
    p = B2.ray_cast(Vector((0, -2, z0 - .08)), Vector((0, 1, 0)))[0]; tube([(-.03, p.y - .02, z0 - .075), (0, p.y - .022, z0 - .1), (.03, p.y - .02, z0 - .075)], .004, brass()); return h

def celso(e='n', **k):
    h = Human('male', 'old', {'head/head-oval': .8, 'cheek/l-cheek-volume-decr': 1, 'cheek/r-cheek-volume-decr': 1, 'nose/nose-scale-vert-incr': .5, 'nose/nose-hump-incr': .5, 'ears/l-ear-scale-incr': .7, 'ears/r-ear-scale-incr': .7, 'chin/chin-width-decr': .4, 'neck/neck-scale-horiz-decr': .5, **OPEN(.4)}, eye=.3, expr=e, weight='min', muscle='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(); h.wrinkles(brow=4, crow=3); h.eyeballs(blind=True, iris=.5); W = WHITE(); h.brows(1.3, W, bushy=1); K = h.k; em = h.em
    h.hair(W, 260, lambda root, p, u, ph: (p.x * 9, .5, -.1 - u * .7), .062 * K, .009, off=.006, seed=6, jitter=.5, grav=.3, cap=False, line=lambda p: np.interp(p, [0, 1.2, 1.35, 1.6, 2.2, 3.2], [.4, .4, .01, -.01, -.06, -.08]), pick=lambda q, ph, r: q.z < em[2] + .06 * K)
    cs = mat('cassock', .03); d = h.garment(torso(h), cs, .013, .007); z0 = em[2] - .172 * K; w = mat('collar', .93); nk = h.garment(neckband(h, .15), w, .011, 0, smooth=3); nk2 = h.garment(lambda c, f: neckband(h, .165)(c, f) and (abs(c[0]) > .022 or c[1] > h.hc.y), cs, .0135, 0, smooth=3); B = h.bvh_of(d, nk, nk2)
    for i in range(9): h.button(0, z0 - .06 - i * .034, B, mat('btn3', .12, rough=.3), .0055)
    for s in (-1, 1):
        st = mat('stole', .62); h.decal([(s * .052, z0 + .005), (s * .088, z0 - .01), (s * .105, z0 - .5), (s * .05, z0 - .5), (s * .048, z0 - .1)], B, st, .009, .004); g = mat('gold', .08)
        h.decal([(s * .073, z0 - .2), (s * .083, z0 - .2), (s * .083, z0 - .3), (s * .073, z0 - .3)], B, g, .014, .003); h.decal([(s * .058, z0 - .225), (s * .098, z0 - .225), (s * .098, z0 - .235), (s * .058, z0 - .235)], B, g, .014, .003)
    return h

def irene(e='n', **k):
    k_h = k.get('headk', 0)
    h = Human('female', 'young', {'head/head-oval': .6, 'chin/chin-width-decr': .6, 'nose/nose-scale-horiz-decr': .6, 'nose/nose-volume-decr': .4, 'cheek/l-cheek-bones-incr': .7, 'cheek/r-cheek-bones-incr': .7, 'cheek/l-cheek-volume-decr': .7, 'cheek/r-cheek-volume-decr': .7, 'eyes/l-eye-corner2-up': 1, 'eyes/r-eye-corner2-up': 1, **OPEN(.45), **SLIM}, eye=.55, expr=e, weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(lips=.93 if k_h < .3 else .5); h.eyeballs(iris=.54, col=.42, lid=2.4); h.brows(.8, arch=.45, inner=.3); K = h.k; em = h.em; Y = mat('blond', .8)
    def fld(root, p, u, ph): s = 1 if p.x > .012 else -1; return (s * (.55 - u * .95) if u < .5 else s * .1, (-.3 if root.x > -.01 else .15) * (1 - u) + .22, -.25 - u * 2.0)
    h.hair(Y, 460, fld, lambda q, ph, r: q.z - em[2] + .27 * K + (r.random() - .5) * .05, .026, off=.010, seed=7, jitter=.06, stiff=.62, wave=.75, line=lambda p: np.interp(p, [0, .9, 1.25, 1.55, 2.0, 3.2], [.08, .062, .015, -.018, -.07, -.095]))
    dr = mat('dressi', .02); z0 = em[2] - .18 * K; d = h.garment(lambda c, f: h.nw[f].mean() < .4 and h.em[2] - .75 < c[2] < z0 - .08 - .55 * max(0, .16 - abs(c[0])) * (c[1] < h.hc.y + .05), dr, .008, .003)
    B = h.bvh_of(h.body); pearls(h); r = random.Random(3); L1, L2 = [], []
    fb = h.bvh_of(d, h.body)
    for i in range(2600):
        s = 1 if r.random() < .5 else -1; t = r.random(); x = s * (.10 + t * .085 + (r.random() - .5) * .07); z = z0 - .035 - t * .02 - r.random() ** 1.2 * .24; p = fb.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
        if p[0] is None or p[1].y > 0: continue
        q = p[0] + p[1] * (.012 + r.random() * .03); d_ = (p[1] * .7 + Vector((s * .5 + (r.random() - .5), -.1, -.9))).normalized(); (L1 if r.random() < .62 else L2).append(([q, q + d_ * .02, q + d_ * .036 + Vector((0, 0, -.008))], .0075))
    h.locks(L1, mat('fur', .05), 'fur'); h.locks(L2, mat('fur2', .75), 'fur')
    p = h.project(-.021 * K, h.mouth()[2] + .014 * K, 0)[0]; bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.0016, location=p); bpy.context.object.data.materials.append(mat('black', .01)); return h

def tomas(e='n', **k):
    h = Human('male', {'young': .8, 'old': .2}, {'head/head-rectangular': .5, 'chin/chin-width-incr': .35, 'chin/chin-cleft-incr': .6, 'nose/nose-hump-incr': .35, 'neck/neck-scale-horiz-incr': .4, **OPEN(.3)}, eye=.34, expr=e, muscle='max', weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(); h.eyeballs(iris=.5, col=.08, lid=1.4); h.brows(1.9, dz=-.1, arch=.2); stubble(h, 3600, .006); K = h.k; em = h.em
    def fld(root, p, u, ph):
        a = root.x * 60 + root.y * 41; fr = abs(ph) < .9 and root.z > em[2] + .05 * K
        return (p.x * 4 + math.sin(a) * .5, -1.0 + u * .9, .35 - u * 2.1) if fr else (p.x * 7 + math.sin(a) * .5, .25, .25 - u * 1.7)
    h.hair(BLACK(), 330, fld, lambda q, ph, r: (.085 + r.random() * .06) * K, .026, off=.010, seed=9, jitter=.35, stiff=.5, spread=2.6)
    kn = mat('wool', .62); z0 = em[2] - .18 * K
    def cable(p, n): c = ((p.x + .3) % .075) - .0375; return .004 * (math.cos(p.x * 480) if abs(c) > .02 else 1.6 * math.sin(c * 190 + math.sin(p.z * 85) * 1.7))
    d = h.garment(torso(h), kn, .024, .008, fscale=5, smooth=22)
    N = [v.normal.copy() for v in d.data.vertices]
    for v, n_ in zip(d.data.vertices, N): v.co += n_ * cable(v.co, None)
    for j, (dz, rr) in enumerate(((0, .086), (-.024, .094), (.022, .082))):
        c = Vector((0, h.hc.y + .012, z0 + .012 + dz)); tube([(c.x + math.cos(a) * rr * K * 1.0, c.y + math.sin(a) * rr * K, c.z + math.sin(a) * .008) for a in np.linspace(0, 2 * pi, 120)], .018, kn, 8, taper=lambda t: 1 + .1 * math.sin(t * 420))
    return h

def candela(e='n', scarfed=True, **k):
    h = Human('female', {'young': .84, 'child': .16}, {'head/head-round': .5, 'nose/nose-scale-horiz-decr': .4, 'nose/nose-point-up': .7, 'nose/nose-volume-decr': .4, 'chin/chin-width-decr': .4, 'mouth/mouth-angles-up': .3, **OPEN(.8), **SLIM}, eye=.62, expr=e, weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(lips=.3); h.eyeballs(iris=.58, col=.3, lid=1.6); h.brows(1.0, arch=.38, inner=.42); K = h.k; em = h.em; r = random.Random(4)
    for i in range(46):
        s = 1 if r.random() < .5 else -1; p, n = h.project(s * (.012 + r.random() * .036) * K, em[2] - (.022 + r.random() * .02) * K, 0)
        if p: o = lathe(*p, [(.0011, -.001), (.0011, .0004)], mat('freck', .12), 6); o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
    h.hair(BLACK(), 520, lambda root, p, u, ph: (p.x * 5, -.5 if abs(ph) < .9 else .1, -.3 - u * .9), lambda q, ph, r: (.05 if abs(ph) < .9 and q.z > em[2] + .05 else (q.z - em[2]) * .6 + .13) * K, .017, off=.012, seed=12, jitter=.3, stiff=.45, wave=1.7, spread=2.2)
    w = linen(); y = h.hc.y - .015
    o = lathe(0, y, h.top + .0, [(.062, -.006), (.066, .012), (.05, .04), (.02, .055), (.001, .058)], w, 40); o.scale = (1.15, .75, 1); o.rotation_euler[0] = .3
    for i in range(26): a = pi + pi * i / 25; o = cushion(0, 0, 0, .017, .008, .04, w); o.location = (math.cos(a) * .083, y + math.sin(a) * .062 - .004, h.top - .012 + .014 * abs(math.sin(a))); o.rotation_euler = (.45, 0, a + pi / 2 + (.5 if i % 2 else -.5))
    dr = mat('maid', .035); d = h.garment(torso(h), dr, .012, .006); B = h.bvh_of(d); z0 = em[2] - .18 * K
    for s in (-1, 1):
        h.decal([(s * .002, z0 - .03), (s * .05, z0 + .02), (s * .105, z0 - .01), (s * .098, z0 - .045), (s * .05, z0 - .098), (s * .028, z0 - .072)], B, w, .01, .004)
        h.decal([(s * .095, z0 - .09), (s * .14, z0 - .07), (s * .125, z0 - .5), (s * .08, z0 - .5)], B, w, .012, .004)
        for i in range(17): t = i / 16; p = B.ray_cast(Vector((s * (.142 - .012 * t), -2, z0 - .05 - t * .3)), Vector((0, 1, 0)))[0]; o = cushion(0, 0, 0, .021, .006, .022, w) if p else None; o and (setattr(o, 'location', (p.x + s * .012, p.y - .012, p.z - .015)), setattr(o, 'rotation_euler', (0, .3, .5 if i % 2 else -.5)))
    h.decal([(-.095, z0 - .25), (.095, z0 - .25), (.11, z0 - .55), (-.11, z0 - .55)], B, w, .012, .004)
    if scarfed: scarf(h, RED(), 0)
    return h

def anselmo(e='n', **k):
    h = Human('male', {'old': .8, 'young': .2}, {'head/head-rectangular': .5, 'cheek/l-cheek-volume-decr': .8, 'cheek/r-cheek-volume-decr': .8, 'nose/nose-scale-horiz-incr': .3, 'nose/nose-hump-incr': .5, 'chin/chin-width-incr': .3, 'ears/l-ear-scale-incr': .3, 'ears/r-ear-scale-incr': .3, **OPEN(.3)}, eye=.26, expr=e, muscle='average', weight='min', pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(); h.wrinkles(brow=3, naso=0); h.eyeballs(iris=.46, col=.25); W = WHITE(); h.brows(1.6, W, bushy=1); K = h.k
    h.hair(W, 420, swept(1.2, .35), lambda q, ph, r: .12 * K * (.8 + r.random() * .5), .013, line=lambda p: np.interp(p, [0, .5, .9, 1.25, 1.55, 2.0, 3.2], [.1, .125, .09, .02, -.01, -.06, -.09]), off=.006, seed=8, jitter=.15, grav=.1); beard(h, W, walrus=True, thick=1.25, n=150)
    suit(h, tone=.36, tie=True, vest=.12, lapel=.025); return h

def endscarf(h, m):
    # Simple hanging end for full figures: at that size the knitted ribs would only make a black blot
    z = h.em[2] - .175 * h.k; y = h.hc.y - .135 * h.k; pts = [(-.035, 0), (.035, 0), (.045, -.26), (-.03, -.27)]; o = prism(pts, .02, m, (0, y, z - .03), bevel=.006); o.rotation_euler[0] = -.06
    for q in range(6): tube([(-.024 + q * .0125, y + .004, z - .30), (-.026 + q * .0135, y, z - .345)], .0035, m, 6)
def mateo(e='n', **k):
    h = Human('male', 'child', {**OPEN(.8)}, eye=.6, expr=e, pose={**ARMS, **k.pop('pose', {})}, **k)
    h.skin(lips=.35); h.eyeballs(iris=.62, col=.03, lid=1.3); h.brows(.5); K = h.k; em = h.em
    def fld(root, p, u, ph): return (p.x * 3, -.9 + u * .8, -.35 - u * 2) if abs(ph) < 1 and root.z > em[2] + .04 * K else (p.x * 4 * (1 - u), .05, -.4 - u * 1.6)
    h.hair(BLACK(), 380, fld, lambda q, ph, r: (q.z - em[2]) * 1.1 + (.0 if abs(ph) < 1 else .05) * K + r.random() * .02, .019, off=.006, seed=13, jitter=.15, stiff=.55, line=lambda p: np.interp(p, [0, .9, 1.25, 1.55, 2.0, 3.2], [.07, .055, .012, -.018, -.07, -.09]))
    kid = k.get('headk', 0) > .3; h.garment(torso(h, em[2] - .53 if kid else None), mat('boy', .14), .016 if kid else .012, .008); scarf(h, RED(), hang=not kid); kid and endscarf(h, RED()); return h

def studio(h, key=(-.6, -1.25, .42), e=15, rim=10, fill=.07, low=4.5, cam=None, lens=104):
    c = Vector((0, h.em[1], h.em[2])); 
    aim(light(*(c + Vector(key)), e, .16, 'AREA'), c); aim(light(*(c + Vector((.85, .75, .35))), rim, .12, 'AREA'), c); world(fill); aim(light(*(c + Vector((-.25, -1.2, -.62))), low, .3, 'AREA'), c + Vector((0, 0, -.05)))
    t = c + Vector((0, 0, -.13)); camera(t + Vector((0, -2.0, .03)), t, lens)
if __name__ == '__main__':
    import sys, time, inker
    if sys.argv[1] == 'oil':
        import cv2; reset(); h = anselmo('n'); studio(h, e=20, fill=.1); render('exr/oil.exr', 420, 470, 24, True); P = inker.load('exr/oil.exr'); L = np.clip(P['rgb'].mean(2) * 1.3, 0, 1) ** .8; a = P['a']; cv2.imwrite('tex/anselmo.png', (np.clip(L * a + .10 * (1 - a), 0, 1)[20:440, 0:420] * 255).astype(np.uint8)); sys.exit()
    w, hh, spp = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[1].split(','):
        n, ex = (q.split(':') + ['n'])[:2]; t = time.time(); reset(); h = globals()[n](ex); studio(h); t1 = time.time(); render(f'exr/{n}_{ex}.exr', w, hh, spp, True); print('RENDER', n, ex, round(t1 - t, 1), round(time.time() - t1, 1), flush=True)
        P = inker.load(f'exr/{n}_{ex}.exr'); rgb, a, d = inker.ink(P, inker.FACE); m = a[..., None] / 255.0; rgb = (rgb * m + np.array([128, 120, 108]) * (1 - m)).astype(np.uint8); inker.save(f'png/{n}_{ex}.jpg', rgb)
