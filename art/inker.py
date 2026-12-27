"""inker.py - Turns Blender passes (light, depth, normal, albedo, ids) into an inked manga plate."""
import numpy as np, cv2, OpenEXR, sys
cv2.setNumThreads(2)
def load(path):
    f = OpenEXR.File(path, separate_channels=True); g = {}
    for p in f.parts:
        for k, c in p.channels.items(): g[k if '.' in k else p.name() + '.' + k] = c.pixels.astype(np.float32)
    keys = list(g)
    def pick(*names):
        for n in names:
            for k in keys:
                if k.endswith(n): return g[k]
        raise KeyError((names, keys))
    P = {'rgb': np.dstack([pick('Combined.' + c) for c in 'RGB']), 'a': pick('Combined.A'), 'z': pick('Depth.V', 'Depth.Z'), 'id': pick('Index.V', 'Index.X')}
    P['n'] = np.dstack([pick('Normal.' + c) for c in 'XYZ']); P['alb'] = np.dstack([pick('Color.' + c) for c in 'RGB'])
    return P

def noise(h, w, s, seed=0):
    r = np.random.RandomState(seed); n = r.rand(int(h / s) + 3, int(w / s) + 3).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def ink(P, o=None):
    """Returns (rgb uint8, alpha uint8, depth uint8). Works at 2x and reduces, so every line is antialiased."""
    o = dict(dict(gamma=0.62, gain=1.0, line=1.0, hatch=6.6, black=0.16, dots=5.2, mist=0.0, far=None, floor=0.0, wob=1.2, paper=(236, 229, 214), tone=1.0, cross=0.30, zscale=1.0), **(o or {}))
    H, W = P['z'].shape; S = 2 if H * W < 2.2e6 else 1; h, w = H * S, W * S
    up = lambda x, m=cv2.INTER_LINEAR: cv2.resize(x, (w, h), interpolation=m)
    z = np.minimum(P['z'], 1e3); L = cv2.cvtColor(np.maximum(P['rgb'], 0), cv2.COLOR_RGB2GRAY); A = P['alb'].mean(2); red = (P['alb'][..., 0] > 0.15) & (P['alb'][..., 0] > 2.2 * P['alb'][..., 1])
    a = P['a']; bg = a < 0.5
    A = np.where(red, P['alb'][..., 0], A); shade = L / np.maximum(A, 0.05)
    # --- contour lines ---
    lap = lambda q, k: np.abs(cv2.filter2D(q, -1, np.array(k, np.float32)))
    iz = 1.0 / np.maximum(z, 0.05)                                            # inverse depth is linear on screen for planes
    dz = np.maximum.reduce([lap(iz, [[1, -2, 1]]), lap(iz, [[1], [-2], [1]])]) / iz
    nx = sum(np.abs(cv2.Sobel(P['n'][..., i], -1, 1, 0, ksize=3)) + np.abs(cv2.Sobel(P['n'][..., i], -1, 0, 1, ksize=3)) for i in range(3)) / 4
    idd = P['id']; de = ((np.abs(cv2.Sobel(idd, -1, 1, 0, ksize=1)) + np.abs(cv2.Sobel(idd, -1, 0, 1, ksize=1))) > 0.4).astype(np.float32)
    sil = sm(0.012, 0.05, dz); crease = sm(0.35, 1.1, nx) * 0.75 + de * 0.3
    if o['far']: fade = np.clip(1.25 - z / o['far'], 0.35, 1.0); sil, crease = sil * np.maximum(fade, 0.6), crease * fade
    r = max(1, int(round(o['line'] * 1.6 * W / 1700 * S / 2)))
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    silU = cv2.GaussianBlur(cv2.dilate(up(sil), kern), (0, 0), 0.8 * o['line']); crU = cv2.GaussianBlur(up(crease), (0, 0), 0.9 * o['line'])
    line = np.maximum(sm(0.3, 0.62, silU), sm(0.26, 0.55, crU))
    # hand wobble
    if o['wob']:
        gy, gx = np.mgrid[0:h, 0:w].astype(np.float32); line = cv2.remap(line, gx + noise(h, w, 46, 1) * o['wob'] * 3, gy + noise(h, w, 46, 2) * o['wob'] * 3, cv2.INTER_LINEAR)
    else: gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Painted sky: dark at the top, paler over the horizon, torn clouds
    if o.get('sky'):
        sk = z > 900
        if sk.any():
            yy = np.mgrid[0:H, 0:W][0].astype(np.float32); hz = max(1, np.where(sk)[0].max()); v = np.clip(yy / hz, 0, 1); lo, hi, cl = o['sky']; cld = cv2.resize(noise(H, W * 1, W / 9, 21), (W, H)); cld = noise(H, int(W / 3), W / 16, 21); cld = cv2.resize(cld, (W, H), interpolation=cv2.INTER_CUBIC) + .5 * cv2.resize(noise(H, int(W / 3), W / 40, 22), (W, H), interpolation=cv2.INTER_CUBIC)
            shade = np.where(sk, np.clip(lo + (hi - lo) * v ** 1.7 + cl * cld, .02, 3) ** (1 / o['gamma']) / o['gain'], shade); L = np.where(sk, shade, L); A = np.where(sk, 1.0, A)
    # --- light as ink: solid black, cross hatching, hatching ---
    T = up(np.clip(shade * o['gain'], 0, 4) ** o['gamma'] + o['floor']); T = cv2.GaussianBlur(T, (0, 0), 1.2) + noise(h, w, 9, 3) * 0.05 + noise(h, w, 60, 4) * 0.05
    n = P['n']; vert = up(np.abs(n[..., 2])); side = up(np.abs(n[..., 0]))
    g = o['hatch'] * S / 2; ang = np.where(vert > 0.8, 0.10, np.where(side > 0.75, -1.15, -0.72)).astype(np.float32)
    wo = noise(h, w, 70, 5) * 9 + noise(h, w, 22, 6) * 2.4
    def stripes(an, gap): u = (gx * np.sin(an) + gy * np.cos(an) + wo) / gap; return np.abs((u % 1.0) - 0.5) * 2
    cov1 = 1 - sm(o['black'] + 0.02, o.get('hi', 0.78), T); cov2 = 1 - sm(o['black'] + 0.0, o['cross'] + 0.14, T)
    h1 = sm(-0.16, 0.16, cov1 * 1.12 - 0.13 - stripes(ang, g)); h2 = sm(-0.16, 0.16, cov2 * 1.05 - 0.1 - stripes(ang + 1.05, g * 0.92))
    solid = 1 - sm(o['black'] - 0.03, o['black'] + 0.05, T)
    shadow = np.maximum.reduce([h1, h2, solid])
    # --- material as screentone ---
    Au = up(A) ** o.get('lift', 1.0); dens = np.clip((0.72 - Au) * 1.05, 0, 0.62) * o['tone']; dk = up(A) < 0.10
    c, s = 0.7071, 0.7071; dg = o['dots'] * S / 2; u, v = (gx * c + gy * s) / dg, (gy * c - gx * s) / dg
    rr = np.hypot((u % 1) - 0.5, (v % 1) - 0.5); rad = np.sqrt(np.maximum(dens, 0) / np.pi)
    dots = sm(-0.09, 0.09, rad - rr) * (dens > 0.03)
    lit = sm(0.55, 1.25, up(np.clip(L * o['gain'], 0, 4)))                     # strong light burns the tone out to paper
    dots *= 1 - 0.85 * sm(0.9, 1.7, T)
    lite = up(np.clip(np.maximum(shade * np.maximum(A, 0.05) / 0.05, 0) * o['gain'], 0, 4)); lite = cv2.GaussianBlur(lite, (0, 0), 1.5) + noise(h, w, 40, 8) * 0.12
    glint = sm(0.9, 1.5, up(np.clip(L * o['gain'], 0, 2)))                     # patent leather and lacquer
    wl = np.clip((lite - o.get('wlo', 0.42)) * o.get('wk', 0.42), 0, 0.5); wline = sm(-0.14, 0.14, wl * 1.0 - 0.02 - (1 - stripes(ang + 0.5, g * 1.25)) ) * (wl > 0.03)
    solidmat = dk * (1 - np.maximum(glint, wline * 0.85))  # black cloth is modelled with white engraving
    # ink drawn in the texture itself (grain, wallpaper, joints)
    Ab = cv2.GaussianBlur(A, (0, 0), 5); tex = up(np.clip((Ab - A) / np.maximum(Ab, 0.05), 0, 1)); texl = sm(0.22, 0.5, tex) * (T > o['black'])
    glow = cv2.GaussianBlur(cv2.dilate(up((L > 2.2).astype(np.float32)), np.ones((3, 3), np.uint8)), (0, 0), 0.8)     # flames and glints stay paper white
    K = np.maximum.reduce([line * (1 - glow), shadow, dots * 0.92, solidmat, texl * 0.9]) * (1 - glow)
    # white scratches along silhouettes that fall inside black: classic rim
    dark = cv2.GaussianBlur(np.maximum(solid, solidmat), (0, 0), 3); rim = (1 - glow) * sm(0.45, 0.9, cv2.GaussianBlur(up(sil + crease * 0.6), (0, 0), 1.0)) * sm(0.75, 0.98, dark) * o.get('rim', 0.55)
    # --- compose ---
    ik = np.array([13, 11, 14], np.float32); pp = np.array(o['paper'], np.float32); rd = np.array([200, 23, 30], np.float32)
    base = np.where(up(red.astype(np.float32))[..., None] > 0.5, rd, pp); 
    img = base * (1 - K[..., None]) + ik * K[..., None]; img = img * (1 - rim[..., None]) + np.array([150, 142, 130], np.float32) * rim[..., None]
    if o['mist']:
        far = up(np.clip((np.minimum(z, 60) - o['mist']) / o['mist'], 0, 0.55)); img = img * (1 - far[..., None]) + pp * far[..., None]
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    zz = np.where(bg, np.nan, z); near, farz = np.nanpercentile(zz, 1), np.nanpercentile(zz, 98); d = 1 - np.clip((1 / near - 1 / np.maximum(z, near)) / (1 / near - 1 / farz + 1e-6), 0, 1)
    return np.clip(img, 0, 255).astype(np.uint8), np.clip(a * 255, 0, 255).astype(np.uint8), (d * 255).astype(np.uint8)
FACE = dict(gamma=0.6, gain=1.25, hi=0.58, hatch=5.4, black=0.17, dots=4.6, line=0.8, wob=0.5, cross=0.26, rim=0.8)
def save(path, rgb, q=90): cv2.imwrite(path, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q] if path.endswith('jpg') else [])
if __name__ == '__main__':
    P = load(sys.argv[1]); rgb, a, d = ink(P); save(sys.argv[2], rgb)
