"""What is built and what fell down: the rivers and their bridges, the old swing bridge at the Tūtoko, mossy rocks and logs in the wood, boulders under the walls."""
import json, os, random
from .chance import scatter
HERE = os.path.dirname(os.path.abspath(__file__))
WATER, SWIFT = '#1f4744', '#2b5450'
BRIDGES = [('Tūtoko River', 3548, 3612), ('Donne River', 6748, 6796), ('The Chasm', 9504, 9546), ('Cleddau River', 11012, 11056)]


def apply(S, api):
    put, up, dn, R, END, FIN, T0, T1 = (api[k] for k in ('put', 'up', 'dn', 'R', 'END', 'FIN', 'T0', 'T1')); P = S['place']; S['kits'] = S['kits'] + ['models/falls/bush.json']
    rv = json.load(open(os.path.join(HERE, 'rivers.json')))
    S['streams'] = [{'name': f'{n} {i + 1}', 'path': p, 'widthM': {'Cleddau River': 17, 'Tūtoko River': 16, 'Cleddau River South Branch': 7}.get(n, 9), 'minRoadM': 13, 'belowRoadM': 3, 'color': SWIFT if 'Branch' in n else WATER} for n, L in rv.items() for i, p in enumerate(L)]
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': f'{n} Bridge', 'style': 'haunch'} for n, a, b in BRIDGES]; S['bridgeColors'] = {'structure': '#8f918a', 'rail': '#b9bab2'}
    # the walls pour: more and wider falls than life, down every hollow the road looks at
    S['mountainRoad']['waterfalls'] = api['falls']('milford', ((2300, 5000), (8700, 10800)), random.Random(5), reach=(200, 1500), n=26, gap=240, wide=(8, 20)) + api['falls']('milford', ((10900, T0 - 60),), random.Random(7), reach=(130, 1500), n=64, gap=130, wide=(12, 34))
    # the crags are the engine's own now, the old logs too
    P[:] = [q for q in P if q['asset'] not in ('nz_crag', 'nz_cragb', 'nz_mosslog', 'nz_hut')]
    along = lambda m, sd, l, name, **o: put(name, m, sd, l, facing='along', unlessBuilt=3, **o); off = lambda m: not any(a - 24 < m < b + 24 for _, a, b in BRIDGES)
    P += [along(m, sd, l, 'fc_log', rot=r, scale=s, lean=True, clearM=3) for m, sd, l, r, s in scatter(R, 900, 12700, 230, (9, 15), (80, 100), (.7, 1.05)) if off(m)]
    for a, b, step in ((1300, 3400, 210), (3750, 8350, 120), (8950, 11000, 60), (11080, 13300, 95)):
        P += [along(m, sd, l, 'fc_mossrock', rot=r, scale=s, clearM=2) for m, sd, l, r, s in scatter(R, a, b, step, (6.9, 11), (0, 360), (.6, 1.5)) if off(m)]
    for q in P:
        d = {'fc_mossrock': .4, 'fc_log': .3}.get(q['asset'])
        if d: q['y'] = -round(d * q.get('scale', 1), 2)
    S['mountainRoad']['chevrons']['chevronDeg'] = 78
