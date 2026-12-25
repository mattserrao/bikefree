"""Aguas Calientes before sunrise: the railway runs in the street, hostels with lit windows, soup under steam, hot pools over the river; then the gorge, a train at the rider's side until it goes into the mountain; the green steel bridge."""
import random
from . import way


def item(S): items = S.setdefault('roadKit', {'kit': 'models/machupicchu/street.json', 'items': []})['items']; return lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o})


def rock(P, put, a, m, sd, l, rot, s, **o): P.append(put(f'mp_canto{a}_wornrock', round(m, 1), sd, round(l, 1), rot=round(rot), scale=round(s, 2), clearM=0, keep=True, **{'y': -.25, **o} if 'yAbs' not in o else o))


WIDTH = (6.8, 5.6, 7.6, 6.2, 5.2, 8.4, 6.0, 7.0); LINE = 10.6      # (LINE: the railway, metres right of the road)


def apply(S, api):
    it = item(S); BR = api['BR']; P, put = S['place'], api['put']; R = random.Random(9); steam, glow = [], []; S['kits'] = S['kits'] + ['models/machupicchu/line.json']
    haze = lambda m, r, up, h, w, c='#dfe6ea', k=.5: steam.append([round(way.plan(m, r)[0], 1), round(way.ele(m) + up, 1), round(way.plan(m, r)[1], 1), h, w, c, k]); lamp = lambda m, r, up, rad=2.6, c='#ffc070', k=.55: glow.append([round(way.plan(m, r)[0], 1), round(way.ele(m) + up, 1), round(way.plan(m, r)[1], 1), rad, c, k])
    # hostels wall to wall behind the rails, the station among them, a second row above them
    m, k = 12., 0
    while m < 436:
        if 118 <= m < 140: it('estacion', 131, 'right', 18.2, face='road'); m = 144.5; continue
        w = WIDTH[k % 8]
        if m < 118 < m + w: m = 119.; continue
        it(f'casa{k % 8}', m + w / 2, 'right', 15.6, face='road'); lamp(m + w / 2, 14.4, 1.7, 3.0, k=.34); m += w + (.25 if k % 6 else 3.2); k += 1 if k % 5 else 4
    m = 20.
    while m < 420: k = R.randrange(8); it(f'casa{k}', m, 'right', 30 + R.random() * 3, face='road', up=3.2 + R.random() * 2, rot=R.uniform(-4, 4)); m += WIDTH[k] + 1 + 5 * R.random()
    # the river side: lamps, stalls with their backs to the water, the hot pools
    for m in range(24, 440, 26): it('farol', m, 'left', 6.4, face='road'); lamp(m, -5.7, 3.4, 1.7)
    for i, m in enumerate((52, 59, 66, 86, 93, 172, 179, 186, 212, 219, 240, 247, 262)): a = ('caldo', 'frutas', 'mantas', 'caldo')[i % 4]; it(a, m, 'left', 8.6, face='road'); a == 'caldo' and haze(m - .9, -8.4, 1.4, 5, 2.2, k=.55)
    for m in (74, 200, 230): it('mesas', m, 'left', 8.2, rot=20)
    for m in (120.5, 141): it('traviesas', m, 'right', 14.6, face='along')
    it('grua', 158, 'right', 13.9, face='road'); [it('mesas', q, 'right', 14.4, rot=30) for q in (40, 96, 176, 262, 330)]
    for m, l in ((300, 14.2), (311, 15.6), (322, 14.0)): it('poza', m, 'left', l, face='road'); haze(m, -l, .5, 11, 7, '#e4ecec', .62); haze(m + 2, -l - 1, .5, 7, 5, '#ffe2bc', .3)
    for m in (75, 175, 268, 372): it('banderin', m, 'right', 0, face='along', overRoad=True)
    haze(168, 13.5, .4, 9, 5, k=.5); haze(400, -14, -2, 14, 12, k=.35)
    S['cityHaze'] = {'glows': glow, 'beams': [], 'steam': steam}
    # the railway in the street and through the gorge; the train goes into the mountain before the bridge
    S['linesideTrain'] = {'fromM': 4, 'toM': 1562, 'side': 'right', 'lat': LINE, 'inM': 1, 'inLat': LINE, 'outM': 210, 'outLat': 31, 'gaugeM': 1.1, 'setOutM': 66, 'standM': 176, 'leaveM': 1180, 'leadM': 66, 'maxMps': 17, 'cars': [['mp_loco', 9.6], ['mp_tender', 4.9], ['mp_coach', 11.4], ['mp_coach', 11.4], ['mp_coach', 11.4]], 'chimney': [0, 4.35, -3.55], 'rods': ['mp_rods', .24, .54], 'smoke': '#dfe3e6', 'slope': '#34481f', 'bed': '#7a7264', 'sleeper': '#4d3c2e', 'rail': '#c8c2b4'}
    it('boca', 1552, 'right', 30.6, face='along', rot=180)
    # granite the river has carried: beside the rails, along the bank, in the water
    for m, sd, l, a, s in ((470, 'left', 9.6, 0, 1), (522, 'right', 19, 2, 1), (585, 'left', 9.4, 1, 1.2), (640, 'right', 18, 0, 1.2), (705, 'left', 10, 2, .8), (790, 'right', 18.4, 2, 1.1), (850, 'left', 9.6, 0, .9), (905, 'right', 17.8, 0, 1.3), (985, 'left', 11, 2, 1), (1050, 'left', 9.8, 1, 1.1), (1075, 'right', 18.5, 0, 1.2), (1150, 'left', 10.5, 0, 1.2), (1210, 'right', 18.6, 2, 1.2), (1275, 'left', 10.2, 2, .9), (1360, 'right', 19, 0, 1.3), (1430, 'left', 11, 0, 1.1), (1500, 'left', 13, 2, 1.2), (1610, 'right', 11.5, 0, 1.1), (1660, 'left', 11, 1, 1.3), (1822, 'left', 9.5, 0, 1), (1880, 'right', 9.4, 1, 1.2)):
        rock(P, put, a, m, sd, l, R.uniform(0, 360), s)
    from .ground import river; _, own = river(way.X[:1], way.Z[:1])
    for m in range(470, 1660, 34):
        l = float(own[m]); 16 < l < 60 and rock(P, put, R.randrange(4), m + R.uniform(-9, 9), 'left', l + R.uniform(-9, 9), R.uniform(0, 360), R.uniform(.9, 1.6), yAbs=round(way.ele(m) - 5.9, 1))
    for m in (560, 960, 1330): it('traviesas', m, 'right', 14.9, face='along')
    # the bridge: the slab alone, the trusses a model of their own
    P[:] = [q for q in P if q['asset'] not in ('an_puente', 'an_puesto') and not (q['asset'] == 'an_bus' and q.get('atM', 0) < 400)]; S['bridges'] = [{**S['bridges'][0], 'style': 'quay'}]
    a, b = S['bridges'][0]['fromM'], S['bridges'][0]['toM']; P.append(put('mp_truss', (a + b) / 2, 'right', 0, facing='along', rot=0, overRoad=True, keep=True, clearM=0, yAbs=round(way.ele((a + b) / 2) + .02, 2)))
    S['placeReachM'] = {**S.get('placeReachM', {}), 'mp_truss': 1600}
    S['andenes'].update(fromM=0, toM=10, zones=[]); S['paving'] = [{'fromM': 0, 'toM': 440, 'reachM': 16, 'color': '#8f897c', 'pattern': 'slab', 'town': False}]; S['poles'] = {**S['poles'], 'toM': 10}
    S['places']['none'] += [[*way.at(m, 30), 34] for m in range(0, 470, 30)] + [[*way.at(m, 8), 40] for m in range(470, 2000, 40)]
