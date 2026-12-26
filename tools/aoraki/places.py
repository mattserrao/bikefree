"""What stands along the road, chapter by chapter: the lake with its chapel and jetty, the sheep station, the moraine's great stones, the river's lay-by, the sea of lupins, Birch Hill and its tarn, the airfield, the village, the last straight."""
import math, random
from aoraki import way as W
# (the places of the engine's kinds: js/engine/routes.js)
BEECH, PINE, POPLAR = ('tawhairiki0',), ('rimu0', 'rimu0', 'rimu1'), ('poplar0', 'poplar1')
# lupins: from, to, side, how far out they reach, how thick they stand (metres between clumps along the road)
LUPINS = [(130, 1900, 'right', 34, 9), (160, 620, 'left', 20, 12), (2300, 3560, 'right', 38, 8), (2700, 3500, 'left', 18, 13), (6000, 6420, 'left', 20, 12), (12900, 13500, 'right', 26, 11), (14700, 15500, 'left', 16, 13), (16640, 19360, 'left', 46, 6.5), (16640, 19360, 'right', 50, 6.2), (15960, 16570, 'right', 15, 15), (16240, 16570, 'left', 17, 15), (16440, 16580, 'right', 26, 8), (20250, 20900, 'right', 22, 12), (22500, 23200, 'both', 20, 12), (24250, 24900, 'right', 24, 11), (25664, 25688, 'left', 12, 6), (25770, 25850, 'right', 12, 7), (26060, 26105, 'left', 12, 6), (26280, 26380, 'left', 12, 7), (26540, 26590, 'right', 12, 6), (26770, 26825, 'right', 12, 6), (27030, 27560, 'both', 34, 7.5)]


