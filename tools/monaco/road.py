"""One carriageway from kerb to kerb, its pavements by stretch, side by side with what ways.py lays. [monaco, 27 Dec 2026]"""
from .rd import END, HAIRPIN, MIRABEAU, TUN0, TUN1
from .ways import HALF


def walks():
    k = lambda v: 5 * round(v / 5); return [(0, k(MIRABEAU + 40), 3.0), (k(MIRABEAU + 40), k(HAIRPIN + 90), 1.5), (k(HAIRPIN + 90), k(TUN0), 3.0), (k(TUN0), k(TUN1), 1.9), (k(TUN1), None, 3.0)]
def apply(S, api):
    E = api['END']
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'asphalt': '#6f6e70', 'walk': '#b9b0a0', 'kerb': '#d8d0c0', 'stone': '#b9b0a0', 'junctions': [], 'crossings': [], 'streets': [], 'lines': [{'fromM': 2, 'toM': E, 'lat': sd * (HALF - .74), 'on': 4, 'every': 4, 'w': .12, 'phone': True} for sd in (-1, 1)], 'stretches': [{'fromM': a, 'toM': E if b is None else b, 'left': HALF, 'right': HALF, 'walkL': w, 'walkR': w, 'beyond': 'none'} for a, b, w in walks()]}
    S['road']['rubber'] = rubber(); S['road']['inlay'] = inlay()


def inlay():
    """[monaco 3] a street of many years: each quarter its own tone of asphalt and its own line of colour along the kerbs, that of its boards (on the ridden strip alone: in a tight bend it and the lane beside it do not measure the kerb alike, and the line was drawn twice); iron covers; the quarters' names from kerb to kerb (js/engine/road-inlay.js)"""
    from .rd import CHICANE, DEVOTE, LAST, MASSENET, PORTIER, POOL, RASCASSE, SQUARE, TABAC
    Q = ((0, DEVOTE - 20, '#c8202c', (1.85, 1.76, 1.62)), (DEVOTE - 20, MASSENET - 40, '#c8202c', (1.25, 1.24, 1.24)), (MASSENET - 40, SQUARE + 62, '#1f5a40', (2.15, 2.00, 1.78)), (SQUARE + 62, HAIRPIN - 60, '#2f6fa8', (1.45, 1.40, 1.34)), (HAIRPIN - 60, TUN0, '#c8202c', (1.62, 1.50, 1.36)), (TUN0, TUN1, '#e2b04a', (.96, .97, 1.0)), (TUN1, TABAC - 60, '#22427a', (1.50, 1.45, 1.38)), (TABAC - 60, POOL - 20, '#e2a21c', (1.25, 1.24, 1.24)), (POOL - 20, RASCASSE - 60, '#1f9fb4', (1.95, 1.90, 1.80)), (RASCASSE - 60, LAST + 20, '#e2a21c', (1.02, 1.0, .98)), (LAST + 20, END, '#c8202c', (1.85, 1.76, 1.62)))
    return {'wideM': HALF, 'spans': [{'fromM': round(a, 1), 'toM': round(b, 1), 'band': c, 'bandM': 1.42 if a == RASCASSE - 60 else .96, 'bandW': .30, 'tint': list(t), **({} if a == TUN0 else {'covers': True})} for a, b, c, t in Q], 'words': [{'atM': round(m, 1), 'text': t, 'w': 7.0, 'h': h, 'color': '#f6f0e0'} for m, t, h in ((250, 'BEAU RIVAGE', 8), (560, 'ALLEZ ALLEZ', 8), (MASSENET + 58, 'CASINO', 8), (HAIRPIN - 95, 'MIRABEAU', 8), (PORTIER - 60, 'PORTIER', 8), (TUN1 + 38, 'LE PORT', 8), (TABAC - 95, 'TABAC', 8), (POOL + 30, 'PISCINE', 8), (RASCASSE - 62, 'LA RASCASSE', 8), (LAST + 60, 'ALLEZ ALLEZ', 8))]}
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
