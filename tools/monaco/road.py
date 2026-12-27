"""One carriageway from kerb to kerb, its pavements by stretch, side by side with what ways.py lays. [monaco, 27 Dec 2026]"""
from .rd import END, HAIRPIN, MIRABEAU, TUN0, TUN1
from .ways import HALF


def walks():
    k = lambda v: 5 * round(v / 5); return [(0, k(MIRABEAU + 40), 3.0), (k(MIRABEAU + 40), k(HAIRPIN + 90), 1.5), (k(HAIRPIN + 90), k(TUN0), 3.0), (k(TUN0), k(TUN1), 1.9), (k(TUN1), None, 3.0)]
def apply(S, api):
    E = api['END']
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'asphalt': '#6f6e70', 'walk': '#b9b0a0', 'kerb': '#d8d0c0', 'stone': '#b9b0a0', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': a, 'toM': E if b is None else b, 'left': HALF, 'right': HALF, 'walkL': w, 'walkR': w, 'beyond': 'none'} for a, b, w in walks()]}
