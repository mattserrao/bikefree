"""[fidelity budget, 30 Dec 2026] Chidorigafuchi, km 3.3-4.0: water where a black bank lay behind the fences. Two ponds (tools/tokyo/ponds.py) with lanterns, rowing boats, petals and lit cherries on their far shores; the dark pines and camphors that hung as black rags in the blossom stand lower and farther back."""
import math
from . import C, M
from .ponds import PONDS

LEVEL = {'花見池': 15.0, '桜雲池': 22.2}


def apply(S, api):
    T, CB, K = S['street'], S['cityBlocks'], S['sakura']; side = lambda sd: 'right' if sd > 0 else 'left'
    put = lambda a, m, sd, l, r=.3, **o: T['items'].append({'asset': a, 'atM': round(float(m), 1), 'side': side(sd), 'lat': round(float(l), 2), 'r': r, 'foot': False, **o})
    light = lambda m, sd, l, r, k, col='#ffd2c4': CB['lightSpots'].append({'atM': round(float(m), 1), 'side': side(sd), 'lat': round(float(l), 1), 'r': r, 'p': k, 'color': col})
    # ---- nothing stands in the water: the second row of cherries, picnics spread wide, pines
    def cut(rows, hit, keep_m=8):
        out = []
        for q in rows:
            if not hit(q): out.append(q); continue
            spans = [(q['fromM'], q['toM'])]
            for _, sd, a, b, *_ in PONDS:
                if q.get('side', q.get('sides')) != side(sd): continue
                spans = [(u, v) for p, r in spans for u, v in ((p, min(r, a - keep_m)), (max(p, b + keep_m), r)) if v - u > 10]
            out += [{**q, 'fromM': u, 'toM': v} for u, v in spans]
        return out
    K['rows'] = cut(K['rows'], lambda q: q['lateralM'] == 18.5)
    for q in T['every']:
        if q['asset'] == 'hanami' and q['side'] == 'right': q['spread'] = 3
    dark = [q for q in S['treeRows'] if 'kusu0' in q.get('species', ()) and q.get('latToM') and 3300 < q['fromM'] < 3330]; assert len(dark) == 2; S['treeRows'][:] = [q for q in S['treeRows'] if q not in dark]
    for a, b, sd, l in ((3310, 3692, -1, 54), (3700, 3990, -1, 88), (3310, 3424, 1, 88), (3434, 3530, 1, 54)): S['treeRows'].append({'fromM': a, 'toM': b, 'lateralM': l, 'latToM': l + 14, 'sides': side(sd), 'everyM': 21, 'species': ['kuromatsu0', 'keyaki0', 'kuromatsu1'], 'scale': .58})
    # ---- the ponds
    lanterns = S['waterLanterns'] = {'size': .52, 'colors': ['#ffb04a', '#ff8fa8', '#ffd48a', '#ff7f6a', '#ffc2cf'], 'seed': 33, 'y': 19.46, 'zones': [{'fromM': 3575, 'toM': 4010, 'side': 'right', 'lat': [30, 120], 'per100': 34, 'y': 19.46}]}
    for name, sd, a, b, n, f, w in PONDS:
        y = LEVEL[name]; lanterns['zones'].append({'fromM': a + 8, 'toM': b - 8, 'side': side(sd), 'lat': [n + 3, f - 8], 'per100': 46, 'y': y + .06}); K['rafts'].append({'fromM': a + 5, 'toM': b - 5, 'side': side(sd), 'lat': [n + 1, n + 16], 'y': y})
        shore = lambda m: f + w * math.sin((m - a) / 31) + w * .5 * math.sin((m - a) / 13)
        K['rows'] += [{'fromM': m, 'toM': m + 2, 'side': side(sd), 'lateralM': round(shore(m) + 9, 1), 'everyM': 12, 'jitterM': 0, 'scale': 1.12} for m in range(a + 4, b, 15)]
        for i, m in enumerate(range(a + 4, b, 15)): light(m, sd, shore(m) + 5, 17, .8); put('tk_andon', m + 7, sd, shore(m + 7) + 3.4, scale=1.5)
        for i, m in enumerate(range(a + 9, b, 17)): put('tk_andon', m, sd, n - 1.7, scale=1.1); light(m, sd, n - 2.5, 13, .5, '#ffdcb4')
        for i, m in enumerate(range(a + 26, b - 10, 44)): put(('kobune', 'kobune2')[i % 2], m, sd, n + 10 + 13 * ((i * 7) % 3) / 2, 2, rot=(i * 67) % 180, y=y + .06)
    T['items'] += [api['it'](k, m, 'right', lat=l, rot=q, y=19.46, r=2) for k, m, l, q in (('kobune', 3712, 44, 80), ('kobune2', 3806, 38, -20), ('kobune', 3872, 40, 30))]
