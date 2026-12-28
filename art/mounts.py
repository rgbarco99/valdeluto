"""mounts.py - Flat work on photographs: the crew print, its captioned page, the contact sheet, the clue cards and the title."""
from paths import *
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = ASSETS; INK, RED = (13, 11, 14), (200, 23, 30); W, H = 1420, 820
F = lambda n, s: ImageFont.truetype(n, s); import glob
TYPE = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'; HAND = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'
def back():
    yy, xx = np.mgrid[0:H, 0:W]; st = np.abs(((xx * .5 + yy * .87) / 8) % 1 - .5) * 2; g = np.clip(1 - np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .72)), 0, 1); return np.where((st < g * .75)[..., None], np.array([92, 86, 78], np.uint8), np.array([13, 11, 14], np.uint8)).astype(np.uint8)
def lay(card, rot, k=1.0):
    h, w = card.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, k); M[:, 2] += (W / 2 - w / 2, H / 2 - h / 2); c = cv2.warpAffine(card, M, (W, H), flags=cv2.INTER_CUBIC); m = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (W, H))[..., None] / 255.; b = back(); s = cv2.GaussianBlur(cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (W, H)), (0, 0), 9)[..., None] / 255.; b = b * (1 - .6 * np.roll(s, (12, 14), (0, 1))); return (b * (1 - m) + c * m).astype(np.uint8)
def save(p, rgb, q=80): cv2.imwrite(OUT + p, rgb[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])
def crew():
    r = cv2.cvtColor(cv2.imread('png/cuadrilla_raw.png'), cv2.COLOR_BGR2RGB); r = r[:int(r.shape[0] * .79)]; ph = cv2.resize(r, (980, int(980 * r.shape[0] / r.shape[1])), interpolation=cv2.INTER_AREA); h = ph.shape[0]
    def card(caption, hand=False):
        c = np.full((h + 110, 1024, 3), (240, 234, 220), np.uint8); c[22:22 + h, 22:22 + 980] = ph; i = Image.fromarray(c); d = ImageDraw.Draw(i)
        for q, t in enumerate(caption): d.text((390 if hand else 512, h + 36 + q * 30), t, INK, F(TYPE, 23), 'ma')
        if hand: d.text((868, h + 48), '¿Cuál de los dos?', RED, F(HAND, 30), 'ma')
        return np.array(i)
    save('zoom/capataz.webp', lay(card(('Anselmo Quiroga, ingeniero; Julián Roca, capataz, y su cuadrilla.', 'Septiembre de 1949')), -2.2)); c = card(('De izda. a dcha.: el ingeniero Anselmo Quiroga,', 'el capataz Julián Roca y su cuadrilla.'), True)
    for x, y in HEADS: cv2.ellipse(c, (x, y), (62, 78), 8, 0, 350, RED, 5, cv2.LINE_AA); cv2.ellipse(c, (x + 2, y - 1), (65, 74), -6, 20, 372, RED, 3, cv2.LINE_AA)
    save('zoom/pagina.webp', lay(c, 2.6))
HEADS = ((98, 236), (308, 236))
def sheet():
    c = np.full((770, 1330, 3), (24, 21, 24), np.uint8)
    for i, n in enumerate('reme lerma eladio celso irene tomas candela mateo'.split()):
        z = cv2.cvtColor(cv2.imread(OUT + f'zoom/neg_{n}.webp'), cv2.COLOR_BGR2RGB); hh, ww = z.shape[:2]; k = ww / 1420; z = z[int(46 * k):int(774 * k), int(290 * k):int(1130 * k)]; z = 255 - cv2.cvtColor(z, cv2.COLOR_RGB2GRAY) if n != 'x' else z; z = np.dstack([z] * 3); z = np.clip(z.astype(int) * 1.06 - 8, 0, 255).astype(np.uint8); z = cv2.resize(z, (306, 330), interpolation=cv2.INTER_AREA); x, y = 20 + (i % 4) * 328, 20 + (i // 4) * 374; c[y:y + 330, x:x + 306] = z; cv2.putText(c, f'{i + 1}', (x + 4, y + 350), cv2.FONT_HERSHEY_DUPLEX, .62, (226, 218, 202), 1, cv2.LINE_AA)
    x, y = 20 + 3 * 328, 20 + 374; [cv2.ellipse(c, (x + 153, y + 165), (182 + q * 4, 192 - q * 3), 3 - q * 5, q * 20, 350 + q * 20, RED, 5 - q, cv2.LINE_AA) for q in (0, 1)]; save('zoom/lamina.webp', lay(c, -1.2, .98))
CROPS = dict(brasa=('brasa', .50, .52, .74), nota=('nota', .52, .55, .42), tira=('caldera', .34, .50, .40), firmas=('firmas', .30, .55, .62), libreta=('libreta', .62, .52, .62), escritura=('escritura', .50, .50, .92), recetario=('recetario', .40, .55, .62), parte=('parte', .62, .50, .80), capataz=('capataz', .38, .46, .62), recibo=('cajon', .52, .55, .60), testamento=('testamento', .50, .62, .62), aranazos=('aranazos', .45, .70, .80), lata=('lata', .46, .52, .62), lamina=('lamina', .72, .68, .62), **{f'neg_{n}': (f'neg_{n}', .5, .48, .84) for n in 'reme lerma eladio celso irene tomas candela'.split()})
def clues():
    for k, (z, cx, cy, s) in CROPS.items():
        i = cv2.imread(OUT + f'zoom/{z}.webp'); h, w = i.shape[:2]; n = int(h * s); x = int(np.clip(cx * w - n / 2, 0, w - n)); y = int(np.clip(cy * h - n / 2, 0, h - n)); cv2.imwrite(OUT + f'clue/{k}.webp', cv2.resize(i[y:y + n, x:x + n], (300, 300), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 82])
if __name__ == '__main__':
    import sys
    for f in sys.argv[1:]: globals()[f]()
