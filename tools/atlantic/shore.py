"""The water's edge and what stands in it: skerries of ice-worn gneiss, the swell that breaks on them and over the low bridges' rails, the great wave at the great bridge, harbours at the inlets, racks of cod, boats and orcas out in the seas."""
import math, random, re
from atlantic.land import Land

SEAROAD = 16830      # (from here on the road is out on the skerries)


def burst(m, right, high, wide, every, phase, **o): return dict(atM=m, right=right, y=0, highM=high, wideM=wide, everyS=round(max(every, 2 * math.sqrt(2 * high / 7.5) + 1.2), 1), phase=round(phase % 1, 2), form='shatter', **o)


def apply(S, api):
    W, put, pinned = api['way'], api['put'], api['pinned']; L = Land(W); R = random.Random(812); S['kits'] = S['kits'] + ['models/atlantic/coast.json']; old = S['place']; P = []; B = []; n = 0; strike = lambda: round(135 + R.uniform(-20, 20))
    # the old faceted rocks and the white spikes of the old seas give way to ice-worn backs and moving water, where they stood
    kind = re.compile(r'no_(skjerrockb?|brenning)$')
    for p in old:
        if not kind.match(p['asset']): P.append(p); continue
        r, m, side, _ = (float(v[0]) for v in W.near(p['lat'], p['lon'])); off = r * side
        if 19380 < m < 19790 and r < 60 or r < 34 or L.at(p['lat'], p['lon']) > .4: continue
        big = p['asset'] == 'no_skjerrock' and r > 60; n += 1; k = 'at_wornrocka' if big and n % 2 else 'at_wornrockb' if big or n % 3 == 0 and r > 60 else 'at_wornrockc'
        P.append(pinned(k, p['lat'], p['lon'], strike(), yAbs=-.35, scale=round(R.uniform(.7, 1.15) if r > 60 else R.uniform(.55, .85), 2)))
        if r < 230 and (p['asset'] == 'no_brenning' or n % 3 == 0): h = R.uniform(7, 15) * (1 if r > 60 else .8); B.append(burst(round(m), round(off - 5), round(h), round(h * .7), R.uniform(7.5, 11), n * .381, puffs=70, sizeM=round(1.5 + h / 9, 1)))
    # the lighthouse on a rock of its own
    fyr = next(p for p in P if p['asset'] == 'no_fyr'); P.append(pinned('at_wornrockd', fyr['lat'], fyr['lon'], 135, yAbs=-.4, scale=1)); fyr['yAbs'] = 5.8
    S['place'] = P
    # seas over the low bridges: up beside the rails, blown across
    for i, (m, r, h) in enumerate(((16872, -15, 11), (16935, -17, 14), (16968, 16, 8), (18842, -16, 12), (18905, -18, 15), (18962, -15, 12), (19008, 17, 8), (19075, -15, 13), (19118, -17, 15), (21318, -15, 10), (21352, -17, 12), (21560, -16, 9), (21700, -17, 11), (17030, -34, 12), (18040, -46, 13), (18330, -52, 14), (18560, -60, 13))): B.append(burst(m, r, h, round(h * .75), 7.6 + (i * .618 % 1) * 3, i * .271, puffs=170, sizeM=round(1.2 + h / 12, 1), gust=[2.2, -1.2]))
    # the set piece: the great wave at the great bridge, both sides of it as one climbs, over the rail at the top
    # (one sea running along the bridge on its far side, white behind the girder as one comes up to it and high over the rail as one crosses; half a turn later a lesser one on the near side)
    for i, (m, r, h, w) in enumerate(((19436, 20, 30, 14), (19480, 22, 46, 18), (19526, 24, 58, 22), (19566, 32, 64, 26), (19608, 32, 62, 25), (19652, 24, 54, 21), (19700, 22, 40, 17))): B.append(burst(m, r, h, w, 12.6, 1 - .062 * i, puffs=380, sizeM=round(1.8 + h / 22, 1), gust=[2.4, -1.4]))
    for i, (m, r, h, w) in enumerate(((19606, -34, 40, 18), (19650, -22, 44, 17), (19700, -21, 32, 14))): B.append(burst(m, r, h, w, 12.6, .52 - .062 * i, puffs=300, sizeM=round(1.8 + h / 22, 1), gust=[2.4, -1.4]))
    S['swellBursts'] = B; S['shoreRocks'] = {'color': '#66655f', 'wet': '#2b2d27', 'share': .55, 'low': .55}
    for m, r, k, s in ((19478, -30, 'at_wornrockc', .9), (19522, -34, 'at_wornrockb', .8), (19580, -52, 'at_wornrocka', .8), (19648, -35, 'at_wornrockb', .75), (19530, 33, 'at_wornrockc', 1), (19700, -33, 'at_wornrockc', .9)): la, lo = W.at(m, r); P.append(pinned(k, la, lo, strike(), yAbs=-.3, scale=s))
    # harbours where the inlets come nearest: a pier with its shore end on the bank, boathouses beside it, a boat at its berth
    def harbour(m, side, houses, boat=True):
        r = L.shore(m, side, 1.9); la, lo = W.at(m, side * (r + 11)); q = W.at(m, side * r); out = math.degrees(math.atan2((lo - q[1]) * W.kx, (la - q[0]) * 111319)) % 360
        P.append(pinned('at_pier', la, lo, out + 180, yAbs=0, clearM=5)); P.extend(put(a, m + d, 'right' if side > 0 else 'left', round((L.shore(m + d, side, 1.2) or r) - 7, 1), rot=rt, clearM=8, unlessBuilt=4) for a, d, rt in houses)
        if boat: b = W.at(m + 7.5, side * (r + 21)); A.append(dict(asset='at_boat', kind='boat', lat=b[0], lon=b[1], headDeg=round(out + 180), heaveM=.28, pitchDeg=2, rollDeg=3.5, everyS=4.6, phase=.3))
    A = []; T = -90
    harbour(3322, -1, (('no_naustrad', -62, T), ('no_naustrad', 38, T))); harbour(4862, -1, (('no_naustrad', 36, T),)); harbour(10650, -1, (('no_naustrad', -38, T), ('no_sjohus', 34, T)))
    # racks of cod by the road, where the wind gets at them
    P += [put('at_rack', m + 16.4 * i, sd, l, facing='along', rot=90, clearM=5, unlessBuilt=6) for m, sd, l, k in ((1240, 'left', 15, 2), (3235, 'left', 15, 1), (6240, 'left', 15, 2), (8120, 'left', 15, 2), (9860, 'right', 14, 2), (11200, 'left', 16, 1), (13620, 'right', 15, 2), (15440, 'right', 14, 1), (17240, 'right', 15, 1), (22520, 'left', 15, 2)) for i in range(k)]
    P += [put('at_cairn', m, sd, l, clearM=3, scale=s) for m, sd, l, s in ((13030, 'left', 26, 1.3), (13900, 'left', 34, 1.5), (14560, 'left', 24, 1.2), (17480, 'left', 22, 1.3), (20180, 'left', 40, 1.6))]
    # the first beach: boats drawn up on the sand across the road, a boathouse, cod in the wind behind them
    P += [put('no_robat', m, 'right', l, facing='along', rot=r, clearM=3, unlessBuilt=2) for m, l, r in ((1668, 13, 70), (1674, 16, 82), (1681, 12.5, 64), (1716, 14, 105), (1723, 17.5, 96))] + [put('at_rack', m, 'right', l, facing='along', rot=78, clearM=5, unlessBuilt=5) for m, l in ((1692, 27), (1709, 30))] + [put('no_naustrad', 1752, 'right', 27, rot=20, clearM=9, unlessBuilt=6), put('no_naustrad', 1640, 'right', 30, rot=-24, clearM=9, unlessBuilt=6)]
    P += [pinned('at_wornrockc', *W.at(m, r), strike(), yAbs=round(L.height(m, r) - .8, 2), scale=k) for m, r, k in ((1790, 19, .5), (1735, 40, .6), (1650, 15, .34))]
    # a cormorant drying its wings on a post, twice
    P += [put('at_eagle', m, sd, l, rot=t, clearM=1.5, scale=1.25) for m, sd, l, t in ((15760, 'right', 9, 20), (18420, 'left', 7.2, 0))]
    # wind turbines along the bare ridge, turning hard: the gale to be seen from km 11 on
    for i, (m, r) in enumerate(((12180, -330), (12640, -395), (13120, -430), (13620, -410), (14130, -440))):
        la, lo = W.at(m, r); h = L.at(la, lo); P.append(pinned('at_mast', la, lo, 250, yAbs=round(h, 1), clearM=5)); q = math.radians(250); A.append(dict(asset='at_rotor', kind='rotor', lat=round(la + math.cos(q) * 4.2 / 111319, 6), lon=round(lo + math.sin(q) * 4.2 / W.kx, 6), y=round(h + 67.2, 1), headDeg=250, rpm=15 + i % 3, phase=round(i * .13, 2)))
    # out in the seas
    far = lambda m, r: dict(zip(('lat', 'lon'), W.at(m, r)))
    A += [dict(asset='at_boat', kind='boat', **far(m, r), headDeg=h, scale=1.25, heaveM=v, pitchDeg=11, rollDeg=9, everyS=5.4, goM=40, phase=f) for m, r, h, v, f in ((8650, -720, 255, 1.7, .1), (17420, -190, 262, 2, .4), (18760, 170, 70, 1.4, .8), (20060, 150, 80, 1.3, .55), (22980, -170, 240, 1.6, .25))]
    A += [dict(asset='at_orca', kind='surface', **far(18470 + d, r), headDeg=62, scale=1.35, everyS=e, upS=4.4, goM=26, phase=f) for d, r, e, f in ((0, -84, 9, 0), (14, -93, 9.6, .22), (-12, -100, 10.4, .5), (24, -80, 11, .75))]
    A += [dict(kind='lamp', lat=fyr['lat'], lon=fyr['lon'], y=round(fyr['yAbs'] + 12.4, 1), everyS=5, sizeM=11)]
    S['afloat'] = A
    # the grey flats beside the road are rock, not sand: low worn backs lying across them
    for m in range(16900, 23340, 21):
        for sd in (1, -1):
            for l0 in (11, 26, 44):
                l = l0 + R.uniform(0, 14); h = L.height(m, sd * l); k = R.uniform(.34, .62) if l0 > 11 else R.uniform(.24, .36)
                if not .15 < h < 2.6 or 19385 < m < 19785 or any(b['fromM'] - 8 < m < b['toM'] + 8 for b in S['bridges']) or R.random() < .42 or l < 5 + 13 * k + 3 or 17090 < m < 17200 and sd > 0: continue
                la, lo = W.at(m + R.uniform(-6, 6), sd * l); P.append(pinned(R.choice(('at_wornrocka', 'at_wornrockb', 'at_wornrockc')), la, lo, strike(), yAbs=round(h - .75, 2), scale=round(k, 2)))
    # the causeway's flanks, km 21.4 to 21.7: boulders tipped along the water, weed-dark at their feet, not a bare strip
    for m in range(21400, 21760, 4):
        for sd in (1, -1):
            k = round(.12 + .26 * R.random() ** 2, 2); l = 5.4 + 15.2 * k + R.uniform(0, 6); h = L.height(m, sd * l)
            if h > .1: la, lo = W.at(m + R.uniform(-3, 3), sd * l); P.append(pinned('at_wornrockc' if m % 2 else 'at_wornrockb', la, lo, R.randrange(180), yAbs=round(h - .12, 2), scale=k))
    # Eldhusøya's floating path: round the knoll at the height of its foot, not over it on stilts
    S['place'] = [p for p in P if p['asset'] != 'no_svevesti'] + api['path']([(20505, 15), (20540, 29), (20572, 60), (20610, 104), (20655, 116), (20700, 121), (20738, 112)], lambda m, r: L.height(m, r))
    finish(S, api, L)


