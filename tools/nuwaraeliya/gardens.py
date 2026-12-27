"""The tea and its people, from Ramboda to the edge of the wood: pickers, sheds, lorries, workers' lines, a teapot as big as a house, and what waits in the mist."""
from . import plan as P, way as W


def apply(S, api):
    put, END = api['put'], api['END']; L = S['place']; k = lambda a, m, sd, l, **o: L.append(put(a, m, sd, l, **{'keep': True, 'clearM': 4, 'unlessBuilt': 0, **o})); home = lambda a, m, sd, off, **o: S['homes'].setdefault('place', []).append({'asset': a, 'atM': m, 'side': sd, 'offM': off, **o})
    S['placeReachM'].update({'nu_shed': 420, 'nu_lorry_truck': 380, 'nu_teapot': 900, 'nu_langurs': 150, 'nu_vegstall': 260, 'te_teashop': 400, 'te_bus': 420, 'te_tuktuk': 260, 'te_tuktukb': 260, 'te_tuktukg': 260, 'te_shelter': 300, 'nu_pond': 300, 'nu_washing': 220})
    spot = lambda m, sd, lat, n=7, w=11: {'atM': m, 'side': sd, 'lat': lat, 'count': n, 'spreadM': w}
    S['teaPickers'] = {'assets': ['nu_pickera', 'nu_pickerb', 'nu_pickerc', 'nu_pickerd'], 'sizeK': 1.12, 'reachM': 380, 'spots': [spot(*q) for q in ((840, 'right', 15), (1330, 'right', 22, 9, 16), (3060, 'left', 15), (3860, 'left', 16), (4560, 'left', 15, 9, 14), (5230, 'right', 15), (6180, 'left', 15), (7060, 'left', 16, 9, 14), (8040, 'left', 14), (8700, 'left', 15, 8), (9200, 'left', 17), (10340, 'right', 15), (10960, 'left', 15, 9, 15), (11640, 'left', 15), (12620, 'right', 15), (13360, 'right', 16, 10, 16), (14120, 'left', 15), (14880, 'right', 15, 8))]}
    # Ramboda: a street of low houses, stalls, a bus
    for a, m, sd, o in P.HOMES: home(a, m, sd, o)
    for m, sd in P.TEASHOPS: k('te_teashop', m, sd, 9.5)
    for m, sd in ((230, 'left'), (4420, 'left'), (10630, 'left'), (13980, 'left'), (15196, 'right'), (18640, 'right'), (18656, 'right'), (18674, 'right'), (19120, 'left')): k('nu_vegstall', m, sd, 8.2)
    for m, sd, l in P.SHEDS: k('nu_shed', m, sd, l, clearM=7)
    for m, sd, r in P.LORRIES: k('nu_lorry_truck', m, sd, 7.8, facing='along', rot=r)
    for i, (m, sd) in enumerate(((210, 'left'), (320, 'right'), (3400, 'left'), (6362, 'left'), (9900, 'left'), (10610, 'left'), (12500, 'left'), (15176, 'right'), (18690, 'right'), (19150, 'left'))): k(('te_tuktuk', 'te_tuktukb', 'te_tuktukg')[i % 3], m, sd, 7, facing='along', rot=0 if sd == 'left' else 180)
    for m, sd in ((130, 'right'), (6410, 'left'), (19300, 'right')): k('te_bus', m, sd, 7.6, facing='along', rot=0 if sd == 'left' else 180)
    for m, sd in ((110, 'right'), (1192, 'left'), (3330, 'left'), (6430, 'left'), (13100, 'right')): k('te_shelter', m, sd, 8)
    k('nu_teapot', *P.POT, scale=1.4, clearM=18, rot=-38); S['groundSteam'] = {'vents': [{'atM': 11990, 'side': 'right', 'lat': 19, 'highM': 9, 'wideM': 2.2, 'thick': .34, 'puffs': 8, 'upM': 5.2}], 'windDeg': 60, 'sunDeg': [16, 80]}
    # the planter's bungalow: its pond, its hedge, roses; washing on the lines behind the workers' rooms
    k('nu_pond', 12330, 'right', 18.5, clearM=12); [k('nu_hedge', m, 'right', 8.6, facing='along', rot=90, clearM=1) for m in range(12306, 12356, 4) if m not in (12330,)]; [k(q, m, 'right', 12, clearM=2, **o) for q, m, o in (('nu_rosesred', 12314, dict(facing='along', rot=90)), ('nu_rosesgold', 12346, dict(facing='along', rot=90)), ('nu_coneyew', 12322, {}), ('nu_ballyew', 12338, {}))]
    for m, sd, l in ((4446, 'left', 13.5), (5884, 'left', 13.5), (9762, 'left', 13.5), (13626, 'left', 13.5), (13744, 'left', 13.5)): k('nu_washing', m, sd, l, facing='along', rot=90, clearM=3)
    # avenues of silver oak, each its own length of the climb; jacarandas by the bungalow
    S['treeRows'] = [api['row'](a, b, 8.6, sd, sp, e, gap=.08, scale=sc) for a, b, sd, sp, e, sc in ((3720, 4400, 'both', ('eucalipto0', 'eucalipto1'), 17, .9), (4960, 5400, 'both', ('guayacan0', 'eucalipto0', 'eucalipto1'), 21, .85), (5790, 5990, 'right', ('sarro0', 'sarro1', 'encenillo0'), 7, .6), (6480, 7122, 'both', ('eucalipto1', 'eucalipto0'), 19, 1.), (7196, 7300, 'both', ('eucalipto1', 'eucalipto0'), 19, 1.), (10700, 11180, 'both', ('eucalipto0', 'eucalipto1'), 13, 1.05), (12200, 12296, 'both', ('gualanday0',), 26, .72), (12372, 12760, 'both', ('gualanday0',), 26, .72), (13800, 14420, 'both', ('eucalipto0',), 18, .95), (14600, 15300, 'left', ('sarro0', 'sarro1'), 16, .7))] + [api['row'](5770 + 3 * k, 6000, l, 'right', ('encenillo0', 'sarro0', 'eucalipto0', 'encenillo1'), 13, gap=.12, scale=.62) for k, l in enumerate((13, 18, 24, 31))] + S['treeRows']
    k('nu_ropeway', 13960, 'right', .01, facing='along', rot=0, overRoad=True, roadYM=0, clearM=0, pinned=True); S['placeReachM']['nu_ropeway'] = 700
    # small finds
    for m, sd, l, r in ((12830, 'right', 5.4, 0), (17240, 'left', 6.2, 0)): k('nu_langurs', m, sd, l, scale=1.5, roadYM=.62 if m < 15000 else .1, rot=r, clearM=2)
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': 'sika', 'count': n, 'spreadM': 7, 'walk': .12, 'scale': 1.25} for m, sd, l, n in ((16420, 'right', 11, 3), (18240, 'left', 12, 4))]
    who = {'look': {'packs': 0, 'jackets': .1, 'hoodies': 0, 'shirts': ['#f1eee4', '#d9a23a', '#3a8a86', '#c4452f', '#8a5a9a', '#e8c9a0'], 'pants': ['#6b6256', '#4a5a78', '#8a7a62']}}
    G = lambda m, sd, lat, al, n, pose, face, kids=.15: {'atM': m, 'side': sd, 'lat': lat, 'alongM': al, 'count': n, 'pose': pose, 'face': face, 'kids': kids, **who}
    S['roadsidePeople'] = [G(180, 'left', [7.4, 8.6], 6, 4, 'talk', 'around'), G(1222, 'left', [6.9, 8.4], 8, 7, 'photo', 'road'), G(1966, 'left', [9, 11], 5, 4, 'talk', 'around'), G(3490, 'left', [7.4, 8.6], 6, 4, 'mixed', 'around'), G(5766, 'right', [8.5, 10], 5, 4, 'talk', 'around'), G(6340, 'left', [7.2, 8.6], 6, 5, 'talk', 'road'), G(9860, 'left', [7.4, 8.6], 6, 4, 'mixed', 'road'), G(10630, 'left', [6.8, 7.4], 5, 3, 'talk', 'road'), G(11248, 'left', [8.6, 10], 5, 4, 'talk', 'around'), G(11982, 'right', [9.5, 13], 9, 8, 'photo', 'away'), G(12484, 'left', [7.4, 8.6], 6, 4, 'cheer', 'road'), G(13306, 'right', [8.6, 10], 5, 4, 'talk', 'around'), G(13980, 'left', [6.8, 7.4], 5, 3, 'cheer', 'road'), G(15180, 'right', [7, 8.4], 8, 5, 'mixed', 'road'), G(18656, 'right', [6.9, 7.4], 12, 6, 'mixed', 'road'), G(19130, 'left', [6.9, 7.4], 5, 3, 'cheer', 'road')]
    S['roadsidePeople'] += [{'atM': 6880, 'side': 'left', 'lat': [6.8, 8.4], 'alongM': 16, 'count': 16, 'pose': 'cheer', 'face': 'road', 'kids': 1, 'look': {'packs': .5, 'jackets': 0, 'hoodies': 0, 'caps': 0, 'shirts': ['#ffffff', '#f6f4ec'], 'pants': ['#2b3a66', '#f1eee4'], 'shorts': ['#2b3a66', '#2b3a66'], 'skirtCols': ['#ffffff', '#f1eee4']}}]      # (the estate school has come out to the road)
    S['company'] = 4
    flowers(S, put, G); phones(S, put)


