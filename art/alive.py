"""alive.py - The library before the murder: same set, empty armchair."""
import batch, sets
sets.anselmo_seated = lambda *a, **k: None
_w, _dump = batch.webp, batch.json.dump
batch.webp = lambda p, img, q=82: _w(p.replace('biblioteca', 'biblioteca0'), img, q)
batch.depthmap.__globals__['webp'] = batch.webp
_iw = batch.cv2.imwrite
batch.job_bg('biblioteca'); print('bg', flush=True)
import cv2, json, os
A = batch.OUT + 'map/biblioteca'; keep = open(A + '_y.png', 'rb').read(), open(A + '.json').read()
batch.job_map('biblioteca'); open(A + '_y.png', 'wb').write(keep[0]); open(A + '.json', 'w').write(keep[1]); print('map', flush=True)
