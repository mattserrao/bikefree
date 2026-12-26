"""Km 5.4–10.5, four ravines, each with something of its own: El Turrón's stone terraces and goats, the look back at Masca, the bar with a view at Cruz de Hilda, the gorge of Juan López open to the sea with the nets and teeth of rock, Los Carrizales and its palms, the two-sided look-out at La Tabaiba."""
import random
from shapely.geometry import Point
from . import build as B, way as W
from .build import put


def terraces(S, a, b, side, lats, kinds, seed, share=.9, skip=()):
    """old terraces beside the road in runs of four and more; none where the road bends hard or its other leg comes near"""
    R = random.Random(seed); sd = 1 if side == 'right' else -1
    for r, l in enumerate(lats):
        m, run = a + 3 * r, []
        def lay():
            if len(run) >= 4: [put(S, kinds[(int(run[0]) // 40 + r) % len(kinds)], q, side, l, **({} if sd > 0 else {'rot': 180} if TURN else {})) for q in run]
            run.clear()
        while m < b:
            ok = R.random() < share and not any(p < m < q for p, q in skip) and abs(B.bend(m, 14)) < .017 and B.ROAD.distance(Point(W.plan(m, sd * (l + 2.6)))) > l - 1.5 and B.ROAD.distance(Point(W.plan(m, sd * (l + 18)))) > l + 9      # (nobody on another leg sees its back)
            if ok: run.append(round(m, 1))
            else: lay()
            m += 8.05 / max(.5, 1 - sd * l * B.bend(m))
        lay()


TURN = False      # (a terrace's wall looks to the road, whichever side it lies on)


def apply(S, api):
    MZ, VI, PA = 'mc_bancal', 'mc_bancalv', 'mc_bancalp'
    # the climb to the col and the first bends below it, before the rock wall begins (km 3.4–4.95 is left as it was)
    terraces(S, 420, 640, 'left', (12.5, 20.5), (VI, MZ), 55); terraces(S, 700, 860, 'right', (12.5, 20.5, 28.5), (PA, VI, MZ), 56); terraces(S, 2090, 2230, 'right', (12.5, 20.5), (MZ, PA), 57, .75)
    for m, sd, l, n, k in ((470, 'right', 11, 'mc_casa0', 1), (655, 'left', 11, 'mc_pajar', 1), (690, 'left', 9, 'drago', 1.8), (905, 'right', 9.5, 'cardon', 2.1), (1080, 'left', 9.5, 'chumbera', 1.8), (1190, 'right', 9.5, 'drago', 1.6), (1700, 'right', 9.5, 'agave', 1.4), (1715, 'right', 11, 'cardon', 2.2), (2120, 'left', 12, 'mc_casa4', 1), (2150, 'left', 11, 'mc_pajar', 1), (2170, 'left', 9.5, 'drago', 1.7), (2440, 'right', 9.5, 'cardon', 2.3), (2900, 'right', 9.5, 'cardon', 1.9), (3180, 'right', 9.5, 'agave', 1.4)): put(S, n, m, sd, l, scale=k)
    put(S, 'mc_vista', 2318, 'left', 10.4, rot=180)
    # El Turrón, km 5.86–6.0: a stone hamlet at the road
    B.street(S, 5862, 5992, 'left', 8.2, ['mc_casa4', 'mc_casa0', 'mc_casa2', 'mc_pajar'], 61, wall=['mc_muro']); B.street(S, 5870, 5985, 'right', 8.6, ['mc_casa0', 'mc_casa4', 'mc_casa6'], 62, wall=['mc_muro']); B.walk(S, 5862, 5994, ('left', 'right'))
    for i in range(4): m = 6676.75 + 10.5 * i; B.pin(S, f'mc_cara{i}', *W.plan(m), W.ele(m), 0, foot=False)      # the high wall between two legs of the road, faced with the village's stone
    terraces(S, 5560, 5850, 'right', (13, 21, 29), (MZ, VI, PA), 63); terraces(S, 6010, 6240, 'right', (12.5, 20.5, 28.5), (VI, PA, MZ), 64)
    for m, sd, l, n, k in ((5700, 'right', 9, 'drago', 1.7), (5745, 'left', 12, 'mc_era', 1), (5852, 'right', 9, 'mc_colmenas', 1.2), (6004, 'left', 8.5, 'chumbera', 1.6), (6120, 'left', 8.6, 'mc_pajar', 1), (6330, 'right', 11, 'mc_pajar', 1), (6345, 'right', 8, 'chumbera', 1.5)): put(S, n, m, sd, l, scale=k)
    # the walls of dry stone that carried the old mule road
    for a, b, sd, l in ((5470, 5560, 'right', 6.4), (6060, 6300, 'left', 6.2), (6400, 6470, 'right', 6.6), (8230, 8420, 'right', 6.6), (8980, 9120, 'right', 6.4), (9560, 9740, 'right', 6.4)):
        m = a
        while m < b: put(S, 'mc_muro', m, sd, l); m += 6.03 / max(.6, 1 - (1 if sd == 'right' else -1) * l * B.bend(m))
    # Cruz de Hilda, km 7.24: the bar above two gorges
    put(S, 'mc_bar', 7243, 'right', 15.5); put(S, 'mc_vista', 7236, 'left', 10.4, rot=180); [put(S, n, m, 'right', l) for n, m, l in (('banco', 7222, 7), ('macetas', 7262, 7.4), ('cartel_camello', 7000, 90))][:2]; S['roadKit']['items'] = [q for q in S['roadKit']['items'] if q['asset'] != 'cartel_camello']
    put(S, 'drago', 7278, 'right', 10, scale=1.9); put(S, 'drago', 7208, 'right', 11, scale=1.4); B.walk(S, 7212, 7278, ('right',))
    # the teeth of rock over the second gorge, one after another, each another shape
    for m, r, n, k, up in ((3508, 26, 'menuda', 1.0, 5), (7566, 30, 'mediana', 1.0, 6), (7596, 40, 'grande', .9, 11), (8036, -34, 'menuda', 1.2, -5), (8118, 24, 'mediana', .9, -5), (8262, 30, 'mediana', .8, 2), (9270, -32, 'mediana', 1.1, -10), (9790, 30, 'menuda', 1.2, 5)): B.rock(S, n, *W.plan(m, r), W.ele(m) + up, m * 7, k)
    for m, sd, l, n, k in ((6690, 'left', 10.5, 'mc_pajar', 1), (6712, 'left', 9.4, 'mc_horno', 1), (6730, 'left', 9, 'chumbera', 1.7), (7030, 'right', 9.4, 'drago', 1.8), (7045, 'right', 8.4, 'mc_colmenas', 1.2), (7480, 'right', 9.4, 'chumbera', 1.8), (9085, 'right', 11, 'mc_casa0', 1), (9106, 'right', 9.2, 'drago', 1.5), (9500, 'right', 9.3, 'cardon', 2.2), (9700, 'right', 9.2, 'chumbera', 1.9), (9900, 'right', 9.4, 'drago', 1.9), (10060, 'right', 11, 'mc_pajar', 1), (10082, 'right', 8.6, 'mc_colmenas', 1.3), (10160, 'left', 9.3, 'agave', 1.5), (10240, 'right', 9.4, 'cardon', 2.0)): put(S, n, m, sd, l, scale=k)
    put(S, 'mc_vista', 8186, 'left', 10.4, rot=180); put(S, 'mc_vista', 9968, 'left', 10.4, rot=180)
    # Los Carrizales, km 8.55–8.9: palms, terraces down the ravine, three houses at the bus stop
    terraces(S, 8520, 8890, 'left', (14, 22, 30), (PA, MZ, VI), 71, .85, skip=((8686, 8724),)); terraces(S, 8560, 8860, 'right', (12.5, 20.5), (VI, MZ), 72, .8, skip=((8650, 8760),))
    for m, sd, l, n in ((8668, 'right', 9, 'mc_casa4'), (8686, 'right', 9.2, 'mc_casa2'), (8738, 'right', 9.6, 'mc_casa0'), (8704, 'left', 10, 'mc_pajar')): put(S, n, m, sd, l)
    put(S, 'mc_horno', 8716, 'right', 9); put(S, 'burro', 8654, 'right', 7.4); put(S, 'mc_parra', 8722, 'right', 14)
    for m, sd, l, n, k in ((8300, 'right', 9.5, 'cardon', 2.2), (8318, 'right', 12, 'cardon', 1.8), (8420, 'left', 9, 'agave', 1.3), (9150, 'right', 9, 'cardon', 2.4), (9168, 'right', 12, 'chumbera', 1.8), (9420, 'right', 9.5, 'drago', 2.1), (9640, 'right', 9, 'agave', 1.4), (9652, 'right', 10.5, 'agave', 1.1), (6560, 'right', 9.5, 'cardon', 2.1), (6820, 'right', 9, 'agave', 1.3), (6835, 'right', 10.5, 'cardon', 1.7), (7420, 'right', 9.4, 'cardon', 2.2), (7760, 'right', 9.3, 'agave', 1.4), (7900, 'right', 9.6, 'drago', 1.7)): put(S, n, m, sd, l, scale=k)
    row = lambda a, b, e, lat, to, side, sp, k=1., g=.2: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'latToM': to, 'sides': side, 'species': [sp], 'scale': k, 'gap': g}
    S['treeRows'] += [row(5560, 6300, 34, 34, 60, 'right', 'palmizio0', .8), row(8480, 8940, 15, 10, 60, 'left', 'palmizio0', .95), row(8500, 8940, 19, 11, 40, 'right', 'palmizio1', .95)]
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((7238, 'right', 10.5, 8, 12, 'talk', 'around'), (7238, 'left', 9.4, 5, 6, 'talk', 'away'), (8186, 'left', 9.4, 3, 5, 'talk', 'away'), (9968, 'left', 9.4, 4, 5, 'talk', 'away'), (5106, 'right', 7.6, 5, 6, 'talk', 'around'), (8708, 'right', 7.4, 3, 6, 'talk', 'road'))]
    S['herdSpots'] = S.get('herdSpots', []) + [{'atM': m, 'side': sd, 'lat': l, 'kind': ['goatBrown', 'goatWhite'], 'count': c, 'spreadM': s, 'walk': .25} for m, sd, l, c, s in ((780, 'left', 10, 8, 9), (2560, 'right', 10, 6, 8), (5640, 'right', 9.4, 9, 9), (6260, 'right', 9.5, 5, 6), (7680, 'right', 11, 7, 9), (9340, 'right', 10, 8, 9))]
