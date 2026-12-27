"""human.py - Characters: CC0 MakeHuman base mesh, stylised to manga proportions, with grown hair and tailored clothes."""
from paths import *
import bpy, json, os, random, math
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from kit import *
D = MAKEHUMAN
_B = {}
def base():
    if _B: return _B
    V, F, g = [], {}, None
    for l in open(D + '3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(q) for q in l.split()[1:4]])
        elif l.startswith('g '): g = l[2:].strip()
        elif l.startswith('f '): F.setdefault(g, []).append([int(t.split('/')[0]) - 1 for t in l.split()[1:]])
    _B['V'] = np.array(V); _B['F'] = F
    s = json.load(open(D + 'rigs/default.mhskel')); _B['bones'] = s['bones']; _B['joints'] = s['joints']
    _B['w'] = json.load(open(D + 'rigs/default_weights.mhw'))['weights']; _B['t'] = {}
    return _B
def target(p):
    t = base()['t']
    if p not in t:
        a = np.zeros((len(_B['V']), 3))
        for l in open(D + 'targets/' + p + '.target'):
            if l[0] != '#' and l.strip(): q = l.split(); a[int(q[0])] = [float(x) for x in q[1:4]]
        t[p] = a
    return t[p]
def rotm(ax, a):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); c, s = math.cos(a), math.sin(a); x, y, z = ax
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
EXPR = {  # facial action units mixed into readable, slightly exaggerated moods
    'n': {}, 'sonrie': {'mouth-corner-puller': .75, 'eye-slit': .25, 'eyebrows-up': .15},
    'triste': {'eyebrows-inner-up': .9, 'mouth-depression': .55, 'eye-slit': .3}, 'enfado': {'eyebrows-down': 1.0, 'mouth-compression': .7, 'nose-compression': .5, 'eye-slit': .2},
    'miedo': {'eyebrows-up': .7, 'eyebrows-inner-up': .7, 'eye-opened-up': 1.0, 'mouth-open': .3, 'mouth-retraction': .3}, 'duda': {'eyebrows-right-down': .8, 'eyebrows-left-extern-up': .9, 'mouth-part-later': .4, 'eye-slit': .25},
    'vacio': {'eye-slit': .5, 'eyebrows-inner-up': .2}, 'muerto': {'mouth-open': .45, 'eyebrows-inner-up': .5, 'eye-opened-up': .5}}

