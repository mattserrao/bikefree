"""Rissani on market day (km 0–1.15): goods and people under the arcades, reed mats over the street, the great gate, the donkeys' yard, the potters and the date gardens where the houses thin out; then the palm country as it was, a little fuller."""
import random
from merzouga import plan as P, way as W
from merzouga.put import Put, trees


def apply(S, api):
    S['roadKit'] = {'kit': 'models/merzouga/street.json', 'items': [], 'fade': True, 'shadow': {'none': ['mz_rocks0', 'mz_rocks1', 'mz_rocks2', 'mz_rocks3', 'ds_tuft0', 'ds_tuft1', 'mz_carpet', 'mz_lampe']}}; put = Put(S); R = random.Random(2612); GATE = (238, 284)
    S['place'] = [q for q in S['place'] if not (q['asset'] in ('ma_stall', 'ma_pottery', 'ma_kar', 'ma_karb', 'ma_taxi', 'ma_quatre', 'ma_fossils') and q['atM'] < 1200)]
    # ---- the market street: two rows of goods before the arcades, no two alike in a run
    A = ['mz_dates', 'mk_lampsell', 'mz_sacks', 'mk_rugs', 'mz_melons', 'mk_basketsell', 'stall1', 'mk_tagines', 'mz_sacks', 'mk_potstack', 'mz_dates', 'stall3']; B = ['mk_rugs', 'mz_sacks', 'mk_potstack', 'mz_dates', 'stall3', 'mz_melons', 'mk_lampsell', 'mz_sacks', 'mk_basketsell', 'stall1', 'mk_tagines']
    for L, lat, a in ((A, 8.4, 14), (B, -8.4, 17)): put.row(L, a, 640, lat, 9.4, R, 1.1, skip=(GATE,))
    for m in (62, 73, 84, 128, 139, 150, 188, 199, 330, 341, 352, 398, 409, 470, 481): put('mz_reed', m, .01, 'along', y=round(W.ele(m) + 5.7, 2), foot=False)
    for m in (108, 172, 378, 440): put('mk_carpetline', m, .01, 'along', y=round(W.ele(m) + 1.2, 2), foot=False)
    # ---- past the last arcade: the donkeys' yard, melons off the cart, the potters, walls of a garden
    put.row(['mk_cart', 'mz_melons', 'mk_cart', 'mz_dates'], 650, 780, 8.6, 13, R); put.row(['mz_sacks', 'mk_cart', 'mk_basketsell', 'mz_melons'], 655, 790, -8.6, 12, R); put.row(['mk_pots', 'mk_potstack', 'mk_pots', 'mk_tagines'], 800, 1010, 9.6, 11.5, R); put.row(['mk_pots', 'mz_sacks', 'mk_potstack', 'mk_rugs'], 810, 1000, -9.4, 13, R); put.row(['mk_pots'], 806, 1010, 18, 12, R)
    for i, m in enumerate(range(670, 1130, 23)): put(('dar0', 'dar3', 'dar7', 'dar4')[i % 4], m, 23 + 3 * (i % 3), rot=R.uniform(-6, 6)); put(('dar4', 'dar7', 'dar0', 'dar3')[i % 4], m + 9, -(23 + 3 * ((i + 1) % 3)), rot=R.uniform(-6, 6))
    for m, l, n in ((700, 16, 9), (742, 17, 8), (724, -17, 8), (770, -16, 7)): put.herd('donkey', m, l, n, 9)
    put('kasc', 1080, -34); put('puits', 1046, 10)
    [put('mk_rugs', m, l, scale=1.25) for m, l in ((250, 8.3), (268, -8.3), (268, 8.3))]      # (carpets for sale against the gate's white arches)
    # ---- pomegranates and olives under the date palms, so that the gardens are green to the ground
    for a_, b_, sd, e in ((1200, 2340, 'right', 5), (1200, 1590, 'left', 6), (2070, 2750, 'left', 5), (3160, 3890, 'right', 6), (3360, 3990, 'left', 6), (4360, 4980, 'both', 6), (5260, 6090, 'left', 10)): trees(S, a_, b_, e, 15, 72, sd, ('tamaris0', 'tamaris1'), .52)
    # ---- people: shoppers, sellers, tea drinkers, those who came to see the start
    S['andenes']['zones'] = [[0, 1200]]; S['streetPeople'] = {'zones': [{'fromM': 6, 'toM': 236, 'per100': 26, 'walk': [.5, 1.7]}, {'fromM': 288, 'toM': 660, 'per100': 20, 'walk': [.5, 1.7]}, {'fromM': 660, 'toM': 1120, 'per100': 8, 'walk': [.5, 1.7]}], 'smooth': 1}
    for m in range(24, 640, 19):
        if GATE[0] - 6 < m < GATE[1] + 6: continue
        put.folk(m, 6.0 if m % 2 else -6.0, 5, 8, ('mixed', 'talk')[m % 3 > 0], 'around', .16, 1.6)
    for m, l, n in ((690, 6.4, 6), (752, -6.4, 6), (830, 6.6, 5), (905, -6.6, 5), (980, 6.6, 5), (1060, -7, 6), (1050, 8, 5)): put.folk(m, l, n, 10)
    RD = S['raceDay']; RD['look'] = {'shirts': ['#f4f2ea', '#e8d8b8', '#8a6a4a', '#5d6d7e', '#2f4f9a', '#a8322a', '#7a3a2a', '#d99a2b', '#6b7a5a'], 'skirtCols': ['#f4f2ea', '#e8d8b8', '#8a6a4a', '#2f4f9a', '#5d4e37'], 'pants': ['#3a4048', '#5d4e37', '#2c3440', '#8a7a60'], 'skirts': .5, 'skin': ['#bd8a69', '#a06c4c', '#d0a081', '#83543a'], 'hairs': [0, 0, 0, 1], 'sleeves': .95, 'caps': .06, 'jackets': .15, 'shorts': 0}; RD['tops'] = RD['look']['shirts']; RD['mild'] = True; RD['fanShirts'] = ['#c1272d', '#2f7a52', '#f4f2ea', '#2f4f9a', '#d99a2b']; RD['bankM'] = 2; RD['barriers'] = [{'fromM': 0, 'toM': 58}, {'fromM': P.CAMP - 210, 'toM': W.END}]; RD['crowd'] = [{**{k: v for k, v in RD['crowd'][0].items() if k not in ('flags', 'orange')}, 'fromM': 0, 'toM': 56, 'perM': 1.1, 'rows': 2, 'flags': .1, 'orange': 0, 'cheer': .94, 'name': 'Rissani'}, *RD['crowd']]
    # ---- the palm country: what the older scene has, and a few things to look at
    put('kasruine', 2620, -30); put('mk_cart', 2210, 7.2, 'along'); put('mz_dates', 3040, -8.6); put.folk(3046, -6.6, 5, 8, 'talk'); put('puits', 3700, 10); put.folk(3704, 8, 4, 5, 'talk'); put('mz_khaima1', 5080, 20); put('mk_cart', 5480, -7.2, 'along'); put('mz_dates', 5900, 8.8); put.folk(5906, 6.6, 6, 10, 'cheer', 'road'); put('mz_melons', 4560, 8.4)
    put.herd('goatBrown', 4300, 16, 12, 9); put.herd('goatBrown', 5700, -16, 10, 8)
