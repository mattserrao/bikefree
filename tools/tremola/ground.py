#!/usr/bin/env python3
"""Shapes the land once: one even slope under the twenty-four bends, each leg's falling side cut back to its wall's foot; the lakes on the pass; Pizzo Lucendro beyond them; level ground where houses and people stand.
  python3 tools/tremola/ground.py      (starts from the land as it was before this treatment every time: git show BASE:…)"""
import base64, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy import ndimage
from scipy.spatial import cKDTree
from citylib.grid_edit import Grid
from tremola import lucendro as G, plan, way
NOTE = 'tools/tremola/ground.py'; BASE = 'db590b8754817f0266eae62ab673e4e6296fa07c'; K, KX = way.K, way.KX; F_GRID, F_FAR = 'routes/scenes/tremola-terrain.grid.bin.gz', 'routes/scenes/tremola-far.json'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
TREE = cKDTree(way.XY); M = np.arange(len(way.A)) * way.STEP; IN = (M >= plan.STACK[0]) & (M <= plan.STACK[1]); LEGS = cKDTree(way.XY[IN]); LZ = way.A[IN, 2]
SIDE = None      # (which side of each metre the hill is on: +1 right)


def near(x, y):
    p = np.c_[x.ravel(), y.ravel()]; d, i = TREE.query(p, workers=-1); r = way.A[i]; v = p - way.XY[i]; side = np.where(v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4] > 0, 1, -1); q = lambda a: a.reshape(x.shape); return q(d), q(i * way.STEP), q(side), q(r[:, 2])


def hill(m):
    """in the stack the next leg up tells where the hill is: the side where the road comes by again, higher"""
    p = way.XY[int(m / way.STEP)]; k = IN & (np.abs(M - m) > 25) & (M > m) & (M < m + 330); r = way.row(m); v = way.XY[k] - p; right = v[:, 0] * r[3] - v[:, 1] * r[4]; w = np.exp(-np.hypot(*v.T) / 40); return 1. if (right * w).sum() > 0 else -1.


def slope(h, x, y):
    """the ground between the legs: from leg to leg, as if a cloth lay over the road; easing out into the mountain"""
    n = (x > -3150) & (x < -2150) & (y > 1200) & (y < 2430)
    if not n.any(): return h
    p = np.c_[x[n], y[n]]; d, i = LEGS.query(p, k=90, workers=-1); w = 1 / (d ** 2 + 6.) ** 1.6; z = (w * LZ[i]).sum(1) / w.sum(1); k = S(150, 34, d[:, 0]); g = h[n]; h[n] = g + (z - g) * k; return h


def lakes(h, x, y, r, road):
    for level, C in plan.LAKES.values():
        d = np.min([np.hypot(x - a, y - b) - c for a, b, c in C], 0); n = d < 90
        if not n.any(): continue
        into = np.minimum(-d[n], (r[n] - plan.SHORE) * .9); bed = level - np.minimum(9, .5 + np.maximum(into, 0) * .42); bank = level + .35 + np.maximum(-into, 0) * .11; g = h[n]; want = np.where(into > 0, bed, np.minimum(np.maximum(g, level + .5), np.maximum(bank, 0)))
        h[n] = g + (want - g) * S(80, 26, d[n]) * S(5.5, plan.SHORE - 2, r[n])
    return h


def mountain(h, x, y):
    a, b = G.local(x, y); B = G.BOX; m = (a > B[0]) & (a < B[1]) & (b > B[2]) & (b < B[3])
    if m.any():
        X, Y, H, *_ = G.shape.heights(); q = ndimage.gaussian_filter(H, 4) - 45 - 60 * S(.8, 1.6, ndimage.gaussian_filter(np.hypot(*np.gradient(H, G.CELL)), 3)); h[m] = np.maximum(h[m], ndimage.map_coordinates(q, [(b[m] - B[2]) / G.CELL, (a[m] - B[0]) / G.CELL], order=1, cval=-1e9))
    return h


def gate(h, x, y):
    """past the finish: the ridges between the pass and the mountain let down below its foot"""
    ex, ey = way.xy(way.END); u, v = x - ex, y - ey; r = np.hypot(u, v); b = (np.degrees(np.arctan2(u, v)) - G.BEARING + 180) % 360 - 180; w = S(33, 19, np.abs(b)) * S(30, 120, r) * S(G.FAR - 700, G.FAR - 1500, r); lid = way.h(way.END) + 1.5 + np.maximum(0, r - 420) * .05
    return h + (np.minimum(h, lid) - h) * w


