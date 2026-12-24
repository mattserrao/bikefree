"""The seven kilometres to the toll gate and the wood and pasture above it: hay on its stakes, farms, the avalanche gallery, white water at the bridges, summer huts, rock; the trees by height."""
import math, random
from . import way, FARMS
from .ferleiten import pin
from .bends import facing

FALLS = [(8582, 3, 50, 0), (12006, 3, 44, 0)]      # white water down the rock at the road: (metre, how wide, how far up)
BROOKS = [(7668, 3.0), (15012, 2.6)]      # snowmelt that comes down the grass and goes under the road: (metre, how wide)


def apply(S, api):
    P = S['place']; got = []
    def stand(asset, m, side, lat, r, most, reach=24, wide=None, **o):      # on the most level ground near by; nothing where there is none, or where something stands
        q = way.level(round(m), side, lat, r, reach, most, wide=wide)
        if q and not any(abs(q[0] - a) < r + b and side == c for a, b, c in got): got.append((q[0], r, side)); P.append(put(asset, q[0], side, round(q[1], 1), **o))
    up = lambda m: way.uphill(m); dn = lambda m: 'left' if up(m) == 'right' else 'right'; put = api.put; R = random.Random(771)
    # the trees by height: ash and maple in the meadows, dark spruce in the gorge, larch among it above the gate, stone pine at the last
    Z = S['vegetation']['zones']; Z['bands'] = [{'maxM': 1010, 'mix': {'ash': .38, 'fieldmaple': .27, 'beech': .15, 'aspruce': .20}}, {'maxM': 1170, 'mix': {'aspruce': .78, 'afir': .14, 'beech': .08}}, {'maxM': 1480, 'mix': {'aspruce': .62, 'alarch': .38}}, {'maxM': 1640, 'mix': {'alarch': .66, 'aspruce': .34}}, {'mix': {'alarch': .45, 'arolle': .55}}]
    # hay and farms
    P[:] = [p for p in P if not (p['asset'] in ('al_chalet', 'al_chaletb', 'al_stadel') and p.get('atM', 1e6) < 6900)]
    for a, m, sd, l in FARMS: got.append((m, 7, sd)); P.append(put(a, m, sd, l, clearM=9, unlessBuilt=3))
    for m, sd, l, t in ((980, 'left', 14, 10), (1330, 'right', 15, -12), (1420, 'right', 22, 8), (2060, 'left', 14, -6), (2230, 'right', 16, 14), (2330, 'right', 25, 0), (2880, 'left', 14, 10), (3260, 'left', 15, -10), (3340, 'left', 23, 6), (3700, 'right', 13, 10), (4060, 'left', 13, 5), (5560, 'right', 15, 0), (5640, 'right', 22, 12)): stand('gk_heu', m, sd, l, 4.5, 2.2, 60, facing='along', rot=90 + t, clearM=7, unlessBuilt=5, scale=1.25)
    for m, sd in ((1236, 'left'), (2150, 'left'), (2952, 'left'), (3466, 'left'), (3912, 'right')): P.append(put('gk_trog', m, sd, 9.5, clearM=2, unlessBuilt=2))
    # rock beside the road where the wood stands back
    for k, (m, l, s) in enumerate(((4560, 11, 1.5), (5130, 10, 1.7), (5380, 10, 1.5), (6120, 11, 1.6), (7560, 10, 1.7), (7740, 10, 1.9), (8080, 11, 1.6), (8330, 10, 1.9), (8520, 9.5, 1.5), (8640, 9.5, 1.6), (9120, 11, 1.8), (9960, 11, 1.6), (10360, 11, 1.5), (10890, 11, 1.8), (11640, 10, 1.6), (12130, 10, 1.7), (12330, 11, 2.0), (12840, 11, 1.8), (13120, 10, 1.6), (13740, 11, 1.7), (14060, 10, 1.9), (14480, 10, 1.8), (14620, 11, 1.7), (14780, 10, 1.9), (14860, 10, 1.4), (15150, 10, 1.6), (15280, 11, 1.8), (15400, 10, 1.6), (15560, 10, 1.7), (3380, 10, 1.6), (4020, 10, 1.7), (4330, 10, 1.8), (12220, 10, 1.6))): stand(('gk_crag', 'gk_cragb')[k % 2], m, up(m), l, 1.9 * s, 3.4, 60, 3.0 * s, rot=k * 47 % 60 - 30, scale=s, clearM=4, unlessBuilt=4)
    for m, sd, l in ((3620, 'left', 11), (4290, 'right', 10), (5820, 'right', 10), (8420, up(8420), 10), (12290, up(12290), 10)): stand('gk_stoss', m, sd, l, 3, 1.6, 50, rot=8)
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': 6.4, 'count': n, 'pose': 'mixed', 'face': 'road'} for m, sd, n in ((1510, 'right', 2), (3560, 'left', 2), (8160, up(8160), 2), (12590, up(12590), 2), (14540, up(14540), 2)))      # walkers, a farmer's family
    P.append(put('gk_saege', 3627, 'left', 15.5, clearM=13, unlessBuilt=0)); P.append(pin('gk_sockel', 4716, 0))
    for m, k in ((4662, 1.3), (4770, 1.4)): P.append(put('gk_crag', m, up(m), 10.5, scale=k, rot=20, clearM=2, unlessBuilt=0))
    S['places']['none'] = [*S['places']['none'], [*way.at(2725, 10.5), 9]]      # (the chapel at Embach came twice: the map's own as a white block as high as a silo; tools/drop_houses.py glockner takes it out)
    # white water
    S['mountainRoad']['waterfalls'] = [f for f in S['mountainRoad']['waterfalls']]
    for m, w, u, d in FALLS:
        sg = 1 if up(m) == 'right' else -1; la, lo = way.at(m, sg * 13); d = max(2, way.beside(m, sg * 13) - way.beside(m, sg * 6.4)) + 9;
        for k, (a, l) in enumerate(((-3.4, 7.8), (3.6, 7.6), (0, 6.7))): P.append(put(('gk_crag', 'gk_cragb')[k % 2], m + a, up(m), l + 1, rot=k * 70, scale=(.55, .6, .3)[k], clearM=2, unlessBuilt=2))
        S['mountainRoad']['waterfalls'].append({'name': f'White water {m}', 'lat': la, 'lon': lo, 'upM': u, 'downM': round(d, 1), 'widthM': w, 'wetM': 10, 'bold': 1, 'liftM': 1})
    for m, w in BROOKS:
        sg = 1 if up(m) == 'right' else -1; wob = lambda l: 3.2 * math.sin(l / 11 + m) + 1.6 * math.sin(l / 4.3); S.setdefault('streams', []).append({'name': f'Schmelzbach {m}', 'widthM': w, 'path': [way.at(m + wob(l) - wob(0), sg * l) for l in range(72, -61, -4)], 'belowRoadM': 1.4, 'minRoadM': 0, 'roadKeepM': 5, 'bank': False, 'wild': .7, 'riffle': 1, 'bedM': .5})
        for k, (a, l) in enumerate(((-3.0, 7.4), (3.2, 7.8), (-2.6, 13), (2.8, 17), (-3.2, 24), (3, 31))):
            if way.rise(m + a, sg * l, 1)[1] > 6: P.append(put(('gk_crag', 'gk_cragb')[k % 2], m + a, up(m), l, rot=k * 70, scale=(.42, .5, .4, .55, .5, .7)[k], clearM=1, unlessBuilt=1))
    P.append(pin('gk_bruecke', 15010, 0, 0))
    for k in range(26): m = 13620 + k * 57 + R.uniform(-14, 14); sd = up(m) if k % 3 else dn(m); stand(('gk_almrausch', 'gk_almrauschb')[k % 2], round(m), sd, round(R.uniform(7.2, 12)), 2.2, 1.1, 24, rot=k * 61, scale=round(R.uniform(.9, 1.3), 2), clearM=2, unlessBuilt=2)      # (alpine roses, from bend 6 to the first snow)
    for k, (a, l, s) in enumerate(((-70, 15, 1.6), (-48, 24, 2.3), (-30, 13, 1.3), (-12, 32, 2.6), (8, 18, 1.8), (30, 27, 2.2), (46, 14, 1.5), (70, 21, 2.0), (-60, 38, 2.4), (20, 42, 2.8))): stand(('gk_crag', 'gk_cragb')[k % 2], 17120 + a, up(17120), l, 1.9 * s, 3.6, 24, 2.8 * s, rot=k * 53, scale=s, clearM=2, unlessBuilt=2)      # the Witches' Kitchen: rocks as big as houses
    # rows the farmers and the road men planted: ash and maple in the valley, larch above the gate
    S['treeRows'] = [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': sd, 'species': sp, 'scale': k, 'gap': g} for a, b, e, l, sd, sp, k, g in ((1880, 2580, 24, 8.2, 'both', ['ash0', 'ash1'], 1.05, .12), (2860, 3340, 26, 8.4, 'both', ['fieldmaple0', 'fieldmaple1'], 1.05, .12), (3780, 4180, 26, 8.4, 'left', ['ash0', 'fieldmaple1'], 1.05, .12), (5030, 5400, 15, 9.5, 'right', ['aspruce1', 'aspruce0'], 1.05, .15), (5020, 5460, 15, 9.5, 'left', ['aspruce0', 'aspruce1'], 1.05, .15), (7440, 8060, 19, 9, 'left', ['alarch0', 'alarch1'], 1.05, .15), (8680, 9320, 21, 9, 'left', ['alarch0', 'aspruce0'], 1.05, .18), (10860, 11180, 20, 9, 'left', ['alarch0', 'alarch1'], 1, .15), (12040, 12560, 18, 9, 'left', ['alarch1', 'arolle0'], 1, .18))]
    P[:] = [p for p in P if not (p['asset'] in ('al_bil', 'al_bilb') and 1000 < p.get('atM', 0) < 19700) and not (p['asset'] == 'al_zaun' and p.get('side') == 'right' and 3100 < p['atM'] < 3900)]      # (no cars on a bank; not a wooden rail behind a steel one)
    S['viewLanes'] = [*S.get('viewLanes', []), {'fromM': 3380, 'toM': 3740, 'widthM': 34}, {'fromM': 12140, 'toM': 12320, 'widthM': 26}]      # (a window in the wood: the river, the far wall)
    # the gallery under the avalanche track (km 4.68–4.75 on the map)
    S['mountainRoad']['tunnels'] = [{'name': 'Avalanche gallery', 'fromM': 4676, 'toM': 4756, 'valleySide': 1 if dn(4716) == 'right' else -1, 'open': {'snow': '#59603f', 'rock': '#5b5e58', 'concrete': '#7f8078'}}]
    P[:] = [p for p in P if not (4640 < p.get('atM', 0) < 4790)]
    for q in S['mountainRoad']['guardwalls']:
        if q['fromM'] < 4676 < q['toM']: S['mountainRoad']['guardwalls'].append({**q, 'fromM': 4764}); q['toM'] = 4668; break
    # Hochmais: a terrace, a telescope, people looking at the glaciers
    P.append(pin('gk_terrasse', 14358, (1 if dn(14358) == 'right' else -1) * 10.4, facing(14358) + (90 if dn(14358) == 'right' else -90), -.05)); S['roadsidePeople'] += [{'atM': 14347, 'side': dn(14347), 'lat': 8.0, 'count': 3, 'pose': 'mixed', 'face': 'away'}]
    # the herds: brown cattle where the scene says, no strays
    S['noHerds'] = True; S['life']['cows'] = []; S['life']['moments'] = [q for q in S['life']['moments'] if q['kind'] != 'cow']
    S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': l, 'kind': ['brownSwiss', 'jersey'], 'count': n, 'spreadM': 9, 'walk': .25, 'scale': 1.25} for m, sd, l, n in ((1090, 'left', 14, 8), (1830, 'left', 14, 7), (2440, 'left', 14, 8), (3200, 'left', 14, 7), (5560, 'left', 13, 7), (7380, 'right', 14, 6), (11440, dn(11440), 12, 7), (12740, up(12740), 13, 6), (14190, up(14190), 13, 8), (14680, dn(14680), 13, 6))]
    S['herdSpots'] += [{'atM': 6800, 'side': 'right', 'lat': 20, 'kind': ['horseChestnut', 'horseBay'], 'count': 5, 'spreadM': 9, 'walk': .2, 'scale': 1.1}, {'atM': 15700, 'side': up(15700), 'lat': 22, 'kind': ['chamois'], 'count': 5, 'spreadM': 9, 'walk': .1, 'scale': 1.25}]
    P += api.fences(R, [(6760, 6840, 'right')], lat=9.5)
