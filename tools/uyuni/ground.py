#!/usr/bin/env python3
"""[uyuni treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: the flat brought up to the crust that is ridden on (it lay half a metre under it, so what stood on the ground was sunk, what was lifted to the crust floated,
and the shore was a step); Colchani on one level with its street, where houses stood below the road's bank; the bank let down into the plain on the way to the shore; no knolls left standing in the salt near the tracks.
Run once on the grid that tools/build_terrain_grid.py uyuni makes (it refuses a second time):   python3 tools/uyuni/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/uyuni/ground.py'; LEVEL, SHORE = 3657.0, 4640
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/uyuni-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: take the grid from build_terrain_grid.py first'
    W = Way('uyuni')
    def fn(h, la, lo):
        o = np.maximum(np.array(h, float), LEVEL).ravel(); a, b = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); r, m, _, road = W.near(a, b); m = np.where(m > 11830, 23660 - m, m)
        k = S(1150, 850, m) * S(150, 85, r); o += (np.maximum(o, road - .35 - .006 * r) - o) * k                                       # the village's shelf
        for c, w, far in ((1285, 90, 45), (2030, 75, 58), (3428, 48, 42)): k = S(w + 70, w, np.abs(m - c)) * S(far + 45, far, r); o += (np.maximum(o, road - .35 - .006 * r) - o) * k      # level ground under the crops and the herder's place
        k = S(3650, 3950, m) * S(95, 45, r) * S(SHORE + 60, SHORE, m); o += (np.maximum(o, road - .25 - .010 * r) - o) * k             # the bank let down
        k = S(SHORE - 60, SHORE + 220, m) * S(1900, 1300, r) * (o < 3685); o += (LEVEL - o) * k                                          # the knolls
        return o.reshape(np.shape(h))
    G.each(fn); G.save(NOTE)


if __name__ == '__main__': main()
