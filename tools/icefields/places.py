"""What stands beside the road, from Lake Louise's station to the deck over Peyto Lake, and what of it is meant to be found."""
import math, random
from icefields import land, plan, way as W
from icefields.base import BURN
from icefields.squeeze import LAT0, LON0, KX, KY, ll

LODGE = 19010; HELEN = 11130; TOWER = 4060; BAY_H, BAY_C, BAY_B = 6930, 14205, 17240      # the lay-bys over Hector Lake, under the Crowfoot, on the bank over Bow Lake


def apply(S, api):
    put, END = api['put'], W.END; P = S['place']; rg = random.Random(1932); S['kits'] = ['models/icefields/park.json', 'models/newfive/canada.json']; R = S['placeReachM']; R.update(ic_lodge=6000, ic_station=1500, ic_lookout=3500, ic_deck=1500, ic_bridge=900, ic_crib=700, ic_cabin=1200, ic_boathouse=1800, ic_jetty=1200, ic_wornrocka=700, ic_wornrockb=1300, ic_charred=360, ic_charredb=360, ic_jackleg=420, ic_beaver=500, ca_scaune=500, ca_canoe=400, ic_canoe=700, ic_picnic=300, ic_panel=260, ca_cos=260, ca_semn=500)
    add = lambda a, m, s, l, **o: P.append(put(a, m, s, l, **{'clearM': 2, 'keep': True, **o}))
    # Lake Louise: the station, red-roofed cabins, rail fences
    add('ic_station', 330, 'right', 27, clearM=10)
    for m, s, l, r in ((150, 'left', 24, 6), (214, 'left', 31, -8), (292, 'left', 23, 4), (372, 'left', 29, -5), (520, 'right', 26, 8), (596, 'left', 24, -6), (690, 'right', 29, 5)): add('ic_cabin', m, s, l, rot=r, clearM=7)
    fence = lambda a, b, s, l: [add('ic_jackleg', m, s, l, facing='along', rot=90, clearM=1, lean=True) for m in [a + 6 * k for k in range(int((b - a) / 6))]]
    fence(560, 1010, 'left', 11); fence(760, 1180, 'right', 11)
    # Herbert Lake: a jetty with boats, red chairs at the water, a table
    add('ic_jetty', 1890, 'left', 23, rot=180, clearM=0, y=None); add('ca_scaune', 1772, 'left', 10.5, rot=180); add('ic_canoe', 1838, 'left', 12, rot=70); add('ic_picnic', 1700, 'right', 11, rot=20); add('ic_panel', 1636, 'left', 9)
    # the burn: a fire lookout above it, trunks the fire felled
    add('ic_lookout', TOWER, 'right', 30, clearM=8)
    m = BURN[0] + 60
    while m < BURN[1] - 60: s = rg.choice(('left', 'right')); add(rg.choice(('ic_charred', 'ic_charredb')), round(m), s, round(rg.uniform(11, 19), 1), rot=rg.randrange(360), lean=True); m += rg.uniform(48, 120)
    # the three lay-bys
    S['lookouts'] = [{'atM': m, 'side': 'inland', 'widthM': 9, 'lengthM': n, 'style': 'gravel', 'color': '#8f897c', 'benches': False} for m, n in ((BAY_H, 46), (BAY_C, 40), (BAY_B, 52))]
    for m in (BAY_H, BAY_C, BAY_B): add('ic_panel', m - 12, 'left', 13.4, y=None); add('ca_cos', m + 17, 'left', 12.6)
    add('ca_scaune', BAY_B + 6, 'left', 13.2, rot=180); add('ca_scaune', BAY_H + 5, 'left', 13.0, rot=180)
    # Mosquito Creek's timber bridge
    q = plan.MOSQUITO; a, b = q['at'] - 16, q['at'] + 16
    for k in range(4): P.append({**put('ic_bridge', a + 4 + 8 * k, 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'lean': True, 'roadYM': 0})
    for m in (a + 1, b - 1): P.append({**put('ic_crib', m, 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'roadYM': 0})
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': 'Mosquito Creek', 'style': 'placed', 'halfM': 5}]
    # a warden's cabin by the river, another at the meadow's edge, both with their fences
    add('ca_cabana', 9760, 'right', 24, clearM=8); add('ic_cabin', 11620, 'right', 25, clearM=7, rot=-8); fence(11560, 11700, 'right', 13); fence(12010, 12480, 'right', 10.5)
    add('ic_beaver', 13040, 'left', 78, y=round(plan.POND - .1, 2), clearM=0)
    # the lodge, its boathouse and jetty, canoes on the grass
    add('ic_lodge', LODGE, 'left', 34, clearM=16, rot=0); add('ic_boathouse', 18640, 'left', 47, rot=180, clearM=4, y=round(plan.BOW + .9, 2)); add('ic_jetty', 18560, 'left', 50, rot=180, clearM=0, y=round(plan.BOW + .1, 2)); [add('ic_canoe', 18690 + 5 * k, 'left', 26 + (k % 2), rot=84, clearM=1) for k in range(4)]
    add('ic_cabin', 19150, 'left', 27, clearM=7, rot=6); add('ic_cabin', 19230, 'right', 27, clearM=7, rot=-6); add('ic_cabin', 18930, 'right', 25, clearM=7); add('ca_scaune', 18742, 'left', 16, rot=180); add('ic_picnic', 18770, 'left', 14, rot=15)
    # the finish: a deck over the drop
    add('ic_deck', END - 26, 'left', 15.5, rot=180, clearM=3, roadYM=.15); add('ca_scaune', END - 52, 'left', 12, rot=180)
    # boulders the ice left: one large thing every few hundred metres where nothing else stands
    for m, s, l, k, a in ((1230, 'right', 14, 1.1, 'b'), (2620, 'left', 15, 1.3, 'b'), (5420, 'right', 15, 1.5, 'b'), (5860, 'left', 16, 1.2, 'b'), (6240, 'right', 14, 1.6, 'b'), (7420, 'right', 15, 1.4, 'b'), (7860, 'left', 17, 1.7, 'b'), (8330, 'right', 14, 1.2, 'b'), (8660, 'left', 17, 1.0, 'b'), (9420, 'right', 15, 1.5, 'b'), (10160, 'left', 17, 1.7, 'b'), (10620, 'right', 15, 1.4, 'b'), (10860, 'left', 16, 1.2, 'b'), (11350, 'left', 17, 1.6, 'b'),
                          (12620, 'left', 19, 1.9, 'b'), (13480, 'right', 16, 1.6, 'b'), (13760, 'left', 19, 2.1, 'b'), (14020, 'right', 15, 1.5, 'b'), (14480, 'left', 18, 2.2, 'b'), (14620, 'right', 15, 1.3, 'b'), (14960, 'left', 17, 1.6, 'b'), (15300, 'right', 16, 1.9, 'b'), (15820, 'right', 15, 1.4, 'b'), (16330, 'right', 17, 2.1, 'b'), (16840, 'right', 15, 1.3, 'b'), (17560, 'right', 16, 1.8, 'b'), (18040, 'right', 15, 1.5, 'b'), (18420, 'right', 17, 1.7, 'b'),
                          (19620, 'left', 16, 1.4, 'b'), (20060, 'right', 17, 2.0, 'b'), (20480, 'left', 17, 1.6, 'b'), (20900, 'right', 15, 1.3, 'b'), (21280, 'left', 18, 2.2, 'b'), (21760, 'right', 15, 1.5, 'b'), (22120, 'left', 16, 1.8, 'b'), (22560, 'right', 17, 1.9, 'b'), (22960, 'left', 15, 1.4, 'b'), (23360, 'right', 16, 1.7, 'b')):
        l = max(l, 7.6 + 2.6 * k + 2.4); add('ic_wornrock' + a, m, s, round(l, 1), scale=k, rot=rg.randrange(360), clearM=0, lean=False); add('ic_wornrocka', m + rg.uniform(7, 13), s, round(l + rg.uniform(-1.5, 3), 1), scale=round(rg.uniform(.6, 1.1), 2), rot=rg.randrange(360), clearM=0)
    # canoes out on the lakes
    S['afloat'] = [{'asset': 'ic_canoe', 'kind': 'boat', 'atM': m, 'right': r, 'headDeg': h, 'y': y - .02, 'heaveM': .03, 'pitchDeg': .4, 'rollDeg': .8, 'everyS': 6, 'goM': g, 'phase': (m * .137) % 1, 'scale': 1.25} for m, r, h, y, g in ((1980, -92, 330, plan.HERBERT, 14), (2100, -150, 60, plan.HERBERT, 10), (16700, -98, 320, plan.BOW, 26), (17420, -82, 140, plan.BOW, 22), (17820, -150, 300, plan.BOW, 30), (18300, -110, 330, plan.BOW, 24))]
    S['noGantryM'] = [1950, 4300, 18600, {'start': 1950}, {'start': 18600}, {'start': 16750}, 17750]
    S['viewLanes'] = []; w = lambda n, m, right, h, wide: {'name': n, 'lat': W.at(m, right)[0], 'lon': W.at(m, right)[1], 'heightM': h, 'wideM': wide}
    p = lambda x, y: dict(zip(('lat', 'lon'), (round(float(v), 6) for v in ll(x, y))))
    S['sights'] = [{'name': 'The Crowfoot Glacier', **p(3030, -4470), 'topM': 2430, 'wideM': 900}, {'name': 'The glacier over Bow Lake', **p(-1700, -1150), 'topM': 2330, 'wideM': 1100}, {'name': 'The lodge on Bow Lake', 'lat': W.at(LODGE, -34)[0], 'lon': W.at(LODGE, -34)[1], 'heightM': 17, 'wideM': 54}]
