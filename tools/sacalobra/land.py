"""The land of Sa Calobra shaped by hand, on the plan (metres east and south of the route's middle: way.py). ground.py bakes it.
Everything goes down with the road (line.py), and with it: the bank between the first bend and the water, so that the cove lies open; level ground for the port, the gap, the café; the falling side of the stacked bends cut back to the foot of their walls; the bank before the knot."""
import math
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from . import way as W
from .line import DROP
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

COVE = (0, 215)                     # the stretch beside the water
STACK = [(5930, 7060), (7180, 9200), (9205, 9355), (9524, 9700)]      # where the legs lie one over another, held by walls (snake.py, knot.py)
GAP = 2240
ISLET = (-452., -1492.)              # the arch of rock in the cove's mouth
HORN = (-21.4, 6.2, 10.5)           # the rock inside the knot's loop: metres right of km 9.43, how wide, how high
# level ground beside the road: from, to, metres right of it from, to, how far over the road, how wide its slope
PADS = [(-10, 96, -34, 14, -.12, 10), (GAP - 46, GAP + 46, -19, 9, -.12, 9), (2652, 2720, -26, -3, -.12, 8), (9392, 9478, 3, 15, -.12, 9), (9552, 9606, -24, -3, -.12, 9), (W.END - 130, W.END + 30, -24, 24, -.12, 16)]
_way = cKDTree(np.c_[W.X, W.Z]); _under = cKDTree(np.c_[W.X, W.Z][W.idx(9340):W.idx(9390)])


def sea(sample, cell=4., box=(-900, 900)):
    """how far every place by the cove lies from the water, from the land as surveyed"""
    x0, z0 = W.plan(120); gx, gz = np.arange(x0 - 700, x0 + 900, cell), np.arange(z0 - 900, z0 + 700, cell); X, Z = np.meshgrid(gx, gz); wet = sample(X, Z) <= .5
    lab, n = ndimage.label(wet); big = np.isin(lab, 1 + np.nonzero(np.bincount(lab.ravel())[1:] > 400)[0]); d = ndimage.distance_transform_edt(~big) * cell
    return lambda x, z: ndimage.map_coordinates(d, [(np.asarray(z) - gz[0]) / cell, (np.asarray(x) - gx[0]) / cell], order=1, mode='nearest')


def falls(sample):
    """for each metre of the road: −1 where the land falls to the left of it, +1 to the right, by the survey"""
    m = np.arange(len(W.M)); r = 15.; a = sample(W.X - W.FZ * r, W.Z + W.FX * r); b = sample(W.X + W.FZ * r, W.Z - W.FX * r); q = ndimage.gaussian_filter1d(b - a, 6); return np.where(q > 0, 1, -1)


def deep(m):
    """how far under the road the land lies at the foot of a leg's wall"""
    k = np.zeros(np.shape(m)); m = np.asarray(m, float)
    for a, b in STACK: k = np.maximum(k, S(a, a + 22, m) * S(b, b - 22, m))
    return (4.4 + 1.5 * np.sin(m / 83.) + .8 * np.sin(m / 31.)) * k


def terraces(h, x, z, r, road, FALL):
    out = h.copy(); k_ = r < 30; p = np.c_[x[k_], z[k_]]
    if not len(p): return out
    d, i = _way.query(p, k=60, distance_upper_bound=30); ok = np.isfinite(d); i = np.where(ok, i, 0); vx, vz = p[:, :1] - W.X[i], p[:, 1:] - W.Z[i]; right = -vx * W.FZ[i] + vz * W.FX[i]; along = np.abs(vx * W.FX[i] + vz * W.FZ[i]); D = deep(i)
    fall = ok & (D > .1) & (right * FALL[i] > 0) & (along < 5); want = np.where(fall, W.Y[i] - D - .36 * np.maximum(0, d - 8), 1e9); k = S(.5, 3.5, d) * S(30, 19, d); g = h[k_]
    low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[k_] + .12 * np.maximum(0, r[k_] - 5); own = np.any(fall & (d < r[k_][:, None] + .5), 1)
    out[k_] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


