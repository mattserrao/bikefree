"""What stands beside the road from Urubamba to the narrows: the market square, adobe farms among their fields, the salt workers, a weaver, foot ploughs, a bridge of ropes, maize drying, llamas; what the map had there and did not fit goes."""
import math, random
import numpy as np
from . import land, layout, way
CLOTHES = {'shirts': ['#a8323a', '#b8456e', '#c98a34', '#2f7a72', '#35568e', '#6a3f74', '#e6dcc8', '#7a3a2c', '#4f6b3f'], 'skirtCols': ['#8a2430', '#2b3f78', '#1f4a48', '#5a2348', '#2a2624', '#a8323a'], 'skirts': .46, 'longHair': .7, 'skin': ['#a06c4c', '#bd8a69', '#83543a', '#a87a58'], 'hairs': [0, 0, 0, 1], 'pants': ['#3a3532', '#4a4038', '#2c3440', '#5a4a3a'], 'caps': .06, 'beanies': .30, 'jackets': .22, 'hoodies': .04, 'sleeves': 1, 'shorts': 0, 'packs': .10}
EARTHS = [{'wall': w, 'trim': t, 'frame': '#5a4030', 'accent': a} for w, t, a in (('#a4866a', '#4d3524', '#b3967a'), ('#947459', '#5a4030', '#a88a6c'), ('#b3967a', '#4d3524', '#c4ab8c'), ('#dccfb8', '#5a4030', '#a4866a'))]
MARKET = (292, 448)      # (the houses on the right stand back here round a square)


def item(S): items = S.setdefault('roadKit', {'kit': 'models/vallesagrado/street.json', 'items': [], 'lie': {'tapia': 6, 'muro': 6, 'huerta': 8, 'huertab': 8, 'manteles': 6}, 'shadow': {'none': ['manteles', 'acequia']}})['items']; return lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), 'face': 'road', **o})
SD = {1: 'right', -1: 'left'}


def market(S, it, R):
    a, b = MARKET; kinds = ('papas', 'choclos', 'mantas', 'flores', 'papas', 'ollas', 'choclos', 'mantas'); k = 0
    for row, (lat, turn) in enumerate(((8.4, 180), (15.6, 0), (19.2, 180), (26.6, 0))):      # rows back to back, a lane to walk in between
        m = a + 6 + 1.6 * (row % 2)
        while m < b - 5:
            if abs(m - 340) > 2.6 and abs(m - 402) > 2.6: it(kinds[k % 8], m, 'right', lat, rot=0 if turn == 0 else 180, face='road'); k += 1 + (row == 2)
            m += 4.9 if kinds[(k - 1) % 8] != 'mantas' else 6.1
    for m, l in ((299, 12.2), (322, 11.8), (341, 21), (356, 12.4), (378, 23), (401, 12), (425, 12.4), (440, 22.6)): it('comadres', m, 'right', l, rot=R.randrange(360))
    for m, l, r, q in ((312, 7.0, 90, 'llama'), (366, 23.4, 200, 'llamab'), (436, 7.0, 80, 'llamac')): it(q, m, 'right', l, rot=r)
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': m, 'side': 'right', 'lat': [l - 1.2, l + 1.4], 'alongM': 16, 'count': n, 'pose': 'mixed', 'face': 'around', 'look': CLOTHES} for m, l, n in ((310, 12.2, 15), (350, 12.2, 17), (392, 12.2, 17), (430, 12.2, 14), (330, 22.8, 12), (386, 22.8, 12))]


def farm(it, R, m, s, lat, kind):
    """a house at right angles to the road or along it, a mud wall round its yard with a gap for the gate, a store, maize drying, a llama"""
    sd = SD[s]; it(('casa1', 'casa2')[kind % 2], m, sd, lat - 4.4, rot=0); it('casa3', m + 13.5, sd, lat - 2.0, rot=-90 * s if kind % 3 else 0)
    for q in (-13, -7, 7.6): it('tapia', m + q, sd, 7.4 + (.2 if q > 0 else 0))
    for l in (10.6, 16.6): it('tapia', m - 16.2, sd, l, rot=90)
    it('manteles', m - 9, sd, 10.6); it(('llama', 'llamab', 'llamac')[kind % 3], m + 3.4, sd, 10.4, rot=R.randrange(360)); kind % 2 and it('gavilla', m + 9.4, sd, 10.8)


def bridge(it):      # from bank to bank of the Urubamba, where the camera turns to the river
    from .ground import course
    Q, L, _ = course(); x, z = way.plan(10835, -46); i = int(np.argmin(np.hypot(Q[:, 0] - x, Q[:, 1] - z))); d = Q[i + 6] - Q[i - 6]; la, lo = way.latlon(*Q[i]); it('puente', 10835, 'left', 46, ll=[la, lo], yaw=round(math.degrees(math.atan2(d[0], d[1])) + 0, 1), y=round(float(L[i]) + 2.3, 2), scale=1.18, foot=False)


