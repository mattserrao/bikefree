"""Who is about: walkers by lamplight, crowds at the gates and the finish, boats, petals. plan.py's metres."""
import math, random
import numpy as np
from . import city, land, plan, way as way_
from .plan import END, at, find, height, off, river, way
from .plan import GATES, MARKET0, HALL, LANE, BENDP, GION, SHIRA, HEIAN, TORII, PATH, NIGHT, BANK, KAMO, PALACE, WEAVE, TEA, KIN0, KINB, KIN1, CEDAR, STONE, NINNA, CHERRY, POND, FARMS, BAMBOO, QUAY, TOGE, FARB, LAST, FIN
SPRING = {'hairs': [0, 0, 1, 1, 2], 'jackets': .06, 'sleeves': .95, 'skirts': .55, 'caps': 0, 'packs': 0, 'shirts': ['#27407a', '#e8e2d4', '#b8344a', '#2f7a78', '#e79ab0', '#4a3a78', '#d98a2e', '#5a86b8', '#c84a3a', '#f0c8d0', '#1f5a5f', '#7a9a6a'], 'skirtCols': ['#27407a', '#b8344a', '#2f7a78', '#e79ab0', '#4a3a78', '#e8e2d4', '#5a86b8'], 'pants': ['#27407a', '#2c3446', '#3c3f45', '#5a4a3a']}


