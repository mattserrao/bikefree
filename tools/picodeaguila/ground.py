#!/usr/bin/env python3
"""[pico de águila treatment, 23 Dec 2026] The land shaped by hand in the baked ground: level benches where people gather (the start, Pance's street, La Vorágine, the summit), which lay on a slope with a cut bank at the road's edge,
and the summit's meadow, which falls away towards the valley. Run once after tools/build_terrain_grid.py picodeaguila (it refuses a second time):   python3 tools/picodeaguila/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import Way
from picodeaguila import rio
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/picodeaguila/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# (from, to, level out to the left, to the right, eased back to the hill over, eased along the road over)
BENCHES = [(8190, 8330, 0, 8, 14, 30), (-40, 170, 17, 17, 20, 40), (150, 2580, 11.5, 11.5, 9, 40), (2950, 3290, 34, 34, 26, 50), (3178, 3256, 34, 46, 26, 20), (5570, 5616, 6, 23, 18, 14), (7262, 7372, 15, 27, 22, 22), (12255, 12330, 14, 16, 16, 20), (13540, 13800, 21, 31, 34, 60)]
W = Way('picodeaguila')


def shape(h, la, lo):
    out = h.copy(); r, m, side, road = (np.asarray(a, float).reshape(h.shape) for a in W.near(la, lo)); at_end = (m > W.total - 3)
    for a, b, L, R, ease, along in BENCHES:
        reach = np.where(side < 0, L, R); k = (1 - S(reach, reach + ease, r)) * S(a - along, a, m) * (1 - S(b, b + along, m)); out += (road - .12 - out) * k
    # the Río Pance's reach beside the road: the bank slopes to the water's edge, a terrace on the far side, then the hill as it was; the hollow under the road at km 5.65 (no bridge is there) is filled
    for q0 in (np.exp(-((m - 5646) / 60) ** 4) * (1 - S(16, 40, r)) * (side > 0),): out += (np.maximum(out, road - .3) - out) * q0
    q = (side < 0) & (m > 4900) & (m < 7000) & (r < 150)
    if q.any():
        rr, mm, h0, rd = r[q], m[q], out[q], road[q]; c = 27 + 4.5 * np.sin((mm - rio.A) / 118) + 2.5 * np.sin(mm / 53); e = c - rio.WIDE / 2 - 1
        bank = rd - .3 - 3.9 * np.clip((rr - 5.5) / (e - 5.5), 0, 1) ** 1.1; k = S(4910, 5010, mm) * (1 - S(6860, 6960, mm)) * S(4, 7, rr) * (1 - S(c + 34, c + 95, rr)); 
        out[q] = h0 + (bank - h0) * k
    # km 11.4–11.9: no knoll between the bend and the valley on the left
    q = (side < 0) & (r > 5.5) & (r < 260) & (m > 11380) & (m < 11960); drop = road - .3 - (r - 5.5) * .2; k = S(11380, 11470, m) * (1 - S(11860, 11960, m)) * (1 - S(180, 260, r)); out = np.where(q, out + (np.minimum(out, drop) - out) * k, out)
    # the summit's meadow: from the bench's edge on the left it goes down at one in seven, no knoll between the rider and the valley
    q = (side < 0) & (r > 21) & (r < 420) & (m > 13380); drop = road - .3 - (r - 21) * .15; k = S(13380, 13560, m) * (1 - S(300, 420, r)); out = np.where(q, out + (np.minimum(out, drop) - out) * k, out)
    return out


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/picodeaguila-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    G.each(shape); G.save(NOTE)
