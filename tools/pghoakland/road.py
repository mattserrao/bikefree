"""[pittsburgh showcase, second polish, 22 Dec 2026] The road, its junctions, kerbs and snow, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py).

One carriageway from kerb to kerb (js/engine/one-road.js), damp, with stone sills where the surface changes; the streets that leave it, read off the map (junctions.py, junctions.json) and laid by
js/world/toolbox/roadside/side-streets.js; signals and name signs (road_kit.py)."""
import json, math, os, re


def samples(ROOT):
    """The road's own points: metres along, as the app counts them (a floor or a zone that must meet another begins at one of these)."""
    P = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(os.path.join(ROOT, 'routes/parks/pghoakland.gpx')).read())]; D = [0]
    for (a, b), (c, d) in zip(P, P[1:]): p, q = math.radians(a), math.radians(c); h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(d - b) / 2) ** 2; D.append(D[-1] + 2 * 6371000 * math.asin(math.sqrt(h)))
    return D


def apply(S, api):
    from pghoakland.road_kit import slug
    at, z, it, B, ROOT, END = api['at'], api['z'], api['it'], api['B'], api['ROOT'], api['END']; T, A, R = S['street'], S['avenue'], S['road']; D = samples(ROOT); LAP = D[-1]
    # ---- where one paving gives way to another: one metre for road, lanes, kerbs, pavements and Phipps' own floor
    IN, OUT = min(d for d in D if d >= api['GLASS'][0] - 6), max(d for d in D if d <= api['GLASS'][1] + 2); CUT, FREW, MKT, SQ = 9156, at('Frew Street') - 8, 96, at('Market Square') - 13
    stone = lambda a, b, **o: {'fromM': round(a, 2), 'toM': round(b, 2), 'surface': 'cobble', 'tone': 1, 'warm': 0, 'edges': False, 'centre': 0, **o}
    R.update(one=1, damp=.85, zones=[stone(0, MKT), {'fromM': MKT, 'toM': SQ, 'surface': 'worn', 'tone': 1, 'warm': 0, 'edges': False}, stone(CUT, FREW), stone(IN, OUT), stone(SQ, END + 1)])
    S['glasshouses'][0]['pathM'] = [round(IN - .4, 2), round(OUT + .4, 2)]
    A.update(one=1, stops=[round(IN, 2), round(OUT, 2)], sills=[round(q, 2) for q in (MKT + .5, CUT - .5, FREW + .5, IN - .5, OUT + .5, SQ - .5)])
    A['rails'] = [{'fromM': a - 1, 'toM': b + 1} for n, (a, b) in B.items() if n not in ('clemente', 'warhol')]
    # the way in and out of the glass is as wide as its own floor: kerb to kerb the brick and its stone band, pavements the flags
    Z = A['stretches']; near = {'left': 3.6, 'right': 3.6, 'walkL': 2.4, 'walkR': 2.4, 'beyond': 'none'}; out = []
    for q in Z:
        if q['toM'] == api['GLASS'][0]: out += [{**q, 'toM': round(IN - 34, 1)}, {**near, 'fromM': round(IN - 34, 1), 'toM': round(IN, 2)}]
        elif q['fromM'] == api['GLASS'][1]: out += [{**near, 'fromM': round(OUT, 2), 'toM': round(OUT + 26, 1)}, {**q, 'fromM': round(OUT + 26, 1)}]
        else: out.append(q)
    A['stretches'] = out
    # ---- the streets that leave
    J = json.load(open(os.path.join(ROOT, 'tools/pghoakland/junctions.json'))); big = ('trunk', 'primary', 'secondary', 'tertiary'); st, last = [], -99
    LIT = [q['s'] for q in J if q['kind'] in big and (q['s'] < 6300 or q['s'] > 6300) and not (9560 < q['s'] < 10260)]; sig = []
    for s in LIT:      # (signals no closer than a block)
        if not sig or s - sig[-1] > 60 or s - sig[-1] < 12: sig.append(s)
    for q in J: st.append({'s': q['s'], 'side': q['side'], 'name': q['name'], 'sign': slug(q['name']), 'hw': q['hw'], 'L': q['L'], 'way': q['way'], **({'one': 1} if q['one'] else {}), **({'signal': 1} if q['s'] in sig else {}), **({'yellow': 1} if q['kind'] in big and not q['one'] else {})})
    A['streets'] = st; T.setdefault('kits', []).append('models/pittsburgh/road.json')
    T['items'] = [q for q in T['items'] if q['asset'] != 'sidelamp']      # (each street has its own lamps now)
    F = S['festive']; F.setdefault('clear', []); F['clear'] += [[round(s - 15), round(s + 15)] for s in sorted({round(s / 8) * 8 for s in sig})]
    T['every'] = [{**q, 'lat': q['lat']} for q in T['every']]
