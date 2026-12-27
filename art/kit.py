"""kit.py - Modelling kit for Blender: lathes, mouldings, period furniture, architecture. Units are metres."""
from paths import *
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
pi = math.pi
M = {}
THREADS = 2

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M.clear()
    import addon_utils; addon_utils.enable('cycles')

def link(o): bpy.context.scene.collection.objects.link(o); return o

# ---------- Materials: tone = albedo; ink lines are baked in the albedo ----------
def mat(name, tone=0.7, kind=None, scale=1.0, dark=0.02, rough=None, rgb=None):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if rough is None: bs = nt.nodes.new('ShaderNodeBsdfDiffuse'); col = bs.inputs['Color']
    else:
        bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); col = bs.inputs['Base Color']; bs.inputs['Roughness'].default_value = rough
        if 'Specular IOR Level' in bs.inputs: bs.inputs['Specular IOR Level'].default_value = 1.0
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    c = rgb or (tone, tone, tone); col.default_value = (*c, 1)
    if kind:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
        def two(a, ca, b, cb): el[0].position = a; el[0].color = (*ca, 1); el[1].position = b; el[1].color = (*cb, 1)
        d = (dark,) * 3
        if kind in ('wood', 'woodx', 'woody'):
            ax = {'wood': 2, 'woodx': 0, 'woody': 1}[kind]
            s = [26 * scale] * 3; s[ax] = 1.1 * scale; mp.inputs['Scale'].default_value = s
            n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 2; n.inputs['Distortion'].default_value = 0.6
            nt.links.new(mp.outputs[0], n.inputs['Vector'])
            w = nt.nodes.new('ShaderNodeMath'); w.operation = 'PINGPONG'; w.inputs[1].default_value = 0.055; nt.links.new(n.outputs[0], w.inputs[0])
            two(0.006, d, 0.012, c); nt.links.new(w.outputs[0], ramp.inputs[0])
        elif kind == 'stone':
            mp.inputs['Scale'].default_value = [scale] * 3
            n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 6; nt.links.new(mp.outputs[0], n.inputs['Vector'])
            two(0.34, d, 0.40, c); nt.links.new(n.outputs[0], ramp.inputs[0])
        elif kind in ('damask', 'carpet'):
            # Ornamental wallpaper: product of sines gives repeated lozenge florals
            mp.inputs['Scale'].default_value = [scale] * 3
            sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(mp.outputs[0], sx.inputs[0])
            def op(o, a, b=None):
                q = nt.nodes.new('ShaderNodeMath'); q.operation = o
                for i, v in enumerate((a, b)):
                    if v is None: continue
                    if isinstance(v, (int, float)): q.inputs[i].default_value = v
                    else: nt.links.new(v, q.inputs[i])
                return q.outputs[0]
            u = sx.outputs[0] if kind == 'carpet' else op('ADD', sx.outputs[0], sx.outputs[1]); v = sx.outputs[1 if kind == 'carpet' else 2]
            a = op('MULTIPLY', op('SINE', op('MULTIPLY', u, 14)), op('SINE', op('MULTIPLY', v, 9)))
            b = op('MULTIPLY', op('SINE', op('MULTIPLY', u, 42)), op('COSINE', op('MULTIPLY', v, 36)))
            f = op('ABSOLUTE', op('ADD', a, op('MULTIPLY', b, 0.45)))
            two(0.045, d, 0.075, c); nt.links.new(op('ABSOLUTE', op('SUBTRACT', f, 0.42)), ramp.inputs[0])
        nt.links.new(ramp.outputs[0], col)
    M[name] = m; return m

def attr_mat(name='attr', glow=0.0):
    """Diffuse material that reads its tone from the vertex colour layer 'tone'."""
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'tone'
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], d.inputs[0])
    if glow:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = glow; nt.links.new(a.outputs[0], e.inputs[0]); ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(d.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs[0])
    else: nt.links.new(d.outputs[0], out.inputs[0])
    M[name] = m; return m

def emit(name, k=5):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = k
    nt.links.new(e.outputs[0], out.inputs['Surface']); M[name] = m; return m

# ---------- Mesh primitives ----------
def obj(name, verts, faces, m=None, smooth=False, bevel=0, seg=1):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
    o = link(bpy.data.objects.new(name, me))
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    return o

def box(x, y, z, w, d, h, m, bevel=0.006, rot=0, parent=None):
    """Box whose base centre is (x, y, z)."""
    a, b = w / 2, d / 2
    v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = obj('box', v, f, m, bevel=min(bevel, w / 3, d / 3, h / 3)); o.location = (x, y, z); o.rotation_euler[2] = rot
    if parent: o.parent = parent
    return o

