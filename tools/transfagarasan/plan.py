"""Every place and measure of the ride, in metres ridden and metres right of the road (minus: left); ground.py shapes the land to it, the other files dress it."""
import functools, json, math, os
import numpy as np
from . import way
K, KX, LA0, LO0 = way.K, way.KX, way.LA0, way.LO0
xy = lambda la, lo: ((lo - LO0) * KX, (la - LA0) * K)
ll = lambda x, y: (round(LA0 + y / K, 7), round(LO0 + x / KX, 7))

# ---- the village: rows of houses, their yards level with the street
VILLAGE = (24, 1290)
# ---- the river (metre, metres right of the road, half the bed's width, how far the water lies under the road)
RIVER = [(3560, -74, 5, 4), (3800, -46, 6, 3.4), (4100, -30, 6, 3.0), (4450, -25, 6.5, 3.0), (4800, -27, 6.5, 3.0), (5150, -23, 6.5, 3.4), (5430, -24, 6.5, 4.0), (5481, 0, 6.5, 4.4), (5532, 24, 6.5, 4.2), (5900, 22, 6.5, 3.4), (6200, 19, 6.5, 3.4), (6600, 25, 6.5, 4.4), (7000, 21, 6, 3.8), (7300, 21, 6, 3.8), (7460, 30, 5.5, 4.4), (7540, 62, 5, 4.6), (7575, 105, 5, 4.4)]
# brooks that cross under the road: metre, half width, how far under the road, [metres right …] downstream
BROOKS = [(3111, 5, 3.6, (150, 110, 70, 40, 15, 0, -15, -40, -75, -110)), (7135, 2.6, 3.4, (-46, -34, -22, -10, 0, 8, 15, 21)), (8183, 2.6, 3.6, (52, 40, 26, 12, 0, -12, -26, -44, -66))]
BRIDGES = [(3095, 3127), (5438, 5524), (7124, 7146), (8172, 8194)]
TUNNELS = [(16800, 16858), (22576, 22634)]      # (two: as many as js/engine keeps the land out of, routes.js "bore")

# ---- the Bâlea fall: its lip, the way the water runs, its height
LIP = tuple(a + b for a, b in zip(xy(45.6262, 24.6125), (-37, -96))); FALLS = 14.; TOP, FOOT = 1573., 1450.
FALL_LINE = [[-3, TOP + .4, 11], [0, TOP - .6, 12.5], [4, TOP - 12, 14], [10, TOP - 42, 18], [17, TOP - 74, 22.5], [24, TOP - 101, 27], [31, FOOT + 1, 31]]
_f = (math.sin(math.radians(FALLS)), math.cos(math.radians(FALLS)))
def fall(s, u): return LIP[0] + _f[0] * s + _f[1] * u, LIP[1] + _f[1] * s - _f[0] * u      # s metres on from the lip, u to the right of the water's way
ABOVE = [(fall(-300, 62), 4, 1592.), (fall(-220, 40), 4, 1587.), (fall(-150, 22), 4.5, 1582.), (fall(-90, 6), 6, 1577.6), (fall(-40, 0), 9, 1574.6), (fall(-4, 0), 12, 1573.2)]
BELOW = [(fall(34, 0), 24, 1448.6), (fall(52, -2), 18, 1446.), (fall(80, -8), 9, 1438.), (fall(130, -14), 7, 1418.), (fall(200, -14), 6, 1390.), (fall(290, -10), 6, 1356.), (fall(400, -10), 6, 1322.), (fall(520, -2), 6, 1290.)]
SPOUTS = [(19405, 'right', 4.2), (20915, 'left', 5.0), (28565, 'left', 4.6)]      # brooks that leap down the bank beside the road: metre, side, half as wide as the water
CASCADA, TERRACE = 22970, (22880, 23030)      # the stop's own metre; the place to stand and look
CHALET = (23372, 23480)      # level ground on the right, over the lip

# ---- the ladder
LADDER = (24780, 30180)
# ---- the lake
LEVEL = 2029.2; _e = np.array(xy(*way.at(way.END))); LAKE = (_e[0] + 5, _e[1] - 178); LONG, WIDE, TURN = 178., 131., 65.
def lake(x, y):      # < 1: water, in lake radii, its shore a little uneven
    a = math.radians(TURN); dx, dy = x - LAKE[0], y - LAKE[1]; u, v = dx * math.sin(a) + dy * math.cos(a), dx * math.cos(a) - dy * math.sin(a); t = np.arctan2(v, u); return np.hypot(u / LONG, v / WIDE) / (1 + .035 * np.sin(3 * t + .8) + .03 * np.sin(5 * t + 2.) + .015 * np.sin(11 * t))
ISLE = (LAKE[0] + 118, LAKE[1] + 38, 54, 38)      # the tongue of land the lodge stands on


def smooth(P, step=10.):
    """[(x, y), half width, height] → the water every few metres, never uphill"""
    p = np.array([[*a, h, z] for a, h, z in P], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; t = np.linspace(0, d[-1], max(8, int(d[-1] / step))); q = np.c_[[np.interp(t, d, p[:, k]) for k in range(4)]].T
    k = np.hanning(7)[1:-1]; k /= k.sum()
    for c in (0, 1): q[2:-2, c] = np.convolve(q[:, c], k, 'valid')
    q[:, 3] = np.minimum.accumulate(q[:, 3]); return q


@functools.lru_cache(None)
def waters():
    """name → [x, y, half width, height] downstream (water.json: measured on the raw land by ground.py)"""
    return {k: np.array(v) for k, v in json.load(open(os.path.join(way.HERE, 'water.json'))).items()}


def measure():
    m = np.arange(RIVER[0][0], RIVER[-1][0] + 1, 8.); r = np.array(RIVER, float); lat, half, deep = (np.interp(m, r[:, 0], r[:, k]) for k in (1, 2, 3)); k = np.hanning(11)[1:-1]; k /= k.sum(); soft = lambda a, n: a if not n else soft(np.convolve(np.pad(a, 4, mode='reflect', reflect_type='odd'), k, 'valid'), n - 1)
    q = np.array([1, 2, 3, 2, 1]) / 9; lat = np.convolve(np.pad(lat + 1.7 * np.sin(m / 57.) + 1.0 * np.sin(m / 21.), 2, mode='edge'), q, 'valid'); R = np.array([way.row(a) for a in m]); fx, fy = soft(R[:, 3], 2), soft(R[:, 4], 2); a, b = R[:, 3], R[:, 4]
    x, y = (R[:, 1] - LO0) * KX + a * lat, (R[:, 0] - LA0) * K - b * lat; z = np.minimum.accumulate((R[:, 2] - deep)[::-1])[::-1]; out = {'Cârțișoara': np.c_[soft(x, 2), soft(y, 2), half, soft(z, 1)][::-1]}
    for m0, h, d, L in BROOKS:
        z0 = way.h(m0) - d; P = []
        for i, l in enumerate(L):
            q = xy(*way.at(m0 + 3 * math.sin(i * 1.7) * (abs(l) > 12), l)); g = way.ground(*way.at(m0, l)) - 1.6; P.append((q, h, z0 + .05 * (i * -1) if abs(l) < 14 else max(z0 + .12, g) if i < L.index(0) else min(z0 - .3, g)))
        out[f'Pârâu {m0}'] = smooth(P, 6)
    out['Bâlea, sus'] = smooth(ABOVE); out['Bâlea, jos'] = smooth(BELOW); return out
