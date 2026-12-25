"""The places that two rounds of looking found empty: slopes above a wall, open corners, a bare cutting. Everything here is tried against houses, streets and the road first (clear)."""
from . import KABC, KN5, LEAVE, FOOT, COB, HEAD, viewed
from .road import edge, kerb
import math
import numpy as np


def apply(S, api):
    M, R, clear, off = api['M'], api['R'], api['clear'], api['free']; T = S['street']['items']; name = {1: 'right', -1: 'left'}; n = [0, 0]
    LINE = np.array([M.at(v) for v in np.arange(0, M.end, 2.)])
    def put(q, s, sd, l, rot=0):      # (never in the other pass's road)
        p = M.off(s, sd * l)
        if np.hypot(LINE[:, 0] - p[0], LINE[:, 1] - p[1]).min() < (7.4 if q == 'kg_hedge' else 6.4): return
        T.append({'asset': q, 'atM': round(s, 1), 'side': name[sd], 'lat': round(l, 2), 'r': .5, 'rot': round(rot, 1)}); n[0] += 1
    def tree(s, sd, l, sp, k): S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 1), 'everyM': 5, 'species': [sp], 'sides': name[sd], 'gap': 0, 'scale': round(k, 2)}); n[1] += 1
    # the slopes on the way down to Kimihurura: bananas in clumps, beds of beans and flowers, small porches with a lamp
    for a, b, sd, far in ((LEAVE + 20, FOOT - 10, -1, 46), (LEAVE + 20, FOOT - 6, 1, 52)):
        s, k = a, 0
        while s < b:
            for l in range(12, far, 8):
                k += 1; u, w = s + R.uniform(-2.5, 2.5), l + R.uniform(-2, 2)
                if viewed(s, sd, 6) or not clear(M.off(u, sd * w), 2.0): continue
                q = k % 7
                if q in (0, 3): tree(u, sd, w, ('platano0', 'platano1')[k % 2], R.uniform(.7, 1.0))
                elif q == 1: put('kg_bed', u, sd, w, R.uniform(-12, 12))
                elif q == 4: put('kg_porch' if l > 18 else 'kg_bed', u, sd, w, R.uniform(-10, 10))
                elif q == 5: tree(u, sd, w, ('mango0', 'guamo0')[k % 2], R.uniform(.5, .75))
            s += 8.5
    # two open corners by KN 5: kiosks, tables and motorcycles on what was bare paving
    for a, b, sd in ((10640, 10860, 1), (11020, 11150, -1), (10120, 10330, -1)):
        s, k = a, 0
        while s < b:
            for j, l in enumerate((3.4, 9.5, 15.5, 22)):
                w = kerb(s, sd) + l; k += 1
                if off(s, sd, 1.6) and clear(M.off(s, sd * w), 2.2) and (k + j) % 3 != 2: put(('kg_bed', 'kg_ikawa', 'kg_table0', 'kg_bed', 'kg_soko0', 'kg_table1', 'kg_cones', 'kg_salon')[k % 8], s, sd, w, R.uniform(-8, 8))
            s += 7.5
    # the cutting at the head of the climb: a dark stone wall stands before it, with steps and flowers over it
    S['street']['fences'].append({'fromM': HEAD - 60, 'toM': HEAD + 60, 'side': 'right', 'asset': 'kg_roche', 'stepM': 4.0, 'back': .25, 'tight': 1, 'clearM': .6})
    for s in range(int(HEAD) - 56, int(HEAD) + 60, 7):
        for l in (10, 15, 21):
            if clear(M.off(s, l), 1.8): tree(s + R.uniform(-2, 2), 1, l, ('platano0', 'gualanday0', 'guamo0')[(s + l) % 3], R.uniform(.5, .8))
    # behind the wide pavement of KN 5's start, and the green slope under the dome on the way home: gardens with lit porches and lamps, never higher than the view allows
    for a, b, sd, l0, l1, low in ((10560, 10900, 1, 26, 74, 0), (14160, 14800, 1, 26, 66, 1), (13995, 14125, -1, 9, 34, 0), (10440, 10500, -1, 8, 45, 0), (14772, 14975, 1, 13, 48, 1)):
        s, k = a, 0
        while s < b:
            for l in range(l0, l1, 9):
                k += 1; u, w = s + R.uniform(-2.5, 2.5), l + R.uniform(-2.5, 2.5)
                if not clear(M.off(u, sd * w), 2.2): continue
                q = (k * 5) % 9
                if q in (0, 4): put('kg_porch' if l > 20 else 'kg_table1', u, sd, w, R.uniform(-15, 15))
                elif q in (1, 6): put('kg_bed', u, sd, w, R.uniform(-20, 20))
                elif q == 2: put('kg_lampk', u, sd, w)
                elif q == 7: put('kg_hedge', u, sd, w, R.uniform(-8, 8))
                elif not low: tree(u, sd, w, ('guamo0', 'platano0', 'gualanday0')[k % 3], R.uniform(.5, .8))
            s += 9
    # the forecourt's open middle: rings of flowers with a flag, lamps, coffee tables, stalls
    for j, s in enumerate(range(15045, 15300, 21)):
        for i, l in enumerate((19, 28, 37, 47)):
            if clear(M.off(s, l), 2.4): put((('kg_bed', 'kg_table0', 'kg_bed', 'kg_ikawa'), ('kg_lampk', 'kg_bed', 'kg_table1', 'kg_bed'), ('kg_soko0', 'kg_bed', 'kg_lampk', 'kg_table0'))[j % 3][i], s + (i % 2) * 6, 1, l, R.uniform(-10, 10))
    for j, s in enumerate(range(15050, 15300, 17)):
        for i, l in enumerate((16.5, 25)):
            if clear(M.off(s, -l), 2.2): put((('kg_bed', 'kg_table1'), ('kg_brochette', 'kg_bed'), ('kg_lampk', 'kg_cones'))[j % 3][i], s, -1, l, R.uniform(-8, 8))
    # where KN 5's two ways part: the flower strip right up to the point, two rows of hedge on the bank between them
    for i in range(6):
        u = KN5 + 13.5 + i * 5.2; o = M.other(u, 16)
        if o and 9.2 < o[0] < 12.6: T.append({'asset': 'kg_strip', 'atM': round(u, 1), 'side': 'left', 'lat': round(o[0] / 2, 2), 'r': .1, 'foot': False, 'rot': 0})
    for i in range(14):
        for l in (6.3, 7.9, 9.6):
            u = 14786 + i * 4.1; d = min(float(math.dist(M.off(u, -l), M.at(v))) for v in range(10470, 10540, 2))
            if d > 6.2 and u > 14806: put('kg_hedge', u, -1, l)
    # the light of the forecourt: soft pools all over it, so that it is one lit square from the barriers to the terrace
    from .city import DOME; x, z = (float(v) for v in M.xy(*DOME)); spots = []
    for r, m in ((112, 26), (146, 34), (182, 42)):
        for i in range(m):
            t = i / m * 6.2832; px, pz = x + r * math.cos(t), z + r * math.sin(t); s_, l_ = M.find(px, pz)
            if 14985 < s_ < 15470 and l_ > 14: spots.append({'atM': round(s_, 1), 'side': 'right', 'lat': round(l_, 1), 'r': 34, 'p': .34, 'color': '#ffd09a'})
    for s in range(14200, 14780, 40): spots.append({'atM': s, 'side': 'right', 'lat': 24, 'r': 26, 'p': .3, 'color': '#ffd09a'})
    S['cityBlocks']['lightSpots'] = spots; S['cityBlocks']['lightPaving'] = 1
    S['vegetation']['offPaving'] = True      # (no shrub through the stones of a square)
    print('kigali: mended', *n)
