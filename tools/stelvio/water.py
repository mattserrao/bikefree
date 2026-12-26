"""The Suldenbach and the Trafoi stream, brought beside the road (larger and nearer than life): where they run, in metres of the ride and metres from its middle. The ground (ground.py) is cut for them, the scene draws them."""
import functools
import numpy as np
from . import way
# (metre, metres right of the road (− left), half the bed's width, how far the water lies under the road)
LOWER = [(1180, 46, 6, 3.4), (1420, 30, 6, 3.2), (1640, 21, 6.5, 3.2), (1900, 19, 6.5, 3.4), (2250, 20, 6.5, 3.8), (2600, 27, 6.5, 4.4), (2950, 21, 6.5, 3.8), (3300, 18, 6.5, 3.4), (3700, 20, 6.5, 3.8), (4050, 25, 6.5, 4.6), (4300, 21, 6, 4.4), (4440, 15, 6, 4.2), (4531, 0, 6.5, 4.6), (4620, -15, 6, 4.2), (4800, -20, 6, 3.8), (5200, -19, 6, 3.6), (5600, -21, 6, 4), (6000, -24, 6, 4.4), (6200, -30, 6, 5)]
UPPER = [(6950, -26, 4.5, 4.6), (7200, -20, 4.5, 3.8), (7600, -19, 4.5, 3.6), (8000, -21, 4.5, 4.2), (8250, -30, 4.5, 6), (8380, -42, 4.5, 9)]
UPPER2 = [(8800, 26, 4.5, 5), (8980, 20, 4.5, 4), (9300, 21, 4.5, 4), (9560, 30, 4.5, 5.6)]


def line(P, step=12):
    """the water as points every few metres of the ride, smoothed: x east, y north (way.py's frame), half width, height        pure"""
    m = np.arange(P[0][0], P[-1][0] + 1, step); q = np.array(P, float); lat, half, deep = (np.interp(m, q[:, 0], q[:, k]) for k in (1, 2, 3)); k = np.hanning(9)[1:-1]; k /= k.sum(); soft = lambda a, n=1: a if not n else soft(np.convolve(np.pad(a, 3, mode='reflect', reflect_type='odd'), k, 'valid'), n - 1)
    lat = soft(lat + 1.6 * np.sin(m / 61.) + 1.1 * np.sin(m / 23.)); X = np.array([[r[1], r[0], r[2], r[3], r[4]] for r in (way.row(a) for a in m)]); x, y = (X[:, 0] - way.LO0) * way.KX + soft(X[:, 3], 3) * lat, (X[:, 1] - way.LA0) * way.K - soft(X[:, 4], 3) * lat
    h = X[:, 2] - deep; h = np.minimum.accumulate(h[::-1])[::-1]; return np.c_[soft(x, 2), soft(y, 2), half, h]


@functools.lru_cache(None)
def lines(): return [line(q) for q in (LOWER, UPPER, UPPER2)]
