#!/usr/bin/env python3
"""The map's land cover, mended: fields and yards that the survey sees in the red tussock stood out as yellow patches with straight edges. Above km 11.8 all of it is high grassland. Run after the places file was taken from main:      python3 tools/crownrange/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from citylib.grid_edit import Grid
from crownrange import ground as G, way

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'routes/scenes/crownrange-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; print({k: int((C == i).sum()) for i, k in enumerate(K)})
    j, i = np.indices(C.shape); lat, lon = L['north'] - (j + .5) * L['cellM'] / L['mlat'], L['west'] + (i + .5) * L['cellM'] / L['mlon']; near = np.zeros(C.shape, bool)
    for m in range(11800, 16050, 50): a, b = way.latlon(*way.plan(m)); near |= np.hypot((lat - a) * way.K, (lon - b) * way.KX) < (320 if m < 12600 else 900)
    C2 = C.copy(); print({k: int(((C == i) & near).sum()) for i, k in enumerate(K)}); C2[near & np.isin(C, [K.index(k) for k in K if k in ('built', 'farmland', 'cropland', 'crop', 'orchard', 'vineyard')])] = K.index('meadow')
    land = G.Land(Grid(G.PATH)); hx, hz = (lon - way.LO) * way.KX, -(lat - way.LA) * way.K; high = near & np.isin(C, [K.index(k) for k in ('broadleaf', 'conifer', 'mixed')]); C2[high & (land.at(hx, hz) > 770)] = K.index('meadow')      # (and no wood stands above 770 m: its ground came out as a yellow square)
    out = bytearray(body); out[o:o + n] = C2.tobytes(); write(p, magic, H, bytes(out), 'tools/crownrange/cover.py'); print(int((C2 != C).sum()), 'cells changed')
