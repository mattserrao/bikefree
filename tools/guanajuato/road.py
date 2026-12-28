"""The open streets' pavements and kerbs (the sunk ones have their own: ways.py). [guanajuato, 28 Dec 2026]"""
from .rd import K, SUNK
from .ways import HALF


def apply(S, api):
    k = lambda v: 5 * round(v / 5); (a, b), (c, d) = SUNK; w = [(0, k(a), 3.1), (k(b), K(2325), 3.1), (K(2325), K(7000), 1.5), (K(7000), k(c), 3.1), (8440, None, 3.1)]
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'asphalt': '#7c746a', 'walk': '#a89a86', 'kerb': '#c9baa2', 'stone': '#a89a86', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': p, 'toM': api['END'] if q is None else q, 'left': HALF, 'right': HALF, 'walkL': v, 'walkR': v, 'beyond': 'none'} for p, q, v in w]}
