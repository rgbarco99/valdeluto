"""zoom.py - The close-up of every object that can be examined, shot inside its own set."""
from paths import *
import sys, os, time, cv2, numpy as np
import kit, sets, props, clues, inker, cast
from human import *
from sets import *
Z = {}
FONT = None
def text(s, x, y, z, size=.05, m=None, rot=(pi / 2, 0, 0), align='CENTER', wide=1.0, font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', deep=.002):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.extrude = deep; cu.space_line = .95
    if os.path.exists(font): cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('text', cu); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = rot; o.scale = (wide, 1, 1); cu.materials.append(m or mat('cut', .03)); return o
def hit(cam, tgt):
    bpy.context.view_layer.update(); d = (Vector(tgt) - Vector(cam)).normalized(); r = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(cam), d); return r[1] if r[0] else Vector(tgt)
def zoom(set_, tgt, cam, lens=45, light_=None, skip=(), ink=None, **k):
    def deco(fn): Z[fn.__name__] = dict(fn=fn, set=set_, tgt=tgt, cam=cam, lens=lens, light=light_, skip=skip, ink=ink or {}, **k); return fn
    return deco
def sheet_(x, y, z, w, h, rot=0, tone=.92): return box(x, y, z, w, h, .003, mat(f'pp{tone}', tone), 0, rot)
def lines(x, y, z, w, h, n, rot=0):
    q = random.Random(n); ca, sa = math.cos(rot), math.sin(rot)
    for i in range(n): u = h * (.5 - (i + .5) / n); L = w * (.5 - q.random() * .18); a = (x - w / 2 * ca - u * sa, y - w / 2 * sa + u * ca); b = (x + (L - w * 0) * ca - u * sa, y + L * sa + u * ca); tube([(*a, z), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .001, z), (*b, z)], .0014, mat('cut', .03), 5)

@zoom('hall', (.75, 6.6, 1.93), (.36, 4.95, 1.72), 44)
def reloj(): pass
@zoom('hall', (2.42, 6.66, .92), (2.05, 5.78, 1.32), 48)
def telefono(): pass
@zoom('hall', (3.15, 6.97, 1.64), (2.98, 6.1, 1.60), 50)
def placa():
    box(3.15, 6.955, 1.45, .62, .02, .42, brass(), .01); m = mat('cut', .03)
    for i, (s, z, k) in enumerate((('PRESA DE VALDELUTO', 1.79, .036), ('2 · XI · 1949', 1.73, .045), ('Evacuada felizmente', 1.665, .034), ('toda la población', 1.62, .034), ('SIN VÍCTIMAS', 1.52, .062))): text(s, 3.15, 6.942, z, k, m)
    [lathe(3.15 + a * .28, 6.944, 1.66 + b_ * .18, [(.012, 0), (.001, .006)], mat('cut', .03), 10, 'Y') for a in (-1, 1) for b_ in (-1, 1)]
@zoom('hall', (2.1, 6.97, 2.10), (1.92, 5.55, 1.85), 42)
def cuadro(): pass
@zoom('comedor', (-.30, 2.35, .82), (-.02, 1.05, 1.50), 40)
def mesa():
    for s, y, t in ((-1, 2.05, 'M'), (1, 2.05, 'B'), (-1, 3.0, 'F'), (1, 3.0, 'J')): x = s * .47; box(x + .02, y - .02, .80, .15, .11, .012, linen(), .004, .12 * s); text(t, x + .02, y - .045, .8135, .075, mat('red', rgb=(.62, .015, .02)), (0, 0, .12 * s))
@zoom('salon', (-2.75, 2.75, .85), (-1.95, 1.45, 1.75), 38)
def piano_(): pass
@zoom('salon', (1.0, 6.55, .38), (.55, 4.95, .95), 44)
def chimenea():
    for i in range(4): o = box(.8 + i * .13, 6.33 - (i % 2) * .05, .075 + i * .004, .17, .12, .003, mat('pp', .92), 0, .5 * i); o.rotation_euler[0] = .2 * (i % 3)
    lines(.95, 6.30, .092, .1, .06, 4, .4)
@zoom('salon', (1.02, 5.86, .02), (.90, 5.28, .74), 40)
def brasa():
    q = random.Random(8); ash = mat('ash', .20); [ellipsoid(1.02 + q.uniform(-.34, .34), 5.98 + q.uniform(-.06, .14), .004, .025 + q.random() * .05, .02 + q.random() * .035, .005 + q.random() * .010, ash, 12) for _ in range(34)]
    r = .13; sheet_(1.02, 5.86, .020, .36, .17, r); text('...si uno habla, caemos los cuatro.\nTú el primero, que fuiste\nel del candado.', 1.018, 5.893, .0245, .0225, None, (0, 0, r), font=SANS)
    [box(1.02 + math.cos(r) * (i - 9) * .0200 - math.sin(r) * .086, 5.86 + math.sin(r) * (i - 9) * .0200 + math.cos(r) * .086, .0205, .021, .012 + .018 * (i * 5 % 4) / 3, .005, mat('char', .02), 0, r) for i in range(19)]
    [box(1.02 + math.cos(r) * .181 - math.sin(r) * (i - 3) * .021, 5.86 + math.sin(r) * .181 + math.cos(r) * (i - 3) * .021, .0205, .010 + .014 * (i * 3 % 4) / 3, .022, .005, mat('char', .02), 0, r) for i in range(8)]
@zoom('cocina', (.95, 3.05, 1.0), (.55, 1.95, 1.55), 46)
def hatillo(): pass
@zoom('cocina', (-2.9, 5.95, 1.06), (-2.45, 4.85, 1.78), 44)
def caldo(): [ellipsoid(-2.95 + .04 * math.sin(i * 1.9), 6.02, 1.16 + i * .07, .035 + i * .006, .02, .03, mat('steam', .8), 14) for i in range(0)]
@zoom('cocina', (1.82, 6.45, 1.74), (1.55, 5.45, 1.68), 50)
def calendario():
    x, z = 2.02, 1.66; k = mat('steel', .6, rough=.25); tube([(x, 6.46, z + .14), (x, 6.40, z + .15)], .006, iron()); lathe(x, 6.41, z + .10, [(.03, 0), (.036, .006), (.03, .012), (.022, .006), (.03, 0)], k, 24, 'Y'); box(x, 6.405, z - .08, .014, .01, .16, k, .003); [box(x + .022, 6.405, z - .08 + i * .03, .032, .01, .014, k, .002) for i in range(2)]; text('NOV', 1.75, 6.44, 1.93, .06, mat('pp', .92))
@zoom('cocina', (4.25, 6.35, 1.18), (3.55, 4.75, 1.5), 36)
def lift_cocina(): pass
@zoom('servicio', (-1.62, 3.12, .12), (-1.22, 2.28, .92), 46)
def costurero():
    g = group(lambda: clues.knit(clues.red(), .16, .34, 6, 1), -1.45, 2.92, .03, .5); r = random.Random(1); [tube([(-1.66 + i * .05, 3.30, .20 + i * .01), (-1.40 + i * .03, 3.02 - i * .02, .075)], .006, mat('steel', .6, rough=.25)) for i in range(2)]; ellipsoid(-1.72, 3.18, .19, .065, .065, .06, clues.red(), 24)
