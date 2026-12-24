#!/usr/bin/env python3
"""[pico de águila treatment, 23 Dec 2026] The land shaped by hand in the baked ground: level benches where people gather (the start, Pance's street, La Vorágine, the summit), which lay on a slope with a cut bank at the road's edge,
and the summit's meadow, which falls away towards the valley. Run once after tools/build_terrain_grid.py picodeaguila (it refuses a second time):   python3 tools/picodeaguila/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/picodeaguila/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# (from, to, level out to the left, to the right, eased back to the hill over, eased along the road over)
BENCHES = [(-40, 170, 17, 17, 20, 40), (2950, 3290, 34, 34, 26, 50), (7262, 7372, 15, 27, 22, 22), (12255, 12330, 14, 16, 16, 20), (13540, 13800, 21, 31, 34, 60)]
W = Way('picodeaguila')


def shape(h, la, lo):
    out = h.copy(); r, m, side, road = (np.asarray(a, float).reshape(h.shape) for a in W.near(la, lo)); at_end = (m > W.total - 3)
    for a, b, L, R, ease, along in BENCHES:
        reach = np.where(side < 0, L, R); k = (1 - S(reach, reach + ease, r)) * S(a - along, a, m) * (1 - S(b, b + along, m)); out += (road - .12 - out) * k
    # the summit's meadow: from the bench's edge on the left it goes down at one in seven, no knoll between the rider and the valley
    q = (side < 0) & (r > 21) & (r < 420) & (m > 13380); drop = road - .3 - (r - 21) * .15; k = S(13380, 13560, m) * (1 - S(300, 420, r)); out = np.where(q, out + (np.minimum(out, drop) - out) * k, out)
    return out


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/picodeaguila-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    G.each(shape); G.save(NOTE)