def apply(S, api):
    it = item(S); R = random.Random(17); P = S['place']; END, FIN = api['END'], api['FIN']; gone = ('an_puesto', 'an_adobes', 'an_chicha', 'an_minibus', 'as_auto', 'an_llamas', 'an_alpacas', 'an_mototaxi'); P[:] = [q for q in P if q['asset'] not in gone]
    market(S, it, R)
    for i, (m, s, lat, r) in enumerate(layout.FARMS): farm(it, R, m, s, lat, i)
    F = layout.FINDS; on = lambda n: (F[n][0], SD[F[n][1]], F[n][2]); it('yunta', *on('yunta'), rot=0, scale=1.3); it('tejedora', *on('tejedora'), scale=1.3); it('salineros', *on('salineros'), scale=1.35); it('choclero', *on('choclo')); it('manteles', *on('secadero')); it('manteles', *on('secadero2'))
    for n in ('adobera', 'adobera2'): m, sd, l = on(n); it('adobera', m, sd, l)
    for n in ('gavillas', 'gavillas2', 'gavillas3', 'gavillas4', 'gavillas5'): m, sd, l = on(n); [it('gavilla', m + (i % 5 - 2) * 2.3, sd, l - 2 + (i // 5) * 2.6 + .4 * (i % 2), scale=round(R.uniform(1, 1.3), 2)) for i in range(15)]
    for m, sd, l, k in ((1900, 'right', 10, 3), (3080, 'left', 11, 4), (6640, 'right', 10.5, 5), (8060, 'right', 10, 4), (12040, 'right', 9.5, 5), (14560, 'right', 9.5, 4), (10060, 'right', 10.5, 4), (13420, 'right', 9.5, 3), (16420, 'right', 10.5, 5), (17020, 'left', 9.5, 3)):
        for i in range(k): it(('llama', 'llamab', 'llamac')[(i + m) % 3], m + 2.6 * i + R.uniform(-.8, .8), sd, l + R.uniform(-1.4, 2.6), rot=R.randrange(360))
    bridge(it)
    # the map's houses where a farm or a find stands, on the river's bank and by the market go
    N = S['places']['none']; N += [[*way.at(m, s * lat), r + 6] for m, s, lat, r in layout.clear()] + [[*way.at(m, 24), 26] for m in range(MARKET[0] + 6, MARKET[1], 24)] + [[*way.at(m, -40), 38] for a, b in ((10480, 11950), (12450, 13900), (15330, 15660), (16880, 17320)) for m in range(a, b, 50)]
    Q = S['oldTown']['stretches'][0]; Q['gaps'] = Q.get('gaps', []) + [[MARKET[0], MARKET[1], 'right']]
    S['paving'] = [{**q, 'toM': MARKET[0] - 4} if q['fromM'] == 16 else q for q in S['paving']] + [{'fromM': MARKET[0] - 4, 'toM': MARKET[1] + 4, 'reachM': 32, 'color': '#a8957c', 'pattern': 'slab'}, {'fromM': MARKET[1] + 4, 'toM': 820, 'reachM': 14, 'color': '#a09584', 'pattern': 'slab'}]
    S['homes'] = {'set': 'sacredvalley', 'map': True, 'seed': 1269, 'leave': ['sg_blanca', 'sg_casona'], 'walls': ['#a4866a', '#947459', '#c9ad8a', '#b3967a', '#bfa283'], 'trims': [['#5a4030', '#9a5f45'], ['#2f5474', '#a5694a'], ['#4a3424', '#8f573f']], 'yardWalls': .5, 'earth': 'lime', 'dropM': 130}; S['places']['lanes'] = False; S['oldTown']['earth'] = True
    for q in S['buildingKit']['styles']: q.update(shutters=0, balconies=.1, blockBalconies=0, walls={'rough': .92, 'rubble': .08}, schemes=EARTHS, archetypes={**q.get('archetypes', {}), 'block': 0, 'chalet': 0, 'mazot': 0, 'farmhouse': 0}, maxFloors=2)
    S['andenes']['zones'] = [[0, 10], [826, 900], [8750, 8784], [9266, 9400]]; S['raceDay'].update(look=CLOTHES, tops=CLOTHES['shirts'], ownLook=True, trousers=True, hats=.55)
    S['streams'] = [q for q in S['streams'] if 'Patacancha' not in q['name']]      # (the brook lay under the finish square: an open pit beside the crowd)
    for q in S['streams']: q['widthM'] > 20 and q.update(widthM=36, color='#4f9088', belowRoadM=5, riffle=.25, foam=.12, bank=False, bedM=1.2)
    V = S['vegetation']; S['viewLanes'] = S.get('viewLanes', []) + [{'fromM': a, 'toM': b, 'widthM': 40} for a, b in ((10560, 11800), (12560, 13800), (15360, 15640), (16920, 17300))] + [{'lat': la, 'lon': lo, 'widthM': r} for (la, lo), r in [(way.at(m, s * lat), r + 3) for m, s, lat, r in layout.clear()] + [(way.at(m, d), 42) for m in range(5540, 5960, 60) for d in (40, 110, 180, 240)] + [(way.at(m, d), 26) for n in ('maizal', 'pachar') for m in range(int(land.FLIGHTS[n][0]), int(land.FLIGHTS[n][1]), 40) for d in (22, 52)]]
    S['poles']['gaps'] = S['poles'].get('gaps', []) + [[4950, 6000], [10560, 11900], [13000, 14300], [15300, 15700], [16880, 17900]]
