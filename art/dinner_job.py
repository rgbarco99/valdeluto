import cv2, numpy as np, batch, plates
from batch import webp, bgr
full, (pcs, P4) = plates.make('cena49', 1.155, 9); webp('cg/cena49.webp', bgr(full), 80)
for i, (a, p) in enumerate(zip(pcs, P4)):
    webp(f'zoom/trozo{i + 1}.webp', bgr(a), 80); h, w = p.shape[:2]; s = 300 / w; q = cv2.resize(p, (300, int(h * s)), interpolation=cv2.INTER_AREA); c = np.zeros((300, 300, 4), np.uint8); y = (300 - q.shape[0]) // 2; c[y:y + q.shape[0]] = q; cv2.imwrite(batch.OUT + f'clue/cena{i + 1}.webp', cv2.cvtColor(c, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 86])
print('OKCG cena49')
