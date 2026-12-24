#!/usr/bin/env python3
"""The peak across the fjord from the Hamnøy bridge, a third taller and sharper, so that it stands over the red cabins (the owner's word, 24 Dec 2026: "Bigger and closer"). Its place and its foot stay as they are.
Run once after tools/build_terrain_grid.py lofoten and the relief pass:  python3 tools/lofoten/ground.py   (it refuses to do it twice)"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from citylib.grid_edit import Grid
PEAK, REACH, UP = (67.95644, 13.07597), 1100, 260      # (its summit, how far out its flanks are lifted, m; how much higher the top stands, m)


def lifted(h, d):      # pure: what stands near the summit goes up most, in a cone with slightly hollow sides; the shore and the water stay
    w = np.clip(1 - d / REACH, 0, 1); return h + UP * (w ** 1.6 * .75 + w ** 4 * .25) * np.clip((h - 40) / 160, 0, 1)


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/lofoten-terrain.grid.bin.gz')); note = 'tools/lofoten/ground.py: the peak over Hamnøy'; assert note not in G.H.get('provenance', {}).get('edits', []), 'already done: start from the built grid'
    kx = 111319.5 * math.cos(math.radians(PEAK[0])); far = lambda la, lo: np.hypot((la - PEAK[0]) * 111319.5, (lo - PEAK[1]) * kx)
    top = [0, 0, 0]
    def look(h, la, lo):
        w = np.where(far(la, lo) < 700, h, -1); i = np.unravel_index(np.argmax(w), w.shape)
        if w[i] > top[0]: top[:] = [float(w[i]), float(np.broadcast_to(la, h.shape)[i]), float(np.broadcast_to(lo, h.shape)[i])]
        return h
    G.each(look); print('summit now', top)
    if '--look' in sys.argv: sys.exit()
    PEAK = tuple(top[1:]); kx = 111319.5 * math.cos(math.radians(PEAK[0])); G.each(lambda h, la, lo: lifted(h, far(la, lo))); G.save(note)
