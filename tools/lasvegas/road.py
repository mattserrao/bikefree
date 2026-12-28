"""Tyre marks and the racing line in the asphalt (js/engine/one-road.js "rubber"). [lasvegas, 28 Dec 2026, after monaco's]"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from . import rd
from .rd import END
BENDS = ((130, -1), (240, -1), (350, 1), (470, 1), (1424, 1), (1690, -1), (1890, -1), (1935, 1), (2080, -1), (2530, 1), (2815, -1), (3070, -1), (5030, -1), (5932, -1))


def rubber():
    g = lambda a, s: gaussian_filter1d(a, s, mode='wrap'); c = rd._c; d = g(2.7 * np.tanh((g(c, 11) - .85 * g(c, 34)) * 60), 6); hard = np.clip(g(np.abs(c), 26) * 34, 0, 1); k = lambda m: round(float(.34 + .60 * hard[m]), 2)
    line = [[int(m), round(float(d[m]), 2), k(m)] for m in range(0, len(d) - 6, 10)] + [[round(END, 1), round(float(d[0]), 2), k(0)]]; Q = np.random.default_rng(29); marks = []
    for m, sd in BENDS:
        for _ in range(3): L = Q.uniform(18, 42); e = m - Q.uniform(2, 22); a = float(d[int(e - L) % len(d)]) + Q.uniform(-1.3, 1.3); marks.append([round(e - L, 1), round(e, 1), round(float(np.clip(a, -3.6, 3.6)), 2), round(float(np.clip(a + sd * Q.uniform(.3, 1.4), -3.6, 3.6)), 2), round(Q.uniform(.45, .9), 2)])
    return {'marks': marks, 'line': line}
def apply(S, api): S['road']['rubber'] = rubber()
