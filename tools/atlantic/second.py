"""The second round (the owner, 28 Dec 2026): the last six kilometres on a road of their own (loop.py), the sea brought to the first sixteen (edge.py, coast.py, rock_kit.py), a fishing village on stilts, a storm that breaks into gold, waves over the low bridges, orcas close by, a boat under the great bridge.
Takes the first round's scene, leaves out what lay on the old road or lies in the sea now, and adds its own."""
import json, math, os, random
import finish
from atlantic import edge
from atlantic.rock_kit import BACKS, Land
from atlantic.way import Way

HERE = os.path.dirname(os.path.abspath(__file__)); OLD_TO, SEA = 17150, 16830; BRIDGE = 19585      # (the bridge's middle)
COVES = [(3230, 3560), (3900, 4350), (4790, 5240), (5640, 6060), (8610, 9060), (9640, 10130), (11180, 11640), (12090, 12480), (12960, 13390), (13870, 14290), (14810, 15230)]
VILLAGE = [(15568, 'r'), (15584, 'o'), (15600, 'r'), (15616, 'w'), (15632, 'r'), (15648, 'r'), (15664, 'o'), (15752, 'r'), (15768, 'w'), (15784, 'r'), (15800, 'o'), (15816, 'r'), (15832, 'r'), (15848, 'w'), (15864, 'r'), (16030, 'r'), (16046, 'o'), (16062, 'r'), (16078, 'r'), (16094, 'w'), (16110, 'r'), (16126, 'o'), (16222, 'r'), (16238, 'r')]
CABIN = {'r': 'at_rorbu', 'o': 'at_rorbuoc', 'w': 'at_rorbuhv'}


