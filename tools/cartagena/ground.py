#!/usr/bin/env python3
"""[cartagena treatment, 23 Dec 2026] The land beside the water, on the built grid (once, after tools/build_terrain_grid.py cartagena; it refuses to do it twice).
Bocagrande's beach falls from the promenade to the surf, its shore brought to 66 m from the road at the most; the bay stands against the walls of Manga and Avenida Chile; under the sea wall road the shore is a bank of boulders.
  python3 tools/cartagena/ground.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sea_slope import Way, ease
from citylib.grid_edit import Grid
from cartagena import RODE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/cartagena/ground.py'
BEACH = (6775, 9235, 1, 66)      # from, to, side, the shore's distance from the road
WALLS = [(3735, 4560, -1), (10203, 11214, 1)]
BOULDERS = (12690, 14590, -1)


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/cartagena-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already done: start from the built grid'
    W = Way('cartagena')
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); la, lo = (np.broadcast_to(v, np.shape(h)).ravel() for v in (la, lo)); r, m, side, road = W.near(la, lo); m = m * RODE; on = lambda a, b, e=30: ease((m - a) / e) * ease((b - m) / e)
        flat = (r < 36) & (o > road - .5) & (o < road + 4) & ~((side == -1) & (m > 900) & (m < 1300) & (r > 24)); o = np.where(flat, o + (road - .5 - o) * ease((36 - r) / 8), o)      # (no hump of the elevation model through a pavement or a lawn)
        o = np.where((m > 16600) & (r < 40), road - .5, o)      # (the finish square: level, under its own floor)
        a, b, sd, shore = BEACH; k = on(a, b, 60) * (side == sd) * (r > 11) * ease((330 - r) / 60); u = np.clip((r - 11) / (shore - 11), 0, 1); prof = np.where(r < shore, (road - .5) * (1 - u) ** .8, -(r - shore) * .055); prof = np.maximum(prof, np.where(r > shore, -4.5, -9)); o = o + (np.where(r < shore, prof, np.minimum(o, prof)) - o) * k
        for a, b, sd in WALLS: k = on(a, b, 14) * (side == sd) * ease((r - 9.5) / 4) * (r < 150); o = o + (np.minimum(o, -2.4) - o) * k
        a, b, sd = BOULDERS; k = on(a, b) * (side == sd) * (r > 10) * (r < 90); o = o + (np.minimum(o, 2.3 - (r - 10) * .17) - o) * k
        return o.reshape(np.shape(h))
    G.each(fn); G.save(NOTE)


if __name__ == '__main__': main()