def flowers(S, put, G):
    """What the review asked for: bushes in flower at the inside of every bend, beside the brooks and where a wall begins; bougainvillea over the high walls; kites; white letters on a hillside"""
    import math
    from .height import at_xy
    L = S['place']; k = lambda a, m, sd, l, **o: L.append(put(a, m, sd, l, **{'clearM': .5, 'overRoad': True, 'keep': True, **o}))
    for c, sd in ((2224, 'left'), (2437, 'right'), (2671, 'left'), (2849, 'right'), (3088, 'left')):
        for i, d in enumerate((-13, -8, -3, 2, 7, 12)): k('nu_shrub', c + d, sd, 5.7 + .3 * (i % 2), roadYM=-.12, rot=40 * i, scale=round(.8 + .12 * (i % 3), 2))
    for m, sd, l in ((2066, 'right', 5.5), (2070, 'right', 5.8), (3174, 'left', 5.7), (3178, 'left', 6)): k('nu_shrub', m, sd, l, roadYM=-.12, rot=m * 7 % 90)
    for m, sd, foot, _ in P.BROOKS:
        for i, (d, l, s) in enumerate(((-7.5, 11, 1.2), (7.5, 11, 1.25), (-8.5, 14.5, 1.5), (8.5, 14, 1.5), (-9, 18.5, 1.6), (9, 18, 1.7), (-8, 22.5, 1.5), (8, 22.5, 1.5))): k('nu_shrub', m + d, 'right' if sd > 0 else 'left', l, rot=i * 47, scale=s)
        S['treeRows'] = S['treeRows'] + [api_row(m + a, m + b, 13, 'right' if sd > 0 else 'left') for a, b in ((-17, -10), (10, 17))]
    for i, (m, sd) in enumerate(((2262, 'left'), (2304, 'left'), (2352, 'left'), (2546, 'right'), (2581, 'right'), (2622, 'right'), (2704, 'left'), (2742, 'left'), (2795, 'left'), (2905, 'right'), (2958, 'right'), (3020, 'right'))): k(('nu_creeper', 'nu_creeper', 'nu_creeperb')[i % 3], m, sd, 5.56, rot=180, roadYM=.56, lean=True, scale=(1, 1.15, .95)[i % 3])
    x, y = W.xy(10292, 44); L.append({'asset': 'nu_kites', 'lat': W.ll(x, y)[0], 'lon': W.ll(x, y)[1], 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(-(W.head(10200) + 200) % 360, 1), 'yAbs': round(float(at_xy(x, y)), 2), 'clearM': 24}); S['roadsidePeople'] += [G(10286, 'right', [20, 34], 9, 9, 'cheer', 'away', 1)]
    x, y = W.xy(14600); h = W.head(14600) - 4; a = math.radians(h); fx, fy = math.sin(a), math.cos(a)
    for i, c in enumerate('TEA COUNTRY'):
        if c == ' ': continue
        u = (i - 5) * 5.3; X, Y = x + fx * 88 + fy * u, y + fy * 88 - fx * u; L.append({'asset': f'nu_letter{c.lower()}', 'lat': round(W.ll(X, Y)[0], 7), 'lon': round(W.ll(X, Y)[1], 7), 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round(-(h + 180) % 360, 1), 'yAbs': round(float(at_xy(X, Y)), 2), 'scale': .72, 'clearM': 11}); S['placeReachM'][f'nu_letter{c.lower()}'] = 900
    la, lo = W.ll(x + fx * 48, y + fy * 48); S['viewLanes'] = S.get('viewLanes', []) + [{'lat': la, 'lon': lo, 'widthM': 46}]; S['placeReachM'].update(nu_shrub=200, nu_creeper=420, nu_creeperb=420, nu_kites=700)