class Human:
    def __init__(s, sex='female', age='young', extra=None, height=1.0, eye=0.28, expr='n', talk=0, blink=0, weight='average', muscle='average', pose=None, gaze=(0, 0), headk=.10):
        b = base(); s.V = b['V'].copy(); s.sex, s.age = sex, age; s.gaze = gaze
        ages = age if isinstance(age, dict) else {age: 1.0}
        for a, w in ages.items():
            s.add(f'macrodetails/caucasian-{sex}-{a}', w); s.add(f'macrodetails/universal-{sex}-{a}-{muscle}muscle-{weight}weight', w)
        for k, w in (extra or {}).items(): s.add(k, w)
        neutral = s.V.copy(); s.neutral = neutral
        for k, w in {**EXPR[expr], **({'mouth-open': .42} if talk else {}), **({'eye-closure': 1.0} if blink else {})}.items():
            if k.startswith('eye-'): ks = [k.replace('eye-', 'eye-left-'), k.replace('eye-', 'eye-right-')]
            elif k.startswith('eyebrows-') and 'left' not in k and 'right' not in k: ks = [k.replace('eyebrows-', 'eyebrows-left-'), k.replace('eyebrows-', 'eyebrows-right-')]
            else: ks = [k]
            for q in ks: s.add('expression/units/caucasian/' + q, w)
        f = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * 0.1 * height
        s.V, s.neutral = f(s.V), f(neutral)
        lift = -s.V[:13380, 2].min(); s.V[:, 2] += lift; s.neutral[:, 2] += lift
        F = b['F']; s.eyes = {}
        for k, sd in (('l', 1), ('r', -1)):
            ids = np.unique(np.concatenate([np.array(q) for q in F[f'helper-{k}-eye']])); c = s.neutral[ids].mean(0); r = np.ptp(s.neutral[ids], 0).max() / 2; s.eyes[k] = [c, r, ids]
        s.k = r / 0.0157
        for k in 'lr':                                                    # manga-size eyes, with a smooth falloff on the lids
            c, r, ids = s.eyes[k]; R = r * 3.6
            for A in (s.V, s.neutral):
                d = A - c; q = np.clip(1 - (np.linalg.norm(d * [1, .8, 1], axis=1) / R) ** 2, 0, 1) ** 1.5 * eye; q[13380:14598] = 0; A[:, 0] += d[:, 0] * q; A[:, 2] += d[:, 2] * q * 1.15; A[:, 1] += d[:, 1] * q * .55
            s.eyes[k][1] = r * (1 + eye * .8)
        s.bw = b['w']; nk = np.clip(s.bone('head', 'neck02', 'neck03', 'jaw', 'oculi', 'oris', 'orbic', 'levator', 'risor', 'tempor', 'eye', 'special', 'tongue'), 0, 1)[:, None]; piv = s.joint('neck02____head')
        for q in ('l', 'r'): nk[s.eyes[q][2]] = 1
        nk[13380:15328] = 1; s.V = piv + (s.V - piv) * (1 + headk * nk); s.neutral = piv + (s.neutral - piv) * (1 + headk * nk); s.eyes = {q: [c, r * (1 + headk), i] for q, (c, r, i) in s.eyes.items()}
        if pose: s.pose(pose)
        s.eyes = {k: [s.V[ids].mean(0), r, ids] for k, (c, r, ids) in s.eyes.items()}
        s.em = (s.eyes['l'][0] + s.eyes['r'][0]) / 2; s.top = s.V[:13380, 2].max(); s.bw = b['w']
        s.hc = Vector((0, s.em[1] + .085 * s.k, s.em[2] + .035 * s.k))    # centre of the skull
        s.skinbvh = s.bvh('body')
    def add(s, p, w): s.V += target(p) * w
    def joint(s, n): return s.V[base()['joints'][n]].mean(0)
    def pose(s, rot):
        """rot: bone -> list of (axis, angle) in world axes, applied hierarchically by linear blend skinning."""
        b = base(); G = {}; J = {k: s.joint(v['head']) for k, v in b['bones'].items()}
        def glob(n):
            if n in G: return G[n]
            p = b['bones'][n]['parent']; Rp, tp = glob(p) if p else (np.eye(3), np.zeros(3)); R = np.eye(3)
            for ax, a in rot.get(n, []): R = rotm(ax, a) @ R
            h = J[n]; G[n] = (Rp @ R, Rp @ (h - R @ h) + tp); return G[n]
        out = np.zeros_like(s.V); out2 = np.zeros_like(s.V); W = np.zeros(len(s.V))
        for n, ws in b['w'].items():
            if n not in b['bones']: continue
            R, t = glob(n); ids = np.array([int(q[0]) for q in ws]); w = np.array([q[1] for q in ws]); out[ids] += (s.V[ids] @ R.T + t) * w[:, None]; out2[ids] += (s.neutral[ids] @ R.T + t) * w[:, None]; W[ids] += w
        m = W > 1e-4; out[m] /= W[m, None]; out2[m] /= W[m, None]; R, t = glob('head'); s.V = np.where(m[:, None], out, s.V); s.neutral = np.where(m[:, None], out2, s.neutral); s.headR = R
    def faces(s, *g): F = base()['F']; return [f for k in g for f in F[k]]
    def bvh(s, *g): return BVHTree.FromPolygons([Vector(v) for v in s.V], s.faces(*g))
    def mask(s, *names):
        """Which skin vertices a morph moves: a free, exact way to paint lips, chin..."""
        m = sum(np.linalg.norm(target(n), axis=1) for n in names); return m / m.max()
    def bone(s, *pre):
        w = np.zeros(len(s.V))
        for n, ws in s.bw.items():
            if any(n.startswith(p) for p in pre):
                for i, q in ws: w[int(i)] += q
        return w
    def sub(s, faces, m, name='part', off=0, subdiv=1, tone=None, solid=0, fold=None):
        ids = np.unique(np.concatenate([np.array(f) for f in faces])); mp = {int(i): j for j, i in enumerate(ids)}
        o = obj(name, s.V[ids], [[mp[i] for i in f] for f in faces], m, smooth=True)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        if tone is not None:
            at = o.data.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT')
            for j, i in enumerate(ids): t = float(tone[i]); at.data[j].color = (t, t, t, 1)
        if subdiv: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = subdiv
        if off or fold:
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.update()
            nr = [v.normal.copy() for v in me.vertices]
            for v, n in zip(me.vertices, nr): v.co += n * (off + (fold(v.co, n) if fold else 0))
            for p in me.polygons: p.use_smooth = True
        if solid: q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = solid; q.offset = -1
        return o
    # ---------- Head ----------
    def skin(s, lips=0.0, tone=.92, skinz=.27, feet=0):
        t = np.full(len(s.V), tone)
        if lips: q = np.clip(s.mask('mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-volume-incr') * 2.2 - .55, 0, 1); t = t * (1 - q * lips)
        hands = s.bone('wrist', 'finger', 'metacarpal'); low = s.em[2] - skinz * s.k
        s.body = s.sub([f for f in s.faces('body') if s.V[f][:, 2].mean() > low or hands[f].mean() > .5 or (feet and s.V[f][:, 2].mean() < feet)], attr_mat('skin'), 'skin', tone=t, subdiv=1); return s.body
    def eyeballs(s, iris=.62, col=.05, blind=False, look=(0, 0), lash=True, lid=1.0):
        k = mat('black', .01); sc = mat('sclera', .97); nt = sc.node_tree
        if not sc.get('g'): e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[1].default_value = .28; ad = nt.nodes.new('ShaderNodeAddShader'); o_ = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; nt.links.new(o_.inputs[0].links[0].from_socket, ad.inputs[0]); nt.links.new(e_.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o_.inputs[0]); sc['g'] = 1
        for key, sd in (('l', 1), ('r', -1)):
            c, r, _ = s.eyes[key]; e = lathe(0, 0, 0, [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0.001, pi - .001, 24)], sc, 32)
            aim_ = Vector((look[0] + s.gaze[0], -1, look[1] + s.gaze[1])).normalized(); q = aim_.to_track_quat('Z', 'Y').to_euler()
            def disc(rr, off, m, dx=0, dz=0):
                # Spherical cap hugging the eyeball
                a1 = math.asin(min(.98, rr / r)); o = lathe(0, 0, 0, [((r + off) * math.sin(a), (r + off) * math.cos(a)) for a in np.linspace(0.002, a1, 9)], m, 40); o.location = Vector(c) + Vector((dx, 0, dz)); o.rotation_euler = q; return o
            e.location = c
            if blind: disc(r * iris, .0002, mat('irisb', .62)); disc(r * iris * .92, .0004, mat('irisb2', .8)); disc(r * iris * .35, .0006, mat('irisb', .62))
            else:
                disc(r * iris, .0002, k); disc(r * iris * .87, .0004, mat(f'iris{col}', col)); disc(r * iris * .5, .0006, k)
                g = emit('glint', 3); disc(r * iris * .27, .0012, g, -r * iris * .42, r * iris * .42); disc(r * iris * .12, .0012, g, r * iris * .4, -r * iris * .35)
        for sd in 'lr':
            ez = s.eyes[sd][0][2]; fs = [f for f in s.faces(f'helper-{sd}-eyelashes-1', f'helper-{sd}-eyelashes-2') if lash == 2 or s.V[f][:, 2].mean() > ez - .001] or s.faces(f'helper-{sd}-eyelashes-1'); o = s.sub(fs, k, 'lash', subdiv=0); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .0006 * lid * s.k; q.offset = 0
    def project(s, x, z, off=0, bvh=None):
        h = (bvh or s.skinbvh).ray_cast(Vector((x, s.em[1] - .4, z)), Vector((0, 1, 0))); return (h[0] + Vector((0, -off, 0)), h[1]) if h[0] else (None, None)
    def brows(s, thick=1.0, m=None, arch=.35, w=1.0, bushy=0, dz=0, inner=0):
        m = m or mat('black', .01); nb = BVHTree.FromPolygons([Vector(v) for v in s.neutral], s.faces('body')); F = s.faces('body'); locks = []
        for key, sd in (('l', 1), ('r', -1)):
            c = s.neutral[s.eyes[key][2]].mean(0) if False else s.eyes[key][0]; r = s.eyes[key][1]; P = []
            for i in range(9):
                t = i / 8; x = c[0] + sd * r * (-1.12 + 2.5 * t) * w; z = c[2] + r * (1.42 + dz + inner * (1 - t) ** 2 + arch * math.sin(t * pi * .8) - .22 * t); h = nb.ray_cast(Vector((x, c[1] - .3, z)), Vector((0, 1, 0)))
                if h[0] is None: continue
                f = F[h[2]]; disp = (s.V[f] - s.neutral[f]).mean(0); P.append(Vector(h[0]) + Vector(disp) + Vector((0, -.0012, 0)))
            n = len(P)
            if not bushy: locks.append((P, r * .2 * thick))
            for j in range(14 if not bushy else 60):
                rr = random.Random(j * 7 + (sd > 0)); i = min(n - 2, int(rr.random() * (n - 1))); u = rr.random(); p = P[i].lerp(P[i + 1], u); d = (P[i + 1] - P[i]).normalized(); t = (i + u) / (n - 1)
                up = Vector((0, 0, 1)) * (.55 * (1 - t) + .1 - .5 * t); L = r * (.42 if not bushy else .75) * (1.1 - .4 * t); th = r * .16 * thick * (1 - .6 * t)
                p = p + Vector((0, 0, (rr.random() - .5) * th * 1.6)); locks.append(([p, p + (d + up * .5) * L * .5, p + (d + up * .2) * L + Vector((0, -.002 * bushy, 0))], th * .55))
        s.locks(locks, m, 'brow')
    def wrinkles(s, k=1.0, brow=3, naso=1, crow=2, bags=2, cheek=1, w=.0011):
        """Pen lines of age laid on the skin."""
        em, K = s.em, s.k; mz = s.mouth(); m = mat('black', .01); L = []
        def add(pts, wd=1.0):
            P = [s.project(x, z, .0003)[0] for x, z in pts]
            if all(P): L.append((P, w * wd * K))
        for i in range(brow): zz = em[2] + (.052 + i * .0125) * K; ww = (.034 - i * .004) * K; add([(-ww + ww * 2 * t, zz + .004 * K * math.sin(t * pi) + .0012 * math.sin(t * 13 + i * 2)) for t in np.linspace(0, 1, 12)], 1.0)
        for sd in (-1, 1):
            c, r, _ = s.eyes['l' if sd > 0 else 'r']; cx, cz = c[0], c[2]
            if naso: add([(sd * (.0155 + .013 * t + .004 * math.sin(t * 3)) * K, mz[2] + (.037 - .052 * t) * K) for t in np.linspace(0, 1, 10)], 1.7)
            for i in range(crow): add([(cx + sd * r * (1.75 + .75 * t), cz + r * (.05 - i * .42 + t * (.5 - i * .5))) for t in np.linspace(0, 1, 6)], .9)
            for i in range(bags): add([(cx + sd * r * (-1.05 + 2.1 * t), cz - r * (.98 + i * .33 + .32 * math.sin(t * pi))) for t in np.linspace(0, 1, 9)], 1.0 - i * .25)
            if cheek: add([(sd * (.047 - .008 * t) * K, mz[2] + (.026 - .05 * t) * K) for t in np.linspace(0, 1, 8)], 1.2); add([(sd * (.006 + .001 * t) * K, em[2] + (.010 + .02 * t) * K) for t in np.linspace(0, 1, 5)], 1.0)
        s.locks(L, m, 'wrinkle', flat=.6, seg=4, taper=lambda u: math.sin(pi * min(1, u * 1.02 + .02)) ** .6)
    def locks(s, L, m, name='hair', flat=.4, seg=6, taper=None, halo=None):
        """Mesh many tapered hair locks at once. L: list of (points, width)."""
        V, F, T = [], [], []; rr = random.Random(11)
        for pts, w in L:
            P = [Vector(p) for p in pts]; n = len(P); b0 = len(V); jt = rr.random()
            for _ in range(4 if n > 6 else 0): P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, n - 1)] + [P[-1]]
            for i, p in enumerate(P):
                t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]); t = t.normalized() if t.length > 1e-7 else Vector((0, 0, -1)); o = p - s.hc; nn = (o - t * o.dot(t)); nn = nn.normalized() if nn.length > 1e-6 else Vector((0, -1, 0)); sd = t.cross(nn)
                u = i / (n - 1); k = (taper(u) if taper else (min(1, u * 5 + .5) * (1 - u ** 2.2) + .02)) * w / 2
                for q in range(seg): a = 2 * pi * q / seg; V.append(p + sd * (math.cos(a) * k) + nn * (math.sin(a) * k * flat))
                if halo:
                    g = o.normalized().dot(Vector(halo[0]).normalized()); c0, wd, lo, hi = halo[1], halo[2] * (.4 + jt), halo[3], halo[4]; T += [hi if abs(g - c0 - (jt - .5) * .05) < wd else lo] * seg
            for i in range(n - 1):
                for q in range(seg): a, b_ = b0 + i * seg + q, b0 + i * seg + (q + 1) % seg; F.append((a, b_, b_ + seg, a + seg))
        ob = obj(name, V, F, attr_mat('halo') if halo else m, smooth=True)
        if halo:
            at = ob.data.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT')
            for j, t in enumerate(T): at.data[j].color = (t, t, t, 1)
        return ob
    def hair(s, m, n=420, field=None, L=.3, w=.016, line=None, off=.006, steps=16, seed=1, pick=None, grav=.25, stiff=.55, cap=True, jitter=.25, wave=0, capm=None, halo=None, flat=.3, spread=1.3):
        """Grow locks from the scalp. field(root, pos, u) returns the wanted direction; line(phi) the hairline height over the eyes."""
        r = random.Random(seed); bm = bmesh.new(); me = bpy.data.meshes.new('t'); Vv = s.V; F = [f for f in s.faces('body')]
        line = line or (lambda p: np.interp(p, [0, .9, 1.25, 1.55, 2.0, 3.2], [.078, .06, .012, -.018, -.07, -.095])); S = []; A = []
        for f in F:
            c = Vv[f].mean(0); d = c - np.array(s.hc)
            if c[2] < s.em[2] - .12 * s.k or abs(d[0]) > .12 * s.k: continue
            ph = abs(math.atan2(d[0], -d[1])); 
            if c[2] - s.em[2] > line(ph) * s.k: S.append(f); a, b_, c_ = Vv[f[0]], Vv[f[1]], Vv[f[2]]; A.append(np.linalg.norm(np.cross(b_ - a, c_ - a)))
        if cap: s.sub(S, capm or m, 'cap', off=off * .5, subdiv=1)
        out = []; cum = np.cumsum(A); tot = cum[-1]
        for i in range(n):
            f = S[int(np.searchsorted(cum, r.random() * tot))]; a, b_ = r.random(), r.random(); P = [Vector(Vv[q]) for q in f]
            p = (P[0].lerp(P[1], a)).lerp(P[3].lerp(P[2], a) if len(P) > 3 else P[2], b_); root = p.copy(); ph = math.atan2(p.x - s.hc.x, -(p.y - s.hc.y))
            if pick and not pick(root, ph, r): continue
            ln = L(root, ph, r) if callable(L) else L * (1 + (r.random() - .5) * .3); ds = ln / steps; o = p - s.hc; d = None; pts = []; layer = off * (1 + r.random() * spread); jit = Vector((r.random() - .5, r.random() - .5, r.random() - .5)) * jitter; pw = r.random() * 6
            for k in range(steps + 1):
                u = k / steps; want = Vector(field(root, p, u, ph)) + jit; want = want.normalized(); d = want if d is None else (d * stiff + want * (1 - stiff)).normalized(); d = (d + Vector((0, 0, -grav * u))).normalized()
                pts.append(p.copy()); p = p + d * ds
                if wave: p += d.cross(p - s.hc).normalized() * math.sin(u * 13 + pw) * wave * ds
                q = s.skinbvh.find_nearest(p)
                if q[0] is not None:
                    sd = (p - q[0]).dot(q[1]); lim = layer * (.5 + .5 * min(1, u * 3))
                    if sd < lim: p = q[0] + q[1] * lim
            out.append((pts, w * (.7 + r.random() * .7) * s.k))
        return s.locks(out, m, halo=halo, flat=flat)
    # ---------- Clothes ----------
    def garment(s, sel, m, off=.014, fold=.005, name='cloth', groups=('body',), solid=.004, fscale=7, smooth=2):
        hw = s.bone('wrist', 'finger', 'metacarpal'); s.nw = s.bone('head', 'neck', 'jaw', 'oculi', 'oris', 'orbic', 'levator', 'risor', 'tempor', 'eye', 'special', 'tongue'); F = [f for f in s.faces(*groups) if hw[f].mean() < .5 and sel(s.V[f].mean(0), f)]; keep = s.V.copy()
        if smooth:
            E = np.array([(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]); cnt = np.bincount(E[:, 0], minlength=len(s.V)) + np.bincount(E[:, 1], minlength=len(s.V))
            ec = {}
            for a, b_ in E: ec[(min(a, b_), max(a, b_))] = ec.get((min(a, b_), max(a, b_)), 0) + 1
            edge = np.zeros(len(s.V), bool); [edge.__setitem__(list(q), True) for q, c in ec.items() if c == 1]; mk = (cnt > 0) & ~edge
            for _ in range(smooth):
                A = np.zeros_like(s.V); np.add.at(A, E[:, 0], s.V[E[:, 1]]); np.add.at(A, E[:, 1], s.V[E[:, 0]]); s.V[mk] = s.V[mk] * .5 + .5 * A[mk] / cnt[mk, None]
        fn = (lambda p, n: fold * (1.1 - 2.6 * abs(noise.noise(Vector((p.x * fscale * 1.5 + p.z * 4, p.y * fscale, p.z * fscale * .5)))) + .6 * noise.noise(Vector((p.x * 17 - p.z * 11, p.y * 15, p.z * 5))))) if fold else None
        o = s.sub(F, m, name, off=off, subdiv=2, solid=solid, fold=fn); s.V = keep; return o
    def bvh_of(s, *os):
        dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
        for o in os:
            e = o.evaluated_get(dg); me = e.to_mesh(); b = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(V, F)
    def decal(s, pts, bvh, m, off=.004, thick=.004, cuts=3, name='decal', smooth=True):
        """Tailoring: a flat (x, z) pattern piece laid over whatever is underneath, with thickness."""
        bm = bmesh.new(); vs = [bm.verts.new((p[0], 0, p[1])) for p in pts]; f = bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=[f])
        for _ in range(cuts):
            e = [q for q in bm.edges if q.calc_length() > .012]
            if not e: break
            bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces)
        last = None
        for v in bm.verts:
            h = bvh.ray_cast(Vector((v.co.x, -2, v.co.z)), Vector((0, 1, 0)))
            v.co.y = h[0].y - off if h[0] else (last if last is not None else 0); last = v.co.y
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); me.materials.append(m)
        for p in me.polygons: p.use_smooth = smooth
        q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = thick; q.offset = 0; return o
    def button(s, x, z, bvh, m, r=.008):
        h = bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
        if h[0]: o = lathe(*h[0], [(r, -.002), (r, .005), (r * .7, .007), (r * .6, .005), (.0005, .005)], m, 16); o.rotation_euler = (pi / 2, 0, 0)
