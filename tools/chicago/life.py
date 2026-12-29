"""Who and what lives in Chicago on race day: bridges that rise, boats, the pier's wheel, lanterns, the fountain's show, a storm over the lake, trees, crowds at the key places, and the small finds. [chicago, 28 Dec 2026]"""
import math, random
import numpy as np
from shapely.geometry import LineString, Point
from . import land, plan, rd, ways
from .city import G, N8, SIZE, WATER, beside, foot, put
from .rd import *
from .rd import way
T_ = ways.QTOP; LL = lambda p: [round(float(v), 7) for v in plan.ll(p[0], p[1])]; yaw = lambda f: round(math.degrees(math.atan2(-f[0], f[1])), 2)

CROWDS = [(4, 131, 1.2, 3, .95, 'Start'), (1740, 1841, .7, 2, .8, 'The harbour'), (3440, 3520, .7, 2, .85, 'The pier'), (4600, 4851, 1.0, 3, .9, 'The beach'), (5420, 5560, .8, 2, .85, 'Division Street'), (6060, 6161, .9, 2, .85, 'The corner'), (6560, 6660, .8, 2, .85, 'Wells Street'), (7110, 7200, .8, 2, .85, 'The clock house'), (7560, 7741, 1.0, 3, .9, 'Under the first train'), (8120, 8280, .9, 2, .9, 'The Loop'), (8560, 8680, .9, 2, .9, 'Madison Street'), (8960, 9141, 1.1, 3, .92, 'Van Buren Street'), (9400, 9540, 1.0, 2, .9, 'State Street'), (9660, 9761, 1.1, 3, .92, 'Wabash Avenue'), (9830, 10080, 1.0, 3, .9, 'Under the bulbs'), (10200, 10560, 1.25, 3, .97, 'The theatre'), (12044, 12560, 1.3, 4, .97, 'The river'), (13000, 13140, .9, 2, .88, 'Kinzie Street'), (13380, 13520, .9, 2, .88, 'The mills'), (13700, 13951, 1.0, 3, .9, 'Ohio Street'), (14290, 14601, 1.2, 3, .95, 'The two towers'), (14840, 15000, 1.0, 3, .9, 'Michigan Avenue'), (15180, 15300, 1.0, 3, .9, 'The long wall'), (15430, 15600, 1.1, 3, .92, 'The museum'), (15800, 15960, 1.1, 3, .92, 'The last blocks'), (16150, 16752, 1.4, 4, .99, 'The fountain')]


def leaves(M):
    """the drawbridges: each leaf hinges at its bank and turns up by the ride's own metre"""
    up = plan.UPPER; q = rd.at(CLARK)[1] + 12.2
    for x, a, b, back in ((-499, 11640, 11860, 13100), (-762, 12030, 12150, 13100), (-880, 12105, 12235, 13100)):
        for y, f, e in ((q, (0, 1), 0), (321, (0, -1), 14)): M.append({'kind': 'leaf', 'asset': 'br_leaf', 'at': LL((x, y)), 'y': round(up - .1, 2), 'yaw': yaw(f), 'keys': [[a + e, 0], [b + e, 74], [back, 74], [back + 160, 0]]})
    a, b = FR; u = N8(rd.at(b) - rd.at(a)); h = (height(a) + height(b)) / 2 - .12      # the bridge he needs: its road is the model's own (road.floorM)
    for m, f in ((a, u), (b, -u)): M.append({'kind': 'leaf', 'asset': 'br_home', 'at': LL(rd.at(m)), 'y': round(h, 2), 'yaw': yaw(f), 'keys': [[11800, 0], [11960, 66], [12495, 66], [12612, 0]]})
FR = (12641, 12741)


