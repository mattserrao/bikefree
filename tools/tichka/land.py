"""The open land: how the mountains are cut, what is taken off the old scene, rock, fields, groves, herds, walls and the mule track."""
import json, math, os
import numpy as np
from tichka.ground import ground_at
from tichka.places import BENCHES, RAISED, ROCK, STEPS

GONE = {'ma_hut', 'ma_ksar', 'ma_kasbah', 'ma_minerals', 'ma_pottery', 'ma_stall', 'ma_rugs', 'ma_goats', 'ma_donkey', 'ma_lorry', 'ma_coach', 'ma_marabout', 'ma_flag', 'ma_summit'}


def apply(S, api):
    R, W, row, END = api['R'], api['W'], api['row'], api['END']; items = S['roadKit']['items']; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o}); sg = lambda sd: -1 if sd == 'left' else 1
    # the real shape of the ridges and valleys, but no ribs drawn on them: those were the combed plaster on every hillside
    S['relief'] = {'amount': 0, 'drama': .3, 'sharpen': .75, 'gullyM': 420, 'depth': .2, 'clearM': [45, 260]}
    S['place'][:] = [p for p in S['place'] if p['asset'] not in GONE and not (p['asset'] == 'ma_mosque' and p['atM'] < 1000) and not (p['asset'][:6] in ('ma_kar', 'ma_tax', 'ma_lor') and (p['atM'] > 11000 or p['atM'] < 300))]
    for q in S['vegetation']['zones']['bands']: q['mix'] = {'genevrier': 1} if q.get('maxM', 9e9) > 1500 else {'genevrier': .74, 'olivo': .16, 'noyer': .10}      # (blossom and walnuts where people planted them, not all over the hills)
    S['snowLineM'] = 2550      # (white on the peaks only: the hills round the pass stay brown)
    S['vista']['clouds'] = {**S['vista']['clouds'], 'count': 5}
    S['places'].update(none=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'))), lanes=False)
    S['vegetation']['zones'].update(town={'noyer': .5, 'olivo': .5}, broadleaf={'noyer': .7, 'olivo': .3}); S['vegetation']['forestDensity'] = .26
    flat = lambda m, sd: any(a - 8 < m < b + 8 and s == sd for a, b, s, *_ in BENCHES)
    # ---- rock: long tilted beds where the road is cut in, the same rock breaking out of the slopes above, loose blocks at its foot
    TONES = (('#8c6555', '#a87f64'), ('#7d5f58', '#a08068'), ('#96705a', '#b48f70'))
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': sd, 'footM': 7.6, 'maxM': (7.5, 10, 6.5, 9)[k % 4], 'minM': 1.6, 'backM': 8, 'bedM': (1.5, 1.9, 1.3)[k % 3], 'jointM': 9, 'deepM': .7, 'color': TONES[k % 3][0], 'color2': TONES[k % 3][1], 'wet': 0, 'phone': .075, 'seed': k} for k, (a, b, sd) in enumerate(ROCK)]
    for k, (a, b, sd) in enumerate(ROCK):
        for m in np.arange(a + 20, b - 10, 95): it(f'banc_roche{R.randrange(4)}', m + R.uniform(-16, 16), sd, R.uniform(24, 44), rot=R.randrange(-14, 15), scale=round(R.uniform(.9, 1.5), 2), up=-.7, foot=False)
        for m in np.arange(a, b, 21): R.random() < .55 and it(f'bloc{R.randrange(3)}', m + R.uniform(-8, 8), sd, R.uniform(7.2, 8.4), scale=round(R.uniform(.25, .6), 2), rot=R.randrange(360), up=-.1)
    for m in range(17640, 30400, 40):      # (the bare climb and the heights: a shelf or a block near the road every so often, both sides)
        sd = ('left', 'right')[(m // 46) % 2]
        if flat(m, sd): continue
        if R.random() < .42: it(f'banc_roche{R.randrange(4)}', m, sd, R.uniform(15, 30), rot=R.randrange(-20, 21), scale=round(R.uniform(.55, 1.1), 2), up=-.5, foot=False)
        elif R.random() < .7: k = R.choice((.5, .8, 1.1, 1.5, 1.9)); it(f'bloc{R.randrange(3)}', m, sd, 8.5 + k + R.uniform(0, 7), scale=k, rot=R.randrange(360), up=round(-.34 * k, 2))
    for m in range(240, 17500, 58):      # (and on the hill's side of the valley road: shelves of rock on the slope, goats among them)
        if flat(m, 'right') or any(a - 12 < m < b + 12 for a, b, _ in RAISED) or any(a - 5 < m < b + 5 and sd == 'right' for a, b, sd in ROCK): continue
        k = R.random()
        if k < .50: it(f'banc_roche{R.randrange(4)}', m, 'right', R.uniform(17, 34), rot=R.randrange(-16, 17), scale=round(R.uniform(.6, 1.15), 2), up=-.6, foot=False)
        elif k < .72: [it(f'chevre{R.randrange(5)}', m + R.uniform(-7, 7), 'right', R.uniform(9, 19), rot=R.randrange(360)) for _ in range(5)]
        else: c = R.choice((.7, 1.0, 1.4)); it(f'bloc{R.randrange(3)}', m, 'right', 9.5 + c + R.uniform(0, 6), scale=c, rot=R.randrange(360), up=round(-.34 * c, 2))
    holes = [(a - 16, b + 16) for a, b, sd, *_ in BENCHES if sd == 'right'] + [(a - 12, b + 12) for a, b, _ in RAISED] + [(a - 4, b + 4) for a, b, sd in ROCK if sd == 'right']
    for k, (a, b) in enumerate(spans(260, 17240, holes)): S['treeRows'] += [row(a, b, l, 'right', ('genevrier0', 'genevrier1'), e, scale=c) for l, e, c in ((15 + 3 * (k % 3), 23, .8), (27 + 2 * (k % 4), 17, 1.0), (42, 21, 1.1))]      # (old junipers up the hill's side, thicker the higher)
    # ---- fields below the road: a wall along the edge of each step, barley on the nearest, almonds in flower and walnuts between
    for n, (a, b, sd, r0, r1, drop, slope) in enumerate(STEPS):
        for j, l in enumerate((r0 + 4, r0 + 15.5, r0 + 27)):
            m = a + 14 + 6 * j
            while m < b - 12:
                x, y = W.pos(m, sg(sd) * l); h = [ground_at(*W.pos(q, sg(sd) * l)) for q in (m - 2, m + 2)]
                if abs(h[0] - h[1]) < .5 and (int(m) // 44) % 6 != j: it('mur', m, sd, l, foot=False, face='away', up=round(-.1 - abs(h[0] - h[1]) / 2, 2))
                m += 4.0
        for m in np.arange(a + 20, b - 16, 4.05):
            if (int(m) // 36 + n) % 3 != 2: it('orge', m, sd, r0 + 9.6, foot=False, rot=90 * R.randrange(4), up=.02); (int(m) // 36 + n) % 3 == 0 and it('orge', m, sd, r0 + 21, foot=False, rot=90 * R.randrange(4), up=.02)
        S['treeRows'] += [row(a + 12, b - 10, r0 + 13, sd, (('amandier0', 'amandier1'), ('noyer0', 'noyer1'), ('amandier1', 'amandier0'))[n % 3], (17, 24, 13)[n % 3], scale=(.62, .95, .56)[n % 3])]
        c = (a + b) / 2; it('mule3', c + 30, sd, r0 + 5, rot=R.randrange(360)); it(f'gens{(n * 3) % 8}', c + 24, sd, r0 + 6, rot=R.randrange(360)); it(f'gens{(n * 3 + 4) % 8}', c - 22, sd, r0 + 8.5, rot=R.randrange(360))
    # ---- terraces over the road on the hill's side: a wall at their foot, barley and blossom at the height of the rider's eyes, somebody at work
    for n, (a, b, up) in enumerate(RAISED):
        for m in np.arange(a + 2, b, 4.0): it('murhaut', m, 'right', 8.7, foot=False, up=-.35)
        for m in np.arange(a + 4, b - 2, 4.05):
            if (int(m) // 40 + n) % 4 != 1: it('orge', m, 'right', 13.4, foot=False, rot=90 * R.randrange(4), up=.02); it('orge', m, 'right', 18.2, foot=False, rot=90 * R.randrange(4), up=.02)
        S['treeRows'] += [row(a + 8, b - 4, 21.5, 'right', (('amandier0', 'amandier1'), ('amandier1', 'noyer0'), ('olivo0', 'amandier0'))[n % 3], (11, 17, 13)[n % 3], scale=(.62, .66, .6)[n % 3])]
        c = (a + b) / 2; it(f'gens{(n * 5 + 3) % 8}', c + 9, 'right', 11.2, rot=R.randrange(360)); it(f'gens{(n * 5 + 6) % 8}', c - 14, 'right', 15.6, rot=R.randrange(360)); it(f'chevre{n % 5}', c + 26, 'right', 11, rot=70 * n); it(f'mule{(3, 0, 2)[n % 3]}', c - 31, 'right', 11.4, rot=50 * n)
        if n % 2 == 0: it(f'dar{(7, 1, 4, 3)[n // 2 % 4]}', b - 9, 'right', 17, foot=False)
    # ---- walnut shade over the road, poplars by the water
    S['treeRows'] += [row(2440, 2640, 12.2, 'both', ('noyer0', 'noyer1'), 17), row(5880, 6080, 12.4, 'both', ('noyer1', 'noyer0'), 18), row(16000, 16240, 12.2, 'both', ('noyer0', 'noyer1'), 18), row(8370, 8500, 17, 'right', ('amandier0', 'amandier1'), 10, scale=.6), row(10080, 10240, 15, 'left', ('cipresso0', 'cipresso1'), 9, scale=.8), row(9540, 9680, 16, 'left', ('cipresso0', 'cipresso1'), 9, scale=.8), row(27380, 27580, 24, 'left', ('noyer0', 'cipresso0'), 13, scale=.7), row(4300, 4500, 10.5, 'right', ('amandier0', 'amandier1'), 15, scale=.6)]
    it('aire', 4893, 'left', 17); it('mule3', 4890, 'left', 15.4, rot=70); it('mule0', 4895, 'left', 18.8, rot=250); it('gens7', 4899, 'left', 14, rot=200); it('gens2', 4882, 'left', 11, rot=20); it('mule0', 2532, 'left', 12, rot=60); it('the', 2520, 'left', 12); it('assis', 2520, 'left', 12)
    # ---- the mule trains: on the road's edge, one behind the other, a man before and a man behind
    for m, sd, n, lat in ((7985, 'left', 5, 8.0), (14080, 'left', 4, 7.8), (24118, 'left', 5, 8.4), (29480, 'right', 5, 8.6)):
        it('gens1', m + 4 * n, sd, lat, face='along'); it('gens5', m - 6, sd, lat, face='along'); [it(f'mule{(0, 1, 2, 4, 1)[k]}', m + 3.9 * k, sd, lat + .3 * (k % 2), face='along') for k in range(n)]
    # ---- flocks: on the slope over Imouzzer, by the folds on the high pastures
    def flock(m, sd, lat, n, wide=16, deep=11):
        for k in range(n): it(('mouton0', 'mouton1', 'mouton0', 'chevre1', 'mouton1', 'mouton2', 'chevre3')[k % 7], m + R.uniform(-wide, wide), sd, lat + R.uniform(0, deep), rot=R.randrange(360), scale=round(R.uniform(1.1, 1.35), 2))
        it('gens5', m + wide * .7, sd, lat - 1.2, rot=R.randrange(-40, 40))
    for q in ((24690, 'right', 10.5, 16), (26910, 'right', 13, 22), (28100, 'left', 13, 20), (28590, 'left', 12, 24), (29110, 'right', 11, 30), (29780, 'right', 12, 14), (18160, 'right', 10, 10), (27790, 'right', 9.8, 24), (28850, 'left', 10, 22), (29330, 'left', 10, 26), (21850, 'left', 11, 14), (30190, 'right', 11, 16)): flock(*q)
    for a, b, sd in ((27620, 27880, 'right'), (28680, 28960, 'left'), (29200, 29450, 'left'), (30130, 30290, 'right'), (26700, 26850, 'left')):      # pasture walls along the road, laid only where the ground is even enough
        for m in np.arange(a, b, 4.0):
            h = [ground_at(*W.pos(q, sg(sd) * 8.6)) for q in (m - 2, m + 2)]
            if abs(h[0] - h[1]) < .55 and (int(m) // 52) % 4 != 1: it('mur', m, sd, 8.6, foot=False, up=round(-abs(h[0] - h[1]) / 2, 2))
    for m, sd, l, r in ((26880, 'right', 25, 7.5), (28560, 'left', 24, 7.8), (29130, 'right', 27, 8.4)):
        cx, cy = W.pos(m, sg(sd) * l); n = round(math.tau * r / 3.6)
        for q in range(n):
            a = q / n * math.tau
            if q == 1: continue
            la, lo = W.ll(cx + math.cos(a) * r, cy + math.sin(a) * r); it('enclos', m, sd, l, ll=[round(float(la), 7), round(float(lo), 7)], yaw=round(math.degrees(a) + 90, 1), foot=False, up=-.1)
        [it('mouton0', m + R.uniform(-4, 4), sd, l + R.uniform(-4, 4), rot=R.randrange(360)) for _ in range(7)]
    it('azib', 26948, 'right', 13, foot=False); it('azib', 28628, 'left', 12, foot=False); it('azib', 29076, 'right', 13, foot=False)
    it('khaima', 28066, 'left', 15); it('khaima', 28142, 'left', 17, rot=-10); tea = (28084, 'left', 10.5); it('the', *tea); it('assis', *tea); it('mule3', 28122, 'left', 10, rot=40); it('mule3', 28050, 'left', 26, rot=140)
    it('stall3', 29762, 'right', 8.8); it('ammonite', 29774, 'right', 9.4, rot=-20, scale=.8); it('gens6', 29764, 'right', 7.6)
    [it('cairn', m, sd, l, scale=s) for m, sd, l, s in ((26240, 'right', 10, 1.2), (30080, 'left', 11, 1.5), (30092, 'left', 15, 1.1), (30108, 'left', 12, 1.9), (27700, 'right', 11, 1.2), (23290, 'left', 9.6, 1.1))]
    S['kites'] = [{'atM': 6925, 'side': 'left', 'lat': 14, 'upM': 34, 'awayM': 26, 'toDeg': 200, 'sizeM': 1.5, 'paints': ['#c8302a', '#f0e6d2']}, {'atM': 10580, 'side': 'right', 'lat': 30, 'upM': 38, 'awayM': 22, 'toDeg': 190, 'sizeM': 1.6, 'paints': ['#d9a53a', '#2f6a92']}]
    it('terrain', 10583, 'right', 22, foot=False, up=.12)
    for k, (d, l) in enumerate(((-9, 15.5), (-5, 21), (-2.4, 18), (1.6, 25), (3, 19), (7, 15), (10, 22.5), (-12.5, 24.5), (13.5, 19.5), (-15.6, 21), (15.7, 22.5), (.4, 14.6))): it(f'joueur{k % 6}', 10583 + d, 'right', l, rot=(110, -60, 200, 20, -120, 160, 70, -20, 240, 90, -90, 30)[k], scale=1.12)
    it('ballon', 10581.6, 'right', 17.6, foot=False, up=.05, scale=1.5); [it(f'gens{k}', 10572 + 4.2 * k, 'right', 10.2, rot=180 + 12 * k) for k in range(5)]
    # ---- the stream of the high pastures, white over its stones, where the road follows it
    S['streams'] = [{'name': 'Assif n’Tichka', 'fromM': 27620, 'toM': 29960, 'widthM': 2.6, 'minRoadM': 13, 'searchM': 70, 'bank': '#8d7c68', 'wild': .75, 'riffle': .35, 'foam': 0, 'color': '#31585a'}]
    # ---- dirt tracks that leave the road for the villages, the fields and the folds
    S['dryCreeks'] = [{'atM': m, 'widthM': 3.8, 'reachM': n, 'roadM': 3.7, 'turn': t, 'sides': [sd], 'bends': [[2.5, 23, k % 4]], 'color': '#b98e68', 'edge': '#94684a', 'liftM': .06} for k, (m, sd, n, t) in enumerate(((735, -1, 60, 14), (1020, -1, 70, -12), (2100, -1, 46, 10), (4285, -1, 70, 14), (5338, -1, 56, -10), (8492, 1, 60, 12), (10670, 1, 64, -10), (12712, -1, 60, 10), (17612, -1, 60, 12), (22120, 1, 40, -8), (27572, -1, 80, 12), (28168, -1, 60, 10), (29172, 1, 60, -12)))]
    # ---- the road's own furniture that got in the way of the new places
    S['poles']['gaps'] = [[a - 14, b + 14] for a, b, sd, *_ in BENCHES if sd == 'left' and a < 16000]
    S['mountainRoad']['guardwalls'] = [{**S['mountainRoad']['guardwalls'][0], 'fromM': a, 'toM': b, 'openAtBuildingsM': 0, 'minRunM': 60} for a, b in spans(1500, api['FIN'] - 260, [(a - 6, b + 6) for a, b, *_ in BENCHES])]


LOOK = {'shirts': ['#d9c9a8', '#7a5a42', '#2c4a72', '#b23a2c', '#5f7a4a', '#8a8478', '#c8552f', '#efe4d0', '#3c5a5a'], 'skin': ['#c9966f', '#bd8a69', '#a87a58', '#d0a081'], 'hairs': [0, 0, 0, 1, 1], 'pants': ['#4c4540', '#6b5d4e', '#3a3f45', '#7a6a55'], 'jackets': .7, 'hoodies': .1, 'beanies': .4, 'caps': .1, 'skirts': 0, 'shorts': 0, 'sleeves': 1, 'packs': .08}


def spans(a, b, holes):
    out, m = [], a
    for p, q in sorted(holes):
        if p > m + 30: out.append((round(m), round(min(p, b))))
        m = max(m, q)
        if m >= b: return out
    return out + ([(round(m), round(b))] if b > m + 30 else [])


REACHES = {'banc_roche0': 5.5, 'banc_roche1': 8.5, 'banc_roche2': 4, 'banc_roche3': 11.5, 'bloc0': 1, 'bloc1': 1, 'bloc2': 1, 'mur': 2.1, 'orge': 2.6}


def clear(S, W):
    """on a road that doubles back a thing set beside one leg can lie on the next: whatever comes nearer to any leg than its own size allows goes"""
    out, gone = [], 0; WALLS = [(q['atM'], q['side'], q['lat']) for q in S['roadKit']['items'] if q['asset'][:3] == 'mur' and q['lat'] < 9]
    for q in S['roadKit']['items']:
        L = REACHES.get(q['asset'])
        if L:
            la, lo = q.get('ll') or W.at(q['atM'], (-1 if q['side'] == 'left' else 1) * q['lat']); r = float(W.near(la, lo)[0])
            if q['asset'][:2] in ('bl', 'ba') and any(s == q['side'] and abs(m - q['atM']) < 3 + L * q.get('scale', 1) and abs(l - q['lat']) < 1.4 + L * q.get('scale', 1) for m, s, l in WALLS): gone += 1; continue      # (none on a wall)
            if r < 5.6 + L * q.get('scale', 1) * (1.05 if q['asset'][:5] == 'banc_' else .8 if q['asset'][:4] == 'bloc' else 1) or r < q['lat'] * .72 and q['asset'][:5] == 'banc_': gone += 1; continue
        out.append(q)
    S['roadKit']['items'] = out; print('  taken off another leg of the road:', gone)
