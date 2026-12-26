"""Km 0 to 11.2: a coal town of low houses with its railway, banana gardens, Guatá round its chapel, then the wooden farms of the Italian settlers, each in a yard of its own."""
import math, random
from . import plan as P, way as W
from .base import adder, fence, level, other, people, row, sg
WIDE = {'sc_mineiro': 7.3, 'sc_colono': 12.6, 'sc_moderna': 12.6, 'sc_pedra': 11.6, 'sc_venda': 11.4, 'sc_sobrado': 12.6, 'sc_enxaimel': 12.6, 'sc_cafe': 17.4}
# the farms: metre of the house, its side, the house, what grows beside it, its fence
FARMS = [(1395, 'left', 'sc_colono', 'banana', 'ripas'), (1700, 'left', 'sc_sobrado', 'horta', 'cerca'), (2060, 'left', 'sc_colono', 'milho', 'ripas'), (2660, 'right', 'sc_pedra', 'banana', 'taipa'), (2960, 'left', 'sc_colono', 'horta', 'cerca'), (3230, 'right', 'sc_enxaimel', 'banana', 'ripas'), (3520, 'left', 'sc_sobrado', 'milho', 'ripas'),
         (3830, 'right', 'sc_colono', 'banana', 'cerca'), (4210, 'right', 'sc_pedra', 'horta', 'taipa'), (4560, 'left', 'sc_colono', 'banana', 'ripas'), (5980, 'right', 'sc_sobrado', 'milho', 'cerca'), (6190, 'left', 'sc_colono', 'parreira', 'ripas'), (6470, 'right', 'sc_enxaimel', 'parreira', 'cerca'), (6780, 'left', 'sc_pedra', 'milho', 'taipa'),
         (7090, 'right', 'sc_sobrado', 'horta', 'ripas'), (7420, 'left', 'sc_colono', 'parreira', 'cerca'), (7720, 'left', 'sc_enxaimel', 'milho', 'ripas'), (8020, 'right', 'sc_colono', 'parreira', 'taipa'), (8290, 'left', 'sc_sobrado', 'horta', 'cerca'), (8650, 'left', 'sc_pedra', 'parreira', 'taipa'), (8940, 'right', 'sc_colono', 'milho', 'ripas'),
         (9470, 'left', 'sc_enxaimel', 'parreira', 'cerca'), (9760, 'left', 'sc_colono', 'horta', 'ripas'), (10290, 'left', 'sc_sobrado', 'milho', 'taipa'), (10560, 'left', 'sc_pedra', 'parreira', 'cerca')]
GARDENS = [(1470, 1610, 'left'), (1236, 1352, 'left'), (1480, 1640, 'right'), (2130, 2260, 'left'), (2420, 2590, 'left'), (2740, 2900, 'right'), (3040, 3170, 'left'), (3300, 3440, 'right'), (3600, 3760, 'left'), (3910, 4060, 'right'), (4290, 4480, 'right'), (4640, 4800, 'left'), (4660, 4840, 'right')]
VINES = [(8330, 8590, 'left', 40), (8700, 8890, 'left', 40), (9040, 9210, 'right', 40), (9820, 10060, 'left', 44), (9960, 10110, 'right', 30), (10340, 10510, 'right', 30), (10620, 10820, 'left', 40)]      # the settlers' vineyards
MILL = 7262      # a water mill of our own, in the plainest part of the farms
CHAPEL = 9262      # São Rafael, where the map has it


def street(H, a, b, sd, off, kinds, holes=()):
    """houses side by side along a stretch"""
    m, k = float(a), 0
    while True:
        n = kinds[k % len(kinds)]; w = WIDE[n]; q = W.pos(m, sg(sd) * off); e = m
        while math.dist(q, W.pos(e, sg(sd) * off)) < w and e < m + 40: e += .5
        if e > b: return
        h = next((h for h in holes if h[0] < e and h[1] > m), None)
        if h: m = h[1]; continue
        H.append({'asset': n, 'atM': round((m + e) / 2, 1), 'side': sd, 'offM': off, 'turn': 0}); m = e + (0 if n == 'sc_mineiro' else 2.5); k += 1


