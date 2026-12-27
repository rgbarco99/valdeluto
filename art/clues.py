"""clues.py - One small inked still life per piece of evidence, shown as prints in the notebook."""
from paths import *
import sys, time, os, cv2, numpy as np
import kit, inker, sets, cast
from props import *
C = {}
def clue(fn): C[fn.__name__] = fn; return fn
def paper(w, h, lines=8, tone=.92, rot=0, z=0, x=0, y=0, sign=False):
    def b():
        box(0, 0, 0, w, h, .004, mat(f'pp{tone}', tone), 0); q = random.Random(int(w * 100)); [tube([(-w * .4, h * .38 - i * h * .8 / lines, .006), (0, h * .38 - i * h * .8 / lines + .003, .006), (w * (.4 - q.random() * .25), h * .38 - i * h * .8 / lines, .006)], .0022, mat('cut', .05), 6) for i in range(lines)]
        if sign: tube([(w * .05, -h * .4, .007), (w * .12, -h * .34, .007), (w * .16, -h * .43, .007), (w * .24, -h * .35, .007), (w * .3, -h * .42, .007), (w * .4, -h * .38, .007)], .003, mat('cut', .05), 6)
    return group(b, x, y, z, rot)
def red(): return mat('red', rgb=(.62, .015, .02))
@clue
def carta(): paper(.5, .68, 9, rot=.12, sign=True); e = box(.22, -.3, .006, .42, .26, .008, mat('env', .7), .002, -.3)
@clue
def foto(): img('foto', .62, .5)
def img(n, w, h, rot=.08):
    p = ART + f'/png/cg_{n}.jpg'; box(0, 0, 0, w + .06, h + .1, .008, mat('pp', .92), .002, rot); me = bpy.data.meshes.new('i'); me.from_pydata([(-w / 2, -h / 2 + .02, .0095), (w / 2, -h / 2 + .02, .0095), (w / 2, h / 2 + .02, .0095), (-w / 2, h / 2 + .02, .0095)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(l, 'uv', q) for l, q in zip(uv.data, ((.27, .05), (.73, .05), (.73, .95), (.27, .95)))]; m = bpy.data.materials.new('im'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0]); me.materials.append(m); ob = link(bpy.data.objects.new('i', me)); ob.rotation_euler[2] = rot
@clue
def agua(): lathe(0, 0, 0, [(.16, 0), (.18, .5), (.17, .5), (.15, .02), (.001, .02)], mat('crystal', .75, rough=.1), 30); lathe(0, 0, .02, [(.148, 0), (.16, .3), (.001, .3)], mat('bwater', .02, rough=.05), 30); [tube([(.05 * math.sin(i), .05 * math.cos(i), .3), (.1, .02 * i, .42), (.24, .04 * i, .5), (.3, .03 * i, .36)], .008, mat('leaf', .16), 6) for i in range(3)]
@clue
def lazo():
    s = mat('shoe', .03, rough=.12); o = ellipsoid(0, 0, .1, .13, .36, .12, s, 36); [setattr(v, 'co', Vector((v.co.x, v.co.y, max(v.co.z, -.62)))) for v in o.data.vertices]; box(0, .0, 0, .25, .7, .035, mat('sole', .1), .02); ellipsoid(0, .2, .17, .105, .15, .1, mat('black', .01), 26); [tube([(-.07, -.02 + i * .06, .19 + i * .008), (.07, -.0 + i * .06, .19 + i * .008)], .009, linen()) for i in range(3)]; [tube([(0, .02, .225), (s_ * .1, -.02, .3), (s_ * .19, .02, .24), (s_ * .1, .05, .22), (0, .03, .23)], .013, linen()) for s_ in (-1, 1)]; [tube([(0, .02, .23), (s_ * .05, -.1, .21), (s_ * .11, -.17, .15)], .011, linen()) for s_ in (-1, 1)]; ellipsoid(0, .02, .235, .025, .022, .022, linen())
