#!/usr/bin/env python3
"""[letras treatment, 23 Dec 2026] The land beside the road shaped by hand, in the baked ground: green banks where the raw heights stood as bare walls 30 to 90 m high right beside the road
(the height data smears this narrow ridge; the crumpled rock came from there), a spike of rock at km 31.7 taken off, the hummock behind the finish cut down so that the pass looks at the Ruiz, true rock cuts kept at four places, and a level shelf for every farm, stall and look-out.
Run once after tools/build_terrain_grid.py letras (it refuses a second time):   python3 tools/letras/ground.py"""
import os, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from letras import way, SHELVES, CUTS, BROOK, FALLS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/letras/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
M = np.arange(0, way.END, 10.); P = np.array([way.xy(m) for m in M]); Z = np.array([way.high(m) for m in M]); T = cKDTree(P); FX = np.array([way.heading(m) for m in M])
ROCK = np.zeros(len(M))
for a, b in CUTS: ROCK = np.maximum(ROCK, S(a - 60, a, M) * S(b + 60, b, M))
REACH = 175


def cap(d, rock):      # how far above the road the ground may stand at d metres from it: a grassy bank, steeper farther back
    soft = np.interp(d, [0, 7, 14, 34, 70, 120, 175], [0, .4, 4.2, 18, 47, 104, 190]); hard = np.interp(d, [0, 7, 12, 34, 70, 120, 175], [0, .8, 13, 42, 75, 130, 210]); return soft + (hard - soft) * rock
def floor(d): return -np.interp(d, [0, 8, 14, 34, 70, 120, 175], [.1, .3, 3.0, 17, 48, 110, 200])


def shape(h, la, lo):
    x, y = (lo - way.L[0][1]) * way.KX, (la - way.L[0][0]) * way.KY; out = h.copy(); d0, k0 = T.query(np.c_[x.ravel(), y.ravel()], distance_upper_bound=REACH); q = np.isfinite(d0)
    if not q.any(): return out
    X, Y, H = x.ravel()[q], y.ravel()[q], h.ravel()[q]; d, k = T.query(np.c_[X, Y], k=46, distance_upper_bound=REACH); ok = np.isfinite(d); k = np.where(ok, k, 0); d = np.where(ok, d, 0)
    up = np.where(ok, Z[k] + cap(d, ROCK[k]), 1e9).min(1); lo_ = np.where(ok, Z[k] + floor(d), -1e9).max(1); wob = 1.3 * np.sin(X / 23 + Y / 41) + .9 * np.sin(Y / 17 - X / 60); near = d[:, 0]
    soft = lambda v, lim: np.where(v > lim, lim + (v - lim) * .10, v)      # (a tenth of what is too much stays, so that the banks keep their folds)
    new = soft(H, up + wob * S(9, 30, near))
    ex, ey = way.xy(way.END); r = np.hypot(X - ex, Y - ey); off = np.abs((np.degrees(np.arctan2(X - ex, Y - ey)) - 182 + 180) % 360 - 180); k_ = S(82, 58, off) * S(190, 130, r)      # the hummock behind the line, which hid the Ruiz from the finish
    hx, hy = way.heading(way.END); u_, v_ = (X - ex) * hx + (Y - ey) * hy, (X - ex) * hy - (Y - ey) * hx; k_ = np.maximum(k_, S(24, 13, np.abs(v_)) * S(-6, 2, u_) * S(104, 74, u_))      # (and level ground where the road goes on)
    new += (np.minimum(new, way.high(way.END) + .2 - .035 * r) - new) * k_; new = np.maximum(new, lo_)
    # the Santa Helena's ravine under its bridge, km 8.54
    cx, cy = way.xy(BROOK); fx, fy = way.heading(BROOK); u, v = (X - cx) * fx + (Y - cy) * fy, (X - cx) * fy - (Y - cy) * fx; q_ = (np.abs(u) < 40) & (np.abs(v) < 190); c = np.abs(u[q_] - 5 * np.sin(v[q_] / 26)); bed = way.high(BROOK) - 7.5 - .05 * v[q_]; new[q_] += (np.minimum(new[q_], bed + np.maximum(0, c - 5) * .75) - new[q_]) * S(190, 120, np.abs(v[q_])) * S(34, 24, c)
    # the shelves: level ground at the road's height (rise: metres above it), from the road's edge to `deep`
    for m, side, half, deep, rise in SHELVES:
        cx, cy = way.xy(m); fx, fy = way.heading(m); u, v = (X - cx) * fx + (Y - cy) * fy, ((X - cx) * fy - (Y - cy) * fx) * (1 if side == 'right' else -1); box = (np.abs(u) < half + 45) & (v > -6) & (v < deep + 45)
        if not box.any(): continue
        # (measured from the road itself, so that a shelf follows its bend; ground that belongs to another stretch of the road is left alone)
        ms = np.arange(max(0, m - half - 40), min(way.END, m + half + 40), 5.); Q = np.array([way.xy(a) for a in ms]); t2 = cKDTree(Q); dd, kk = t2.query(np.c_[X[box], Y[box]]); mm = ms[kk]; mine = np.abs(M[k[box, 0]] - mm) < 60
        lev = np.array([way.high(a) for a in ms])[kk]; mid = way.high(m); lev = lev + (mid - lev) * S(7, 13, dd) * .92 + rise * S(6, 16, dd); w = S(half + 26, half, np.abs(mm - m)) * S(deep + 22, deep, dd) * mine * (v[box] > -2); new[box] += (lev - .12 - new[box]) * w
    # the hill each small fall comes out of: as high as its rock a little behind it, so that the rock never stands alone
    for m, side in FALLS:
        cx, cy = way.xy(m); fx, fy = way.heading(m); sg = 1 if side == 'right' else -1; u, v = (X - cx) * fx + (Y - cy) * fy, ((X - cx) * fy - (Y - cy) * fx) * sg; b = (np.abs(u) < 75) & (v > 14) & (v < 175); want = way.high(m) + 27 * S(15, 36, v[b]) * S(75, 24, np.abs(u[b])) * S(175, 90, v[b]); new[b] = np.where(v[b] > 15, np.maximum(new[b], want), new[b])
    # a shallow bowl for the tarn at km 35.44, so that its water lies lower than the grass
    cx, cy = way.xy(35440, 20); fx, fy = way.heading(35440); new -= .5 * S(15, 8, np.hypot(((X - cx) * fx + (Y - cy) * fy) / 1.6, (X - cx) * fy - (Y - cy) * fx))
    o = out.ravel(); o[np.flatnonzero(q)] = new; return o.reshape(h.shape)


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/letras-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    G.each(shape); G.save(NOTE)
