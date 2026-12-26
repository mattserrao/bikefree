"""The bends: every leg stands on a pale coped wall (terraceWalls), so that from above and from below the road reads as one line laid down the mountain."""
import math
import numpy as np
from scipy.signal import find_peaks
from . import build as B, land, way as W
PALE = {'color': '#c9bea2', 'cope': '#e9e2cd', 'verge': '#b9ad90', 'side': 'fall', 'offM': 4.25, 'parapetM': .66, 'leanM': .2, 'maxM': 13, 'pierM': 0, 'minDropM': 1.1}


def tips():
    """the innermost metre of every tight bend"""
    h = np.unwrap(np.arctan2(W.FX, -W.FZ)); k = np.abs(np.gradient(h)); k = np.convolve(k, np.ones(9) / 9, 'same'); return [int(W.M[i]) for i in find_peaks(k, height=1 / 26., distance=30)[0]]


def apply(S, api):
    T = tips(); S['terraceWalls'] = S.get('terraceWalls', []) + [{**PALE, 'fromM': a, 'toM': b} for a, b in land.STACK if a < 9200]; spans = []
    for a, b in land.STACK:
        cut = [a + 7, *[m for m in T if a + 20 < m < b - 20], b - 7]; spans += [[p + (7 if i else 0), q - 7] for i, (p, q) in enumerate(zip(cut, cut[1:])) if q - p > 30]
    S['groundMesh'].update(easeM=[5.4, 24], terraces=spans); S['hairpinWalls']['skip'] = [list(q) for q in land.STACK]
    # the land beside the wall's foot, exactly: ten-metre cells of ground cannot follow a wall and stood before it as a row of teeth. Each cut reaches over the next: the land asks by the road's own points, ten metres apart
    pits = []; h = np.unwrap(np.radians([W.head(m) for m in W.M]))
    for a, b in land.STACK:
        for m in np.arange(a + 4, b - 4, 12.):
            c, e = min(m + 6, b - 5), min(b - 4, m + 12); up = B.hill(c); low = 'left' if up == 'right' else 'right'; sd = 1 if low == 'right' else -1; turn = h[W.idx(c + 9)] - h[W.idx(c - 9)]
            if abs(turn) > .7 and (turn > 0) == (sd > 0): continue      # (the inside of a bend's tip stays level right across)
            d = -min(B.over(c, r * sd) for r in (7, 9, 11, 13))
            if d > 1.6: pits.append({'fromM': round(float(max(a, m - 6)), 1), 'toM': round(float(min(b, e + 6)), 1), 'side': low, 'startM': 4.6, 'pitM': round(min(d, 10.), 1)})
    S['sunkLanes'] = pits; S['switchbacks'] = False      # (its even bank between two legs would fill the cut in again)
    S['qcAccept'] = [{'check': c, 'fromM': a - 14, 'toM': b + 14, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from above, from below and from the saddle: no gap, nothing through the road)'} for a, b in land.STACK for c in ('road-floating', 'mesh-coarse', 'verge-step')]
