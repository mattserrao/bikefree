"""What stands beside the road, from the crowd before Skógafoss to the beach of Vík: turf farm, farms, bridge, boulders, the lost aeroplane, lupins, lighthouse, the town and its church."""
import math, random
from vik import land, plan, way as W
from vik.squeeze import ll, LAT0, LON0, KX, KY

BRIDGE = (5506, 5602)      # over the Jökulsá, by the ride's metres
WRECK = (6260, 33)
spot = lambda x, y: (lambda r, m, s, _: (float(m[0]), 'left' if s[0] < 0 else 'right', float(r[0])))(*W.near(*(float(v) for v in ll(x, y))))
ROWS = [((-150, 330), (420, 292), 31, 0), ((-120, 392), (470, 356), 32, 1), ((-40, 452), (420, 425), 36, 0), ((60, 520), (460, 500), 42, 1), ((-190, 205), (470, 128), 32, 0), ((-120, 140), (500, 58), 38, 1), ((760, 250), (1180, 215), 32, 0), ((745, 165), (1200, 120), 34, 1), ((800, 60), (1180, 20), 42, 0), ((820, 330), (1160, 300), 36, 1)]
# the lanes of the town: between its rows, and down to the main street
LANES = [((-140, 361), (445, 324)), ((-80, 422), (445, 390)), ((10, 486), (440, 462)), ((-60, 440), (-90, 262)), ((180, 480), (150, 240)), ((-160, 172), (485, 93)), ((60, 150), (75, 240)), ((330, 112), (345, 212)), ((690, 208), (1190, 168)), ((780, 112), (1190, 70)), ((800, 290), (1170, 258)), ((980, 285), (965, 80)), ((585, 300), (622, 330)), ((520, 215), (585, 300))]


