"""Where everything lies along the Dadès, in metres of the ride (way.py): one list for the ground (ground.py), the rock (rock_kit.py) and the scene."""
import functools, math
import numpy as np
from scipy import ndimage
from . import way as W
S = W.S

# ---- the river, brought nearer than in life: (metre of the ride, metres right of the road (− left), half its width, its water's height over the sea)
LOWER = [(1120, 150, 7, 1511), (1500, 72, 7, 1523), (1800, 50, 8, 1527.5), (2300, 38, 8, 1531), (2900, 33, 8, 1535), (3300, 43, 8, 1539), (3800, 40, 8, 1543), (4200, 32, 8, 1546), (4700, 37, 8, 1547.6), (5100, 31, 8, 1548), (5550, 42, 8, 1549), (6000, 33, 8, 1553), (6500, 36, 8, 1556), (6950, 48, 8, 1558.5), (7300, 92, 7, 1561), (7450, 140, 7, 1562)]
UPPER = [(14480, 150, 7, 1599), (14700, 80, 7, 1601.5), (15000, 40, 8, 1604), (15350, 55, 8, 1605.5), (15700, 74, 8, 1607), (16200, 96, 8, 1608.5), (16700, 92, 8, 1610), (17050, 60, 8, 1612), (17300, 36, 8, 1613.4), (17600, 33, 8, 1614.6), (17850, 34, 8, 1616), (18150, 36, 8, 1618.5), (18500, 30, 8, 1620), (18900, 24, 7.5, 1621), (19300, 23, 7.5, 1622), (19700, 26, 7.5, 1623.6), (20200, 24, 7.5, 1628), (20700, 26, 7.5, 1631), (21100, 27, 7.5, 1633.6), (21500, 40, 7.5, 1636),
         (21900, 30, 7.5, 1637.5), (22400, 31, 7.5, 1639.5), (22900, 33, 7.5, 1641), (23400, 28, 7.5, 1643), (23900, 30, 7, 1648.5), (24400, 34, 7, 1651.5), (24780, 21, 6.5, 1653), (24950, 0, 6.5, 1653.8), (25120, -20, 6.5, 1655), (25500, -27, 6.5, 1663), (25900, -25, 6.5, 1667), (26150, -19, 6, 1669.4), (26400, -16, 5.5, 1671), (26500, -20, 5, 1672.4), (26590, -36, 4.5, 1674)]
LAST = [(27230, -46, 4.5, 1671.5), (27310, -29, 6, 1673), (27450, -34, 6, 1680), (27650, -46, 6, 1694), (27850, -50, 6, 1708), (28020, -44, 6, 1716), (28190, -55, 6, 1719), (28265, -66, 6, 1720)]
# (on from there the river comes down its valley under the finish: metres east and north of the ride's end, its height)
BEYOND = [(-214, -262, 1720.4), (-226, -205, 1721), (-214, -140, 1722), (-196, -80, 1723), (-212, -10, 1724), (-222, 60, 1725), (-206, 130, 1726.5), (-214, 210, 1728), (-240, 300, 1730), (-236, 400, 1732)]
RUNS = (LOWER, UPPER, LAST)
BRIDGE = 24950

# ---- the gorge: (metre, how far the wall's foot stands from the road's middle, how high the wall)
LEFT = [(26060, 60, -12), (26180, 46, 34), (26330, 33, 58), (26480, 30, 70), (26560, 21, 76), (26640, 11, 82), (26720, 8.0, 88), (26820, 7.2, 92), (26920, 8.4, 86), (27000, 7.0, 84), (27080, 7.6, 78), (27150, 9.5, 66), (27200, 15, 52), (27225, 23, 42), (27250, 38, 30), (27275, 62, 14), (27300, 92, -12)]
RIGHT = [(25960, 46, -8), (26060, 26, 26), (26170, 13, 52), (26290, 9.0, 66), (26420, 10.5, 74), (26560, 7.6, 86), (26680, 8.6, 90), (26790, 7.0, 95), (26880, 7.4, 92), (26980, 8.6, 88), (27070, 7.0, 82), (27150, 8.8, 72), (27230, 12, 58), (27330, 19, 42), (27430, 30, 20), (27520, 44, -8)]