def stand(api):
    S = api['S']; T = S['street']; M = T['movers']; leaves(M); M.append({'kind': 'spin', 'asset': 'lk_wheel', 'at': LL((1113, 774)), 'y': 2.25 + 27, 'yaw': yaw((0, -1)), 'rpm': .5})
    # boats that come and go
    def line(cars, P, speed, offset=0, **o): M.append({'kind': 'line', 'cars': cars, 'path': [LL(p) for p in P], 'y': .02, 'speed': speed, 'offsetM': offset, 'restM': 30, **o})
    line(['bt_tour'], [(1300, 392), (600, 396), (60, 415), (-215, 432), (-330, 372), (-478, 290), (-1180, 284), (-3000, 280)], 3.0); line(['bt_tour'], [(-3000, 270), (-1180, 272), (-478, 274), (-320, 352), (-215, 414), (60, 398), (600, 380), (1300, 372)], 2.8, 1500)
    for i in range(6): line([f"bt_sail{'abcd'[i % 4]}"], [(720 + 90 * i, -1900 + 60 * i), (760 + 150 * i, -900), (980 + 80 * i, -100), (1500 + 60 * i, 200)], 1.7 + .2 * i, 260 * i)
    S['rideBoats'] = {'y': 0, 'foam': [[0, .6], [12000, .9]], 'lit': [[0, .3], [9000, 1]], 'list': [{'asset': 'bt_tall', 'path': [[m, *LL(p)] for m, p in P], 'scale': 1.0, 'wakeM': 30, 'wakeWideM': 9, 'rollDeg': 1} for P in (      # the tall ships go out through the open bridges as the rider comes along the quay
        [(11300, (-430, 296)), (12000, (-560, 282)), (12300, (-820, 280)), (12700, (-1180, 276)), (13400, (-2300, 276))], [(11300, (-560, 284)), (12000, (-700, 286)), (12300, (-960, 284)), (12700, (-1420, 280)), (13400, (-2700, 280))], [(11600, (-250, 424)), (12100, (-420, 330)), (12500, (-640, 280)), (13400, (-760, 280)), (15200, (-800, 280))])] if False else []}
    if not S['rideBoats']['list']: S.pop('rideBoats')
    for P in (      # (as street movers: the kit's own light and lamps)
        [(11500, (-470, 288)), (12000, (-625, 283)), (12200, (-800, 281)), (12380, (-1000, 278)), (12480, (-1165, 274)), (12700, (-1420, 272)), (13600, (-2500, 272))],
        [(11700, (-300, 392)), (12060, (-480, 300)), (12240, (-590, 281)), (12500, (-700, 280)), (14000, (-720, 280)), (16800, (-722, 280))]): M.append({'kind': 'ridden', 'asset': 'bt_tall', 'path': [[m, *LL(p)] for m, p in P], 'y': 0})
    M.append({'kind': 'ridden', 'asset': 'bt_eight', 'path': [[m, *LL(p)] for m, p in ((14300, (40, 420)), (14640, (-150, 432)), (14760, (-225, 424)), (15100, (-420, 330)))], 'y': 0, 'scale': 1.35})
    M.append({'kind': 'ridden', 'asset': 'bt_eight', 'path': [[m, *LL(p)] for m, p in ((7700, (-1240, 276)), (7960, (-1060, 280)), (8060, (-900, 280)), (8600, (-500, 280)))], 'y': 0, 'scale': 1.35})
    # a train that comes over the Wells Street bridge as the rider does, and one that keeps his pace along Wabash
    C = ways.TRACK; P = [(*C.off(s, -2.1), C.h(s) + 1.13) for s in np.arange(ways.T_BR1 + 560, ways.T_IN - 200, -7)]; cars = ['el_cab', 'el_car', 'el_car', 'el_cab']
    M.append({'kind': 'line', 'cars': cars, 'gapM': 14.9, 'path': [LL(p) for p in P], 'ys': [round(p[2], 2) for p in P], 'speed': 9, 'meet': {'atM': 7950, 'fromM': 7560, 'pathM': 560}})
    s0 = ways.TS(*at(9860)); P = [(*C.off(s, 2.1), C.h(s) + 1.13) for s in np.arange(s0, C.len - 10, 7)]; M.append({'kind': 'line', 'cars': cars, 'gapM': 14.9, 'path': [LL(p) for p in P], 'ys': [round(p[2], 2) for p in P], 'speed': 7.6, 'meet': {'atM': 10350, 'fromM': 9880, 'pathM': 530}})


