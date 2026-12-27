#!/usr/bin/env python3
"""The land cover, mended: "built" ground is drawn as plots with bare joints, and the new stack of bends lies partly on raw rock and scree. Run after the places file was taken from main:
python3 tools/tremola/cover.py && python3 tools/drop_houses.py tremola"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from tremola import way

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'routes/scenes/tremola-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; print({k: int((C == i).sum()) for i, k in enumerate(K)})
    P = np.array([way.xy(m) for m in range(0, int(way.END), 10)]); j, i = np.indices(C.shape); x = ((L['west'] + (i + .5) * L['cellM'] / L['mlon']) - way.LO0) * way.KX; y = ((L['north'] - (j + .5) * L['cellM'] / L['mlat']) - way.LA0) * way.K; near = np.zeros(C.shape, bool)
    for a, b in P[1060:]: near |= np.hypot(x - a, y - b) < 60
    for a, b in P[690:1075]: near |= np.hypot(x - a, y - b) < 90
    meadow = K.index('meadow'); C2 = C.copy(); C2[C == K.index('built')] = meadow; raw = [K.index(k) for k in K if k in ('rock', 'scree', 'unknown')]; C2[near & np.isin(C, raw)] = meadow
    e = way.xy(way.END); far = np.hypot(x - e[0], y - e[1]) < 1500; C2[far & np.isin(C, [K.index(k) for k in ('scree', 'unknown', 'rock', 'glacier') if k in K])] = K.index('pasture'); out = bytearray(body); out[o:o + n] = C2.tobytes(); write(p, magic, H, bytes(out), 'tools/tremola/cover.py'); print(int((C2 != C).sum()), 'cells changed')