def farm(S, it, H, R, f, i):
    m, sd, house, crop, wall = f; off = 16 + (i % 3) * 1.5; H.append({'asset': house, 'atM': m, 'side': sd, 'offM': off, 'turn': (-7, 0, 6, 0)[i % 4]}); up = 1 if i % 2 else -1
    H.append({'asset': 'sc_galpao' if i % 3 != 1 else 'sc_paiol', 'atM': m + up * 19, 'side': sd, 'offM': off + 9, 'turn': up * 12}); fence(it, m - 27, m + 29, sd, 7.9, wall, holes=[(m - 3.4, m + 1.4)]); it('lampiao', m + 2.6, sd, 8.6)
    [fence(it, m + e, m + e + 1.5, sd, 7.9, wall) for e in ()]
    c = m - up * 14
    if crop == 'banana': [it(f'banana{(j * 5 + k) % 3}', c + (j - 1.5) * 4.2 + R.uniform(-.6, .6), sd, 11.5 + k * 4.4 + R.uniform(-.6, .6), rot=R.randrange(360), scale=round(R.uniform(.95, 1.25), 2), foot=False) for j in range(4) for k in range(5)]
    elif crop == 'horta': it('horta', c, sd, 12); it('horta', c - up * 1, sd, 17.4); [it(f'banana{j}', c + (j - 1) * 4.6, sd, 24, rot=j * 80, foot=False) for j in range(3)]
    elif crop == 'milho': [it('milho', c + (j - .5) * 8, sd, 11.6 + k * 4.9, foot=False) for j in range(2) for k in range(3)]
    else: it('parreira', c, sd, 13.4, foot=False); it('parreira', c - up * .5, sd, 20.2, foot=False); it('banco', c + up * 5.6, sd, 10.6)
    [it(f'banana{j % 3}', m + up * (9.5 + j * 2.8), sd, off + 13 + (j % 2) * 3, rot=j * 70, scale=1.15, foot=False) for j in range(3)]
    for j, (a, d, l) in enumerate((('lenha', up * 9.5, 11.5), ('varal', up * 13.5, 13), ('galinhas', up * 6.5, 10), ('carroca', up * 17, 10.8), ('poco', up * 11, 10.6))):
        if (i + j) % 5 < 3: it(a, m + d, sd, l, rot=(i * 37 + j * 50) % 40 - 20)
    if i % 2 == 0: people(S, (m + up * 5, sd, [9.4, 11.4], 5, 2 + i % 3, ('talk', 'cheer')[i // 2 % 2], ('around', 'road')[i // 2 % 2]))


def apply(S, api):
    it = adder(S); R = random.Random(1420); H = []
    S['places'].update(none=[], lanes=False); S['keepClear'] = True; S['kits'] = ['models/rastro/train.json', 'models/nextregions/brasil.json']; S['place'] = [q for q in S['place'] if q['asset'] == 'bz_placa']; S['paving'] = []; S['verge']['debris'] = []; S.pop('poles', None); S['verge']['poles'] = []
    # ---- Lauro Müller: miners' rows wall to wall, a shop and an inn between them, the church on its rise, the workshops, the pit; the railway on the right past the houses
    street(H, 6, 566, 'left', 11, ['sc_mineiro'] * 5 + ['sc_venda'] + ['sc_mineiro'] * 6 + ['sc_colono'], holes=[(196, 206), (346, 356)]); street(H, 6, 556, 'right', 11, ['sc_mineiro'] * 4 + ['sc_moderna'] + ['sc_mineiro'] * 7 + ['sc_venda'], holes=[(120, 130), (268, 318), (430, 440)])
    H.append({'asset': 'sc_igreja', 'atM': 293, 'side': 'right', 'offM': 22, 'turn': 0}); it('oficina0', 590, 'left', 13, foot=False); it('oficina1', 614, 'left', 13, foot=False); it('torre', 700, 'left', 27, rot=6); it('oficina1', 668, 'left', 16, rot=0, foot=False)
    for q in (-1.0, 1.0): it('roda', 700 + q * 1.0, 'left', 27, up=20.6, rot=6 + 90, foot=False, spin={'rpm': 9 * q, 'axis': 'x', 'up': 20.6})
    for j, (m, l) in enumerate(((640, 14), (647, 21), (728, 16), (738, 26), (746, 17))): it('carvao', m, 'left', l, scale=(1.1, 1.5, 1, 1.7, 1.2)[j], rot=j * 50, foot=False)
    [it('vagoneta', 686 + 3.6 * j, 'left', 10.4, face='along') for j in range(12)]; [it('lenha', m, 'left', 14, rot=q) for m, q in ((716, 8), (681, -6))]; it('silo', 742, 'right', 16.4, foot=False); [it('carvao', 757 + 9 * j, 'right', 23.5 + (j % 2) * 3, scale=1.2 + .2 * (j % 3), rot=70 * j, foot=False) for j in range(4)]
    street(H, 770, 1210, 'left', 12, ['sc_mineiro'] * 4 + ['sc_colono'] + ['sc_mineiro'] * 5, holes=[(905, 925), (1040, 1062)]); fence(it, 770, 1210, 'left', 7.6, 'cerca', holes=[(m, m + 3.5) for m in range(781, 1210, 23)]); [it('horta', m, 'left', 9.8 + 14, foot=False) for m in (915, 1051)]
    for a, b in ((5, 572), (4982, 5744)): [fence(it, a, b, sd, 5.95, 'calcada') for sd in ('left', 'right')]
    [it('lampiao', m, sd, 7.2) for m in range(30, 560, 44) for sd in ('left', 'right')]; [it('lampiao', m, 'left', 6.9) for m in range(600, 1220, 52)]
    people(S, (222, 'left', [7.2, 9.4], 9, 5, 'talk', 'around'), (300, 'right', [8, 14], 14, 9, 'cheer', 'road'), (392, 'right', [7.2, 9.4], 9, 5, 'cheer', 'road'), (470, 'left', [7.2, 9.4], 9, 4, 'talk', 'around'), (596, 'left', [8, 10.5], 10, 5, 'cheer', 'road'), (650, 'left', [7.4, 9.4], 6, 4, 'talk', 'around'), (820, 'left', [8.4, 10], 7, 4, 'cheer', 'road'), (1000, 'left', [8.4, 10], 7, 3, 'talk', 'around'), (1130, 'left', [8.4, 10], 7, 4, 'cheer', 'road'))
    # the coal train: it waits under the loading bin, keeps the rider company to km 2.2 and turns off into the hills
    S['linesideTrain'] = {'fromM': 610, 'toM': 2330, 'side': 'right', 'lat': 16.4, 'inM': 90, 'inLat': 30, 'outM': 330, 'outLat': 96, 'gaugeM': 1.24, 'setOutM': 640, 'standM': 752, 'leaveM': 1990, 'leadM': 62, 'maxMps': 16, 'cars': [['rr_loco', 9.6], ['rr_tender', 4.9]] + [['rr_orewagon', 5.9]] * 6, 'chimney': [0, 4.35, -3.55], 'rods': ['rr_rods', .24, .54], 'smoke': '#d9cfc6', 'bed': '#5d574f', 'sleeper': '#46382c', 'rail': '#8f8a84', 'slope': '#3f4a24'}
    # ---- banana gardens
    for a, b, sd in GARDENS:
        for k in range(4):
            m = a + (k % 2) * 2.4
            while m < b: it(f'banana{R.randrange(3)}', m + R.uniform(-.7, .7), sd, 9.4 + k * 4.6 + R.uniform(-.6, .6), rot=R.randrange(360), scale=round(R.uniform(.95, 1.3), 2), foot=False); m += 4.9
        fence(it, a - 2, b + 2, sd, 7.0, 'ripas')
    # ---- Guatá
    street(H, 4985, 5370, 'left', 12, ['sc_moderna', 'sc_colono', 'sc_mineiro', 'sc_mineiro', 'sc_venda', 'sc_sobrado'], holes=[(5150, 5165)]); street(H, 4985, 5350, 'right', 12, ['sc_colono', 'sc_mineiro', 'sc_mineiro', 'sc_moderna', 'sc_pedra'], holes=[(5190, 5204)]); street(H, 5452, 5740, 'right', 12.5, ['sc_mineiro', 'sc_mineiro', 'sc_colono', 'sc_enxaimel']); street(H, 5390, 5730, 'left', 12.5, ['sc_colono', 'sc_pedra', 'sc_mineiro', 'sc_mineiro', 'sc_moderna'], holes=[(5560, 5575)])
    H.append({'asset': 'sc_igreja', 'atM': 5402, 'side': 'right', 'offM': 21, 'turn': 0}); [fence(it, 4985, 5740, sd, 7.6, 'cerca', holes=[(m, m + 3.6) for m in range(4992, 5740, 17)] + ([(5368, 5436)] if sd == 'right' else [])) for sd in ('left', 'right')]; [it('lampiao', m, sd, 7.0) for m in range(5000, 5740, 48) for sd in ('left', 'right')]
    people(S, (5398, 'right', [8, 14], 16, 9, 'cheer', 'road'), (5110, 'left', [8.6, 10.4], 7, 4, 'cheer', 'road'), (5262, 'right', [8.6, 10.4], 7, 4, 'talk', 'around'), (5505, 'left', [8.6, 10.4], 7, 4, 'cheer', 'road'), (5650, 'right', [8.6, 10.4], 7, 3, 'talk', 'around'))
    # ---- the farms, São Rafael's chapel, the lookout of km 12 with its snack bar
    for i, f in enumerate(FARMS): farm(S, it, H, R, f, i)
    it('capela', CHAPEL, 'left', 14.5, foot=False); fence(it, CHAPEL - 26, CHAPEL + 30, 'left', 8.6, 'taipa', holes=[(CHAPEL - 3, CHAPEL + 3)]); [it('lampiao', CHAPEL + q, 'left', 9.6) for q in (-5, 5)]; people(S, (CHAPEL + 2, 'left', [10, 16], 12, 7, 'talk', 'around'))
    H.append({'asset': 'sc_cafe', 'atM': 10925, 'side': 'right', 'offM': 24, 'turn': 0}); [it('mesas', 10905 + 9 * j, 'right', 14 + (j % 2) * 3) for j in range(5)]; [it('lampiao', 10895 + 15 * j, 'right', 9.4) for j in range(5)]; people(S, (10930, 'right', [9.6, 13], 16, 6, 'cheer', 'road')); fence(it, 10885, 10985, 'right', 8.2, 'taipa', holes=[(10920, 10930)])
    S['homes'] = {'set': 'santacatarina', 'map': True, 'yards': False, 'seed': 52, 'lit': .85, 'place': H, 'villages': [], 'fields': [{'fromM': a, 'toM': b, 'side': sd, 'offM': [9, far], 'asset': ['fm_vigna']} for a, b, sd, far in VINES]}; S['herdSpots'] = S.get('herdSpots', []) + [{'atM': m, 'side': sd, 'lat': l, 'kind': [k], 'count': n, 'spreadM': 11, 'walk': .2, 'scale': 1.12} for m, sd, l, k, n in ((1880, 'left', 17, 'holstein', 6), (6330, 'right', 18, 'holstein', 7), (7900, 'left', 17, 'zebu', 7), (8480, 'right', 14, 'holstein', 5), (9620, 'right', 15, 'holstein', 6), (10120, 'left', 15, 'zebu', 5))]
    [fence(it, m - 24, m + 24, sd, 7.4, 'ripas') for m, sd in ((1880, 'left'), (6330, 'right'), (7900, 'left'), (8480, 'right'), (9620, 'right'), (10120, 'left'))]
    # ---- the mill on its brook, close by the road: the wheel turns in the last sun; and the grape harvest in the vines
    M = MILL; H.append({'asset': 'sc_pedra', 'atM': M + 9.5, 'side': 'left', 'offM': 15, 'turn': 0}); it('calha', M, 'left', 13, foot=False); it('azenha', M, 'left', 13, foot=False, spin={'rpm': 5, 'axis': 'z', 'up': 2.9}); it('laguinho', M - 3, 'left', 12.2, scale=1.05, foot=False); it('galinhas', M - 9, 'left', 9.5); it('carroca', M + 22, 'left', 11, face='along'); it('lenha', M + 25, 'left', 15); [it('lampiao', M + q, 'left', 8.4) for q in (-14, 16)]; fence(it, M - 26, M + 34, 'left', 7.5, 'taipa', holes=[(M + 5, M + 14)]); people(S, (M + 16, 'left', [8.4, 11], 8, 5, 'cheer', 'road'))
    for m, sd in ((8462, 'left'), (9905, 'left'), (10040, 'right')): it('carroca', m, sd, 8.2, face='along'); people(S, (m + 9, sd, [8, 9.6], 9, 5, 'talk', 'around'), (m - 9, sd, [8, 9.6], 7, 3, 'cheer', 'road'))
    # ---- trees: shade over the town, then groves between the farms, each stretch with a kind of its own
    taken = [(m - 34, m + 36, sd) for m, sd, *_ in FARMS] + GARDENS + [(a, b, sd) for a, b, sd, _ in VINES] + [(7490, 7690, 'left'), (7490, 7690, 'right')] + [(m - 28, m + 28, sd) for m, sd in ((1880, 'left'), (6330, 'right'), (7900, 'left'), (8480, 'right'), (9620, 'right'), (10120, 'left'))] + [(MILL - 40, MILL + 42, 'left'), (600, 2360, 'right'), (CHAPEL - 34, CHAPEL + 40, 'left'), (10860, 11010, 'right'), (4940, 5780, 'left'), (4940, 5780, 'right'), (0, 1240, 'left'), (0, 1240, 'right')]
    for a, b, kinds, every in ((1240, 3000, ['mango0', 'guamo0', 'palma0'], 11), (3000, 4940, ['guamo0', 'yarumo0', 'mango0'], 11), (5780, 7200, ['roble0', 'guamo1', 'mango0', 'guayacan0'], 12), (7200, 8900, ['guamo0', 'guayacan0', 'roble1', 'guamo1', 'mango0'], 12), (8900, 11200, ['roble0', 'guamo1', 'yarumo1', 'encenillo0'], 10)):
        for sd in ('left', 'right'):
            free, m = [], a
            for p, q, _ in sorted(t for t in taken if t[2] == sd and t[1] > a and t[0] < b):
                if p > m: free.append((m, p))
                m = max(m, q)
            if m < b: free.append((m, b))
            S['treeRows'] = S.get('treeRows', []) + [row(p, q, every, 10, sd, kinds, .95, to=24, gap=.25) for p, q in free if q - p > 26]
    S['treeRows'] += [row(28, 560, 44, 6.6, sd, ['guamo0', 'mango0'], .42, gap=.15) for sd in ('left', 'right')] + [row(5010, 5730, 48, 6.6, sd, ['mango0', 'guamo0', 'guayacan0'], .42, gap=.2) for sd in ('left', 'right')] + [row(7500, 7680, 11, 8.4, 'both', ['palma0'], .8, gap=0), row(7505.5, 7680, 11, 8.4, 'both', ['palma1'], .72, gap=0)]
