"""Who is about, and the small finds: a noodle stall steaming in the first light, climbers' lamps high on the dark cone, a serow on the lava, a red fox by a wayside shrine."""
import math, random
from . import GATE, G1, G2, JUK, K1, G4, OKU, STREET, WOODS as W, way
from .build import kit, lean, put
from .town import TORII
STALL, FOX = 732, 9480


def side_up(m):      # the uphill side: the mountain's
    import functools
    a = math.atan2(-11934 + 0 * m, -4137); x, z = way.plan(m); px, pz = way.xz(35.3606, 138.7274); i = way.idx(m); return 1 if (px - x) * -way.FZ[i] + (pz - z) * way.FX[i] > 0 else -1


def apply(S, api):
    H = api['H']; mput = H['put']; P = S['place']; R = random.Random(83); on = lambda asset, m, sd, l, **o: mput(asset, m, sd, l, roadYM=.1, **o); END = api['END']
    # the stall under its lit roof
    put(S, 'fu_yatai', STALL, 5.4, up=.14); S['groundSteam'] = {'windDeg': 80, 'sunDeg': [5, 84], 'vents': [{'atM': STALL + .4, 'side': 'right', 'lat': 5.5, 'highM': 3.4, 'wideM': .8, 'upM': 1.5}]}
    S['roadsidePeople'] = [{'atM': STALL, 'side': 'right', 'lat': 4.3, 'alongM': 2.6, 'count': 3, 'pose': 'talk', 'face': 'away', 'roadYM': .13}, {'atM': 246, 'side': 'left', 'lat': 5.6, 'alongM': 5, 'count': 3, 'pose': 'talk', 'face': 'around', 'roadYM': .13}, {'atM': 408, 'side': 'right', 'lat': 5.4, 'alongM': 6, 'count': 4, 'pose': 'cheer', 'face': 'road', 'roadYM': .13}, {'atM': 1010, 'side': 'left', 'lat': 5.5, 'alongM': 5, 'count': 3, 'pose': 'cheer', 'face': 'road', 'roadYM': .13},
                           {'atM': JUK + 4, 'side': 'right', 'lat': 11, 'alongM': 14, 'count': 5, 'pose': 'cheer', 'face': 'road', 'roadYM': .1}, {'atM': G4 - 6, 'side': 'left', 'lat': 9, 'alongM': 16, 'count': 6, 'pose': 'cheer', 'face': 'road', 'roadYM': .1}]
    # lamps in a string up the dark cone: those who want to see the sun rise from the top
    S['slopeLights'] = [{'fromM': 0, 'toM': 3400, 'path': [[25300, 420], [25200, 640], [25460, 860], [25240, 1120], [25480, 1380], [25300, 1660], [25440, 1960], [25360, 2260]], 'count': 20, 'gapM': 150, 'mps': 1.2, 'k': 1.5, 'size': .5, 'color': '#ffe9bd'}]
    [put(S, 'fg_hiroba', GATE + d, sd * 9.7, up=.03, lean=lean(GATE + d, 6, sd)) for d in range(-36, 37, 12) for sd in (1, -1)]
    # the toll gate, the stations' huts and parked cars
    P += [mput('jp_ryokinjo', GATE, 'right', 0, facing='along', overRoad=True, clearM=17, roadYM=0), mput('jp_toire', K1 + 22, 'left', 13, clearM=10), on('jp_toire', JUK + 27, 'right', 12, clearM=12), on('jp_toire', OKU + 24, 'left', 12, clearM=8), on('jp_osawa', G4 + 30, 'left', 18.5, clearM=20)]
    P += [on(R.choice(('jp_kei', 'jp_kuruma')), m, sd, l, rot=R.choice((0, 180)), clearM=2) for m, sd, l in ((JUK + 7.2, 'right', 13.2), (JUK + 17.6, 'right', 13.2), (G4 - 13, 'left', 17.2), (G4 + 2.6, 'left', 17.2), (OKU + 7.4, 'left', 13.2))]
    # in the woods, one thing to find every kilometre or so
    P += [mput('jp_fuketsu', 4930, 'right', 16, rot=38, clearM=14, unlessBuilt=8), mput('jp_fuketsu', 6710, 'left', 16, rot=-38, clearM=14, unlessBuilt=8)]
    P += [mput('jp_dobajo', m, 'right', 15, rot=14, clearM=15, unlessBuilt=9) for m in (8900, 10800, 11680)] + [mput('jp_sawa', m, 'left', 11, clearM=9, unlessBuilt=7) for m in (9360, 11100, 15840)]
    P += [mput('jp_kokekabe', m, sd, 6.6, clearM=9, lean=True, unlessBuilt=6) for a, n, sd in ((8850, 4, 'left'), (14140, 3, 'right')) for m in range(a, a + 14 * n, 14)]
    put(S, 'fg_kotorii', FOX, 9.5); put(S, 'fg_kitsune', FOX - 7, 5.6, rot=20)
    put(S, 'fg_yogan0', 15640, 8.8, rot=40, scale=1.15); put(S, 'fg_kamoshika', 15640, 8.8, up=.25 + .95, rot=48)
    # the old lava flow the pines grow on: humps of mossy rock, close on both sides where it lies open
    for m in range(1500, 7300, 21):
        w = W['pine'][0] + 20 < m < W['pine'][1]
        for sd in (-1, 1):
            if R.random() < (.62 if w else .10) and not 4830 < m < 4990 and abs(m - GATE) > 60: put(S, f'fg_koke{R.randrange(3)}', m + R.randrange(-5, 6), sd * R.uniform(8.6, 20), rot=R.randrange(360), scale=round(R.uniform(.7, 1.75), 2))
    # in the cloud: the first station's shelter with its lamp, a great gate over the road between stone lanterns, a stack of cedar
    put(S, 'fg_machiai', G1 + 26, -8.2); put(S, 'fg_ootorii', 10300, .01, up=-.1, face='along', rot=180)
    for m in range(10180, 10440, 16): [put(S, 'fg_toro', m, sd * 5.7) for sd in (1, -1) if abs(m - 10300) > 9]
    put(S, 'fg_maruta', 11640, 9.4, rot=90); put(S, 'fg_maruta', 11649, 9.8, rot=90, scale=.9); put(S, 'fg_maruta', 8160, -9.6, rot=90)
    # above it: a tea house at the edge of the view
    put(S, 'fg_koya3', 13985, 13.5); S['roadsidePeople'].append({'atM': 13972, 'side': 'right', 'lat': 8, 'alongM': 10, 'count': 4, 'pose': 'cheer', 'face': 'road'})
    # room round each of them, and the way there seen from the saddle
    S['viewLanes'] += [{'lat': way.at(m, l)[0], 'lon': way.at(m, l)[1], 'widthM': r} for m, l, r in ((G1 + 26, -8, 9), (G1 + 14, -9, 8), (G1 + 2, -8.5, 7), (FOX, 9, 8), (FOX - 14, 9, 8), (11640, 10, 9), (11626, 9.5, 8), (11612, 9.5, 7), (8160, -10, 8), (8147, -9.5, 8), (13985, 16, 14), (13965, 12, 11), (15640, 10, 10), (15622, 9, 9), (4930, 14, 11), (4912, 11, 9), (6710, -14, 11), (6692, -11, 9), (8900, 14, 11), (8884, 11, 9), (10800, 14, 11), (10784, 11, 9))]
    # above the trees: bombs of lava, cairns, the plough's poles, old snow where the sun comes late
    inside = lambda m: any(a - 14 < m < b + 14 for a, b in ((24656, 24752), (25540, 25628))) or any(abs(m - v['atM']) < v['lengthM'] / 2 + 10 for v in S['lookouts'])
    for m in range(18500, 26380, 31):
        k = min(1, (m - 18500) / 3600)
        if R.random() < .16 + .5 * k and not inside(m): sd = R.choice((-1, 1)); put(S, f'fg_yogan{R.randrange(3)}', m, sd * R.uniform(7.5, 21), rot=R.randrange(360), scale=round(R.uniform(.6, 1.9), 2))
    for m in range(19900, 26380, 50): (not inside(m)) and [put(S, 'fg_yukiboo', m, sd * 5.1) for sd in ((1,) if m % 100 else (-1,))]
    for m, l in ((20420, 8.5), (21180, -9), (22330, 9), (23120, -8.5), (24180, 9), (25080, -9), (25980, 8.5)): put(S, 'fg_kerun', m, l, rot=R.randrange(360), scale=1.25)
    for i, (m, l, k, t) in enumerate(((19000, 15, 1, 6), (19720, 17, 1.1, -8), (21060, 16, 1.25, 10), (21930, -15, 1.1, -12), (22420, 17, 1.35, 4), (22830, -16, 1.0, 14), (23760, 18, 1.2, -6), (24420, -17, 1.0, 8), (25020, 16, 1.3, 0), (25260, -18, 1.1, -10), (25900, 17, 1.2, 6), (26180, -20, 1.0, 12))): put(S, f'fg_ganmyaku{i % 3}', m, l, rot=t, scale=k)
    S['snowPatches'] = []
    for i, m in enumerate(range(19700, 26330, 74)):
        k = (m - 19700) / 6600
        if R.random() < .34 + .55 * k and not inside(m): sd = side_up(m) if R.random() < .78 else -side_up(m); S['snowPatches'].append({'atM': m + R.randrange(-20, 21), 'side': 'right' if sd > 0 else 'left', 'lat': round(R.uniform(9.5, 21), 1), 'longM': round(R.uniform(12, 18 + 26 * k), 1), 'wideM': round(R.uniform(4.5, 6 + 8 * k), 1), 'deepM': round(R.uniform(.5, .9), 2), 'turn': R.randrange(-24, 25), 'seed': i + 1, 'old': 1})
    # the first lamps' light on the ground, stretch by stretch
    S['lampPools'] = {'fromM': 0, 'color': '#ffc98a', 'points': [[*way.at(q['atM'], (1 if q['side'] == 'right' else -1) * (q['lat'] - .4)), 7.5, .8] for q in kit(S)['items'] if q['asset'] == 'fu_suzuran']}
    S['life'].update(eagles=3, ravens=5)
