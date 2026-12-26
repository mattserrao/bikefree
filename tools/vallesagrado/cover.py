#!/usr/bin/env python3
"""[vallesagrado treatment, 26 Dec 2026] The map calls the valley floor "farmland" or "built", and the engine ploughs such ground brown between the painted plots. Beside the road the crops are the painted ones (fields.py), so the land between them is grass.
Run it again whenever the places file was taken from main:      python3 tools/vallesagrado/cover.py && python3 tools/drop_houses.py vallesagrado"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from vallesagrado import way

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'routes/scenes/vallesagrado-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']
    print(K, np.bincount(C.ravel(), minlength=len(K))); j, i = np.nonzero(np.isin(C, [K.index(k) for k in ('farmland', 'built') if k in K])); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']
    d = way.near(*way.xz(la, lo))[0]; near = (d < 420) & ~((C[j, i] == K.index('built')) & ((way.near(*way.xz(la, lo))[1] < 860) | (way.near(*way.xz(la, lo))[1] > 18320))); C[j[near], i[near]] = K.index('meadow'); out = bytearray(body); out[o:o + n] = C.tobytes(); write(p, magic, H, bytes(out), 'tools/vallesagrado/cover.py'); print(int(near.sum()), 'cells of', len(j), 'turned to grass')
