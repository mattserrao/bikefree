"""[tokyo treatment, 24 Dec 2026] The road part. One carriageway from kerb to kerb, wet from a spring shower, wettest under Ginza's signs; every real street that leaves it, in place of the wide bare corners; no car where the race's people stand."""
import json, math, os
from . import RIDE

HERE = os.path.dirname(os.path.abspath(__file__)); CORNERS = (325, 790, 1180, 1465, 2235, 4035, 7095)
SKIP = {799.9, 6084.5, 4039.9, 4073.9, 4445.4, 4515.9}      # (it is the lap's own way on; it ends in the moat; these run into the hill, whose ground comes up through them: a square and a lawn there)
CLEAR = [(-60, 325), (1060, 1395), (3540, 3660), (5625, 6066), (6960, 7480)]      # the barriers, and a car's length more


def cut(zones, spans):
    """the stretches with these spans taken out (nothing shorter than 12 m is kept)"""
    out = []
    for q in zones:
        L = [(q['fromM'], q['toM'])]
        for a, b in spans: L = [p for u, v in L for p in ((u, min(v, a)), (max(u, b), v)) if p[1] - p[0] > 12]
        out += [{**q, 'fromM': a, 'toM': b} for a, b in L]
    return out


def way(q): w = q['way']; e = w[min(5, len(w) - 1)]; return math.atan2(e[1] - w[0][1], e[0] - w[0][0])
def apart(a, b): return abs((way(a) - way(b) + math.pi) % (2 * math.pi) - math.pi)


def apply(S, api):
    END = api['END']; A = S['avenue']; T = S['street']
    S['road'].update(one=1, summer=1, wear=.92, damp=[[0, .92], [330, .82], [1100, .76], [2300, .68], [2950, .42], [4000, .46], [4400, .64], [6100, .72], [6500, .78], [6800, .92], [END, .92]])
    seen, streets = [], []
    for q in json.load(open(os.path.join(HERE, 'junctions.json'))):
        if q['s'] in SKIP: continue
        s, sd = round(q['s'] * RIDE, 1), q['side']
        if 1500 < s < 2215 or s < 24 or s > END - 24 or any(a[1] == sd and abs(a[0] - s) < 22 and apart(a[2], q) < 1 for a in seen): continue      # (two at one corner: the street that goes on, and the one across)
        seen.append((s, sd, q)); streets.append({'s': s, 'side': sd, 'name': q['name'].split(';')[0], 'hw': min(q['hw'], 6), 'L': q['L'], 'way': q['way'], 'cars': 0, **({'one': 1} if q['one'] else {})})
    TACTILE = [[q['fromM'], q['toM']] for q in A['stretches'] if q.get('beyond') == 'street' and not q.get('beyondL')]      # (the city's streets; not the park, not the moat's path)
    for q in A['stretches']:
        for k in ('beyond', 'beyondL', 'beyondR'):
            if q.get(k) == 'street': q[k] = 'stone'
    A.update(one=1, summer=1, smooth=1, tactile=TACTILE, asphalt='#77787a', junctions=[], streets=streets, crossings=sorted([*A['crossings'], *(m + d for m in CORNERS for d in (-30, 30))]),
             scramble=7095, scrambleM=26, scrambleOut=9)
    # lane lines: the middle, and a lane each way where the street is broad enough
    A['lines'] = [{'fromM': 34, 'toM': END, 'lat': 0, 'on': 5, 'every': 10, 'w': .14}] + [{'fromM': q['fromM'] + 8, 'toM': q['toM'] - 8, 'lat': sg * 3.5, 'on': 5, 'every': 10, 'w': .13} for q in A['stretches'] if q['toM'] - q['fromM'] > 40 for k, sg in (('left', -1), ('right', 1)) if q[k] > 6]
    S['place'] += [{**k, 'atM': m, 'lateralM': 10} for k in [next(p for p in S['place'] if p['asset'] == 'jp_saku' and p.get('side') == 'left' and p.get('atM') == 5464)] for m in range(5476, 5646, 12)]
    for p in S['place']:
        if p['asset'] == 'jp_saku' and p.get('side') == 'left' and 5400 < p.get('atM', 0) < 5476: p['lateralM'] = round(9.4 + .6 * (p['atM'] - 5400) / 76, 2)      # (it closes on the wider pavement in one line)      # (the moat's railing had a gap there)
    T['drive'] = 'right'
    # the race's people have the kerb to themselves (the engine lays the street without knowing of them: js/engine/world.js drops raceDay first)
    for q in [q for q in T['zones'] if q['set'] == 'shops' and q['fromM'] < 1085 < q['toM']]: T['zones'].append({**q, 'fromM': 1085, 'set': 'ginza'}); q['toM'] = 1085      # (no scooters behind the people)
    T['cars'] = cut(T['cars'], CLEAR + [(m - 34, m + 34) for m in CORNERS] + [(q['s'] - q['hw'] - 9, q['s'] + q['hw'] + 9) for q in streets if q['hw'] > 4]); T['items'] = [q for q in T['items'] if not (q['asset'] == 'teamcar' and any(a < q['atM'] < b for a, b in CLEAR))]