def finish(S, api, L):
    """What one looks back at from the line: the low sun over the skerries, the light on its rock, seas breaking round it."""
    W = api['way']; END = api['END']; la0, lo0 = W.at(END - 24); see = lambda brg, d: (round(la0 + math.cos(math.radians(brg)) * d / 111319, 6), round(lo0 + math.sin(math.radians(brg)) * d / W.kx, 6)); P = S['place']; pin = api['pinned']
    S['finishView'].update(bearingDeg=248, side='right', liftM=8, pushM=6, pitchDeg=-1, coastM=24); S['raceDay']['tentSide'] = 'left'
    b, d = 241, 215; la, lo = see(b, d); P += [pin('at_wornrockd', la, lo, 140, yAbs=-.5, scale=1.1), pin('no_fyr', la, lo, (b + 180) % 360, yAbs=6.4, scale=1.5)]
    P += [pin(k, *see(b2, d2), t, yAbs=-.35, scale=s) for k, b2, d2, t, s in (('at_wornrocka', 229, 190, 130, .9), ('at_wornrockb', 256, 200, 120, 1), ('at_wornrockc', 234, 150, 150, .9), ('at_wornrocka', 264, 300, 135, 1.1), ('at_wornrockb', 220, 310, 140, 1.2))]
    def right(la, lo): r, m, s, _ = W.near(la, lo); return round(float(m[0])), round(float(r[0] * s[0]))
    for i, (b2, d2, h) in enumerate(((236, 206, 20), (245, 210, 15), (229, 176, 12), (257, 190, 13), (222, 300, 18))): m, r = right(*see(b2, d2)); S['swellBursts'].append(burst(m, r, h, round(h * .8), 8 + i * .6, i * .29, puffs=170, sizeM=round(1.5 + h / 12, 1), gust=[2, -1]))
    S['afloat'] += [dict(kind='lamp', lat=la, lon=lo, y=round(6.4 + 12.4 * 1.5, 1), everyS=6, sizeM=9, phase=.5), dict(asset='at_boat', kind='boat', **dict(zip(('lat', 'lon'), see(250, 150))), headDeg=210, scale=1.1, heaveM=1.2, pitchDeg=9, rollDeg=7, everyS=5, goM=18, phase=.2)]
