#!/usr/bin/env python3
"""Shapes the land once: the bed of the Rhone Glacier and its moraines, the Galenstock beyond the pass, the falling side of the bends cut back to their walls' foot, level ground where houses and people stand.
  python3 tools/furka/ground.py      (starts from main's own files every time: git show origin/main:…)"""
import base64, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy import ndimage
from scipy.spatial import cKDTree
from citylib.grid_edit import Grid
from furka import galenstock as G, ice, plan, way
NOTE = 'tools/furka/ground.py'; K, KX = way.K, way.KX; F_GRID, F_FAR = 'routes/scenes/furka-terrain.grid.bin.gz', 'routes/scenes/furka-far.json'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
TREE = cKDTree(way.XY); UPHILL = None


def near(x, y):
    p = np.c_[x.ravel(), y.ravel()]; d, i = TREE.query(p, workers=-1); r = way.A[i]; v = p - way.XY[i]; side = np.where(v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4] > 0, 1, -1); q = lambda a: a.reshape(x.shape); return q(d), q(i * way.STEP), q(side), q(r[:, 2])


def glacier(h, x, y):
    for n in plan.ICE:
        P = np.array(plan.ICE[n]); m = (x > (P[:, 0] - P[:, 2]).min() - 420) & (x < (P[:, 0] + P[:, 2]).max() + 420) & (y > P[-1, 1] - 420) & (y < P[0, 1] + 60)
        if not m.any(): continue
        top, into = ice.surface(n, x[m], y[m]); g = h[m]; big = n != 'Lappen'; edge_ = plan.FOOT[n] + .6
        bed = top - np.minimum(26, 1.5 + np.maximum(into, 0) * .45) if big else np.minimum(top - 8, edge_ + np.maximum(into - 16, 0) * .9); out = np.maximum(-into, 0); edge = top - 3. if big else np.full(top.shape, plan.FOOT[n] + .6)
        low, high = edge - np.maximum(0, out - (0 if big else 18)) * (.62 if big else .55), edge + (3 if big else .4) + np.maximum(0, out - (0 if big else 26)) * (.95 if big else .6)      # outside: moraine heaped up to it where the land lies lower, the valley's side cut back where it stands over it
        want = np.where(into > 0, bed, np.clip(g, low, high)); k = S(400, 300, out) * (into > -900); h[m] = g + (want - g) * k
    return h


def mountain(h, x, y):
    a, b = G.local(x, y); B = G.BOX; m = (a > B[0]) & (a < B[1]) & (b > B[2]) & (b < B[3])
    if m.any():
        X, Y, H, *_ = G.shape.heights(); q = ndimage.gaussian_filter(H, 4) - 45 - 60 * S(.8, 1.6, ndimage.gaussian_filter(np.hypot(*np.gradient(H, G.CELL)), 3)); h[m] = np.maximum(h[m], ndimage.map_coordinates(q, [(b[m] - B[2]) / G.CELL, (a[m] - B[0]) / G.CELL], order=1, cval=-1e9))
    return h


def gate(h, x, y):
    """past the finish: the ridges between the pass and the mountain let down to two degrees over the eye"""
    e = way.row(way.END); ex, ey = way.xy(way.END); u, v = x - ex, y - ey; r = np.hypot(u, v); b = (np.degrees(np.arctan2(u, v)) - G.BEARING + 180) % 360 - 180; w = S(34, 17, np.abs(b)) * S(20, 90, r) * S(G.FAR - 900, G.FAR - 1700, r); lid = e[2] - .4 - np.minimum(r, 700) * .05 + np.maximum(0, r - 900) * .055
    return h + (np.minimum(h, lid) - h) * w


# how far under the road the land lies at its wall's foot
DEEP = lambda m: 4.6 * S(6880, 6960, m) * S(8900, 8820, m) + (6.2 + 1.8 * np.sin(m / 170.)) * S(11080, 11180, m) * S(14760, 14640, m)
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot; never lower than the bank of the leg below (as tools/stelvio/ground.py)"""
    n = (r < 34) & (((m > 6800) & (m < 8950)) | ((m > 11000) & (m < 14800))); p = np.c_[x[n], y[n]]
    if not len(p): return h
    d, i = TREE.query(p, k=48, distance_upper_bound=32, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * way.STEP); fall = (right * UPHILL[i] < 0) & ok & (deep > .1) & (np.abs(v[..., 0] * A[..., 4] + v[..., 1] * A[..., 3]) < 6)
    want = np.where(fall, A[..., 2] - deep - .35 * np.maximum(0, d - 8), 1e9); k = S(4.2, 7.5, d) * S(32, 20, d); g = h[n]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[n] + .10 * np.maximum(0, r[n] - 5); own = np.any(fall & (d < r[n][:, None] + .5), 1)
    h[n] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return h


# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = []
def pads(h, x, y, r, m):
    for a, b, r0, r1, up, slope in PADS:
        cx, cy = way.xy((a + b) / 2); n = np.hypot(x - cx, y - cy) < (b - a) / 2 + max(-r0, r1) + slope + 25
        if not n.any(): continue
        P = np.arange(a - 40, b + 41, 2.); Q = np.array([way.row(s) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; f = np.c_[x[n], y[n]]; i = cKDTree(X).query(f)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]
        off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0)); k = S(slope, 0, off) * np.where((m[n] < a - 6) | (m[n] > b + 6), S(20, 30, r[n]), 1); h[n] = h[n] * (1 - k) + (Q[i, 2] + up) * k
    return h


def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K; h = h.astype(float).copy(); r, m, side, road = near(x, y)
    g = gate(glacier(h.copy(), x, y), x, y); g = mountain(g, x, y); h = h + (g - h) * S(11, 26, r); h = h + (road - .14 - h) * S(15.5, 9., r)
    return pads(terraces(h, x, y, r, m, road), x, y, r, m)


if __name__ == '__main__':
    raw = {}
    for f in (F_GRID, F_FAR): raw[f] = subprocess.run(['git', 'show', f'origin/main:{f}'], cwd=way.ROOT, capture_output=True, check=True).stdout; open(os.path.join(way.ROOT, f), 'wb').write(raw[f])
    UPHILL = np.array([way.side_up(m) for m in np.arange(len(way.A)) * way.STEP])
    F = json.loads(raw[F_FAR]); n, c = F['n'], F['cellM']; a = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]; la0, lo0 = F['center']; lat = la0 - (J - (n - 1) / 2) * c / K; lon = lo0 + (I - (n - 1) / 2) * c / (K * math.cos(math.radians(la0))); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K
    b = mountain(gate(glacier(a.copy(), x, y), x, y), x, y); F['h'] = base64.b64encode(np.round(b - F['base']).astype('<i2').tobytes()).decode(); F['edits'] = [NOTE]; json.dump(F, open(os.path.join(way.ROOT, F_FAR), 'w'), separators=(',', ':')); print('far land', a.max(), '→', b.max())
    q = Grid(os.path.join(way.ROOT, F_GRID)); q.each(shape); q.save(NOTE)
