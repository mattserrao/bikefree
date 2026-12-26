#!/usr/bin/env python3
"""[haivan treatment, 25 Dec 2026] What the map says stands and grows there, put right in the baked places file: its houses go within 210 m of the road (the villages are built whole: layout.py) and its great blocks of flats everywhere, or they
outweigh the gate, the lagoon and the beach; ground it calls "built" or "farmland" near the road becomes grass, or it is ruled off in plots. Run it again whenever the places file is taken from main:   python3 tools/haivan/cover.py"""
import gzip, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from haivan import way


def area(p): q = np.array(p, float).reshape(-1, 2) / 10; a, b = q.T; return abs(float((a * np.roll(b, -1) - b * np.roll(a, -1)).sum())) / 2


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'routes/scenes/haivan-places.bin.gz'); magic, H, body = read(p); B = H['buildings']; xz = np.array([way.xz(b[0], b[1]) for b in B]); d, m, side, _ = way.near(xz[:, 0], xz[:, 1]); A = np.array([area(b[2]) for b in B]); print('sizes', np.percentile(A, [10, 50, 90, 99]).round())
    sea = (m > 23900) & (xz[:, 0] > 1480) & (xz[:, 1] > 5200); keep = (d > 640) & (A < 150) & (m > 21000) & ~sea; H['buildings'] = [b for b, k in zip(B, keep) if k]; print(len(B), 'buildings,', int(keep.sum()), 'left')
    L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; j, i = np.nonzero(np.isin(C, [K.index(k) for k in ('farmland', 'built')])); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']
    near = way.near(*way.xz(la, lo))[0] < 620; C[j[near], i[near]] = K.index('meadow'); out = bytearray(body); out[o:o + n] = C.tobytes(); write(p, magic, H, bytes(out), 'tools/haivan/cover.py'); print(int(near.sum()), 'cells turned to grass')