def town():
    """Vík's low houses, by hand and by rule: rows along two lanes, none before the church or the sea"""
    rg = random.Random(7); out = []; R = land.road_line(); cx, cy = plan.CHURCH[:2]
    for (x0, y0), (x1, y1), every, odd in ROWS:
        L = math.hypot(x1 - x0, y1 - y0); n = int(L / every)
        for i in range(n + 1):
            t = (i + .5 * odd) / n if n else 0; x, y = x0 + (x1 - x0) * t + rg.uniform(-7, 7), y0 + (y1 - y0) * t + rg.uniform(-5, 5); r = float(R.near(x, y)[0])
            if t > 1 or r < 34 or math.hypot(x - cx, y - cy) < 106: continue
            # the way to the church, seen from the road; the way to the sea from the last bend
            if any(abs((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / math.hypot(cx - ax, cy - ay) < 13 and 0 < (x - ax) * (cx - ax) + (y - ay) * (cy - ay) < (cx - ax) ** 2 + (cy - ay) ** 2 for ax, ay in ((150, 236), (290, 222), (420, 214))): continue
            if 560 < x < 760 and y < 190: continue
            out.append((x, y, rg.choice(('ih_hus', 'ih_hus', 'ih_steinhus', 'ih_steinhus', 'ih_tvilyft', 'ih_sumarhus', 'ih_steinhus'))))
    return out


def apply(S, api):
    put, at, along, END, R, IS, DYR = (api[k] for k in ('put', 'at', 'along', 'END', 'R', 'IS', 'DYR')); P = S['place']; rg = random.Random(2040)
    S['kits'] = ['models/nextregions/island.json', 'models/island/land.json', 'models/vik/things.json']; reach = S['placeReachM'] = {'is_torfkirkja': 1500, 'is_torfbaer': 1500, 'is_bru': 900, 'is_stolpi': 900, 'vk_kirkja': 6000, 'il_viti': 4000, 'vk_flugvel': 2500, 'is_grettistak_rock': 1500, 'is_klettur': 2200, 'is_kletturb': 2200, 'is_bekkur': 260, 'is_fani': 1200, 'is_steinmann': 420, 'vk_snura': 300, 'vk_reki': 260, 'vk_grindverk': 420, 'vk_rett': 1200, 'vk_hlid': 420}
    abs_ = lambda a, x, y, h, yaw, **o: {'asset': a, 'lat': round(float(ll(x, y)[0]), 6), 'lon': round(float(ll(x, y)[1]), 6), 'rot': round(-yaw % 360, 1), 'pinned': True, 'overRoad': True, 'yAbs': round(h, 2), 'clearM': 6, 'keep': True, **o}      # (yaw: the compass way its front looks)
    rock = lambda *Q: [put('is_grettistak_rock', m, s, l, scale=k, rot=r, clearM=0, keep=True) for m, s, l, k, r in Q]
    # the bridge over the Jökulsá
    a, b = BRIDGE; n = round((b - a) / 4); P += [{**put('is_bru', round(a + (b - a) * (k + .5) / n, 2), 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'lean': True, 'roadYM': 0} for k in range(n)] + [{**put('is_stolpi', a + (b - a) * k / 3, 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'roadYM': 0} for k in (.75, 1.5, 2.25)]
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': 'Jökulsá', 'style': 'placed', 'halfM': 5}]
    # Skógar: cars by the pool, the turf farm and its church across from the cliffs, washing in the wind, horses behind a fence
    cars = [(596, 'right'), (606, 'right'), (616, 'right'), (628, 'right'), (4212, 'right'), (4222, 'right'), (4236, 'right'), (6330, 'right'), (6341, 'right'), (10920, 'right'), (10932, 'right'), (10950, 'right')]
    P += [put(('is_auto', 'is_ute', 'is_bilb')[i % 3], m, s, 14.5, facing='along', rot=0 if s == 'right' else 180, clearM=2, unlessBuilt=0) for i, (m, s) in enumerate(cars)]
    P += [put('is_torfbaer', 1130, 'right', 31, clearM=14, keep=True), put('is_torfkirkja', 1062, 'right', 30, clearM=9, keep=True), put('is_hlada', 1190, 'right', 28, clearM=7, keep=True), put('is_hlada', 1222, 'right', 33, clearM=7, keep=True, rot=12), put('vk_snura', 1164, 'right', 21, clearM=2, keep=True, rot=10)]
    P += [put('vk_grindverk', 1262 + 9 * k, 'right', 13, clearM=0, keep=True) for k in range(38) if k != 12] + [put('vk_hlid', 1262 + 9 * 12, 'right', 13, clearM=0, keep=True)]
    P += rock((760, 'left', 30, 1.0, 20), (930, 'left', 24, .8, 130), (1700, 'left', 26, 1.2, 60), (1762, 'left', 20, .7, 200), (1845, 'left', 32, 1.4, 300), (2262, 'left', 20, .8, 20), (3330, 'left', 28, 1.1, 90), (4690, 'right', 22, 1.2, 40), (4850, 'left', 25, 1.5, 200), (5060, 'right', 30, 1.0, 310), (6760, 'left', 26, 1.1, 40), (12380, 'left', 23, 1.1, 200))
    P += [put('is_bekkur', m, s, l, rot=r, clearM=1, keep=True) for m, s, l, r in ((640, 'left', 13, 8), (652, 'left', 14, -10), (4250, 'left', 13, 6), (10970, 'right', 13.5, 10), (10982, 'right', 14, -8))] + [put('is_fani', m, s, 11.5, rot=90, clearM=1, keep=True) for m, s in ((582, 'right'), (10905, 'right'), (END - 330, 'left'))]
    P += at('is_steinmann', (4560, 'left', 9), (4900, 'right', 9), (5260, 'left', 10), (5760, 'right', 9), (6420, 'left', 9), (6640, 'right', 10), (15240, 'right', 10), clear=2) + at('il_varda', (13570, 'left', 10), clear=2)
    P += [put(q, m, s, l, scale=k, rot=r, clearM=6, keep=True) for q, m, s, l, k, r in (('is_klettur', 5140, 'left', 62, 1.6, 0), ('is_kletturb', 5205, 'left', 40, 1.0, 60))]
    P.append(put('vk_flugvel', WRECK[0], 'right', WRECK[1], rot=28, scale=1.25, clearM=0, keep=True))
    P += at('il_skilti', (560, 'right', 7), (4180, 'left', 7), (6360, 'right', 7), (10880, 'right', 7), clear=2)
    # farms
    H = S['homes']; H['map'] = False
    F = [('ih_gisti', 300, 'right', 40), ('ih_hus', 372, 'right', 52), ('ih_fjos', 2700, 'left', 64), ('ih_hus', 2760, 'left', 46), ('ih_skemma', 2650, 'left', 70), ('ih_hus', 3080, 'right', 34), ('ih_fjos', 3140, 'right', 50), ('ih_tvilyft', 3500, 'right', 40), ('ih_fjos', 3440, 'right', 60),
         ('ih_fjos', 7010, 'left', 48), ('ih_hus', 7070, 'left', 30), ('ih_kirkja', 7150, 'left', 40), ('ih_hus', 7420, 'right', 44), ('ih_fjos', 7480, 'right', 64), ('ih_skemma', 7540, 'right', 58), ('ih_tvilyft', 8080, 'left', 32), ('ih_fjos', 8150, 'left', 52), ('ih_hus', 9060, 'left', 40), ('ih_fjos', 9120, 'left', 60), ('ih_hus', 9130, 'right', 46),
         ('ih_sjoppa', 11010, 'right', 27), ('ih_sumarhus', 13690, 'left', 74), ('ih_sumarhus', 13716, 'left', 80), ('ih_sumarhus', 13742, 'left', 86), ('ih_hus', 13330, 'right', 17), ('ih_fjos', 13385, 'right', 24), ('ih_tvilyft', 13240, 'left', 26), ('ih_hus', 12880, 'left', 36), ('ih_fjos', 12820, 'left', 54), ('ih_sumarhus', 19060, 'left', 40), ('ih_hus', 19140, 'left', 34), ('ih_gisti', 19230, 'left', 30), ('ih_steinhus', 19270, 'right', 30)]
    H['place'] = [{'asset': a, 'atM': m, 'side': s, 'offM': o} for a, m, s, o in F]
    for x, y, a in town(): m, s, r = spot(x, y); H['place'].append({'asset': a, 'atM': round(m, 1), 'side': s, 'offM': round(r - 4, 1), 'turn': rg.choice((0, 0, 0, 180))})
    H['villages'] = [{'fromM': 19420, 'toM': 20110, 'setbackM': 11, 'sides': ['right'], 'centre': ['ih_sjoppa', 'ih_gisti'], 'houses': ['ih_hus', 'ih_steinhus', 'ih_tvilyft', 'ih_hus', 'ih_lina', 'ih_sumarhus']}, {'fromM': 19330, 'toM': 19760, 'setbackM': 11, 'sides': ['left'], 'houses': ['ih_hus', 'ih_steinhus', 'ih_hus', 'ih_tvilyft', 'ih_sumarhus']}]
    H['fields'] = [{'fromM': a, 'toM': b, 'side': s, 'offM': [14, 90], 'asset': ['fm_rullur']} for a, b, s in ((880, 1010, 'right'), (2460, 2640, 'right'), (2560, 2900, 'left'), (3000, 3300, 'right'), (3420, 3700, 'right'), (6950, 7350, 'left'), (7950, 8300, 'left'), (8900, 9300, 'right'), (12760, 13000, 'left'))]
    # lupins round Pétursey and on the way out of the sands
    for a, b, s, rows in ((7560, 8020, 'right', 5), (7620, 7920, 'left', 4), (8260, 8620, 'left', 5), (8300, 8640, 'right', 4), (6800, 6960, 'right', 3)):
        for l, every in ((8.8, 11), (13, 12), (19, 14), (27, 17), (38, 22))[:rows]:
            m = a + rg.uniform(0, every)
            while m < b:
                if rg.random() < .9 and min(m - a, b - m) > l * rg.uniform(.2, 1.4): P.append(put('is_lupina', round(m, 1), s, round(max(9.9, l + rg.uniform(-2, 2) * l / 14), 1), scale=round(rg.uniform(.9, 1.35), 2), rot=rg.randint(-14, 14), clearM=0, lean=True, unlessBuilt=2))
                m += every
    P += [put('vk_rett', 8840, 'left', 37, clearM=0, keep=True)] + [put('vk_grindverk', 9190 + 9 * k, 'right', 9.6, scale=1.15, clearM=0, keep=True) for k in range(30) if k != 9] + [put('vk_hlid', 9271, 'right', 9.6, clearM=0, keep=True)]
    # Dyrhólaey's lighthouse, the church on its hill, wood the sea brought
    hs = land_height(); q = (-5262, 2800); P.append(abs_('il_viti', *q, hs(*q) - .3, 0, scale=1.15)); cx, cy = plan.CHURCH[:2]; P.append(abs_('vk_kirkja', cx, cy, hs(cx, cy) - .2, 232, scale=1.12))
    # up Reynisfjall: old turf barns, basalt that stands out of the hill, stones that came down, cairns to the top
    P += [put('is_hlada', 13880, 'left', 17, clearM=6, keep=True, y=-.8), put('is_hlada', 13902, 'left', 19, clearM=6, keep=True, rot=-10, y=-.8), put('vk_snura', 13360, 'right', 13, clearM=1, keep=True)]
    P += rock((14190, 'right', 17, 1.3, 30), (14960, 'right', 17, 1.2, 250), (13650, 'left', 15, .75, 40), (14340, 'right', 17, .9, 200), (14420, 'right', 16, .7, 100), (14790, 'right', 15, 1.0, 20), (15110, 'left', 15, .8, 280)) + at('is_steinmann', (14060, 'right', 9), (14700, 'left', 9), (14880, 'left', 10), (15060, 'right', 9), (15170, 'left', 9), clear=2) + [put('is_bekkur', 14640, 'right', 11.5, clearM=1, keep=True), put('is_fani', 15262, 'left', 11.5, rot=90, clearM=1, keep=True)]
    P += [put('vk_reki', m, s, l, rot=r, clearM=0, keep=True) for m, s, l, r in ((11620, 'right', 44, 20), (11760, 'right', 52, 70), (12050, 'right', 40, 140), (END - 46, 'left', 26, 30), (END - 20, 'right', 24, 110))]
    # the road ends on the black beach: great stones across it
    for b in S['boards']: b['front'] = True
    S['boards'] += [{**next(b for b in S['boards'] if b['kind'] == 'town'), 'atM': m, 'title': n} for m, n in ((4120, 'Sólheimajökull'), (6900, 'Pétursey'))]; S['boards'].sort(key=lambda b: b['atM'])
    S['noGantryM'] = [2120, 5540, 550, {'start': 550}, {'start': 2120}, {'start': 5540}]
    S['paving'] = [{'fromM': 0, 'toM': 200, 'reachM': 9, 'color': '#5c5a55', 'pattern': 'slab'}]
    S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'bearingDeg': 203, 'side': 'left', 'pushM': 30, 'liftM': 5, 'pitchDeg': 1}


def land_height():
    """the baked ground at a place of plan.py's map"""
    from vik.rock_kit import heights
    import numpy as np
    h = heights(); return lambda x, y: float(h(np.array([float(x)]), np.array([float(y)]))[0])
