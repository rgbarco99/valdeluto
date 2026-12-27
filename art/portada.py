"""portada.py - Title art: the 3D lake with the drowned, and the drawn Vera in front of it."""
import sys, cv2, numpy as np, plates, inker, vera2d
import json
from kit import *
def MZ():
    import cast; return -.74 + 1.2677
def scene(k=2.0, spp=5):
    p = plates.PL['portada']; reset(); p['fn'](); world(p['wk']); camera(*p['cam']); HEADS_ = [(a, b, c, .066) for a, b, c in plates.HEADS]; HEADS_.append((1.10, 1.1, MZ(), .066)); from bpy_extras.object_utils import world_to_camera_view as w2c; bpy.context.view_layer.update(); f = lambda v: (lambda q: (q.x, 1 - q.y))(w2c(bpy.context.scene, bpy.context.scene.camera, Vector(v))); json.dump([[*f((a, b - .1, c)), f((a + r, b - .1, c))[0] - f((a, b - .1, c))[0]] for a, b, c, r in HEADS_], open('exr/heads.json', 'w')); render('exr/portada.exr', int(1420 * k), int(820 * k), spp)
def faces(rgb, w, h):
    """The drowned have no face to speak of: paper, two holes and a line."""
    H = sorted(json.load(open('exr/heads.json')), key=lambda q: q[2]); rgb = rgb.copy()
    for i, (x, y, r) in enumerate(H):
        x, y, r = x * w, y * h, r * w; K = 4; S = lambda *v: tuple(int(q * 2 ** K) for q in v); el = lambda cx, cy, a, b, c, t=-1, a0=0, a1=360, rot=0: cv2.ellipse(rgb, S(cx, cy), S(a, b), rot, a0, a1, c, t, cv2.LINE_AA, K); ink, pap = (13, 11, 14), (236, 229, 214)
        el(x, y + r * .42, r * .80, r * 1.12, pap); [el(x + sg * r * .34, y + r * .02, r * .205, r * .27, ink) for sg in (-1, 1)]; [el(x + sg * r * .30, y + r * .06, r * .05, r * .06, pap) for sg in (-1, 1)]
        el(x, y + r * .93, r * .20, r * .06, ink); [el(x + r * (.44 + q * .10), y + r * (.62 - q * .02), r * .02, r * (.34 - q * .05), ink, -1, 0, 360, 18) for q in range(4)]; el(x, y + r * .42, r * .80, r * 1.12, ink, max(1, int(r * .07)), 20, 160)
        for q in range(7): u = -.66 + q * .22; el(x + r * u, y - r * (.62 - .25 * u * u), r * .12, r * (.34 + .12 * ((q * 7) % 3)), ink, -1, 0, 360, u * 14)
    return rgb
def compose(W, H, vk, vx, vy, out, e='n'):
    P = inker.load('exr/portada.exr'); h, w = P['z'].shape; s = w / W; rgb, a, d = inker.ink(P, dict(gain=2.0, lift=.8, sky=(.12, .6, .6), dots=5.4 * s, hatch=6.8 * s, line=.62 * s, wob=1.0)); hh = int(w * H / W); y0 = (h - hh) // 2 if hh <= h else 0
    rgb = faces(rgb, w, h)
    rgb = cv2.resize(rgb[y0:y0 + hh], (W, H), interpolation=cv2.INTER_AREA)
    # the left side goes darker so that her outline reads
    im, _ = vera2d.bgra(vera2d.draw(e, W=860, H=1060)); M = np.float32([[vk, 0, vx - 410 * vk], [0, vk, vy - 322 * vk]]); f = cv2.INTER_AREA if vk < 1 else cv2.INTER_CUBIC; c = cv2.warpAffine(im[..., 2::-1], M, (W, H), flags=f); a = cv2.warpAffine(im[..., 3], M, (W, H)); r = max(3, int(W / 380)); q = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(2, (2 * r + 1, 2 * r + 1))), (0, 0), .8)[..., None] / 255.; a = a[..., None] / 255.
    rgb = rgb * (1 - q) + np.array([236, 229, 214]) * q; q2 = cv2.dilate((a[..., 0] * 255).astype(np.uint8), np.ones((3, 3), np.uint8))[..., None] / 255.; rgb = rgb * (1 - q2) + np.array([13, 11, 14]) * q2; rgb = (rgb * (1 - a) + c * a).astype(np.uint8); cv2.imwrite(out, rgb[..., ::-1]); return rgb
if __name__ == '__main__':
    if 'r' in sys.argv: scene(2.0 if 'big' in sys.argv else 1.4)
    compose(1640, 946, 1.02, 380, 400, 'png/portada.png')