def apply(S, api):
    E = api['END']; ll = lambda p: dict(zip(('lat', 'lon'), LL(p)))
    # ---- trees: planes and limes along the quiet streets, the park, the lake
    S['packs'] = ['alps', 'france']; import json, os; P = json.load(open(os.path.join(plan.ROOT, 'routes/scenes/paris.json'))); S['suite'] = P['suite']; S['suite']['vergeCards'] = {**S['suite']['vergeCards'], 'density': 0}; S['treeTileM'] = 512
    rowt = lambda a, b, e, l, sides, sp, k=.62, **o: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': sides, 'species': sp, 'scale': k, **o}; W = lambda m, sd: ways.half(m) + ways.walk(m, sd)
    S['treeRows'] = [rowt(1080, 3120, 21, 19, 'left', ['platane0', 'tilleul0'], .8, rows=2, rowM=17), rowt(1500, 2900, 58, 14.5, 'right', ['tilleul0'], .5), rowt(3440, 4150, 17, 15.5, 'left', ['platane1', 'platane0'], .66), rowt(5390, 6140, 13, 7.0, 'both', ['platane0', 'tilleul0'], .5), rowt(6210, 7080, 24, 7.3, 'both', ['tilleul0'], .42), rowt(15150, 15440, 12, 15.5, 'left', ['platane0', 'platane1'], .7, rows=2, rowM=14), rowt(15742, 16120, 12, 15.5, 'left', ['platane0', 'platane1'], .7, rows=3, rowM=15), rowt(14408, 14536, 13, 18, 'both', ['tilleul0'], .46, rows=2, rowM=11), rowt(12592, 12630, 11, 15, 'left', ['tilleul0', 'platane0'], .55, rows=3, rowM=11), rowt(16160, 16400, 13, 16.5, 'both', ['platane0', 'platane1'], .66, rows=2, rowM=13), *[rowt(u, v, 19, l, 'left', ['platane0', 'platane1', 'tilleul0'], .72, rows=2, rowM=15) for u, v in ((15170, 15590), (15760, 16080)) for l in (63, 205)], *[rowt(16170, 16420, 18, l, 'both', ['platane0', 'platane1'], .7, rows=2, rowM=17) for l in (62, 128)]]
    # ---- light: a storm over the lake behind him, sunbeams through the tracks
    S['farStorm'] = {'from': LL((9000, -1500)), 'to': LL((8200, 1500)), 'keys': [[0, 1], [9000, 1], [16800, .75]], 'groundM': 0, 'baseM': 900, 'topM': 5200, 'wideM': 15000, 'bow': .5, 'shadeM': 0, 'taper': 1}
    z = lambda a, b, k: [round(a), round(b), k]; S['sunBeams'] = {'zones': [z(LTRACKS + 40, 7900, .5), z(8060, VANBUREN - 20, .6), z(VANBUREN + 20, WABASH - 20, .35), z(WABASH + 20, LAKE - 20, .4)], 'everyM': 24, 'acrossM': 3.2, 'highM': 7, 'wideM': [.7, 1.8], 'k': .55}
    # ---- the finish: the fountain's show, lanterns over the park and on the river
    fx, fy = plan.FOUNTAIN; J = [{'n': 1, 'r': 0, 'to': 0, 'high': 20, 'thick': 1.5, 'up': 10.6}, {'n': 6, 'r': 1.3, 'to': 1.6, 'high': 15, 'thick': .7, 'up': 10.6}, {'n': 40, 'r': 3.4, 'to': 8.8, 'high': 3.2, 'thick': .2, 'up': 10.6}, {'n': 36, 'r': 8.6, 'to': 15, 'high': 3.6, 'thick': .22, 'up': 7.4}, {'n': 48, 'r': 15.2, 'to': 24, 'high': 4.2, 'thick': .24, 'up': 4.6}, {'n': 56, 'r': 41, 'to': 21, 'high': 9.5, 'thick': .26, 'up': .8}, {'n': 12, 'r': 26, 'to': 17, 'high': 6.5, 'thick': .34, 'up': 4}]
    S['fountainJets'] = [{**ll((fx, fy)), 'yM': 5.2, 'rings': J, 'color': '#ffc0d0', 'show': {'fromM': 16200, 'toM': 16800, 'high': 2.1}}]
    x, z_ = rd.xz(fx, fy); a = lambda p, r: dict(zip(('x', 'z', 'r'), (*map(float, rd.xz(*p)), r)))
    S['skyLanterns'] = {'fromM': 15960, 'toM': 17400, 'count': 900, 'areas': [a((fx - 70, fy + 110), 40), a((fx - 90, fy - 100), 40), a((fx + 40, fy + 130), 34), a((fx - 180, fy + 60), 30), a((fx - 170, fy - 70), 30)], 'y': 5.2, 'highM': 120, 'mps': 2.0, 'size': 1.25, 'wind': [-.25, -.1], 'seed': 7}
    ow = lambda a_, b_, s, l, n: {'fromM': a_, 'toM': b_, 'side': s, 'lat': l, 'per100': n, 'y': .06}
    S['waterLanterns'] = {'size': 1.0, 'seed': 9, 'zones': [ow(12040, 12500, 'right', [30, 84], 26), ow(3180, 3190, 'left', [40, 60], 1), ow(FBRIDGE - 30, FBRIDGE + 30, 'right', [8, 170], 120), ow(FBRIDGE - 30, FBRIDGE + 30, 'left', [8, 170], 120), ow(MBRIDGE - 34, MBRIDGE + 34, 'left', [16, 330], 330), ow(MBRIDGE - 34, MBRIDGE + 34, 'right', [16, 330], 330)]}
    hx, hy = __import__('chicago.scene', fromlist=['HERO']).HERO; X, Z = map(float, rd.xz(hx, hy + -24.4)); S['afloat'] = [{'kind': 'lamp', **ll((hx, hy - 24.4)), 'y': 354, 'everyS': 7, 'sizeM': 90, 'color': '#ffe9b8'}, {'kind': 'lamp', **ll((1234, 562)), 'y': 24, 'everyS': 5, 'sizeM': 26, 'color': '#ffd9a0'}]
    S['cityHaze'] = {'glows': [[X, 348, Z, 34, '#ffe0a0', .5], [*map(float, rd.xz(fx, fy)[:1]), 22, float(rd.xz(fx, fy)[1]), 34, '#ff9ac0', .22]], 'beams': [[X, 353, Z, X + 420 * math.sin(b), 398, Z - 420 * math.cos(b), 3, 26, '#ffe9c0', .20] for b in (.5, .5 + math.pi)], 'steam': [[*[round(float(v), 1) for v in rd.xz(*off(m, d))][:1], round(height(m), 1), round(float(rd.xz(*off(m, d))[1]), 1), 7, 3, '#ffd9b0', .5] for m, d in ((8290, 10.5), (8785, -10.5), (9390, 10), (10110, -10), (10590, 10), (13300, 9.6))]}
    # ---- race day
    from italy_scenes import race
    C = CROWDS
    fl = [['us'], ['h', '#22466a', '#f7f5f0', '#c8463a'], ['us'], ['h', '#e2a63c', '#e2a63c']]
    S['raceDay'] = {**race(E - 6, E, C, flags=fl, seed=1927, start=20), 'barriers': [{'fromM': max(0, a_ - 1), 'toM': b_} for a_, b_, *_ in C], 'kmToGo': [10, 5, 3, 2], 'labels': {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'LAKE TO FOUNTAIN'}, 'mild': True, 'paintWords': ['GO GO GO!', 'KEEP ROLLING', 'CHASE THE SUN', 'OUTRUN THE STORM', 'BRIDGE UP!', 'ALMOST HOME', 'LOOP THE LOOP', 'DIG DEEP', 'SPIN IT', 'ONE MORE TURN', 'HELLO LAKE', 'TAILWIND'], 'fanShirts': ['#c8463a', '#22466a', '#f7f5f0', '#e2a63c', '#3f7a5c'], 'cheers': ['GO GO GO!', 'COME ON!', 'ALLEZ!', 'YES!'], 'bankM': 2}
    for q in S['raceDay']['crowd'] + S['raceDay']['barriers']:
        if 12040 < q['fromM'] < 12050: q['sides'] = 'left'      # the river's side stays open: the view is the prize
    S['raceDay']['paint'] = [{'fromM': a_, 'toM': b_, 'perKm': 13, 'words': .85} for a_, b_ in ((20, 130), (4650, 4840), (12060, 12470), (14310, 14600), (16180, 16700))]
    S['company'] = 5; q = lambda a_, b_, n, sd, w=(1.4, 2.9): {'fromM': a_, 'toM': b_, 'per100': n, 'side': sd, 'walk': list(w)}
    S['streetPeople'] = {'seed': 1927, 'smooth': True, 'kerbM': 1.2, 'look': {'shirts': ['#c8463a', '#22466a', '#f4efe0', '#3f7a5c', '#e2a63c', '#7a5a6a', '#8a9aa4', '#2f3236'], 'pants': ['#2c3446', '#3a3a3e', '#8b7a5c', '#4a5060'], 'sleeves': .8, 'skirts': .22, 'jackets': .4, 'caps': .18, 'packs': .16},
        'zones': [z_ for a_, b_, n, w in ((1000, 3180, 4, (1.2, 2.4)), (3340, 4640, 5, (1.2, 2.4)), (5390, 6150, 6, (1.4, 2.8)), (6200, 7900, 9, (1.4, 3.0)), (8050, 9150, 12, (1.4, 3.0)), (9190, 9760, 11, (1.4, 3.0)), (9800, 10740, 13, (1.4, 3.0)), (10780, 11040, 9, (1.4, 3.0)), (12770, 12880, 7, (1.4, 2.8)), (12920, 13600, 9, (1.4, 2.8)), (13640, 14270, 11, (1.4, 2.8)), (14600, 16120, 12, (1.6, 3.8))) for sd in ('left', 'right') for z_ in [q(a_, b_, n, sd, w)]]}
    H = []; Q = random.Random(9)      # groups that stand and look, and the finds: a player under the tracks, the pigeon man, dancers at the stage door
    def group(m, d, n, r, clips=('look', 'phone', 'chat', 'idle', 'chat'), y=None, to=None):
        c = off(m, d)
        for _ in range(n):
            a_ = Q.uniform(0, 6.28); p = c + r * math.sqrt(Q.random()) * np.array((math.cos(a_), math.sin(a_))); X_, Z_ = map(float, rd.xz(*p)); tx, tz = map(float, rd.xz(*(to if to is not None else at(m)))); H.append({'x': round(X_, 2), 'z': round(Z_, 2), 'y': round((height(m) + T_) if y is None else y, 2), 'yaw': round(math.atan2(tx - X_, tz - Z_) + Q.uniform(-.5, .5), 2), 'clip': Q.choice(clips)})
    for m in (12078, 12136, 12196, 12262, 12330, 12392, 12452): group(m, 7.6, 3, .9, ('look', 'phone', 'cheer', 'look'), to=(-1500, 285))
    for m in range(14620, 14700, 9): [group(m, sd * 10.2, 3, 1.2, ('look', 'phone', 'look'), y=height(m) + .16, to=off(m, sd * 60)) for sd in (-1, 1)]
    for i in range(16): a_ = i / 16 * 6.283; p = np.array((fx, fy)) + 50 * np.array((math.cos(a_), math.sin(a_))); m = find(*p, 16300, END); [group(m, float((p - at(m)) @ rd.right(m)), 4, 2.2, ('look', 'phone', 'cheer', 'look'), y=5.12, to=(fx, fy))]
    group(8376.2, 7.3, 3, .5, ('look', 'idle', 'cheer'), to=off(8378.5, 6)); group(8381.4, 7.4, 3, .5, ('look', 'cheer'), to=off(8378.5, 6)); group(8379.4, 6.7, 1, .05, ('idle',)); group(9323.4, -6.3, 1, .1, ('idle',)); group(10400.5, 6.9, 4, .7, ('chat', 'idle', 'phone'))
    # people on the beach, by their umbrellas and at the water's edge
    from .land import ground
    U = [q for q in __import__('chicago.city', fromlist=['ITEMS']).ITEMS if q['asset'][:3] == 'bh_']; Q.shuffle(U)
    for q in U[:46]:
        x, y = q['p']
        for _ in range(Q.choice((1, 2, 2, 3))): a_ = Q.uniform(0, 6.28); p = (x + 1.9 * math.cos(a_), y + 1.9 * math.sin(a_)); X_, Z_ = map(float, rd.xz(*p)); H.append({'x': round(X_, 2), 'z': round(Z_, 2), 'y': round(ground(*p) + .18, 2), 'yaw': round(Q.uniform(-3.1, 3.1), 2), 'clip': Q.choice(('idle', 'chat', 'look', 'phone'))})
    S['streetPeople']['here'] = H
    S['groundFlocks'] = [{'atM': 9328, 'side': 'left', 'lat': 6.2, 'count': 60, 'spreadM': 4.2, 'riseM': 11}, {'atM': 1300, 'side': 'right', 'lat': 24, 'count': 26, 'spreadM': 10, 'riseM': 14}, {'atM': 4560, 'side': 'right', 'lat': 26, 'count': 30, 'spreadM': 12, 'riseM': 13}]
    S['life'] = {'kit': 'coast', 'name': 'the lakefront', 'gulls': 14, 'moments': []}
    S['road']['floorM'] = [FR[0], FR[1]]
