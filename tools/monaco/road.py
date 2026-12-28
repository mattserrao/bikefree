"""One carriageway from kerb to kerb, its pavements by stretch, side by side with what ways.py lays. [monaco, 27 Dec 2026]"""
from .rd import END, HAIRPIN, MIRABEAU, TUN0, TUN1
from .ways import HALF


def walks():
    k = lambda v: 5 * round(v / 5); return [(0, k(MIRABEAU + 40), 3.0), (k(MIRABEAU + 40), k(HAIRPIN + 90), 1.5), (k(HAIRPIN + 90), k(TUN0), 3.0), (k(TUN0), k(TUN1), 1.9), (k(TUN1), None, 3.0)]
def apply(S, api):
    E = api['END']
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'asphalt': '#6f6e70', 'walk': '#b9b0a0', 'kerb': '#d8d0c0', 'stone': '#b9b0a0', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': a, 'toM': E if b is None else b, 'left': HALF, 'right': HALF, 'walkL': w, 'walkR': w, 'beyond': 'none'} for a, b, w in walks()]}
    S['road']['rubber'] = rubber()


def rubber():
    """black tyre marks where the wheels brake for a bend, and the line everybody takes through it, wide in, close to the inner kerb, wide out (js/engine/one-road.js "rubber")"""
    import numpy as np
    from scipy.ndimage import gaussian_filter1d as g
    from . import rd
    from .rd import CHICANE, DEVOTE, LAST, MASSENET, MIRABEAU, POOL, PORTIER, RASCASSE, SQUARE, TABAC
    c = np.gradient(np.unwrap(np.arctan2(rd._r[:, 0], rd._r[:, 1]))); c = np.convolve(np.r_[c[-6:], c, c[:6]], np.ones(13) / 13, 'same')[6:-6]; w = g(c, 11, mode='wrap') - .85 * g(c, 34, mode='wrap'); d = 2.3 * np.tanh(w * 60); hard = np.clip(g(np.abs(c), 26, mode='wrap') * 34, 0, 1); d = g(d, 6, mode='wrap')
    line = [[int(m), round(float(d[m]), 2), round(float(.38 + .62 * hard[m]), 2)] for m in range(0, len(d) - 4, 8)] + [[round(END, 1), round(float(d[0]), 2), round(float(.38 + .62 * hard[0]), 2)]]
    Q = np.random.default_rng(29); marks = []
    for m, sd in ((DEVOTE, 1), (MASSENET, -1), (SQUARE + 6, 1), (MIRABEAU, 1), (HAIRPIN, -1), (PORTIER, 1), (CHICANE, -1), (TABAC, -1), (POOL, 1), (POOL + 190, -1), (RASCASSE, 1), (LAST, 1)):
        for k in range(3):
            L = Q.uniform(16, 38); e = m - Q.uniform(2, 20); a = float(np.interp(e - L, range(len(d)), d)) + Q.uniform(-1.1, 1.1); marks.append([round(e - L, 1), round(e, 1), round(float(np.clip(a, -2.9, 2.9)), 2), round(float(np.clip(a + sd * Q.uniform(.3, 1.2), -2.9, 2.9)), 2), round(Q.uniform(.45, .95), 2)])
    return {'marks': marks, 'line': line}