def pads(h, x, z, m, r):
    for a, b, r0, r1, up, slope in PADS:
        X, Z = W.plan((a + b) / 2); near = np.hypot(x - X, z - Z) < (b - a) / 2 + max(-r0, r1) + slope + 25
        if not near.any(): continue
        i = np.arange(max(0, int(a) - 40), min(len(W.M), int(b) + 41)); j = i[cKDTree(np.c_[W.X[i], W.Z[i]]).query(np.c_[x[near], z[near]])[1]]; vx, vz = x[near] - W.X[j], z[near] - W.Z[j]; right = -vx * W.FZ[j] + vz * W.FX[j]; fore = vx * W.FX[j] + vz * W.FZ[j]
        u = j + fore; off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - u, u - b), 0)); k = S(slope, 0, off); g = h[near]; h[near] = g + (W.Y[j] + up - g) * k
    return h


def shaper(sample):
    """→ f(h, x, z): the shaped height of places whose surveyed height is h"""
    FALL, wet = falls(sample), sea(sample); Dm = wet(W.X, W.Z)
    def f(h, x, z):
        shape = np.shape(h); h, x, z = (np.ravel(np.asarray(q, float)).copy() for q in (h, x, z)); r, m, side, road = W.near(x, z); mi = np.round(m).astype(int); dry = h > .5
        low = h - DROP * np.maximum(S(0, 95, h), S(300, 130, r) * S(0, 14, h)); g = np.where(dry, np.maximum(low, np.minimum(h, 1.0)), h)
        # the cove: an even slope from the road's edge down to the water, where the shortest way from the road to it leads
        ds = np.where(r < 260, wet(x, z), 1e3); cove = S(Dm[mi] + 34, Dm[mi] + 12, ds + r) * S(COVE[1] + 40, COVE[1] - 25, m) * (r < 260); lay = 1.0 + (road - 1.4) * np.clip(ds / np.maximum(ds + np.maximum(r - 8, 0), 1), 0, 1) ** 1.25; g = np.where(dry, g + (np.minimum(g, lay) - g) * cove, g)
        # no wall of earth right at the edge, cliff side or not: the bank rises evenly for the first metres (the road is cut into rock from 6 m on)
        cap = road + .55 * np.maximum(0, r - 7) + 5 * S(16, 40, r) + 60 * S(30, 60, r); g = np.where(r < 60, np.minimum(g, cap), g)
        # before the knot the right bank comes down, or it hides the arch and the upper leg's wall
        k = S(9150, 9190, m) * S(9352, 9330, m) * (side > 0) * S(46, 34, r); lid = road + .2 + .10 * np.maximum(0, r - 6); g = g + (np.minimum(g, lid) - g) * k
        g = terraces(g, x, z, r, road, FALL); g = pads(g, x, z, m, r); held = (deep(mi) >= .1) & (side * FALL[mi] > 0); g = g + (road - .14 - g) * S(12.5, 7.5, r) * ~held
        c = np.hypot(x - W.X[9372:9495].mean(), z - W.Z[9372:9495].mean()); g = g + (road - .25 - g) * S(19, 15, c)      # (inside the loop: level with the road that goes round it)
        u0, u1 = W.idx(9340), W.idx(9390); d0, i0 = _under.query(np.c_[x, z]); low_ = W.Y[u0:u1][i0] - .5; g = g + (np.minimum(g, low_) - g) * S(16, 11., d0) * S(9340, 9350, u0 + i0) * S(9390, 9380, u0 + i0)      # (under the bridge the lower road has its own ground, whichever road is nearer)
        g = saddle(g, x, z); return np.where(dry, np.maximum(g, .8), h).reshape(shape)
    return f


def saddle(h, x, z):
    """past the finish the pass stands open and the road runs on over it"""
    dx, dz = x - W.X[-1], z - W.Z[-1]; f = dx * W.FX[-1] + dz * W.FZ[-1]; k = np.abs(-dx * W.FZ[-1] + dz * W.FX[-1]); lid = W.Y[-1] - .2 - .05 * np.maximum(0, f - 40) + np.maximum(0, k - 22) * .30; return h + (np.minimum(h, lid) - h) * S(1, 14, f) * S(420, 300, f) * S(120, 80, k)