def apply(S, api):
    W = Way(); L = Land(); E, side = edge.shore(W); R = random.Random(2812); put, first = api['put'], api['way']; END = W.END; import numpy as np
    def here(m):
        """how far left of the road the shore lies at metre m"""
        x, z = W.xz(m); fx, fz = W.d[W.i(m)]; u, v = E['x'] - x, E['z'] - z; a, l = u * fx + v * fz, u * fz - v * fx; k = np.abs(a) < 3; return float(l[k & (l > 0)].min()) if (k & (l > 0)).any() else None
    at = lambda m, r: W.at(m, r); gone = lambda x, z, m, s: m < SEA + 40 and s < 0 and float(side(x, z)[0][0]) < 15 or float(L.at(x, z)) < 1.0
    def pin(a, m, r, bearing, y=None, **o): la, lo = at(m, r); q = api['pinned'](a, la, lo, bearing % 360, **o); q['yAbs'] = round(float(L.at(*W.xz(m, r))) if y is None else y, 2); return q
    # ---- what stays of the first round
    P = []
    for p in S['place']:
        if p.get('atM') is not None and p.get('lat') is None:
            m = p['atM']; s = 1 if p['side'] == 'right' else -1; x, z = W.xz(m, s * p['lateralM'])
            if m > OLD_TO or gone(x, z, m, s): continue
        else:
            r, m, s, _ = (float(v[0]) for v in first.near(p['lat'], p['lon'])); x, z = W.plan(p['lat'], p['lon']); x, z = float(x), float(z)
            if m > OLD_TO or p['asset'] in ('at_pier', 'no_haholmen', 'no_skoyte') or p['asset'].startswith('at_wornrock') or gone(x, z, m, s): continue
        if p['asset'] in ('no_naustrad', 'no_sjohus', 'at_mast', 'no_robat', 'at_cairn') or p['asset'] == 'at_rack' and (m > 15400 or 1640 < m < 1760): continue
        P.append(p)
    # ---- the shore's own things
    face = lambda m: (W.head(m) - 90) % 360      # (compass: straight out to sea from the road)
    for a, n, gap in ((548, 4, 11.5), (1218, 3, 12), (2060, 6, 11), (2395, 4, 11.5)):
        for i in range(n): m = a + gap * i; l = here(m); P.append(put('no_naustrad', m, 'left', round(l - 12.5, 1), rot=-90, clearM=6, keep=True))
    P += [put('no_robat', m, 'left', l, facing='along', rot=t, clearM=2) for m, l, t in ((1492, 24, 70), (1502, 27, 84), (1514, 23, 62), (1640, 25, 105), (1652, 28, 95), (1668, 24, 80), (1790, 26, 66))]
    P += [put('at_boards', m, 'left', l, facing='along', rot=t, clearM=2) for m, l, t in ((6790, 27, 60), (6935, 31, 80), (7120, 26, 70), (7340, 33, 95), (7580, 28, 75), (7760, 30, 88))] + [put('no_bobil', m, 'right', 10.5, facing='along', rot=0, clearM=5, unlessBuilt=4) for m in (6905, 6917, 7302, 7560)]
    P += [put('no_benk', m, 'left', 9.5, clearM=2) for m in (3470, 7000, 7420, 9900, 12300, 14120)]
    # the light on its head, its keeper's house in the lee
    P += [pin('no_fyr', 9395, -182, W.head(9395) + 90, scale=1.7, clearM=12), pin('no_laanb', 9352, -140, W.head(9352) + 60, clearM=12), pin('no_flagg', 9376, -146, 0)] + [pin('no_steingard', 9330 + 6.3 * i, -128, W.head(9352), clearM=1) for i in range(9)]
    # the harbour under the road: quays, a landing, three cabins, a mole
    q = [(10520, 0), (10532, 0), (10544, 0), (10668, 0), (10680, 0), (10692, 0)]; P += [pin('at_quay', m, -(here(m) + 1.5), W.head(m) + 90, 0, clearM=3) for m, _ in q]
    P += [pin('at_landing', 10606, -(here(10606) + 7), W.head(10606) + 90, 0, clearM=6)] + [pin(CABIN[k], m, -(here(m) + 7.5), W.head(m) + 90, 0, clearM=4) for m, k in ((10484, 'r'), (10500, 'o'), (10722, 'r'), (10738, 'w'), (10754, 'r'))]
    P += [pin('at_wornrockc', 10418 + 11 * i, -(150 + 5.4 * i), 40 + 37 * i, -.4 + .3 * (i % 2), scale=round(1.0 + .25 * (i % 3), 2)) for i in range(17)]
    # the wreck in its cove
    P.append(pin('at_trawler', 13222, -124, W.head(13222) + 52, -.4, scale=1.25, clearM=0)); P += [pin('at_wornrockc', m, r, a, -.5, scale=s) for m, r, a, s in ((13190, -118, 20, 1.2), (13246, -142, 110, 1.4), (13262, -112, 60, .9), (13206, -150, 80, 1.1))]
    # the village on stilts
    for i, (m, k) in enumerate(VILLAGE): l = here(m); P.append(pin(CABIN[k], m, -(l + 7.0 + (i * 5 % 3) * 1.1), W.head(m) + 90 + (i * 7 % 5 - 2) * 2, round(min(2.2, max(0, W.ele(m) - 4.2)), 1), clearM=4))
    P += [pin('at_landing', 15965, -(here(15965) + 7.5), W.head(15965) + 90, 0, clearM=6)] + [pin('at_quay', m, -(here(m) + 1.8), W.head(m) + 90, 0, clearM=3) for m in (15690, 15702, 15714, 15726, 15890, 15902, 15926, 15938, 15996, 16008, 16150, 16162, 16174, 16186, 16198)]
    P += [put('at_rack', m, sd, l, facing='along', rot=90, clearM=5, unlessBuilt=6) for m, sd, l in ((15540, 'right', 15), (15700, 'right', 16), (15716, 'right', 16), (15916, 'right', 15), (16156, 'right', 16), (16172, 'right', 16), (16380, 'left', 15), (16397, 'left', 15))] + [put('no_robat', m, 'left', 14, facing='along', rot=90 + d, clearM=2) for m, d in ((15738, 10), (16206, -14), (16212, 6))]
    P += [put('no_flagg', m, 'right', 9, clearM=2, unlessBuilt=2) for m in (15610, 15960, 16100)]
    # skerries out in the sea, their backs with the land's grain; none in the line from the road to the great bridge
    bx, bz = W.xz(BRIDGE); strike = lambda: round(48 + R.uniform(-18, 18)); reefs = []; rotors = []
    def clear(x, z, m):
        r, _, _, _ = W.near(x, z)
        if r[0] < 44 or L.at(x, z) > -1.2 or math.hypot(x - bx, z - bz) < 230: return False
        for t in range(17700, 23440, 90):
            if 19300 < t < 22100: continue
            a, b = W.xz(t); u, v = bx - a, bz - b; n = math.hypot(u, v); k = ((x - a) * u + (z - b) * v) / (n * n)
            if 0 < k < 1 and abs((x - a) * v - (z - b) * u) / n < 34 + 150 * k * .4: return False
        return True
    for m in range(240, SEA, 118):
        for lo, hi, big in ((62, 150, 0), (170, 460, 1)):
            l = here(m)
            if l is None or R.random() < (.45 if big else .3) or 6500 < m < 8150 and not big: continue
            r = -(l + R.uniform(lo, hi)); x, z = W.xz(m + R.uniform(-40, 40), r)
            if L.at(x, z) > -1.5 or 9200 < m < 9600 and not big or 13040 < m < 13400 or 15500 < m < 16420 and not big: continue
            k = R.choice(('at_wornrocka', 'at_wornrockb', 'at_wornrockd') if big else ('at_wornrockb', 'at_wornrockc', 'at_wornrockc')); la, lo_ = W.ll(x, z); P.append(dict(api['pinned'](k, la, lo_, strike()), yAbs=-.4, scale=round(R.uniform(.7, 1.3), 2))); reefs.append((m, r, big))
    far = []
    for m in range(17060, int(END) - 60, 74):
        for s in (-1, 1):
            r = s * R.choice((R.uniform(58, 120), R.uniform(130, 420))); x, z = W.xz(m, r)
            if R.random() < .34 or not clear(x, z, m): continue
            k = R.choice(('at_wornrocka', 'at_wornrockb', 'at_wornrockd') if abs(r) > 150 else ('at_wornrockb', 'at_wornrockc')); la, lo_ = W.ll(x, z); P.append(dict(api['pinned'](k, la, lo_, strike()), yAbs=-.4, scale=round(R.uniform(.65, 1.2), 2))); reefs.append((m, r, abs(r) > 150)); far.append((m, r))
    P += [pin(k, m, r, strike(), -.3, scale=s) for m, r, k, s in ((19478, -30, 'at_wornrockc', .9), (19522, -34, 'at_wornrockb', .8), (19648, -35, 'at_wornrockb', .75), (19530, 33, 'at_wornrockc', 1), (19700, -33, 'at_wornrockc', .9))]
    # ---- out on the skerries: what stands beside the road there
    P += [pin('at_rorbu', 17752, -51, W.head(17752) + 80, float(L.at(*W.xz(17752, -51))) - 1.9, clearM=6), pin('no_naustrad', 18322, 62, W.head(18322) + 200, clearM=6), pin('at_rorbuoc', 20226, 66, W.head(20226) + 250, float(L.at(*W.xz(20226, 66))) - 1.9, clearM=6), pin('at_rorbu', 20254, 72, W.head(20254) + 270, float(L.at(*W.xz(20254, 72))) - 1.9, clearM=6), pin('at_rorbuhv', 20628, -66, W.head(20628) + 90, float(L.at(*W.xz(20628, -66))) - 1.9, clearM=6), pin('no_naustrad', 21076, 58, W.head(21076) + 260, clearM=6), pin('at_rorbu', 21672, -72, W.head(21672) + 85, float(L.at(*W.xz(21672, -72))) - 1.9, clearM=6), pin('at_rorbuoc', 21700, -66, W.head(21700) + 100, float(L.at(*W.xz(21700, -66))) - 1.9, clearM=6), pin('at_rorbu', 22086, -62, W.head(22086) + 90, float(L.at(*W.xz(22086, -62))) - 1.9, clearM=6)]
    P += [put('at_cairn', m, sd, l, clearM=3, scale=s) for m, sd, l, s in ((17420, 'left', 16, 1.2), (18520, 'right', 15, 1.3), (20480, 'left', 17, 1.5), (21560, 'right', 16, 1.3), (22600, 'left', 17, 1.4))] + [put('at_rack', m, sd, l, facing='along', rot=90, clearM=5) for m, sd, l in ((17240, 'right', 15), (20060, 'left', 16), (20940, 'left', 15), (22240, 'left', 15))]
    P += [put('at_eagle', m, sd, l, rot=t, clearM=1.5, scale=1.25) for m, sd, l, t in ((18420, 'left', 8, 0), (21180, 'right', 8, 20))] + [put('no_vaffel', m, sd, 12, clearM=6) for m, sd in ((19850, 'left'), (23320, 'left'))] + [put('no_flagg', m, sd, 8.5) for m, sd in ((19812, 'left'), (19890, 'right'), (23330, 'right'), (23414, 'left'), (23414, 'right'))] + [put('no_benk', m, sd, 9.5) for m, sd in ((17690, 'left'), (20500, 'right'), (20960, 'right'), (22980, 'right'))]
    for m in range(17020, int(END) + 1, 23):      # low worn backs coming through the turf, as on the first skerries
        for s in (-1, 1):
            l = 10 + R.uniform(0, 13); h = float(L.at(*W.xz(m, s * l))); k = R.uniform(.26, .48)
            if R.random() < .45 or not 1.8 < h < 6 or l < 5.5 + 13 * k + 2.5 or m > 23180 or any(b['fromM'] - 12 < m < b['toM'] + 12 for b in S['bridges']): continue
            P.append(pin(R.choice(('at_wornrockb', 'at_wornrockc')), m, s * l, strike(), h - .62, scale=round(k, 2)))
    # wind turbines on the land's side, a white church out on its head
    for i, (m, r) in enumerate(((10940, 205), (11330, 190), (11780, 210), (12240, 190), (12760, 215), (13260, 185), (13760, 175))): x, z = W.xz(m, r); h = float(L.at(x, z)); P.append(pin('at_mast', m, r, 250, h, clearM=5)); la, lo = W.ll(x, z); t = math.radians(250); rotors.append(dict(asset='at_rotor', kind='rotor', lat=round(la + math.cos(t) * 4.2 / 111319, 6), lon=round(lo + math.sin(t) * 4.2 / W.kx, 6), y=round(h + 67.2, 1), headDeg=250, rpm=15 + i % 3, phase=round(i * .381 % 1, 2)))
    P.append(pin('no_hustadkyrkje', 11862, -52, W.head(11862) + 80, clearM=14)); P += [pin('no_steingard', 11835 + 6.3 * i, -36, W.head(11862), clearM=1) for i in range(9) if i != 4]
    # nothing in the whalebacks that lie beside the road (rock_kit.py)
    def inside(p):
        if p.get('atM') is not None and p.get('lat') is None: m, r = p['atM'], p['lateralM'] * (1 if p['side'] == 'right' else -1)
        else: q = W.near(*W.plan(p['lat'], p['lon'])); m, r = float(q[1][0]), float(q[0][0] * q[2][0])
        return any(abs(m - a) < n / 2 + 5 and (r > 0) == (b > 0) and 6 < abs(r) < abs(b) + 2 * (8.5 + h * 1.1) + 3 for a, b, n, h in BACKS)
    P[:] = [p for p in P if p['asset'] == 'no_postkasse' or not inside(p)]
    for p in P:      # (what stands on a slope goes down to its lowest corner)
        k = {'at_rack': 7, 'no_naustrad': 5, 'no_robat': 2.2, 'no_benk': 1, 'no_fjos': 7, 'no_baller': 3, 'at_boards': 2}.get(p['asset'])
        if k and p.get('atM') is not None and p.get('lat') is None:
            r = p['lateralM'] * (1 if p['side'] == 'right' else -1); h = float(L.at(*W.xz(p['atM'], r))); low = min(float(L.at(*W.xz(p['atM'] + a * k, r + b * k * .6))) for a in (-1, 0, 1) for b in (-1, 0, 1)); p['y'] = round(max(low - h, -1.8) * (.9 if k < 6 else .75), 2)
    S['place'] = P; S['kits'] = S['kits'] + ['models/atlantic/village.json']; S['sculptedRock'] = {'file': 'models/atlantic/rock.bin.gz', 'nearM': 230, 'farM': 800, 'reachM': 4600, 'thin': True, 'phone': {'_vrachos': .34, '_wornslab': .34}}
    # ---- the sea in motion
    burst = lambda m, r, h, w, e, f, **o: dict(atM=m, right=round(r), y=0, highM=round(h), wideM=round(w), everyS=round(max(e, 2 * math.sqrt(2 * h / 7.5) + 1.2), 1), phase=round(f % 1, 2), form='shatter', **o); old = [b for b in S['swellBursts'] if 19390 < b['atM'] < 19780]; B = []; n = 0
    for a, b in COVES:
        for m in range(a + 60, b - 20, 118): l = here(m); n += 1; B.append(burst(m, -(l + 5), 15 + 11 * ((n * .618) % 1), 13, 8.6 + n % 3, n * .381, puffs=110, sizeM=2.6, gust=[2.2, .8]))
    for m in (3040, 3730, 4560, 5430, 8330, 9400, 10960, 11860, 12720, 13620, 14540): l = here(m); n += 1; B.append(burst(m, -(l + 6), 30, 22, 9.4 + n % 3, n * .381, puffs=150, sizeM=3.4, gust=[2.2, .8]))
    y0 = round(float(L.at(*W.xz(12352, -13.5))), 1); B += [dict(burst(12352, -13.5, h, w, 6.4, f, puffs=n_, sizeM=z_, gust=[1.6, .5]), y=y0) for h, w, f, n_, z_ in ((19, 3.4, .2, 330, 1.3), (12, 3, .7, 200, 1.1))]      # the blowhole beside the road (its chimney: rock_kit.py)
    B += [burst(13206, -136, 24, 14, 9.2, .1, puffs=130, sizeM=2.6, gust=[2, .6]), burst(13244, -148, 30, 16, 10.4, .6, puffs=140, sizeM=2.8, gust=[2, .6])]
    for m, r, big in reefs[::3]: n += 1; B.append(burst(m, r - 6, 20 if big else 12, 16 if big else 10, 8.2 + n % 4, n * .381, puffs=60, sizeM=3 if big else 2.2, gust=[2, .7]))
    # over the low bridges: one sea after the other runs along the windward rail, breaks as high as a house and comes down across the road
    for a, b, h, r0 in ((16850, 16985, 18, -15), (18822, 18950, 20, -15), (18960, 19140, 11, 15), (21304, 21368, 17, -15)):
        for i, m in enumerate(range(a, b, 17)): B.append(burst(m, r0, h * (.8 + .35 * ((i * .618) % 1)), 9, 6.4, .5 * (i % 2) - .09 * i, puffs=520, sizeM=1.6, gust=[3.0, 1.1] if r0 < 0 else [-2.0, -1.4]))
    B += [burst(m, -15, 10, 8, 6.2, f, puffs=360, sizeM=1.5, gust=[3.0, 1.1]) for m, f in ((19054, .1), (19072, .6), (19096, .3), (19120, .8), (19138, .5))]
    S['swellBursts'] = B + old
    S['seaPods'] = [dict(fromM=17230, toM=18640, side='left', lat=42, count=5, leadM=36, scale=1.6, breath=.5), dict(fromM=20520, toM=21260, side='right', lat=46, count=5, leadM=32, scale=1.6, breath=.5)]
    S['breach'] = [dict(asset='at_orca', atM=m, right=r, headDeg=round(W.head(m) + t) % 360, scale=1.75, highM=5.2, fromM=a, toM=m + 60, firstS=f, everyS=9, splashM=9, airS=2.2, form='shatter') for m, r, t, a, f in ((17660, -46, 8, 17420, 2), (18080, -50, -12, 17830, 1.5), (18420, -44, 14, 18170, 2.5), (20900, 52, 10, 20640, 2), (21170, 56, -8, 20930, 1.5), (22960, 60, 175, 22700, 2))]
    way = lambda *q: [[m, *at(a, r)] for m, a, r in q]
    S['rideBoats'] = {'y': .35, 'list': [dict(asset='at_boat', path=way((18850, 19630, 340), (19150, 19612, 230), (19300, 19604, 165), (19400, 19598, 100), (19480, 19592, 48), (19560, 19587, 4), (19680, 19584, -72), (19900, 19580, -200), (20300, 19575, -420)), scale=1.75, rollDeg=11, wakeM=85, wakeWideM=17, phase=.2),
                                         dict(asset='at_boat', path=way((17000, 17500, -190), (18000, 18150, -210), (19000, 18700, -260)), scale=1.5, rollDeg=9, wakeM=60, wakeWideM=14, phase=.6), dict(asset='at_boat', path=way((20900, 21900, 230), (22000, 22200, 330), (23440, 23050, 150)), scale=1.5, rollDeg=6, wakeM=60, wakeWideM=14, phase=.4)]}
    # boats at their moorings, the lights
    A = rotors + [dict(asset='at_boat', kind='boat', **dict(zip(('lat', 'lon'), at(m, -(here(m) + o)))), headDeg=round(W.head(m) + t) % 360, heaveM=.3, pitchDeg=2.5, rollDeg=4, everyS=4.6 + i % 3 * .4, phase=round(i * .381 % 1, 2)) for i, (m, o, t) in enumerate(((10532, 8, 4), (10682, 8, 180), (10640, 34, 60), (15708, 8.5, 2), (15896, 9, 181), (15932, 9, 3), (16003, 9, 178), (16174, 8.5, 4), (15760, 46, 40), (16070, 52, 20)))]
    lamp = lambda la, lo, y, e, s, f=0: dict(kind='lamp', lat=la, lon=lo, y=round(y, 1), everyS=e, sizeM=s, phase=f); y0 = float(L.at(*W.xz(9395, -182))); A.append(lamp(*at(9395, -182), y0 + 12.4 * 1.7, 5, 13))
    # the end of the ride: the light on a rock of its own left of the road that runs on, the sun beside it, the great bridge across the water
    x, z = W.xz(END); spot = lambda b, d: W.ll(x + math.sin(math.radians(b)) * d, z - math.cos(math.radians(b)) * d); h = W.head(END); b0 = W.spot(END, bx, bz)[0] + h; la, lo = spot(h - 25, 205); pl = lambda a, q, t, **o: dict(api['pinned'](a, *q, t), **o)
    S['place'] += [pl('at_wornrockd', (la, lo), 140, yAbs=-.5, scale=1.1), pl('no_fyr', (la, lo), (h + 155) % 360, yAbs=6.4, scale=1.5)] + [pl(k, spot(h + b, d), t, yAbs=-.35, scale=s) for k, b, d, t, s in (('at_wornrocka', -38, 190, 130, .9), ('at_wornrockc', -33, 140, 150, .9), ('at_wornrockb', -47, 300, 140, 1.2), ('at_wornrockb', 34, 260, 120, .9), ('at_wornrockc', 27, 190, 150, .8))]; A.append(lamp(la, lo, 6.4 + 12.4 * 1.5, 6, 9, .5)); S['afloat'] = A
    S['finishView'].update(bearingDeg=round(b0 - 5), side='right', liftM=11, pushM=-10, pitchDeg=-1, coastM=24, wideDeg=-16); S['finishView'].pop('viewDeg', None)
    for b, d, hi in ((-30, 196, 20), (-20, 212, 15), (-37, 178, 13), (30, 250, 14)):
        la, lo = spot(h + b, d); r, m, s, _ = (float(v[0]) for v in W.near(*W.plan(la, lo))); n += 1; S['swellBursts'].append(burst(round(m), r * s, hi, hi * .8, 8, n * .29, puffs=150, sizeM=2.2, gust=[2, -1]))
    S['place'].append(pl('at_mole', W.at(END, 0), h, yAbs=round(W.ele(END), 2), clearM=0)); S['landPaint'] = {'file': 'textures/land/atlantic.webp', 'box': json.load(open(os.path.join(HERE, 'paint.json'))), 'nearM': 4.4}
    # fjord horses that run along beside the rider on the plainest stretch, and two more on the head past the harbour
    S['herdRun'] = [dict(fromM=a, toM=b, side=sd, lat=l, outLat=60, kind=k, count=n, leadM=q, spreadM=9, scale=1.1, smooth=True) for a, b, sd, l, k, n, q in ((8420, 8860, 'right', 16, 'tolterDun', 6, 16), (8428, 8860, 'right', 20, 'tolterGrey', 2, 11), (11380, 11520, 'right', 17, 'tolterDun', 4, 15), (14820, 14950, 'left', 13, 'tolterDun', 3, 15))][:3]
    # ---- the road's furniture
    [q.update(joined=True, **({} if q.get('girder') else dict(sinkM=.4, railM=1.35))) for q in S['bridges']]; rail = lambda a, b: {'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 1.6, 'openAtBuildingsM': 12, 'joined': True, 'minRunM': 45}
    S['mountainRoad']['guardwalls'] = [dict(rail(a + 20, b - 20), dropM=2.2) for a, b in COVES] + [rail(a, b) for a, b in ((16996, 17120), (18640, 18804), (19150, 19386), (19786, 19990), (21190, 21294), (21376, 21480))]
    S['poles'].update(side='right', lateralM=12.5, toM=15300); S['paving'] = [q for q in S['paving'] if q['toM'] < OLD_TO or q['fromM'] > 23000]
    S['treeRows'] = [q for q in S['treeRows'] if q['toM'] < OLD_TO and (q['sides'] == 'right' or all((here(m) or 0) > 40 for m in (q['fromM'], q['toM'])))]
    over = lambda a, b, s: any(a < m + n / 2 + 6 and b > m - n / 2 - 6 and (s == 'both' or (s == 'right') == (r > 0)) for m, r, n, _ in BACKS); S['treeRows'] = [q for q in S['treeRows'] if not over(q['fromM'], q['toM'], q['sides'])]; S['raceDay']['crowd'] = [q for q in S['raceDay']['crowd'] if q['name'] != 'Fans' or not over(q['fromM'], q['toM'], q.get('sides', 'both'))]
    S['viewLanes'] = [q for q in S['viewLanes'] if 'fromM' in q or float(first.near(q['lat'], q['lon'])[1][0]) < OLD_TO]
    S['boards'] = [b for b in S['boards'] if b['atM'] not in (2790, 6860, 10960, 15900) and (b['atM'] < OLD_TO or b['title'] == 'Storseisundbrua')]; info = lambda m, t, l=(), sd='right': {'atM': m, 'kind': 'info', 'style': 'no', 'title': t, 'lines': list(l), 'side': sd, 'front': True}
    for b in S['boards']:
        if b['title'] == 'Storseisundbrua': b['atM'] = 18780
    S['boards'] += [info(2360, 'Hustad'), info(6560, 'Farstadsanden', ['1,4 km']), info(9180, 'Kvitholmen fyr'), info(10400, 'Skotten', ['Havn']), {'atM': 15500, 'kind': 'town', 'style': 'no', 'title': 'Vevang', 'lines': [], 'front': True}, info(20420, 'Eldhusøya'), info(22420, 'Geitøya')]; S['boards'].sort(key=lambda b: b['atM'])
    S['visitors']['spots'] = [dict(atM=m, side=s, lateralM=l, radiusM=r, count=c) for m, s, l, r, c in ((1600, -1, 27, 8, 5), (6940, -1, 34, 12, 8), (7345, -1, 38, 12, 7), (9900, -1, 14, 5, 4), (10600, -1, 24, 8, 5), (12350, -1, 14, 5, 5), (15700, -1, 16, 6, 6), (16100, -1, 15, 6, 6), (17770, 1, 13, 6, 5), (20590, 1, 14, 6, 6), (22960, 1, 14, 6, 5))]
    S['life'].update(gulls=16)
    # ---- the looks of the camera
    g = lambda name, a, b, x, z, top, deg, back, wide, ease, **o: dict(name=name, fromM=a, toM=b, lat=W.ll(x, z)[0], lon=W.ll(x, z)[1], topM=top, maxDeg=deg, backM=back, wideDeg=wide, easeM=ease, clearM=110, **o); w = lambda m, r: W.xz(m, r); T = 'Storseisundet Bridge'
    finish.glances()['atlantic'] = [g('The harbour at Hustad', 2150, 2330, *w(2560, -170), 2, 40, 2, 0, 50), g('The cliffs', 3830, 4010, *w(4560, -150), 12, 34, 2, 0, 50, liftM=2.5), g('The great beach', 6500, 6760, *w(7400, -110), 4, 26, 3, 0, 60, liftM=4, downDeg=3), g('The light on its head', 8640, 8960, *w(9395, -182), 26, 30, 2, -14, 60), g('The harbour at Skotten', 10380, 10600, *w(10660, -92), 3, 50, 2, 0, 50, liftM=4, downDeg=5), g('The blowhole', 12200, 12338, *w(12352, -14), 12, 24, 3, -8, 40, liftM=1), g('The wreck', 13010, 13190, *w(13222, -124), 8, 50, 4, -14, 45, liftM=5, downDeg=6), g('The cliffs of Vevang', 13880, 14060, *w(14540, -170), 20, 30, 2, -8, 50, liftM=2),
        g(T, 17800, 18060, bx, bz, 24, 30, 7, -26, 60, liftM=1.5), g(T, 18260, 18560, bx, bz, 24, 50, 7, -20, 70, liftM=2), g(T, 18800, 19170, bx, bz, 24, 52, 6, -20, 80, liftM=2.5), g(T, 22470, 22700, bx, bz, 24, 30, 9, -30, 60, liftM=1.5), g(T, 22860, 23120, bx, bz, 24, 20, 9, -28, 60, liftM=1.5)]
    S['sights'] = [dict(name=T, lat=W.at(BRIDGE)[0], lon=W.at(BRIDGE)[1], heightM=32, wideM=390, minDeg=3)]; S['preview'] = {'positionM': 19010, 'camera': 'chase'}; S['noGantryM'] = [{'start': 19220}]
    S['places']['none'] = json.load(open(os.path.join(HERE, 'none.json')))
    S['description'] = ('A road that leaves the land, with a storm coming in. Along Hustadvika the sea breaks right below: boathouses, black cliffs, a long surf beach under the mountain, a blowhole, a wreck. Past the last fishing cabins, on stilts in the grey water, there is only the road, '
                        'hopping from skerry to skerry with the seas coming over the rails and orcas beside it. Then the sun breaks in under the cloud, the great bent bridge, Storseisundet, throws you up at the sky, and the road swings round the skerries and home, with the bridge before you across the gold water.')
