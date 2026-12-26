"""The open land: how the mountains are cut, what is taken off the old scene, the river and what grows beside it, rock along the hill's side, fields and herds."""
import math
import numpy as np
from . import plan as P, way as W
sg = lambda s: -1 if s == 'left' else 1
TONES = (('#a4694e', '#b98568'), ('#9c6048', '#b27a5e'), ('#a66f54', '#bb8a6c'))


def apply(S, api):
    R, row = api['R'], api['row']; items = S['roadKit']['items']; it = lambda a, m, s, lat, **o: items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})
    S['relief'] = {'amount': 0, 'drama': .3, 'sharpen': .7, 'gullyM': 400, 'depth': .2, 'clearM': [45, 260]}      # (the real ridges and valleys, no ribs drawn on them: those were the lines on every hillside)
    S['kits'] = ['models/dades/place.json']; S['place'][:] = [p for p in S['place'] if p['asset'] == 'ma_borne' and p['atM'] < 25900]      # (every other model of the old kit has a new one in its stead)
    S['places'].update(none=[[31.4516, -5.9697, 60000]], lanes=False); S['keepClear'] = True      # (the few white boxes the map had stood in the river and on the shelves: python3 tools/drop_houses.py dades)
    S.pop('poles', None); S['paving'] = [{**q, 'color': '#b98e6c'} for q in S['paving'] if q['fromM'] < 200 or q['fromM'] > 29000]; S['viewLanes'] = [{'fromM': 16400, 'toM': 18300, 'widthM': 70}, {'fromM': 25900, 'toM': api['END'], 'widthM': 60}]
    # ---- the Dadès: jade-green water over pale stones, between bars of gravel
    S['streams'] = [{'name': n, 'path': [W.ll7(q[0], q[1]) for q in r[::-1][::2]], 'widthM': w, 'minRoadM': 0, 'roadKeepM': 13, 'belowRoadM': 1, 'bedM': .5, 'color': '#3f7f78', 'bank': '#b98f6e', **o} for n, r, w, o in zip(('Dadès, lower', 'Dadès, middle', 'Dadès, upper'), P.rivers(), (15, 14, 10), ({'beck': .10}, {'beck': .14}, {'wild': .45, 'riffle': .3, 'foam': .25}))]
    S['bridges'] = [{'fromM': P.BRIDGE - 17, 'toM': P.BRIDGE + 17, 'name': 'Pont d’Aït Oudinar', 'style': 'haunch', 'piers': [], 'haunchM': 16, 'joined': True}]
    # ---- rock where the road is cut into the hill, and blocks at its foot
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': s, 'footM': 6.9, 'maxM': (7, 10, 8, 12, 6)[k % 5], 'minM': 1.4, 'backM': 8, 'bedM': (1.7, 2.3, 1.4)[k % 3], 'jointM': 10, 'deepM': .8, 'color': TONES[k % 3][0], 'color2': TONES[k % 3][1], 'wet': 0, 'phone': .10, 'seed': k, **({'plain': True} if not k else {})} for k, (a, b, s) in enumerate(P.ROCK)]
    for a, b, s in P.ROCK:
        for m in np.arange(a, b, 19): R.random() < .55 and it(f'roc{R.randrange(3)}', m + R.uniform(-7, 7), s, R.uniform(6.6, 7.8), scale=round(R.uniform(.3, .75), 2), rot=R.randrange(360), up=-.1)
    flat = lambda m, s, e=8: any(a - e < m < b + e and q == s for a, b, q, *_ in P.BENCHES + P.STEPS); cut = lambda m, s: any(a - 14 < m < b + 14 and q == s for a, b, q in P.ROCK)
    for m in range(1450, 26000, 47):      # shelves of rock on the hill's side, goats on some of them
        s = 'left' if m < P.BRIDGE else 'right'; k = R.random()
        if flat(m, s, 14) or cut(m, s): continue
        if k < .46: S['place'].append(api['put'](f'dd_banc{R.choice("abcde")}_vrachosbeds', m, s, round(R.uniform(17, 30), 1), rot=R.randrange(-16, 17), scale=round(R.uniform(.75, 1.3), 2), clearM=4, unlessBuilt=0))
        elif k < .60: [it(f'chevre{R.randrange(5)}', m + R.uniform(-8, 8), s, R.uniform(9, 20), rot=R.randrange(360), scale=1.1) for _ in range(6)]
        elif k < .86: c = R.choice((.7, 1.0, 1.5, 2.1)); it(f'roc{R.randrange(3)}', m, s, 9 + c + R.uniform(0, 7), scale=c, rot=R.randrange(360), up=round(-.34 * c, 2))
    # ---- what grows by the water: each part of the ride its own trees (metres from the water's middle; + beyond it)
    q = np.concatenate([np.array(r, float) for r in P.RUNS]); lat = lambda m: float(np.interp(m, q[:, 0], q[:, 1])); T = S['treeRows']; T.clear()
    def bank(a, b, kinds, d, every, scale, step=170, **o):
        for m in np.arange(a, b - 40, step):
            e = min(b, m + step); l = lat((m + e) / 2) + d
            if l > 9: T.append(row(round(m), round(e), round(l, 1), 'right', kinds, every, scale=scale, gap=.22, **o))
    PALM, BLOOM, NUT, POP = ('dattier0', 'dattier1'), ('amandier0', 'amandier1'), ('noyer0', 'noyer1'), ('cipresso0', 'cipresso1')
    for a, b in ((1650, 3250), (3520, 5200), (5650, 7050)): bank(a, b, PALM, 13, 15, .95); bank(a + 40, b, PALM, 27, 12, 1.05); bank(a, b, PALM, 48, 19, 1.1); bank(a + 60, b, PALM, -13, 52, .8)
    bank(14860, 15900, PALM, 13, 17, .9); bank(14860, 15400, BLOOM, 30, 13, 1.0); bank(16950, 17240, PALM, 14, 14, .9); bank(17860, 18320, PALM, 14, 15, .95)
    bank(18420, 21400, NUT, 15, 19, .82); bank(18420, 21400, NUT, 36, 24, .95); bank(18700, 21300, BLOOM, 25, 15, .95)
    for a, b in ((18760, 18940), (19300, 19520), (19980, 20180), (20560, 20720)): T += [row(a, b, 8.6, 'left', NUT, 19, scale=.8), row(a + 9, b, 10.2, 'right', NUT, 38, scale=.72)]      # (their crowns meet over the road)
    bank(21760, 24650, BLOOM, 13, 11, 1.05); bank(21760, 24650, BLOOM, 24, 13, 1.1); bank(22000, 24600, POP, 40, 9, .9, step=330)
    T += [row(25130, 25330, 11, 'right', BLOOM, 9, scale=1.0), row(25460, 25760, 10.5, 'right', BLOOM, 8, scale=1.0), row(25470, 25770, 15.5, 'right', BLOOM, 9, scale=1.1), row(25480, 25980, 41, 'left', BLOOM, 11, scale=1.0)]
    for n, (a, b, s, r0, r1, *_) in enumerate(P.STEPS):      # almonds in flower on the steps by the villages, walls along each step, barley
        T += [row(a + 8, b - 6, r0 + 9, s, BLOOM, 12, scale=.95), row(a + 14, b - 6, r0 + 25, s, BLOOM, 13, scale=1.05), row(a + 10, b - 10, r0 + 46, s, (NUT, POP)[n % 2], (24, 10)[n % 2], scale=.8)]
        for l in (r0 + 3, r0 + 17, r0 + 33):
            for m in np.arange(a + 8, b - 8, 4.0):
                h = [W.beside(k, sg(s) * l) for k in (m - 2, m + 2)]
                if abs(h[0] - h[1]) < .5 and int(m) // 44 % 6: it('mur', m, s, l, foot=False, face='away', up=round(-.12 - abs(h[0] - h[1]) / 2, 2))
        c = (a + b) / 2; it('mule3', c + 24, s, r0 + 6, rot=R.randrange(360)); it(f'gens{(n * 3) % 8}', c + 18, s, r0 + 6.5, rot=R.randrange(360)); it(f'gens{(n * 3 + 4) % 8}', c - 22, s, r0 + 11, rot=R.randrange(360))
    # barley near the road where the strip is close, a channel of stone along it, roses for hedges
    for k, (a, b) in enumerate(((2380, 2560), (3860, 4060), (4840, 5060), (6060, 6190), (18860, 19060), (19420, 19620), (20360, 20540), (21960, 22200), (22900, 23120), (23420, 23600), (24220, 24400))):
        for m in np.arange(a, b, 4.05):
            for l in (11.6, 16.6):
                if l < lat(m) - 13: it('orge', m, 'right', l, foot=False, rot=90 * R.randrange(4), up=.02)
        if k > 6:
            for m in np.arange(a, b, 4.0): it('roses', m, 'right', 8.6, foot=False, up=-.05)
        elif k > 3:
            for m in np.arange(a, b, 4.0): it('seguia', m, 'right', 8.2, foot=False, up=.06)
        it(f'gens{(k * 3 + 1) % 8}', (a + b) / 2, 'right', 9.8, rot=R.randrange(360)); it(f'gens{(k * 5) % 8}', (a + b) / 2 + 13, 'right', 14, rot=R.randrange(360))
    # palms, tamarisks and almonds in small groups close to the road, so that no kilometre is without shade
    for a, s, kinds, l, e, c in ((1700, 'right', PALM, 9.6, 11, .8), (2640, 'right', PALM, 9.4, 9, .85), (3010, 'left', PALM, 10, 12, .8), (3700, 'right', PALM, 9.6, 10, .9), (4130, 'right', PALM, 9.2, 9, .8), (4800, 'left', PALM, 10, 10, .85), (5480, 'right', PALM, 10, 9, .9), (5780, 'right', PALM, 10, 8, .8), (6420, 'right', PALM, 9.6, 10, .9), (6820, 'right', PALM, 9.4, 9, .85), (8180, 'left', BLOOM, 9, 9, 1.), (8780, 'right', NUT, 11, 18, .75), (9720, 'right', BLOOM, 8.8, 9, 1.), (10560, 'left', BLOOM, 9, 9, 1.),
                                 (11180, 'left', POP, 9, 6, .8), (11330, 'right', BLOOM, 8.8, 9, 1.), (11760, 'left', NUT, 11, 17, .75), (12780, 'left', BLOOM, 9, 9, 1.), (13500, 'left', BLOOM, 9, 9, 1.), (13760, 'right', BLOOM, 8.8, 9, 1.), (14600, 'left', PALM, 10, 11, .8), (14980, 'left', PALM, 10, 10, .85), (15880, 'right', PALM, 9.6, 10, .7), (16420, 'left', PALM, 10, 10, .75), (17120, 'right', PALM, 9.6, 9, .85), (17900, 'right', PALM, 9.4, 10, .9), (18360, 'right', NUT, 11, 18, .75), (21460, 'right', NUT, 11, 17, .75), (22260, 'left', BLOOM, 9, 9, 1.05), (22480, 'left', BLOOM, 9, 9, 1.), (22980, 'left', BLOOM, 9, 9, 1.05), (23780, 'left', BLOOM, 9, 9, 1.), (24640, 'left', BLOOM, 9, 9, 1.05)):
        T.append(row(a, a + 74, l, s, kinds, e, scale=c, gap=.1))
    # stones of the river bars
    for r in P.rivers():
        mm = W.near(r[:, 0], r[:, 1])[1]
        for k in range(0, len(r) - 1, 2):
            x, y, half, lev = r[k]; t = r[k + 1, :2] - r[k, :2]; n = np.array([t[1], -t[0]]) / (np.hypot(*t) or 1)
            if R.random() < .62:
                e = R.choice((-1, 1)) * (half + R.uniform(.2, 4.5)); X, Y = x + n[0] * e, y + n[1] * e
                if float(W.near(X, Y)[0]) > 10: it(f'roc{R.randrange(3)}', mm[k], 'right', 30, ll=W.ll7(X, Y), yaw=R.randrange(360), scale=round(R.uniform(.35, 1.1), 2), up=-.25)
    V = S['vegetation']; V['zones'].update(town={'dattier': 1}, broadleaf={'amandier': 1}, bands=[{'mix': {'genevrier': 1}}], conifer={'genevrier': 1}); V.update(forestDensity=0, vergeDensity=.35, treeScale=[.85, 1.2]); S['treeTileM'] = 640
    S['suite']['trees'] = {**S['suite']['trees']}
    for g in S['mountainRoad'].get('guardwalls', []): pass
    keep = [(1500, 1640), (3260, 3520), (5250, 5640), (7120, 7560), (9000, 9240), (9860, 10180), (11000, 11260), (11560, 12700), (12940, 13460), (13900, 14860), (15500, 16960)]
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'dropM': 3, 'openAtBuildingsM': 0, 'minRunM': 50, 'stones': ['#a88470', '#9c7862', '#b4927c']} for a, b in keep]
    S['mountainRoad'].pop('culverts', None); S['verge']['debris'] = [{'fromM': 26000, 'toM': 28200, 'density': .35}]
