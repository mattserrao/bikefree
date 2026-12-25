"""The shore no road ever reached: granite, trees, water. Boulders and slabs stand where the bank has room for them (land.json), each chapter with its own."""
import base64, json, math, os
import numpy as np
LAND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json'))); RS, STEP = LAND['rs'], LAND['stepM']
KIT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../models/hetchhetchy/shore.json'))); REACH = {k[3:-9]: float(np.hypot(*(np.frombuffer(base64.b64decode(a['position']), '<i2').reshape(-1, 3)[:, ::2].T / KIT['positionScale'])).max()) for k, a in KIT['assets'].items() if k.endswith('_wornrock')}


def rel(m, side, r):
    """the land over the road at metre m, r m out on that side"""
    T = LAND['rel'][side]; i = int(m // STEP); t = m / STEP - i
    def one(row):
        for (a, x), (b, y) in zip(zip(RS, row), zip(RS[1:], row[1:])):
            if r <= b: return x + (y - x) * max(0, r - a) / (b - a)
        return row[-1]
    return one(T[i % len(T)]) * (1 - t) + one(T[(i + 1) % len(T)]) * t


def apply(S, api):
    W, put, R = api['W'], api['put'], api['R']; P = S['place']; bridge = lambda m, pad=14: any(b['fromM'] - pad < m < b['toM'] + pad for b in S['bridges']) or 270 < m < 385
    level = lambda m, sd, r, w=5: math.hypot((rel(m + w, sd, r) + W.ele(m + w) - rel(m - w, sd, r) - W.ele(m - w)) / (2 * w), (rel(m, sd, r + w) - rel(m, sd, max(6.5, r - w))) / (r + w - max(6.5, r - w)))      # the slope there
    def rock(kind, m, sd, r, **o):
        k = round(o.pop('scale', 1) * R.uniform(.9, 1.12), 2); P.append(put(f'hh_{kind}_wornrock', round(m, 1), sd, round(max(r, REACH[kind] * k + 5.4), 1), rot=R.randrange(360), y=o.pop('y', -.3), scale=k, keep=True, clearM=o.pop('clearM', 3), **o))      # (nothing nearer than 5.4 m to the road's middle, however it is turned)
    def strew(a, b, gap, kinds, sides, near, far, steep=.62):
        m = a + R.uniform(0, gap)
        while m < b:
            k = kinds[R.randrange(len(kinds))]; big = 'house' in k; w = 8 if big or 'slab' in k else 4; best = None
            for _ in range(10):      # (the flattest of ten places)
                sd = sides[R.randrange(len(sides))]; x = m + R.uniform(-9, 9); r = R.uniform(near, far) + (8 if big else 3 if 'slab' in k else 0); q = level(x, sd, r, w)
                if not bridge(x) and not (6595 < x < 6680 and sd == 'left') and rel(x, sd, r) + W.ele(x) > 1155 and (best is None or q < best[0]): best = (q, x, sd, r)
            if best and best[0] < min(steep, .24 if 'slab' in k else .5): q, x, sd, r = best; rock(k, x, sd, r, y=round((-1.05 if 'slab' in k else -.25) - q * {'a': 1.8, 'b': 2.4, 'd': 1.2, 'e': 2.0}.get(k, 5 if big else 3.), 2))
            m += gap * R.uniform(.55, 1.5)
    L, B = ('left',), ('left', 'left', 'right')
    strew(400, 2500, 62, ('slaba', 'slabb', 'b', 'slaba', 'd', 'a'), B, 9, 17); strew(2550, 3900, 26, ('a', 'b', 'c', 'd', 'e', 'c'), B, 9, 26)
    strew(3950, 6050, 46, ('c', 'housea', 'e', 'b', 'houseb', 'a'), B, 10, 24); strew(3950, 6050, 80, ('housec', 'housea', 'houseb'), L, 14, 28)
    strew(6100, 9500, 130, ('b', 'd', 'a'), B, 10, 24); strew(9600, 13400, 85, ('a', 'd', 'e', 'b'), B, 9, 22); strew(13500, 17200, 60, ('d', 'a', 'b', 'c'), B, 9, 24); strew(17300, 23400, 110, ('b', 'a', 'c'), B, 10, 22); strew(23500, 28600, 52, ('slaba', 'c', 'slabb', 'housea', 'b', 'e'), B, 10, 20)
    row = lambda a, b, l, sd, e, sp, k=1., **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .22, 'sides': sd, 'scale': k, **o}
    SUGAR = ('sugarpineS0', 'sequoiaS1', 'sugarpineS1'); PINE, CEDAR, OAK, LIVE, SNAG = ('sequoiaS0', 'sequoiaS1'), ('incenseS0', 'redwoodS0', 'incenseS1'), ('blackoakS0', 'blackoakS1'), ('liveoakS0', 'liveoakS1'), ('snag0', 'snag1')
    S['treeRows'] = [row(430, 900, 12, 'left', 34, PINE), row(1150, 1500, 11, 'right', 38, LIVE), row(1560, 1980, 13, 'left', 24, PINE, latToM=40), row(4050, 4500, 13, 'left', 40, LIVE), row(3700, 4350, 13, 'left', 42, PINE, latToM=34), row(4800, 5500, 12, 'left', 34, PINE, latToM=30), row(5450, 6000, 12, 'left', 30, PINE, latToM=34), row(6250, 6900, 13, 'left', 26, OAK, latToM=44), row(7150, 7600, 11, 'both', 30, OAK, 1.1), row(8000, 8700, 14, 'left', 24, OAK, latToM=50), row(8750, 9400, 12, 'left', 34, PINE),
                     row(10150, 11600, 10, 'left', 15, SNAG, latToM=60), row(10150, 11600, 9, 'right', 24, SNAG, latToM=26), row(11650, 12780, 10, 'both', 17, SNAG, latToM=48), row(13100, 13500, 11, 'both', 22, SNAG, latToM=40), row(13650, 15590, 11, 'left', 17, PINE, latToM=55), row(13700, 15300, 10, 'right', 40, PINE), row(16700, 17300, 12, 'left', 22, PINE, latToM=40),
                     row(17350, 18850, 10, 'left', 11, CEDAR, latToM=60), row(17350, 18700, 10, 'right', 19, CEDAR, latToM=24), row(19350, 20200, 10, 'left', 12, SUGAR, latToM=60), row(19400, 20100, 10, 'right', 26, SUGAR, latToM=24), row(20450, 21400, 10, 'left', 12, CEDAR, latToM=60), row(20600, 21350, 10, 'right', 24, CEDAR, latToM=22), row(22050, 23400, 10, 'left', 13, SUGAR, latToM=60), row(22100, 22700, 10, 'right', 25, CEDAR, latToM=24), row(23700, 24300, 13, 'left', 26, PINE, latToM=36), row(24700, 25300, 12, 'left', 34, LIVE), row(25480, 25900, 11, 'left', 42, LIVE, latToM=24), row(26150, 26500, 12, 'left', 34, SUGAR, latToM=36), row(26750, 27100, 11, 'left', 40, PINE, latToM=30), row(27400, 28500, 12, 'left', 26, PINE, latToM=40)]
    # flowers in drifts: lupine through the burn and the meadows
    def drift(a, b, gap, kinds, side, near, far, num):
        m = a
        while m < b:
            sd = side if side != 'both' else R.choice(('left', 'left', 'right')); r0 = R.uniform(near, far)
            for k in range(R.randint(*num)):
                x, r = m + k * 2.0 + R.uniform(-.8, .8), r0 + R.uniform(-1.6, 1.6)
                if not bridge(x) and r > 7.0 and level(x, sd, r, 3) < .30: P.append(put(R.choice(kinds), round(x, 1), sd, round(r, 1), rot=R.randrange(360), y=-.04, lean=True, scale=round(R.uniform(.85, 1.3), 2), keep=True, clearM=0))
            m += gap * R.uniform(.6, 1.4)
    LUP = ('hh_lupine', 'hh_lupineb'); drift(9640, 13500, 44, LUP, 'both', 7, 13, (6, 12)); drift(6300, 9300, 120, LUP, 'both', 7.5, 13, (3, 7)); drift(24100, 25400, 90, LUP, 'right', 7, 10, (3, 7)); drift(26300, 28600, 110, LUP, 'both', 7, 11, (3, 6)); drift(1150, 2300, 120, LUP, 'both', 7, 11, (3, 5))
    # two open coves in the cedar woods: slabs down to the water, trunks the lake left
    for a, b in ((18880, 19310), (21450, 22000)):
        strew(a, b, 34, ('slaba', 'slabb', 'c', 'b'), ('right', 'right', 'left'), 10, 22, .8)
        for m in range(a, b, 50):
            r = min((R.uniform(11, 30) for _ in range(8)), key=lambda q: level(m, 'right', q))
            if level(m, 'right', r) < .2: P.append(put(R.choice(('hh_silverloga', 'hh_silverlogb')), m, 'right', round(r, 1), rot=R.randrange(360), y=0, lean=True, scale=1.15, keep=True, clearM=1.5))
    # a gate of fallen blocks in the last of the cedars, another under the great wall
    for a, b in ((22180, 22520), (5020, 5380), (25950, 26120), (26560, 26740)): strew(a, b, 38, ('houseb', 'housea', 'c', 'housec'), ('left', 'right', 'left'), 8, 24, .5)
    # what the fire left
    for m in range(9650, 13350, 34):
        sd = 'left' if R.random() < .6 else 'right'; r = R.uniform(8, 20)
        if not bridge(m) and level(m, sd, r) < .4: P.append(put(R.choice(('hh_charreda', 'hh_charredb', 'hh_charreda', 'hh_fallen') if level(m, sd, r + 1.5, 7) < .13 else ('hh_charreda', 'hh_charredb')), m, sd, round(r + 2.5, 1), rot=R.randrange(360), y=-.25, scale=round(R.uniform(.9, 1.35), 2), keep=True, clearM=1.5))
    S['burns'] = []
    for a in range(9700, 13500, 700): la, lo = W.at(a + 350, -90); S['burns'].append({'name': 'The old burn', 'lat': la, 'lon': lo, 'lengthM': 900, 'widthM': 560, 'angle': round(W.head(a + 350)) - 90})
    # bleached trunks along the water at the head of the lake
    for m in range(13600, 17200, 60):
        r = min((R.uniform(12, 36) for _ in range(8)), key=lambda q: level(m, 'right', q))
        if not bridge(m) and rel(m, 'right', r) + W.ele(m) > 1154 and level(m, 'right', r, 5) < .16: P.append(put(R.choice(('hh_silverloga', 'hh_silverlogb')), m, 'right', round(r, 1), rot=R.randrange(360), y=-.12, lean=True, scale=round(R.uniform(.9, 1.3), 2), keep=True, clearM=1.5))
    # boulders the Tuolumne breaks on, and those at the feet of the falls
    from . import falls as FL
    def wet(f, a, u, kind, k): la, lo = FL.point(f, a, u); y = float(FL.np.interp(a, [q[0] for q in f['line']], [q[1] for q in f['line']])); P.append(api['pinned'](f'hh_{kind}_wornrock', round(la, 6), round(lo, 6), R.randrange(360), yAbs=round(y - 1.15 * k, 2), scale=round(k, 2), clearM=0, keep=True))
    for a in range(-318, 70, 15): wet(FL.TUOLUMNE, a + R.uniform(-5, 5), R.choice((-1, 1)) * R.uniform(3, 19), 'abde'[R.randrange(4)], R.uniform(.55, 1.15))
    for a, u, kind, k in ((-88, -31, 'c', 1.5), (-84, 30, 'c', 1.3), (-56, -25, 'e', 1.2), (-50, 27, 'c', 1.2), (-26, -24, 'c', 1.1), (-22, 25, 'e', 1.1), (30, 24, 'b', 1.2), (48, -31, 'c', 1.2)): wet(FL.WAPAMA, a, u, kind, k)
    # blocks on every ledge, at both edges of the water and now and then in it: they break the lips
    for f in (FL.WAPAMA, FL.TUEEULALA, FL.RANCHERIA, FL.DOME, FL.CEDAR):
        L = f['line']
        for p, q in zip(L, L[1:]):
            if q[0] - p[0] < 3.5 or (p[1] - q[1]) / (q[0] - p[0]) > .8 or q[0] < L[2][0] or q[0] > L[-2][0]: continue
            big = min(1.5, .42 + q[2] / 22); a = q[0] - 2.6
            for u, k in ((-q[2] * R.uniform(.80, .92), big), (q[2] * R.uniform(.80, .92), big * R.uniform(.8, 1.1)), (q[2] * R.uniform(-.55, .55), big * .62)):
                if abs(a) > 11 and (abs(u) < q[2] * .7 or f in (FL.WAPAMA, FL.TUEEULALA)): wet(f, a + R.uniform(-1.2, .6), u, 'abce'[R.randrange(4)], k * R.uniform(.85, 1.1))
    # blocks as big as houses, come down from the great wall to the very edge of the road
    for m, sd, r, kind, k in ((4120, 'left', 14, 'housea', 1.35), (4680, 'left', 13.5, 'housec', 1.45), (5105, 'left', 13, 'houseb', 1.5), (5128, 'right', 13, 'housea', 1.2), (5330, 'left', 14, 'housec', 1.5), (5560, 'left', 13, 'housea', 1.35)): rock(kind, m, sd, r, scale=k * .82, y=-2.6)
    for m in range(5480, 6120, 48):
        r = min((R.uniform(9, 20) for _ in range(8)), key=lambda q: level(m, 'right', q))
        if level(m, 'right', r) < .22: P.append(put(R.choice(('hh_silverloga', 'hh_silverlogb')), m, 'right', round(r, 1), rot=R.randrange(360), y=-.1, lean=True, scale=1.1, keep=True, clearM=1.5))
    # a giant come down in the storm across the road, high enough to ride under; another beside the road, its root plate up
    for sd, r, kind, k, y in (('left', 14.5, 'housec', 1.75, -.6), ('left', 18, 'c', 1.5, -.5), ('right', 14, 'housea', 1.9, .4), ('right', 14.5, 'housec', 1.5, -2.5), ('right', 10.5, 'c', 1.3, -.8)): rock(kind, 22320 + {'c': 4}.get(kind, 0), sd, r, scale=k, y=y)      # (what holds it)
    P.append(put('hh_spanlog', 22320, 'left', 0, rot=78, y=0, scale=1, keep=True, overRoad=True, clearM=0)); P.extend(put('hh_rootlog', m, sd, 13, rot=t, y=-.3, scale=k, keep=True, clearM=2) for m, sd, t, k in ((11760, 'left', 14, .9), (11900, 'right', 186, .85), (12060, 'left', -10, 1.0), (12230, 'left', 170, .9), (12360, 'right', 8, .8))); P.append(put('hh_rootlog', 18190, 'left', 13, rot=8, y=-.2, scale=1, keep=True, clearM=2)); P.append(put('hh_rootlog', 20060, 'right', 13, rot=172, y=-.4, scale=.9, keep=True, clearM=2))
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 420, 80), (1500, 2700, 26), (2700, 3950, 60), (4380, 5200, 34), (5560, 6060, 70), (18820, 19360, 110), (20220, 20430, 40), (21420, 22040, 110), (24000, 28970, 70), (11700, 12420, 60))]
    for f in FL.ALL:
        for a in range(int(f['line'][0][0]), int(f['line'][-1][0]), 24): la, lo = FL.point(f, a); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': round(float(FL.np.interp(a, [q[0] for q in f['line']], [q[3] for q in f['line']]))) + 4})
    S['placeReachM'] = {k: v for k, v in (('hh_housea_wornrock', 2600), ('hh_houseb_wornrock', 2600), ('hh_housec_wornrock', 2600), ('hh_c_wornrock', 1300), ('hh_charreda', 700), ('hh_charredb', 500), ('hh_fallen', 600), ('hh_spanlog', 1200), ('hh_rootlog', 900), ('hh_silverloga', 600), ('hh_silverlogb', 500), ('hh_lupine', 260), ('hh_lupineb', 260), ('hh_d_wornrock', 500), ('hh_a_wornrock', 900), ('hh_b_wornrock', 900), ('hh_e_wornrock', 900), ('hh_slaba_wornrock', 900), ('hh_slabb_wornrock', 900))}
