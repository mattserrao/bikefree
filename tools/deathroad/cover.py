#!/usr/bin/env python3
"""[deathroad treatment, 24 Dec 2026] What grows on the slopes. The map's cover ends 900 m from the road and calls much of the steepest forest shrub or bare; past it the game drew plain lawn. The Yungas are one forest from the river to about 3,500 m:
unknown land becomes wood (thin grass above that height), shrub, crops and moss in the corridor wood as well, but for the clearings round the houses.
Run once (it refuses a second time):   git checkout origin/main -- routes/scenes/deathroad-places.bin.gz && python3 tools/deathroad/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import map_coordinates, maximum_filter
from citylib.grid_edit import Grid
from far_cover import read, wide, write
from deathroad import ground, way
PATH = os.path.join(way.ROOT, 'routes/scenes/deathroad-places.bin.gz'); NOTE = 'tools/deathroad/cover.py'

if __name__ == '__main__':
    magic, H, body = read(PATH); assert NOTE not in H.get('provenance', {}).get('edits', []), 'done already: check the places out first'
    G = Grid(ground.PATH); A = ground.full(G); g = G.H; L, blob = wide(H, body, (g['south'], g['west'], g['north'], g['east']), lambda la, lo: np.full(la.shape, 10)); a = np.frombuffer(blob, np.uint8).reshape(L['ny'], L['nx']).copy()
    J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; h = map_coordinates(A, [(g['north'] - la) / (g['north'] - g['south']) * (A.shape[0] - 1), (lo - g['west']) / (g['east'] - g['west']) * (A.shape[1] - 1)], order=1, mode='nearest')
    r, m, side, _ = way.near(*way.xz(la, lo)); town = maximum_filter(a == 10, 5); village = ((m < 1100) | (m > 26850)) & (r < 160); k = np.isin(a, (0, 4, 5, 6, 7, 8, 13)) & ~(town & (r < 260)) & ~village; a[k] = 1; a[(h > 3500) & (r > 700)] = 4; a[(h > 4300) & (r > 700)] = 7
    H['landcover'] = L; write(PATH, magic, H, a.tobytes(), NOTE); print(L['nx'], L['ny'], int(k.sum()), 'cells of wood', os.path.getsize(PATH) // 1024, 'KB')
