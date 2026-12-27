"""vera_job.py - Exports the drawn Vera in the formats the game uses: six faces, talking and blinking patches, depth."""
from paths import *
import sys, json, cv2, numpy as np, vera2d
OUT = ASSETS + 'face/'; W = lambda p, i, q=84: cv2.imwrite(OUT + p, i, [cv2.IMWRITE_WEBP_QUALITY, q])
for e in vera2d.E:
    im, d = vera2d.bgra(vera2d.draw(e)); W(f'vera_{e}.webp', im)
    if e == 'n': W('vera_d.webp', cv2.GaussianBlur(cv2.resize(d, None, fx=.3, fy=.3, interpolation=cv2.INTER_AREA), (0, 0), 2.2), 70)
    for v, (x0, y0, w, h) in (('talk', (310, 360, 148, 124)),) + ((('blink', (270, 260, 300, 124)),) if e == 'n' else ()):
        q, _ = vera2d.bgra(vera2d.draw(e, v == 'talk', v == 'blink')); s = q[y0:y0 + h, x0:x0 + w].copy(); yy, xx = np.mgrid[0:h, 0:w]; m = np.clip((1 - np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))) * 6, 0, 1); s[..., 3] = (s[..., 3] * m).astype(np.uint8); W(f'vera_{e}_{v}.webp', s); json.dump([x0, y0, w, h], open(OUT + f'vera_{e}_{v}.json', 'w'))
    print('OK', e, flush=True)