# ---- the rock fingers of Tamellalt: their field, right of the road beyond the river; metre, metres right, metres over the river there
FINGERS = (17610, 106)      # its middle
FIELD = (17230, 17930, 58, 175)      # from, to, nearest and farthest row

# ---- level places: from, to, side, out to how many metres, how far over the road
BENCHES = [(4830, 5330, 'left', 25, .1), (28585, 28618, 'left', 20, 0), (196, 470, 'left', 26, 0), (196, 470, 'right', 26, -.1), (560, 740, 'left', 26, 0), (600, 780, 'right', 26, -.2), (930, 1050, 'left', 26, .1), (1480, 1580, 'left', 24, .1), (2150, 2290, 'left', 30, .2), (3380, 3500, 'left', 26, 0), (4300, 4420, 'left', 26, .2), (5340, 5440, 'left', 28, .2), (6200, 6330, 'left', 26, 0), (7020, 7110, 'left', 24, 0), (7760, 8040, 'left', 26, 0), (7760, 8080, 'right', 40, -.3), (8560, 8660, 'left', 24, 0), (9240, 9370, 'right', 34, -.4), (9900, 9990, 'left', 24, 0),
           (10180, 10360, 'left', 30, .1), (10180, 10360, 'right', 30, -.3), (11020, 11110, 'left', 24, .1), (11600, 11700, 'left', 24, 0), (12240, 12340, 'left', 26, .1), (12960, 13120, 'left', 32, .2), (13620, 13720, 'left', 24, 0), (14180, 14280, 'left', 24, 0), (14760, 14840, 'left', 24, 0), (15190, 15460, 'left', 24, 0), (15660, 15780, 'left', 24, 0), (16280, 16370, 'left', 24, 0), (16880, 16960, 'left', 24, 0),
           (17180, 17280, 'left', 24, 0), (17500, 17760, 'left', 24, 0), (18030, 18160, 'left', 26, 0), (18640, 18740, 'left', 24, 0), (19140, 19240, 'left', 24, 0), (19640, 19760, 'left', 26, 0), (20260, 20360, 'left', 24, 0), (20820, 20940, 'left', 28, .1), (21360, 21470, 'left', 24, 0), (21880, 21960, 'left', 24, 0), (22620, 22820, 'left', 28, 0), (23160, 23260, 'left', 24, 0), (23640, 23740, 'left', 24, 0), (24100, 24200, 'left', 24, 0), (24500, 24600, 'left', 24, 0),
           (25000, 25120, 'right', 26, 0), (25340, 25440, 'right', 26, .1), (25780, 25880, 'right', 24, .1), (25900, 26080, 'right', 21, 0)]
# rock cut beside the road on the hill's side: from, to, side
ROCK = [(1640, 1980, 'left'), (4480, 4760, 'left'), (6440, 6700, 'left'), (8680, 8900, 'left'), (9460, 9700, 'left'), (10900, 11000, 'left'), (11980, 12200, 'left'), (12380, 12640, 'left'), (13160, 13420, 'left'), (13960, 14150, 'right'), (14290, 14430, 'right'), (15480, 15640, 'left'), (15960, 16250, 'left'), (16500, 16840, 'left'), (18200, 18600, 'left'), (18960, 19100, 'left'), (20480, 20760, 'left'), (21000, 21320, 'left'), (21500, 21840, 'left'), (23300, 23600, 'left'), (23900, 24080, 'left'), (24220, 24460, 'left')]
# fields between the road and the river, and beyond it: from, to
GREENS = [(1240, 3250), (3500, 5250), (5600, 7320), (14850, 15450), (18350, 21400), (21750, 24700)]
# and by the villages where the road leaves the river: from, to, side, from and to how far off, how far under the road, by the metre
STEPS = [(7560, 7740, 'right', 10, 70, .6, .05), (8120, 8480, 'right', 10, 74, .8, .05), (8900, 9220, 'right', 10, 74, .8, .06), (9400, 9860, 'right', 10, 70, .8, .06), (10400, 10860, 'right', 10, 74, .8, .06), (11260, 11560, 'right', 10, 70, .8, .06), (12700, 12940, 'right', 10, 66, .8, .06), (13460, 13900, 'right', 10, 70, .8, .06)]

