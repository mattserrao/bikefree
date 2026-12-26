"""Km 11.2 to 16.3: the valley closes, in three parts of its own: the river beside the wheels, bamboo and a gate of dripping rock, the waterfall and the last inn."""
import random
from . import plan as P, way as W
from .base import adder, fence, level, people, row, sg
BAMBOO = (12990, 13440)


def apply(S, api):
    it = adder(S); R = random.Random(77); q = P.river()
    S['streams'] = [{'name': 'Rio do Rastro', 'path': [W.ll7(a, b) for a, b, _ in q[::2]], 'widthM': 10, 'minRoadM': 0, 'roadKeepM': 13, 'belowRoadM': 1, 'bedM': .5, 'color': '#4a7468', 'bank': '#77756a', 'beck': .22, 'wild': .3, 'riffle': .35, 'foam': .3}]
    for k in range(120):      # boulders in and beside the water
        m = R.uniform(11300, 12880); lat = float(__import__('numpy').interp(m, *zip(*P.RIVER))) + R.choice((-1, 1)) * R.uniform(2.2, 7.5); i = R.choice((0, 0, 1, 1, 2)); lat > 11 and it(f'pedra{i}', m, 'right', lat, rot=R.randrange(360), scale=round(R.uniform(.8, 1.35), 2), up=-.35, foot=False)
    # ---- bamboo over the road, thicker and thicker until it meets
    m, k = BAMBOO[0], 0
    while m < BAMBOO[1]: sd = 'left' if k % 2 else 'right'; it(f'bambu{k % 3}', m, sd, R.uniform(6.8, 7.9), rot=R.uniform(-14, 14), scale=round(R.uniform(.95, 1.2), 2), foot=False); m += R.uniform(3.6, 5.2); k += 1
    # ---- the gate, and rock at the road past it
    ROCK = P.ROCK      # (living rock on the hill's side: wall.py lays it, ground.py raises the land behind it)
    put = api['put']; S['kits'].append('models/rastro/rock.json'); rock = lambda k, m, sd, lat, **o: S['place'].append(put(f'rr_rocha{k}_vrachosbeds', m, sd, lat, clearM=0, unlessBuilt=0, overRoad=True, **o))
    rock('a', P.GATE, 'left', 15.6); rock('b', P.GATE - 3, 'right', 16.6); rock('d', P.GATE - 38, 'right', 13.5, rot=-14); rock('d', P.GATE + 36, 'left', 14.5, rot=10, scale=1.1); rock('e', P.GATE + 30, 'right', 11.5, rot=30)
    # ---- the fall in its bowl
    rock('c', P.FALL - 25, 'left', 45, rot=-34); rock('c', P.FALL + 22, 'left', 38, rot=30, scale=1.06)
    e = W.ele(P.FALL) - .7; foot = W.at(P.FALL, -P.FALL_R); S['stepFalls'] = [{'name': 'Cascata do Rastro', 'at': foot, 'bearing': round((W.head(P.FALL) + 90) % 360, 1), 'line': [[-70, e + 47, 2.4, 11, 11, 0], [-34, e + 41.5, 3.2, 12, 12, 2], [-9, e + 40, 5.2, 13, 13, 2], [-7.6, e + 21.5, 6.8, 13, 13, 2], [-2.5, e + 20.4, 6.4, 13, 13, 2], [-1.2, e + .3, 8.2, 13, 13, 2], [8, e - .1, 8.6, 11, 11, 0]], 'tuck': True, 'bedM': 2.4, 'jointM': 5, 'deepM': 1.5, 'color': '#1c211b', 'color2': '#3a4234', 'pool': '#24443c', 'foam': .8, 'flood': .4, 'seed': 9, 'spray': [{'along': 1, 'y': round(e + 1, 1), 'across': 0, 'n': 30, 'wide': 13, 'size': 5, 'rise': 11, 'thick': .16, 'drift': [9, 0], 'rate': .08}, {'along': -9, 'y': round(e + 22, 1), 'across': 0, 'n': 16, 'wide': 9, 'size': 4, 'rise': 7, 'thick': .12, 'drift': [7, 0], 'rate': .08}]}]
    for m, sd, l, k in ((11290, 'left', 12, 'e'), (12200, 'left', 13.5, 'd'), (12640, 'left', 12, 'e'), (14720, 'left', 14, 'd'), (15310, 'left', 13.5, 'd'), (15700, 'left', 12, 'e')): rock(k, m, sd, l, rot=(m % 7) * 9 - 27)
    S['placeReachM'] = {**S.get('placeReachM', {}), **{f'rr_rocha{k}_vrachosbeds': r for k, r in zip('abcde', (1600, 1600, 1400, 800, 500))}}
    m = P.FALL; it('laguinho', m, 'left', P.FALL_R - 8.5, scale=1.55, up=-.05, foot=False); [it(f'pedra{(i * 2) % 3}', m + d, 'left', l, rot=i * 60, scale=1 + .1 * (i % 4), up=-.3, foot=False) for i, (d, l) in enumerate(((-16, 24), (15, 25), (-12, 33), (13, 33), (-19, 17), (18, 16), (-22, 29), (21, 30), (-9, 17.5), (10, 17)))]
    fence(it, m - 24, m + 24, 'left', 7.6, 'taipa'); it('lampiao', m - 14, 'left', 8.6); it('lampiao', m + 14, 'left', 8.6); people(S, (m - 8, 'left', [8.6, 11], 9, 5, 'cheer', 'road'), (m + 10, 'left', [8.8, 13], 7, 4, 'talk', 'away'))
    S['waterMist'] = {'spots': [[*W.at(m, -(P.FALL_R - 6)), 26, 9, .5]], 'color': '#cfd8d8'}
    S['fireflies'] = {'zones': [{'fromM': 13980, 'toM': 14880, 'perM': 1.0, 'rise': 3, 'swarm': .3}, {'fromM': 15010, 'toM': 16240, 'perM': 3.2, 'rise': 6, 'swarm': .6}], 'colors': ['#e4ff72', '#ffe07a'], 'sizeM': .1}
    # ---- the last inn under its lamps
    H = S['homes']['place']; H += [{'asset': 'sc_cafe', 'atM': P.INN, 'side': 'right', 'offM': 17, 'turn': 0}, {'asset': 'sc_pedra', 'atM': P.INN - 32, 'side': 'right', 'offM': 18, 'turn': 6}, {'asset': 'sc_galpao', 'atM': P.INN + 30, 'side': 'right', 'offM': 21, 'turn': -8}]
    [it('mesas', P.INN - 8 + 8 * j, 'right', 11.4) for j in range(3)]; [it('lampiao', P.INN - 40 + 13 * j, 'right', 8.2) for j in range(7)]; it('lenha', P.INN + 18, 'right', 13); it('carroca', P.INN - 20, 'right', 11.5, rot=14); fence(it, P.INN - 46, P.INN + 46, 'right', 7.4, 'taipa', holes=[(P.INN - 12, P.INN + 13)]); people(S, (P.INN + 1, 'right', [8.4, 10.6], 14, 7, 'cheer', 'road'))
    # two farms on the way, the last with cattle
    for m, sd, h in ((13100, 'left', 'sc_pedra'), (11330, 'left', 'sc_colono')):
        if level(m, sd, 21, 6, 4): H.append({'asset': h, 'atM': m, 'side': sd, 'offM': 17, 'turn': 0}); it('lampiao', m + 5, sd, 9); fence(it, m - 16, m + 16, sd, 7.8, 'taipa', holes=[(m - 2, m + 2)])
    # ---- what grows at the road, one kind leading in each part
    cut = lambda m, sd: any(sd == W.uphill(m, 13) and a - 6 < m < b + 6 for a, b in ROCK) or P.FALL - 110 < m < P.FALL + 34 and sd == 'left' or abs(m - P.INN) < 54 and sd == 'right' or BAMBOO[0] - 10 < m < BAMBOO[1] + 10
    # (the slope over the road: a thicket of young trees and tree ferns under the high ones, no lawn)
    m = 11230.
    while m < 16290:
        sd = W.uphill(m, 20)
        if not (P.FALL - 125 < m < P.FALL + 46 and sd == 'left' or abs(m - P.GATE) < 40): [S['treeRows'].append(row(round(m, 1), round(m + .5, 1), 5, round(l + R.uniform(-2, 2), 1), sd, [R.choice(('encenillo0', 'encenillo1', 'sarro0', 'encenillo0'))], round(R.uniform(.55, 1.0), 2), gap=0)) for l in (15, 22, 30) if R.random() < .8]
        m += R.uniform(5, 9)
    for a, b, kinds, plants, every in ((11220, 12980, ['guamo0', 'sarro0', 'platano0', 'roble0'], ('heliconia', 'samambaia'), 9.5), (13450, 14880, ['sarro0', 'sarro1', 'sarro0', 'roble0'], ('samambaia', 'samambaia'), 8), (14880, 16300, ['guamo1', 'roble0', 'yarumo0', 'guamo1', 'sarro0', 'roble1', 'guayacan0'], ('heliconia', 'samambaia'), 10)):
        for sd in ('left', 'right'):
            m = a + R.uniform(0, 6)
            while m < b:
                wet = sd == 'right' and P.RIVER[0][0] + 60 < m < P.RIVER[-1][0] - 40
                if not cut(m, sd) and (not wet or R.random() < .28): S['treeRows'].append(row(round(m, 1), round(m + .5, 1), 5, round(R.uniform(8.6, 12.5), 1), sd, [R.choice(kinds)], round(R.uniform(.8, 1.15), 2), gap=0))
                m += R.uniform(.75, 1.3) * every
            m = a
            while m < b:
                if not cut(m, sd): [it(f'{plants[j % 2]}{(j + int(m)) % (3 if plants[j % 2] == "heliconia" else 2)}', m + j * 1.4, sd, R.uniform(6.7, 7.8), rot=R.randrange(360), scale=round(R.uniform(.9, 1.3), 2), up=-.12, foot=False) for j in range(R.choice((2, 3, 4)))]
                m += R.uniform(13, 27)