# how far under the road the land lies at its wall's foot
DEEP = lambda m: (5.4 + 1.3 * np.sin(m / 97.)) * S(7625, 7690, m) * S(10690, 10620, m)
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot; never lower than the bank of the leg below (as tools/furka/ground.py)"""
    n = (r < 34) & (m > 7560) & (m < 10760); p = np.c_[x[n], y[n]]
    if not len(p): return h
    d, i = TREE.query(p, k=64, distance_upper_bound=32, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * way.STEP); fall = (right * SIDE[i] < 0) & ok & (deep > .1) & (np.abs(v[..., 0] * A[..., 4] + v[..., 1] * A[..., 3]) < 6)
    want = np.where(fall, A[..., 2] - deep - .16 * np.maximum(0, d - 8), 1e9); k = S(2.2, 4.4, d) * S(32, 20, d); g = h[n]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[n] + .10 * np.maximum(0, r[n] - 5); own = np.any(fall & (d < r[n][:, None] + .5), 1)
    h[n] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return h


# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = [(-6, 700, -19, 19, -.12, 14), (5330, 5480, -26, 26, -.12, 14), (6930, 6990, -22, -3, -.12, 9), (11700, 11830, 3, 26, -.12, 14)]
def pads(h, x, y, r, m):
    for a, b, r0, r1, up, slope_ in PADS:
        cx, cy = way.xy(max(0, (a + b) / 2)); n = np.hypot(x - cx, y - cy) < (b - a) / 2 + max(-r0, r1) + slope_ + 25
        if not n.any(): continue
        P = np.arange(max(0, a - 40), min(way.END, b + 41), 2.); Q = np.array([way.row(s) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; f = np.c_[x[n], y[n]]; i = cKDTree(X).query(f)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]; fore = v[:, 0] * Q[i, 4] + v[:, 1] * Q[i, 3]; u = P[i] + fore
        off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - u, u - b), 0)); k = S(slope_, 0, off); h[n] = h[n] * (1 - k) + (Q[i, 2] + up) * k
    hx, hy, _ = plan.HOSPICE; d = np.hypot(x - hx, y - hy); k = S(46, 28, d); return h + (way.h(way.END) - .1 - h) * k


def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K; h = h.astype(float).copy(); r, m, side, road = near(x, y)
    h = slope(h, x, y); g = mountain(gate(h.copy(), x, y), x, y); h = h + (g - h) * S(11, 40, r); h = pads(h, x, y, r, m); h = lakes(h, x, y, r, road); h = h + (road - .14 - h) * S(15.5, 9., r); return terraces(h, x, y, r, m, road)


def waters(H):
    """the lakes' picture: the new shores drawn into it"""
    L = H['lakes']; v = L['rle']; a = np.concatenate([np.full(v[k + 1], v[k], np.int32) for k in range(0, len(v), 2)]).reshape(L['ny'], L['nx']); J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = H['north'] - J / (L['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + I / (L['nx'] - 1) * (H['east'] - H['west']); x, y = (lo - way.LO0) * KX, (la - way.LA0) * K; r = near(x, y)[0]
    old = [q['id'] for q in L['list'] if q.get('name') in plan.LAKES or np.hypot(*(np.array(way.xy(way.END)) - ((q['lon'] - way.LO0) * KX, (q['lat'] - way.LA0) * K))) < 6000]; a[np.isin(a, old)] = 0; L['list'] = [q for q in L['list'] if q['id'] not in old]
    for name, (level, C) in plan.LAKES.items():
        d = np.min([np.hypot(x - p, y - q) - c for p, q, c in C], 0); wet = (d < 16) & (r > plan.SHORE - 5); i = max([q['id'] for q in L['list']] + [0]) + 1; a[wet] = i; cx, cy = C[0][:2]; q = way.ll(cx, cy); L['list'].append({'id': i, 'level': round(level, 2), 'areaHa': round(float(wet.sum()) * L['cellM'] ** 2 / 1e4, 1), 'lat': round(q[0], 5), 'lon': round(q[1], 5), 'name': name})
    f = a.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; L['rle'] = [int(q) for p, e in zip(cut[:-1], cut[1:]) for q in (f[p], e - p)]; print('lakes', L['list'])


if __name__ == '__main__':
    raw = {}
    for f in (F_GRID, F_FAR): raw[f] = subprocess.run(['git', 'show', f'{BASE}:{f}'], cwd=way.ROOT, capture_output=True, check=True).stdout; open(os.path.join(way.ROOT, f), 'wb').write(raw[f])
    SIDE = np.array([hill(m) if a else 0. for m, a in zip(M, IN)])
    F = json.loads(raw[F_FAR]); n, c = F['n'], F['cellM']; a = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]; la0, lo0 = F['center']; lat = la0 - (J - (n - 1) / 2) * c / K; lon = lo0 + (I - (n - 1) / 2) * c / (K * math.cos(math.radians(la0))); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K
    b = mountain(gate(a.copy(), x, y), x, y); F['h'] = base64.b64encode(np.round(b - F['base']).astype('<i2').tobytes()).decode(); F['edits'] = [NOTE]; json.dump(F, open(os.path.join(way.ROOT, F_FAR), 'w'), separators=(',', ':')); print('far land', a.max(), '→', b.max())
    q = Grid(os.path.join(way.ROOT, F_GRID)); q.each(shape); waters(q.H); q.save(NOTE)
