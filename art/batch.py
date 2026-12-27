"""batch.py - Final renders, exported as WebP plus the data the engine needs (occlusion, collisions, depth)."""
from paths import *
import sys, time, os, json, cv2, numpy as np, traceback
import nose, gc, kit, sets, plates, cast, inker, sprites
from kit import *
kit.THREADS = 1; OUT = ASSETS
def webp(p, img, q=82): cv2.imwrite(OUT + p, img, [cv2.IMWRITE_WEBP_QUALITY, q])
def bgr(x): return cv2.cvtColor(x, cv2.COLOR_RGB2BGR)
def depthmap(p, d, k=.33): webp(p, cv2.GaussianBlur(cv2.resize(d, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), (0, 0), 2.2), 70)
def job_map(n):
    e = f'exr/m_{n}_{os.getpid()}.exr'; kk = .8 if n == 'pueblo' else 1.35; W, H = sets.ortho(n, e, kk, 5); P = inker.load(e); rgb, a, d = inker.ink(P, sets.MAPINK)
    if kk < 1.35: W, H = int(W * 1.35 / kk), int(H * 1.35 / kk); rgb = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_CUBIC); P['z'] = cv2.resize(P['z'], (W, H), interpolation=cv2.INTER_NEAREST)
    webp(f'map/{n}.webp', bgr(rgb), 78); r = sets.R[n]
    cam = bpy.context.scene.camera; m = cam.matrix_world; c = m.translation; right, up, back = m.col[0].xyz, m.col[1].xyz, m.col[2].xyz; sc = 1 / (sets.PPM * 1.35); yy, xx = np.mgrid[0:H, 0:W]; sx = (xx + .5 - W / 2) * sc; sy = -(yy + .5 - H / 2) * sc; t = P['z']
    X, Y, Z = (c[i] + right[i] * sx + up[i] * sy - back[i] * t for i in range(3)); d_ = r['d']; ok = t < 900
    ym = np.where(ok & (Z > .07), np.clip(Y / d_ * 250, 0, 250), 255).astype(np.uint8); cv2.imwrite(OUT + f'map/{n}_y.png', ym[::2, ::2])
    G = .1; gw, gh = int(r['w'] / G), int(d_ / G); fl = np.zeros((gh, gw), int); bl = np.zeros((gh, gw), int); gx = ((X + r['w'] / 2) / G).astype(int); gy = (Y / G).astype(int); I = ok & (gx >= 0) & (gx < gw) & (gy >= 0) & (gy < gh)
    solid = (Z > .16) | (Z < -.2 if not r.get('under') else Z < -9); np.add.at(fl, (gy[I & ~solid], gx[I & ~solid]), 1); np.add.at(bl, (gy[I & solid], gx[I & solid]), 1); blk = (bl > 3) | (fl < 3)
    o = lambda Y0, Z0: float(H / 2 - ((Y0 - c.y) * up.y + (Z0 - c.z) * up.z) / sc)
    json.dump(dict(w=r['w'], d=d_, px=[W, H], ppm=sets.PPM * 1.35, y0=o(0, 0), sy=o(0, 0) - o(1, 0), sz=o(0, 0) - o(0, 1), grid=[''.join('1' if q else '0' for q in row) for row in blk]), open(OUT + f'map/{n}.json', 'w'))
def job_bg(n):
    e = f'exr/b_{n}_{os.getpid()}.exr'; sets.persp(n, e, 1640, 946, 9); P = inker.load(e); rgb, a, d = inker.ink(P, sets.bgink(n)); webp(f'bg/{n}.webp', bgr(rgb), 78); depthmap(f'bg/{n}_d.webp', d)
def job_cg(n):
    a, b = plates.make(n, 1.155, 9)
    if n == 'foto': webp('cg/foto.webp', bgr(a)); webp('cg/fotoentera.webp', bgr(b)); return
    webp(f'cg/{n}.webp', bgr(a), 78); depthmap(f'cg/{n}_d.webp', b)
