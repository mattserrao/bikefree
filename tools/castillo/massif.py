"""[castillo treatment, 24 Dec 2026] Cerro Castillo as heights over the plan: a crown of black turrets round a keep, on the ridge left of the pass (the owner's choice, 24 Dec: ten kilometres east of its true place,
where the road looks at it for a third of the ride). The turrets stand on an arc that is open to the north: the road sees it from the south-west, the south and the east, and from each side it is a row, never one behind the other.
crown(x, y) → (height above the sea, share of the way up, how deep in a gully, how far from its middle); metres east and north of its middle. One surface, sunk into the land all round: nothing can gape."""
import math
import numpy as np

HERE = (-46.05156, -72.06370); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(HERE[0])); TOP = 2940; LOW = 1900; DROP, SIZE, WIDE = 470, 1.16, 1.38      # (the shapes below are drawn from LOW to TOP; the whole stands DROP lower, SIZE as high and WIDE as broad, so that its heads stay in the picture from the pass)
HEAD = LOW - DROP + (TOP - LOW) * SIZE
xy = lambda la, lo: ((lo - HERE[1]) * KX, (la - HERE[0]) * K)
latlon = lambda x, y: (HERE[0] + y / K, HERE[1] + x / KX)
tri = lambda v: np.abs((v / math.pi) % 2 - 1) * 2 - 1


def _peaks():
    """(x, y), head, planes [(east, north, how steep, how far out it begins)], block (1: a flat battlement for a head)        Each a crystal of rock: sharp edges, sheer sides, no two alike."""
    R = np.random.default_rng(46); q = []
    def peak(x, y, head, steep, n, broad=0., turn=None):
        a0 = R.uniform(0, math.tau) if turn is None else turn; P = []
        for i in range(n): a = a0 + math.tau * (i + R.uniform(-.28, .28)) / n; P.append((math.sin(a), math.cos(a), steep * R.uniform(.72, 1.4), broad * R.uniform(.5, 1.2)))
        q.append(((x, y), head, P))
    peak(10, 40, TOP, 3.0, 6, 46); peak(-150, 10, TOP - 120, 3.4, 5, 20); peak(170, 70, TOP - 170, 3.3, 5, 26); peak(-300, 60, TOP - 330, 3.0, 5, 30); peak(330, 110, TOP - 300, 3.1, 5, 20)      # (the keep: five heads on one block)
    arc = 1010
    for k, (deg, head, st, br) in enumerate(((78, 2470, 2.6, 30), (90, 2600, 3.4, 14), (101, 2500, 3.0, 40), (112, 2690, 3.2, 18), (123, 2560, 3.6, 10), (133, 2640, 3.0, 34), (145, 2500, 3.4, 12), (155, 2610, 3.6, 16), (166, 2730, 3.1, 24), (178, 2570, 3.4, 40), (189, 2650, 3.7, 10), (200, 2760, 3.0, 28), (212, 2560, 3.5, 14), (222, 2670, 3.2, 38), (234, 2520, 3.4, 12), (245, 2710, 3.0, 26), (257, 2600, 3.5, 14), (269, 2660, 3.1, 30), (282, 2480, 2.8, 20))):
        a = math.radians(deg); r = arc * (1 + .13 * math.sin(k * 2.3)); x, y = r * math.sin(a), r * math.cos(a) * .92; peak(x, y, head, st, 5 + k % 2, br)
        for j in range(3): b = a + math.radians(R.uniform(-5.5, 5.5)); f = r * R.uniform(.93, 1.10); peak(f * math.sin(b), f * math.cos(b) * .92, head - R.uniform(70, 260), R.uniform(3.6, 5.2), 4, 4)      # (pinnacles at its sides)
    return q


ROCKS = _peaks(); BASE = 1900


def crown(x, y):
    x, y = np.asarray(x, float) / WIDE, np.asarray(y, float) / WIDE; H = np.full(x.shape, -1e9); cleft = np.zeros(x.shape); r, a = np.hypot(x, y / .92), np.arctan2(x, y)
    wx, wy = x + 16 * tri(y / 23 + x / 71) + 7 * tri(y / 9.), y + 16 * tri(x / 27 - y / 83) + 7 * tri(x / 11.)      # (joints in the rock: the faces step in and out)
    for (cx, cy), top, P in ROCKS:
        dx, dy = wx - cx, wy - cy; near = np.hypot(dx, dy) < 900; out = np.full(x.shape, -1e9)
        for e, n, st, br in P: out = np.maximum(out, (e * dx + n * dy - br) * st)
        h = top - np.maximum(out, 0) - .06 * np.minimum(np.hypot(dx, dy), 200); h = np.where(h < 2140, 2140 - (2140 - h) * .42, h); H = np.maximum(H, np.where(near, h, -1e9))      # (sheer above, a steep apron of rock below)
    gully = .5 + .5 * tri(a * 17 + 1.5 * np.sin(a * 5)); south = np.clip((-np.cos(a) + .35) / .5, 0, 1); wall = 2390 - 240 * (1 - south) - 190 * gully ** 1.5 + 34 * tri(a * 61) - np.maximum(0, r - 1010) * (1.9 - .7 * np.clip((r - 1250) / 300, 0, 1)) - np.maximum(0, 900 - r) * .5
    q = (wall > H) & (r < 1900); H = np.where(q, wall, H); up = np.clip((H - BASE) / (TOP - BASE), 0, 1); cleft = np.where(q, gully, 0); H = np.where(H > -1e8, LOW - DROP + (H - LOW) * SIZE, H); return H, up, cleft, r


def shoulders(x, y, h):
    """The land under it: one mountain with ribs, so that the walls grow out of a slope; the old summits that stood here let down into it."""
    a, r = np.arctan2(x, y), np.hypot(x, y); d = r * (1 + .12 * np.sin(a * 7 + 1) + .07 * np.sin(a * 13)); T = 1690 - 560 * np.maximum(0, (d - 1000) / 1700) ** 1.15 + 30 * np.sin(a * 21 + d / 300); return h + (T - h) * np.exp(-(r / 2050) ** 4)
