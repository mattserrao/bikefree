#!/usr/bin/env python3
"""The land of the Angliru, shaped once from main's own grid (tools/relief.py first takes the drawn ribs off it): no sheer earth banks in the valley, the Cueña a ledge with its falling side let down, the lines of sight to it and down from it kept clear, level ground for the meadow and the finish, the rim behind the line let down so that the ride ends over the cloud.
Run after  python3 tools/relief.py angliru  (it refuses a second time):   python3 tools/angliru/ground.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from angliru import plan as P, way as W
from citylib.grid_edit import Grid
from paine.ground import noise
PATH = os.path.join(W.ROOT, W.GRID); NOTE = 'tools/angliru/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def zone(m, a, b, e): return S(a - e, a, m) * S(b + e, b, m)


def pads(h, x, z, m):
    for a, b, r0, r1, up, slope in P.PADS:
        X, Z = W.plan((a + b) / 2); near = np.hypot(x - X, z - Z) < (b - a) / 2 + max(-r0, r1) + slope + 25
        if not near.any(): continue
        i = np.arange(max(0, int(a) - 40), min(len(W.M), int(b) + 41)); j = i[cKDTree(np.c_[W.X[i], W.Z[i]]).query(np.c_[x[near], z[near]])[1]]; vx, vz = x[near] - W.X[j], z[near] - W.Z[j]; right = -vx * W.FZ[j] + vz * W.FX[j]; u = j + vx * W.FX[j] + vz * W.FZ[j]
        off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - u, u - b), 0)); k = S(slope, 0, off); g = h[near]; h[near] = g + (W.Y[j] + up - g) * k
    return h


def fan(h, x, z, r):
    """nothing of the land stands between an eye on the road and the stretch it looks at; the road's own strip stays"""
    for (q, up), (a, b) in P.EYES:
        ex, ez = W.plan(q); ey = W.ele(q) + up; near = np.hypot(x - ex, z - ez) < 1500
        if not near.any(): continue
        T = np.array([(*W.plan(m), W.ele(m) + .6) for m in range(a, b, 14)]); vx, vz = x[near] - ex, z[near] - ez; d = np.hypot(vx, vz); g = h[near]; cap = np.full(d.shape, 1e9)
        for tx, tz, ty in T:
            L = math.hypot(tx - ex, tz - ez)
            if L < 60: continue
            ux, uz = (tx - ex) / L, (tz - ez) / L; t = vx * ux + vz * uz; off = np.abs(vx * uz - vz * ux); line = ey + (ty - ey) * t / L - .9 + .45 * np.maximum(0, off - 9); ok = (t > 14) & (t < L - 8) & (off < 40); cap = np.where(ok, np.minimum(cap, line), cap)
        k = S(8, 16, r[near]); h[near] = g + (np.maximum(np.minimum(g, cap), g - 9) - g) * k      # (never more than nine metres: a deeper cut would be a pit)
    return h


def brook(h, x, z, r):
    q = P.brook(); X = np.c_[x.ravel(), z.ravel()]; d, i = cKDTree(q[:, :2]).query(X); d, half, y = d.reshape(h.shape), q[i, 2].reshape(h.shape), q[i, 3].reshape(h.shape)
    cut = y - .55 + np.maximum(0, d - half - .5) * .45; k = S(34, 20, d) * S(4.5, 8.5, r); h = h + (np.minimum(h, cut) - h) * k; low = y - .6; k = S(half + 8, half + 1, d) * S(6, 10, r); return np.maximum(h, h + (low - h) * k * (h < low))


def rim(h, x, z, r):
    a0, a1, up, down = P.RIM; X, Z = W.plan(W.END); Y = W.ele(W.END); v = np.degrees(np.arctan2(x - X, -(z - Z))); d = np.hypot(x - X, z - Z); w = S(a0 - 13, a0, v) * S(a1 + 13, a1, v) * S(45, 120, d) * S(2600, 1500, d) * S(11, 34, r)
    cap = Y + up - d * math.tan(math.radians(down)) - 2 - 1.6 * noise(x, z, 70, 8); return h + (np.minimum(h, np.maximum(cap, h - 46)) - h) * w


def shape(h, la, lo):
    x, z = (lo - W.LO) * W.KX, (W.LA - la) * W.K; r, m, side, road = W.near(x, z); up = side == np.where(np.array(RISE)[np.clip(m.astype(int), 0, len(RISE) - 1)] > 0, 1, -1); h = rim(h, x, z, r)
    if r.min() > 260: return fan(h, x, z, r) if r.min() < 900 else h
    # ---- the valley: grass runs up from the verge, no bare banks
    cap = road + .5 + np.interp(r, [0, 7, 14, 40, 90], [0, 0, 2.6, 13, 34]) * (1 + .16 * noise(x, z, 60, 3)); k = S(95, 45, r) * zone(m, 560, 8900, 60); h = h + (np.minimum(h, cap) - h) * k * .9
    # ---- the meadows above the cloud, the same a little steeper
    cap = road + .5 + np.interp(r, [0, 7, 14, 40, 90], [0, .2, 4.0, 19, 46]) * (1 + .2 * noise(x, z, 50, 5)); k = S(95, 45, r) * zone(m, 8960, 10290, 40); h = h + (np.minimum(h, cap) - h) * k * .8
    # ---- the Cueña: its left side falls away from four metres out, so that the eye goes down over it
    a, b = P.CUENA; k = zone(m, a + 14, b + 60, 24) * (side < 0) * S(60, 24, r); low = road - np.interp(r, [0, 4.2, 8, 16, 30, 60], [0, .15, 2.4, 7.4, 16, 32]); h = h + (np.minimum(h, low) - h) * k
    h = brook(h, x, z, r); h = fan(h, x, z, r); h = pads(h, x, z, m)
    return h + (road - .13 - h) * S(8.6, 4.4, r)      # (and last the road's own bed)


RISE = None
def main():
    global RISE
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: run tools/relief.py angliru first'
    f = W.sampler(G); q = 15.; RISE = ndimage.gaussian_filter1d(f(W.X - W.FZ * q, W.Z + W.FX * q) - f(W.X + W.FZ * q, W.Z - W.FX * q), 7).tolist()
    G.each(lambda h, la, lo: shape(np.array(h, float), *(np.broadcast_to(v, np.shape(h)).copy() for v in (la, lo)))); G.save(NOTE)


if __name__ == '__main__': main()