def apply(S, api):
    m, E, FIN_ = api['m'], api['END'], api['FIN']; T = S['street']; R = random.Random(88); LL = api['ll']; M = T['movers']; xz = way_.scene_xz; TOP = city.TOP
    Z = lambda a, b, n, **o: {'fromM': m(a), 'toM': min(E, m(b)), 'per100': n, **o}; W = lambda a, b: [a, b]
    S['streetPeople'] = {'seed': 1200, 'smooth': True, 'kerbM': .4, 'look': SPRING, 'hereLook': SPRING, 'zones': [Z(MARKET0[0] + 6, 1240, 15, walk=W(.6, 1.5)), Z(1240, HALL[0] - 50, 6, walk=W(.6, 1.8)), Z(HALL[0] - 40, HALL[1] + 50, 7, walk=W(.6, 2.0)), Z(HALL[1] + 60, LANE[0] - 24, 7, walk=W(.6, 1.8)), Z(LANE[0], LANE[1] + 10, 11, walk=W(.4, .9)), Z(BENDP + 40, GION[1] - 4, 16, walk=W(.5, 1.4)), Z(SHIRA[0], SHIRA[1], 13, side='right', walk=W(.5, 1.4)), Z(SHIRA[0], SHIRA[1] - 20, 6, side='left', walk=W(.5, 1.2)),
        Z(SHIRA[1] + 60, HEIAN[0], 6, walk=W(.6, 1.8)), Z(HEIAN[0], HEIAN[1] - 10, 13, walk=W(.8, 3.4)), Z(PATH[0] + 60, PATH[1], 10, side='left', walk=W(.5, 1.5)), Z(PATH[0] + 60, PATH[1], 5, side='right', walk=W(.4, 1.1)), Z(PATH[1] + 130, NIGHT[0], 9, walk=W(.6, 1.8)), Z(NIGHT[0], NIGHT[1], 40, walk=W(.5, 2.3)), Z(NIGHT[1] + 30, BANK[1], 12, side='left', walk=W(.5, 1.5)), Z(NIGHT[1] + 30, BANK[1], 6, side='right', walk=W(.6, 2.0)), Z(KAMO + 60, PALACE[1], 7, side='left', walk=W(.6, 2.4)), Z(PALACE[0], PALACE[1], 5, side='right', walk=W(.6, 2.8)), Z(WEAVE[0], WEAVE[1] + 20, 12, walk=W(.5, 1.3)), Z(TEA[1] - 10, KINB - 24, 8, walk=W(.5, 1.5)), Z(KINB - 10, KIN1 + 40, 11, side='right', walk=W(.6, 1.9)),
        Z(KIN1 + 60, NINNA - 60, 8, walk=W(.35, .8)), Z(HEIAN[1] + 40, PATH[0] + 30, 14, walk=W(.6, 1.6)), Z(NINNA - 80, CHERRY[0] + 30, 8, side='right', walk=W(.8, 2.8)), Z(POND[0] - 50, POND[1] + 50, 9, side='left', walk=W(.5, 1.3)), Z(BAMBOO[0] + 6, BAMBOO[1] - 4, 4, walk=W(.35, .8)), Z(BAMBOO[1] + 20, QUAY[0] - 60, 9, walk=W(.5, 1.2)), Z(QUAY[0] - 30, QUAY[1] - 6, 14, side='left', walk=W(.6, 1.7)), Z(QUAY[0], QUAY[1] - 6, 8, side='right', walk=W(.6, 1.8)), Z(FARB[0], FARB[1], 6, side='right', walk=W(.6, 1.6))]}
    H = S['streetPeople']['here'] = []
    def here(p, y, yaw, clip): x, z = xz(*p); H.append({'x': round(x, 2), 'z': round(z, 2), 'y': round(float(y), 2), 'yaw': round(float(yaw), 2), 'clip': clip})
    face = lambda p, q: math.atan2(q[0] - p[0], -(q[1] - p[1]))      # (towards q, in the scene's axes)
    def group(m0, d, n, r, look, y=None):
        for i in range(n): a, q = R.uniform(0, 6.28), r * math.sqrt(R.random()); p = np.array(off(m0, d)) + q * np.array((math.cos(a), math.sin(a))); here(p, TOP(m0) - .02 if y is None else y, face(p, look) + R.uniform(-.4, .4), R.choice(('look', 'photo', 'idle', 'chat', 'phone')))
    for q in city.ITEMS:      # who stands at the stalls, who sits at tea
        if q['asset'].startswith('st_stall') or q['asset'] == 'st_kasa':
            a = math.radians(-q['yaw']); f = np.array((-math.sin(math.radians(q['yaw'])), math.cos(math.radians(q['yaw'])))); f = np.array((-math.sin(math.radians(q['yaw'])), math.cos(math.radians(q['yaw'])))); s = np.array((f[1], -f[0]))
            for k in range(R.choice((1, 2, 2, 3)) if 'stall' in q['asset'] else 2): p = np.array(q['p']) + f * (1.75 + .35 * R.random()) + s * ((k - 1) * .8 + R.uniform(-.1, .1)); city.ROAD.distance(__import__('shapely').Point(*p)) > 3.9 and here(p, q['y'] - .02 if 'stall' in q['asset'] else max(q['y'] - .02, city.ground(*p) + .02, TOP(find(*p)) - .02 if city.ROAD.distance(__import__('shapely').Point(*p)) < 5.6 else -99), face(p, q['p']) + R.uniform(-.4, .4), R.choice(('look', 'idle', 'chat', 'phone')))
            if 'stall' in q['asset']: here(np.array(q['p']) - f * .1, q['y'], face(q['p'], np.array(q['p']) + f), 'idle')
    hm = (HALL[0] + HALL[1]) / 2; [group(hm + e, d, n, 3.5, off(hm, 42)) for e, d, n in ((-20, 14, 5), (4, 18, 6), (26, 13, 5), (46, 17, 4), (-44, 16, 4))]
    group(BENDP + 14, -4.9, 3, .8, city.PAGODA); group(TORII - 26, 12, 6, 3, at(TORII)); group(TORII + 30, -12, 6, 3, at(TORII)); [group(HEIAN[1] - 30, d, 6, 4, city.SHRINE) for d in (-14, 14)]; q = city.SHRINE - city.AV * 26; [here(q + np.array((R.uniform(-22, 22), R.uniform(-8, 8))), height(HEIAN[1]) + .2, R.uniform(-3, 3), R.choice(('photo', 'look', 'chat', 'idle'))) for _ in range(20)]
    [group(KINB + e, 5.5, 3, .7, land.PAV) for e in (6, 16, 30, 48, 70, 96, 130)]; group(NINNA - 6, 13, 7, 4, off(NINNA, 27)); group(NINNA + 12, 11, 5, 3, off(NINNA, 27)); group(STONE - 10, 24.4, 5, 1, off(STONE, 14), TOP(STONE) + 1.1); group(STONE + 9, 24.4, 5, 1, off(STONE, 14), TOP(STONE) + 1.1)
    [group(m0, -8.2, 4, 1.7, land.FIRES[0], city.ground(*off(m0, -8.2)) + .02) for m0 in range(int(LAST[0]) + 40, int(FIN) - 8, 17)]
    # (nobody straight past the road's end: the street's people are pushed off the road there, all to its two corners)
    e, u = api['court']; [here(np.array(e) + u * (16.2 - 7 * R.random() ** 2) + np.array((u[1], -u[0])) * (R.uniform(-17, -7.8) if R.random() < .62 else R.uniform(7.8, 14)), height(END) + .2, face((0, 0), (.5, 1)) + R.uniform(-.5, .5), R.choice(('look', 'photo', 'chat', 'cheer'))) for _ in range(64)]
    for m0, d, n in ((8720, 6.4, 3), (8796, -7.6, 5), (9010, -6.6, 4), (9216, -7, 5), (11650, -7, 4), (11780, 6.6, 3), (11905, -7, 5), (12030, -8, 6), (12700, 7.4, 4), (12783, -8.4, 4), (12990, -7, 5), (13094, -8, 4), (13240, 8, 4), (13376, -8, 4), (13535, 8, 4), (13640, -7, 4)): group(m0, d, n, 1.5, off(m0, d * 3), city.ground(*off(m0, d)) + .02)      # out by the fields to see the moon
    # ---- the race's crowd: at the start, under the great torii, at the pavilion's bend, on the quay, along the last straight on the hill's side
    race, JP, HANA = api['H']['race'], api['H']['JP'], api['H']['HANA']; C = [(2, 84, 1.0, 2, .92, 'Fushimi Inari'), (TORII - 44, TORII + 44, .7, 2, .88, 'Heian-jingū'), (QUAY[1] - 82, QUAY[1] - 22, .8, 2, .92, 'Arashiyama')]
    Q = S['raceDay'] = race(FIN_, E, [(m(a), min(E, m(b)), p, r, c, n) for a, b, p, r, c, n in C], ['京都 ♥', '古都', 'ARASHIYAMA', '桜', '月'], 82, [JP] * 3 + [HANA, HANA], heli=False)
    more = race(FIN_, E, [(m(LAST[0] + 40), m(END - 26), 1.0, 3, .97, 'Togetsukyō')], [], 82, [JP] * 3 + [HANA, HANA], heli=False)['crowd'][0]; Q['crowd'].append({**more, 'sides': 'right'})
    Q.update(barriers=[{'fromM': 0, 'toM': m(86)}, {'fromM': m(TORII - 46), 'toM': m(TORII + 46)}, {'fromM': m(QUAY[1] - 84), 'toM': m(QUAY[1] - 20)}, {'fromM': m(LAST[0] + 36), 'toM': E, 'sides': 'right'}], ownArch=True, flammeRouge=False, kmToGo=[10, 5, 3], look=SPRING, fanShirts=['#b3262e', '#f4f5f0', '#1f3558', '#e9a3b8'], paint=[], spray=False)
    # ---- boats: pleasure boats under their lanterns, the cormorant masters with their fires
    lane = lambda pts: [LL(p) for p in pts]; W0 = plan.W_OI - .1
    def boat(kind, u0, u1, v, speed, offs, **o): p = [river(x, v + 3 * math.sin(x / 40)) for x in np.linspace(u0, u1, 24)]; M.append({'kind': 'line', 'cars': [kind], 'path': lane(p), 'y': W0, 'speed': speed, 'offsetM': offs, 'restM': 14, **o})
    for i in range(7): v = -36 - 17 * (i % 5); boat('bo_yakata', *((-470, 330) if i % 2 else (330, -470)), v, .8 + .12 * (i % 3), 118 * i)
    for i in range(4): boat('bo_ukai', *((-430, -30) if i % 2 else (-20, -440)), -58 - 22 * i, .7, 100 * i, scale=1.25)
    p, y = api['wheel']; M.append({'kind': 'spin', 'asset': 'fa_rota', 'at': LL(p), 'y': round(float(y), 2), 'yaw': round(plan.head(12986), 1), 'rpm': 5, 'scale': 1.35})
    # ---- petals: a gust under the great torii, loose ones along the canal and over the last straight
    S['petals'] = {'zones': [{'fromM': m(a), 'toM': min(E, m(b)), 'k': k} for a, b, k in ((20, 90, .5), (HEIAN[0], HEIAN[1], .8), (land.PATH0, PATH[1] + 30, .9), (CHERRY[0], CHERRY[1], .8), (POND[0] - 40, POND[1] + 30, .5), (LAST[0], END, 1))], 'light': .9, 'storm': {'fromM': m(HEIAN[0] + 30), 'toM': m(HEIAN[1] - 20), 'count': 6200, 'wind': 5.5, 'from': 'left', 'colors': ['#ffd9e4', '#fff0f4', '#f7bccd'], 'size': 1.15, 'base': .42, 'calm': .3, 'nearM': 2.6}}
    S['fieldFireflies'] = {'seed': 3, 'size': .2, 'color': '#d2ff72', 'zones': [{'fromM': m(a), 'toM': m(b), 'side': s, 'lat': l, 'per100': n, 'upM': [.4, 2.8]} for a, b, l, n in ((12720, 13700, [7, 44], 150), (11620, 12110, [6.5, 15], 80)) for s in (('left', 'right') if a > 12500 else ('left',))]}      # over the flooded fields and at the pond
    S['life'] = {'kit': 'wildlife', 'name': 'Kyoto, Japan', 'ravens': 6, 'eagles': 0, 'moments': []}
    town = api['H']['town']; S['boards'] = []
