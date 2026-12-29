"""The open streets' pavements and kerbs (the sunk ones have their own: ways.py). [guanajuato, 28 Dec 2026]"""
from .rd import K, SUNK
from .ways import HALF, WIDE


def apply(S, api):
    k = lambda v: 5 * round(v / 5); (a, b), (c, d) = SUNK; n = 7.1 - HALF; w = [(0, k(a), n, HALF), (k(b), K(2325), n, HALF), (K(2325), K(7000), 5.5 - WIDE, WIDE), (K(7000), k(c), n, HALF), (8440, None, n, HALF)]
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'asphalt': '#7c746a', 'walk': '#a89a86', 'kerb': '#c9baa2', 'stone': '#a89a86', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': p, 'toM': api['END'] if q is None else q, 'left': h, 'right': h, 'walkL': v, 'walkR': v, 'beyond': 'none'} for p, q, v, h in w]}
