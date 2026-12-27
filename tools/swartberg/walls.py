"""Thomas Bain's walls: stone laid dry under every leg of the road, so that from below, from above and from the saddle the whole climb stands on work done by hand (how they hold: tools/sacalobra/snake.py; their stones: js/engine/dry-stone.js)."""
import numpy as np
from scipy.signal import find_peaks
from . import plan as P, way as W
BAIN = {'side': 'fall', 'dry': True, 'stones': ['#ab937e', '#a08a77', '#b49d86', '#a3856f', '#a4937f'], 'color': '#bda690', 'cope': '#b8a18b', 'offM': 4.0, 'parapetM': .5, 'thickM': .62, 'leanM': .16, 'maxM': 13, 'pierM': 0, 'minDropM': 1.2, 'nearM': 4.0, 'verge': '#a98a6a', 'earth': True, 'coursesM': .6, 'blunt': True, 'closeM': 14, 'leastM': 18}
H = np.unwrap(np.radians([W.head(m) for m in W.M])); idx = lambda m: int(np.clip(round(m / W.STEP), 0, len(W.M) - 1))


LOOKOUT = [13006, 13050]


def tips():
    """the innermost metre of every tight bend"""
    k = np.abs(np.gradient(H, W.STEP)); k = np.convolve(k, np.ones(9) / 9, 'same'); return [int(W.M[i]) for i in find_peaks(k, height=1 / 30., distance=12)[0] if W.M[i] > P.WALLS[0]]


def inner(T, side):
    """no wall round the inside of a bend's tip: there it would fold over itself"""
    return [[m - 11, m + 11] for m in T if (H[idx(m + 10)] > H[idx(m - 10)]) == (side == 'right')]


def low(m):
    """the falling side at metre m and how far the land falls there"""
    d = {s: -min(W.beside(m, q * r) for r in (7, 9, 11, 13)) for s, q in (('left', -1), ('right', 1))}; s = max(d, key=d.get); return s, d[s]


def apply(S, api):
    T = tips(); A, B = P.WALLS; print('  bends:', len(T)); S['terraceWalls'] = [{**BAIN, 'side': s, 'fromM': A, 'toM': B, 'gaps': inner(T, s) + ([LOOKOUT] if s == 'right' else [])} for s in ('left', 'right')] + [{**BAIN, 'side': 'right', 'fromM': LOOKOUT[0] - 2, 'toM': LOOKOUT[1] + 2, 'minDropM': -9, 'leastM': 4}]      # (the lookout at 13.03 lies level with the road; its edge keeps a wall all the same)
    # the land beside the wall's foot, exactly: ten-metre cells of ground cannot follow a wall and stand before it as a row of teeth
    pits = []
    for m in np.arange(A + 4, B - 4, 12.):
        c, e = min(m + 6, B - 5), min(B - 4, m + 12); s, d = low(c); sd = 1 if s == 'right' else -1; turn = H[idx(c + 10)] - H[idx(c - 10)]
        if abs(turn) > .7 and (turn > 0) == (sd > 0) or any(p < m + 18 and q > m - 6 for p, q in inner(T, s)): continue      # (the inside of a bend's tip stays level right across)
        if d > 1.3: pits.append({'fromM': round(float(max(A, m - 6)), 1), 'toM': round(float(min(B, e + 6)), 1), 'side': s, 'startM': 3.2, 'outM': 9, 'pitM': round(min(d + 1.2, 10.5), 1)})
    S['sunkLanes'] = pits; S['switchbacks'] = False; spans = []
    for a, b in P.STACKS:
        cut = [a + 7, *[m for m in T if a + 20 < m < b - 20], b - 7]; spans += [[p + (17 if i else 0), q - (17 if i < len(cut) - 2 else 7)] for i, (p, q) in enumerate(zip(cut, cut[1:])) if q - p > 34]
    S['groundMesh'].update(easeM=[5.6, 20], terraces=spans, wallFeet=True); S.pop('hairpinWalls', None); S['mountainRoad']['chevrons'] = {'fromM': 99999, 'chevronDeg': 95}
    S['qcAccept'] = [{'check': c, 'fromM': A - 14, 'toM': B + 14, 'why': 'the outer edge stands on a dry-laid wall (scene "terraceWalls"): the land drops right behind it (looked at from above, from below and from the saddle: no gap, nothing through the road)'} for c in ('road-floating', 'mesh-coarse', 'verge-step')]
