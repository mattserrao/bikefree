"""The land's side: views to the water kept open, heather and bare gneiss on the ridge, trees only where the wind lets them, in the lee of farms and walls; dry-stone walls before the houses, tracks to the farms and boathouses.
houses.json: the map's houses within 42 m of the road, [from m, to m, side, metres to its front, kind] (OpenStreetMap, 23 Dec 2026)."""
import json, math, os, random, re
from atlantic.land import Land

LOW, PINE = ('bjork0', 'bjork1'), ('furu0', 'furu1')
TRACKS = [(1290, 34, -1), (2170, 30, 1), (3296, 46, -1), (4835, 40, -1), (5136, 38, 1), (6420, 40, 1), (8330, 44, -1), (9560, 34, -1), (10625, 46, -1), (11790, 40, 1), (12860, 40, 1), (13560, 42, 1), (14320, 36, -1), (15260, 34, 1), (16180, 34, 1), (17560, 26, 1), (22480, 28, -1)]


def apply(S, api):
    W, put, row = api['way'], api['put'], api['row']; END, FIN = api['END'], api['FIN']; R = random.Random(77); L = Land(W); H = json.load(open(os.path.join(os.path.dirname(__file__), 'houses.json'))); P = S['place']; T = lambda s: 'right' if s > 0 else 'left'
    front = lambda m, s, pad=6: min((h[3] for h in H if h[2] == s and h[0] - pad <= m <= h[1] + pad), default=99); bridge = lambda m: any(b['fromM'] - 14 < m < b['toM'] + 14 for b in S['bridges'])
    V = S['vegetation']; V['forestDensity'] = .17; V['zones']['bands'] = [{'maxM': 60, 'mix': {'bjork': .7, 'furu': .3}}, {'mix': {'furu': .6, 'bjork': .4}}]; V['zones']['town'] = {'bjork': 1}
    S['treeTileM'] = 1280
    lane = lambda m, r, w: dict(lat=W.at(m, r)[0], lon=W.at(m, r)[1], widthM=w)
    S['viewLanes'] += [lane(m, -r, w) for a, b in ((700, 2300), (2850, 5250), (5900, 11500)) for m in range(a, b, 150) for r, w in ((70, 60), (170, 90), (300, 105))] + [lane(m, r, w) for m in range(12750, 15600, 150) for r, w in ((70, 60), (170, 90), (300, 105))] + [lane(m, -r, 125) for m in range(11700, 15200, 160) for r in (110, 270, 430, 600)]
    # wind-bent birch and pine in small stands, close enough to see how they lean; none towards the water
    S['treeRows'] = [dict(row(a, b, l, T(s), sp, e, scale=k), rows=n, rowM=5.5, gap=.2) for a, b, l, s, sp, e, k, n in (
        (170, 260, 13, 1, LOW, 7, .8, 2), (860, 960, 12, 1, LOW, 7.5, .85, 2), (1400, 1480, 12, 1, PINE, 9, .85, 2), (1850, 1990, 13, 1, LOW, 7, .9, 2), (2380, 2470, 12, -1, LOW, 7, .8, 1), (3900, 4000, 13, 1, LOW, 7, .9, 2), (4330, 4440, 13, 1, PINE, 9, .9, 2), (4600, 4680, 12, 1, LOW, 7, .8, 2), (5000, 5090, 14, 1, LOW, 7, .95, 2), (5300, 5450, 12, -1, PINE, 8.5, .95, 3), (5490, 5690, 11.5, -1, LOW, 5.5, .8, 2), (5520, 5640, 13, 1, LOW, 7, .95, 2), (5700, 5860, 13, -1, LOW, 6.5, 1, 3),
        (6080, 6180, 13, 1, LOW, 7, .9, 2), (6700, 6790, 13, 1, PINE, 9, .9, 2), (8460, 8540, 13, 1, LOW, 7, .8, 1), (8700, 8790, 14, 1, LOW, 7, .85, 2), (9180, 9290, 13, 1, PINE, 8.5, .9, 2), (9620, 9760, 12, 1, LOW, 6.5, .95, 3), (10080, 10210, 12, 1, LOW, 6.5, .95, 3), (10480, 10570, 13, 1, PINE, 9, .9, 2), (10760, 10850, 14, 1, PINE, 8.5, 1, 2), (11210, 11300, 13, 1, LOW, 6.5, 1, 3), (11330, 11430, 13, 1, LOW, 7, .9, 2), (11620, 11740, 12, -1, LOW, 6.5, 1, 3), (11900, 12010, 13, 1, LOW, 7, .9, 2), (12300, 12420, 12, -1, PINE, 8.5, .7, 1),
        (14830, 14950, 12, -1, LOW, 6.5, .85, 2), (15320, 15400, 12, -1, LOW, 7, .85, 2), (15880, 15960, 13, -1, LOW, 7, .8, 2), (16250, 16330, 14, 1, LOW, 7.5, .75, 1), (22130, 22210, 14, 1, LOW, 7.5, .75, 1))]
    # bare gneiss coming through the turf: thick on the ridge, here and there on the heaths before it
    def stone(m, s, near=6.4):
        k = R.uniform(.75, 1.6); l = 6.2 + 6.1 * k + R.random() ** 1.7 * 22; h = L.height(m, s * l)
        if bridge(m) or h < 1.2 or front(m, s, 14) < l + 12 or max(abs(h - L.height(m + d, s * (l + e))) for d, e in ((8, 0), (-8, 0), (0, 5), (0, -2))) > 3.4 or any(abs(m - t) < 9 and s == q for t, _, q in TRACKS): return
        P.append(put('no_svarock', round(m, 1), T(s), round(l, 1), facing='along', rot=round(R.choice((90, 270)) + R.uniform(-32, 32)), scale=round(k, 2), y=round(-.24 * k, 2), clearM=round(3 * k, 1), unlessBuilt=4))
    for a, b, gap, share in ((520, 2400, 60, .35), (3700, 5900, 46, .5), (5900, 7000, 70, .4), (8200, 9500, 50, .5), (9350, 10250, 60, .35), (10250, 11450, 34, .5), (11450, 12650, 32, .6), (12650, 15150, 15, .62), (15150, 16500, 34, .5)):
        for m in range(a, b, gap):
            for s in (1, -1):
                if R.random() < share: stone(m + R.uniform(0, gap), s)
    # a dry-stone wall before each house that stood alone in the grass, open where the path goes in; never where there is a wall already
    has = {(round(p['atM'] / 6), p['side']) for p in P if p['asset'] == 'no_steingard'}
    for a, b, s, f, kind in H:
        if f < 9.6 or f > 34 or 3430 < a < 3500 or b - a < 7 or a > FIN - 480 or b < 270: continue
        m0, n = a - 7, int((b - a + 14) / 6.35); door = n // 2 + (1 if R.random() < .5 else 0)
        for k in range(n):
            m = m0 + 6.35 * k
            if k == door and n > 2 or (round(m / 6), T(s)) in has or front(m, s, 2) < 9.4 or bridge(m) or any(abs(m - t) < 6 and s == q for t, _, q in TRACKS): continue
            has.add((round(m / 6), T(s))); P.append(put('no_steingard', round(m, 1), T(s), 7.6, facing='along', rot=90, unlessBuilt=1.5))
    for q in S['paving']: q['reachM'] = 8.5
    # field gates, a gravelled way in before each: a track that ends has to end at something
    S['paving'] = S['paving'] + [dict(fromM=m - 2.2, toM=m + 2.2, reachM=8.2, color='#77715f', pattern='plain', cellM=.6) for m, r, s in TRACKS]
    S['place'] = [p for p in P if not (p['asset'] in ('no_steingard', 'no_skigard') and any(abs(p['atM'] - m) < 9 for m, _, _ in TRACKS))] + [put('at_gate', m, sd, 9.0, clearM=4, unlessBuilt=3) for m, _, _ in TRACKS for sd in ('left', 'right')]      # (the gravel lies on both sides: a gate on each)
    S['place'] += [put('no_postkasse', m + 5, T(s), 6.4, unlessBuilt=2) for m, _, s in TRACKS if s > 0]
    for b in S['boards']: b['front'] = True
    # a farm on the blank hill at Skotten; a round sheepfold on the slope past Vevang, and one on the ridge
    S['place'] += [put('no_laan', 11172, 'right', 25, rot=10, clearM=10, unlessBuilt=6), put('no_fjos', 11208, 'right', 36, rot=52, clearM=13, unlessBuilt=8), put('no_flagg', 11188, 'right', 14, unlessBuilt=2)]
    for m0, l0, n in ((16128, -25, 11), (13760, -31, 10), (12700, 28, 10)):
        q, x0, y0 = W.head(m0), *W.at(m0, l0); r = n * 6.35 / 2 / math.pi
        for k in range(n - 1): a = 2 * math.pi * k / n; S['place'].append(api['pinned']('no_steingard', round(x0 + math.cos(a) * r / 111319, 6), round(y0 + math.sin(a) * r / W.kx, 6), round(math.degrees(a)) % 360, clearM=2, y=-.05))
        S['place'].append(api['pinned']('no_sau', x0, y0, 40, clearM=5))
    # no car half cut by the picture's edge on a bend, no words painted across the line before the finish
    S['place'] = [p for p in S['place'] if not (re.match(r'no_bil', p['asset']) and p['atM'] in (1000, 9900, 11150, 22600))]; S['raceDay']['paint'] = [q for q in S['raceDay']['paint'] if q['toM'] < 20000]
    S['place'] = [p for p in S['place'] if not (p['asset'] == 'at_wornrockc' and (p.get('lat'), p.get('lon')) == (63.013656, 7.330247))]      # (it lay in the red house by the sprint's line)
    # small bands of fans where there is something to stand by: a gate, a harbour, a farm (spectators; nobody walks)
    S['raceDay']['crowd'] += [dict(fromM=a, toM=a + n, perM=.34, rows=1, sides=d, flags=.16, orange=.12, cheer=.9, barrier=False, name='Fans') for a, d, n in ((1284, 'right', 18), (2872, 'left', 16), (5128, 'left', 16), (6432, 'right', 22), (7940, 'left', 16), (9572, 'left', 20), (11796, 'right', 16), (12866, 'right', 20), (13566, 'left', 16), (15266, 'right', 18), (16752, 'left', 22), (18262, 'right', 22), (20176, 'right', 18), (21868, 'left', 18), (22420, 'right', 20))]
    # (all of them in the same worn grey rock as the skerries: tools/atlantic/kit.py)
    for i, p in enumerate(S['place']):
        if p['asset'] == 'no_svarock': p.update(asset='at_wornslaba' if i % 3 else 'at_wornslabb', y=round(p.get('y', 0) - .3 * p.get('scale', 1), 2), lateralM=round(max(p['lateralM'], 6.2 + 6.1 * p.get('scale', 1)), 1))
    # (none against a house: the map's own stand up to 20 m deep behind their fronts)
    S['place'] = [p for p in S['place'] if not (p['asset'].startswith('at_wornslab') and any(h[0] - 9 < p['atM'] < h[1] + 9 and h[2] == (1 if p['side'] == 'right' else -1) and h[3] - 10 < p['lateralM'] < h[3] + 26 for h in H) or p['asset'].startswith('at_wornslab') and any(abs(p['atM'] - m) < 26 for m in (16780, 17200, 20130, 22180)))]
    # sheep on the heather, more of them where nothing else moves
    S['place'] = [p for p in S['place'] if p['asset'] != 'no_sau' or p.get('atM', 2200) in (2200, 17420, 22050)]      # (each flock is two draws wherever it stands: six of them, spread out)
    S['place'] += [put('no_sau', m, T(s), l, clearM=7, unlessBuilt=6, scale=1.05) for m, s, l in ((5600, 1, 24), (9400, 1, 20), (13380, -1, 17))]