# ---- the stack of hairpins: the bends' tips, and the edge that is let down so that the finish looks back over them
TIPS = (28115, 28290, 28400, 28622, 28778, 29005)
STACK = (28290, 29020)
EYE = (W.END - 30, 8.0)      # the finish: from here, so high over the road, nothing may stand before the bends
CAFE = (29092, 'left')


def side(m, table, k): q = np.array(table, float); return np.interp(m, q[:, 0], q[:, k])


@functools.lru_cache(None)
def rivers():
    """each run as points every few metres going up: x, y, half width, the water's height        pure"""
    out = []
    for P in RUNS:
        q = np.array(P, float); m = np.arange(q[0, 0], q[-1, 0] + 1, 8.); lat, half, lev = (np.interp(m, q[:, 0], q[:, k]) for k in (1, 2, 3)); g = lambda a, s: ndimage.gaussian_filter1d(a, s, mode='nearest')
        lat = g(lat + (2.4 * np.sin(m / 57.) + 1.5 * np.sin(m / 24.)) * np.clip((np.abs(lat) - 18) / 14, 0, 1), 3); i = np.clip(m / W.STEP, 0, len(W.M) - 1); f = lambda a: np.interp(i, np.arange(len(a)), a); rx, ry = g(f(W.RX), 4), g(f(W.RY), 4); n = np.hypot(rx, ry); x, y = f(W.X) + rx / n * lat, f(W.Y) + ry / n * lat
        for _ in range(12):      # (no nearer to any other part of the road than it is meant to run, no fold on the inside of a bend)
            r, mm, sd, _h = W.near(x, y); want = np.minimum(np.abs(lat), 28 + 0 * lat); short = np.clip(want - r, 0, None) * (np.abs(lat) > 12); j = np.clip(np.round(mm / W.STEP).astype(int), 0, len(W.M) - 1); x, y = x + (x - W.X[j]) / np.maximum(r, 1) * short, y + (y - W.Y[j]) / np.maximum(r, 1) * short; x, y = g(x, 2.2), g(y, 2.2)
        r = np.c_[x, y, g(half, 3), np.maximum.accumulate(g(lev, 3))]
        if P is LAST:
            ex, ey = W.pos(W.END); q = np.array([r[-1, [0, 1, 3]]] + [(ex + a, ey + b, h) for a, b, h in BEYOND]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]); t = np.arange(8, s[-1], 8.); z = np.c_[g(np.interp(t, s, q[:, 0]), 4), g(np.interp(t, s, q[:, 1]), 4), 6 + 0 * t, np.interp(t, s, q[:, 2])]; r = np.concatenate([r, z])
        out.append(r)
    return out


@functools.lru_cache(None)
def _tree():
    from scipy.spatial import cKDTree
    P = np.concatenate([np.stack([np.interp(np.arange(0, len(r) - 1, .5), np.arange(len(r)), r[:, k]) for k in range(4)], 1) for r in rivers()]); return cKDTree(P[:, :2]), P


def river(x, y):
    """(metres from the water's middle, half its width there, the water's height)"""
    t, P = _tree(); d, i = t.query(np.c_[np.ravel(x), np.ravel(y)]); n = np.shape(x); return d.reshape(n), P[i, 2].reshape(n), P[i, 3].reshape(n)
