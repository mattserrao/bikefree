#!/usr/bin/env python3
"""[shimanami treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: Imabari's street on level ground; its harbour basin with an upright quay beside the road; the inlets behind the last street filled for the houses;
the castle's island drawn up to the road, its walls out of a broad moat. Run once after tools/build_terrain_grid.py shimanami (it refuses a second time):   python3 tools/shimanami/ground.py"""
import os, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from shimanami import CASTLE, QUAY, frame, lap
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/shimanami/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); BED = -3.2


class Near:
    def __init__(s):
        M = s.M = lap(); s.m = np.arange(0, M.end, 2.); s.q = np.array([M.at(m) for m in s.m]); s.d = np.array([M.dir(m) for m in s.m]); s.h = np.interp(s.m, M.D, M.ele); s.tree = cKDTree(s.q)
    def __call__(s, la, lo):
        x, z = s.M.xy(la.ravel(), lo.ravel()); p = np.c_[x, z]; r, i = s.tree.query(p); v = p - s.q[i]; right = v[:, 0] * -s.d[i, 1] + v[:, 1] * s.d[i, 0]; return p, r, s.m[i], np.where(right > 0, 1, -1), s.h[i]


def shape(h, la, lo, N=[]):
    if not N: N.append(Near())
    la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); o = np.array(h, float).ravel(); p, r, m, side, road = N[0](la, lo); left = side < 0
    # the streets stand on level ground
    for a, b, sd, r0, r1 in ((25160, 27700, 0, 34, 70), (27640, 28392, 0, 30, 56), (27640, 28392, -1, 66, 110), (22640, 23480, 1, 16, 30)):
        k = S(a - 40, a, m) * S(b + 40, b, m) * S(r1, r0, r) * ((side == sd) | (sd == 0)); o += (road - .32 - o) * k
    # two cones of the survey beside the road: a slope one can believe
    for a, b, sd, up0, sl in ((2430, 2640, -1, .6, .30), (2690, 2880, 1, -.2, .02)): k = S(a - 40, a, m) * S(b + 40, b, m) * S(110, 70, r) * S(7, 14, r) * (side == sd); o += (np.minimum(o, road + up0 + sl * np.maximum(r - 8, 0)) - o) * k
    # the harbour basin: a quay 12.5 m off the road, then water out to the sea that is there
    a, b = QUAY; q = left & (r < 150); k = S(a - 5, a + 5, m) * S(b + 5, b - 5, m) * q * S(150, 120, r); bed = np.interp(r, [0, 13.5, 19.5, 150], [0, 0, 1, 1]); o += (np.minimum(o, (road - .32) * (1 - bed) + BED * bed) - o) * k
    # the castle: moat and island, in its own frame
    P, d, rr = frame(); C = CASTLE; v = p - P(C['at'], 0); u, w = v @ d + C['at'], v @ rr; near = (u > C['a'] - 160) & (u < C['b'] + 160) & (w > 8) & (w < C['back'] + 150)
    out = np.maximum(np.maximum(C['a'] - u, u - C['b']), np.maximum(C['front'] - w, w - C['back']))      # (metres outside the island's walls; inside: under 0)
    lay = np.interp(out, [-26, -9, -1.5, C['moat'] - 7, C['moat'] + 1, C['moat'] + 40], [C['top'], C['top'] - .6, BED, BED, 1.75, 1.95]); keep = near & (out < C['moat'] + 90); k = S(C['moat'] + 90, C['moat'] + 40, out) * S(9, 14, r) * keep; o += (lay - o) * k
    return o.reshape(h.shape)


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/shimanami-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    print({k: v for k, v in G.H['fine'].items() if not isinstance(v, (list, dict))}); G.each(shape); G.save(NOTE)
