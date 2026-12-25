"""The sea's side, km 0 to 24: rock at the road's edge, skerries and white water in the coves, cypresses on the points, ice plant over the rims, the old stone parapet where the road hangs highest; boats, otters, sea lions."""
import json, math, os
from .ground import COVES, LIGHT, SLOPES
LAND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json'))); RS = (6.5, 9, 13, 20, 28, 40, 55, 70, 90, 130)
rel = lambda m, side, r: LAND['rel'][side][max(0, min(len(LAND['rel'][side]) - 1, round(m / 10)))][min(range(len(RS)), key=lambda i: abs(RS[i] - r))]
sea = lambda m: LAND['sea'][max(0, min(len(LAND['sea']) - 1, round(m / 10)))]
OPEN = [(13330, 13760), (15180, 15600), (15800, 15960), (17180, 17480), (12560, 12640)]      # (nothing tall between the rider and the bridges)
shut = lambda m, pad=0: any(a - pad < m < b + pad for a, b in OPEN)


def apply(S, api):
    W, put, pinned, R = api['W'], api['put'], api['pinned'], api['R']; P = S['place']; rock = lambda c: f'bs_rock_wornrock{c}'; on_bridge = lambda m, pad=8: any(b['fromM'] - pad < m < b['toM'] + pad for b in S['bridges'])
    # ---- rock: heaps on the rims, crags in the bank above the road
    for i, (m0, w, r0) in enumerate(COVES):
        for k, d in enumerate((-.75, -.1, .6, 1.15)):
            m = m0 + d * w + R.uniform(-6, 6); r = r0 + R.uniform(-2.0, 2.5) + (abs(d) > .9) * 5
            if on_bridge(m, 14) or shut(m) or r < 9.4: r = max(r, 9.4)
            if on_bridge(m, 14): continue
            c = 'abecd'[(i * 3 + k) % 5]; P.append(put(rock(c), round(m, 1), 'right', round(max(r, 9.6 + (c == 'c') * 1.6), 1), rot=R.randrange(360), y=-.35, scale=round(R.uniform(.7, 1.05) if c == 'c' else R.uniform(.85, 1.3), 2), keep=True, overRoad=True, clearM=2))
    last = 0
    for m in range(1500, 24000, 20):      # crags: where the inland bank is steep
        gap = 230 if 13000 < m < 20400 else 290
        if m - last < gap or on_bridge(m, 30) or not ((1.5 if m > 15800 else 2.6) < rel(m, 'left', 13) < 13) or W.bend(m, 20) > 34 or 8840 < m < 9320 or any(a - 34 < m < b + 34 for a, b, sd, *_ in api['BENCHES'] if sd < 0): continue
        c = 'abab'[(m // 20) % 4] if m < 13000 else 'abc'[(m // 20) % 3]; P.append(put(f'bs_crag_wornrock{c}', m, 'left', {'a': 12.4, 'b': 11.0, 'c': 15.0}[c], y=round(-.8 - max(0, rel(m, 'left', 13) - rel(m, 'left', 9)) * .8, 1), scale=round(R.uniform(.8, 1.05), 2), rot=R.randint(-8, 8), keep=True, clearM=8)); last = m
        [P.append(put(rock('bd'[k]), m + e * (13 + 4 * k), 'left', 8.2 + k, rot=R.randrange(360), y=-.25, scale=round(R.uniform(.6, .9), 2), keep=True, clearM=1.5)) for k, e in enumerate((-1, 1))]
    # ---- the surf: skerries off the points, white water on them
    B = []; n = 0
    for m in range(120, 20300, 10):
        d = sea(m)
        if not (30 < d < 190) or n and m - n < (330 if m < 13000 else 420) or on_bridge(m, 60) and m < 15000: continue
        k = (m // 10) % 5; r = d + (16, 30, 22, 44, 26)[k]; n = m; sc = (.55, .8, .6, .95, .7)[k] * (1 if m < 13000 else 1.35); P.append(put(f'bs_skerry_wornrock{"ab"[k % 2]}', m, 'right', r, yAbs=-1.2, rot=(m * 7) % 360, scale=round(sc, 2), keep=True, overRoad=True, clearM=0)); P.append(put(rock('ce'[k % 2]), m + 24, 'right', r - 6, yAbs=-.6, rot=(m * 3) % 360, scale=round(1.7 * sc, 2), keep=True, overRoad=True, clearM=0))
        if not 10430 < m < 10660: B.append({'atM': m, 'right': r + 5, 'y': 0, 'highM': round(9 + 7 * sc + 2 * (k % 3)), 'wideM': round(9 + 6 * sc), 'everyS': round(9.2 + 1.3 * k, 1), 'phase': round((m * .0381) % 1, 2), 'puffs': 56, 'sizeM': 4.4})
    S['swellBursts'] = B[:44]
    # ---- the parapet of 1932 along the drop
    walls = [(13800, 14080), (14900, 15110), (16960, 17170), (17480, 17800), (18000, 18130), (18420, 18760), (19060, 19300), (19480, 19720), (2120, 2180), (3600, 3700), (4290, 4380), (7780, 7830), (10440, 10516), (12880, 12980)]
    P += [put('bs_viewwall', a + 2 + 4 * k, 'right', 5.55, facing='along', rot=90, lean=True, roadYM=-.12, keep=True, overRoad=True, clearM=.5) for a, b in walls for k in range((b - a) // 4) if not on_bridge(a + 4 * k, 4)]
    api['walls'] = walls; walled = lambda m: any(a - 5 < m < b + 5 for a, b in walls)
    # ---- what flowers: ice plant hanging over the rims, poppies and lupine on the banks, callas in the wet hollow behind Garrapata beach
    def flowers(a, b, gap, kinds, side, lat, num):
        m = a
        while m < b:
            if not on_bridge(m, 16) and not (side == 'right' and walled(m) and lat < 7):
                kind = kinds[R.randrange(len(kinds))]; W0 = 4.4 if 'ice' in kind else 3.8
                for k in range(R.randint(*num)):
                    l = lat + R.uniform(0, 1.4) + (k % 2) * 2.4
                    if abs(rel(m + k * W0 * .8, side, l) - rel(m + k * W0 * .8, side, 13)) < 1.6: P.append(put(kind, round(m + k * W0 * .8, 1), side, round(l, 1), facing='along', rot=90 + R.randint(-14, 14), lean=True, y=.0 if 'ice' in kind else -.02, scale=round(R.uniform(.9, 1.3), 2), keep=True, clearM=0))
            m += gap * R.uniform(.6, 1.4)
    flowers(300, 2000, 120, ('bs_iceplant', 'bs_iceplant', 'bs_poppies'), 'right', 6.6, (3, 5)); flowers(2110, 9200, 105, ('bs_iceplant', 'bs_iceplant', 'bs_iceplantb', 'bs_poppies'), 'right', 6.6, (3, 6)); flowers(10050, 13000, 130, ('bs_iceplant', 'bs_poppies', 'bs_iceplantb'), 'right', 6.6, (3, 5))
    flowers(2200, 9000, 190, ('bs_poppies', 'bs_lupine', 'bs_poppies'), 'left', 7.0, (3, 5)); flowers(13100, 20300, 170, ('bs_poppies', 'bs_lupine', 'bs_lupine'), 'left', 6.8, (3, 6)); flowers(16150, 20300, 210, ('bs_lupine', 'bs_poppies'), 'right', 7.0, (3, 5)); flowers(21300, 24000, 180, ('bs_lupine', 'bs_poppies'), 'right', 6.9, (3, 5)); flowers(21300, 24000, 230, ('bs_poppies',), 'left', 6.9, (3, 5))
    for m in range(9330, 9560, 7): P += [put('bs_calla', m + R.uniform(-2, 2), sd, round(l + R.uniform(-.8, .8), 1), rot=R.randrange(360), y=-.05, scale=round(R.uniform(.9, 1.35), 2), keep=True, clearM=0) for sd, l in (('right', 7.2), ('right', 9.4), ('left', 7.4), ('right', 11.8)) if R.random() < .84]
    # ---- cypresses, flagged by the wind, in groups where the land runs out; pines behind the first houses
    row = lambda a, b, l, sd, e, sp=('mulga0', 'mulga1'), k=1., **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .12, 'sides': sd, 'scale': k, **o}
    S['treeRows'] += [row(20, 200, 15, 'right', 19, k=.95), row(280, 420, 11, 'right', 17), row(540, 720, 10.5, 'left', 18), row(620, 700, 13, 'right', 20, k=1.1), row(880, 1130, 12, 'right', 21, k=1.05), row(900, 1100, 11, 'left', 19, k=.9), row(1420, 1560, 12, 'right', 18), row(1760, 1900, 11, 'left', 18), row(2520, 2660, 12.5, 'right', 17, k=1.05), row(3060, 3200, 13, 'right', 19, k=.9), row(3860, 3960, 12, 'right', 18), row(4540, 4680, 12.5, 'right', 16, k=1.1),
                      row(5560, 5760, 12, 'right', 13, k=1.1), row(5580, 5740, 20, 'right', 14, k=1.15), row(5600, 5720, 11, 'left', 15), row(5780, 5880, 14, 'left', 16), row(6320, 6420, 12, 'right', 18), row(7060, 7180, 13, 'right', 17), row(8280, 8480, 12, 'right', 17, k=1.05), row(8300, 8420, 12, 'left', 18), row(9020, 9200, 12, 'right', 19, k=.9), row(10180, 10320, 13, 'right', 17), row(11330, 11560, 12, 'right', 15, k=1.1), row(11380, 11520, 21, 'right', 16, k=1.1), row(11700, 11820, 12, 'left', 18), row(12700, 12800, 13, 'right', 19, k=.9), row(14140, 14260, 12, 'left', 19), row(20480, 20680, 12, 'left', 19), row(16360, 16450, 12, 'left', 20), row(16860, 16940, 12, 'left', 20, k=.9), row(19600, 19680, 12, 'left', 19), row(21900, 22040, 13, 'right', 18, k=1.05), row(22180, 22300, 12, 'left', 19), row(23020, 23140, 12.5, 'left', 18, k=1.05), row(21560, 21700, 13, 'right', 20), row(22640, 22760, 13, 'left', 19)]
    # ---- Point Sur
    P.append(pinned('bs_light', LIGHT[0], LIGHT[1], 200, yAbs=LIGHT[2] + .1, scale=1.8, keep=True)); x, y = W.xy(*LIGHT[:2]); api['tower'] = W.ll(x + 7.2 * 1.8, y)      # (turned to the road, east: its lamp stands so far from the model's middle)
    # ---- afloat: trollers, otters in the coves' kelp, sea lions on their rock
    boat = lambda m, r, hd, k=1.25, **o: {'asset': 'bs_boat', 'kind': 'boat', 'atM': m, 'right': r, 'headDeg': hd, 'heaveM': .45, 'pitchDeg': 4, 'rollDeg': 6, 'everyS': 5.6, 'phase': (m * .013) % 1, 'scale': k, **o}
    raft = lambda m, r, k=2.4: {'asset': 'bs_otters', 'kind': 'boat', 'atM': m, 'right': r, 'headDeg': (m * 5) % 360, 'heaveM': .28, 'pitchDeg': 3, 'rollDeg': 3, 'everyS': 6.4, 'phase': (m * .017) % 1, 'scale': k}
    S['afloat'] = [boat(420, 420, 200), boat(2650, 390, 330), boat(5000, 340, 20), boat(8400, 420, 160), boat(9700, 460, 300), boat(12300, 360, 10), boat(15200, 330, 210), boat(18700, 460, 340), boat(20200, 420, 190)] + [raft(m, sea(m) + d) for m, d in ((3660, 14), (6800, 14), (6815, 22), (4330, 12), (7930, 9), (7960, 17), (7900, 20), (10600, 26), (12930, 14))]
    P.append(put('bs_sealions_wornrock', 10545, 'right', 118, yAbs=.2, rot=60, scale=2.6, keep=True, overRoad=True, clearM=0))
    S['placeReachM'].update({'bs_viewwall': 420, 'bs_iceplant': 260, 'bs_iceplantb': 260, 'bs_poppies': 210, 'bs_lupine': 210, 'bs_calla': 170, 'bs_light': 14000, **{rock(c): 620 for c in 'abcde'}, **{f'bs_crag_wornrock{c}': 1500 for c in 'abc'}, **{f'bs_skerry_wornrock{c}': 2600 for c in 'ab'}, 'bs_sealions_wornrock': 900})
