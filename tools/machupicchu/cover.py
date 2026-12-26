#!/usr/bin/env python3
"""[machupicchu treatment, 25 Dec 2026] What grows on the slopes: the map's cover ends some way from the road and calls much of the steep forest shrub, crops or bare. Here it is one cloud forest from the river up, but for the town and the lawns of the citadel; thin grass on the high ridges.
Run once (it refuses a second time):   git checkout origin/main -- routes/scenes/machupicchu-places.bin.gz && python3 tools/machupicchu/cover.py && python3 tools/drop_houses.py machupicchu"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import map_coordinates, maximum_filter
from citylib.grid_edit import Grid
from far_cover import read, wide, write
from machupicchu import ground, land, way
PATH = os.path.join(way.ROOT, 'routes/scenes/machupicchu-places.bin.gz'); NOTE = 'tools/machupicchu/cover.py'

if __name__ == '__main__':
    magic, H, body = read(PATH); assert NOTE not in H.get('provenance', {}).get('edits', []), 'done already: check the places out first'
    G = Grid(ground.PATH); A = ground.full(G); g = G.H; L, blob = wide(H, body, (g['south'], g['west'], g['north'], g['east']), lambda la, lo: np.full(la.shape, 10)); a = np.frombuffer(blob, np.uint8).reshape(L['ny'], L['nx']).copy()
    J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; h = map_coordinates(A, [(g['north'] - la) / (g['north'] - g['south']) * (A.shape[0] - 1), (lo - g['west']) / (g['east'] - g['west']) * (A.shape[1] - 1)], order=1, mode='nearest')
    x, z = way.xz(la, lo); r, m, side, _ = way.near(x, z); e, n = land.en(x, z); town = (a == 10) & (m < 900) & (r < 420); water = a == 11
    k = ~town & ~water & ~((m < 420) & (r < 90)); a[k] = 1; a[(h > 3350) & (r > 700)] = 4; a[(h > 4250) & (r > 700)] = 7
    b = land.built(e, n); near = np.abs(e) < 260; a[(b > .3) & near & (n > -340) & (n < 460)] = 4; a[(np.hypot(e - land.HUAYNA[0], n - land.HUAYNA[1]) < 60) & (h > 2700)] = 7
    H['landcover'] = L; write(PATH, magic, H, a.tobytes(), NOTE); print(L['nx'], L['ny'], int(k.sum()), 'cells of wood', os.path.getsize(PATH) // 1024, 'KB')