@clue
def montacargas(): sets.lift(0, .3)
@clue
def tonico(): sets.glass_(-.02, 0, 0)
@clue
def reloj():
    br = brass(); f = mat('dial', .92); k = mat('black', .01); o = lathe(0, 0, 0, [(.24, 0), (.26, .02), (.26, .05), (.235, .062), (.23, .05), (.001, .05)], br, 48); lathe(0, 0, .05, [(.225, 0), (.001, .003)], f, 40); [box(math.sin(i * pi / 6) * .19, math.cos(i * pi / 6) * .19, .054, .012, .036, .003, k, 0, -i * pi / 6) for i in range(12)]; box(-.045, .045, .058, .014, .13, .004, k, 0, .79); box(-.06, -.045, .06, .01, .16, .004, k, 0, 2.2); lathe(0, .29, .03, [(.02, -.02), (.028, 0), (.028, .02), (.02, .03)], br, 16); tube([(-.04, .3, .03), (-.05, .37, .03), (0, .4, .03), (.05, .37, .03), (.04, .3, .03)], .01, br); tube([(0, .4, .03), (.15, .46, .01), (.3, .36, .01), (.42, .42, .01)], .012, br); lathe(.05, -.06, .056, [(.13, 0), (.12, .01), (.001, .014)], mat('bwater', .02, rough=.05), 24).scale[1] = .7
