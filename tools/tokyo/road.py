"""[tokyo treatment, 24 Dec 2026] The road part. One carriageway from kerb to kerb, wet from a spring shower, wettest under Ginza's signs; every real street that leaves it, in place of the wide bare corners; no car where the race's people stand."""
import json, os
from . import RIDE

HERE = os.path.dirname(os.path.abspath(__file__)); CORNERS = (325, 790, 1180, 1465, 1675, 2060, 2235, 4035)
SKIP = {799.9}      # (it is the lap's own way on)
CLEAR = [(-60, 325), (1060, 1395), (3540, 3660), (5625, 6066), (6960, 7480)]      # the barriers, and a car's length more


def cut(zones, spans):
    """the stretches with these spans taken out (nothing shorter than 12 m is kept)"""
    out = []
    for q in zones:
        L = [(q['fromM'], q['toM'])]
        for a, b in spans: L = [p for u, v in L for p in ((u, min(v, a)), (max(u, b), v)) if p[1] - p[0] > 12]
        out += [{**q, 'fromM': a, 'toM': b} for a, b in L]
    return out


def apply(S, api):
    END = api['END']; A = S['avenue']; T = S['street']
    S['road'].update(one=1, summer=1, wear=.92, damp=[[0, .92], [330, .82], [1100, .6], [2300, .5], [2950, .3], [4000, .34], [4400, .5], [6100, .62], [6500, .78], [6800, .92], [END, .92]])
    seen, streets = [], []
    for q in json.load(open(os.path.join(HERE, 'junctions.json'))):
        if q['s'] in SKIP: continue
        s, sd = round(q['s'] * RIDE, 1), q['side']
        if s < 24 or s > END - 24 or any(a[1] == sd and abs(a[0] - s) < 22 for a in seen): continue
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'].split(';')[0], 'hw': min(q['hw'], 6), 'L': q['L'], 'way': q['way'], 'cars': 0, **({'one': 1} if q['one'] else {})})
    for q in A['stretches']:
        for k in ('beyond', 'beyondL', 'beyondR'):
            if q.get(k) == 'street': q[k] = 'stone'
    A.update(one=1, summer=1, smooth=1, tactile=1, asphalt='#77787a', junctions=[], streets=streets, crossings=sorted([*A['crossings'], *(m + d for m in CORNERS for d in (-30, 30))]))
    # the race's people have the kerb to themselves (the engine lays the street without knowing of them: js/engine/world.js drops raceDay first)
    T['cars'] = cut(T['cars'], CLEAR); T['items'] = [q for q in T['items'] if not (q['asset'] == 'teamcar' and any(a < q['atM'] < b for a, b in CLEAR))]
