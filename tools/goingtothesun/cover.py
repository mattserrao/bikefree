#!/usr/bin/env python3
"""What grows where, painted by rule on the shaped land (the survey's own land cover doesn't fit a squeezed map): conifers to the tree line, meadows and rock over it, avalanche meadows down the gullies, birch glades beside the creek, burnt slopes at Lake McDonald, aspen and grass where the mountains end at St. Mary.
(One small hut deep in the forest: the game plants its woods only where the map has a building.) Writes routes/scenes/goingtothesun-places.bin.gz:      python3 tools/goingtothesun/cover.py      (after ground.py)"""
import os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import write
from citylib.grid_edit import Grid
from goingtothesun import way as W
from goingtothesun.land import GRID, ROOT
OUT = os.path.join(ROOT, 'routes/scenes/goingtothesun-places.bin.gz'); BROAD, FIR, MIXED, GRASS, SCRUB, ROCK, SCREE, ICE, WATER, PASTURE = 1, 2, 3, 4, 6, 7, 8, 9, 11, 13
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# glades and open stretches beside the road: from, to, how far out, how open 0-1, what stands in them
OPEN = [(0, 480, 70, .8, BROAD), (1180, 1560, 60, .5, BROAD), (4040, 4300, 70, .8, FIR), (7640, 8080, 120, .75, BROAD), (8420, 8900, 150, .75, BROAD), (9500, 9780, 90, .6, MIXED), (10380, 11050, 260, .85, BROAD), (11420, 11720, 120, .7, BROAD), (12650, 12950, 110, .7, SCRUB), (14900, 15250, 90, .6, FIR), (15900, 16300, 90, .6, FIR), (16650, 21150, 420, .93, FIR), (22500, 23050, 120, .6, FIR),
        (24480, 24900, 130, .75, FIR), (26150, 26420, 80, .5, MIXED), (27050, 27460, 110, .75, MIXED), (27860, 28700, 130, .7, BROAD), (29150, 29750, 170, .75, BROAD), (30250, 30900, 220, .8, BROAD), (31250, W.END + 50, 420, .86, BROAD)]


def main():
    G = Grid(GRID); H = G.H; c = 20.; mlat = 110540.; mlon = 111320 * np.cos(np.radians((H['north'] + H['south']) / 2)); ny, nx = int((H['north'] - H['south']) * mlat / c), int((H['east'] - H['west']) * mlon / c); J, I = np.mgrid[0:ny, 0:nx]; la = H['north'] - (J + .5) * c / mlat; lo = H['west'] + (I + .5) * c / mlon
    z = G.coarse; h = ndimage.map_coordinates(z, [(H['north'] - la) / (H['north'] - H['south']) * (z.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (z.shape[1] - 1)], order=1, mode='nearest'); g = ndimage.gaussian_filter(h, 1.2); gy, gx = np.gradient(g, c); sl = np.hypot(gx, gy)
    r, m, side, road = (np.asarray(q).reshape(la.shape) for q in W.near(la, lo)); R = np.random.default_rng(11); soft = lambda s: (lambda a: (a - a.mean()) / a.std())(ndimage.gaussian_filter(R.random(la.shape), s)); n1, n2, n3 = soft(1.6), soft(5), soft(16); hollow = np.clip((ndimage.uniform_filter(h, 9) - h) / 14, -1, 1)
    out = np.full(la.shape, FIR); out[n1 + .6 * n2 > 1.7] = BROAD
    line = 1545 + 45 * n2 + 30 * n1; high = h > line; out = np.where(high, np.where(n1 > .9, SCRUB, GRASS), out); out = np.where((h > line - 90) & ~high & (n1 > .1), GRASS, out)
    out = np.where((sl > 1.02 + .12 * n1) | (h > 1760) & (sl > .5) | (h > 1900), ROCK, out); out = np.where((h > 1640) & (sl > .34) & (sl < .7) & (n1 > .2), SCREE, out)
    chute = (hollow > .42) & (sl > .42) & (sl < 1.0) & (h > 1080) & (n3 > -.5); out = np.where(chute & ~high, np.where(n1 > .5, SCRUB, GRASS), out)      # (avalanche tracks: light green stripes down the dark forest)
    east = S(4200, 6200, (lo + 113.718) * mlon) * S(1420, 1280, h); out = np.where((east > .5) & (sl < .6) & np.isin(out, (FIR, BROAD)), np.where(n2 + .5 * n1 > .35, BROAD, np.where(n1 + n3 * .6 > -.1, GRASS, FIR)), out)      # (past Rising Sun: groves of aspen in the grass)
    for a, b, reach, k, tree in OPEN:
        on = (m > a) & (m < b) & (r < reach * (1 + .22 * n2)) & (sl < 1.0); out = np.where(on, np.where(n1 > (np.quantile(n1, k)), tree, GRASS), out)
    out = np.where((out == GRASS) & (sl > .85) & (h > 1300), ROCK, out); out = np.where((r < 38) & np.isin(out, (ROCK, SCREE)), GRASS, out); L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); wet = ids[np.minimum((J * L['ny'] / ny).astype(int), L['ny'] - 1), np.minimum((I * L['nx'] / nx).astype(int), L['nx'] - 1)] > 0; out[wet] = WATER
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/goingtothesun/cover.py', 'provenance': {'tool': 'tools/goingtothesun/cover.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': H['north'], 'south': H['north'] - ny * c / mlat, 'west': H['west'], 'east': H['west'] + nx * c / mlon, 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': mlat, 'mlon': float(mlon), 'h': {}}, 'buildings': [[*W.at(8300, 330), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 8300, 330]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(OUT, b'BFTG', P, blob, 'tools/goingtothesun/cover.py'); K = P['landcoverClasses']; print(os.path.getsize(OUT) // 1024, 'KB', {K[k]: round(float((out == k).mean()), 3) for k in np.unique(out)})


if __name__ == '__main__': main()
