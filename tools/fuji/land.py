"""The land shaped by hand (ground.py lays it into the baked heights): the town on a plain that climbs with its street; the spur before the Fifth Station made broad enough for a road out, a bend and a straight on its crest."""
import numpy as np
from . import way as W
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
from scipy.spatial import cKDTree
TOWN, BACK, OUT, HOME = (0, 1330), (1330, 2440), (25340, 26385), (26385, W.END)      # metres of the ride


# side craters, beside the road above the trees: metre, metres right of the road (− left), how high the rim stands over the road there, the crater's radius, colours (body, lip)
CONES = [(20470, -112, 27, 15, '#4a2c25', '#7d3f2c'), (21560, -120, 14, 12, '#2a2322', '#5c3229'), (23290, -118, 22, 17, '#2d2524', '#6b3629'), (24130, -108, 25, 13, '#5a3126', '#8f4c33')]


class Leg:
    """one piece of the road: how far a place lies off it, at which metre, on which side, and the road's height there; past its ends it runs on straight"""
    def __init__(s, a, b, before=0, after=0):
        m = np.arange(a, b + .5, 2.); q = np.array([W.plan(v) for v in m]); h = np.array([W.ele(v) for v in m])
        for n, at, k in ((before, 0, -1), (after, -1, 1)):
            if n: i = W.idx(m[at]); u = np.arange(2, n, 2.); e = q[at] + k * u[:, None] * np.array((W.FX[i], W.FZ[i])); o = np.s_[::-1] if k < 0 else np.s_[:]; q = np.r_[e[o], q] if k < 0 else np.r_[q, e]; h = np.r_[h[0] + 0 * u, h] if k < 0 else np.r_[h, h[-1] + 0 * u]; m = np.r_[(m[0] - u)[o], m] if k < 0 else np.r_[m, m[-1] + u]
        s.m, s.q, s.h, s.t = m, q, h, cKDTree(q); d = np.gradient(q, axis=0); s.d = d / np.hypot(*d.T)[:, None]
    def __call__(s, x, z, reach):
        p = np.c_[x, z]; r, i = s.t.query(p, distance_upper_bound=reach); ok = np.isfinite(r); i = np.where(ok, i, 0); v = p - s.q[i]; return np.where(ok, r, 1e9), s.m[i], np.where(-v[:, 0] * s.d[i, 1] + v[:, 1] * s.d[i, 0] > 0, 1, -1), s.h[i]
_L = {}
def leg(k, *a): return _L[k] if k in _L else _L.setdefault(k, Leg(*a))


def shape(h, x, z):
    sh = h.shape; o = np.array(h, float).ravel(); x, z = (np.broadcast_to(v, sh).ravel() for v in (x, z)); near = (np.abs(x - W.X[0]) < 3500) & (np.abs(z - W.Z[0]) < 4500) | (np.abs(x - W.X[-1]) < 2200) & (np.abs(z - W.Z[-1]) < 2200)
    if not near.any(): return cones(o, x, z).reshape(sh)
    k = np.flatnonzero(near); X, Z, H = x[k], z[k], o[k]; base = H.copy()
    # the town: level across for 70 m on both sides, then the land's own
    r, m, sd, y = leg('town', *TOWN, 700)(X, Z, 620); w = S(1330, 1180, m); flat = 24 + 52 * w; up = y - .35 + np.maximum(r - flat, 0) * .16; lo = y - .35 - np.maximum(r - flat, 0) * .10; q = r < 600; f = S(600, 330, r) * S(-690, -480, m); H = np.where(q, H + (np.clip(H, lo, up) - H) * f, H)
    # from the town to the old road
    r, m, sd, y = leg('back', *BACK)(X, Z, 200); f = S(200, 120, r) * S(2440, 2380, m) * S(1310, 1330, m); H = np.where(r < 200, H + (np.clip(H, y - .35 - np.maximum(r - 14, 0) * .22, y - .35 + np.maximum(r - 14, 0) * .24) - H) * f, H)
    # round the spur: a slope of loose cinder below the road, a cut above it; on the crest a broad level back, open to both sides
    a, b = leg('out', *OUT)(X, Z, 420), leg('home', *HOME, 0, 100)(X, Z, 420); lo, hi = np.full(len(H), -1e9), np.full(len(H), 1e9)
    r, m, sd, y = a; q = r < 400; t = S(25340, 25420, m); fall = np.where(sd < 0, 9 + 0 * r, 9); lo = np.where(q, np.maximum(lo, y - .35 - np.maximum(r - fall, 0) * .62 - (1 - t) * 60), lo); hi = np.where(q, np.minimum(hi, y - .35 + np.maximum(r - 10, 0) * (.10 + .3 * S(25950, 25700, m)) + S(120, 260, r) * 160 + (1 - t) * 60), hi)
    r, m, sd, y = b; q = r < 400; wide = np.where(sd < 0, 42, 26) + 26 * S(26560, 26700, m); past = S(W.END + 62, W.END + 100, m); lo = np.where(q, np.maximum(lo, y - .35 - np.maximum(r - wide, 0) * .62), lo); hi = np.where(q & (past < .98), np.minimum(hi, y - .35 - .1 * S(26560, 26600, m) + np.maximum(r - 12 - 26 * S(26540, 26600, m), 0) * .05 + S(150, 300, r) * 160), hi)
    H = np.maximum(np.minimum(H, hi), lo); o[k] = H
    return cones(o, x, z).reshape(sh)


def cones(o, x, z):
    for m, d, top, rim, _, _ in CONES:
        cx, cz = W.plan(m, d); dx, dz = x - cx, z - cz; r = np.hypot(dx, dz); q = r < 190
        if not q.any(): continue
        a = np.arctan2(dz[q], dx[q]); r = r[q] * (1 + .06 * np.sin(a * 3 + m) + .04 * np.sin(a * 5 + 2)); crest = W.ele(m) + top + 1.6 * np.sin(a * 2 + m) - 2.2 * np.sin(a + .4)
        body = np.where(r > rim, crest - .60 * (r - rim) + .0012 * (r - rim) ** 2, crest - .85 * (rim - r) * np.minimum(1, r / rim + .55)); off, _, _, y = W.near(x[q], z[q]); keep = S(15, 34, off); h = o[q]; o[q] = h + (np.maximum(h, body) - h) * keep
    return o
