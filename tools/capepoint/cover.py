#!/usr/bin/env python3
"""[capepoint treatment, 26 Dec 2026] Built ground of the map (a whole road and its gardens) is drawn as plots and paving over open grass: here it is grass in Simon’s Town’s suburb and fynbos beyond; only the three old streets stay built (as tools/chapmans/cover.py does).
Run it whenever the places file was taken from main:      python3 tools/capepoint/cover.py && python3 tools/drop_houses.py capepoint"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from linncove.way import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); VILLAGES = ((0, 4100),); DENSE = ((0, 905), (3160, 3405), (3770, 3910))

if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/capepoint-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; built, grass, wild, short = (K.index(k) for k in ('built', 'meadow', 'scrub', 'farmland'))
    j, i = np.nonzero(C == built); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; r, m, side, road = (np.asarray(q).reshape(la.shape) for q in Way('capepoint').near(la, lo))
    town = np.any([(m >= a) & (m <= b) for a, b in VILLAGES], axis=0); stay = np.any([(m > a) & (m < b) for a, b in DENSE], axis=0) & (r < 70); C[j, i] = np.where(stay, built, np.where(town, grass, wild)); out = bytearray(body); out[o:o + n] = C.tobytes()
    write(p, magic, H, bytes(out), 'tools/capepoint/cover.py') if (~stay).any() else None; print(int((~stay).sum()), 'cells of', len(j), 'built ones changed')
