#!/usr/bin/env python3
"""[giants treatment, 25 Dec 2026] The land beside the Avenue: the survey's 30 m heights know neither the road's own bench nor the river's bars. Here the Eel gets a bed, gravel bars and even water levels; the ground leaves the road without a step or a wall; and the
places of plan.py lie level: the town, the elk's meadow, Founders Grove, the last grove.
Run after tools/build_terrain_grid.py giants (it refuses a second time):   python3 tools/giants/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
from giants import plan, way
from giants.plan import CANYON
PATH = os.path.join(way.ROOT, 'routes/scenes/giants-terrain.grid.bin.gz'); NOTE = 'tools/giants/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# level ground: from, to, left or right, even so far from the road (m), ends there, metres it rises a metre of the way
EVEN = [(15800, 15900, 'left', 16, 70, -.02), (15800, 15900, 'right', 16, 70, -.02), (16185, 16245, 'left', 30, 60, .03), (2820, 3180, 'left', 34, 70, .01), (2820, 3180, 'right', 30, 60, .02), (4560, 5290, 'left', 60, 130, .012), (4570, 5280, 'right', 96, 165, -.088), (6480, 7120, 'right', 34, 80, .015), (6480, 7120, 'left', 26, 60, -.01), (8000, 9900, 'right', 60, 130, .02), (8000, 9900, 'left', 40, 90, -.015),
        (11370, 11860, 'left', 46, 80, .0), (11370, 11860, 'right', 48, 90, .006), (12020, 14020, 'left', 92, 150, -.012), (12020, 14020, 'right', 26, 60, .02), (14900, 15600, 'left', 60, 120, .0), (14900, 15600, 'right', 70, 140, .004), (18700, 19880, 'left', 40, 80, .015), (18700, 19880, 'right', 40, 80, -.01)]
WIDE = {'southFork': (21, 34), 'eel': (32, 60)}      # half the water's width, and how far the gravel reaches beyond it


def water(name):
    """the river's line on the plan with its even, falling level: x, z, y (m above the sea)"""
    from citylib import dem
    P = plan.river(name); la, lo = plan.ll(*P.T); D = dem.Sampler(14); h = np.array([min(D(a, b), D(a + 1e-4, b), D(a, b + 1e-4), D(a - 1e-4, b)) for a, b in zip(la, lo)]); h = np.minimum.accumulate(h); x, z = way.xz(la, lo); return x, z, gaussian_filter1d(h, 30, mode='nearest') - .4


RIVERS = {}


def shape(h, la, lo):
    x, z = way.xz(la, lo); r, m, side, e = way.near(x, z); out = np.array(h, float); d = np.maximum(0, r - 8.5); lie = e - .45
    # 1 a bank that begins gently at the road's edge and may only grow steeper further out
    up, down = .16 * d + .0085 * d * d, .22 * d + .010 * d * d; free = S(70, 130, r); out = out + (np.clip(out, lie - down, lie + up) - out) * (1 - free)
    # 2 level places
    for a, b, s, wide, end, rise in EVEN:
        k = S(a - 110, a, m) * S(b + 110, b, m) * S(end, wide, r) * (side == (1 if s == 'right' else -1)); out = out + (lie + rise * d - out) * k
    # 2b the fern canyon: a step on both sides of the road, its walls stand before it (places.py)
    k = S(CANYON[0] - 34, CANYON[0] + 6, m) * S(CANYON[1] + 34, CANYON[1] - 6, m); hi = np.where(side < 0, 9.2, 7.2); wall = lie + hi * S(8.0, 12.0, r); back = np.where(side < 0, S(150, 60, r), S(40, 20, r)); target = np.where(r < 13.5, np.where(r < 8.2, out, wall), np.maximum(out, lie + hi) * back + out * (1 - back)); out = out + (target - out) * k
    # 3 the river: its bed, its bars, and a bank up from them that never undercuts the road
    for n, (X, Z, Y, T) in RIVERS.items():
        half, bar = WIDE[n]; q, i = T.query(np.c_[np.ravel(x), np.ravel(z)], distance_upper_bound=260); q, i = q.reshape(x.shape), np.where(np.isinf(q), 0, i).reshape(x.shape); y = Y[i]; q = np.where(np.isinf(q), 1e9, q)
        w = 1 + .22 * np.sin(i * .11) + .12 * np.sin(i * .047 + 2); hf, br = half * (1 + .3 * (w - 1)), bar * np.maximum(.35, w + .5 * np.sin(i * .031 + 1))
        bed = np.where(q < hf, y - 2.6 * (1 - (q / hf) ** 3) - .25, y - .25 + 1.7 * S(0, br, q - hf) + np.maximum(0, q - hf - br) * .34); near = S(260, 170, q)
        k = S(10, 20, r) * near; low = np.minimum(out, bed); keep = lie - (1.1 - .65 * np.maximum(S(5500, 5700, m), S(4350, 4200, m)) - .15 * S(15690, 15730, m) * S(15960, 15900, m)) * np.maximum(0, r - 8.5); low = np.maximum(low, np.where(q < hf, -1e9, np.minimum(out, keep))); bridge = np.abs(q) < hf + 6; low = np.where(bridge, np.minimum(low, bed), low); k = np.where(bridge, near, k); out = out + (low - out) * k
        flat = (q < hf + br * .8) & (q >= hf); out = np.where(flat & (out < bed), bed, out)
    return out


def main():
    G = Grid(PATH)
    if NOTE in G.H.get('provenance', {}).get('edits', []): sys.exit('already shaped: build the grid again first')
    for n in WIDE: x, z, y = water(n); RIVERS[n] = (x, z, y, cKDTree(np.c_[x, z])); print(n, 'falls', round(float(y[0]), 1), '→', round(float(y[-1]), 1))
    G.each(shape); G.save(NOTE)


if __name__ == '__main__': main()