@clue
def cubos(): bucket(-.16, 0); g = bucket(.2, .06); bucket(.02, -.28); [ellipsoid(.02 + math.cos(a) * .15, -.28 + math.sin(a) * .15, .02, .03, .02, .015, mat('leaf', .16)) for a in np.arange(0, 6, .9)]
@clue
def testamento(): paper(.52, .7, 11, rot=-.08, sign=True); lathe(-.13, -.24, .004, [(.05, 0), (.055, .012), (.045, .02), (.001, .02)], red(), 24); tube([(-.13, -.24, .01), (-.18, -.36, .006), (-.16, -.42, .006)], .012, red())
@clue
def anonimo():
    paper(.6, .42, 0, rot=.1); q = random.Random(2)
    for i in range(14): x, y = -.22 + (i % 7) * .073, .08 - (i // 7) * .14; box(x + .012, y, .005, .055 + q.random() * .012, .075 + q.random() * .02, .004, mat(f'cu{i % 3}', (.85, .12, .45)[i % 3]), .001, q.uniform(-.2, .3)); box(x + .012, y, .009, .014, .045, .002, mat('cut', .05) if i % 3 != 1 else linen(), 0, .1)
def knit(m, w, L, n, wild=0, y0=0):
    """Ribbed knitted strip; wild makes the hand-made herringbone irregular."""
    q = random.Random(3)
    for i in range(n):
        x = (i - (n - 1) / 2) * w / n; [tube([(x - w / n * .42, y0 + L / 2 - j * .034 + wild * q.uniform(-.004, .004), .02), (x, y0 + L / 2 - .024 - j * .034, .034), (x + w / n * .42, y0 + L / 2 - j * .034 + wild * q.uniform(-.004, .004), .02)][::1 if (not wild or i % 2) else -1], .0125 + wild * q.uniform(-.002, .002), m, 6) for j in range(int(L / .034))]
@clue
def bufanda(): knit(red(), .34, .8, 7); box(.12, -.3, .03, .14, .09, .006, mat('pp', .92), .002, .1); [tube([(.07, -.28 - i * .02, .038), (.16, -.275 - i * .02, .038)], .002, mat('cut', .05), 6) for i in range(3)]
@clue
def labor(): knit(red(), .34, .5, 7, 1, .02); [tube([(-.36, .28 + s * .012, .03), (.36, .34 - s * .1, .04)], .011, mat('needle', .8)) for s in (0, 1)]; ellipsoid(.36, -.26, .11, .13, .13, .12, red(), 28); [tube([(.36 + math.cos(a) * .13 * math.cos(b_), -.26 + math.sin(a) * .13, .11 + math.cos(a) * .12 * math.sin(b_)) for a in np.linspace(0, 6.283, 26)], .008, red(), 6) for b_ in np.linspace(0, 3, 8)]
@clue
def correa(): sets.camera_(0, .12, 0, .2, 1.5)
@clue
def nana(): paper(.72, .5, 0, rot=-.06); [tube([(-.3, .14 - j * .2 - i * .022, .006), (.3, .14 - j * .2 - i * .022, .006)], .0014, mat('cut', .05), 6) for j in range(2) for i in range(5)]; N = [1, 2, 3, 2, 1, 0, 1, 2, 1, 0, -1, 0, 1]; [(ellipsoid(-.27 + (i % 7) * .088, .052 - (i // 7) * .2 + n * .011 + .02, .009, .014, .010, .004, mat('cut', .05), 14), tube([(-.258 + (i % 7) * .088, .072 - (i // 7) * .2 + n * .011, .008), (-.258 + (i % 7) * .088, .14 - (i // 7) * .2 + n * .011, .008)], .002, mat('cut', .05), 6)) for i, n in enumerate(N)]
@clue
def nueve(): sets.monument(0, .2)
@clue
def cadena():
    k = mat('rust', .3, rough=.4)
    for r in range(2):
        for i in range(11): x = -.55 + i * .11; o = tube([(math.cos(a) * .078, math.sin(a) * .042, 0) for a in np.linspace(0, 6.283, 20)], .016, k); o.location = (x, .12 - .24 * r + .22 * (r * 2 - 1) * x, .06); o.rotation_euler = (pi / 2 if i % 2 else .1, 0, .22 * (r * 2 - 1))
    box(0, -.12, .05, .24, .2, .09, mat('safe', .07, rough=.4), .02); tube([(-.075, -.03, .1), (-.075, .09, .1), (0, .14, .1), (.075, .09, .1), (.075, -.03, .1)], .02, mat('silver', .7, rough=.2)); lathe(0, -.13, .14, [(.03, 0), (.034, .006), (.001, .006)], brass(), 20)
@clue
def cuerpos(): skull(-.14, .02, .1, 1.7, rot=.3); skull(.24, .1, .06, 1.1, rot=-.35)
@clue
def anillo(): m = mat('gold2', .7, rough=.15); o = lathe(0, 0, .19, [(.16, -.04), (.185, -.03), (.185, .03), (.16, .04), (.155, 0), (.16, -.04)], m, 56); o.rotation_euler = (1.25, .2, .3); box(0, -.03, .36, .13, .12, .04, m, .02); box(0, -.035, .4, .09, .08, .01, mat('onyx', .02, rough=.1), .008)
@clue
def capataz(): box(0, 0, 0, .86, .62, .01, mat('pp', .92), .002); g = group(lambda: sets.crew(0, 0, 0), 0, -.2, .012, 0, 1.0); g.rotation_euler[0] = -pi / 2; box(0, -.27, .012, .5, .012, .002, mat('cut', .05), 0)
@clue
def recibo(): paper(.66, .36, 5, rot=.06, sign=True); box(.22, .1, .006, .16, .07, .003, mat('stamp', .3), .002, .1)
@clue
def cloral(): lathe(0, 0, 0, [(.13, 0), (.14, .02), (.14, .34), (.1, .41), (.05, .44), (.05, .5), (.065, .51), (.065, .53), (.045, .53)], mat('bottle', .04, rough=.12), 34); lathe(0, 0, .52, [(.045, 0), (.05, .05), (.04, .07), (.001, .07)], mat('cork', .5), 20); box(0, -.135, .1, .17, .012, .17, mat('pp', .92), .003); [box(0, -.143, .13 + i * .035, .12 - i * .01, .002, .008, mat('cut', .05), 0) for i in range(4)]
@clue
def parte(): [box(s * .24, 0, 0, .46, .62, .05, mat('pp', .92), .015) for s in (-1, 1)]; [tube([(s * .24 - .18, .24 - i * .052, .054), (s * .24 + (.18 if (i * 7 + s) % 4 else .02), .24 - i * .052, .054)], .0024, mat('cut', .05), 6) for s in (-1, 1) for i in range(10)]; tube([(.06, -.02, .056), (.24, -.026, .056), (.44, -.02, .056)], .006, red())
@clue
def cinta():
    k = mat('rec', .1, rough=.3); box(0, 0, 0, .8, .56, .14, k, .03); [(lathe(s * .19, .07, .14, [(.15, 0), (.15, .012), (.03, .014), (.03, .024), (.001, .024)], mat('reel', .75, rough=.3), 36), lathe(s * .19, .07, .154, [(.1, 0), (.1, .004), (.04, .004)], mat('black', .01), 30), [box(s * .19 + math.cos(a) * .07, .07 + math.sin(a) * .07, .155, .06, .016, .004, linen(), 0, a) for a in (0.3, 2.4, 4.5)]) for s in (-1, 1)]; [box(-.24 + i * .1, -.2, .14, .07, .05, .025, linen() if i else red(), .008) for i in range(5)]; tube([(-.1, -.05, .16), (0, -.1, .16), (.1, -.05, .16)], .004, mat('black', .01))
@clue
def nudo(): sets.bundle(0, 0, 0, 1.5)
@clue
def panuelo():
    from mathutils import noise
    n = 170; V = []; F = []; f = lambda x, y: .05 + .24 * abs(noise.noise((x * 3.6, y * 2.4, 3.))) + .05 * abs(noise.noise((x * 9, y * 7, 1.)))
    for j in range(n + 1):
        for i in range(n + 1): x, y = (i / n - .5) * .86, (j / n - .5) * .86; k = 1 - .12 * abs(noise.noise((x * 4, y * 4, 9.))); V.append((x * k + .03 * noise.noise((y * 6, 1, 1)), y * k + .03 * noise.noise((x * 6, 5, 1)), f(x, y)))
    A, B = [], []
    for j in range(n):
        for i in range(n):
            x, y = (i / n - .5) * .86 - .05, (j / n - .5) * .86 + .02; r = math.hypot(x, y) + .10 * noise.noise((x * 7, y * 7, 4.)) + .025 * noise.noise((x * 26, y * 26, 2.)); q = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]; (B if r < .2 or math.hypot(x - .27, y + .2) < .05 else A).append(q)
    a = obj('cloth', V, A, mat('hanky', .74), True); b = obj('stain', V, B, mat('coffee', .09), True); [o.rotation_euler.__setitem__(2, .35) for o in (a, b)]
    tube([(.4 * math.cos(t) * .94 + 0, .4 * math.sin(t) * .94, .02) for t in (0, .01)], .0005, mat('hanky', .93), 4)
def make(n, px=300):
    reset(); C[n](); O = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE')]; bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in O for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; s = max(hi.x - lo.x, (hi.y - lo.y) * .85 + (hi.z - lo.z) * .4, (hi.z - lo.z)) * 1.18; ground(c.x - 6, c.x + 6, c.y - 6, c.y + 6, mat('tablew', .5, 'woodx', .6), 0, 2, None, lo.z - .002); d = Vector((.12, -.75 if hi.z - lo.z < .9 else -1.6, 1.0 if hi.z - lo.z < .9 else .35)).normalized(); camera(c + d * 9, c, 50, ortho=s); aim(light(*(c + Vector((-1.6, -1.2, 2.2)) * s), 60 * s * s, .25 * s, 'AREA'), c); world(.25); e = f'exr/k_{n}.exr'; render(e, px * 2, px * 2, 8, False, 1); I = inker.ink(inker.load(e), dict(gain=1.1, hatch=7, dots=5.6, line=1.3, lift=.8))[0]; return cv2.resize(I, (px, px), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    kit.THREADS = 1; os.makedirs(ASSETS + 'clue', exist_ok=True)
    for n in (list(C) if len(sys.argv) < 2 else sys.argv[1].split(',')):
        try: im = make(n); cv2.imwrite(ASSETS + f'clue/{n}.webp', im[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 82]); print('OK', n, flush=True)
        except Exception as ex: import traceback; print('FAIL', n, repr(ex), flush=True); traceback.print_exc()
