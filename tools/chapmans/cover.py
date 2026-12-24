#!/usr/bin/env python3
"""[chapmans treatment, 24 Dec 2026] The map calls the whole road and every garden "built", and built ground is drawn as plots with bare joints between them: thin pale lines over open grass. Here it is fynbos in the country and
grass in the villages and the seaside towns; only Sea Point's dense streets stay built. Run it again whenever the places file was taken from main:      python3 tools/chapmans/cover.py && python3 tools/drop_houses.py chapmans"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from sea_slope import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); VILLAGES = ((0, 700), (9500, 14000), (15000, 15400), (18900, 19050), (21600, 99999)); DENSE = (26850, 28000)

if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/chapmans-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; built, grass, wild, short = (K.index(k) for k in ('built', 'meadow', 'scrub', 'farmland'))
    j, i = np.nonzero(C == built); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; r, m, side, road = (np.asarray(q).reshape(la.shape) for q in Way('chapmans').near(la, lo))
    town = np.any([(m >= a) & (m <= b) for a, b in VILLAGES], axis=0); stay = (m > DENSE[0]) & (m < DENSE[1]) & (r < 120); C[j, i] = np.where(stay, built, np.where(town, np.where((m > 9400) & (m < 11500) | (m > 12580) & (m < 13620), short, grass), wild)); out = bytearray(body); out[o:o + n] = C.tobytes()
    write(p, magic, H, bytes(out), 'tools/chapmans/cover.py') if (~stay).any() else None; print(int((~stay).sum()), 'cells of', len(j), 'built ones changed')
