#!/usr/bin/env python3
"""[rastro treatment, 26 Dec 2026] What the map says stands and grows there, put right in the baked places file: its houses go within 330 m of the road (the villages and farms are built whole: valley.py); town and field ground there becomes meadow;
no wood stands between the bends of the folded road or in the lines of sight to it, from below and from the lookout; the highland is open grass. Run it on the file as it is in main:
   git checkout origin/main -- routes/scenes/rastro-places.bin.gz && python3 tools/rastro/cover.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from rastro import plan as P, way as W
TREE = 17.


def sight(shape, cell, eyes, legs):
    """cells where a tree would stand in the line from an eye to the road"""
    hit = np.zeros(shape, bool)
    for ex, ey, ez in eyes:
        for a, b, h in legs:
            d = math.hypot(a - ex, b - ey)
            if d < 60: continue
            k = np.arange(16, d - 5, 7.) / d; x, y = ex + (a - ex) * k, ey + (b - ey) * k; low = ez + (h - ez) * k - W.ground(x, y) < TREE; j, i = cell(x[low], y[low]); hit[np.clip(j, 0, shape[0] - 1), np.clip(i, 0, shape[1] - 1)] = True
    return ndimage.binary_dilation(hit)


if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'routes/scenes/rastro-places.bin.gz'); magic, H, body = read(p); B = H['buildings']; x, y = W.xy(np.array([b[0] for b in B]), np.array([b[1] for b in B])); d, m, _, _ = W.near(x, y)
    keep = (d > 330) & (m < 21000); H['buildings'] = [b for b, k in zip(B, keep) if k]; H['streets'] = []; print(len(B), 'buildings,', int(keep.sum()), 'left')
    L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); N = H['landcoverClasses'].index; j, i = np.mgrid[0:L['ny'], 0:L['nx']]; x, y = W.xy(L['north'] - (j + .5) * L['cellM'] / L['mlat'], L['west'] + (i + .5) * L['cellM'] / L['mlon']); d, m, sd, _ = W.near(x, y)
    C[np.isin(C, [N('built'), N('farmland')]) & (d < 900)] = N('meadow'); C[(m < 11150) & (d < 46)] = N('meadow'); river = (m > 11250) & (m < 12950) & (sd > 0) & (d > 36) & (d < 260); C[river] = N('broadleaf'); C[(m > 11150) & (m < 17700) & (d < 240) & np.isin(C, [N('pasture'), N('meadow'), N('scrub')]) & (np.abs(m - P.INN) > 60)] = N('broadleaf')
    C[(sd < 0) & (d < 52) & (np.abs(m - P.FALL) < 44)] = N('meadow')
    cell = lambda u, v: (lambda la, lo: (np.floor((L['north'] - la) * L['mlat'] / L['cellM']).astype(int), np.floor((lo - L['west']) * L['mlon'] / L['cellM']).astype(int)))(*W.ll(u, v))
    legs = [(*W.pos(q), W.ele(q)) for q in range(P.STACK[0], P.STACK[1], 15)]; hd = math.radians(W.head(W.END - 6)); ex, ey = W.pos(W.END); eyes = [(*W.pos(q), W.ele(q) + 4) for q in range(17190, 17330, 20)] + [(*W.pos(q), W.ele(q) + 4) for q in range(17730, 17990, 20)]; rim = [(ex + f * math.sin(hd), ey + f * math.cos(hd), W.ele(W.END) + 6) for f in (0, 14)]
    wall = (m > P.STACK[0] - 60) & (m < P.STACK[1] + 60) & (d < 42); see = sight(C.shape, cell, eyes, legs) | sight(C.shape, cell, rim, legs); high = (W.ground(x, y) > 1385) & (m > 21900); C[high & (C != N('water'))] = N('pasture'); C[(wall | see) & (m > 16600)] = N('scrub'); print('cells opened', int(see.sum()), 'between the bends', int(wall.sum()), 'highland', int(high.sum()))
    out = bytearray(body); out[o:o + n] = C.tobytes(); write(p, magic, H, bytes(out), 'tools/rastro/cover.py')
