"""sprites.py - Walk cycles for the map: the same 3D cast, big-headed, seen by the same oblique camera and inked."""
import sys, time, cv2, numpy as np
import cast, inker, props, minivera
from human import *
from cast import *
from sets import PITCH
import kit
PX = 135; FW, FH = 1.25, 1.5; FOOT = .24; SP = math.radians(27); SCALE = .755   # flatter than the map camera, so faces stay visible
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def walk(p, amp=1.0):
    if p is None: return {'upperarm01.L': [(X_, -.05)], 'upperarm01.R': [(X_, .05)]}
    a = p * 2 * pi; s = math.sin(a) * amp; X = X_; kn = lambda q: (.95 * max(0, math.sin(q)) ** 1.4 + .08) * amp
    return {'upperleg01.L': [(X, -.46 * s - .05)], 'upperleg01.R': [(X, .46 * s - .05)], 'lowerleg01.L': [(X, kn(a + 2.05))], 'lowerleg01.R': [(X, kn(a + 2.05 + pi))], 'foot.L': [(X, .22 * math.sin(a + .6) * amp)], 'foot.R': [(X, .22 * math.sin(a + .6 + pi) * amp)],
            'upperarm01.L': [(X, .40 * s)], 'upperarm01.R': [(X, -.40 * s)], 'lowerarm01.L': [(X, -.28 - .16 * s)], 'lowerarm01.R': [(X, -.28 + .16 * s)], 'spine03': [(Z_, .10 * s)], 'neck01': [(Z_, -.10 * s)], 'spine05': [(X, .05)]}
def hold(w, k=1.0):
    # Vera keeps one hand on the camera
    w = dict(w); w['upperarm01.R'] = [(X_, -.12 * k)]; w['lowerarm01.R'] = [(X_, -.85 * k), (Z_, .9 * k)]; return w
IN = -1.0
def gesture(who, t):
    """Small loops that tell who each one is, even when they stand still."""
    s, c = math.sin(t * 2 * pi), math.cos(t * 2 * pi); up = .5 - .5 * c; X = X_; b = {'spine03': [(X, .018 * s)]}
    both = lambda ua, la, lz, d=0: {'upperarm01.L': [(X, ua + d)], 'upperarm01.R': [(X, ua - d)], 'lowerarm01.L': [(X, la + d), (Z_, IN * lz)], 'lowerarm01.R': [(X, la - d), (Z_, -IN * lz)]}
    if who == 'vera': return {**hold(walk(None)), 'spine03': [(X, .022 * s)], 'neck01': [(Z_, .10 * s)]}
    if who == 'reme': return {**b, **both(-.12, -.72, .9, .10 * s), 'neck01': [(X, .10)]}                       # wipes her hands
    if who == 'irene': return {**b, 'upperarm01.R': [(X, -.1 - .45 * up)], 'lowerarm01.R': [(X, -.6 - 1.35 * up), (Z_, .5)], 'upperarm01.L': [(X, -.05)], 'lowerarm01.L': [(X, -.6), (Z_, -.9)], 'neck01': [(X, -.06 * up)]}  # smokes
    if who == 'eladio': return {**b, **both(.12, -.35, 0), 'neck01': [(Z_, .42 * s)]}                                 # watches the doors
    if who == 'lerma': return {**b, 'upperarm01.R': [(X, -.1 - .4 * up)], 'lowerarm01.R': [(X, -.6 - 1.2 * up), (Z_, .6)], 'upperarm01.L': [(X, .1)], 'lowerarm01.L': [(X, -.5), (Z_, -.6)], 'neck01': [(Y_, .07 * s)]}  # hand to the chin
    if who == 'celso': return {**b, **both(-.14, -.80, 1.0, .04 * s), 'neck01': [(X, .20 + .07 * s)]}                 # prays
    if who == 'tomas': return {**b, 'upperarm01.L': [(X, -.1)], 'lowerarm01.L': [(X, -.6), (Z_, -.9)], 'upperarm01.R': [(X, -.1 + .16 * s)], 'lowerarm01.R': [(X, -.7 + .25 * c), (Z_, .9)], 'neck01': [(X, .14)]}  # coils rope
    if who == 'candela': return {'spine03': [(Y_, .05 * s)], 'spine05': [(Y_, .04 * s)], **both(-.08, -.50, .8, .03 * s), 'neck01': [(Y_, .12 * s), (Z_, .1 * c)]}  # sways
    return walk(None)
