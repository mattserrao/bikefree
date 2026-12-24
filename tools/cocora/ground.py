#!/usr/bin/env python3
"""[cocora treatment, 23 Dec 2026] The survey's needles taken off the baked ground: sharp cones no hill there has (one stood over Salento's valley at km 0.9).
What stands more than FREE metres above its surroundings (short of 320 m in every direction) keeps a sixth of the rest. The land within 170 m of the road stays as it is.
Run once after tools/build_terrain_grid.py cocora (it refuses a second time):   python3 tools/cocora/ground.py"""
import math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, minimum_filter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/cocora/ground.py'; END_M = 2405.6; FREE = 14
KY = 110950; KX = 111320 * math.cos(math.radians(4.638))


def cut(G):
    """how much comes off, on the coarse grid"""
    H = G.H; h = G.coarse; ny, nx = h.shape; cy = (H['north'] - H['south']) * KY / (ny - 1); cx = (H['east'] - H['west']) * KX / (nx - 1)
    # a ridge is long one way and stays; a needle is short in every direction
    n = round(320 / cy) | 1; lines = [np.ones((1, n), bool), np.ones((n, 1), bool), np.eye(n, dtype=bool), np.eye(n, dtype=bool)[::-1]]; base = np.max([maximum_filter(minimum_filter(h, footprint=f, mode='nearest'), footprint=f[::-1, ::-1], mode='nearest') for f in lines], axis=0); over = np.maximum(0, h - base - FREE) * 5 / 6
    line = np.array([[float(a), float(b)] for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(os.path.join(ROOT, 'routes/parks/cocora.gpx')).read())]); la = np.linspace(H['north'], H['south'], ny)[:, None]; lo = np.linspace(H['west'], H['east'], nx)[None]; d = np.full(h.shape, 1e9)
    for a, b in line[::3]: d = np.minimum(d, np.hypot((la - a) * KY, (lo - b) * KX))
    t = np.clip((d - 170) / 190, 0, 1); return gaussian_filter(over, .7) * t * t * (3 - 2 * t), (cy, cx), d


def opened(h, la, lo, L):
    """The bank that stood across the road's end taken down, so that the finish looks up the valley: a hollow widening ahead, meeting the slopes again 330 m on."""
    (a, b), (c, d) = L[-8], L[-1]; x, y = (d - b) * KX, (c - a) * KY; l = math.hypot(x, y); x, y = x / l, y / l; E, N = (lo - d) * KX, (la - c) * KY; f, s = E * x + N * y, np.abs(E * y - N * x)
    S = lambda p, q, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (q - p), 0, 1)); top = END_M - 1.2 - .035 * np.clip(f, 0, 170) + .16 * np.clip(f - 230, 0, None); k = S(-10, 8, f) * (1 - S(300, 420, f)) * (1 - S(16 + .30 * np.clip(f, 0, 400), 44 + .52 * np.clip(f, 0, 400), s)); return h - np.maximum(0, h - top) * k


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/cocora-terrain.grid.bin.gz')); H = G.H
    if NOTE in H.get('provenance', {}).get('edits', []): sys.exit('done already: build the grid again first')
    C, cell, d = cut(G); print('cells', cell, 'changed', int((C > 1).sum()), 'of', C.size, 'most', round(C.max()), 'm; near the road (< 400 m):', int(((C > 1) & (d < 400)).sum()))
    if '--look' in sys.argv:
        for i in np.argsort(-C.ravel())[:12]: j, k = np.unravel_index(i, C.shape); print(j, k, 'off', round(C[j, k]), 'm at', round(d[j, k]), 'm from the road, height', round(G.coarse[j, k]))
        return
    ny, nx = C.shape; L = [(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(os.path.join(ROOT, 'routes/parks/cocora.gpx')).read())]
    G.each(lambda h, la, lo: opened(h - map_coordinates(C, [(H['north'] - la) / (H['north'] - H['south']) * (ny - 1), (lo - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest'), la, lo, L)); G.save(NOTE)


if __name__ == '__main__': main()
