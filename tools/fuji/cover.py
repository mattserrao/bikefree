#!/usr/bin/env python3
"""[fuji treatment, 26 Dec 2026] What the satellite saw along the road, put right: it calls the road and every yard "built", and built ground is drawn as plots of slabs. Here it is meadow by the town, wood behind that and along the climb, bare slag from the Ōsawa bend up;
the new street and the spur, outside the old corridor, get theirs too. Run it again whenever the places file was taken from main:      python3 tools/drop_houses.py fuji && python3 tools/fuji/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from fuji import way
NOTE = 'tools/fuji/cover.py'

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'routes/scenes/fuji-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); was = C.copy(); K = H['landcoverClasses'].index
    j, i = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; r, m, side, road = way.near(*way.xz(la, lo)); void = C == K('unknown'); built = C == K('built')
    town = m < 1400; C[built] = K('mixed'); C[(built | void) & (r < 420) & (m < 2500)] = K('mixed'); C[(built | void | (C == K('mixed'))) & town & (r < 95)] = K('meadow'); high = (m > 19700) & (r < 420); C[high & (built | void | (C == K('meadow')) | (C == K('pasture')))] = K('scree')
    out = bytearray(body); out[o:o + n] = C.tobytes(); (C != was).any() and write(p, magic, H, bytes(out), NOTE); print(int((C != was).sum()), 'cells changed')
