#!/usr/bin/env python3
"""[athens treatment, 24 Dec 2026] The sea road, km 13 to 14.9: the sea lies 1 to 1.3 km off behind level fields, a sliver from the saddle. Here the land falls from the road's edge and a bay comes in to about 430 m (a liberty, as with the two hills).
And level benches under the avenue's rows, the villages' pavements and the two squares: the survey's humps stood behind the far pavement as high as the shop fronts. Run once on the built grid:  python3 tools/build_terrain_grid.py athens && python3 tools/athens/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import ROOT, Way, ease

A, B, NOTE = 12950, 14950, 'tools/athens/ground.py'


def bay(h, r, m, side, road):
    """The heights h of points r off the road at m, on the sea's side        pure"""
    on = ease((m - A) / 420) * ease((B - m) / 420) * (side < 0); shore = 430 + 46 * np.sin(m / 131.) + 22 * np.sin(m / 53. + 1); u = np.clip((r - 11) / (shore - 90 - 11), 0, 1)
    land = np.where(r < shore - 90, (road - .3) + (9 - road) * (u * .62 + .38 * ease(u)), 9 * (shore - r) / 90); land = np.where(r > shore, np.maximum(-.055 * (r - shore), -9), land)
    want = np.minimum(h, land); return np.where(r > 11, h + (want - h) * on, h)


BENCH = [(29000, 41900, 0, 32, 80), (37000, 37600, 1, 74, 130), (32560, 32800, -1, 66, 120), (20900, 22440, 0, 19, 46), (25950, 27960, 0, 20, 48), (30, 240, 0, 24, 60), (7000, 8830, 0, 9, 26), (10350, 12716, 0, 9, 26), (15560, 18560, 0, 9, 26), (22940, 23560, 0, 9, 26), (24880, 25950, 0, 9, 26), (27960, 29000, 0, 9, 26), (4560, 4800, 1, 82, 130)]      # from, to, side (0: both), level so far out, the land's own from here


def bench(h, r, m, side, road):
    """The ground beside the road level with it, then easing back to its own        pure"""
    for a, b, sd, r0, r1 in BENCH: k = ease((m - a) / 40 + 1) * ease((b - m) / 40 + 1) * (1 - ease((r - r0) / (r1 - r0))) * ((side == sd) | (sd == 0)); h = h + (road - .35 - h) * k
    return h


def floor(h, r, m, side, road):
    """The stadium's floor: level with the model's, or its crowd stands in it to the shins        pure"""
    k = ease((m - 41905) / 20) * (1 - ease((r - 17) / 2.5)); return h + (95.12 - h) * k


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/athens-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already done: start from the built grid'; W = Way('athens')
    def fn(h, la, lo): la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); r, m, side, road = W.near(la, lo); return floor(bench(bay(np.array(h, float).ravel(), r, m, side, road), r, m, side, road), r, m, side, road).reshape(np.shape(h))
    G.each(fn); G.save(NOTE)


if __name__ == '__main__': main()
