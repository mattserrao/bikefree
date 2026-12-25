#!/usr/bin/env python3
"""[kigali treatment, 25 Dec 2026] The map calls most of Kigali "built" ground, and built ground is drawn as grey paving, up every hillside. Here gardens are grass, with patches of the red earth between the houses; only the ridges' squares stay paved.
Run it again whenever the places file was built or taken from main:      python3 tools/kigali/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from kigali import ROOT, way

if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/kigali-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; built, grass, crop, wood, scrub = (K.index(k) for k in ('built', 'meadow', 'farmland', 'broadleaf', 'scrub'))
    j, i = np.indices(C.shape).reshape(2, -1); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; r, m, lat, road = (np.asarray(q).reshape(la.shape) for q in way().near(la, lo)); was = C[j, i]; x, y = way().local(la, lo)
    patch = np.sin(x / 61.) * np.sin(y / 47. + 1.) + .6 * np.sin(x / 23. + y / 31.); town = (was == built); new = np.where(patch > .62, wood, np.where(patch < -.50, scrub, grass)); C[j, i] = np.where(town, new, np.where((was == K.index('water')), grass, was))
    out = bytearray(body); out[o:o + n] = C.tobytes(); town.any() and write(p, magic, H, bytes(out), 'tools/kigali/cover.py'); print(int(town.sum()), 'cells of paving to gardens')