@zoom('servicio', (2.2, 2.62, .2), (1.85, 1.65, 1.05), 46)
def maleta():
    sheet_(2.12, 2.66, .205, .22, .30, .25); text('TEATRO', 2.115, 2.745, .2085, .042, None, (0, 0, .25)); text('«La hija\npródiga»', 2.135, 2.685, .2085, .034, None, (0, 0, .25)); lines(2.16, 2.60, .2095, .15, .06, 3, .25); [box(2.40 + .02 * i, 2.62, .205 + i * .028, .17, .24, .026, mat(f'nv{i}', (.55, .15, .8)[i]), .003, -.2 + .15 * i) for i in range(3)]; lathe(1.98, 2.50, .215, [(.011, 0), (.011, .05), (.008, .05), (.008, .065), (.001, .07)], mat('steel', .6, rough=.25), 14, 'X')
@zoom('capilla', (-3.55, 6.25, 1.42), (-2.45, 5.55, 1.55), 42)
def confesionario(): text('LA OÍMOS', -3.47, 6.16, 1.36, .10, emit('scratch', 2.2), (pi / 2, .06, pi / 2), font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', deep=.001)
@zoom('capilla', (2.2, 7.0, 1.10), (2.12, 6.28, 1.68), 50)
def libromuertos():
    g = group(lambda: (box(0, 0, 0, .55, .4, .02, mat('pp', .92), .004), text('1 de noviembre de 1949', .125, .125, .022, .017, None, (0, 0, 0)), text('desaparecidos', .125, .092, .022, .024, None, (0, 0, 0)), box(.125, .099, .021, .19, .004, .003, mat('cut', .03), 0), text('que Dios perdone a\nlos que cenábamos', .125, .062, .022, .022, mat('red', rgb=(.62, .015, .02)), (0, 0, 0)), text('Mateo Ocaña, 6 años\nBlanca Ocaña, 6 años', .125, -.02, .022, .018, None, (0, 0, 0)), text('Justa · Fermín\nHilario · Engracia\nSocorro · Damián\nRosa', -.13, .09, .022, .026, None, (0, 0, 0)), box(0, 0, .02, .006, .4, .004, mat('cut', .03), 0)), 2.2, 7.085, 1.12); g.rotation_euler[0] = .4
def seated_light(): [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == 'LIGHT']; light(-.55, 2.1, 1.75, 30, .08); light(1.6, 5.4, 2.4, 12, .1)
@zoom('_wall', (-1.60, 5.00, .52), (-1.52, 4.30, 1.08), 46, lum=3)
def misal():
    pew(-1.6, 5.1, 0, 0, 2.4); z = hit((-1.6, 4.6, 1.2), (-1.6, 5.0, .3)).z + .004
    group(lambda: (box(0, 0, 0, .46, .31, .03, mat('leather', .06), .008), [box(sx * .108, 0, .03, .205, .28, .022, mat('pp', .92), .006) for sx in (-1, 1)], [box(sx * .108, .075 - i * .019, .0525, .15 if i % 5 else .10, .0045, .001, mat('ph', .25), 0) for sx in (-1, 1) for i in range(10)], text('OFFICIUM\nDEFUNCTORUM', -.108, .108, .0535, .017, RD(), (0, 0, 0)), tube([(.004, .14, .056), (.006, 0, .056), (.0, -.155, .046), (.03, -.22, .004)], .006, RD(), 6)), -1.6, 4.99, z, -.10)
@zoom('biblioteca', (.13, 3.72, 1.16), (-.06, 2.95, 1.20), 62, after=seated_light)
def cuerpo_boca():
    cam = (-.06, 2.95, 1.20); k = mat('wet', .008, rough=.05)
    for x, z0, z1, w in ((.150, 1.085, .93, .0055), (.172, 1.085, 1.0, .004)): tube([hit(cam, (x + .004 * math.sin(i), 3.75, z)) + Vector((0, -.004, 0)) for i, z in enumerate(np.linspace(z0, z1, 9))], w, k, 8)
@zoom('biblioteca', (.06, 3.40, .66), (-.28, 2.62, 1.12), 50, after=seated_light)
def cuerpo_manos(): pass
@zoom('biblioteca', (.10, 3.28, .10), (-.22, 2.52, .52), 52, after=seated_light)
def cuerpo_pies():
    S = [o for o in bpy.data.objects if o.name.startswith('shoe') and o.type == 'MESH']; bpy.context.view_layer.update()
    P = np.array([o.matrix_world @ v.co for o in S for v in o.data.vertices]); mid = np.median(P[:, 0]); C = [P[P[:, 0] < mid].mean(0), P[P[:, 0] >= mid].mean(0)]; [bpy.data.objects.remove(o, do_unlink=True) for o in S]
    for i, c in enumerate(C): g = group(clues.lazo, c[0], c[1] - .02, .012, pi - .25 + (.16 if i else -.12) + pi, .40)
    c = Vector(C[1]); Z['cuerpo_pies'].update(tgt=(c.x, c.y, .07), cam=(c.x - .16, c.y - .52, .50))
@zoom('biblioteca', (-.68, 3.72, .72), (-1.02, 3.02, 1.00), 58)
def vaso(): pass
@zoom('biblioteca', (-4.4, 2.32, .80), (-4.22, 1.45, 1.50), 46)
def album(): box(-4.24, 2.3, .7905, .31, .4, .002, mat('pp2', .7), 0); text('Capataces y cuadrilla,\nseptiembre de 1949', -4.24, 2.14, .794, .02, None, (0, 0, 0)); [box(-4.40 + .006 * (i % 2), 2.12 + i * .04, .7935, .012, .03, .002, mat('pp', .92), 0) for i in range(10)]
@zoom('biblioteca', (3.0, 7.2, 1.45), (2.45, 5.75, 1.6), 40)
def estanteria(): pass
@zoom('biblioteca', (3.0, 7.0, 1.2), (2.40, 5.5, 1.45), 38)
def hueco(): sets.lift(3.0, 7.12); [tube([(3.0 + q, 6.98, .6), (3.0 + q, 6.98, 1.9)], .014, mat('rope', .6)) for q in (-.2, .2)]
@zoom('consulta', (.78, 4.06, .92), (.42, 3.22, 1.36), 50)
def maletin():
    lathe(1.05, 3.98, .79, [(.036, 0), (.04, .01), (.038, .10), (.016, .125), (.016, .145), (.021, .147), (.021, .165), (.001, .166)], mat('bottle', .04, rough=.12), 22); g = box(1.05, 3.94, .815, .06, .003, .055, mat('pp', .92), 0); text('CLORAL', 1.05, 3.937, .838, .015); text('B. L.', .75, 3.945, 1.055, .03, brass())
@zoom('consulta', (-.28, 3.70, .60), (-.34, 2.98, 1.42), 50, skip=('chair',))
def cajon():
    w = woodd(); box(-.28, 3.66, .52, .40, .34, .012, w, .002); [box(-.28 + s * .195, 3.66, .52, .012, .34, .14, w, .002) for s in (-1, 1)]; box(-.28, 3.49, .51, .42, .02, .19, wood(), .006); sheet_(-.27, 3.67, .60, .28, .22, .1); text('He recibido\n3.000 pesetas\npor la representación', -.27, 3.72, .604, .018, None, (0, 0, .1)); text('C. Montes, actriz', -.255, 3.585, .604, .021, mat('red', rgb=(.62, .015, .02)), (0, 0, .1))
@zoom('cuarto_vera', (1.98, 4.05, .70), (1.45, 3.10, 1.28), 50)
def camara(): pass
@zoom('cuarto_vera', (-.2, 5.62, 1.18), (-.55, 4.45, 1.38), 42, skip=('chair',))
def tocador(): pass
def reflect(rgb):
    # Vera in the mirror: her own portrait, flipped and clipped to the arch of the glass
    from bpy_extras.object_utils import world_to_camera_view as w2c
    H, W = rgb.shape[:2]; sc = bpy.context.scene; pr = lambda x, z: (lambda c: (c.x * W, (1 - c.y) * H))(w2c(sc, sc.camera, Vector((x, 5.79, z)))); P = np.array([pr(-.2 + a, .79 + b_) for a, b_ in arch_pts(.60, .90)], np.int32); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P], 255, cv2.LINE_AA)
    f = cv2.imread(ASSETS + 'face/vera_triste.webp', cv2.IMREAD_UNCHANGED)[:, ::-1]; x0, y0 = P.min(0); x1, y1 = P.max(0); k = (x1 - x0) * 1.28 / f.shape[1]; f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); ox, oy = int((x0 + x1) / 2 - f.shape[1] / 2), int(y0 + (y1 - y0) * .10); bg = rgb.astype(float) * .0 + np.array([150, 145, 135.]); ys, xs = max(0, oy), max(0, ox); ye, xe = min(H, oy + f.shape[0]), min(W, ox + f.shape[1]); g = f[ys - oy:ye - oy, xs - ox:xe - ox]; a = g[..., 3:] / 255.; bg[ys:ye, xs:xe] = bg[ys:ye, xs:xe] * (1 - a) + g[..., 2::-1] * a
    yy, xx = np.mgrid[0:H, 0:W]; sh = (((xx + yy * .8) % 420) < 26) | ((((xx + yy * .8) + 60) % 420) < 9); bg = np.where(sh[..., None], bg * .55 + 236 * .45, bg); m = m[..., None] / 255.; return (rgb * (1 - m) + bg * m).astype(np.uint8)
