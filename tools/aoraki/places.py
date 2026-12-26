"""What stands along the road, chapter by chapter: the lake with its chapel and jetty, the sheep station, the moraine's great stones, the river's lay-by, the sea of lupins, Birch Hill and its tarn, the airfield, the village, the last straight."""
import math, random
from aoraki import way as W
BEECH, PINE, POPLAR = ('tawhairiki0',), ('rimu0', 'rimu0', 'rimu1'), ('poplar0', 'poplar1')
# lupins: from, to, side, how far out they reach, how thick they stand (metres between clumps along the road)
LUPINS = [(130, 1900, 'right', 34, 9), (160, 620, 'left', 20, 12), (2300, 3560, 'right', 38, 8), (2700, 3500, 'left', 18, 13), (6000, 6420, 'left', 20, 12), (12900, 13500, 'right', 26, 11), (14700, 15500, 'left', 16, 13), (16680, 19360, 'left', 46, 6.5), (16680, 19360, 'right', 50, 6.2), (20250, 20900, 'right', 22, 12), (22500, 23200, 'both', 20, 12), (24250, 24900, 'right', 24, 11), (27030, 27560, 'both', 34, 7.5)]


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
    T += [row(6560, 6680, 20, 'left', POPLAR, 6), row(6880, 7180, 13, 'left', POPLAR, 6), row(7420, 7700, 30, 'right', POPLAR, 6), row(8020, 8180, 14, 'left', POPLAR, 6), row(9000, 9240, 13.5, 'right', POPLAR, 6), row(9000, 9240, 13.5, 'left', POPLAR, 6), row(5430, 5730, 50, 'left', PINE, 6, latToM=150, scale=.75), row(5960, 6060, 16, 'right', PINE, 7, latToM=46, scale=.8), row(4300, 4420, 14, 'left', PINE, 8, latToM=60, scale=.7), row(4880, 4960, 15, 'right', PINE, 8, latToM=40, scale=.7), row(8560, 8900, 46, 'left', POPLAR, 7)]
    # ---- 3. the moraine: stones as big as houses, set down where the ice let them go
    def stones(a, b, step, far=34, near=10.5, big=.3):
        m = a
        while m < b:
            sd = rg.choice(('left', 'right')); n = rg.choices(('ak_rockb', 'ak_rocka', 'ak_rockc', 'ak_rockd'), (big, .8, 1.2, .6))[0]; k = round(rg.uniform(.7, 1.35), 2); w = {'ak_rockb': 5.2, 'ak_rocka': 3.6, 'ak_rockc': 2.8, 'ak_rockd': 5.6}[n] * k; l = max(near + w, rg.uniform(near + w, far + w) ** 1.0)
            if not any(p['asset'][:7] == 'ak_rock' and abs(p['atM'] - m) + abs(p['lateralM'] - l) * (p['side'] == sd) + 99 * (p['side'] != sd) < 11 for p in P): P.append(put(n, round(m, 1), sd, round(l, 1), rot=rg.randrange(360), scale=k, clearM=0, keep=True))
            m += rg.uniform(.55, 1.45) * step
    stones(10240, 11560, 34, big=.9); stones(12460, 13700, 34, big=.9); stones(9700, 10240, 120); stones(13900, 16500, 210); stones(19480, 22200, 150)
    P += [put('ak_rockb', 10890, 'right', 14.5, rot=40, scale=1.5, clearM=0, keep=True), put('ak_rockb', 12930, 'left', 15.5, rot=200, scale=1.65, clearM=0, keep=True), put('ak_rockb', 11330, 'left', 16, rot=100, scale=1.35, clearM=0, keep=True), put('nz_cairn', 12560, 'right', 11.5, unlessBuilt=0, keep=True)]
    it('ak_walkers', 12552, 'right', 9.4, face='away'); it('ak_kea', 12945, 'left', 8.2)
    # ---- 4. the braids
    P += [put('nz_layby', m, sd, 7.8, lean=True, roadYM=-.04, unlessBuilt=0, keep=True) for m, sd in ((14480, 'right'), (15772, 'right'), (1262, 'right'))]; it('ak_tripod', 14494, 'right', 12.5, face='away'); it('ak_keacar', 15764, 'right', 8.6, face='along'); it('ak_tripod', 1272, 'right', 11.8, face='away')
    T += [row(15960, 16480, 19, 'left', PINE, 7, latToM=90, scale=.75), row(13950, 14080, 16, 'left', PINE, 8, latToM=60, scale=.7), row(15300, 15420, 15, 'left', BEECH, 7, latToM=50)]
    # ---- 6. Birch Hill: beech down to the road, then the tarn, open to the mountain
    T += [row(19420, 20060, 9.6, 'both', BEECH, 6, latToM=16, scale=1.05), row(19440, 20040, 17, 'both', BEECH, 7.5, latToM=62, scale=1.1), row(20960, 21080, 11, 'left', BEECH, 7, latToM=30), row(21080, 21640, 10, 'left', BEECH, 7, latToM=58, scale=1.05), row(21180, 21600, 12, 'right', BEECH, 9, latToM=44)]
    it('ak_painter', 20236, 'left', 14.5, face='away', rot=-52); it('ak_tents', 21860, 'left', 21); it('ak_climbers', 21840, 'left', 8.6, face='along', rot=180); P += [put('nz_hut', 21980, 'left', 26, clearM=8, unlessBuilt=0)]
    # ---- 7. the airfield
    it('ak_hangar', 23560, 'right', 66); it('ak_hangar', 23588, 'right', 66); it('ak_office', 23628, 'right', 60); it('ak_sock', 23672, 'right', 34); it('ak_sock', 24120, 'right', 40)
    [it(a, m, 'right', l, face=f, rot=r) for a, m, l, f, r in (('ak_plane', 23556, 37, 'road', 20), ('ak_planeb', 23582, 38, 'road', 14), ('ak_plane', 23610, 37, 'road', 24), ('ak_planeb', 23740, 46, 'along', -8), ('ak_heli', 23664, 47, 'road', 60), ('ak_heli', 23700, 52, 'road', 40))]; fence(23340, 23520, 'right', 9.6); fence(23690, 24180, 'right', 9.6)
    # ---- 8. the village: low and dark, the road's own line kept open to the mountain
    it('ak_hut', 24556, 'left', 27); it('ak_shed', 24610, 'left', 30)
    for a, m, sd, l, r in (('ak_chalet', 25600, 'left', 21, 0), ('ak_chaletb', 25622, 'left', 23, 0), ('ak_chalet', 25646, 'left', 21, 0), ('ak_motel', 25700, 'left', 24, 0), ('ak_motel', 25752, 'left', 26, 0), ('ak_chaletb', 25610, 'right', 24, 0), ('ak_shed', 25650, 'right', 30, 0), ('ak_lodgeb', 25736, 'right', 32, 0), ('ak_cafe', 25818, 'left', 23, 0),
                           ('ak_chalet', 25800, 'right', 22, 0), ('ak_chaletb', 25824, 'right', 24, 0), ('ak_lodge', 25912, 'left', 34, 0), ('ak_motel', 25900, 'right', 25, 0), ('ak_lodgec', 26030, 'right', 36, 0), ('ak_chalet', 26000, 'left', 22, 0), ('ak_chaletb', 26024, 'left', 23, 0), ('ak_chalet', 26048, 'left', 21, 0), ('ak_motel', 26110, 'left', 25, 0), ('ak_lodgeb', 26200, 'left', 32, 0), ('ak_chaletb', 26120, 'right', 23, 0), ('ak_chalet', 26144, 'right', 21, 0), ('ak_motel', 26200, 'right', 25, 0),
                           ('ak_lodge', 26330, 'left', 34, 0), ('ak_cafe', 26300, 'right', 24, 0), ('ak_chalet', 26390, 'right', 22, 0), ('ak_chaletb', 26414, 'right', 23, 0), ('ak_lodgec', 26530, 'left', 38, 0), ('ak_motel', 26500, 'right', 26, 0), ('ak_chalet', 26620, 'right', 22, 0), ('ak_chaletb', 26646, 'right', 24, 0), ('ak_hut', 26660, 'left', 26, 0), ('ak_chalet', 26720, 'left', 23, 0), ('ak_lodgeb', 26760, 'right', 34, 0)): it(a, m, sd, l, rot=r)
    for a, m, sd, l, r in (('ak_motel', 25720, 'left', 58, 0), ('ak_chalet', 25800, 'left', 56, 0), ('ak_chaletb', 25990, 'left', 60, 0), ('ak_motel', 26060, 'left', 58, 0), ('ak_chalet', 26150, 'left', 62, 0), ('ak_motel', 26440, 'left', 62, 0), ('ak_chaletb', 25700, 'right', 62, 0), ('ak_chalet', 25880, 'right', 58, 0), ('ak_motel', 26160, 'right', 60, 0), ('ak_chaletb', 26350, 'right', 58, 0), ('ak_motel', 26560, 'right', 60, 0)): it(a, m, sd, l, rot=r)
    T += [row(a, b, l, sd, BEECH, e, latToM=l2, scale=k, gap=.2) for a, b, sd, l, l2, e, k in ((25560, 26860, 'left', 42, 52, 15, .75), (25560, 26860, 'right', 44, 54, 16, .75), (25560, 25590, 'left', 11, 18, 7, .7), (25850, 25876, 'left', 12, 20, 7, .75), (26236, 26280, 'left', 12, 20, 8, .7), (26250, 26272, 'right', 11, 18, 7, .75), (26440, 26470, 'right', 12, 20, 8, .75), (26590, 26640, 'left', 11, 18, 8, .7), (26660, 26720, 'right', 12, 20, 9, .7), (25540, 26880, 'left', 74, 100, 9, .9), (25540, 26880, 'right', 74, 100, 9, .9))]
    [it('ak_wall', m, sd, 9.2, foot=False) for a, b, sd in ((25664, 25688, 'left'), (25712, 25762, 'right'), (25880, 25892, 'left'), (25936, 25980, 'left'), (25880, 25924, 'right'), (26070, 26090, 'left'), (26180, 26222, 'right'), (26290, 26372, 'left'), (26480, 26522, 'right'), (26500, 26570, 'left')) for m in range(a + 2, b, 4)]
    [it(a, m, sd, l, face='along', rot=r) for a, m, sd, l, r in (('ak_climbers', 25780, 'right', 8.4, 0), ('ak_walkers', 25990, 'right', 8.4, 180), ('ak_climbers', 26450, 'left', 8.6, 180))]; it('ak_kea', 25842, 'left', 10.2, rot=30)
    P += [put(a, m, sd, l, facing='along', rot=r, clearM=2, unlessBuilt=0) for a, m, sd, l, r in (('nz_waka', 25676, 'left', 13.5, 180), ('nz_ute', 25780, 'left', 13.5, 180), ('nz_wakab', 25766, 'right', 14, 0), ('nz_waka', 25950, 'right', 13.5, 0), ('nz_ute', 26072, 'left', 13.5, 180), ('nz_wakab', 26262, 'left', 14, 180), ('nz_waka', 26350, 'right', 13.5, 0), ('nz_ute', 23636, 'right', 47, 90), ('nz_waka', 23642, 'right', 47, 90), ('nz_ute', 6776, 'left', 12.5, 180), ('nz_waka', 14470, 'right', 8.2, 0), ('nz_waka', 1252, 'right', 8.2, 0))]
    P += [put('nz_haki', m, sd, 8, unlessBuilt=0) for m, sd in ((24, 'right'), (5820, 'right'), (25590, 'right'), (FIN - 30, 'right'), (FIN - 100, 'left'))] + [put('nz_kawhe', m, sd, 11, clearM=6, unlessBuilt=0) for m, sd in ((90, 'left'), (5862, 'right'), (FIN - 180, 'right'))]
    # ---- lupins
    for a, b, sides, out, step in LUPINS:
        for sd in (('left', 'right') if sides == 'both' else (sides,)):
            for l in [8.6 + 5.2 * k for k in range(int((out - 8.6) / 5.2) + 1)]:
                m = a + rg.uniform(0, step); e = step * (1 + l / 60)
                while m < b:
                    if rg.random() < .86 and min(m - a, b - m) > l * rg.uniform(0, 1.2) and not (2040 < m < 2130 and sd == 'right') and not any(q['side'] == sd and abs(q['atM'] - m) < 9 and q['lat'] - l < 9 for q in I if q['asset'] not in ('ak_fence', 'ak_wall')): P.append(put('nz_lupins', round(m, 1), sd, round(max(8.2, l + rg.uniform(-2, 2)), 1), facing='along', rot=90 + rg.randint(-9, 9), scale=round(rg.uniform(.85, 1.25), 2), clearM=0, lean=True, unlessBuilt=2))
                    m += e * rg.uniform(.8, 1.2)
    S['paving'] = [{'fromM': m - 19, 'toM': m + 19, 'reachM': 12, 'color': '#a59f90', 'mesh': False, 'town': False} for m in (1262, 14480, 15772)] + [{'fromM': FIN - 60, 'toM': END, 'reachM': 14, 'color': '#a9a598', 'mesh': False, 'town': False}]
    S['raceDay'] = api['race'](FIN, END, [(0, 134, .4, 2, .8, 'Lake Pukaki'), (5760, 5868, .4, 2, .85, 'Glentanner'), (25760, 25866, .5, 2, .88, 'The village'), (26290, 26340, .45, 2, .88, 'The village'), (FIN - 420, FIN - 128, .8, 2, .93, 'The last straight'), (FIN - 128, END, 1.2, 3, .97, 'Finish')], ['AORAKI', 'CLOUD PIERCER', 'PUKAKI', 'HEAD FOR THE HILL'], 101, api['FLAGS'] + [['h', '#6a4fb0', '#f2efe6', '#d0609c']], kom=[(FIN - 20, 'Aoraki / Mount Cook')])
    info, town = api['info'], api['town']; S['boards'] = [info(56, 'Long White Cloud Classic', f'Aoraki / Mount Cook {END / 1000:.0f} km'), info(330, 'Lake Pukaki'), town(5640, 'Glentanner'), info(12500, 'The moraine', '629 m'), info(14300, 'Tasman River'), info(16640, 'Aoraki / Mount Cook', 'National Park'), info(20120, 'Birch Hill Tarn', side='left'), info(23470, 'Mount Cook Airport'), town(25530, 'Mount Cook Village'), info(27010, 'Aoraki / Mount Cook', '3,724 m')]
    for b in S['boards']: b['front'] = True
