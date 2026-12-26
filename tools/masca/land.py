"""The land of Masca as it is shaped by hand, on top of the survey: the knife-edge under the village and its great rock, the shore road's bed. [masca treatment, 25 Dec 2026]
Places in this file: metres east (x) and south (z) of O, the road at km 5.12. shape(h, x, z) → new heights, x and z in the plan of way.py. ground.py writes it into the ground files; the village stands on crest()."""
import numpy as np
from masca import way
O = way.plan(5120)
S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1))
# the ridge: x, z, height of its back, half its level back
RIDGE = np.array([(-4, 34, 612.5, 15), (-24, 84, 607, 13), (-42, 140, 607, 12.5), (-52, 200, 608, 12), (-56, 262, 605, 11.5), (-52, 326, 598, 11), (-42, 386, 588, 10), (-30, 436, 572, 7), (-22, 478, 556, 4), (-14, 540, 552, 6), (-8, 600, 522, 4), (0, 660, 480, 4)], float)
CUT = (*way.xz(28.33905, -16.84865), 566.)      # Montaña Cortada: x, z in way's plan, the height of its foot
# where a street stands: from, to, how far out the ground lies level with the road (left, right)
BENCH = [(0, 330, 30, 30), (2300, 2336, 19, 8), (2790, 2870, 12, 10), (4960, 5190, 13, 24), (5860, 5990, 20, 16), (7190, 7300, 19, 30), (8168, 8204, 19, 8), (9946, 9990, 19, 8), (12410, 12640, 24, 26), (12930, 13320, 28, 28), (15880, 16330, 26, 44), (20860, 22080, 30, 30), (22318, 22354, 19, 8)]
ROCK = (-15, 541)      # Roque Catana's middle
# the two ravines beside it: x, z, height of the floor
GULLIES = [np.array(q, float) for q in ([(62, 120, 584), (74, 180, 545), (84, 260, 508), (92, 350, 480), (96, 450, 452), (70, 600, 424), (44, 780, 398)], [(-128, 90, 576), (-150, 190, 520), (-158, 320, 478), (-134, 470, 446), (-70, 640, 420), (0, 780, 398)])]
_d = np.r_[0, np.cumsum(np.hypot(*np.diff(RIDGE[:, :2], axis=0).T))]; LONG = float(_d[-1])
_u = np.arange(0, LONG, 2.)
from scipy.interpolate import CubicSpline as _C, PchipInterpolator as _P
_xy = _C(_d, RIDGE[:, :2])(_u); _h = _P(_d, RIDGE[:, 2])(_u); _w = _P(_d, RIDGE[:, 3])(_u); _t = _C(_d, RIDGE[:, :2])(_u, 1); _t /= np.hypot(*_t.T)[:, None]
from scipy.spatial import cKDTree as _T
_tree = _T(_xy)


def crest(u, right=0.):
    """a place on the ridge: u metres from the road along its back, right of it → (x, z in way's plan, height, heading in degrees)"""
    i = int(np.clip(round(u / 2), 0, len(_u) - 1)); x, z = _xy[i]; a, b = _t[i]; return O[0] + x - b * right, O[1] + z + a * right, float(_h[i]), float(np.degrees(np.arctan2(a, -b)) % 360)


def wobble(x, z): return np.sin(x / 11. + z / 29.) * np.cos(z / 13. - x / 37.) + .5 * np.sin(x / 5.1 - z / 6.3)


def gully(h, x, z):
    """the ravines cut deeper, so that the ridge stands between two drops"""
    for G in GULLIES:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(G[:, :2], axis=0).T))]; u = np.arange(0, d[-1], 3.); p = np.c_[[np.interp(u, d, G[:, k]) for k in range(3)]].T; r, i = _T(p[:, :2]).query(np.c_[np.ravel(x), np.ravel(z)]); r = r.reshape(h.shape); i = i.reshape(h.shape)
        cap = p[i, 2] + .80 * np.maximum(0, r - 8) + 5 * wobble(x * .8, z * .8) * S(10, 40, r); a = np.maximum(0, h - cap); h = h - np.minimum(a, 60) * (1 - S(100, 165, r)) * (1 - S(60, 125, a))
    return h