def skirt(h, z0, z1, r0, r1, m, p=0, folds=11, amp=.07, y=None):
    n = 60; V, F = [], []; y = h.V[:13380, 1].mean() if y is None else y; sw = math.sin((p or 0) * 2 * pi) * .035
    for j in range(9):
        t = j / 8; r = r0 + (r1 - r0) * t ** .8
        for i in range(n): a = 2 * pi * i / n; k = r * (1 + amp * t * math.sin(a * folds)); V.append((math.cos(a) * k * 1.05 + sw * t * .4, y + math.sin(a) * k * (.8 + .15 * t) + sw * t * math.cos(a * 1.0), z0 + (z1 - z0) * t))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(8) for i in range(n)]; o = obj('skirt', V, F, m, smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = .012; return o
def coat_tail(h, p):
    # Greatcoat from the waist down: open in front, longer behind, dark edges
    n = 56; y = h.V[:13380, 1].mean() + .012; sw = math.sin((p or 0) * 2 * pi) * .035; V, F = [], []; co = mat('coat', .36)
    for j in range(10):
        t = j / 9; gap = .22 + .26 * t
        for i in range(n):
            u = i / (n - 1); a = -pi / 2 + gap + u * (2 * pi - 2 * gap); bk = .5 + .5 * math.sin(a); z0 = 1.00 + .17 * bk; z = z0 + (.30 - .05 * bk - z0) * t; r = (.205 + .135 * t ** .85) * (1 + .05 * t * math.sin(a * 7))
            V.append((math.cos(a) * r * 1.05 + sw * t * .4, y + math.sin(a) * r * (.84 + .14 * t) + sw * t * math.cos(a), z))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(9) for i in range(n - 1)]; o = obj('skirt', V, F, co, smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = .014
    for i in (0, n - 1): tube([(V[j * n + i][0], V[j * n + i][1] - .006, V[j * n + i][2]) for j in range(10)], .012, mat('coatlap', .24), 6)
def lower(h, who, p):
    z = h.em[2]; F = h.faces('body'); up = h.bone('upperleg', 'pelvis', 'root'); lo = h.bone('lowerleg'); ft = h.bone('foot', 'toe'); hs = 1.0
    leg = lambda m, off, both=True: h.garment(lambda c, f: (lo[f].mean() + up[f].mean()) > .5 and c[2] < z - .62 * h.k, m, off, .004)
    h.sub([f for f in F if ft[f].mean() > .4], mat('shoe', .03), 'shoe', off=.013, subdiv=1); y = None
    if who in ('lerma', 'tomas', 'anselmo', 'eladio'): leg(mat('trous', .08 if who != 'tomas' else .2), .018)
    if who == 'vera': leg(mat('trv', .05), .016); coat_tail(h, p); y0 = h.hc.y - .185; [tube([(q * .070, y0 + .07, z - .215), (q * .082, y0 + .012, z - .33), (q * .062, y0 - .02, z - .46)], .0165, mat('red', rgb=(.62, .015, .02))) for q in (-1, 1)]
    if who == 'reme': skirt(h, 1.0, .06, .14, .30, mat('dress', .035), p); apron(h, .98, .30, .11, .17)
    if who == 'candela': leg(mat('stockw', .8), .004); skirt(h, 1.0, .42, .14, .27, mat('maid', .035), p); apron(h, .98, .50, .10, .15)
    if who == 'irene': skirt(h, 1.02, .04, .13, .25, mat('dressi', .02), p, 6)
    if who == 'celso': skirt(h, 1.0, .05, .17, .27, mat('cassock', .03), p, 8, .04)
    if who == 'eladio': skirt(h, 1.1, .5, .27, .35, mat('cape', .03), p, 7, .05)
    if who == 'mateo':
        skirt(h, z - .39, z - .70, .125, .19, mat('boy', .14), p, 8, .05)   # school smock
        h.garment(lambda c, f: up[f].mean() > .4 and c[2] < z - .45, mat('short', .1), .02, .003); h.garment(lambda c, f: lo[f].mean() > .5, attr_mat2(), .001, 0)
    if who == 'blanca':
        skirt(h, z - .40, z - .80, .10, .235, mat('girl', .8), p, 9, .06); leg(mat('stockw', .8), .004)
def glow(n, k):
    # Faces are tiny on the map: a bit of own light removes the shadow blots and leaves eyes, brows and mouth
    m = bpy.data.materials.get(n)
    if not m or m.get('gl'): return
    nt = m.node_tree; o_ = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[1].default_value = k; ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(o_.inputs[0].links[0].from_socket, ad.inputs[0]); nt.links.new(e_.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o_.inputs[0]); m['gl'] = 1
def attr_mat2(): return mat('legskin', .9)
def apron(h, z0, z1, w0, w1):
    B = h.bvh_of(*[o for o in bpy.data.objects if o.name.startswith('skirt')]); h.decal([(-w0, z0), (w0, z0), (w1, z1 + .05), (w1 * .7, z1), (-w1 * .7, z1), (-w1, z1 + .05)], B, linen(), .008, .006)
ONLY = None
def sheet(who, frames=None, spp=5):
    # Vera: rest, 12 steps and 6 of idle. Everyone else: rest and a loop of 8
    K = 3; W, H = int(FW * PX), int(FH * PX); frames = {'vera': 18, 'mateo': 0, 'buzo': 0}.get(who, 8); rows = [np.zeros((H, W * (frames + 1), 4), np.uint8) for _ in range(3)]
    for f in (range(frames + 1) if ONLY is None else ONLY):
        p = (f - 1) / 12 if who == 'vera' and 0 < f < 13 else None; kit.reset(); hold_ = {}; bob = -.022 * abs(math.sin(p * 2 * pi)) if p is not None else 0
        def b():
            if who == 'buzo': props.diving_suit(0, 0, 0, 0, 1.0, False); return
            fn = getattr(cast, who); arms = dict(cast.ARMS); w = hold(walk(p)) if p is not None else gesture(who, ((f - 13) / 6 if who == 'vera' else (f - 1) / 8) if f else 0) if who != 'mateo' else walk(None); pose = {k: arms.get(k, []) + w.get(k, []) for k in {**arms, **w}}
            h = fn('n', pose=pose, headk={'mateo': .2, 'vera': .10}.get(who, .42), **({'bald': 1} if who == 'vera' else {})); hold_['em'] = Vector((h.em[0], h.hc.y, h.em[2])); low = -h.V[:13380, 2].min(); hold_['z'] = low if p is None else 0; lower(h, who, p)
        g = group(b); glow('skin', .42); g.location[2] = hold_.get('z', 0) + bob; kit.world(.75); aim(light(-4, -8, 5, 1.7, .1, 'SUN'), (0, 0, 0))
        sc_ = SCALE * {'eladio': .925, 'lerma': .93, 'tomas': .94, 'celso': .97}.get(who, 1); g.scale = (sc_,) * 3; g.location[2] *= sc_; sp, cp = math.sin(SP), math.cos(SP); up = Vector((0, sp, cp)); fw = Vector((0, cp, -sp)); c = up * (FH / 2 - FOOT) - fw * 12; camera(c, c + fw, 50, ortho=max(FW, FH))
        for r, a in enumerate((0, pi, pi / 2)):
            g.rotation_euler[2] = a; path = f'exr/spr_{who}.exr'; render(path, W * K, H * K, spp, True); P = inker.load(path); rgb, al, d = inker.ink(P, dict(gamma=.6, gain=1.25, hi=.5, hatch=12, black=.14, dots=10, line=2.2, wob=.4, cross=.18, rim=.9, lift=.7, wlo=.55))
            m = (P['a'] > .5)
            if who == 'vera':
                from bpy_extras.object_utils import world_to_camera_view as w2c
                bpy.context.view_layer.update(); q = w2c(bpy.context.scene, bpy.context.scene.camera, g.matrix_world @ hold_['em']); rgb, m = minivera.paste(rgb, m, r, q.x * W * K, (1 - q.y) * H * K, 1.02)
            e1 = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(2, (7, 7))); e2 = cv2.dilate(e1, cv2.getStructuringElement(2, (9, 9))); rgb = np.where(m[..., None], rgb, np.where(e1[..., None] > 0, np.array([13, 11, 14], np.uint8), np.array([240, 234, 220], np.uint8))); img = np.dstack([rgb[..., ::-1], e2 * 255]); rows[r][:, f * W:(f + 1) * W] = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
        if who == 'buzo': break
    cv2.imwrite(f'png/spr_{who}.png', np.vstack(rows)); return rows
if __name__ == '__main__':
    for w in sys.argv[1].split(','): t = time.time(); sheet(w); print('DONE sprite', w, round(time.time() - t, 1), flush=True)
