# hand.py - Prints of wet, red hands: a real hand mesh pressed on a surface, with uneven ink, smears and drips
import bpy, numpy as np, cv2, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import human
from human import base
N = 420
def heights():
    h = human.Human(); b = base(); V = h.V[:13380]; w = b['w']
    ids = sorted({int(i) for k, l in w.items() if k.endswith('.L') and (k.startswith('finger') or k.startswith('metacarpal') or k.startswith('wrist')) for i, q in l if q > .3 and i < 13380}); S = set(ids)
    F = [f for f in b['F']['body'] if all(i in S for i in f)]; m = {k: i for i, k in enumerate(ids)}
    P = V[ids]; fing = V[[int(i) for k, l in w.items() if k.startswith('finger3-3.L') for i, q in l if q > .5 and i < 13380]].mean(0); wr = V[[int(i) for k, l in w.items() if k == 'wrist.L' for i, q in l if q > .5 and i < 13380]].mean(0)
    c = P.mean(0); u = fing - wr; u /= np.linalg.norm(u); q = P - c; q = q - np.outer(q @ u, u); _, _, vt = np.linalg.svd(q, full_matrices=False); s = vt[0]; s = s - (s @ u) * u; s /= np.linalg.norm(s); n = np.cross(u, s)
    me = bpy.data.meshes.new('hand'); me.from_pydata([tuple(x) for x in P], [], [[m[i] for i in f] for f in F]); o = bpy.data.objects.new('hand', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('s', 'SUBSURF'); d.levels = 2; dg = bpy.context.evaluated_depsgraph_get(); t = BVHTree.FromObject(o, dg)
    R = .125; out = []
    for sg in (1, -1):
        H = np.full((N, N), np.nan)
        for y in range(N):
            for x in range(N):
                p = c + u * (R - 2 * R * y / N) + s * (2 * R * x / N - R) + n * sg * .2; r = t.ray_cast(Vector(p), Vector(-n * sg), .4)
                if r[0] is not None: H[y, x] = (np.array(r[0]) - c) @ n * sg
        out.append(H)
    return out
if __name__ == '__main__':
    for i, H in enumerate(heights()):
        np.save(f'/tmp/hand{i}.npy', H); a = np.nan_to_num((H - np.nanmin(H)) / (np.nanmax(H) - np.nanmin(H))); cv2.imwrite(f'/tmp/hand{i}.png', a * 255)
