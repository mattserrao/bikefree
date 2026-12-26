"""The gorge from Prato to Gomagoi and on to Trafoi: the Suldenbach, white and loud beside the road, boulders in it, footbridges over it, a sawmill whose wheel turns, blossom on the first slopes; and the woods, each with its own trees."""
import random
from . import way, water
from .towns import kit, people


def apply(S, api):
    T = kit(S); it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o}); R = random.Random(1825); L = water.lines(); ll = lambda q: [round(way.LA0 + q[1] / way.K, 6), round(way.LO0 + q[0] / way.KX, 6)]
    S['streams'] = [{'name': n, 'path': [ll(q) for q in P[::-1][::2]], 'widthM': w, 'minRoadM': 0, 'roadKeepM': 12, 'belowRoadM': 3, 'bedM': .5, 'color': '#5f9296', 'bank': False, 'wild': .55, 'riffle': .7, 'foam': .46} for n, P, w in (('Suldenbach', L[0], 12.5), ('Trafoier Bach', L[1], 8.6), ('Trafoier Bach, upper', L[2], 8.6))]
    # boulders in the water and along it
    for P, a, b in ((water.LOWER, 1300, 6150), (water.UPPER, 7000, 8300), (water.UPPER2, 8820, 9540)):
        i = 0; m = a
        while m < b:
            lat = _lat(P, m); k = i % 3; n = R.choice((1, 2, 2, 3)); i += 1
            if abs(lat) > 9:
                for _ in range(n): q = lat + R.uniform(-8, 8); it(f'sv_bachfels{R.choice((0, 0, 1, 1, 2))}', round(m + R.uniform(-6, 6), 1), 'right' if q > 0 else 'left', round(max(9.5, abs(q)), 1), rot=R.randrange(360), scale=round(R.uniform(.7, 1.25), 2), up=-.3, foot=False)
            m += R.uniform(11, 22)
    # plank bridges to the meadows on the other bank
    for m in (1930, 3310, 3720, 5210, 7590, 9010):
        P = water.LOWER if m < 6300 else water.UPPER if m < 8500 else water.UPPER2; l = _lat(P, m); sd = 'right' if l > 0 else 'left'; it('sv_steg', m, sd, abs(l), face='along', y=round(way.h(m) - 1.55, 2), foot=False)
        people(S, (m, sd, [abs(l) - 5.5, abs(l) - 4.6], 1, 1, 'cheer', 'road'))
    # the sawmill: its wheel turns in the race
    P_ = S['place']; P_[:] = [p for p in P_ if not (p['asset'] == 'al_holz' or p['asset'] in ('al_stadel', 'al_chalet', 'al_chaletb') and p['atM'] > 9100)]; P_.append(api['put']('gk_saege', 2636, 'right', 18, clearM=13, unlessBuilt=0)); T.append({'asset': 'sv_wasserrad', 'atM': 2625.5, 'side': 'right', 'lat': 18.6, 'face': 'along', 'rot': 90, 'foot': False, 'spin': {'rpm': 4.5, 'up': 1.5}})
    for m, l in ((2654, 11), (2662, 14), (3560, 11)): P_.append(api['put']('gk_stoss', m, 'right' if m < 3000 else 'left', l, clearM=5, unlessBuilt=2, rot=8))
    # the larch valley's own hamlet: a chapel at the road, two farms behind it, their beasts and flowers
    P_ += [api['put']('al_kapelle', 7925, 'right', 13, clearM=6, unlessBuilt=0), api['put']('al_chalet', 7965, 'right', 19, clearM=9, unlessBuilt=0), api['put']('al_chaletb', 8000, 'right', 21, clearM=9, unlessBuilt=0), api['put']('gk_alm', 8400, 'left', 15, clearM=8, unlessBuilt=0)]
    [it('sv_trog', m, 'right', 6.6) for m in (7912, 7938)]; it('sv_brunnen', 7946, 'right', 10.5); [it('sv_zaun', m, 'right', 6, foot=False) for m in range(7952, 8022, 4)]; people(S, (7940, 'right', [7, 10], 6, 4, 'talk', 'around'))
    # hay on its stakes, summer huts, a farm every kilometre or so: on level ground alone
    for a, m, sd, l, r in (('gk_heu', 1760, 'left', 14, 4), ('gk_heu', 2080, 'left', 14, 4), ('gk_heu', 3060, 'left', 15, 4), ('gk_heu', 5060, 'right', 14, 4), ('gk_heu', 7320, 'right', 14, 4), ('gk_heu', 8640, 'left', 15, 4), ('gk_heu', 9240, 'left', 14, 4), ('gk_alm', 3180, 'left', 16, 5), ('gk_alm', 4900, 'right', 15, 5), ('gk_alm', 5900, 'right', 15, 5), ('gk_alm', 7440, 'right', 16, 5), ('gk_alm', 8300, 'right', 15, 5), ('gk_alm', 9330, 'left', 15, 5), ('gk_alm', 11180, 'right', 15, 5), ('gk_alm', 2300, 'left', 16, 5)):
        q = way.level(m, sd, l, r + 1.5, 110, 2.6, 14, wide=r + 2)
        if q: P_.append(api['put'](a, q[0], sd, round(q[1], 1), clearM=8, unlessBuilt=4, **({'facing': 'along', 'rot': 80, 'scale': 1.2} if a == 'gk_heu' else {})))
    # where the road was blasted through: bare schist in beds, water running down it
    S['rockCuts'] = [dict(fromM=a, toM=b, side=sd, color='#454947', color2='#62645d', deepM=.9, bedM=1.2, backM=8, maxM=h, wet=w, phone=.42, seed=30 + i) for i, (a, b, sd, h, w) in enumerate(((2640, 2800, 'left', 5, .5), (5540, 5980, 'right', 8, .8), (7130, 7740, 'right', 8, .9), (8030, 8380, 'right', 9, .9), (15040, 15440, 'right', 9, .5), (16400, 16580, 'right', 8, .3), (4980, 5230, 'right', 6, .6), (10810, 10970, 'right', 6, .5), (11110, 11480, 'right', 8, .6), (13930, 14060, 'right', 7, .5)))]
    # rock that comes down to the road, so that no kilometre of the wood is empty
    for k, m in enumerate((1430, 2420, 2890, 3480, 3900, 4260, 4760, 5330, 5640, 6060, 7080, 7700, 7900, 8130, 8420, 8900, 9060, 9760, 11020, 11330, 11760, 11980, 12330, 12560, 13050, 13400, 13620, 13780, 14160, 14900, 15150, 15600, 15820, 16100, 16420, 16700, 16950)):
        sd = way.uphill(m); s = R.uniform(.8, 1.35); q = way.level(m, sd, 10 + s, 2.2 * s, 80, 4.2, 12, wide=3.9 * s)
        if q and min(way.metre(*way.at(q[0] + a, (q[1] if sd == 'right' else -q[1]) + b))[1] for a in (-3 * s, 3 * s) for b in (-2.5 * s, 2.5 * s)) < 7 or m > 11600 and k % 2: q = None
        if q: 7850 < q[0] < 8040 or any(c['fromM'] - 12 < q[0] < c['toM'] + 12 and c['side'] == sd for c in S['rockCuts']) or P_.append(api['put'](('gk_crag', 'gk_cragb')[k % 2], q[0], sd, round(q[1], 1), rot=k * 47 % 360, scale=round(1.25 * s, 2), clearM=3, unlessBuilt=3)); [it(f'sv_fels{R.randrange(3)}', round(q[0] + R.uniform(-9, 9), 1), sd, round(q[1] + R.uniform(-1.5, 4), 1), rot=R.randrange(360), scale=round(R.uniform(.5, .9), 2)) for _ in range(3)]
    T[:] = [q for q in T if not (q['asset'] == 'sv_zaun' and any(c['fromM'] - 6 < q['atM'] < c['toM'] + 6 and c['side'] == q['side'] for c in S['rockCuts']))]
    # ---- the woods: one kind of tree at a time
    Z = S['vegetation']['zones']; Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 150, 'share': .92, 'mix': m} for a, b, m in ((1300, 2500, {'ash': .5, 'fieldmaple': .5}), (3300, 4500, {'fieldmaple': .7, 'ash': .3}), (4620, 6250, {'aspruce': .8, 'afir': .2}), (6900, 8600, {'alarch': .75, 'aspruce': .25}), (11560, 13000, {'aspruce': 1}), (13000, 14380, {'alarch': 1}), (14650, 17000, {'arolle': .75, 'alarch': .25}))]
    rows = [(3180, 3460, 13, 10, 'left'), (1290, 1700, 9, 8.5, 'both'), (1300, 1700, 9, 14, 'left'), (1300, 1690, 9, 19.5, 'left'), (800, 1240, 12, 13, 'left'), (2020, 2500, 11, 9, 'left')]
    S['treeRows'] = S.get('treeRows', []) + [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, **({'sides': 'both'} if sd == 'both' else {'side': sd}), 'species': ['oak0', 'oak1'], 'scale': 1.05, 'gap': .12} for a, b, e, l, sd in rows] + [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'side': sd, 'species': sp, 'scale': 1.08, 'gap': .15} for a, b, e, l, sd, sp in ((10660, 10800, 12, 10, 'right', ['alarch0', 'alarch1']), (10980, 11100, 12, 10, 'right', ['alarch0', 'alarch1']), (7780, 7870, 12, 11, 'right', ['alarch0', 'aspruce0']), (13740, 13920, 13, 12, 'right', ['alarch0', 'alarch1']), (14080, 14400, 14, 12, 'right', ['alarch0', 'alarch1']), (11600, 11980, 11, 13, 'right', ['aspruce0', 'aspruce1']), (12300, 12620, 10, 11, 'left', ['aspruce1', 'aspruce0']), (12100, 12600, 11, 13, 'right', ['aspruce0', 'aspruce2']), (13120, 13500, 13, 11, 'left', ['alarch0', 'alarch1']))]
    S['vegetation']['windows']['at'] = [2100, 3700, 5300, 7600, 9000, 9700, 11450, 12180, 13950, 14450, 15650, 16340]; S['viewLanes'] = [{'fromM': 3420, 'toM': 3900, 'widthM': 30}, {'fromM': 8860, 'toM': 9140, 'widthM': 50}, {'fromM': 9460, 'toM': 10440, 'widthM': 70}, {'fromM': 11220, 'toM': 11760, 'widthM': 50}, {'fromM': 12070, 'toM': 12270, 'widthM': 46}, {'fromM': 13820, 'toM': 14080, 'widthM': 50}, {'fromM': 14280, 'toM': 14780, 'widthM': 70}, {'fromM': 16900, 'toM': way.END, 'widthM': 30}]
    # white water off the walls of the valley: a few, broad
    S['mountainRoad']['waterfalls'] = [q for q in S['mountainRoad']['waterfalls'] if 1000 < way.metre(q['lat'], q['lon'])[0] < 14000][::2][:6]
    # the herds: the valley's own cattle, bells on
    S['noHerds'] = True; S['life'].update(cows=[], moments=[], marmots=[]); S['herdSpots'] = [{'atM': q[0], 'side': sd, 'lat': round(q[1], 1), 'kind': k, 'count': n, 'spreadM': 9, 'walk': .25, 'scale': 1.2} for m, sd, l, k, n in ((1130, 'left', 15, ['brownSwiss'], 7), (2160, 'left', 16, ['brownSwiss', 'jersey'], 7), (3120, 'left', 16, ['haflinger'], 5), (5010, 'right', 15, ['brownSwiss'], 6), (7380, 'right', 16, ['brownSwiss', 'jersey'], 7), (8720, 'left', 16, ['brownSwiss'], 8), (9240, 'left', 17, ['jersey', 'brownSwiss'], 7), (9960, 'left', 20, ['brownSwiss'], 6), (11150, 'right', 15, ['brownSwiss'], 6), (15760, 'right', 13, ['chamois'], 5), (16500, 'right', 13, ['chamois'], 5)) for q in [way.level(m, sd, l, 7, 60, 5) or (m, l)]]


def _lat(P, m):
    import numpy as np
    q = np.array(P, float); return float(np.interp(m, q[:, 0], q[:, 1]))
