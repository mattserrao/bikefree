"""Km 0.42–5.3: one dry-stone wall of pale limestone that runs on along the hill's side, olives on their terraces above it, a farm, a hut, a bar, a look-out over the sea at km 2.69."""
from . import build as B, land, way as W
from .build import hill, over, pin, put, row


def runs(a, b):
    """stretches with the hill on one and the same side"""
    out = []
    for m in range(a, b + 1, 10):
        s = hill(m)
        if out and out[-1][2] == s: out[-1][1] = m
        else: out.append([m, m, s])
    return [q for q in out if q[1] - q[0] >= 40]


def apply(S, api):
    # (the parapet's own masonry, on the hill's side: one unbroken wall in the road's own line, no blocks laid end to end)
    G = S['mountainRoad']['guardwalls'][0]; open_ = [(2150, 2310), (1555, 1595), (3915, 3965), (674, 702), (922, 940), (1996, 2014), (4992, 5010), (3552, 3570), (4552, 4570)]
    shut = [{'fromM': a, 'toM': b} for a, b in open_]; at = 176
    for a, b, sd in runs(176, 5310):      # (left out: the side that falls, which has its own, and the metres between two runs)
        shut += [{'fromM': a, 'toM': b + 10, 'side': 1 if sd == 'left' else -1}, {'fromM': at, 'toM': a}]; at = b + 10
    S['mountainRoad']['guardwalls'].append({**{k: v for k, v in G.items() if k not in ('dropM', 'minRunM')}, 'fromM': 176, 'toM': 5310, 'where': 'cut', 'riseM': -99, 'gaps': shut})
    # terraces: where the hill goes up gently enough
    for a, b in ((560, 860), (1130, 1290), (1420, 1540), (2990, 3180), (3420, 3700), (3960, 4300), (4480, 4680), (4920, 5060), (262, 420), (5120, 5180)):
        sd = hill((a + b) / 2); s = 1 if sd == 'right' else -1
        for l in (13, 21, 29):
            m = a
            while m < b:
                up, x = over(m, s * (l + 2)), W.plan(m, s * (l + 2.5))
                if .2 < up < 13 and all(abs(m - q) > 17 for q in (690, 930, 1574, 2005, 3560, 3930, 3950, 4560, 5000, 4790)) and hill(m) == sd and B.clear(*x, 3.5): put(S, 'sc_marge', m, sd, l, foot=False)
                m += B.LONG / max(.7, 1 + (-s) * l * bend(m))
        S['treeRows'] = S.get('treeRows', []) + [row(a, b, 11, 16.5, sd, ['olivo0', 'olivo1'], 1.15, 34, .25)]
    for m, sd, l, n, t in ((1574, None, 15.5, 'sc_bar', 0), (690, None, 12, 'sc_caseta', 8), (930, None, 13, 'sc_casa7', 0), (2005, None, 12, 'sc_caseta', -6), (3560, None, 12.5, 'sc_caseta', 10), (3930, None, 15, 'sc_casa1', 0), (3950, None, 27, 'sc_casa6', 14), (4560, None, 12.5, 'sc_caseta', -8), (5000, None, 13, 'sc_casa4', 6), (4790, None, 12.5, 'sc_caseta', 5), (5760, 'right', 12.5, 'sc_caseta', -12)):
        sd = sd or hill(m); put(S, n, m, sd, l, rot=t, up=.15)
    put(S, 'sc_mirador', 2688, 'left', 13.5, face='away'); put(S, 'sc_bicis', 2674, 'left', 8.6); put(S, 'sc_punxada', 4146, hill(4146), 6.9)


def bend(m):
    import math
    a, b = math.radians(W.head(m - 6)), math.radians(W.head(m + 6)); return math.atan2(math.sin(b - a), math.cos(b - a)) / 12.
