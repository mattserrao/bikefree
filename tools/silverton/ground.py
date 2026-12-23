#!/usr/bin/env python3
"""[silverton treatment, 23 Dec 2026] The land shaped by hand, in the baked ground (owner: "a true edge at the lookout", made deeper than it is; the sights nearer the road):
the Mundi Mundi scarp past the finish and the flat plain under it, a first sight of it from km 29.6, the sculptures' hill, the dry creek's bed, the old mine's knoll.
Run once after tools/build_terrain_grid.py silverton (it refuses a second time):   python3 tools/silverton/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from silverton import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/silverton/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
HILL, CREEK, MINE = 6060, 11750, 15250      # (their metres on the road)
EX, EY = way.xy(way.END); TOP = way.high(way.END)
edge = lambda n: 46 + 16 * np.sin(n / 95 + .6) * S(60, 200, np.abs(n)) + 55 * np.sin(n / 330 + 1.1) * S(120, 500, np.abs(n)) + 120 * np.sin(n / 1150) * S(900, 1900, np.abs(n)) + 200 * np.exp(-((n - 470) / 150) ** 2) + 250 * np.exp(-((n + 560) / 170) ** 2)      # how far west of the road's end the ground breaks off, by metres north


def near(x, y, a, b):
    """[metre, right of the road (− left), distance] of points near a stretch of the road"""
    ms = np.arange(a, b + 1, 5.); P = np.array([way.xy(m) for m in ms]); F = np.array([way.heading(m) for m in ms]); best = np.full(x.shape, 1e9); k = np.zeros(x.shape, int)
    for i, (px, py) in enumerate(P): d = np.hypot(x - px, y - py); q = d < best; best[q] = d[q]; k[q] = i
    dx, dy = x - P[k, 0], y - P[k, 1]; return ms[k] + dx * F[k, 0] + dy * F[k, 1], dx * F[k, 1] - dy * F[k, 0], best


def shape(h, la, lo):
    x, y = (lo - way.L[0][1]) * way.KX, (la - way.L[0][0]) * way.KY; out = h.copy()
    # the scarp: a red rim, a steep face, a long foot; under it the plain, nearly flat, meeting the far land again after some kilometres
    n, w = y - EY, EX - x; over = w - edge(n); side = 1 - S(4200, 6800, np.abs(n)); q = (over > -260) & (side > 0)
    if q.any():
        o, hh = over[q], h[q]; far = S(2600, 7600, o); plain = 146 + (hh - 188) * .22; plain = plain + (hh - plain) * far
        face = np.interp(o, [0, 4, 12, 26, 38, 70, 120, 210, 420], [0, .06, .36, .44, .62, .76, .88, .96, 1]); lip = hh + (TOP - 1.5 + 5 * S(250, 420, np.abs(n[q])) - hh) * .85 * S(1100, 700, np.abs(n[q])) * S(-60, -8, o); new = lip + (np.minimum(plain, hh) - lip) * face; out[q] = hh + (new - hh) * side[q]
    # the first sight of it: the ridge on the left laid low between the road and the rim
    box = (x > EX - 60) & (x < EX + 1500) & (y > EY - 1500) & (y < EY + 300)
    if box.any():
        m, l, d = near(x[box], y[box], 29300, 30500); hh = out[box]; cap = 238.5 - np.clip(d - 60, 0, 700) * .012 + (hh - 245) * .12; k = S(18, 70, -l) * S(29330, 29480, m) * S(30420, 30250, m); out[box] = hh + (np.minimum(hh, cap) - hh) * k
    # the sculptures' hill, on the sun's side
    cx, cy = way.xy(HILL, -58); fx, fy = way.heading(HILL); u, v = (x - cx) * fx + (y - cy) * fy, (x - cx) * fy - (y - cy) * fx; r = np.hypot(u / 230, v / 50); q = r < 1.3
    if q.any(): top = way.high(HILL) + 10 + 2.2 * np.sin(u[q] / 38) - np.abs(u[q]) * .012; k = 1 - S(.18, 1.12, r[q]); out[q] += np.maximum(0, top - out[q]) * k
    # the creek: a bed of sand 30 m wide and two metres deep, winding across the road
    cx, cy = way.xy(CREEK); fx, fy = way.heading(CREEK); u, v = (x - cx) * fx + (y - cy) * fy, (x - cx) * fy - (y - cy) * fx; q = (np.abs(u) < 220) & (np.abs(v) < 520)
    if q.any(): c = np.abs(u[q] - bend(v[q])); lev = way.high(CREEK) - 2.4 + v[q] * -.004; k = S(27, 14, c) * S(520, 400, np.abs(v[q])); out[q] += (np.minimum(out[q], lev + .25 * np.sin(v[q] / 9) * np.sin(u[q] / 7)) - out[q]) * k
    # the old mine's knoll, right
    cx, cy = way.xy(MINE, 78); fx, fy = way.heading(MINE); u, v = (x - cx) * fx + (y - cy) * fy, (x - cx) * fy - (y - cy) * fx; r = np.hypot(u / 105, v / 58); q = r < 1.3
    if q.any(): top = way.high(MINE) + 6.5 + 1.2 * np.sin(u[q] / 17 + v[q] / 23); k = 1 - S(.45, 1.15, r[q]); out[q] += (np.maximum(top, out[q]) - out[q]) * k
    return out


bend = lambda v: 26 * np.sin(v / 105) + 9 * np.sin(v / 37 + 1) - 9 * np.sin(1)      # (the creek's windings: metres along the road, by metres across it)
if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/silverton-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    G.each(shape); G.save(NOTE)
