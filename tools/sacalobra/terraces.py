"""Km 0.42–5.3: one dry-stone wall of pale limestone that runs on along the hill's side, olives on their terraces above it, a farm, a hut, a bar, a look-out over the sea at km 2.69."""
from . import build as B, land, way as W
from .build import hill, over, pin, put, row


RUNS = [(a, b, 1 if hill((a + b) / 2) == 'right' else -1) for a, b in ((560, 860), (1130, 1290), (1420, 1540), (1610, 1720), (2990, 3180), (3420, 3700), (3960, 4300), (4480, 4680), (4920, 5060), (262, 420), (5120, 5180))]
HOUSES = (690, 930, 1574, 2005, 3560, 3930, 3950, 4560, 5000, 4790)


def fits(m, s, l):
    """does a terrace wall stand well at this metre, l metres up the hill"""
    return .2 < over(m, s * (l + 2)) < 13 and all(abs(m - q) > 13 for q in HOUSES) and hill(m) == ('right' if s > 0 else 'left') and B.clear(*W.plan(m, s * (l + 2.5)), 3.5)


def walls(i):
    """the walls of run i: [(metres up the hill, its metres of the road)], none shorter than 18 m"""
    import numpy as np
    a, b, s = RUNS[i]; ms = np.arange(a, b + .1, 1.25); out = []
    for l in (13, 21, 29):
        ok = [fits(m, s, l) for m in ms] + [False]; j = 0
        for e, v in enumerate(ok):
            if not v:
                if e - j >= 15: out.append((l, ms[j:e]))
                j = e + 1
    return out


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
    for i, (a, b, s) in enumerate(RUNS):
        if not walls(i): continue
        sd = 'right' if s > 0 else 'left'; x, z = W.plan((a + b) / 2); pin(S, f'sc_tanca{i}', x, z, W.ele((a + b) / 2), 0, foot=False, held=True)
        S['treeRows'] = S.get('treeRows', []) + [row(a, b, 11, 16.5, sd, ['olivo0', 'olivo1'], 1.15, 34, .25)]
    for m, sd, l, n, t in ((1574, None, 15.5, 'sc_bar', 0), (690, None, 12, 'sc_caseta', 8), (930, None, 13, 'sc_casa7', 0), (2005, None, 12, 'sc_caseta', -6), (3560, None, 12.5, 'sc_caseta', 10), (3930, None, 15, 'sc_casa1', 0), (3950, None, 27, 'sc_casa6', 14), (4560, None, 12.5, 'sc_caseta', -8), (5000, None, 13, 'sc_casa4', 6), (4790, None, 12.5, 'sc_caseta', 5), (5760, 'right', 12.5, 'sc_caseta', -12), (7260, 'right', 12.5, 'sc_caseta', 10), (8480, 'right', 12.5, 'sc_caseta', -8)):
        sd = sd or hill(m); put(S, n, m, sd, l, rot=t, up=.15)
    for m in (640, 1236, 1660, 3630, 4210): put(S, 'sc_olivar', m, hill(m), 9.6, up=.05)
    # wind-bent pines where the rock beside the bends was bare
    S['treeRows'] += [row(a, b, 13, 9.5, 'right', ['pinocarrasco0'], .9, 15, .2) for a, b in ((6170, 6330), (7690, 7790))]
    # the turning to Cala Tuent, open to the road
    x, z = W.plan(2060); pin(S, 'sc_tuent', x, z, W.ele(2060), 0, foot=False, held=True)
    for g in S['mountainRoad']['guardwalls']: g['gaps'] = g.get('gaps', []) + [{'fromM': 2036, 'toM': 2076, 'side': -1}]
    put(S, 'sc_mirador', 2688, 'left', 13.5, face='away'); put(S, 'sc_bicis', 2674, 'left', 8.6); put(S, 'sc_punxada', 4146, hill(4146), 6.9)
