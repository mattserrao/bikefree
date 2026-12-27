"""The open country (km 6.4–34.9): wide and empty, and every couple of kilometres one thing too large to miss: an inn, the great well and its caravan, a river without water, black stones and a giant ammonite, a doorway with the dunes in it, the wall of sand, a lake with flamingos,
the first dunes, Hassilabied."""
import math, random
from merzouga import plan as P, way as W
from merzouga.put import Put, trees
TA = ('tamaris0', 'tamaris1')


def apply(S, api):
    put = Put(S); R = random.Random(1911); place = S['place']; old = lambda a, m, sd, l, **o: place.append({'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'facing': 'road', **o})
    # ---- the last palms, one after another further apart; then none
    for a, b, e in ((6380, 6700, 26), (6700, 7100, 60)): trees(S, a, b, e, 14, 70)
    # ---- km 8.1: the inn at the edge of nothing
    old('ma_auberge', P_INN := 8130, 'left', 30, clearM=18); put('mz_khaima1', P_INN + 52, -17); put('mk_rugs', P_INN - 26, -9.4); put('mk_potstack', P_INN - 14, -9); put.folk(P_INN + 6, -8.5, 8, 16, 'mixed', 'road'); put.herd('dromedarySaddle', P_INN + 96, -17, 5, 7); old('ma_quatre', P_INN - 40, 'left', 9, facing='along', rot=90, clearM=3); trees(S, P_INN - 60, P_INN + 60, 15, 46, 60, 'left')
    # ---- km 9.6: a football pitch on the pale pan
    for d, r in ((-24, 180), (24, 0)): put('mk_goal', 9600 + d, 30, 'along', rot=r)
    put.folk(9600, 18, 18, 40, 'cheer', 'around', .85, 24); put.folk(9600, 11, 8, 26, 'mixed', 'away', .5, 2)
    # ---- km 11.15: the great well; a file of loaded camels comes in to it from far out on the right, another has drunk and leaves on the left
    w = P.WELL; put('mz_well', w, -17, rot=0, scale=1.35); trees(S, w - 40, w + 66, 11, 38, 58, 'left'); trees(S, w + 20, w + 80, 13, 40, 60, 'right')
    S['camelTrain'] = [{'path': [[w - 640, 150], [w - 480, 78], [w - 330, 38], [w - 190, 20], [w - 90, 14.5], [w - 20, 14], [w + 40, 15.5]], 'count': 34, 'gapM': 4.4, 'atM': .90, 'mps': .75, 'kind': 'camelLoad', 'riders': 0, 'scale': 1.25}, {'path': [[w - 6, -28], [w + 60, -20], [w + 150, -15], [w + 270, -16], [w + 420, -34], [w + 640, -110]], 'count': 22, 'gapM': 4.4, 'atM': .62, 'mps': .8, 'kind': 'camelLoad', 'riders': 0, 'scale': 1.25}]
    put.herd('dromedarySaddle', w + 2, -26, 7, 9, scale=1.2); [put(f'mz_camel{i % 3}', w + 66 + 7 * i, 19 + 3 * (i % 2), rot=R.uniform(-50, 50), scale=1.2) for i in range(6)]; put('mz_khaima0', w + 34, -40, rot=-12); put('mz_khaima0', w + 84, 34); put('mz_khaima1', w + 104, 30, rot=14); put('ds_fire', w + 74, 14); put.folk(w + 12, -9, 9, 16, 'talk'); put.folk(w + 74, 11, 9, 14, 'mixed'); put.folk(w - 16, -9, 6, 8, 'cheer', 'road')
    # ---- km 13.4–14: the dry river, tamarisks on its banks, a flock in their shade
    trees(S, 13330, 13960, 11, 8, 80, 'both', TA); put.herd('goatBrown', 13640, 16, 22, 14, flock=True); put('mz_khaima1', 13720, -26); put.folk(13716, -14, 4, 6, 'talk')
    # ---- km 14.3–20, 20.9–21.8: black stones, thick and thin; nothing else grows or stands
    def stones(a, b, step, k):
        m = a
        while m < b: sd = R.choice((-1, 1)); put(f'mz_rocks{R.randrange(4)}', m, sd * (6.4 + 34 * R.random() ** 1.6), rot=R.uniform(0, 360), scale=round(R.uniform(.8, k), 2), foot=False); m += step * R.uniform(.5, 1.5)
    stones(10300, 13100, 26, 1.3); stones(14300, 17500, 7.5, 1.9); stones(17500, 19950, 10, 1.7); stones(20850, 22500, 8, 1.8); stones(22700, 25900, 40, 1.2)
    # ---- km 16: the sea that was here: an ammonite taller than a man, tables of polished stone
    f = P.FOSSIL; put('mz_ammo', f, 15, 'along', rot=188, scale=1.5); old('ma_fossils', f + 16, 'right', 12, clearM=5); old('ma_fossils', f - 26, 'right', 13, clearM=5); put('mz_khaima1', f + 34, 21); old('ma_quatre', f + 52, 'right', 9.5, facing='along', rot=90, clearM=3); put.folk(f + 20, 7, 6, 12, 'mixed', 'around', .2); put('mz_ammo', f + 60, -13, 'along', rot=172, scale=.8)
    # ---- km 18: a doorway with nothing behind it but the desert and, small in it, the dunes
    d = P.DOOR; x, z = W.plan(d, -21); ex, ez = W.plan(d - 62, -.3); put.at('mz_porte', x, z, (ex, ez), scale=1.15); h = math.atan2(x - ex, z - ez)
    for i, (u, v, k, t) in enumerate(((-11, 4, 1, 8), (12, 7, 0, -12), (-20, 13, 0, 62), (22, 20, 2, 30), (9, 27, 2, 75), (-18, 32, 1, 5), (-30, 26, 2, 20), (30, 9, 1, 70))): put.at(f'mz_wall{k}', x + u * math.cos(h) + v * math.sin(h), z - u * math.sin(h) + v * math.cos(h), 145 + t)
    put('kasruine', d + 150, 44, rot=20); put('mk_rugs', d - 16, -10.4); put.folk(d - 2, -7.6, 3, 5, 'talk', wide=1.2)
    # ---- km 20.35: a thin dry river, the nomads who have seen what comes: camels down, tents tied
    trees(S, 20230, 20480, 10, 8, 70, 'both', TA); put('mz_khaima0', 20560, 24, rot=10); put('mz_khaima1', 20586, 27, rot=-16); [put(f'mz_camel{i % 3}', 20610 + 6.5 * i, 15 + 3 * (i % 2), rot=70 + R.uniform(-14, 14), scale=1.15) for i in range(7)]; put.folk(20572, 13, 6, 10, 'talk')
    [put(f'mz_camel{i % 3}', 22080 + 7 * i, -(11 + 3 * (i % 2)), rot=95 + R.uniform(-10, 10), scale=1.15) for i in range(6)]; put.folk(22102, -8.2, 5, 9, 'sit', 'away')      # (inside it: a caravan waits, backs to the wind)
    S['roadDust'] = [{'fromM': 21500, 'toM': 22900, 'color': '#c89664', 'amount': 1, 'highM': 3.4, 'wideM': 9}, {'fromM': 27900, 'toM': 31300, 'color': '#e2ab7c', 'amount': .42, 'highM': .9, 'wideM': 8}, {'fromM': 33300, 'toM': 34700, 'color': '#e8b084', 'amount': .4, 'highM': .9, 'wideM': 8}]      # (sand that runs over the road)
    # ---- the skyline of the open side: table mountains, one behind another, that turn slowly as one rides by; none where the sun goes down
    for m, l, k, s, r in ((7700, 820, 0, 4.6, 30), (8500, 1500, 2, 6.6, 110), (8900, 1350, 1, 5.2, 20), (9700, 720, 2, 5.6, 100), (10900, 1150, 1, 5., 50), (9900, 2100, 0, 7.5, 60), (11900, 900, 0, 4.4, 15), (12700, 1500, 1, 6.6, 80), (13900, 2300, 2, 8.5, 0), (15300, 1050, 2, 5.4, 40), (16300, 1700, 1, 7.4, 120), (17900, 1250, 0, 5.6, 70), (18900, 1900, 2, 8., 10), (20600, 1500, 1, 5.6, 45)): x, z = W.plan(m, l); put.at(f'mz_gara{k}', x, z, r, scale=s, foot=False)
    # ---- before the inn: nomads on the move; past the storm: an old caravan fort, its corner towers still up, camels resting in its lee
    put('mz_khaima0', 7180, 24, rot=12); put('mz_khaima1', 7212, 28, rot=-10); put.herd('goatBrown', 7120, 13, 16, 12, flock=True); put.folk(7190, 12, 4, 7, 'talk'); put('mz_wall2', 7560, -22, rot=30); put('mz_wall0', 7590, -26, rot=75)
    q = 23330
    for a_, u, v, r_, k_ in (('tour', 0, 34, 0, 1.2), ('tour', 52, 34, 0, 1.2), ('kasruine', 26, 62, 8, 1.2), ('mz_wall0', 14, 33, 0, 1.25), ('mz_wall1', 25, 33, 4, 1.15), ('mz_wall0', 38, 33, -3, 1.2), ('mz_wall2', 55, 50, 88, 1.3), ('mz_wall1', 0, 50, 90, 1.3)): put(a_, q + u, v, rot=r_, scale=k_, foot=False)
    [put(f'mz_camel{i % 3}', q + 6 + 6.5 * i, 20 + 2.5 * (i % 2), rot=R.uniform(-30, 30), scale=1.15) for i in range(6)]; put.folk(q + 28, 12, 5, 9, 'talk'); trees(S, 23760, 23900, 12, 10, 50, 'right', TA)
    # ---- km 24.3–25.3: the lake
    lake(S, put, R)
    # ---- km 27.2 and on: the first sand
    trees(S, 27080, 27330, 9, 8, 70, 'both', TA); put('mz_khaima0', 26420, 26, rot=8); put.herd('dromedarySaddle', 26470, 20, 6, 9); put('mz_khaima1', 28360, 22); put.folk(28356, 12, 4, 6, 'talk')
    crest(S, put)
    # ---- km 29.5: the village that the sand took: roofs, a tower and broken walls, sunk to their shoulders, on the open side of the road
    for a, m, l, deep, rot, k in (('tour', 29560, 34, 2.6, 8, 1.1), ('kasruine', 29610, 52, 2.8, -20, 1.), ('dar4', 29505, 31, 1.9, 6, 1.), ('dar0', 29655, 30, 2.3, -9, 1.), ('dar7', 29700, 46, 2.7, 14, 1.), ('mz_wall0', 29482, 24, 1.2, 80, 1.1), ('mz_wall1', 29532, 22, 1.6, 12, 1.), ('mz_wall0', 29584, 21, 1.5, 4, 1.), ('mz_wall2', 29630, 22, 2.6, 30, 1.), ('mz_wall1', 29676, 23, 1.7, 96, 1.), ('mz_wall0', 29730, 26, 1.9, -12, 1.), ('mz_wall2', 29545, 58, 2.4, 40, 1.), ('mz_wall1', 29660, 66, 1.8, 70, 1.2), ('mz_wall0', 29450, 40, 1.7, 30, 1.)):
        x, z = W.plan(m, l); put(a, m, l, rot=rot, scale=k, y=round(W.ele(m) - deep, 2), foot=False)
    hassi(S, put, R, old)


def lake(S, put, R):
    x, z, l, w, a, lev = P.lake(); la, lo = W.latlon(x, z); A, B = P.LAKE - 520, P.LAKE + 520; S['stillLake'] = {'lat': round(la, 6), 'lon': round(lo, 6), 'fromM': A + 40, 'toM': B - 40, 'easeM': 110, 'ripple': .5, 'strong': .85, 'whole': True}
    u = (math.sin(a), -math.cos(a)); v = (math.cos(a), math.sin(a))
    n = 0
    for i in range(46):      # (they wade in a long loose band along the near side, thicker in the middle)
        t = R.gauss(-20, 170); s = R.uniform(38, 118) if i % 4 else R.uniform(-20, 40); px, pz = x + u[0] * t + v[0] * s, z + u[1] * t + v[1] * s
        if P.in_lake(px, pz) < 7: continue
        put.at(f'mz_flam{i % 4}', px, pz, R.uniform(0, 360) * 1.0, y=round(lev - .02, 2), scale=round(R.uniform(1.25, 1.6), 2), foot=False); n += 1
    S['groundFlocks'] = [{'atM': m, 'side': 'left', 'lat': d, 'count': c, 'spreadM': 16, 'riseM': r, 'span': 1.7, 'body': '#f2a9a4', 'back': '#ee9a96', 'wing': '#e0605c'} for m, d, c, r in ((P.LAKE - 60, 62, 60, 120), (P.LAKE + 210, 74, 50, 150))]
    for i in range(70): t = -500 + 1000 * i / 70 + R.uniform(-6, 6); s = 142 * math.sqrt(max(0, 1 - (t / 520) ** 2)) + R.uniform(-2, 7); px, pz = x + u[0] * t + v[0] * s, z + u[1] * t + v[1] * s; abs(P.in_lake(px, pz)) < 14 and W.near(px, pz)[0] > 6 and put.at(f'ds_tuft{i % 2}', px, pz, R.uniform(0, 360) * 1.0, scale=round(R.uniform(1.2, 2.2), 2), foot=False)
    put.folk(P.LAKE - 190, -7.0, 6, 9, 'cheer', 'away', .3, 2); put.folk(P.LAKE + 90, -7.0, 5, 8, 'mixed', 'away', .2, 2); put.herd('dromedary', P.LAKE + 330, -9, 6, 8); print('flamingo parties', n)


def crest(S, put):
    """two small finds on the dunes near the road: a fox looking down from a crest, a boy on a board"""
    C = [(W.near(x, z), x, z, h, w, wide) for x, z, h, w, wide in P.small()]; C = [(float(n[1]), float(n[0]), float(n[2]), x, z, h, w, wide) for n, x, z, h, w, wide in C]
    from merzouga import ground as G
    top = lambda x, z: float(G.floor(*(__import__('numpy').array([q]) for q in (x, z)))[0] + P.dunes(*(__import__('numpy').array([q]) for q in (x, z)))[0])
    for what, lo, hi, tall in (('fox', 28500, 29500, 2.8), ('boy', 29500, 30900, 5.2)):
        m, r, sd, x, z, h, w, wide = min((q for q in C if lo < q[0] < hi and q[5] > tall), key=lambda q: q[1]); u = (math.sin(w), -math.cos(w)); d = -.06 * wide - (1.0 if what == 'fox' else -2.2); px, pz = x + u[0] * d, z + u[1] * d
        if what == 'fox': put.at('mz_fennec', px, pz, tuple(W.plan(m - 30)), y=round(top(px, pz) - .06, 2), scale=1.35)
        else: put.at('mz_slide', px, pz, (px + u[0], pz + u[1]), y=round(top(px, pz) - .02, 2), scale=2.6); put.folk(m, sd * max(7, r - wide * .5 - 4), 6, 9, 'cheer', 'away', .8, 2)
        print(what, round(m), round(r * sd), 'crest', round(h, 1)); S.setdefault('_finds', {})[what] = (round(m), round(px, 1), round(pz, 1))
    json_ = __import__('json'); os_ = __import__('os'); json_.dump(S.pop('_finds'), open(os_.path.join(W.ROOT, 'tools/merzouga/finds.json'), 'w'))


def hassi(S, put, R, old):
    """Hassilabied: earth houses under palms on the dunes' side, a street of wares, lamps lit; then the last inns before the great sand"""
    a, b = P.HASSI; K = ('dar0', 'dar3', 'dar4', 'dar7')
    for i, m in enumerate(range(a + 20, b - 10, 27)):
        put(K[i % 4], m, 15 + 2 * (i % 2), rot=R.uniform(-5, 5)); put(K[(i + 2) % 4], m + 11, -(15 + 2.5 * (i % 3 == 0)), rot=R.uniform(-5, 5)); i % 2 and put(K[(i + 1) % 4], m + 5, 36, rot=R.uniform(-10, 10)); i % 3 == 0 and put(K[(i + 3) % 4], m + 3, -38, rot=R.uniform(-10, 10))
    for i in range(12): m = a + 18 + 27 * i; sd = 1 if i % 2 else -1; put(('mk_pots', 'mk_rugs', 'mk_basketsell', 'mz_melons', 'mk_lampsell', 'mk_potstack')[i % 6], m + 8, sd * 8.0, rot=R.uniform(-8, 8)); put.folk(m + 2, -sd * 6.8, 4, 8, ('talk', 'mixed', 'cheer')[i % 3], ('around', 'around', 'road')[i % 3], .3)
    trees(S, a - 20, a + 420, 13, 10.5, 13, 'both')
    put('kasc', a + 330, -46); put('tour', a + 770, 42); old('ma_mosque', a + 560, 'right', 52, clearM=12); put.row(['mk_rugs', 'mk_lampsell', 'mk_potstack', 'mz_sacks', 'mk_tagines', 'mk_basketsell', 'mz_dates'], a + 330, b - 300, 8.2, 14, R, 2); put.row(['mz_sacks', 'mk_rugs', 'mk_pots', 'mz_melons', 'mk_lampsell'], a + 340, b - 310, -8.2, 15, R, 2)
    trees(S, a - 60, b + 40, 17, 28, 80, 'both'); [put('mk_torch', m, sd * 6.6) for m in range(a + 30, b, 60) for sd in (-1, 1)]; [put.folk(m, 6.6 * (1 if m % 4 else -1), 5, 10, ('mixed', 'talk', 'cheer')[m % 3], ('around', 'around', 'road')[m % 3], .25) for m in range(a + 60, b - 20, 83)]
    m = P.MERZ; old('ma_kasbah', m + 40, 'left', 44, clearM=14); old('ma_auberge', m - 90, 'left', 40, clearM=16); put('mz_khaima0', m + 120, -24); [put('mk_torch', m + d, -8) for d in range(-120, 140, 40)]; put.herd('dromedarySaddle', m + 170, -16, 8, 10); trees(S, m - 160, m + 150, 19, 26, 66, 'left'); put.folk(m + 20, -8, 8, 24, 'cheer', 'road'); [put(f'mz_camel{i % 3}', m - 10 + 7 * i, -(14 + 3 * (i % 2)), rot=R.uniform(-40, 40), scale=1.15) for i in range(5)]