def ridge(h, x, z):
    q = np.c_[np.ravel(x), np.ravel(z)]; r, i = _tree.query(q); r = r.reshape(h.shape); i = i.reshape(h.shape); top = _h[i]; w = _w[i]; o = np.maximum(0, r - w - .8 * wobble(x, z)); u = _u[i]
    # the back is level; below it four narrow steps of old terraces, then the rock falls away
    step = np.minimum(o, 26); fall = .62 * step + 1.55 * np.maximum(0, o - 26) + 2.4 * wobble(x, z) * S(24, 50, o)
    want = top - .25 - fall; on = S(-4, 26, u) * (1 - S(150, 190, r)); out = np.where(on > 0, h + (np.maximum(h - 400 * (r < w), want) - h) * on, h)
    out = np.where((r < w) & (on > 0), h + (top - .25 - h) * on, out)
    # Roque Catana: a leaning tower of rock (its skin is a model; this is the core under it)
    d = np.hypot((x - ROCK[0]) / 1.0, (z - ROCK[1]) / 1.5); k = 624 - 4.6 * np.maximum(0, d - 7) + 3 * wobble(x * 1.7, z * 1.7); return np.where(d < 30, np.maximum(out, k), out)


def shape(h, x, z):
    e, s = x - O[0], z - O[1]; near = (np.abs(e + 20) < 300) & (s > -40) & (s < 860); r, m, side, y = way.near(x, z); low = np.maximum(gully(h, e, s), y - .9 * np.maximum(0, r - 11)); out = np.where(near, ridge(np.minimum(h, low), e, s), h)
    # the road keeps its own shoulder
    out = np.where(near, h + (out - h) * S(9, 24, r), out)
    out = shore(out, x, z, r, m, side, y)
    pit = S(4030, 4044, m) * (1 - S(4092, 4106, m)) * (side > 0) * (1 - S(19, 27, r)); out = out + (np.maximum(out, y - .45 - .34 * np.maximum(0, r - 7)) - out) * pit      # (a hole inside the bend, filled)
    for a, b, wl, wr in BENCH:
        on = S(a - 40, a, m) * (1 - S(b, b + 40, m)); w = np.where(side > 0, wr, wl); c = y - .30; lim = .035 * np.maximum(0, r - 6) + .75 * np.maximum(0, r - w); flat = np.clip(out, c - lim, c + lim); out = out + (flat - out) * on * (r < 160)
    # the way down to Masca looks over its outer edge where the view is best, and Montaña Cortada (a model) stands on its own level foot
    d = np.hypot(x - CUT[0], z - CUT[1]); return np.where(d < 190, out + (np.minimum(out, CUT[2] + .10 * np.maximum(0, d - 120)) - out) * (1 - S(130, 190, d)) * S(20, 45, r), out)


def shore(h, x, z, r, m, side, y):
    """the shore road: its bed, a gentle bank on the land side, open to the sea on the other; past its end a low cape and the water"""
    on = S(21740, 21850, m); c = y - .45; low = S(23080, 23230, m); up = c + 1.2 - 1.0 * low + (.62 - .52 * low) * np.maximum(0, r - 9); lo = c - .5 * np.maximum(0, r - 7.5) - .3; q = np.maximum(0, r - 13)
    down = c + (.03 - .27 * low) * q + 6 * S(60, 140, r) * (1 - low); down = np.maximum(down, -6 * low - 1e3 * (1 - low)); bed = np.clip(h, lo, np.where(side > 0, down, up)); bed = np.where(r < 7.5, c, bed); fade = on * (1 - S(90 + 40 * low, 170 + 60 * low, r)); out = h + (bed - h) * fade
    ex, ez = way.X[-1], way.Z[-1]; fx, fz = way.FX[-1], way.FZ[-1]; a = (x - ex) * fx + (z - ez) * fz; b = (x - ex) * -fz + (z - ez) * fx      # (ahead of the line, and to its right)
    cape = way.Y[-1] - .45 - .16 * np.maximum(0, a - 34) - .10 * np.maximum(0, np.abs(b) - 14); w = S(20, 40, a) * (1 - S(420, 620, a)) * S(-190, -70, b); return out + (np.minimum(out, np.maximum(cape, -9)) - out) * w
