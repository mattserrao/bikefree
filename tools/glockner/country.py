"""The seven kilometres to the toll gate and the wood and pasture above it: hay on its stakes, farms, the avalanche gallery, white water at the bridges, summer huts, rock; the trees by height."""
import math, random
from . import way
from .ferleiten import pin
from .bends import facing

FALLS = [(8582, 3, 50, 0), (12006, 3, 44, 0)]      # white water down the rock at the road: (metre, how wide, how far up)
BROOKS = [(7668, 3.0), (15012, 2.6), (15444, 2.4)]      # snowmelt that comes down the grass and goes under the road: (metre, how wide)


def apply(S, api):
    P = S['place']; up = lambda m: way.uphill(m); dn = lambda m: 'left' if up(m) == 'right' else 'right'; put = api.put; R = random.Random(771)
    # the trees by height: ash and maple in the meadows, dark spruce in the gorge, larch among it above the gate, stone pine at the last
    Z = S['vegetation']['zones']; Z['bands'] = [{'maxM': 1010, 'mix': {'ash': .38, 'fieldmaple': .27, 'beech': .15, 'aspruce': .20}}, {'maxM': 1170, 'mix': {'aspruce': .78, 'afir': .14, 'beech': .08}}, {'maxM': 1480, 'mix': {'aspruce': .62, 'alarch': .38}}, {'maxM': 1640, 'mix': {'alarch': .66, 'aspruce': .34}}, {'mix': {'alarch': .45, 'arolle': .55}}]
    # hay and farms
    P[:] = [p for p in P if not (p['asset'] in ('al_chalet', 'al_chaletb', 'al_stadel') and p.get('atM', 1e6) < 6900)]
    for m, sd, l, t in ((980, 'left', 14, 10), (1330, 'right', 15, -12), (1420, 'right', 22, 8), (2060, 'left', 14, -6), (2230, 'right', 16, 14), (2330, 'right', 25, 0), (2880, 'left', 14, 10), (3260, 'left', 15, -10), (3340, 'left', 23, 6), (3700, 'right', 13, 10), (4060, 'left', 13, 5), (5560, 'right', 15, 0), (5640, 'right', 22, 12)): P.append(put('gk_heu', m, sd, l, facing='along', rot=90 + t, clearM=7, unlessBuilt=5, scale=1.15))
    for a, m, sd, l in (('al_chalet', 1240, 'left', 21), ('al_stadel', 1180, 'left', 17), ('al_chaletb', 2140, 'left', 21), ('al_stadel', 2190, 'left', 17), ('al_chalet', 2960, 'left', 22), ('al_stadel', 3080, 'right', 16), ('al_chaletb', 3460, 'left', 20), ('al_stadel', 3530, 'right', 15), ('al_chalet', 3920, 'right', 20), ('al_stadel', 4180, 'right', 14), ('al_stadel', 5480, 'right', 17), ('gk_alm', 5980, 'left', 17), ('al_stadel', 6420, 'right', 17), ('gk_alm', 7420, 'left', 16), ('gk_alm', 8900, up(8900), 15), ('gk_alm', 11240, up(11240), 14), ('al_stadel', 11310, up(11310), 15), ('gk_alm', 12620, up(12620), 14), ('gk_alm', 13880, up(13880), 14)): P.append(put(a, m, sd, l, clearM=9, unlessBuilt=6))
    for m, sd in ((1236, 'left'), (2150, 'left'), (2952, 'left'), (3466, 'left'), (3912, 'right')): P.append(put('gk_trog', m, sd, 9.5, clearM=2, unlessBuilt=2))
    # rock beside the road where the wood stands back
    for k, (m, l, s) in enumerate(((4560, 11, 1.5), (5130, 10, 1.7), (5380, 10, 1.5), (6120, 11, 1.6), (7560, 10, 1.7), (7740, 10, 1.9), (8080, 11, 1.6), (8330, 10, 1.9), (8520, 9.5, 1.5), (8640, 9.5, 1.6), (9120, 11, 1.8), (9960, 11, 1.6), (10360, 11, 1.5), (10890, 11, 1.8), (11640, 10, 1.6), (12130, 10, 1.7), (12330, 11, 2.0), (12840, 11, 1.8), (13120, 10, 1.6), (13740, 11, 1.7), (14060, 10, 1.9), (14620, 11, 1.7), (14780, 10, 1.5), (15330, 11, 1.6), (15560, 10, 1.5))): P.append(put(('gk_crag', 'gk_cragb')[k % 2], m, up(m), l, rot=k * 47 % 60 - 30, scale=s, clearM=4, unlessBuilt=4))
    # white water
    S['mountainRoad']['waterfalls'] = [f for f in S['mountainRoad']['waterfalls']]
    for m, w, u, d in FALLS:
        sg = 1 if up(m) == 'right' else -1; la, lo = way.at(m, sg * 13); d = max(2, way.beside(m, sg * 13) - way.beside(m, sg * 6.4)) + 3;
        for k, (a, l) in enumerate(((-3.4, 7.8), (3.6, 7.6), (0, 6.7))): P.append(put(('gk_crag', 'gk_cragb')[k % 2], m + a, up(m), l + 1, rot=k * 70, scale=(.55, .6, .3)[k], clearM=2, unlessBuilt=2))
        S['mountainRoad']['waterfalls'].append({'name': f'White water {m}', 'lat': la, 'lon': lo, 'upM': u, 'downM': round(d, 1), 'widthM': w, 'wetM': 10, 'bold': 1, 'liftM': 1})
    for m, w in BROOKS:
        sg = 1 if up(m) == 'right' else -1; wob = lambda l: 3.2 * math.sin(l / 11 + m) + 1.6 * math.sin(l / 4.3); S.setdefault('streams', []).append({'name': f'Schmelzbach {m}', 'widthM': w, 'path': [way.at(m + wob(l) - wob(0), sg * l) for l in range(72, -61, -4)], 'belowRoadM': 1.4, 'minRoadM': 0, 'roadKeepM': 5, 'bank': False, 'wild': .7, 'riffle': 1, 'bedM': .5})
        for k, (a, l) in enumerate(((-3.0, 7.4), (3.2, 7.8), (-2.6, 13), (2.8, 17), (-3.2, 24), (3, 31))): P.append(put(('gk_crag', 'gk_cragb')[k % 2], m + a, up(m), l, rot=k * 70, scale=(.42, .5, .4, .55, .5, .7)[k], clearM=1, unlessBuilt=1))
    P.append(pin('gk_bruecke', 15010, 0, 0))
    # the gallery under the avalanche track (km 4.68–4.75 on the map)
    S['mountainRoad']['tunnels'] = [{'name': 'Avalanche gallery', 'fromM': 4676, 'toM': 4756, 'valleySide': 1 if dn(4716) == 'right' else -1, 'open': {'snow': '#6f7a55', 'rock': '#6d6f6b', 'concrete': '#7f8078'}}]
    P[:] = [p for p in P if not (4640 < p.get('atM', 0) < 4790)]
    for q in S['mountainRoad']['guardwalls']:
        if q['fromM'] < 4676 < q['toM']: S['mountainRoad']['guardwalls'].append({**q, 'fromM': 4764}); q['toM'] = 4668; break
    # Hochmais: a terrace, a telescope, people looking at the glaciers
    P.append(pin('gk_terrasse', 14358, (1 if dn(14358) == 'right' else -1) * 10.4, facing(14358) + (90 if dn(14358) == 'right' else -90), -.05)); S['roadsidePeople'] += [{'atM': 14347, 'side': dn(14347), 'lat': 8.0, 'count': 3, 'pose': 'mixed', 'face': 'away'}]
    # the herds: brown cattle where the scene says, no strays
    S['noHerds'] = True; S['life']['cows'] = []; S['life']['moments'] = [q for q in S['life']['moments'] if q['kind'] != 'cow']
    S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': l, 'kind': ['brownSwiss', 'jersey'], 'count': n, 'spreadM': 12, 'walk': .25, 'scale': 1.1} for m, sd, l, n in ((1080, 'left', 22, 7), (1830, 'left', 20, 6), (2420, 'left', 20, 7), (3180, 'left', 20, 6), (3800, 'right', 20, 5), (11420, dn(11420), 16, 6), (12720, up(12720), 17, 6), (14180, up(14180), 16, 7), (14700, dn(14700), 15, 5))]
    S['herdSpots'] += [{'atM': 6800, 'side': 'right', 'lat': 20, 'kind': ['horseChestnut', 'horseBay'], 'count': 5, 'spreadM': 9, 'walk': .2, 'scale': 1.1}, {'atM': 15700, 'side': up(15700), 'lat': 22, 'kind': ['chamois'], 'count': 5, 'spreadM': 9, 'walk': .1, 'scale': 1.25}]
    P += api.fences(R, [(6760, 6840, 'right')], lat=9.5)
