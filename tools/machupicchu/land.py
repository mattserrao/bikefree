"""The mountain top as it is drawn here, one smooth surface in metres east (e) and north (n) of the citadel's middle, heights above the sea: the ridge with the city on it, the farming hill south of it, the road's shelf round
its foot, Huayna Picchu behind. ground.py bakes it into the land, city.py builds the terraces on it. (Owner: the citadel and its mountain about a third larger than life.)        pure"""
import numpy as np
from . import way
C = (-13.16365, -72.545); PLAZA, STEP = 2431.0, 3.0
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
CX, CZ = (float(v) for v in way.xz(*C))
en = lambda x, z: (np.asarray(x) - CX, CZ - np.asarray(z))
def latlon(e, n): return way.latlon(CX + e, CZ - n)

_i = way.M >= 8380; RE, RN, RY, RM = way.X[_i] - CX, CZ - way.Z[_i], way.Y[_i], way.M[_i]
from scipy.spatial import cKDTree
_t = cKDTree(np.c_[RE, RN])


def road(e, n):
    """metres off the last kilometre, its metre, + right / - left, its height"""
    s = np.shape(e); q = np.c_[np.ravel(e), np.ravel(n)]; r, i = _t.query(q); k = np.minimum(i, len(RE) - 5); fe, fn = RE[k + 4] - RE[k], RN[k + 4] - RN[k]
    side = np.sign((q[:, 0] - RE[i]) * fn - (q[:, 1] - RN[i]) * fe); return r.reshape(s), RM[i].reshape(s), side.reshape(s), RY[i].reshape(s)


def city(e, n):
    """The ridge with the plaza along it: a street of houses climbing on the west to the sun stone's hill, a lower quarter on the east, terraces off both edges."""
    u = e - (4 - .05 * (n - 60)); pw = 21 + 4 * np.sin(n / 38.) - 9 * S(300, 380, n) - 8 * S(110, 60, n); a = np.abs(u) - pw
    plaza = PLAZA + .6 + 3 * S(182, 196, n) + 3 * S(276, 292, n) + 3 * S(340, 380, n)
    west = np.interp(a, [0, 6, 30, 62, 84, 100, 118, 150, 200], [0, 3.4, 8.5, 17, 21, 20, 8, -22, -64]); east = np.interp(a, [0, 5, 26, 52, 74, 90, 108, 140, 190], [0, 1.2, 4.4, 6.4, 5.2, 0, -13, -38, -80])
    h = plaza + np.where(u < 0, west, east) * np.where(a > 0, 1, 0); h = h + 17 * np.exp(-(((e + 90) / 30) ** 2 + ((n - 262) / 34) ** 2)) + 5 * np.exp(-(((e + 66) / 22) ** 2 + ((n - 118) / 26) ** 2))
    return h - .30 * np.maximum(0, n - 405) - .012 * np.maximum(0, n - 405) ** 1.55


def hill(e, n):
    """The farming hill: its crest climbs south to the guardian's house, its side falls east to the gate."""
    c = 2447 + .285 * np.maximum(0, -58 - n); s = e - (-2 + .06 * (n + 60)); return c - np.where(s > 0, .15 * np.minimum(s, 40) + 47 * (1 - np.exp(-np.maximum(0, s - 40) / 55)), .16 * np.minimum(-s, 34) + .62 * np.maximum(0, -s - 34))


def top(e, n):
    """The whole of it, with the road's shelf cut in."""
    e, n = np.asarray(e, float), np.asarray(n, float); k = S(-74, 34, n); h = hill(e, n) * (1 - k) + city(e, n) * k; r, m, side, y = road(e, n); on = (m > 8545)
    past = np.maximum(0, n - RN[-1])      # beyond the end of the road: down in steps to the plaza
    end = RY[-1] - .5 - .30 * np.maximum(0, past - 7) + .10 * np.maximum(0, np.abs(e - RE[-1]) - 26); near = S(74, 20, past) * S(62, 34, np.abs(e - RE[-1])) * (past > 0); h = np.where(past > 0, h + (np.maximum(np.minimum(h, end), PLAZA + .3) - h) * near, h)
    left = y + 3.05 + 1.2 * np.maximum(0, r - 7.0); right = y - .35 - .62 * np.maximum(0, r - 11); c = np.where(side < 0, np.minimum(h, left), np.where(r < 60, right, np.minimum(h, right))); return np.where(on & (past <= 0), c, h)


def level(e, n):
    """the lawn's height there: a step's whole number"""
    return PLAZA + STEP * np.floor((top(e, n) - PLAZA) / STEP)


def built(e, n):
    """1 where stone and lawn cover the ground (city.py), 0 out on the mountain; .5 is the edge."""
    r, m, side, y = road(e, n); u = e - (4 - .05 * (n - 60)); w = np.interp(n, [-40, 0, 60, 150, 260, 350, 410, 432], [70, 96, 118, 134, 138, 126, 84, 30]); a = np.interp(n, [-40, 0, 60, 150, 260, 350, 410, 432], [64, 84, 112, 126, 124, 108, 74, 30]); town = np.minimum(np.where(u < 0, w + u, a - u), 436 - n) * (n > -44) - 99 * (n <= -44)
    farm = np.minimum.reduce([e + 74, n + 312 + .20 * e, 14 - n, 178 - e + .0 * n]); farm = np.where((side > 0) & (m < 8872), np.minimum(farm, 44 - r), farm); farm = np.where(m < 8562, np.minimum(farm, 0 - .5 * (8562 - m)), farm); return np.clip(.5 + np.maximum(town, farm) / 8., 0, 1)


HUAYNA = (-58, 842); HTOP = 2806.; HUCHUY = (-226, 800); HUTOP = 2598.


def huayna(e, n):
    """Huayna Picchu: a tooth of granite, sheer to the south and east, its shoulder drawn out to the lower peak on the left."""
    def tooth(ce, cn, tp, k, seed, lean=0.):
        x, y = e - ce, n - cn; r = np.hypot(x * 1.0, y * .92); a = np.arctan2(y, x); w = 1 + .10 * np.sin(3 * a + seed) + .07 * np.sin(5 * a + 2.1 * seed) + .035 * np.sin(9 * a + seed * 3.3); r = r * w * (1 + lean * np.cos(a))
        return tp - np.interp(r / k, [0, 14, 30, 52, 84, 128, 190, 280, 420], [0, 5, 26, 78, 158, 236, 300, 372, 470])
    h = np.maximum(tooth(*HUAYNA, HTOP, 1.0, .7, .10), tooth(*HUCHUY, HUTOP, .72, 2.4)); arm = np.maximum(0, np.abs((n - 822) + .02 * (e + 140)) - 10); t = np.clip((e - HUCHUY[0]) / (HUAYNA[0] - HUCHUY[0]), 0, 1); neck = np.where((t > 0) & (t < 1), 2560 + 26 * t - 60 * np.sin(np.pi * t) - 1.7 * arm, -1e4); h = np.maximum(h, neck)
    saddle = np.maximum(0, np.abs(e + 30 + .04 * (n - 420)) - 12); link = np.interp(n, [400, 440, 520, 600, 700, 760], [2433, 2424, 2402, 2408, 2440, 2470]) - 1.25 * saddle * S(0, 18, saddle); return h, np.where((n > 400) & (n < 760), link, -1e4)