Z['tocador']['post'] = reflect
def cross(rgb):
    H, W = rgb.shape[:2]; f = lambda x, y: (int(x * W), int(y * H)); R_ = (200, 23, 30); [cv2.line(rgb, f(.317 + a, .530 + b), f(.317 - a, .530 - b), R_, max(3, int(W / 240)), cv2.LINE_AA) for a, b in ((.021, .034), (-.021, .034))]
    m = np.zeros((H, W), np.uint8); cv2.putText(m, 'Ya esta', f(.285, .932), cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, W / 760, 255, max(2, int(W / 420)), cv2.LINE_AA); cv2.line(m, f(.3965, .899), f(.4015, .883), 255, max(2, int(W / 420)), cv2.LINE_AA); m = m[..., None] / 255.; return (rgb * (1 - m) + np.array(R_) * m).astype(np.uint8)
Z['calendario']['post'] = cross
@zoom('cuarto_irene', (1.2, 5.55, .92), (.92, 4.62, 1.46), 46, skip=('chair',))
def pagina():
    sheet_(1.16, 5.52, .772, .34, .26, .15, .7); box(1.165, 5.545, .775, .27, .14, .002, mat('phb', .7), 0, .15)
    for i in range(7): x = 1.06 + i * .035; y = 5.525 + i * .0053; box(x, y, .777, .022, .06, .002, mat('ph2', .12 if i % 3 else .3), 0, .15); lathe(x - .005, y + .040, .777, [(.009, 0), (.001, .002)], mat('ph', .55), 10)
    text('De izda. a dcha.: el ingeniero Quiroga,\nel capataz Roca y su cuadrilla', 1.180, 5.462, .7765, .0125, None, (0, 0, .15)); text('¿cuál de los dos?', 1.19, 5.418, .7765, .022, mat('red2', .04), (0, 0, .15), font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf')
@zoom('despacho', (.58, 3.80, .60), (.52, 3.05, 1.44), 50, skip=('chair',))
def testamento():
    w = woodd(); box(.58, 3.76, .52, .40, .34, .012, w, .002); [box(.58 + s * .195, 3.76, .52, .012, .34, .14, w, .002) for s in (-1, 1)]; box(.58, 3.59, .51, .42, .02, .19, wood(), .006); sheet_(.59, 3.77, .60, .25, .28, -.08); text('TESTAMENTO', .59, 3.86, .604, .028, None, (0, 0, -.08)); lines(.585, 3.80, .604, .2, .05, 3, -.08); text('a la novena,\nsi vive, que vive', .585, 3.735, .604, .021, mat('red', rgb=(.62, .015, .02)), (0, 0, -.08))
@zoom('despacho', (-.02, 4.08, .80), (-.10, 3.30, 1.45), 50, skip=('chair',))
def anonimo():
    q = random.Random(4)
    for k_, (x, y, r) in enumerate(((-.17, 4.17, .18), (.17, 4.18, -.15), (.0, 4.02, .04))):
        sheet_(x, y, .794 + k_ * .004, .29, .19, r)
        for i, ch in enumerate('FALTA'): u = -.10 + i * .048; box(x + u * math.cos(r) - .03 * math.sin(r), y + u * math.sin(r) + .035, .798 + k_ * .004, .042, .052, .002, mat(f'cu{(i + k_) % 3}', (.85, .06, .45)[(i + k_) % 3]), 0, r + q.uniform(-.2, .2)); text(ch, x + u * math.cos(r) - .03 * math.sin(r), y + u * math.sin(r) + .02, .8005 + k_ * .004, .042, mat('pp', .92) if (i + k_) % 3 == 1 else None, (0, 0, r))
        for i, ch in enumerate('UNA NIÑA'):
            u = -.115 + i * .033
            if ch != ' ': text(ch, x + u * math.cos(r) + .04 * math.sin(r), y + u * math.sin(r) - .055, .798 + k_ * .004, .034 + .008 * (i % 2), mat('red', rgb=(.62, .015, .02)) if i in (4, 5, 6, 7) else None, (0, 0, r + q.uniform(-.1, .1)))
@zoom('despacho', (-2.72, 2.52, .79), (-2.38, 1.72, 1.40), 46)
def maqueta():
    x, y = -2.62, 2.42; box(x, y, .72, .16, .11, .03, mat('velv', .04), .01); k = mat('steel', .6, rough=.25); lathe(x - .045, y, .752, [(.022, 0), (.028, .006), (.022, .010), (.015, .005), (.022, 0)], k, 22); box(x + .02, y, .754, .10, .010, .008, k, .002); [box(x + .05 + i * .016, y - .014, .754, .008, .024, .008, k, .001) for i in range(2)]
@zoom('despacho', (3.45, 5.5, .66), (3.05, 4.25, .98), 44)
def caja(): [text(s, 3.40 + i * .1, 5.455, .80, .03, mat('pp', .92)) for i, s in enumerate(('DÍA', 'MES', 'HORA'))]
@zoom('banos', (3.45, 5.05, .56), (2.50, 3.75, 1.45), 42)
def banera(): pass
@zoom('banos', (2.4, 5.15, .20), (1.85, 4.10, .98), 46)
def cubos(): q = random.Random(2); [ellipsoid(2.4 + q.uniform(-.35, .35), 4.95 + q.uniform(-.25, .3), .005, .02 + q.random() * .03, .012 + q.random() * .02, .006, mat('leaf', .10), 12) for _ in range(26)]
@zoom('banos', (1.9, 8.85, 1.2), (1.35, 7.25, 1.5), 38)
def lift_banos(): pass
@zoom('banos', (-4.62, 6.86, .02), (-4.40, 6.02, .86), 40)
def caldera():
    q = random.Random(3); ash = mat('ash', .20); [ellipsoid(-4.62 + q.uniform(-.34, .34), 6.92 + q.uniform(-.14, .18), .004, .03 + q.random() * .06, .02 + q.random() * .04, .006 + q.random() * .012, ash, 12) for _ in range(46)]
    ln = linen(); o = box(-4.40, 6.94, .016, .22, .15, .016, ln, .007, .5); [box(-4.40 + math.cos(.5) * (i - 5) * .021 - math.sin(.5) * .078, 6.94 + math.sin(.5) * (i - 5) * .021 + math.cos(.5) * .078, .015, .022, .014 + .016 * (i * 7 % 3), .020, mat('char', .02), 0, .5) for i in range(11)]; lathe(-4.355, 6.90, .034, [(.013, 0), (.014, .004), (.001, .006)], mat('nacar', .95), 16)
    sheet_(-4.76, 6.80, .018, .30, .115, -.16); text('...por eso esta noche voy a\ndecir quién hizo la llamada.', -4.757, 6.808, .0225, .0205, None, (0, 0, -.16), font=SANS); [box(-4.76 + math.cos(-.16) * (i - 7) * .0205 - math.sin(-.16) * .058, 6.80 + math.sin(-.16) * (i - 7) * .0205 + math.cos(-.16) * .058, .0185, .021, .010 + .014 * (i * 5 % 4) / 3, .005, mat('char', .02), 0, -.16) for i in range(15)]
@zoom('jardin', (5.0, 8.25, 1.12), (4.62, 6.35, 1.22), 33)
def lapida():
    [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('box') and False]; prism(arch_pts(1.28, 1.6), .03, mat('gstone2', .72, 'stone', .3, .2), (5.0, 8.185, .28), bevel=.004)
    for i, s in enumerate(('JUSTA MEDINA', 'FERMÍN ARRIETA', 'HILARIO PARDO', 'ENGRACIA LUJÁN', 'SOCORRO LUJÁN', 'DAMIÁN REY', 'ROSA CID', 'MATEO OCAÑA', 'BLANCA OCAÑA')): text(s, 5.0 + (i * 7 % 3 - 1) * .015, hit((5.0, 6.5, 1.1), (5.0, 8.2, 1.1)).y - .0012, 1.60 - i * .125, .092 if i < 7 else .10, mat('cut', .02), (pi / 2, (i * 5 % 3 - 1) * .02, 0), deep=0)
    q = random.Random(5); pts = [((5.0 + X, 8.14, .28 + Zz), (0, -1, .1)) for X, Zz in [(q.uniform(-.8, .8), q.uniform(.0, 1.75)) for _ in range(900)] if abs(X) > .56]; foliage('ivy2', pts, mat('ivy', .1), .11, .035, 7)
@zoom('jardin', (-6.2, 8.4, .5), (-5.3, 6.4, 1.3), 38)
def tumbas(): pass
@zoom('embarcadero', (3.9, 4.0, 1.30), (3.25, 2.1, 1.50), 40)
def traje(): pass
@zoom('embarcadero', (-3.5, 20, .4), (.3, 6.2, 1.7), 34)
def lago(): pass
@zoom('presa', (1.05, 5.02, 1.08), (.05, 3.35, 1.72), 40)
def compuerta(): box(1.2, 4.93, .62, .16, .05, .18, brass(), .02); tube([(1.13, 4.95, .80), (1.13, 4.95, .90), (1.27, 4.95, .90), (1.27, 4.95, .80)], .012, iron())
@zoom('presa', (4.8, 6.0, 1.34), (4.62, 4.90, 1.38), 50, lum=2.6)
def capataz():
    x, y = 4.8, 5.985; box(x, y, 1.12, .66, .006, .46, mat('phb', .72), 0); q = random.Random(3)
    for i in range(8): X = x - .28 + i * .08; big = i in (3, 4); h = .20 + (.05 if big else 0) + q.uniform(-.01, .01); m_ = mat('ph2', .10 if i % 3 else .28); box(X, y - .006, 1.17, .058, .004, h * .72, m_, .004); ellipsoid(X, y - .008, 1.17 + h * .72 + .028, .021, .005, .027, mat('ph', .6), 14); ellipsoid(X, y - .010, 1.17 + h * .72 + .046, .023, .005, .013, mat('phh', .05), 12)
    ellipsoid(x + .04, y - .013, 1.17 + .18 + .018, .013, .003, .004, mat('phh', .03), 10); text('El ingeniero, el capataz y su cuadrilla', x, y - .009, 1.140, .022, None); text('Cuadrilla de la presa, 1949', x, y - .009, 1.545, .026)
@zoom('presa', (6.2, 5.53, .86), (6.06, 5.02, 1.46), 52, lum=7)
def parte():
    g = group(lambda: (box(0, 0, 0, .46, .32, .02, mat('pp', .92), .004), box(0, 0, .02, .005, .32, .003, mat('cut', .03), 0), text('1-XI-1949', .115, .10, .022, .030, None, (0, 0, 0)), text('23:05  Orden de cierre\npor teléfono.', .115, .055, .022, .019, None, (0, 0, 0)), text('No es la voz\nde D. Anselmo.', .115, -.02, .022, .026, mat('red', rgb=(.62, .015, .02)), (0, 0, 0)), text('No queda nadie,\nme dicen.', .115, -.095, .022, .019, None, (0, 0, 0)), *[box(-.115, .11 - i * .028, .0205, .17 - (i % 3) * .02, .004, .001, mat('cut', .03), 0) for i in range(9)]), 6.2, 5.55, .85, .06)
def chain(p, q, m, n=22, r=.045):
    p, q = Vector(p), Vector(q); d = (q - p) / n; ax = d.normalized(); up = Vector((0, -1, 0)); sd = ax.cross(up).normalized()
    for i in range(n):
        c = p + d * (i + .5) + Vector((0, 0, -.10 * math.sin(math.pi * (i + .5) / n))); w = sd if i % 2 else up; L = d.length * .72; tube([c + ax * math.cos(a) * L + w * math.sin(a) * r * .62 for a in np.linspace(0, 2 * math.pi, 15)], .013, m, 6)
@zoom('pueblo', (-3.0, 16.0, 1.45), (-2.35, 12.9, 1.55), 40)
def puerta():
    h = hit((-2.35, 12.9, 1.55), (-3.0, 16.0, 1.2)); y = h.y - .10; k = mat('chain', .5, rough=.35); X = -3.0
    for a, b in (((X - .85, y, 1.95), (X + .85, y, 1.05)), ((X - .85, y - .02, 1.05), (X + .85, y - .02, 1.95)), ((X - .9, y - .03, 1.45), (X + .9, y - .03, 1.50))): chain(a, b, k)
    box(X, y - .10, 1.12, .24, .09, .26, mat('lock', .55, rough=.3), .03); tube([(X - .08, y - .06, 1.36), (X - .08, y - .06, 1.50), (X + .08, y - .06, 1.50), (X + .08, y - .06, 1.36)], .022, k); text('G. C.', X, y - .15, 1.21, .075, mat('cut', .02))
@zoom('pueblo', (3.6, 7.3, .85), (2.75, 5.0, 1.75), 38)
def pozo(): pass
@zoom('pueblo', (-4.1, 6.5, .80), (-3.0, 4.2, 1.75), 38)
def carro():
    cushion(-4.45, 6.62, .62, .85, .75, .16, linen()); cushion(-4.40, 6.60, .78, .8, .7, .14, mat('mattr', .6)); w = woodl()
    group(lambda: ([box(0, s * .19, .16, .62, .025, .24, w, .006) for s in (-1, 1)], [box(s * .31, 0, .16, .025, .40, .32, w, .01) for s in (-1, 1)], box(0, 0, .14, .62, .38, .03, w), [tube([(s * .24, -.26, .10), (s * .24, 0, .02), (s * .24, .26, .10)], .022, w) for s in (-1, 1)], cushion(0, 0, .18, .54, .32, .10, linen())), -3.55, 6.5, .62, .2)
@zoom('templo', (-1.32, 7.6, 1.0), (-.40, 6.05, 1.40), 44)
def bancos(): pass
@zoom('templo', (-3.35, 9.55, .95), (-2.35, 7.55, 1.45), 38)
def soga(): barrel(-2.95, 9.25, 0, .3, .72); [o.__setattr__('location', o.location) for o in ()]
@zoom('templo', (4.9, 10.0, 1.15), (3.0, 8.55, 1.45), 40)
def sacristia(): k = mat('chain', .5, rough=.35); lathe(4.86, 9.62, 1.02, [(.045, 0), (.045, .02), (.001, .022)], k, 18, 'X')
RD = lambda: mat('red', rgb=(.62, .015, .02))
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'
# ---------- Third version: evidence that says less and suggests more ----------
@zoom('templo', (0, 1.32, 1.12), (.35, 3.2, 1.42), 46, skip=('weed', 'rocks', 'hymnals'), lum=1.5)
def aranazos():
    q = random.Random(11); w = mat('dplank', .34, 'wood', 1.2, .03); [box(-1.35 + i * .30, 1.0, 0, .292, .09, 2.7, w, .008) for i in range(10)]; [box(0, 1.055, z, 3.0, .05, .16, mat('dbar', .16, 'wood', 1.2, .02), .01) for z in (.42, 2.05)]
    pale = emit('scr', 1.5)
    for h in range(26):                                                                    # four nails at a time
        x, z = q.uniform(-.85, .85), q.uniform(.55, 1.75); L = q.uniform(.12, .42); a = q.uniform(-.25, .25); n = 4 if h % 5 else 3
        for f in range(n): X = x + f * .024; tube([(X + a * L * t, 1.052 + .002, z - L * t + f * .006) for t in np.linspace(0, 1, 5)], q.uniform(.0022, .0045), pale, 5, taper=lambda t: 1.1 - t)
    for h in range(9): x, z = q.uniform(-.25, .25), q.uniform(.62, .95); [tube([(x + f * .014, 1.054, z + f * .003), (x + f * .014 + .01, 1.054, z - .11)], 0.0046, RD(), 5, taper=lambda t: 1.1 - t) for f in range(4)]   # low down, small hands
@zoom('_wall', (-2.02, 1.0, 1.16), (-1.80, -2.05, 1.30), 34, lum=2.2)
def marcas():
    stonewall(-4.4, .4, 1.1, 3.4, seed=6); MY = hit((-2.05, -1.3, 1.3), (-2.05, 1.1, 1.3)).y; k = emit('scr', 1.7); q = random.Random(4)
    for i, (t, z) in enumerate((('las 12', .52), ('la 1', .86), ('la 1 y media', 1.10), ('las 2', 1.36), ('las 2 y media', 1.62))): y = MY - .030; tube([(-2.86 + j * .1, y + .004, z + q.uniform(-.008, .008)) for j in range(11)], .0075, k, 6); text(t, -1.72, y, z - .03, .105, k, (pi / 2, q.uniform(-.05, .05), 0), 'LEFT', font=SANS, deep=.001)
    text('hay niños', -2.35, MY - .030, 1.80, .15, emit('scr2', 1.0), (pi / 2, .05, 0), font=SANS, deep=.004)
@zoom('_wall', (-1.60, 5.02, .54), (-1.46, 4.36, 1.10), 50, lum=3)
def lata():
    pew(-1.6, 5.1, 0, 0, 2.4); x, y = -1.62, 4.98; z = hit((x, 4.6, 1.2), (x, y, .3)).z + .004; t = mat('tin', .55, rough=.3); box(x, y, z, .30, .20, .012, t, .004); [box(x, y + s * .10, z, .30, .008, .07, t, .002) for s in (-1, 1)]; [box(x + s * .15, y, z, .008, .20, .07, t, .002) for s in (-1, 1)]; box(x + .22, y + .12, z + .01, .31, .21, .02, t, .006, .5)
    o = sheet_(x - .01, y, z + .075, .24, .17, .06); text('A quien nos encuentre:', x - .01, y + .045, z + .0795, .0165, None, (0, 0, .06), font=SANS); lines(x - .01, y + .005, z + .0795, .19, .05, 3, .06); text('Estamos los nueve.', x - .01, y - .055, z + .0795, .0195, RD(), (0, 0, .06), font=SANS); lathe(x - .20, y - .10, z - .005, [(.012, 0), (.013, .003), (.011, .024), (.006, .028), (.001, .028)], mat('silver', .7, rough=.2), 16); lathe(x - .24, y + .03, z, [(.011, 0), (.013, .003), (.011, .006), (.010, .003), (.011, 0)], brass(), 20)
@zoom('comedor', (0, 2.62, .80), (0, .92, 1.72), 40, skip=('candelabra',))
def cosas():
    H = .806; sil = mat('silver', .7, rough=.2); Q = lambda f, x, y, r=0, k=1.9: group(f, x, y, H, r, k)
    Q(lambda: (lathe(0, 0, 0, [(.040, 0), (.043, .006), (.040, .012), (.001, .013)], sil, 28), lathe(0, 0, .011, [(.034, 0), (.034, .003), (.001, .003)], mat('dial', .93), 28), tube([(math.cos(a) * .050 , .050 + math.sin(a) * .010, .006) for a in np.linspace(0, 6.283, 16)], .003, sil, 6), [tube([(0, 0, .0155), (a, b_, .0155)], .0022, mat('cut', .03), 5) for a, b_ in ((.018, .012), (-.006, .028))]), -.47, 2.05, .3)
    Q(lambda: (lathe(-.02, .01, 0, [(.016, 0), (.017, .004), (.014, .032), (.008, .038), (.001, .038)], sil, 18), lathe(.030, -.004, 0, [(.013, 0), (.013, .004), (.008, .005), (.008, .030), (.013, .031), (.013, .035)], mat('bob', .7), 16), lathe(.030, -.004, .005, [(.0125, 0), (.0125, .025)], RD(), 16), tube([(.030, -.016, .010), (.0, -.035, .003), (-.035, -.022, .003), (-.045, .010, .003)], .0018, RD(), 5)), .47, 2.05)
    Q(lambda: [ellipsoid(dx, dy, .014, .014, .014, .014, m_, 20) for dx, dy, m_ in ((0, 0, mat('mb1', .1, rough=.1)), (.045, .02, mat('mb2', .85, rough=.1)), (.02, -.035, RD()), (-.03, .03, mat('mb3', .4, rough=.1)))], -.47, 3.0)
    Q(lambda: (box(0, 0, 0, .10, .018, .008, mat('horn', .5), .003), [box(-.045 + i * .0082, -.018, .001, .004, .028, .005, mat('horn', .5), .001) for i in range(12)]), .47, 3.0, .4)
    Q(lambda: ([tube([(s * .028 + math.cos(a) * .022, math.sin(a) * .018, .004) for a in np.linspace(0, 6.283, 22)], .002, iron(), 6) for s in (-1, 1)], tube([(-.006, 0, .004), (.006, 0, .004)], .002, iron(), 6), [tube([(s * .05, 0, .004), (s * .045, .05, .004)], .0016, iron(), 5) for s in (-1, 1)]), -.47, 3.95, -.3)
    group(lambda: clues.lazo(), .44, 3.98, H, .5, .20)
@zoom('despacho', (.10, 3.95, .80), (.02, 3.22, 1.48), 50, skip=('chair',))
def firmas():
    q = random.Random(9); box(-.02, 3.99, .792, .50, .36, .012, mat('pp', .92), .003); box(-.02, 3.99, .804, .004, .36, .002, mat('cut', .03), 0)
    for c in (-1, 1):
        for i in range(8): k = i == 5 and c == 1; text('Anselmo Quiroga', -.02 + c * .122, 4.125 - i * .038, .8055, .0215 + q.uniform(-.002, .002), RD() if k else mat('ink_', (.32, .22, .12, .05)[min(3, (i + (c > 0) * 8) // 4)]), (0, 0, q.uniform(-.05, .05)), wide=.9 + q.uniform(-.1, .1), font=SANS, deep=.0006)
    tube([(.30, 3.86, .81), (.20, 3.98, .83)], .005, mat('pencil', .78), 6)
@zoom('consulta', (-.12, 4.12, .80), (-.16, 3.32, 1.50), 50, skip=('chair',))
def recetario():
    box(-.12, 4.12, .792, .46, .32, .014, mat('pp', .92), .003); box(-.12, 4.12, .806, .004, .32, .002, mat('cut', .03), 0); T = lambda t, x, y, k=.0195, m=None: text(t, x, y, .8075, k, m, (0, 0, 0), 'LEFT', font=SANS, deep=.0006)
    T('GOTAS PARA DORMIR', -.335, 4.232, .017); T('P. Celso      30', -.325, 4.185); T('Srta. Irene   20', -.325, 4.150); T('Sgto. Fuentes 15', -.325, 4.115); T('D. Anselmo    —', -.325, 4.080); T('no quiere', -.325, 4.05, .015)
    T('31 de octubre', -.10, 4.232, .017); T('frasco nuevo', -.10, 4.185, .021, RD()); lines(.0, 4.10, .8075, .18, .10, 4)
@zoom('consulta', (-1.05, 6.48, 1.60), (-.90, 5.3, 1.66), 45, skip=('cabinet2',))
def escritura():
    x = -1.05; box(x, 6.47, 1.30, .72, .03, .56, woodd(), .01); box(x, 6.452, 1.335, .65, .008, .49, mat('pp', .92), 0); T = lambda t, z, k, m=None: text(t, x, 6.446, z, k, m, (pi / 2, 0, 0), deep=.0008)
    T('ESCRITURA', 1.745, .046); T('Consultorio en la calle de Serrano', 1.690, .025); T('Madrid, marzo de 1950', 1.650, .025); T('312.000 ptas.', 1.54, .056, RD()); [box(x, 6.447, 1.49 - i * .028, .5 - (i % 3) * .06, .003, .004, mat('cut', .03), 0) for i in range(4)]; lathe(x + .22, 6.444, 1.40, [(.035, 0), (.04, .004), (.001, .008)], mat('seal', .2), 18, 'Y')
@zoom('despacho', (.42, 4.07, .80), (.38, 3.32, 1.46), 52, skip=('chair',))
def libreta():
    box(.42, 4.02, .792, .46, .32, .014, mat('pp2', .8), .003); box(.42, 4.02, .806, .004, .32, .002, mat('cut', .03), 0); T = lambda t, x, y, k=.019, m=None: text(t, x, y, .8075, k, m, (0, 0, 0), 'LEFT', font=SANS, deep=.0006)
    T('Junta de Valdeluto, 1949', .205, 4.135, .0145); T('casa   pagado  entregado', .205, 4.105, .0125); [T(f'{i + 1:02d}   {a}   {b_}', .205, 4.075 - i * .027, .0145) for i, (a, b_) in enumerate((('41.000', '18.000'), ('38.500', '17.000'), ('52.000', '21.000'), ('44.000', '19.500'), ('36.000', '15.000')))]
    T('J.', .45, 4.10, .026); T('312.000', .53, 4.10, .026); T('El otro', .45, 4.055, .022, RD()); T('312.000', .53, 4.055, .026, RD())
def jug(x, y, z): lathe(x, y, z, [(.05, 0), (.062, .02), (.068, .08), (.045, .15), (.04, .18), (.05, .20), (.046, .20), (.036, .18), (.04, .15), (.06, .08), (.001, .06)], mat('crystal', .75, rough=.1), 26); lathe(x, y, z + .012, [(.055, 0), (.060, .06), (.001, .062)], mat('tonic', .06), 20)
@zoom('biblioteca', (3.42, 4.17, .80), (2.86, 3.98, 1.30), 50)
def nota():
    jug(3.66, 4.40, .79); box(3.42, 4.12, .792, .26, .19, .003, mat('pp', .92), 0, -.9 - .55); r0 = -1.45
    def T(t, dy, k, m=None): u = Vector((math.cos(r0), math.sin(r0))); v = Vector((-u.y, u.x)); p = Vector((3.42, 4.12)) + v * dy; text(t, p.x, p.y, .7965, k, m, (0, 0, r0), font=SANS, deep=.0006)
    T('No puedo más', .045, .026); T('con los nueve.', .010, .026); T('Perdón.', -.035, .034, RD())
@zoom('pasillo', (1.45, 2.18, .02), (.80, 1.45, .74), 40, lum=1.4)
def pisadas():
    k = mat('wet', .008, rough=.05); q = random.Random(2)
    for i in range(6):
        s = 1 if i % 2 else -1; x, y = .75 + i * .34, 2.15 + s * .09; g = group(lambda: (ellipsoid(.045, 0, .016, .072, .040, .003, k, 22), ellipsoid(-.085, 0, .016, .034, .030, .003, k, 18)), x, y, 0, .06 * s)
        [ellipsoid(x + q.uniform(-.14, .14), y + q.uniform(-.1, .1), .015, .006 + q.random() * .012, .005 + q.random() * .01, .002, k, 10) for _ in range(7)]
@zoom('biblioteca', (.42, 3.72, .40), (-.85, 1.95, 1.45), 34, skip=('anselmo_seated',), after=seated_light)
def butaca():
    k = mat('wet', .008, rough=.05); q = random.Random(7); [ellipsoid(.16 + q.uniform(-.15, .15), 3.84 + q.uniform(-.13, .10), .515 + q.uniform(-.004, .004), .03 + q.random() * .07, .02 + q.random() * .05, .010, mat('wetc', .16, rough=.08), 16) for _ in range(12)]
    for i in range(16): t = i / 15; ellipsoid(.30 + t * 1.6, 3.35 - .35 * math.sin(t * 2.4) + q.uniform(-.03, .03), .016, .14 + q.random() * .05, .07 + q.random() * .03, .003, k, 18)
    [ellipsoid(.2 + q.uniform(-.5, .6), 3.3 + q.uniform(-.3, .3), .016, .01 + q.random() * .03, .01 + q.random() * .02, .002, k, 10) for _ in range(30)]
@zoom('cuarto_vera', (-1.0, 3.35, 1.02), (-1.05, 1.75, 1.42), 36, skip=('tripod',), lum=.55)
def revelado():
    table(-1.0, 3.2, 0, 0, 1.7, .7, .76); tr = mat('enamel', .93, rough=.2)
    for i in range(3): x = -1.52 + i * .52; box(x, 3.18, .765, .44, .34, .008, tr, .003); [box(x, 3.18 + s * .17, .765, .44, .012, .05, tr, .003) for s in (-1, 1)]; [box(x + s * .22, 3.18, .765, .012, .34, .05, tr, .003) for s in (-1, 1)]; box(x, 3.18, .785, .42, .32, .003, mat('bath', .10, rough=.05), 0); box(x + .02, 3.17, .790, .20, .15, .002, mat('ph2_', (.6, .3, .12)[i]), 0, .2 * i)
    tube([(-2.2, 3.62, 1.52), (-1.0, 3.62, 1.44), (.2, 3.62, 1.52)], .004, mat('rope', .6), 6); q = random.Random(3)
    for i in range(7): x = -1.92 + i * .30; z = 1.45 + .055 * (abs(i - 3) / 3) ** 2; box(x, 3.61, z - .27, .20, .004, .27, mat('phk', .06), 0); [f_(x, z) for f_ in (lambda x, z: ellipsoid(x, 3.605, z - .11, .030, .003, .040, mat('phw', .8), 16), lambda x, z: ellipsoid(x, 3.604, z - .22, .070, .003, .055, mat('phm', .42), 16))]; box(x, 3.60, z - .012, .014, .012, .04, woodl(), .002)
    lathe(-.12, 3.55, .77, [(.06, 0), (.07, .02), (.02, .05), (.02, .20)], iron(), 18); ellipsoid(-.12, 3.55, 1.04, .075, .075, .095, mat('redlamp', rgb=(.72, .02, .03)), 26); light(-.45, 2.9, 1.7, 26, .1)

# ---------- What the negatives show ----------
NEG = {}
def frame_neg(n):
    def post(rgb):
        c = rgb.astype(np.float32); red = np.clip((c[..., 0] - np.maximum(c[..., 1], c[..., 2]) - 18) / 40, 0, 1)[..., None]; L = c.min(2, keepdims=True); out = (np.array([238, 230, 214.]) - L * .94) * (1 - red) + np.array([212, 18, 26.]) * red
        H, W = out.shape[:2]; k = W / 1420; bd = int(58 * k); m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (bd, int(bd * .8)), (W - bd, H - int(bd * .8)), 255, -1); m = cv2.GaussianBlur(m, (0, 0), 1.2 * k)[..., None] / 255.; edge = np.full_like(out, 14.); edge[:] = (16, 13, 14); out = out * m + edge * (1 - m); out = out.astype(np.uint8).copy()
        [cv2.rectangle(out, (int((90 + i * 78) * k), int(12 * k)), (int((120 + i * 78) * k), int(30 * k)), (226, 218, 202), -1) for i in range(16)]; cv2.putText(out, f'{n:02d}', (int(W - 118 * k), int(H - 15 * k)), cv2.FONT_HERSHEY_DUPLEX, 1.05 * k, (226, 218, 202), max(1, int(2 * k)), cv2.LINE_AA); return out
    return post
def negative(n, who, tgt, cam, lens, expr='n', pose=None, headk=.12, lum=1, rot=0):
    def deco(fn):
        def scene(): ext = globals()['_who'] = plates_person(who, expr, pose, headk, rot); fn(ext)
        Z['neg_' + who] = dict(fn=scene, set='_studio', tgt=tgt, cam=cam, lens=lens, light=None, skip=(), ink={}, post=frame_neg(n), lum=lum); NEG[who] = n; return fn
    return deco
def plates_person(who, expr, pose, headk, rot):
    import plates; return plates.person(who, 0, 0, 0, rot, 1.0, expr, pose, headk)
def at(x, z, y=-3.0): return hit((x, y, z), (x, 1.0, z))
def etext(s, x, z, size, lift=.004): p = at(x, z); return text(s, x, p.y - lift, z, size, RD(), (pi / 2, 0, 0), deep=.002)
UP = {'upperarm01.L': [((1, 0, 0), -.62)], 'upperarm01.R': [((1, 0, 0), -.62)], 'lowerarm01.L': [((1, 0, 0), -1.15), ((0, 0, 1), -1.05)], 'lowerarm01.R': [((1, 0, 0), -1.15), ((0, 0, 1), 1.05)]}
@negative(1, 'reme', (0, 0, 1.30), (0, -1.75, 1.36), 50, 'vacio', UP)
def _(p):
    q = random.Random(3)
    for s in (-1, 1):
        for i in range(4):
            x0 = s * (.13 + i * .026); a = [at(x0 + s * .010 * t + .004 * math.sin(t * 5 + i), 1.17 - .085 * t - i * .006) for t in np.linspace(0, 1, 7)]; tube([(v.x, v.y - .006, v.z) for v in a], .0075, RD(), 6, taper=lambda t: 1.15 - t)
@negative(2, 'lerma', (0, 0, 1.50), (0, -1.75, 1.54), 56, 'sonrie')
def _(p): etext('A. Q.', .0, 1.315, .046, .012)
@negative(3, 'eladio', (0, 0, 1.36), (0, -2.45, 1.42), 48, 'enfado')
def _(p):
    z = 1.06; pt = at(0, z); y = pt.y - .02; box(0, y, z, .30, .02, .05, mat('beltn', .5), .006); R_ = mat('ring', .75, rough=.2)
    for i in range(4): x = -.10 + i * .066; tube([(x + math.cos(a) * .016, y - .016, z - .004 + math.sin(a) * .016) for a in np.linspace(0, 6.283, 18)], .0032, RD() if i == 2 else R_, 6); i != 2 and (box(x, y - .018, z - .085, .008, .006, .068, R_, .002), box(x + .010, y - .018, z - .083, .014, .006, .012, R_, .001))
    text('17', -.10 + 2 * .066, y - .022, z - .058, .036, RD(), (pi / 2, 0, 0))
@negative(4, 'celso', (0, 0, 1.52), (0, -1.05, 1.54), 62, 'n', headk=.14)
def _(p):
    for sx in (-1, 1):
        v = at(sx * .0365, CE[0]); lathe(v.x, v.y - .001, v.z, [(.0085, 0), (.0085, .002), (.001, .002)], RD(), 22, 'Y').rotation_euler = (pi / 2, 0, 0)
CE = [1.614]
@negative(5, 'irene', (0, 0, 1.36), (0, -1.6, 1.42), 54, 'vacio')
def _(p):
    v = at(.075, 1.20); g = group(lambda: (lathe(0, 0, 0, [(.017, 0), (.019, .006), (.018, .045), (.007, .056), (.007, .066), (.010, .067), (.010, .080), (.001, .081)], RD(), 18), box(0, -.0185, .014, .024, .002, .022, mat('pp', .92), 0)), v.x, v.y - .02, 1.15, 0, 1.6)
@negative(6, 'tomas', (0, 0, 1.36), (0, -2.45, 1.42), 48, 'vacio')
def _(p):
    v = at(.02, 1.06); g = group(lambda: (tube([(0, 0, -.16), (0, 0, .10)], .011, mat('hf', .5), 10), box(0, 0, .10, .17, .055, .062, mat('hh', .3, rough=.3), .006), [ellipsoid(.078 + random.Random(i).uniform(-.030, .006), -.029 + random.Random(i + 9).uniform(-.003, .003), .106 + random.Random(i + 5).random() * .050, .013, .006, .012, RD(), 10) for i in range(20)]), .03, v.y - .045, 1.09); g.rotation_euler = (0, .45, 0)
@negative(7, 'candela', (0, 0, 1.36), (0, -1.55, 1.42), 56, 'miedo')
def _(p):
    # A half-moon under the face powder, on the same cheek where Vera wears her plaster
    cx, cz = .038, 1.398; a = [at(cx + math.cos(t) * .0075, cz + math.sin(t) * .0125) for t in np.linspace(-1.9, 1.9, 13)]
    tube([(v.x, v.y - .004, v.z) for v in a], .0052, RD(), 8, taper=lambda t: .18 + math.sin(min(1, max(0, t)) * pi) * 1.0)
@negative(8, 'mateo', (0, 0, 1.02), (0, -1.9, 1.10), 52, 'vacio', headk=.16)
def _(p): [lathe(.0 + q * .11 - .2, -.16 - (q % 2) * .02, .74 - (q * 7 % 3) * .06, [(.001, -.03), (.010, -.008), (.011, .0), (.007, .008), (.001, .014)], mat('dropn', .9, rough=.1), 10) for q in range(5)]
def wall_set(): box(0, 30, -.02, 60, 60, .02, mat('floorw', .12, 'stone', .6, .05)); world(.07); return {}
def studio_set():
    curtain_ = mat('bgn', .52); box(0, .9, 0, 5, .05, 3.2, curtain_); c = Vector((0, 0, 1.4)); aim(light(-.7, -1.5, 1.95, 17, .16, 'AREA'), c); aim(light(.95, .7, 1.85, 11, .12, 'AREA'), c); aim(light(-.3, -1.4, .8, 6, .3, 'AREA'), c); light(0, .3, 1.5, 6, .3); world(.08); return {}

def make(n, W=1420, H=820, spp=9):
    q = Z[n]; reset(); keep = {}
    for s in q['skip']:
        for md in (sets, props):
            if hasattr(md, s): keep[(md, s)] = getattr(md, s); setattr(md, s, lambda *a, **k: None)
    r = studio_set() if q['set'] == '_studio' else wall_set() if q['set'] == '_wall' else sets.build(q['set'], P)
    for (md, s), f in keep.items(): setattr(md, s, f)
    q['fn'](); q.get('after') and q['after'](); loc, tgt = Vector(q['cam']), Vector(q['tgt']); camera(loc, tgt, q['lens']); d = (tgt - loc).length; side = (tgt - loc).cross(Vector((0, 0, 1))).normalized()
    if q['set'] == '_studio': pass
    elif q['set'] == '_wall': light(*(loc.lerp(tgt, .30) - side * d * .75 + Vector((0, 0, d * .35))), 10 * d * d, .10); light(*(loc + side * d * .4), 1.2 * d * d, .3)
    elif r.get('under'): world(.10); light(*(loc + Vector((.5, .6, .7))), 46, .1); aim(light(2, r['d'] * .4, 9, 400, .8, 'SPOT', spot=1.3), tgt)
    elif r.get('out'): mx, el = r['moon']; aim(light(mx * 60, -20, 40, 1.8, .02, 'SUN'), (0, 20, 0)); world(.10); light(*(loc.lerp(tgt, .35) - side * .8 + Vector((0, 0, .7))), 16 * d * d * .45, .12)
    elif not q.get('after'): x, y, z, e = r['key']; light(x, y, z, e * .25, .14); light(*(loc.lerp(tgt, .30) - side * d * .55 + Vector((0, 0, d * .55))), 9 * d * d, .10); light(*(loc + side * d * .5), 1.6 * d * d, .3); world(.03)
    K_ = dict(salon=4, servicio=4, capilla=4, biblioteca=3, comedor=.8, consulta=2, despacho=2.2, cuarto_vera=2, cuarto_irene=1.6, cocina=1.3, banos=1.6, bodega=2, embarcadero=2.2, presa=1.3, templo=1.8, pueblo=1.5).get(q['set'], 1) * q.get('lum', 1)
    for o_ in bpy.data.objects:
        if o_.type == 'LIGHT' and o_.data.type != 'SUN': o_.data.energy *= K_
    path = f'exr/z_{n}.exr'; render(path, W, H, spp, False, 1); PP = inker.load(path); os.remove(path); o = dict(getattr(inker, 'BG', {})); o.update(dict(gain=1.35, lift=.7)); o.update(q['ink']); rgb, a, dd = inker.ink(PP, o); rgb = q['post'](rgb) if q.get('post') else rgb; return rgb, dd
OUT = ASSETS + 'zoom/'
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); full = sys.argv[1] == 'full'
    L = list(Z) if sys.argv[1] in ('all', 'full') else sys.argv[1].split(',')
    if full: a, b = int(sys.argv[2]), int(sys.argv[3]); L = [n for i, n in enumerate(sys.argv[4].split(',') if len(sys.argv) > 4 else L) if i % b == a and not os.path.exists(OUT + n + '.webp')]
    for n in L:
        t = time.time()
        try:
            rgb, d = make(n, *(() if full else (710, 410, 4))); cv2.imwrite(OUT + n + '.webp', rgb[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 78]) if full else cv2.imwrite(f'png/z_{n}.jpg', rgb[..., ::-1]); print('OK', n, round(time.time() - t, 1), flush=True)
        except Exception as e: import traceback; print('FAIL', n, repr(e)[:200], traceback.format_exc()[-300:], flush=True)
