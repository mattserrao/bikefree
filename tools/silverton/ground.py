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
edge = lambda n: 44 + 14 * np.sin(n / 95 + .6) * S(60, 200, np.abs(n)) + 45 * np.sin(n / 330 + 1.1) * S(400, 800, np.abs(n)) + 120 * np.sin(n / 1150) * S(900, 1900, np.abs(n)) + 185 * np.exp(-((n - 205) / 62) ** 2) + 225 * np.exp(-((n + 240) / 70) ** 2)      # how far west of the road's end the ground breaks off, by metres north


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
        face = np.interp(o, [0, 4, 12, 26, 38, 70, 120, 210, 420], [0, .06, .36, .44, .62, .76, .88, .96, 1]); lip = hh + (TOP - 1.5 + 3 * S(90, 200, n[q]) - 7 * S(-150, -420, n[q]) - hh) * .9 * S(1300, 900, np.abs(n[q])) * S(-60, -8, o); new = lip + (np.minimum(plain, hh) - lip) * face; out[q] = hh + (new - hh) * side[q]
        # two flat-topped hills left standing out there, their long shadows toward the look-out
        for w0, n0, a, b, H in ((1750, 560, 170, 95, 52), (2600, -820, 260, 120, 60)): r = np.hypot((w[q] - w0) / a, (n[q] - n0) / b) + .05 * np.sin((n[q] - n0) / 21); out[q] = np.maximum(out[q], 146 + H * np.interp(r, [0, .8, .9, 1.0, 1.35, 1.9], [1, .97, .62, .48, .14, 0]))
    # the first sight of it, from km 29.5 to 29.9: a gap a kilometre long laid through the ridge on the left
    vx, vy = way.xy(29700); b = np.degrees(np.arctan2(x - vx, y - vy)) % 360; d = np.hypot(x - vx, y - vy); box = (d < 2300) & (b > 225) & (b < 292)
    if box.any():
        _, l, r = near(x[box], y[box], 29000, way.END); hh, dd = out[box], d[box]; cap = 240.5 - .016 * dd + (hh - 240) * .06; k = S(16, 70, r) * S(228, 243, b[box]) * S(291, 278, b[box]) * S(20, 80, dd) * S(2250, 1700, dd); out[box] = hh + (np.minimum(hh, cap) - hh) * k
    # Argent Street's level bench: the shops' floors and the footpath lie at the road's height, the hillside begins behind them; the same for the west end's corner
    for m0, m1 in ((-26, 612), (2012, 2110)):
        bx, by = way.xy((m0 + m1) / 2); box = np.hypot(x - bx, y - by) < (m1 - m0) / 2 + 110
        if not box.any(): continue
        m, l, r = near(x[box], y[box], max(0, m0 - 40), m1 + 40); hh = out[box]; ms = np.arange(0, 2201, 5.); road = np.interp(m, ms, [way.high(v) for v in ms]); k = S(46, 29, np.abs(l)) * S(m1 + 28, m1 - 27, m) * S(m0 - 28, m0 + 10, m) * (r < 60); out[box] = hh + (road - .12 - hh) * k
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