def apply(S, api):
    put, row, END, FIN = (api[k] for k in ('put', 'row', 'END', 'FIN')); rg = random.Random(3724); P = S['place']; P.clear(); S['kits'] = ['models/aotearoa/aoraki.json', 'models/aoraki/rocks.json']; S['suite']['trees'].update(poplar0='poplar', poplar1='poplar')
    I = []; S['roadKit'] = {'kit': 'models/aoraki/street.json', 'lie': {'ak_fence': 5, 'ak_wall': 4, 'ak_dogwall': 4}, 'items': I, 'shadow': {'none': ['ak_fence']}, 'live': True}
    it = lambda asset, m, sd, lat, **o: I.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); T = S['treeRows']
    def fence(a, b, sd, lat, gates=()):
        n = int((b - a) / 5)
        for k in range(n): m = a + 5 * (k + .5); it('ak_gate' if any(abs(m - g) < 2.6 for g in gates) else 'ak_fence', round(m, 1), sd, lat, foot=False, rot=0)
    # ---- 1. Lake Pukaki
    it('ak_chapel', 2080, 'right', 46, face='along', rot=0); [it('ak_wall', 2062 + 4 * k, 'right', 36, foot=False) for k in range(4)]; it('ak_dogwall', 2078.2, 'right', 36, foot=False); [it('ak_wall', 2082 + 4 * k, 'right', 36, foot=False) for k in range(4)]
    T += [row(30, 480, 24, 'left', PINE, 9, latToM=90, scale=.7), row(620, 1000, 15, 'left', PINE, 8, latToM=95, scale=.66), row(1240, 1420, 18, 'left', PINE, 10, latToM=60, scale=.7), row(3250, 3420, 20, 'left', PINE, 9, latToM=70, scale=.72)]
    # ---- 2. the sheep station
    P += [put('nz_centre', 5814, 'right', 46, clearM=34, unlessBuilt=0), put('nz_airfield', 5906, 'right', 60, rot=-20, clearM=55, unlessBuilt=0), put('nz_woolshed', 6742, 'left', 38, clearM=26, unlessBuilt=0)]
    it('ak_yards', 6796, 'left', 27); it('ak_pump', 6690, 'left', 24); it('ak_wheel', 6690, 'left', 24, spin={'rpm': 11, 'up': 9.0}); it('ak_tank', 6702, 'left', 27); it('ak_bales', 6764, 'left', 15, face='along', rot=6); it('ak_post', 6654, 'left', 7.4); it('ak_quad', 6826, 'left', 11, face='along', rot=20); it('ak_shepherd', 8236, 'right', 10.5, face='away'); it('ak_collie', 8252, 'right', 15, rot=70); it('ak_shed', 6860, 'left', 46)
    [it('ak_hayb', m, sd, l, rot=r) for m, sd, l, r in ((7560, 'right', 17, 10), (7572, 'right', 21, -25), (7920, 'left', 20, 40), (9180, 'right', 24, 5), (9196, 'right', 19, 50))]
    for a, b, sd, l, g in ((6480, 6660, 'left', 8.4, (6654,)), (6835, 7600, 'left', 8.4, (7220,)), (7300, 8200, 'right', 8.6, (7584,)), (8300, 9300, 'right', 8.6, (8800,)), (8500, 9320, 'left', 8.6, ()), (3650, 4300, 'left', 8.6, (3900,)), (5100, 5700, 'left', 8.6, (5420,))): fence(a, b, sd, l, g)
    T += [row(6560, 6680, 20, 'left', POPLAR, 9), row(6880, 7180, 13, 'left', POPLAR, 9), row(7420, 7700, 30, 'right', POPLAR, 9), row(8020, 8180, 14, 'left', POPLAR, 9), row(9000, 9240, 13.5, 'right', POPLAR, 9), row(9000, 9240, 13.5, 'left', POPLAR, 9), row(5430, 5730, 50, 'left', PINE, 6, latToM=150, scale=.75), row(5960, 6060, 16, 'right', PINE, 7, latToM=46, scale=.8), row(4300, 4420, 14, 'left', PINE, 8, latToM=60, scale=.7), row(4880, 4960, 15, 'right', PINE, 8, latToM=40, scale=.7), row(8560, 8900, 46, 'left', POPLAR, 9)]
    # ---- 3. the moraine: stones as big as houses, set down where the ice let them go
    def stones(a, b, step, far=34, near=10.5, big=.3):
        m = a
        while m < b:
            sd = rg.choice(('left', 'right')); n = rg.choices(('ak_wornrockb', 'ak_wornrocka', 'ak_wornrockc', 'ak_wornrockd'), (big, .8, 1.2, .6))[0]; k = round(rg.uniform(.7, 1.35), 2); w = {'ak_wornrockb': 5.2, 'ak_wornrocka': 3.6, 'ak_wornrockc': 2.8, 'ak_wornrockd': 5.6}[n] * k; l = max(near + w, rg.uniform(near + w, far + w) ** 1.0)
            if not any(p['asset'][:11] == 'ak_wornrock' and abs(p['atM'] - m) + abs(p['lateralM'] - l) * (p['side'] == sd) + 99 * (p['side'] != sd) < 11 for p in P): P.append(put(n, round(m, 1), sd, round(l, 1), rot=rg.randrange(360), scale=k, clearM=0, keep=True))
            m += rg.uniform(.55, 1.45) * step
    stones(10240, 11560, 15, far=46, big=.9); stones(12460, 13700, 16, far=46, big=.9); stones(9700, 10240, 120); stones(13900, 16500, 210); stones(19480, 22200, 150)
    P += [put('ak_wornrockb', 10890, 'right', 14.5, rot=40, scale=1.5, clearM=0, keep=True), put('ak_wornrockb', 12930, 'left', 15.5, rot=200, scale=1.65, clearM=0, keep=True), put('ak_wornrockb', 11330, 'left', 16, rot=100, scale=1.35, clearM=0, keep=True), put('nz_cairn', 12560, 'right', 11.5, unlessBuilt=0, keep=True)]
    it('ak_walkers', 12552, 'right', 9.4, face='away'); it('ak_kea', 12945, 'left', 8.2)
    # ---- 4. the braids
    for m0 in (1262, 14480, 15772): [it('ak_rail', m0 - 14 + 4 * k, 'right', 13.6, foot=False) for k in range(8)]; it('ak_table', m0 + 9, 'right', 11, face='along')
    it('ak_tripod', 14494, 'right', 12.5, face='away'); it('ak_keacar', 15764, 'right', 8.6, face='along'); it('ak_tripod', 1272, 'right', 11.8, face='away')
    T += [row(15960, 16480, 19, 'left', PINE, 7, latToM=90, scale=.75), row(13950, 14080, 16, 'left', PINE, 8, latToM=60, scale=.7), row(15300, 15420, 15, 'left', BEECH, 7, latToM=50)]
    # ---- 6. Birch Hill: beech down to the road, then the tarn, open to the mountain
    T += [row(19420, 20060, 9.6, 'both', BEECH, 6, latToM=16, scale=1.05), row(19440, 20040, 17, 'both', BEECH, 7.5, latToM=62, scale=1.1), row(20960, 21080, 11, 'left', BEECH, 7, latToM=30), row(21080, 21640, 10, 'left', BEECH, 7, latToM=58, scale=1.05), row(21180, 21600, 12, 'right', BEECH, 9, latToM=44)]
    it('ak_painter', 20236, 'left', 14.5, face='away', rot=-52); it('ak_tents', 21860, 'left', 21); it('ak_climbers', 21840, 'left', 8.6, face='along', rot=180); P += [put('nz_hut', 21980, 'left', 26, clearM=8, unlessBuilt=0)]
    # ---- 7. the airfield
    it('ak_hangar', 23560, 'right', 50); it('ak_hangar', 23588, 'right', 50); it('ak_office', 23628, 'right', 45); it('ak_sock', 23672, 'right', 34); it('ak_sock', 24120, 'right', 40)
    [it(a, m, 'right', l, face=f, rot=r) for a, m, l, f, r in (('ak_plane', 23556, 24, 'road', 20), ('ak_planeb', 23582, 25, 'road', 14), ('ak_plane', 23610, 25, 'road', 24), ('ak_planeb', 23740, 27, 'along', -8), ('ak_heli', 23664, 27, 'road', 60), ('ak_heli', 23700, 29, 'road', 40))]; fence(23340, 23520, 'right', 9.6); fence(23690, 24180, 'right', 9.6)
    # ---- 8. the village: low and dark, the road's own line kept open to the mountain
    it('ak_hut', 24556, 'left', 27); it('ak_shed', 24610, 'left', 30)
    # (front rows close to the road, their gables to it; behind them a second row in the gaps)
    wide = {'ak_chalet': 13, 'ak_chaletb': 12.5, 'ak_motel': 33, 'ak_lodge': 47, 'ak_lodgeb': 31, 'ak_lodgec': 49, 'ak_cafe': 25, 'ak_hut': 18, 'ak_shed': 14}; deep = {'ak_lodge': 25, 'ak_lodgeb': 23, 'ak_lodgec': 26, 'ak_cafe': 20.5, 'ak_motel': 18.5}
    for sd, m, names in (('left', 25580, 'chalet chaletb chalet motel cafe lodge chalet chaletb motel chalet lodgeb chaletb chalet lodgec chalet hut motel chalet chaletb lodge chaletb chalet lodgeb chaletb motel chalet chaletb lodgec chalet motel'), ('right', 25584, 'chaletb chalet shed lodgeb chalet motel chaletb lodgec chalet chaletb chalet cafe motel chaletb lodge chalet chaletb motel chalet lodgeb hut chaletb chalet lodgec chaletb chalet motel chalet lodge chaletb')):
        for i, n in enumerate(names.split() * 3):
            n = 'ak_' + n; w = wide[n]
            if m + w > 26960: break
            it(n, round(m + w / 2, 1), sd, deep.get(n, 17.5) + (i * 7 % 3) * 1.1, rot=(i * 5 % 7) - 3)
            if i % 3 == 1: it(('ak_motel', 'ak_chalet', 'ak_chaletb')[i % 9 // 3], round(m + w, 1), sd, 52 + i % 5, rot=(i * 11 % 9) - 4)
            m += w + (5, 9, 6, 13)[i % 4]
    T += [row(a, b, l, sd, BEECH, e, latToM=l2, scale=k, gap=.25) for a, b, sd, l, l2, e, k in ((25560, 26960, 'left', 38, 48, 17, .7), (25560, 26960, 'right', 39, 49, 18, .7), (25540, 26900, 'left', 74, 100, 9, .9), (25540, 26900, 'right', 74, 100, 9, .9))]
    [it('ak_wall', m, sd, 8.6, foot=False) for a, b, sd in ((25600, 25640, 'left'), (25700, 25760, 'right'), (25860, 25900, 'left'), (26010, 26070, 'right'), (26120, 26170, 'left'), (26380, 26450, 'left'), (26480, 26530, 'right'), (26640, 26700, 'left'), (26760, 26820, 'right')) for m in range(a + 2, b, 4)]
    it('ak_climbers', 25780, 'right', 8.4, face='along'); it('ak_walkers', 25990, 'right', 8.4, face='along', rot=180); it('ak_climbers', 26450, 'right', 8.6, face='along', rot=180); it('ak_kea', 25700, 'left', 8.6, rot=30)
    P += [put(a, m, sd, l, facing='along', rot=r, clearM=2, unlessBuilt=0) for a, m, sd, l, r in (('nz_ute', 23636, 'right', 33, 90), ('nz_waka', 23642, 'right', 33, 90), ('nz_ute', 6776, 'left', 12.5, 180), ('nz_waka', 14470, 'right', 8.2, 0), ('nz_waka', 1252, 'right', 8.2, 0))]
    P += [put('nz_haki', m, sd, 8, unlessBuilt=0) for m, sd in ((24, 'right'), (5820, 'right'), (25590, 'right'), (FIN - 30, 'right'), (FIN - 100, 'left'))] + [put('nz_kawhe', m, sd, 11, clearM=6, unlessBuilt=0) for m, sd in ((90, 'left'), (5862, 'right'), (FIN - 180, 'right'))]
    # ---- the shelter the open valley has, so that something of size comes by at least once a kilometre: old windbreaks, a musterers' hut in the lupins, beech that comes down off the fans
    T += [row(a, b, l, sd, s, e, latToM=l2, scale=k) for a, b, l, l2, sd, s, e, k in (
        (1560, 1660, 14, 60, 'left', PINE, 8, .85), (1830, 1890, 13, 26, 'left', PINE, 8, .8), (2360, 2520, 14, 70, 'left', PINE, 8, .8), (2860, 2960, 15, 60, 'left', PINE, 8, .85), (3700, 3800, 14, 40, 'left', POPLAR, 7, 1), (4640, 4760, 14, 60, 'left', PINE, 8, .8), (5250, 5330, 13, 30, 'right', PINE, 8, .8),
        (6240, 6330, 14, 40, 'right', PINE, 8, .8), (7760, 7860, 14, 24, 'left', POPLAR, 6, 1), (8400, 8520, 14, 20, 'right', POPLAR, 6, 1), (8700, 8790, 13, 30, 'left', PINE, 7, .8), (9420, 9520, 13, 46, 'left', PINE, 8, .8), (9760, 9880, 13, 40, 'right', PINE, 8, .75), (10060, 10150, 13, 40, 'left', PINE, 8, .8),
        (11600, 11700, 14, 40, 'left', PINE, 9, .75), (12000, 12080, 24, 60, 'right', PINE, 8, .75), (13480, 13580, 13, 44, 'left', PINE, 8, .8), (14700, 14800, 13, 40, 'left', PINE, 8, .8), (15040, 15110, 13, 40, 'left', BEECH, 8, 1), (15600, 15700, 13, 50, 'left', BEECH, 7, 1),
        (17040, 17120, 13, 40, 'left', PINE, 8, .85), (17800, 17900, 13, 34, 'left', POPLAR, 7, 1), (18180, 18260, 14, 40, 'right', PINE, 8, .8), (18780, 18900, 12, 46, 'left', BEECH, 8, 1), (19140, 19230, 12, 40, 'right', BEECH, 8, 1),
        (21660, 21760, 13, 50, 'right', BEECH, 8, 1), (21960, 22060, 13, 50, 'right', BEECH, 8, 1), (22300, 22420, 12, 50, 'left', BEECH, 7, 1), (22700, 22800, 12, 40, 'right', BEECH, 8, 1), (23020, 23140, 12, 50, 'left', BEECH, 7, 1), (23860, 24000, 12, 46, 'left', BEECH, 8, 1), (24260, 24360, 12, 46, 'left', BEECH, 8, 1), (24990, 25060, 13, 50, 'right', BEECH, 8, 1), (25180, 25300, 12, 50, 'left', BEECH, 7, 1), (25340, 25470, 12, 50, 'right', BEECH, 7, 1))]
    it('ak_hut', 17420, 'right', 19); it('ak_table', 17440, 'right', 13, face='along'); it('ak_hayb', 7700, 'right', 15, rot=20); it('ak_shed', 8940, 'left', 20)
    P += [put('ak_wornrockb', m, sd, l, rot=r, scale=k, clearM=0, keep=True) for m, sd, l, r, k in ((10420, 'left', 14, 10, 1.2), (10620, 'right', 14, 80, 1.3), (11180, 'left', 14, 150, 1.4), (11480, 'right', 14, 220, 1.3), (12700, 'right', 14, 60, 1.3), (13180, 'left', 14, 310, 1.4), (13760, 'right', 15, 20, 1.2), (16760, 'left', 14, 120, 1.2), (18520, 'right', 14, 200, 1.45), (20740, 'left', 14, 250, 1.2), (24440, 'left', 14, 70, 1.3), (11862, 'left', 15.5, 30, 1.7), (11870, 'right', 15, 200, 1.55), (12150, 'right', 14, 90, 1.2), (12215, 'left', 15, 260, 1.4), (21700, 'right', 14, 20, 1.3))]
    # the village's yards: gravel before the lodges, cars nosed in, tables in the sun, flowers along the walls
    YARDS = [(25596, 25660, 'left'), (25690, 25756, 'right'), (25900, 25964, 'left'), (25972, 26040, 'right'), (26110, 26176, 'left'), (26200, 26262, 'right'), (26390, 26456, 'left'), (26470, 26530, 'right'), (26600, 26664, 'left'), (26690, 26752, 'right'), (26830, 26890, 'left')]
    CARS = ('nz_ute', 'nz_waka'); P += [put(CARS[(i + k) % 2], a + 12 + 8.5 * k + i % 3, sd, 11.6, facing='along', rot=78 + (i * 7 + k * 5) % 24, clearM=1, unlessBuilt=0) for i, (a, b, sd) in enumerate(YARDS) for k in range(1 + (i % 3 > 0))]
    [it('ak_table', b - 8 - i % 4, sd, 11.4, face='along', rot=i * 9 % 25 - 12) for i, (a, b, sd) in enumerate(YARDS)]
    # …and people about: on the verandas, at the tables, on their way with packs
    [it(n, m, sd, l, face=f, rot=r) for n, m, sd, l, f, r in (('ak_walkers', 25668, 'left', 9.6, 'along', 0), ('ak_climbers', 25742, 'right', 13, 'road', 10), ('ak_walkers', 25936, 'left', 13, 'road', -20), ('ak_climbers', 26096, 'right', 10, 'along', 0), ('ak_walkers', 26152, 'left', 12.6, 'road', 15), ('ak_walkers', 26232, 'right', 12.8, 'road', 0), ('ak_climbers', 26428, 'left', 13, 'road', 0), ('ak_walkers', 26508, 'right', 9.4, 'along', 180), ('ak_climbers', 26640, 'left', 12.4, 'road', -15), ('ak_walkers', 26724, 'right', 13, 'road', 20), ('ak_walkers', 26866, 'left', 9.6, 'along', 0))]
    # the airfield's edges: white markers down both sides of the strip, a rail before the apron
    [it('ak_marker', m, 'right', l, foot=False) for m in range(23380, 24221, 60) for l in (76, 116)]; [it('ak_rail', 23548 + 4 * k, 'right', 14.5, foot=False) for k in range(56) if not 26 < k < 31]; it('ak_tank', 23770, 'right', 34); it('ak_table', 23716, 'right', 18, face='along'); it('ak_walkers', 23622, 'right', 19, face='along')
    # the long left side of the river road: a musterers' hut, a sheepfold of field stones, stones off the slope
    it('ak_hut', 14860, 'left', 21); [it('ak_wall', 15180 + 4 * k, 'left', 12 + .5 * (k % 2), foot=False) for k in range(11)]; it('ak_dogwall', 15228, 'left', 12, foot=False); it('ak_shed', 16180, 'left', 24); it('ak_shepherd', 15206, 'left', 10); it('ak_collie', 15214, 'left', 10.6, rot=40)
    P += [put('ak_wornrockb' if i % 3 == 0 else 'ak_wornrockd' if i % 3 == 1 else 'ak_wornrocka', m, sd, l, rot=i * 67 % 360, scale=round(1 + .13 * (i % 4), 2), clearM=0, keep=True) for i, (m, sd, l) in enumerate(((13990, 'left', 15), (14200, 'left', 17), (14330, 'left', 24), (14620, 'left', 14), (14960, 'left', 26), (15130, 'left', 30), (15490, 'left', 15), (15560, 'left', 25), (15800, 'left', 14), (16000, 'left', 13), (22140, 'right', 15), (22240, 'left', 14), (22500, 'right', 26), (22900, 'left', 28), (23200, 'right', 15), (24140, 'left', 15), (24210, 'left', 25), (11660, 'left', 26), (11740, 'right', 13.5), (11800, 'left', 14), (11960, 'right', 15), (12040, 'left', 13.5), (12100, 'left', 27), (11920, 'left', 24)))]
    fence(21700, 22900, 'left', 9.4, (22200,)); fence(22050, 23100, 'right', 9.6, (22600,))
    # past the line the road ends in a turning place with a low wall round it, the lake and the ice beyond
    import numpy as np
    from aoraki import plan
    x, y = plan.xy(*W.at(END, 0)); h = math.radians(W.head(END)); cx, cy = x + math.sin(h) * 9, y + math.cos(h) * 9
    for k in range(13): a = h + math.radians(-102 + 17 * k); q = plan.ll(cx + math.sin(a) * 13.5, cy + math.cos(a) * 13.5); I.append({'asset': 'ak_wall', 'atM': END - 1, 'll': [round(float(q[0]), 6), round(float(q[1]), 6)], 'yaw': round(-math.degrees(a) % 360, 1), 'foot': False})
    # ---- lupins
    for a, b, sides, out, step in LUPINS:
        for sd in (('left', 'right') if sides == 'both' else (sides,)):
            for l in [8.6 + 5.6 * k for k in range(int((out - 8.6) / 5.6) + 1)]:
                m = a + rg.uniform(0, step); e = step * (1 + l / 60)
                while m < b:
                    if rg.random() < .86 and min(m - a, b - m) > l * rg.uniform(0, 1.2) and not (2040 < m < 2130 and sd == 'right') and not any(q['side'] == sd and abs(q['atM'] - m) < 9 and q['lat'] - l < 9 for q in I if q['asset'] not in ('ak_fence', 'ak_wall')): P.append(put('ak_lupins', round(m, 1), sd, round(max(8.2, l + rg.uniform(-2, 2)), 1), facing='along', rot=90 + rg.randint(-9, 9), scale=round(rg.uniform(.85, 1.25), 2), clearM=0, lean=True, unlessBuilt=2))
                    m += e * rg.uniform(.8, 1.2)
    S['paving'] = [{'fromM': m - 19, 'toM': m + 19, 'reachM': 12, 'color': '#a59f90', 'mesh': False, 'town': False} for m in (1262, 14480, 15772)] + [{'fromM': FIN - 60, 'toM': END, 'reachM': 14, 'color': '#a9a598', 'mesh': False, 'town': False}]
    S['raceDay'] = api['race'](FIN, END, [(0, 134, .4, 2, .8, 'Lake Pukaki'), (5760, 5868, .4, 2, .85, 'Glentanner'), (25760, 25866, .5, 2, .88, 'The village'), (26290, 26340, .45, 2, .88, 'The village'), (FIN - 420, FIN - 128, .8, 2, .93, 'The last straight'), (FIN - 128, END, 1.2, 3, .97, 'Finish')], ['AORAKI', 'CLOUD PIERCER', 'PUKAKI', 'HEAD FOR THE HILL'], 101, api['FLAGS'] + [['h', '#6a4fb0', '#f2efe6', '#d0609c']], kom=[]); S['noGantryM'] = [END - 10, 12250]
    info, town = api['info'], api['town']; S['boards'] = [info(56, 'Long White Cloud Classic', f'Aoraki / Mount Cook {END / 1000:.0f} km'), info(330, 'Lake Pukaki'), town(5640, 'Glentanner'), info(12500, 'The moraine', '629 m'), info(14300, 'Tasman River'), info(16640, 'Aoraki / Mount Cook', 'National Park'), info(20120, 'Birch Hill Tarn', side='left'), info(23470, 'Mount Cook Airport'), town(25530, 'Mount Cook Village'), info(27010, 'Aoraki / Mount Cook', '3,724 m')]
    for b in S['boards']: b['front'] = True