def api_row(a, b, lat, sd): return {'fromM': a, 'toM': b, 'lateralM': lat, 'everyM': 3.4, 'species': ['sarro0', 'sarro1'], 'gap': 0, 'sides': sd, 'latToM': 21, 'scale': .55}


def phones(S, put):
    """Phones draw no tea of their own (the engine does, and leaves these out: noPlace in js/engine/routes.js): rows of clipped bushes along the road, round houses, sheds, brooks, walls and the railway"""
    from .height import at
    busy = [(m, sd, P._W[a][0] / 2 + 11) for a, m, sd, _ in P.HOMES] + [(m, sd, 15) for m, sd, _ in P.SHEDS] + [(m, sd, 16) for m, sd in P.TEASHOPS] + [(m, sd, 14) for m, sd, _ in P.LORRIES] + [(m, 'right' if sd > 0 else 'left', 16) for m, sd, _, _ in P.BROOKS] + [(P.POT[0], P.POT[1], 28), (12330, 'right', 38), (9450, 'left', 30), (9450, 'right', 30)]
    for sd in ('left', 'right'):
        g = 1 if sd == 'right' else -1
        for m in range(660, 15440, 16):
            if P.WALLS[0] - 10 < m < P.WALLS[1] + 10 or any(q == sd and abs(m - a) < r for a, q, r in busy): continue
            for l in (8.3, 12.3):
                if sd == 'right' and 7710 < m < 8310 and l > 9: continue
                h = [at(m + u, g * (l + v)) for u in (-6, 6) for v in (0, 2)]; dy = W.ele(m + 6) - W.ele(m - 6)
                if max(h) - min(h) > 2.6 or abs((h[2] - h[0]) - dy) > 1.1: continue
                S['place'].append(put('nu_teastrip', m, sd, l, lean=True, clearM=.01))
    S['placeReachM']['nu_teastrip'] = 150
