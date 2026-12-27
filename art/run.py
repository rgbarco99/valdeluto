import sys, time, importlib, os
import kit
from kit import *
def main(mod, names, w, h, spp, out):
    m = importlib.import_module(mod)
    for n in names:
        t = time.time(); reset(); getattr(m, n)(); render(f'{out}/{n}.exr', w, h, spp); print('RENDER', n, round(time.time() - t, 1), flush=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
