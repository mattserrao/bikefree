"""What is built and what fell down: the rivers and their bridges, the old swing bridge at the Tūtoko, mossy rocks and logs in the wood, boulders under the walls."""
import json, math, os, random
from .chance import scatter
HERE = os.path.dirname(os.path.abspath(__file__))
WATER, SWIFT = '#1f4744', '#2b5450'
CHA = 9560
BRIDGES = [('Little Creek', 1817, 1847), ('Tūtoko River', 3548, 3612), ('Donne River', 6748, 6796), ('The Chasm', 9504, 9546), ('Cleddau River', 11012, 11056)]


def cross(line, m, lats):
    """[[lat, lon], ...] straight across the road at metre m, at these distances from its middle (- left)."""
    i = m // 10; f = m / 10 - i; k = math.cos(math.radians(line[0][0])) * 111320; (a, b, *_), (c, d, *_) = line[i - 1], line[i + 2]; dx, dy = (d - b) * k, (c - a) * 110950; L = math.hypot(dx, dy); la, lo = (line[i][j] + (line[i + 1][j] - line[i][j]) * f for j in (0, 1))
    return [[round(la - dx / L * q / 110950, 6), round(lo + dy / L * q / k, 6)] for q in lats]


def apply(S, api):
    put, up, dn, R, END, FIN, T0, T1 = (api[k] for k in ('put', 'up', 'dn', 'R', 'END', 'FIN', 'T0', 'T1')); P = S['place']; S['kits'] = S['kits'] + ['models/falls/bush.json', 'models/milford/road.json']; line = api['line']('milford')
    rv = json.load(open(os.path.join(HERE, 'rivers.json')))
    S['streams'] = [{'name': f'{n} {i + 1}', 'path': p, 'widthM': {'Cleddau River': 17, 'Tūtoko River': 16, 'Cleddau River South Branch': 4.5}.get(n, 9), 'minRoadM': 13, 'belowRoadM': 3, 'color': SWIFT if 'Branch' in n else WATER, 'bank': '#5f6459' if n in ('Cleddau River', 'Tūtoko River') else False, 'wild': .45} for n, L in rv.items() for i, p in enumerate(L) if (n, i) != ('Cleddau River South Branch', 0)]      # (not its springs above the boulders: a strip on a hillside)
    # the side creek at The Chasm: from the fall beside the road, under its bridge, into the Cleddau
    S['streams'].append({'name': 'Chasm Creek', 'path': cross(line, 9524, (-34, -20, 0, 25, 70, 130, 200)), 'widthM': 6, 'minRoadM': 12, 'belowRoadM': 4, 'color': '#3f6a66', 'bank': False, 'wild': .8})
    S['streams'].append({'name': 'Little Creek', 'path': cross(line, 1832, (-110, -60, -25, 0, 25, 60, 120, 190)), 'widthM': 11, 'minRoadM': 12, 'belowRoadM': 3.2, 'color': '#3f6a66', 'bank': False, 'wild': .8})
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
    # no water over the hole in the mountain
    near = lambda f: min(((m, math.hypot((a - f['lat']) * 110950, (b - f['lon']) * 79130)) for m, (a, b, *_) in ((i * 10, q) for i, q in enumerate(line))), key=lambda q: q[1]); S['mountainRoad']['waterfalls'] = [f for f in S['mountainRoad']['waterfalls'] if not (T0 - 80 < near(f)[0] < T1 + 40 and near(f)[1] < 190)]
    S['mountainRoad']['chevrons']['chevronDeg'] = 78
    P += [put('mf_cutlog', 7040, sd, 13.2, clearM=6, keep=True) for sd in ('left', 'right')]      # an old giant across the road, sawn through
    P[:] = [q for q in P if not (q.get('atM') in (12250, 202, CHA - 26, CHA - 40, CHA - 56, CHA - 68) and q['asset'] == 'nz_picnic' or q.get('atM') in (12250, 202, CHA - 56, CHA - 68, CHA - 80) and q['asset'].startswith(('nz_waka', 'nz_ute', 'nz_camper')))]      # (parked on a bank, on their sides)
    # the old swing bridge beside the road at the Tūtoko, where walkers still cross
    P.append({**along(3580, 'left', 15, 'mf_swing', rot=90, clearM=8), 'yAbs': 38.6})
    P += [put('mf_cairn', m, sd, 7.2, clearM=2, unlessBuilt=2) for m, sd in ((13560, 'right'), (15110, 'left'), (FIN - 60, 'right'))]
    P.append(put('fc_falls', 9524, 'left', 30, clearM=6, y=0, keep=True))      # (still water for the Classic world: the engine draws its own, moving: js/engine/routes.js, falls)
    S['noGantryM'] = [16870, T1]      # the summit's gantries would hang inside the tunnel: the race's own arch stands outside its mouth
    P += [put('nz_hut', 14612, 'left', 15, clearM=8, unlessBuilt=8), put('nz_camper', 14590, 'left', 8.4, rot=90, unlessBuilt=3), put('nz_picnic', 14640, 'left', 8.6, unlessBuilt=2)]      # the walkers' shelter where the road starts to climb out
    P[:] = [q for q in P if not (q['asset'] in ('fc_log', 'fc_mossrock') and any(abs(q.get('atM', -99) - m) < 9 for m in (1300, 5510, 7040, 10400, 11320, 12510)))]      # (hung over a bank, or in the way of something better)
    # wet stones round the feet of the two falls beside the road
    P += [along(m, 'left', l, 'fc_mossrock', rot=r, scale=s, keep=True, y=-.7) for m, l, r, s in ((10207, 13.2, 30, 1.2), (10214, 12.4, 200, .9), (10221, 13.4, 120, 1.3), (10211, 14.6, 300, 1.0))]
    # mossy blocks high as a rider, at the verge; and three heroes as big as houses in the boulder valley
    P += [along(m, sd, l, 'mf_mossrock', rot=r, scale=s, clearM=5, keep=True, y=-.5) for m, sd, l, r, s in ((1120, 'right', 10.5, 30, .9), (1640, 'left', 11, 200, 1.1), (2300, 'right', 10.5, 100, 1.0), (2480, 'left', 10.5, 320, 1.2), (4150, 'right', 10.5, 80, 1.0), (6600, 'left', 11, 10, 1.2), (10420, 'left', 11, 250, .9), (10760, 'left', 11, 60, 1.25), (11240, 'right', 10.5, 140, 1.1), (12020, 'left', 10.5, 300, 1.1), (12480, 'right', 11, 20, 1.2))]
    P += [along(m, sd, l, a, rot=r, scale=s, clearM=8, keep=True, y=-1.4) for m, sd, l, a, r, s in ((14130, 'left', 21, 'mf_rock', 70, 2.1), (15460, 'right', 21, 'mf_rock', 215, 2.3), (16040, 'left', 20, 'mf_rock', 320, 2.0))]
    # an avalanche came down here: broken trunks and blocks among the grass
    P += [along(m, sd, l, a, rot=r, scale=s, clearM=3, y=-.3) for m, sd, l, a, r, s in ((11705, 'right', 13, 'mf_rock', 20, .7), (11728, 'left', 12, 'fc_log', 60, .8), (11752, 'right', 17, 'fc_log', 130, .9), (11768, 'left', 16, 'mf_rockb', 200, .7), (11790, 'right', 11.5, 'mf_rockb', 300, .6), (11812, 'left', 12, 'fc_log', 100, .8), (11834, 'right', 15, 'mf_rock', 170, .8), (11846, 'left', 17, 'mf_rock', 40, .7))]
    P += [along(m, sd, l, 'fc_mossrock', rot=r, scale=s, keep=True, y=-.6) for m, sd, l, r, s in ((1825, 'left', 13, 20, 1.1), (1839, 'left', 15, 200, 1.3), (1826, 'right', 14, 80, 1.2), (1840, 'right', 12.5, 310, .9))]
    # beyond the tunnel: blocks fallen from the walls behind the people, and a cairn at the line
    P += [along(m, sd, l, a, rot=r, scale=s, clearM=6, keep=True, y=-.9) for m, sd, l, a, r, s in ((17992, 'left', 17, 'mf_rock', 140, 1.5), (18044, 'right', 18, 'mf_rock', 20, 1.7), (18105, 'left', 18, 'mf_rockb', 250, 1.5), (18165, 'right', 19, 'mf_rock', 300, 1.6))]
    P += [along(18302, 'right', 11.5, 'mf_cairn', rot=40, scale=1.4, keep=True), along(18304, 'left', 12, 'mf_rock', rot=110, scale=.7, clearM=3, keep=True, y=-.4)]
