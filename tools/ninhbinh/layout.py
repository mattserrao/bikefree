"""Where the houses stand: (model, metre on the plan, side −1 left | 1 right, metres from the road's middle to the front wall, turn). places.py sets them down; surface.py keeps the rice out of their yards."""
import random
from . import plan
W = {**{f'pho{k}': w for k, w in enumerate((5.0, 5.6, 4.8, 6.0, 5.2, 5.4))}, **{f'nha{k}': w for k, w in enumerate((11.0, 9.4, 12.6, 10.2))}, 'dinh': 21., 'ben': 13.}
DEEP = {'pho': 10., 'nha': 7., 'dinh': 13., 'ben': 8.}


def row(a, b, sd, lat, seed, lanes=(), gap=.12):
    """town houses wall to wall from metre a to b; a lane 3.4 m wide where one is asked for"""
    R = random.Random(seed); out, m, was = [], a, -1
    while True:
        k = R.choice([q for q in range(6) if q != was]); was = k; w = W[f'pho{k}']
        for g in lanes:
            if m < g < m + w + 1.5: m = g + 1.7
        if m + w > b: return out
        out.append((f'pho{k}', m + w / 2, sd, lat + R.choice((0, 0, .25, .5)), 0)); m += w + gap


HOUSES = []
# Tam Cốc's street, along the landing: the right side wall to wall
HOUSES += row(14, 196, 1, 9.2, 3, (92,)) + row(222, 452, 1, 9.2, 5, (318, 396)) + row(282, 440, -1, 0, 7)[:0]
HOUSES += [('dinh', 209.0, 1, 22, 0)]
HOUSES += row(22232 - 6, 22286, 1, 9.2, 11)
# farms along the river
HOUSES += [('nha0', 760, 1, 13, 0), ('nha2', 1020, 1, 16, 8), ('nha1', 1046, 1, 14, -6), ('nha3', 1705, 1, 13, 5), ('nha0', 1738, 1, 15, -8), ('nha2', 2150, 1, 15, 0), ('nha1', 2560, -1, 13, 6), ('nha3', 2590, -1, 15, -5), ('nha0', 3120, -1, 14, 0)]
# the hamlet behind Hoa Lư's far gate, and gardens before the near one
HOUSES += [('nha1', 10180, 1, 14, 0), ('nha2', 10260, -1, 14, 6), ('nha0', 10330, 1, 16, -6), ('nha3', 11900, 1, 13, 0), ('nha0', 11925, -1, 14, 5), ('nha2', 11955, 1, 15, -6), ('nha1', 11985, -1, 13, 0), ('nha3', 12040, -1, 15, 8), ('nha0', 12062, 1, 13, 0), ('nha1', 12420, 1, 14, 0), ('nha2', 12640, -1, 15, 0)]
# the hamlet at the foot of the climb
HOUSES += [('nha2', 15850, 1, 13, 0), ('nha0', 15882, -1, 13, 4), ('nha1', 15905, 1, 14, -5), ('nha3', 15935, -1, 14, 0), ('nha0', 15965, 1, 13, 6), ('nha2', 15995, -1, 15, -4)]
# the hamlet among the ripe rice
HOUSES += [('nha3', 20110, 1, 13, 0), ('nha0', 20138, -1, 13, 5), ('nha2', 20160, 1, 15, -6), ('nha1', 20185, -1, 14, 0), ('nha0', 20212, 1, 13, 4), ('nha3', 20240, -1, 14, -6), ('nha1', 20262, 1, 14, 0), ('nha2', 20300, -1, 13, 0), ('nha2', 20900, 1, 15, 4), ('nha0', 21420, 1, 14, 0), ('nha1', 21446, 1, 15, -8)]


def yards():
    """[(x, y, radius)] no rice here"""
    out = []
    for a, m, sd, lat, _ in HOUSES: k = a.rstrip('0123456789'); x, y = plan.at(m, sd * (lat + DEEP[k] / 2)); out.append((float(x), float(y), max(W[a], DEEP[k]) * .5 + 5.5))
    return out
