#!/usr/bin/env python3
"""Shapes the land, each time from main's own file: the falling side of every leg of the climb cut back to its wall's foot, a platform at the outside of every bend, level ground for the town and the resort, the road's bed.
  python3 tools/alpedhuez/ground.py      → routes/scenes/alpedhuez-terrain.grid.bin.gz; then tools/alpedhuez_scenes.py"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alpedhuez import plan, way
from citylib.grid_edit import Grid
from scipy.spatial import cKDTree
ROOT = way.ROOT; NOTE = 'tools/alpedhuez/ground.py'; RAW = '30cafd62b'; K, KX = way.K, way.KX; GRID = 'routes/scenes/alpedhuez-terrain.grid.bin.gz'; STEP = way.STEP
if __name__ == '__main__': open(os.path.join(ROOT, GRID), 'wb').write(subprocess.check_output(['git', '-C', ROOT, 'show', f'{RAW}:{GRID}']))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); M = np.arange(len(way.A)) * STEP; T = cKDTree(way.XY)
UP = np.array([way.side_up(m) if plan.CLIMB[0] - 60 < m < plan.CLIMB[1] + 60 else 0. for m in M]); SEAT = (M, way.A[:, 2] - .14); A0, B0 = plan.CLIMB
# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = [(m - h - 4, m + h + 4, *((3, o + 3) if sd == 'right' else (-o - 3, -3)), -.10, 9) for m, sd, h, o in plan.BAYS] + [(plan.TOWN[0], plan.TOWN[1], -34, 34, -.12, 40), (125200, 125930, -26, 26, -.12, 26), (126000, 126930, -32, 32, -.12, 34)]
PADS = [(*q, S_) for *q, S_ in PADS]


def near(x, y):
    d, i = T.query(np.c_[x.ravel(), y.ravel()], workers=-1); r = way.A[i]; v = np.c_[x.ravel(), y.ravel()] - way.XY[i]; q = lambda a: a.reshape(x.shape); return q(d), q(i * STEP), q(v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4]), q(r[:, 2])


_E = np.min([S(plan.WIDE.get(n, (0, 0))[1] + 10, plan.WIDE.get(n, (0, 0))[1] + 50, np.abs(M - b)) for n, b in plan.AT.items()], 0); _EASE = lambda m: np.interp(m, M, _E)      # (towards a bend the cut runs out: there a grass bank rises to the platform, no teeth of land through the wall)
DEEP = lambda m: (6.4 + 1.5 * np.sin(m / 190.)) * S(A0, A0 + 80, m) * (1 - S(B0 - 90, B0, m)) * _EASE(m)
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot, never lower than the leg below's own bank (as tools/transfagarasan/ground.py)"""
    out = h.copy(); on = (r < 32) & (m > A0 - 20) & (m < B0 + 20); p = np.c_[x[on], y[on]]
    if not len(p): return out
    d, i = T.query(p, k=48, distance_upper_bound=30, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * STEP); fall = (right * UP[i] < 0) & ok & (np.abs(right) > d * .82) & (deep > .5)
    want = np.where(fall, A[..., 2] - deep - .35 * np.maximum(0, d - 8), 1e9); k = S(.4, 3.6, d) * S(30, 19, d); g = h[on]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[on] + .10 * np.maximum(0, r[on] - 7); own = np.take_along_axis(fall, np.zeros((len(p), 1), int), 1)[:, 0]
    out[on] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


_P = []
for a, b, r0, r1, up, slope in PADS: P = np.arange(a - 40, b + 41, 4.); Q = np.array([way.row(np.clip(s, 0, way.END)) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; _P.append((a, b, r0, r1, up, slope, P, Q, X, cKDTree(X)))
def pads(h, x, y, r, m):
    for a, b, r0, r1, up, slope, P, Q, X, t in _P:
        box = (x > X[:, 0].min() - 90) & (x < X[:, 0].max() + 90) & (y > X[:, 1].min() - 90) & (y < X[:, 1].max() + 90)
        if not box.any(): continue
        f = np.c_[x[box], y[box]]; i = t.query(f, workers=-1)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]; off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0))
        k = S(slope, 0, off) * np.where((m[box] < a - 6) | (m[box] > b + 6), S(20, 30, r[box]), 1); h = h.copy(); h[box] = h[box] * (1 - k) + (Q[i, 2] + up) * k
    return h


def gorge(h, x, y, r, m, side, road):
    """the Souloise gorge: on the hill's side the rock stands straight up beside the road, across the stream a second wall; they close in, open, close in again"""
    A, B = plan.GORGE; on = S(A - 90, A + 60, m) * S(B + 110, B - 40, m); tun = np.abs(m - 41579) < 46; near_ = 8.2 + 2.4 * np.sin(m / 97.) + 1.6 * np.sin(m / 41.); tall = 46 + 14 * np.sin(m / 130.); s = np.where(m < 42730, side, -side); u = r - near_
    wall = road + np.minimum(np.maximum(0, u) * 2.6, tall) + np.maximum(0, u - 24) * .35; hill = np.where((s > 0) & (u > 0), np.maximum(h, wall) * S(120, 60, r) + h * (1 - S(120, 60, r)), h)
    v = r - (27 + 4 * np.sin(m / 73.)); far = road - 3 + np.minimum(np.maximum(0, v) * 2.4, tall * .85); hill = np.where((s < 0) & (v > 0) & (m < 42730), np.maximum(hill, far) * S(130, 70, r) + hill * (1 - S(130, 70, r)), hill)
    bed = np.where((s < 0) & (m < 42730), np.minimum(hill, road - 1.0 - 2.4 * S(8, 13, r)) * 1.0, hill); hill = np.where((s < 0) & (r < 27) & (m < 42730), h + (np.maximum(bed, road - 4.2) - h), hill)
    return h + (hill - h) * on * S(5.4, 8.5, r) * np.where(tun, 0, 1)


LO_X, LO_Y, HI_X, HI_Y = (lambda q: (*(q.min(0) - 900), *(q.max(0) + 900)))(way.XY[M > 110400]); G_ = (lambda q: (*(q.min(0) - 200), *(q.max(0) + 200)))(way.XY[(M > plan.GORGE[0]) & (M < plan.GORGE[1])])
def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K
    if not (x.max() < G_[0] or x.min() > G_[2] or y.max() < G_[1] or y.min() > G_[3]): r, m, side, road = near(x, y); h = gorge(h, x, y, r, m, side, road)
    if x.max() < LO_X or x.min() > HI_X or y.max() < LO_Y or y.min() > HI_Y: return h
    r, m, side, road = near(x, y); h = terraces(h, x, y, r, m, road); h = pads(h, x, y, r, m); climb = (m > 110900) & ~((m > 123428) & (m < 123454)) & ~((m > 125436) & (m < 125490))
    return h + (np.interp(m, *SEAT) - h) * np.where(climb, S(13.5, 5.2, r), 0) * np.where((m > A0) & (m < B0) & (side * np.interp(m, M, UP) < 0), S(6.4, 5.2, r), 1)


if __name__ == '__main__': G = Grid(os.path.join(ROOT, GRID)); G.each(shape); G.save(NOTE)
