"""The shore of False Bay: the penguins' cove among round granite, coves and boats, the cut cliff to Smitswinkel."""
import math
import numpy as np
from . import plan as P, way as W


def heaps(t):
    """round granite in heaps: the first in the middle, the others leaning about it, each set into its own ground"""
    R, turn = t.R, {}
    def other(c): turn[c] = turn.get(c, 0) + 1; return {'a': 'af', 'b': 'bg', 'c': 'chk', 'd': 'di', 'e': 'ej'}[c][turn[c] % (3 if c == 'c' else 2)]
    REACH = {'a': 2.9, 'b': 2.5, 'c': 1.7, 'd': 3.7, 'e': 1.7}
    def big(m, side, l, kinds, k, sink=1.):
        for i, c in enumerate(kinds):
            a = i * 2.4 + R.uniform(-.4, .4); r = 0 if not i else {'a': 5.6, 'b': 4.8, 'c': 4.2, 'd': 7.0, 'e': 4.0}[c] * k * R.uniform(.85, 1.1); mm, ll = m + r * math.cos(a), l + r * math.sin(a) * .9; s = round(k * R.uniform(.88, 1.12), 2); x, y = W.pos(mm, (1 if side == 'right' else -1) * ll)
            if ll < 6 or float(W.near(x, y)[0]) < 5.4 + REACH[c] * s: continue
            q = [float(W.ground(x + u * s, y + v * s)) for u, v in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6))]; t.big(f'cp_kransround_wornrock{other(c)}', mm, side, ll, r=REACH[c] * s * .8, scale=s, rot=R.randrange(360), y=-round((.30 * s + .35 * (max(q) - min(q))) * sink, 2), clearM=0, unlessBuilt=0)
    return big


def shore(m, lo=20, hi=420):
    """how far to the left the water begins"""
    for r in range(lo, hi, 4):
        if W.ground(*W.pos(m, -r)) < .1: return r
    return None