FACES = dict(vera='n duda triste miedo sonrie enfado', reme='n triste miedo vacio sonrie enfado', lerma='n sonrie triste vacio enfado miedo', eladio='n enfado duda triste miedo', celso='n sonrie triste miedo vacio', irene='n sonrie duda vacio miedo triste enfado', tomas='n triste duda enfado sonrie miedo', candela='n sonrie duda miedo triste', anselmo='n sonrie triste miedo vacio', mateo='n sonrie vacio')
def job_face(q):
    who, e, v = q.split(':'); reset(); h = getattr(cast, who)(e, **({'talk': 1} if v == 'talk' else {'blink': 1} if v == 'blink' else {})); cast.studio(h); x = f'exr/f_{who}_{e}_{v}.exr'; render(x, 860, 960, 7, True, 1); P = inker.load(x); os.remove(x); rgb, a, d = inker.ink(P, inker.FACE); a = np.maximum(a, cv2.dilate(a, np.ones((3, 3), np.uint8))); rgb = np.where((P['a'] > .5)[..., None], rgb, np.array([13, 11, 14], np.uint8)); im = nose.fix(np.dstack([bgr(rgb), a]), who); im = nose.dress(im, who)
    if v == 'rest': webp(f'face/{who}_{e}.webp', im, 80)
    if v == 'rest' and e == 'n': depthmap(f'face/{who}_d.webp', np.where(P['a'] > .5, d, 0).astype(np.uint8), .3)
    if v != 'rest':
        # Store only the part of the face that moves
        em = h.em; cam = bpy.context.scene.camera; from bpy_extras.object_utils import world_to_camera_view as w2c; f = lambda p: (lambda c: (c.x * 860, (1 - c.y) * 960))(w2c(bpy.context.scene, cam, Vector(p))); mx, my = f(h.mouth()) if v == 'talk' else f(em); hw, hh = (74, 62) if v == 'talk' else (150, 62); my += 14 if v == 'talk' else 0; x0, y0 = int(mx - hw), int(my - hh); sub = im[y0:y0 + 2 * hh, x0:x0 + 2 * hw].copy(); yy, xx = np.mgrid[0:2 * hh, 0:2 * hw]; m = np.clip((1 - np.hypot((xx - hw) / hw, (yy - hh) / hh)) * 6, 0, 1); sub[..., 3] = (sub[..., 3] * m).astype(np.uint8); webp(f'face/{who}_{e}_{v}.webp', sub, 84); json.dump([x0, y0, 2 * hw, 2 * hh], open(OUT + f'face/{who}_{e}_{v}.json', 'w'))
def job_spr(w): sprites.sheet(w, 6, 4); webp(f'spr/{w}.webp', cv2.imread(f'png/spr_{w}.png', cv2.IMREAD_UNCHANGED), 86)
def jobs():
    J = [('map', n) for n in sets.R] + [('face', f'{w}:{e}:rest') for w, es in FACES.items() for e in es.split()] + [('spr', w) for w in 'vera reme lerma eladio celso irene tomas candela mateo buzo'.split()] + [('bg', n) for n in sets.R] + [('cg', n) for n in plates.PL] + [('face', f'{w}:{e}:talk') for w, es in FACES.items() for e in es.split()] + [('face', f'{w}:n:blink') for w in FACES if w != 'celso']; return J
if __name__ == '__main__':
    k, N = int(sys.argv[1]), int(sys.argv[2]); only = sys.argv[3] if len(sys.argv) > 3 else None
    for i, (t, n) in enumerate(jobs()):
        if only and not (t == only or f'{t}:{n}' in only.split(',')): continue
        lock = f'locks/{t}_{n}'.replace(':', '-'); os.makedirs('locks', exist_ok=True)
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        s = time.time(); gc.collect()
        try: globals()['job_' + t](n); print('OK', t, n, round(time.time() - s, 1), flush=True)
        except Exception as ex: print('FAIL', t, n, repr(ex), flush=True); traceback.print_exc()