def lathe(x, y, z, prof, m, seg=20, axis='Z', scale=1, parent=None):
    """Turned object from a (radius, height) profile."""
    v, f = [], []
    n = len(prof)
    for r, h in prof:
        for s in range(seg):
            a = 2 * pi * s / seg; v.append((r * math.cos(a) * scale, r * math.sin(a) * scale, h * scale))
    for i in range(n - 1):
        for s in range(seg):
            t = (s + 1) % seg; f.append((i * seg + s, i * seg + t, (i + 1) * seg + t, (i + 1) * seg + s))
    if tuple(prof[0]) != tuple(prof[-1]): f.append(tuple(reversed(range(seg)))); f.append(tuple(range((n - 1) * seg, n * seg)))
    o = obj('lathe', v, f, m, smooth=True); o.location = (x, y, z)
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(42)
    if axis == 'X': o.rotation_euler = (0, pi / 2, 0)
    if axis == 'Y': o.rotation_euler = (-pi / 2, 0, 0)
    if parent: o.parent = parent
    return o

def tube(pts, r, m, seg=8, closed=False, taper=None):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, seg // 4); cu.use_fill_caps = True; cu.resolution_u = 8
    sp = cu.splines.new('NURBS' if len(pts) > 2 else 'POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1); sp.points[i].radius = taper(i / (len(pts) - 1)) if taper else 1
    sp.use_cyclic_u = closed; sp.use_endpoint_u = True; sp.order_u = 3
    o = link(bpy.data.objects.new('tube', cu)); cu.materials.append(m); return o

def prism(pts2, h, m, loc=(0, 0, 0), plane='XZ', bevel=0.004):
    """Extrude a 2D outline. plane XZ extrudes along +Y, XY along +Z, YZ along +X."""
    n = len(pts2); fn = {'XZ': lambda p, t: (p[0], t, p[1]), 'XY': lambda p, t: (p[0], p[1], t), 'YZ': lambda p, t: (t, p[0], p[1])}[plane]
    v = [fn(p, 0) for p in pts2] + [fn(p, h) for p in pts2]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = obj('prism', v, f, m, bevel=bevel); o.location = loc
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def group(fn, x=0, y=0, z=0, rot=0, s=1):
    """Run a builder at the origin and place everything it created under one empty."""
    before = set(bpy.data.objects); fn(); e = link(bpy.data.objects.new('grp', None))
    for o in set(bpy.data.objects) - before:
        if o is not e and o.parent is None: o.parent = e
    e.location = (x, y, z); e.rotation_euler[2] = rot; e.scale = (s,) * 3 if not isinstance(s, tuple) else s
    return e

def moulding(x0, x1, y, z, prof, m, axis='X'):
    """Linear moulding with a (depth, height) profile, running along X against a wall at y (towards -y), or along Y."""
    n = len(prof)
    if axis == 'X': v = [(x, y - d, z + h) for x in (x0, x1) for d, h in prof]
    else:
        s = 1 if y < 0 else -1; v = [(y + s * d, x, z + h) for x in (x0, x1) for d, h in prof]
    f = [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)]
    o = obj('mould', v, f, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

CORNICE = [(0, 0), (0.02, 0), (0.02, 0.05), (0.05, 0.08), (0.05, 0.1), (0.09, 0.15), (0.14, 0.17), (0.14, 0.2), (0.19, 0.22), (0.19, 0.27), (0, 0.27)]
SKIRT = [(0.0, 0), (0.035, 0), (0.035, 0.16), (0.02, 0.19), (0.02, 0.21), (0, 0.22)]
RAIL = [(0, 0), (0.03, 0.01), (0.05, 0.03), (0.05, 0.06), (0.02, 0.09), (0, 0.09)]

def panel(x, y, z, w, h, m, d=0.03, inset=0.07):
    """Raised wall panel (wainscot, door, furniture front) facing -Y."""
    box(x, y - d / 2, z, w, d, h, m, 0.004)
    t = 0.022
    for (cx, cz, ww, hh) in ((x, z + inset, w - 2 * inset, t), (x, z + h - inset - t, w - 2 * inset, t), (x - w / 2 + inset + t / 2, z + inset, t, h - 2 * inset), (x + w / 2 - inset - t / 2, z + inset, t, h - 2 * inset)):
        box(cx, y - d - 0.006, cz, ww, 0.018, hh, m, 0.006)
    if w > 3 * inset and h > 4 * inset: box(x, y - d - 0.004, z + inset * 1.9, w - inset * 3.8, 0.012, h - inset * 3.8, m, 0.01)

# ---------- Furniture ----------
LEG = [(0.018, 0), (0.026, 0.015), (0.026, 0.05), (0.016, 0.07), (0.03, 0.12), (0.034, 0.2), (0.022, 0.3), (0.018, 0.33), (0.03, 0.35), (0.03, 0.365), (0.02, 0.38), (0.032, 0.4), (0.032, 0.45)]
def wood(): return mat('wood', 0.30, 'wood')
def woodd(): return mat('woodd', 0.13, 'wood', 1.3, 0.01)
def woodl(): return mat('woodl', 0.55, 'wood')
def brass(): return mat('brass', 0.62, rough=0.25)
def iron(): return mat('iron', 0.06, rough=0.4)
def linen(): return mat('linen', 0.86)
def velvet(): return mat('velvet', 0.2)
def glass(): return mat('glass', 0.03, rough=0.05)

def cushion(x, y, z, w, d, h, m):
    o = box(x, y, z, w, d, h, m, 0); s = o.modifiers.new('b', 'BEVEL'); s.width = min(h * 0.48, w * 0.2, d * 0.2); s.segments = 4
    for p in o.data.polygons: p.use_smooth = True
    return o

def chair(x=0, y=0, z=0, rot=0, s=1):
    """High-backed dining chair: turned legs, carved crest, vertical splats, upholstered seat."""
    def b():
        w, u = wood(), velvet()
        for sx in (-1, 1):
            lathe(sx * 0.2, -0.2, 0, LEG, w, 12)
            pts = [(sx * 0.19, 0.2, 0), (sx * 0.19, 0.2, 0.45), (sx * 0.195, 0.235, 0.8), (sx * 0.2, 0.29, 1.16)]
            tube(pts, 0.021, w)
            lathe(sx * 0.2, 0.29, 1.15, [(0.014, 0), (0.024, 0.02), (0.012, 0.035), (0.026, 0.06), (0.018, 0.085), (0.002, 0.1)], w, 12)
            tube([(sx * 0.2, -0.2, 0.13), (sx * 0.19, 0.2, 0.13)], 0.012, w)
        tube([(-0.2, 0, 0.13), (0.2, 0, 0.13)], 0.012, w)
        box(0, -0.2, 0.39, 0.42, 0.03, 0.06, w); box(0, 0.2, 0.39, 0.42, 0.03, 0.06, w)
        for sx in (-1, 1): box(sx * 0.2, 0, 0.39, 0.03, 0.4, 0.06, w)
        cushion(0, 0, 0.44, 0.45, 0.44, 0.07, u)
        # carved crest rail
        crest = [(-0.2, 0), (0.2, 0), (0.2, 0.07), (0.15, 0.075), (0.11, 0.12), (0.06, 0.115), (0.03, 0.16), (0, 0.175), (-0.03, 0.16), (-0.06, 0.115), (-0.11, 0.12), (-0.15, 0.075), (-0.2, 0.07)]
        o = prism(crest, 0.03, w, (0, 0.26, 1.02)); o.rotation_euler[0] = -0.14
        box(0, 0.232, 0.62, 0.38, 0.025, 0.05, w)
        for i in range(-2, 3):
            tube([(i * 0.066, 0.235, 0.66), (i * 0.066, 0.25, 0.85), (i * 0.066, 0.275, 1.04)], 0.011, w)
    return group(b, x, y, z, rot, s)

def armchair(x=0, y=0, z=0, rot=0, s=1):
    """Winged leather armchair with buttoned back."""
    def b():
        u, w = mat('leather', 0.16, rough=0.45), wood()
        for sx in (-1, 1):
            for sy in (-1, 1): lathe(sx * 0.32, sy * 0.3, 0, [(0.02, 0), (0.035, 0.03), (0.02, 0.07), (0.04, 0.12), (0.04, 0.16)], w, 12)
            cushion(sx * 0.37, -0.04, 0.16, 0.17, 0.76, 0.5, u)
            lathe(sx * 0.37, -0.43, 0.66, [(0.095, 0), (0.095, 0.7), (0.08, 0.72)], u, 16, 'Y')
            lathe(sx * 0.37, -0.435, 0.66, [(0.075, 0), (0.06, 0.012), (0.03, 0.016)], u, 16, 'Y').rotation_euler = (pi / 2, 0, 0)
            o = cushion(sx * 0.39, 0.2, 0.6, 0.1, 0.34, 0.6, u); o.rotation_euler = (-0.1, 0, sx * 0.25)
        cushion(0, 0, 0.14, 0.7, 0.72, 0.2, u); cushion(0, -0.05, 0.32, 0.58, 0.66, 0.17, u)
        back = [(-0.36, 0), (0.36, 0), (0.38, 0.7), (0.3, 0.84), (0.14, 0.86), (0, 0.92), (-0.14, 0.86), (-0.3, 0.84), (-0.38, 0.7)]
        o = prism(back, 0.17, u, (0, 0.24, 0.34), bevel=0.055); o.modifiers['b'].segments = 4; o.rotation_euler[0] = -0.13
        for p in o.data.polygons: p.use_smooth = True
        for r in range(4):
            for c in range(-2, 3 if r % 2 else 2):
                cx = (c + (0 if r % 2 else 0.5)) * 0.125; cz = 0.58 + r * 0.14; cy = 0.232 + (cz - 0.34) * 0.13
                lathe(cx, cy + 0.01, cz, [(0.013, 0), (0.009, 0.01), (0.001, 0.013)], brass(), 10, 'Y').rotation_euler = (pi / 2, 0, 0)
                for q in (-1, 1): tube([(cx, cy, cz), (cx + q * 0.03, cy - 0.006, cz + 0.07), (cx + q * 0.0625, cy + 0.008, cz + 0.14)], 0.0035, mat('seam', 0.02))
    return group(b, x, y, z, rot, s)

def clock(x=0, y=0, z=0, rot=0, s=1):
    """Longcase clock: moulded plinth, glazed trunk with pendulum, hood with columns, arched pediment."""
    def b():
        w, d, br = wood(), woodd(), brass()
        box(0, 0, 0, 0.6, 0.36, 0.1, d); box(0, 0, 0.1, 0.55, 0.33, 0.42, w, 0.01); panel(0, -0.165, 0.14, 0.46, 0.34, w, 0.012, 0.05)
        for i, (ww, hh) in enumerate(((0.58, 0.03), (0.54, 0.03), (0.48, 0.03))): box(0, 0, 0.52 + i * 0.03, ww, 0.34 - i * 0.025, hh, d, 0.01)
        box(0, 0.12, 0.61, 0.42, 0.04, 1.02, d)                                    # trunk back
        for sx in (-1, 1): box(sx * 0.19, 0, 0.61, 0.045, 0.27, 1.02, w); lathe(sx * 0.215, -0.13, 0.63, [(0.02, 0), (0.024, 0.02), (0.015, 0.04), (0.015, 0.93), (0.024, 0.95), (0.02, 0.98)], w, 12)
        box(0, -0.12, 0.61, 0.36, 0.03, 0.07, w); box(0, -0.12, 1.56, 0.36, 0.03, 0.07, w)
        tube([(0, 0.02, 1.62), (0.05, 0.02, 0.98)], 0.006, br); lathe(0.055, -0.01, 0.93, [(0.07, 0), (0.075, 0.012), (0.05, 0.025), (0.002, 0.03)], br, 28, 'Y').rotation_euler = (pi / 2, 0, 0)
        for sx in (-1, 1): tube([(sx * 0.09, 0.04, 1.62), (sx * 0.09, 0.04, 1.2 + sx * 0.08)], 0.003, br); lathe(sx * 0.09, 0.04, 1.0 + sx * 0.08, [(0.002, 0), (0.03, 0.02), (0.03, 0.2), (0.002, 0.22)], br, 14)
        for i, (ww, hh) in enumerate(((0.46, 0.03), (0.54, 0.03), (0.62, 0.035))): box(0, 0, 1.63 + i * 0.03, ww, 0.3 + i * 0.03, hh, d, 0.01)
        box(0, 0.02, 1.725, 0.54, 0.3, 0.58, w)
        for sx in (-1, 1): lathe(sx * 0.27, -0.15, 1.73, [(0.026, 0), (0.03, 0.02), (0.018, 0.045), (0.02, 0.25), (0.016, 0.52), (0.028, 0.545), (0.028, 0.57)], w, 14)
        # dial
        ar = [(0.2 * math.cos(a), 0.2 * math.sin(a)) for a in [pi * i / 16 for i in range(17)]]
        prism([(-0.215, -0.26), (0.215, -0.26), (0.215, 0.02)] + [(p[0] * 1.07, 0.03 + p[1] * 1.07) for p in ar] + [(-0.215, 0.02)], 0.02, d, (0, -0.15, 2.02))
        fc = mat('dial', 0.9); lathe(0, -0.155, 2.0, [(0.185, 0), (0.185, 0.006)], fc, 40, 'Y').rotation_euler = (pi / 2, 0, 0)
        lathe(0, -0.16, 2.0, [(0.2, 0), (0.2, 0.016), (0.184, 0.02), (0.184, 0)], br, 40, 'Y').rotation_euler = (pi / 2, 0, 0)
        k = mat('black', 0.01)
        for i in range(60):
            a = i * pi / 30; L = 0.03 if i % 5 == 0 else 0.008; R = 0.165 if i % 5 else 0.158
            o = box(0, 0, 0, 0.012 if i % 15 == 0 else 0.007 if i % 5 == 0 else 0.003, 0.004, L, k, 0); o.location = (math.sin(a) * (R - L / 2), -0.163, 2.0 + math.cos(a) * (R - L / 2)); o.rotation_euler[1] = a
        for a, L, ww in ((-0.35, 0.1, 0.016), (-1.0 * pi * 2 * 22 / 60 * 0 - 2.1, 0.145, 0.01)):
            o = prism([(-ww / 2, -0.02), (ww / 2, -0.02), (ww * 0.9, L * 0.55), (0, L), (-ww * 0.9, L * 0.55)], 0.004, k, (0, -0.17, 2.0)); o.rotation_euler[1] = a
        lathe(0, -0.165, 2.0, [(0.012, 0), (0.012, 0.01)], br, 14, 'Y').rotation_euler = (pi / 2, 0, 0)
        # hood: cornice, swan-neck pediment and finials
        for i, (ww, hh) in enumerate(((0.6, 0.03), (0.66, 0.03), (0.7, 0.025))): box(0, 0.01, 2.305 + i * 0.03, ww, 0.36 + i * 0.03, hh, d, 0.01)
        sw = [(0.33, 0), (0.33, 0.05), (0.24, 0.08), (0.16, 0.15), (0.1, 0.22), (0.055, 0.225), (0.045, 0.19), (0.07, 0.17), (0.07, 0.13), (0.03, 0.06), (0.03, 0)]
        for sx in (-1, 1):
            prism([(sx * p[0], p[1]) for p in sw], 0.05, w, (0, -0.17, 2.39)); lathe(sx * 0.07, -0.18, 2.585, [(0.03, 0), (0.02, 0.012), (0.003, 0.018)], br, 16, 'Y').rotation_euler = (pi / 2, 0, 0)
            lathe(sx * 0.3, -0.13, 2.44, FINIAL, br, 14)
        lathe(0, -0.13, 2.44, FINIAL, br, 14, scale=1.5)
    return group(b, x, y, z, rot, s)
FINIAL = [(0.012, 0), (0.024, 0.012), (0.012, 0.03), (0.03, 0.055), (0.032, 0.075), (0.012, 0.1), (0.006, 0.13), (0.001, 0.16)]

def candelabra(x=0, y=0, z=0, arms=2, lit=True, s=1, rot=0):
    def b():
        br = brass()
        lathe(0, 0, 0, [(0.075, 0), (0.078, 0.012), (0.05, 0.025), (0.02, 0.04), (0.014, 0.08), (0.026, 0.1), (0.014, 0.125), (0.012, 0.22), (0.024, 0.24), (0.014, 0.26), (0.014, 0.3)], br, 20)
        cups = [(0, 0, 0.3)]
        for i in range(arms):
            a = 2 * pi * i / arms; c, q = math.cos(a), math.sin(a)
            tube([(0, 0, 0.23), (c * 0.07, q * 0.07, 0.19), (c * 0.14, q * 0.14, 0.2), (c * 0.15, q * 0.15, 0.27)], 0.007, br); cups.append((c * 0.15, q * 0.15, 0.27))
        for cx, cy, cz in cups:
            lathe(cx, cy, cz, [(0.008, 0), (0.03, 0.012), (0.032, 0.016), (0.016, 0.02), (0.016, 0.045), (0.02, 0.05)], br, 16); candle(cx, cy, cz + 0.045, 0.13, lit)
    return group(b, x, y, z, rot, s)

def candle(x, y, z, h=0.15, lit=True, r=0.011, k=4):
    lathe(x, y, z, [(r, 0), (r, h * 0.9), (r * 1.12, h * 0.95), (r * 0.7, h)], mat('wax', 0.9), 12)
    if lit:
        lathe(x, y, z + h + 0.004, [(0.001, 0), (r * 0.7, 0.012), (r * 0.8, 0.02), (r * 0.4, 0.04), (0.0005, 0.06)], emit('flame', 30), 10)
        l = bpy.data.lights.new('c', 'POINT'); l.energy = k; l.shadow_soft_size = 0.02; o = link(bpy.data.objects.new('c', l)); o.location = (x, y, z + h + 0.07); return o

def frame(x, y, z, w, h, rot=0, sitter=True):
    """Gilt picture frame with an oil portrait of a hidden-handed gentleman."""
    def b():
        br = mat('gilt', 0.6, rough=0.35); t = 0.07
        for (cx, cz, ww, hh) in ((0, 0, w + 2 * t, t), (0, h + t, w + 2 * t, t), (-w / 2 - t / 2, t, t, h), (w / 2 + t / 2, t, t, h)):
            box(cx, -0.02, cz, ww, 0.05, hh, br, 0.02); box(cx, -0.05, cz + hh * 0.3 if ww > hh else cz, ww * (1 if ww > hh else 0.4), 0.02, hh * (0.4 if ww > hh else 1), br, 0.008)
        for sx in (-1, 1):
            for sz in (0, 1): lathe(sx * (w / 2 + t / 2), -0.05, t / 2 + sz * (h + t), [(0.055, 0), (0.045, 0.02), (0.02, 0.03), (0.004, 0.045)], br, 14, 'Y').rotation_euler = (pi / 2, 0, 0)
        box(0, 0, t, w, 0.02, h, mat('canvas', 0.10), 0)
        if sitter:
            me = bpy.data.meshes.new('sit'); me.from_pydata([(-w / 2, -.012, t), (w / 2, -.012, t), (w / 2, -.012, t + h), (-w / 2, -.012, t + h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); ar = w / h
            for l_, q in zip(uv.data, ((.5 - ar / 2, 0), (.5 + ar / 2, 0), (.5 + ar / 2, 1), (.5 - ar / 2, 1))): l_.uv = q
            m = bpy.data.materials.new('oil'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(ART + '/tex/anselmo.png'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(im.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], ou.inputs[0]); me.materials.append(m); link(bpy.data.objects.new('sit', me))
    return group(b, x, y, z, rot)

# ---------- Architecture ----------
def wall_wainscot(x0, x1, y, H=3.6, wall=None, wm=None, dado=1.05, step=0.72):
    """Back wall facing -Y with panelled dado, chair rail, wallpaper and cornice."""
    wm = wm or woodd(); wall = wall or mat('paper', 0.62, 'damask', 1.0, 0.18)
    box((x0 + x1) / 2, y + 0.1, 0, x1 - x0, 0.2, H, wall, 0)
    n = max(1, round((x1 - x0) / step)); w = (x1 - x0) / n
    for i in range(n): panel(x0 + w * (i + 0.5), y, 0.2, w - 0.06, dado - 0.28, wm)
    box((x0 + x1) / 2, y - 0.004, 0, x1 - x0, 0.012, dado, wm, 0)
    moulding(x0, x1, y, 0, SKIRT, wm); moulding(x0, x1, y - 0.01, dado - 0.06, RAIL, wm); moulding(x0, x1, y, H - 0.27, CORNICE, mat('plaster', 0.75))

def side_wall(x, y0, y1, H=3.6, wall=None, wm=None, dado=1.05):
    wm = wm or woodd(); wall = wall or mat('paper', 0.62, 'damask', 1.0, 0.18); s = 1 if x < 0 else -1
    box(x - s * 0.1, (y0 + y1) / 2, 0, 0.2, y1 - y0, H, wall, 0); box(x + s * 0.006, (y0 + y1) / 2, 0, 0.012, y1 - y0, dado, wm, 0)
    n = max(1, round((y1 - y0) / 0.72)); w = (y1 - y0) / n
    for i in range(n):
        g = group(lambda: panel(0, 0, 0.2, w - 0.06, dado - 0.28, wm), x, y0 + w * (i + 0.5), 0, s * pi / 2)
    moulding(y0, y1, x, 0, SKIRT, wm, 'Y'); moulding(y0, y1, x + s * 0.01, dado - 0.06, RAIL, wm, 'Y'); moulding(y0, y1, x, H - 0.27, CORNICE, mat('plaster', 0.75), 'Y')

def floor_planks(x0, x1, y0, y1, w=0.16, axis='Y'):
    r = random.Random(4); tones = [mat(f'plank{i}', t, 'woody' if axis == 'Y' else 'woodx', 0.8, 0.03) for i, t in enumerate((0.34, 0.42, 0.5))]
    a = x0 if axis == 'Y' else y0; b = x1 if axis == 'Y' else y1; c0, c1 = (y0, y1) if axis == 'Y' else (x0, x1)
    while a < b:
        c = c0 - r.random() * 1.5
        while c < c1:
            L = 1.4 + r.random() * 1.2; q0, q1 = max(c, c0), min(c + L, c1)
            if q1 > q0:
                if axis == 'Y': box(a + w / 2, (q0 + q1) / 2, -0.03, w - 0.006, q1 - q0 - 0.006, 0.03, r.choice(tones), 0.002)
                else: box((q0 + q1) / 2, a + w / 2, -0.03, q1 - q0 - 0.006, w - 0.006, 0.03, r.choice(tones), 0.002)
            c += L
        a += w
    box((x0 + x1) / 2, (y0 + y1) / 2, -0.06, x1 - x0, y1 - y0, 0.02, mat('black', 0.01), 0)

def floor_tiles(x0, x1, y0, y1, s=0.5, a=0.8, b=0.03):
    A, B = mat('tileA', a, 'stone', 0.5, a * 0.6), mat('tileB', b, rough=0.35); i = 0; x = x0
    while x < x1 - 0.01:
        j = 0; y = y0
        while y < y1 - 0.01:
            box(x + s / 2, y + s / 2, -0.03, s - 0.008, s - 0.008, 0.03, A if (i + j) % 2 else B, 0.003); y += s; j += 1
        x += s; i += 1
    box((x0 + x1) / 2, (y0 + y1) / 2, -0.06, x1 - x0, y1 - y0, 0.02, mat('black', 0.01), 0)

def arch_pts(w, h, pointed=False, n=14):
    """Outline of an arched opening, base centred at the origin."""
    if pointed:
        r = w * 0.95; pts = []; a0 = math.acos((r - w / 2) / r); top = r * math.sin(a0); base = h - top
        for i in range(n + 1): a = a0 * i / n; pts.append((w / 2 - r + r * math.cos(a), base + r * math.sin(a)))
        pts += [(-p[0], p[1]) for p in reversed(pts[:-1])]
    else:
        base = h - w / 2; pts = [(w / 2 * math.cos(pi * i / n), base + w / 2 * math.sin(pi * i / n)) for i in range(n + 1)]
    return [(w / 2, 0)] + pts + [(-w / 2, 0)]

def window(x, y, z, w=1.1, h=2.2, rot=0, pointed=False, arched=True, night=0.02, curtains=False):
    """Window niche on a wall facing -Y: surround, muntins, black panes, optional heavy curtains."""
    def b():
        wd = mat('winframe', 0.75); pts = arch_pts(w, h, pointed) if arched else [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)]
        prism(pts, 0.02, mat('pane', night, rough=0.08), (0, -0.012, 0), bevel=0)
        k = 1 + 0.16 / w; out = [(p[0] * k, p[1] * (1 + 0.08 / h) if p[1] > 0 else 0) for p in pts]
        for i in range(len(pts) - 1):
            a, c, d, e = pts[i], pts[i + 1], out[i + 1], out[i]
            v = [(a[0], -0.07, a[1]), (c[0], -0.07, c[1]), (d[0], -0.07, d[1]), (e[0], -0.07, e[1])] + [(q[0], 0, q[1]) for q in (a, c, d, e)]
            obj('sur', v, [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6)], wd)
        box(0, -0.03, 0, 0.05, 0.045, h - 0.02, wd)
        for i in range(1, 5): box(0, -0.028, h * i / 5.2, w, 0.03, 0.026, wd, 0.003)
        for sx in (-0.25, 0.25): box(sx * w, -0.028, 0, 0.02, 0.03, h * (0.9 if arched else 1) - 0.02, wd, 0.003)
        box(0, -0.09, -0.06, w + 0.3, 0.2, 0.06, wd, 0.015)
        if curtains:
            for sx in (-1, 1): curtain(sx * (w / 2 + 0.12), -0.16, -0.5 if z > 0.4 else 0, w * 0.5, h + 0.75, sx)
            tube([(-w / 2 - 0.45, -0.16, h + 0.3), (w / 2 + 0.45, -0.16, h + 0.3)], 0.022, brass())
            for sx in (-1, 1): lathe(sx * (w / 2 + 0.45), -0.16, h + 0.3, [(0.02, 0), (0.045, 0.03), (0.03, 0.07), (0.002, 0.1)], brass(), 12, 'X').scale[2] = sx
    return group(b, x, y, z, rot)

def curtain(x, y, z, w, h, side=1, m=None, folds=7, tie=0.42):
    """Draped curtain with a tie-back. side=1 means it hangs at the right of the window."""
    m = m or mat('drape', 0.16); nx, nz = folds * 10, 34; v, f = [], []
    for j in range(nz + 1):
        t = j / nz; hh = h * t; q = (t - tie) / (1 - tie) if t > tie else (tie - t) / tie
        ww = w * (0.35 + 0.65 * (abs(q) ** (0.8 if t > tie else 0.6)) * (1 if t > tie else 0.45))
        for i in range(nx + 1):
            u = i / nx; amp = 0.05 * (0.45 + 0.55 * ww / w); ph = u * folds * 2 * pi + math.sin(t * 5) * 0.25
            v.append((x - side * u * ww + side * 0.16, y + math.sin(ph) * amp + math.sin(ph * 0.5 + 1) * 0.02, z + hh))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = obj('curtain', v, f, m, smooth=True)
    tube([(x + side * 0.2, y - 0.05, z + h * tie + 0.05), (x + side * 0.03, y - 0.09, z + h * tie - 0.03), (x - side * 0.2 * w, y - 0.07, z + h * tie)], 0.018, brass()); return o

def door(x, y, z=0, rot=0, w=1.0, h=2.3, open_=0):
    def b():
        m = wood(); d = woodd()
        for sx in (-1, 1): box(sx * (w / 2 + 0.07), -0.03, 0, 0.14, 0.09, h + 0.02, d, 0.012)
        box(0, -0.03, h, w + 0.3, 0.09, 0.14, d, 0.012); box(0, -0.05, h + 0.14, w + 0.42, 0.15, 0.05, d, 0.014)
        def leaf():
            box(w / 2, 0, 0, w, 0.05, h, m, 0.004)
            for sx in (0.27, 0.73):
                for (zz, hh) in ((0.12, 0.75), (0.95, 0.5), (1.52, h - 1.62)): panel(sx * w, -0.025, zz, w * 0.4, hh, m, 0.008, 0.045)
            lathe(w - 0.07, -0.03, 1.02, [(0.025, 0), (0.012, 0.012), (0.012, 0.035), (0.03, 0.05), (0.032, 0.065), (0.015, 0.08)], brass(), 14, 'Y').rotation_euler = (pi / 2, 0, 0)
        g = group(leaf, -w / 2, 0, 0, -open_)
        if open_: box(0, 0.02, 0, w, 0.01, h, mat('black', 0.01), 0)
    return group(b, x, y, z, rot)

# ---------- Lights, camera, render ----------
def light(x, y, z, e=60, size=0.3, kind='POINT', rot=(0, 0, 0), spot=1.0):
    l = bpy.data.lights.new('l', kind); l.energy = e
    if kind == 'AREA': l.size = size
    elif kind == 'SPOT': l.spot_size = spot; l.spot_blend = 0.6; l.shadow_soft_size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    o = link(bpy.data.objects.new('l', l)); o.location = (x, y, z); o.rotation_euler = rot; return o
def aim(o, target): o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(loc, target, lens=28, ortho=None, shift=(0, 0)):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.shift_x, c.shift_y = shift; c.clip_end = 400
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    o = link(bpy.data.objects.new('cam', c)); o.location = loc; aim(o, target); bpy.context.scene.camera = o; return o
def world(k):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = k

def render(path, w, h, spp=16, transparent=False, bounces=2):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False
    c.max_bounces = bounces; c.diffuse_bounces = bounces; c.caustics_reflective = c.caustics_refractive = False; c.glossy_bounces = 1; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 20
    c.use_denoising = True; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'NONE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL';
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.film_transparent = transparent
    s.render.use_persistent_data = False; s.render.threads_mode = 'FIXED'; s.render.threads = THREADS; s.view_settings.view_transform = 'Standard'
    v = s.view_layers[0]; v.use_pass_z = v.use_pass_normal = v.use_pass_diffuse_color = v.use_pass_object_index = True
    for i, o in enumerate(o for o in bpy.data.objects if o.type in ('MESH', 'CURVE')): o.pass_index = i + 1
    f = s.render.image_settings
    if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'; f.exr_codec = 'ZIP'
    s.render.filepath = path; bpy.ops.render.render(write_still=True)