def apply(S, api):
    t, R = api['tool'], api['R']; big = heaps(t); a, b = P.COVE
    # ---- the cove: boulders to the edge of the road, gaps in which the beach and its birds show
    DECK = (2668, 2704); t.take(2686, 'left', 9, 17)
    for i, m in enumerate(range(a + 14, b - 10, 23)):
        if not DECK[0] - 10 < m < DECK[1] + 8: big(m + R.uniform(-4, 4), 'left', (12.5, 15, 11.6, 17)[i % 4], ('ace', 'bce', 'dc', 'cec')[i % 4], (.75, .9, 1.0, .7)[i % 4])
    for i, m in enumerate(range(a, b, 31)): big(m + R.uniform(-8, 8), 'left', (27, 33, 24)[i % 3], ('dacb', 'bdac', 'abce')[i % 3], (1.3, 1.7, 1.2)[i % 3], 1.3)
    for i, m in enumerate(range(a - 40, b + 50, 47)): big(m + R.uniform(-10, 10), 'left', (52, 62, 71)[i % 3], ('dabcc', 'adbc', 'ddac')[i % 3], (1.6, 2.1, 2.5)[i % 3], .8)
    for i, m in enumerate(range(a + 20, b, 64)): big(m, 'right', 10.5, ('ace', 'bce')[i % 2], (.7, .95, .8)[i % 3])
    for m in np.arange(*DECK, 4.): t.it('vlonder', m, 'left', 7.2, face='along', rot=90, y=round(W.ele(float(m)) - .42, 2), foot=False)
    for i in range(5): t.it(f'hok{i}', 2946 + 3.4 * i, 'left', 46, face='road', rot=180)
    # ---- coves further on: a heap every few turns of the pedals, by twos and threes, none where the bay itself is the view
    for i, m in enumerate((3480, 3560, 3660, 3700, 4080, 4170, 4330, 4390, 4560, 4840, 4910, 5110, 5180, 5420, 5490, 5900, 5990, 6190, 6260, 6480, 6680, 6740, 6980, 7060, 7300, 7380, 7600, 7820, 7890, 8080, 8160)):
        big(m, 'right', (10.8, 12.5, 11.4, 14)[i % 4], ('dace', 'bce', 'cce', 'dbcce')[i % 4], (.95, 1.2, .8, 1.3)[(i * 3) % 4])
        if i % 2: s = shore(m); s and s < 150 and big(m + 30, 'left', s - 3, ('dabc', 'adcb', 'ddac')[i % 3], (1.8, 2.3, 2.0)[i % 3], .6)
    for i, m in enumerate((3950, 4460, 4700, 5300, 6080, 6560, 7180, 7700)): big(m, 'left', 11.5, ('ce', 'ec', 'ac')[i % 3], (.8, .7, .75)[i % 3])
    # ---- Miller's Point: boats drawn up on the grass, a tidal pool, people
    for i, (m, l, r) in enumerate(((5668, 9.5, 70), (5677, 10.4, 84), (5686, 9.2, 96), (5697, 10.6, 78), (5774, 9.8, 100), (5785, 10.8, 82))): t.it(f'boot{i % 3}', m, 'left', l, face='road', rot=r, scale=1.15)
    t.it('tafel', 5730, 'left', 9); t.it('tafel', 5745, 'left', 11, rot=30); t.folk(5738, 'left', [7.5, 12], 8, 11, 'mixed', 'around'); s = shore(6000); 
    if s: x, y = W.pos(6000, -(s + 6)); t.pin('cp_kranspool_wornrock', x, y, W.head(6000) + 90, .05, scale=1.25)
    s = shore(4980) or 90; x, y = W.pos(4980, -(s + 16)); t.pin('cp_kransseal_wornrock', x, y, 40, .1, scale=1.9)
    # ---- the cut cliff: rock in level beds at the road's inner edge, piece to piece, broken off three times
    from math import dist
    pt = lambda m, l: W.pos(m, l); k = 0
    for u, v in ((8420, 8720), (8800, 9060), (9420, 9640), (9760, 10010)):
        m = float(u); t.big('cp_kranstier_wornrocka', m - 11, 'right', 11.5, r=5, scale=.55, clearM=0, unlessBuilt=0)
        while m < v:
            t.big(f"cp_kranscut_wornrock{'abcd'[(k * 3 + k // 5) % 4]}", m, 'right', 6.6, r=5, roadYM=-.12, lean=True, clearM=0, unlessBuilt=0); k += 1; d = 10.4
            while dist(pt(m, 7.4), pt(m + d, 7.4)) < 10.35 and d < 16: d += .4
            while dist(pt(m, 7.4), pt(m + d, 7.4)) > 10.75 and d > 6: d -= .3
            m += d
        t.big('cp_kranstier_wornrocka', m + 1, 'right', 11.5, r=5, scale=.55, clearM=0, unlessBuilt=0)
    for i, m in enumerate((8230, 8330, 9110, 9180, 9260, 9340, 10080, 10180, 10290)): big(m, 'right', (12, 10.8, 13)[i % 3], ('dace', 'ace', 'bce')[i % 3], (1.2, .9, 1.35)[i % 3])
    # white water at the rocks below, a breath out in the bay
    S['swellBursts'] = [{'atM': m, 'right': -(q + 14), 'y': 0, 'highM': h, 'wideM': h * .9, 'everyS': 8.6 + 1.3 * (i % 4), 'phase': round((i * .381) % 1, 2), 'puffs': 50, 'sizeM': 4.2} for i, (m, h) in enumerate(((2560, 7), (2850, 8), (3060, 7), (4360, 9), (5140, 8), (6700, 10), (7340, 11), (8120, 12), (8640, 13))) if (q := shore(m))]
    S['afloat'] = [{'asset': 'za_walvis', 'kind': 'surface', 'atM': m, 'right': -r, 'headDeg': d, 'scale': 1.6, 'phase': p, 'everyS': 15, 'upS': 7, 'deepM': 4, 'goM': 30} for m, r, d, p in ((3560, 230, 160, .1), (4760, 240, 190, .5), (4800, 300, 200, .62), (7060, 260, 150, .3), (8900, 330, 200, .0))] + [{'asset': 'za_skuit', 'kind': 'boat', 'atM': m, 'right': -r, 'headDeg': d, 'scale': 1.2, 'phase': p, 'heaveM': .5, 'pitchDeg': 4, 'rollDeg': 4} for m, r, d, p in ((360, 300, 60, .2), (1300, 330, 140, .6), (2300, 260, 90, .4), (5760, 210, 40, .8), (6500, 240, 120, .1))]
