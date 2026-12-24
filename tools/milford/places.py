"""What is built and what fell down: the rivers and their bridges, the old swing bridge at the Tūtoko, mossy rocks and logs in the wood, boulders under the walls."""
import json, math, os, random
from .chance import scatter
HERE = os.path.dirname(os.path.abspath(__file__))
WATER, SWIFT = '#1f4744', '#2b5450'
CHA = 9560
BRIDGES = [('Tūtoko River', 3548, 3612), ('Donne River', 6748, 6796), ('The Chasm', 9504, 9546), ('Cleddau River', 11012, 11056)]


def cross(line, m, lats):
    """[[lat, lon], ...] straight across the road at metre m, at these distances from its middle (- left)."""
    i = m // 10; f = m / 10 - i; k = math.cos(math.radians(line[0][0])) * 111320; (a, b, *_), (c, d, *_) = line[i - 1], line[i + 2]; dx, dy = (d - b) * k, (c - a) * 110950; L = math.hypot(dx, dy); la, lo = (line[i][j] + (line[i + 1][j] - line[i][j]) * f for j in (0, 1))
    return [[round(la - dx / L * q / 110950, 6), round(lo + dy / L * q / k, 6)] for q in lats]


def apply(S, api):
    put, up, dn, R, END, FIN, T0, T1 = (api[k] for k in ('put', 'up', 'dn', 'R', 'END', 'FIN', 'T0', 'T1')); P = S['place']; S['kits'] = S['kits'] + ['models/falls/bush.json', 'models/milford/road.json']; line = api['line']('milford')
    rv = json.load(open(os.path.join(HERE, 'rivers.json')))
    S['streams'] = [{'name': f'{n} {i + 1}', 'path': p, 'widthM': {'Cleddau River': 17, 'Tūtoko River': 16, 'Cleddau River South Branch': 4.5}.get(n, 9), 'minRoadM': 13, 'belowRoadM': 3, 'color': '#66807c' if 'South Branch' in n else SWIFT if 'Branch' in n else WATER, 'bank': '#5f6459'} for n, L in rv.items() for i, p in enumerate(L)]
    # the side creek at The Chasm: from the fall beside the road, under its bridge, into the Cleddau
    S['streams'].append({'name': 'Chasm Creek', 'path': cross(line, 9524, (-34, -20, 0, 25, 70, 130, 200)), 'widthM': 6, 'minRoadM': 12, 'belowRoadM': 4, 'color': SWIFT, 'bank': '#5f6459'})
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': f'{n} Bridge', 'style': 'haunch'} for n, a, b in BRIDGES]; S['bridgeColors'] = {'structure': '#8f918a', 'rail': '#b9bab2'}
    # the walls pour: more and wider falls than life, down every hollow the road looks at
    S['mountainRoad']['waterfalls'] = api['falls']('milford', ((2300, 5000), (8700, 10800)), random.Random(5), reach=(200, 1500), n=26, gap=240, wide=(8, 20)) + api['falls']('milford', ((10900, T0 - 60),), random.Random(7), reach=(130, 1500), n=64, gap=130, wide=(12, 34))
    # the crags are the engine's own now, the old logs too
    P[:] = [q for q in P if q['asset'] not in ('nz_crag', 'nz_cragb', 'nz_mosslog', 'nz_hut')]
    along = lambda m, sd, l, name, **o: put(name, m, sd, l, facing='along', unlessBuilt=3, **o); off = lambda m: not any(a - 24 < m < b + 24 for _, a, b in BRIDGES)
    P += [along(m, sd, l, 'fc_log', rot=r, scale=s, lean=True, clearM=3) for m, sd, l, r, s in scatter(R, 900, 12700, 230, (9, 15), (80, 100), (.7, 1.05)) if off(m)]
    for a, b, step in ((1300, 3400, 210), (3750, 8350, 120), (8950, 11000, 60), (11080, 13300, 95)):
        P += [along(m, sd, l, 'fc_mossrock', rot=r, scale=s, clearM=2) for m, sd, l, r, s in scatter(R, a, b, step, (6.9, 11), (0, 360), (.6, 1.5)) if off(m)]
    # the big ones under the walls, close enough to feel (between them the engine sows its own: js/engine/talus.js)
    P += [along(m, sd, l, ('mf_rock', 'mf_rockb')[k % 2], rot=r, scale=s, clearM=6) for k, (m, sd, l, r, s) in enumerate(scatter(R, 13480, 16330, 115, (11.5, 21), (0, 360), (.75, 1.3))) if off(m)] + [along(m, sd, l, 'mf_rock', rot=r, scale=.9, clearM=6) for m, sd, l, r in ((18080, 'left', 17, 40), (18160, 'right', 19, 210))]
    for q in P:
        d = {'mf_rock': .7, 'mf_rockb': .6, 'fc_mossrock': .4, 'fc_log': .3}.get(q['asset'])
        if d: q['y'] = -round(d * q.get('scale', 1), 2)
    S['mountainRoad']['chevrons']['chevronDeg'] = 78
    P += [put('mf_cutlog', 7040, sd, 11.2, clearM=6, keep=True) for sd in ('left', 'right')]      # an old giant across the road, sawn through
    P[:] = [q for q in P if not (q.get('atM') in (12250, 202, CHA - 26, CHA - 40, CHA - 56, CHA - 68) and q['asset'] == 'nz_picnic' or q.get('atM') in (12250, 202, CHA - 56, CHA - 68, CHA - 80) and q['asset'].startswith(('nz_waka', 'nz_ute', 'nz_camper')))]      # (parked on a bank, on their sides)
    # the old swing bridge beside the road at the Tūtoko, where walkers still cross
    P.append({**along(3580, 'left', 15, 'mf_swing', rot=90, clearM=8), 'yAbs': 38.6})
    P += [put('mf_cairn', m, sd, 7.2, clearM=2, unlessBuilt=2) for m, sd in ((13560, 'right'), (15110, 'left'), (FIN - 60, 'right'))]
    P.append(put('fc_falls', 9524, 'left', 30, clearM=6, y=0, keep=True))      # (still water for the Classic world: the engine draws its own, moving: js/engine/routes.js, falls)
    S['noGantryM'] = [16870, T1]      # the summit's gantries would hang inside the tunnel: the race's own arch stands outside its mouth
    P += [put('nz_hut', 14612, 'left', 15, clearM=8, unlessBuilt=8), put('nz_camper', 14590, 'left', 8.4, rot=90, unlessBuilt=3), put('nz_picnic', 14640, 'left', 8.6, unlessBuilt=2)]      # the walkers' shelter where the road starts to climb out
    P[:] = [q for q in P if not (q['asset'] in ('fc_log', 'fc_mossrock') and any(abs(q.get('atM', -99) - m) < 9 for m in (1300, 5510, 7040, 10400, 11320, 12510)))]      # (hung over a bank, or in the way of something better)
    # wet stones round the feet of the two falls beside the road
    P += [{**along(m, 'left', l, 'fc_mossrock', rot=r, scale=s), 'yAbs': y} for m, l, r, s, y in ((9519.6, 26, 20, 1.2, 217.7), (9528.6, 25.5, 200, 1.3, 217.8), (9518.6, 21.5, 110, 1.1, 218.0), (9529.4, 21, 300, 1.0, 218.0), (9523.2, 27, 70, .7, 217.7), (9520.6, 17.8, 250, .9, 217.8), (9527.6, 17, 40, 1.1, 217.8), (9525.6, 23.5, 140, .55, 217.8), (5606, 15.4, 30, 1.0, 50.9), (5610.5, 14.6, 200, .8, 50.6), (5615, 14.9, 120, 1.1, 50.7), (5619, 16, 310, .9, 51.2))]
