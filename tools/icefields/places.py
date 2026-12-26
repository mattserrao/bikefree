"""What stands beside the road, from Lake Louise's station to the deck over Peyto Lake, and what of it is meant to be found."""
import math, random
from icefields import land, plan, way as W
from icefields.base import BURN
from icefields.squeeze import LAT0, LON0, KX, KY, ll

LODGE = 19010; HELEN = 11130; TOWER = 4060; BAY_H, BAY_C, BAY_B = 6930, 14205, 17240      # the lay-bys over Hector Lake, under the Crowfoot, on the bank over Bow Lake


def apply(S, api):
    put, END = api['put'], W.END; P = S['place']; rg = random.Random(1932); S['kits'] = ['models/icefields/park.json', 'models/icefields/train.json', 'models/newfive/canada.json']; R = S['placeReachM']; R.update(ic_lodge=6000, ic_station=1500, ic_lookout=3500, ic_deck=1500, ic_bridge=900, ic_crib=700, ic_cabin=1200, ic_boathouse=1800, ic_jetty=1200, ic_wornrocka=700, ic_wornrockb=1300, ic_charred=360, ic_charredb=360, ic_jackleg=420, ic_beaver=500, ca_scaune=500, ca_canoe=400, ic_canoe=700, ic_picnic=300, ic_panel=260, ca_cos=260, ca_semn=500)
    add = lambda a, m, s, l, **o: P.append(put(a, m, s, l, **{'clearM': 2, 'keep': True, **o}))
    # Lake Louise: the station, red-roofed cabins, rail fences
    add('ic_station', 330, 'right', 29, clearM=10)
    S['linesideTrain'] = {'fromM': 90, 'toM': 1470, 'side': 'right', 'lat': 16.2, 'inM': 170, 'outM': 330, 'inLat': 60, 'outLat': 92, 'gaugeM': 1.24, 'setOutM': 262, 'standM': 352, 'leaveM': 1080, 'leadM': 70, 'maxMps': 16, 'cars': [['ic_loco', 9.6], ['ic_tender', 4.9], ['ic_coach', 11.4], ['ic_coach', 11.4], ['ic_coach', 11.4]], 'chimney': [0, 4.35, -3.55], 'rods': ['ic_rods', .24, .54], 'smoke': '#e9ecee', 'bed': '#8c877c', 'sleeper': '#4d4037', 'rail': '#8d8a86'}
    for m, s, l, r in ((150, 'left', 24, 6), (214, 'left', 31, -8), (292, 'left', 23, 4), (372, 'left', 29, -5), (520, 'right', 26, 8), (596, 'left', 24, -6), (690, 'right', 29, 5)): add('ic_cabin', m, s, l, rot=r, clearM=7)
    fence = lambda a, b, s, l: [add('ic_jackleg', m, s, l, facing='along', rot=90, clearM=1, lean=True) for m in [a + 6 * k for k in range(int((b - a) / 6))]]
    fence(560, 1010, 'left', 11); fence(560, 1000, 'right', 9.5)
    # Herbert Lake: a jetty with boats, red chairs at the water, a table
    add('ic_jetty', 1890, 'left', 23, clearM=0, roadYM=round(plan.HERBERT + .05 - W.ele(1890), 2)); add('ca_scaune', 1772, 'left', 10.5, rot=180); add('ic_canoe', 1838, 'left', 12, rot=70); add('ic_picnic', 1700, 'right', 11, rot=20); add('ic_panel', 1636, 'left', 9)
    # the burn: a fire lookout above it, trunks the fire felled
    add('ic_lookout', TOWER, 'right', 30, clearM=8)
    m = BURN[0] + 60
    while m < BURN[1] - 60: s = rg.choice(('left', 'right')); mm, l = W.level(round(m), s, 10.5, 4.5, 13, 9); add(rg.choice(('ic_charred', 'ic_charredb')), mm, s, l, rot=rg.randrange(360), lean=True, y=round(.35 + W.sink(mm, s, l, 3), 2)); m += rg.uniform(48, 120)
    # the three lay-bys
    S['lookouts'] = [{'atM': m, 'side': 'inland', 'widthM': 9, 'lengthM': n, 'style': 'gravel', 'color': '#8f897c', 'benches': False} for m, n in ((BAY_H, 46), (BAY_C, 40), (BAY_B, 52))]
    for m in (BAY_H, BAY_C, BAY_B): add('ic_panel', m - 12, 'left', 13.4, roadYM=0); add('ca_cos', m + 17, 'left', 12.6, roadYM=0); add('ic_picnic', m + 11, 'left', 9.6, rot=20, roadYM=0); [add('ic_wornrocka', m + e * (S['lookouts'][0]['lengthM'] / 2 + 2 + j % 2), 'left', 7.6 + 2.2 * j, scale=.55 + .2 * (j % 3), rot=97 * j, clearM=0) for e in (-1, 1) for j in range(3)]
    add('ca_scaune', BAY_B + 4, 'left', 12.4, rot=180, roadYM=0); add('ca_scaune', BAY_H + 4, 'left', 12.4, rot=180, roadYM=0)
    # Mosquito Creek's timber bridge
    q = plan.MOSQUITO; a, b = q['at'] - 16, q['at'] + 16
    for k in range(4): P.append({**put('ic_bridge', a + 4 + 8 * k, 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'lean': True, 'roadYM': 0})
    for m in (a + 1, b - 1): P.append({**put('ic_crib', m, 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'roadYM': 0})
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': 'Mosquito Creek', 'style': 'placed', 'halfM': 5}]
    # a warden's cabin by the river, another at the meadow's edge, both with their fences
    add('ca_cabana', 9760, 'right', 19, clearM=8); add('ic_cabin', 11620, 'right', 25, clearM=7, rot=-8); fence(11560, 11700, 'right', 13); fence(12010, 12480, 'right', 10.5)
    add('ic_beaver', 13040, 'left', 78, roadYM=round(plan.POND - .1 - W.ele(13040), 2), clearM=0)
    # a hikers' hut among the larches, its table and trail panel
    add('ic_cabin', 21820, 'right', 25, clearM=8, rot=-7); add('ic_picnic', 21796, 'right', 15, rot=15); add('ic_panel', 21770, 'right', 10); fence(21720, 21880, 'right', 12)
    # the lodge, its boathouse and jetty, canoes on the grass
    add('ic_lodge', LODGE, 'left', 37, clearM=18, scale=1.22); add('ic_boathouse', 18640, 'left', 47, clearM=4, roadYM=round(plan.BOW + .9 - W.ele(18640), 2)); add('ic_jetty', 18560, 'left', 50, clearM=0, roadYM=round(plan.BOW + .1 - W.ele(18560), 2)); [add('ic_canoe', 18735 + 5 * k, 'left', 16 + (k % 2), rot=84, clearM=1, lean=True) for k in range(4)]
    add('ic_cabin', 19150, 'left', 27, clearM=7, rot=6); add('ic_cabin', 19230, 'right', 27, clearM=7, rot=-6); add('ic_cabin', 18930, 'right', 25, clearM=7); add('ca_scaune', 18762, 'left', 15, rot=180); add('ic_picnic', 18770, 'left', 14, rot=15)
    # the finish: a deck over the drop
    add('ic_deck', END - 26, 'left', 15.5, clearM=3, roadYM=.15); add('ca_scaune', END - 52, 'left', 12, rot=180)
    # boulders the ice left: one large thing every few hundred metres where nothing else stands
    for m, s, l, k, a in ((1230, 'right', 14, 1.1, 'b'), (2480, 'right', 15, 1.3, 'b'), (5420, 'right', 15, 1.5, 'b'), (5860, 'left', 16, 1.2, 'b'), (6240, 'right', 14, 1.6, 'b'), (7420, 'right', 15, 1.4, 'b'), (7860, 'left', 17, 1.7, 'b'), (8330, 'right', 14, 1.2, 'b'), (8660, 'left', 17, 1.0, 'b'), (9420, 'right', 15, 1.5, 'b'), (10380, 'left', 16, 1.4, 'b'), (10900, 'left', 16, 1.5, 'b'), (11350, 'left', 17, 1.6, 'b'),
                          (12200, 'left', 19, 1.9, 'b'), (13480, 'right', 16, 1.6, 'b'), (13760, 'left', 19, 2.1, 'b'), (14020, 'right', 15, 1.5, 'b'), (14480, 'left', 18, 2.2, 'b'), (14620, 'right', 15, 1.3, 'b'), (14960, 'left', 17, 1.6, 'b'), (15300, 'right', 16, 1.9, 'b'), (15820, 'right', 15, 1.4, 'b'), (16330, 'right', 17, 2.1, 'b'), (16840, 'right', 15, 1.3, 'b'), (17560, 'right', 16, 1.8, 'b'), (18040, 'right', 15, 1.5, 'b'), (18420, 'right', 17, 1.7, 'b'),
                          (19620, 'left', 16, 1.4, 'b'), (20060, 'right', 17, 2.0, 'b'), (20480, 'left', 17, 1.6, 'b'), (20900, 'right', 15, 1.3, 'b'), (22120, 'left', 16, 1.8, 'b'), (22560, 'right', 17, 1.9, 'b'), (22960, 'left', 15, 1.4, 'b'), (23360, 'right', 16, 1.7, 'b')):
        l = max(l, 7.6 + 2.9 * k + 2.0); m, l = W.level(m, s, round(l, 1), 3.2 * k, 78, 12); add('ic_wornrock' + a, m, s, round(l, 1), scale=k, rot=rg.randrange(360), clearM=0, lean=False, y=W.sink(m, s, l, 2.4 * k)); m2, l2 = W.level(round(m + rg.uniform(7, 13)), s, round(l + rg.uniform(-1.5, 3), 1), 1.2, 0, 6); add('ic_wornrocka', m2, s, l2, scale=round(rg.uniform(.6, 1.1), 2), rot=rg.randrange(360), clearM=0, y=W.sink(m2, s, l2, .9))
    # an outfitter's camp by the road, his horses beside it
    add('ic_camp', 5750, 'right', 17, clearM=7, scale=1.3); add('ic_camp', 19704, 'right', 19, clearM=7, scale=1.3); fence(19640, 19790, 'right', 9.5); fence(9700, 9840, 'right', 10); [add('ca_scaune', 20440 + e, 'left', 11.6, rot=180) for e in (-5, 5)]; add('ic_panel', 20426, 'left', 9.5)
    # erratics: three great blocks together; driftwood and stones by the creek's bridge
    for m, s, l, k in ((9982, 'left', 21, 2.5), (9994, 'left', 27, 1.7), (9972, 'left', 28, 1.4), (21068, 'left', 22, 3.0), (21084, 'left', 29, 2.0), (21056, 'left', 30, 1.6)): add('ic_wornrockb', m, s, l, scale=k, rot=rg.randrange(360), clearM=2, lean=False, y=W.sink(m, s, l, 2.4 * k))
    for m, s, l, k in ((9060, 'left', 13, 1.0), (9056, 'left', 19, .8), (9101, 'left', 14, 1.1), (9104, 'left', 20, .7), (9059, 'right', 13, .9), (9101, 'right', 14, 1.0), (9064, 'left', 27, .9), (9098, 'left', 30, .8)): add('ic_wornrocka', m, s, l, scale=k, rot=rg.randrange(360), clearM=0, y=W.sink(m, s, l, .9))
    [add('ic_charred', m, 'left', l, rot=r, clearM=0, lean=True, y=.25) for m, l, r in ((9048, 24, 30), (9112, 25, 140))]
    # rock by the road: the rib at km 10.6, the gap below Bow Summit; Helen Creek's fall
    cut = lambda a, b, side, hi, k: {'fromM': a, 'toM': b, 'side': side, 'color': '#77746d', 'color2': '#98948a', 'maxM': hi, 'minM': 1.6, 'footM': 7.6, 'backM': 9, 'bedM': .95, 'jointM': 4.2, 'deepM': 1.0, 'wet': .08, 'phone': .4, 'seed': k}
    (a, b), (c, d) = plan.CUT, plan.NOTCH; S['rockCuts'] = [cut(a + 30, b - 40, 'right', 13, 4), cut(c + 40, d - 20, 'left', 11, 5), cut(c + 20, d - 30, 'right', 11, 6)]
    q = plan.HELEN; z = W.ele(q['at']); la, lo = W.at(q['at'], q['off'] + 3); S['stepFalls'] = [{'name': 'Helen Creek', 'at': [la, lo], 'bearing': round((W.head(q['at']) - 90) % 360, 1), 'bedM': 1.9, 'jointM': 6.5, 'deepM': 1.1, 'seed': 8, 'color': '#66645e', 'color2': '#8f8b81', 'pool': '#4f8f92', 'foam': .85, 'foamM': 12, 'flood': .6,
        'line': [[-70, z + 32, 2.6, 9, 9, 0], [-24, z + 26.4, 3.2, 22, 22, 3], [-16, z + 25.6, 4.0, 34, 34, 5], [-13.6, z + 13.4, 5.0, 40, 40, 5], [-8, z + 12.6, 5.0, 40, 40, 5], [-5.6, z + .6, 6.2, 38, 38, 4], [3, z - .7, 5.4, 16, 16, 1], [9, z - 1.1, 3.6, 8, 8, 0], [14, z - 1.5, 2.4, 5, 5, 0]],
        'spray': [{'along': -4, 'y': z + 1.2, 'across': 0, 'wide': 12, 'n': 8, 'size': 4.2, 'rise': 6, 'rate': .09, 'thick': .06, 'drift': [3, 2]}, {'along': -11, 'y': z + 13.6, 'across': 0, 'wide': 8, 'n': 5, 'size': 3.0, 'rise': 4, 'rate': .09, 'thick': .05, 'drift': [2, 1]}]}]
    # rows by hand: black trunks through the burn, a golden avenue of larches below the summit, a grove by the tarn
    row = lambda a, b, l, e, sp, sd='both', gap=.3: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': sp, 'gap': gap, **({} if sd == 'both' else {'sides': sd})}
    a, b = BURN; S['treeRows'] = [row(a + 60, b - 60, l, e, ['cedar0', 'cedar1', 'cedar0'], gap=.34) for l, e in ((10.5, 17), (15.5, 13), (22, 12), (31, 13), (43, 15), (58, 18))] + [row(22140, 23140, l, e, ['larch0'], gap=g) for l, e, g in ((10.5, 11, .25), (16, 11, .3), (24, 12, .3), (34, 13, .35))] + [row(20290, 20400, l, 9, ['larch0'], 'left', .25) for l in (12, 18)] + [row(20700, 20860, l, 9, ['larch0'], 'left', .25) for l in (12, 19, 27)] + [row(19420, 19980, 13, 23, ['larch0', 'subfir0'], gap=.4)]
    # groves of spruce, fir and larch by the road on the mountain's side of the open valley, with meadow between them; the lakes' and the ice's side stays open
    gv = random.Random(77); high = ['larch0', 'subfir0', 'larch0', 'espruce0']; low = ['espruce0', 'subfir0', 'espruce1', 'larch0']
    for a, b, sides, sp in ((1480, 2700, ('right',), low), (6420, 9000, ('right',), low), (9240, 10380, ('right', 'left'), low), (11240, 11540, ('left',), low), (11760, 12420, ('right',), low), (12860, 13260, ('right',), high), (14000, 18500, ('right',), high), (19320, 21640, ('right', 'left'), high), (21900, 22100, ('left',), high), (23180, 23520, ('right', 'left'), high)):
        m, k = a, 0
        while m + 45 < b: n = gv.uniform(45, 95); S['treeRows'] += [row(round(m), round(min(b, m + n)), l, e, sp, sides[k % len(sides)], .3) for l, e in ((11, 13), (15.5, 12), (21, 13))]; m += n + gv.uniform(70, 150); k += 1
    # canoes out on the lakes
    S['afloat'] = [{'asset': 'ic_canoe', 'kind': 'boat', 'atM': m, 'right': r, 'headDeg': h, 'y': y - .02, 'heaveM': .03, 'pitchDeg': .4, 'rollDeg': .8, 'everyS': 6, 'goM': g, 'phase': (m * .137) % 1, 'scale': 1.25} for m, r, h, y, g in ((1980, -92, 330, plan.HERBERT, 14), (2100, -150, 60, plan.HERBERT, 10), (16700, -98, 320, plan.BOW, 26), (17420, -82, 140, plan.BOW, 22), (17820, -150, 300, plan.BOW, 30), (18300, -110, 330, plan.BOW, 24))]
    S['noGantryM'] = [1950, 4300, 18600, {'start': 1950}, {'start': 18600}, {'start': 16750}, 17750]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': 40} for a, b in ((1420, 2440), (6300, 7560), (7900, 10250), (10430, 10770), (11800, 13880), (15050, 18700), (18950, 19075), (20250, 20900), (23700, 24160))]; w = lambda n, m, right, h, wide: {'name': n, 'lat': W.at(m, right)[0], 'lon': W.at(m, right)[1], 'heightM': h, 'wideM': wide}
    p = lambda x, y: dict(zip(('lat', 'lon'), (round(float(v), 6) for v in ll(x, y))))
    S['sights'] = [{'name': 'The Crowfoot Glacier', **p(3030, -4470), 'topM': 2430, 'wideM': 900}, {'name': 'Bow Lake’s glacier', **p(-1700, -1150), 'topM': 2330, 'wideM': 1100}, {'name': 'The lodge on Bow Lake', 'lat': W.at(LODGE, -34)[0], 'lon': W.at(LODGE, -34)[1], 'heightM': 17, 'wideM': 54}]
