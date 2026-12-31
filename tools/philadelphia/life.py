"""Who and what lives in Philadelphia this morning. All metres are the ride's own. [philadelphia, 30 Dec 2026]"""
import math, random
import numpy as np
from . import plan, rd
from .rd import at, find, LASTSTEP, PK0, PK1, BFB, CHESTNUT, DELAWARE, ELIN, FRANKFORD, FRONT1, HALL6, AMERICAN, BOATS, BREWERY, BROAD1, BROAD2, COLLEGE, COLLEGE2, CREST, ELOUT, END, FAIRMOUNT, FITZWATER, GIRARD, HALLIN, HALLOUT, KELLY, LOGANOUT, MORRIS, OVAL, PARKWAY, RAMP0, SEDGLEY, height, off, was, way
from .road import half, walk
from . import city, sights
LL = lambda p: [round(float(v), 7) for v in plan.ll(p[0], p[1])]
R = random.Random(228)
def stand(api): pass


def town_(): from . import town; return town
def spots():
    """where everyone goes at the top: on the terrace behind and beside him, on the great steps before him, close about him, with a lane left open behind for the picture"""
    e, u, r = at(END), way(END), rd.right(END); top = np.array(plan.TOP, float); ax = N9(top - plan.FOOT); P = []; q = random.Random(5); y0 = height(END); T = sights.TREADS
    for rad, n in ((1.75, 7), (2.7, 11), (3.7, 15), (4.8, 19), (6.0, 24), (7.3, 28), (8.7, 32), (10.2, 36), (11.8, 38), (13.4, 40)):
        for i in range(n):
            a = (i + .5 * (int(rad * 10) % 2)) / n * 6.283 + q.uniform(-.07, .07); f, s = rad * math.cos(a), rad * math.sin(a) + 1.54
            if f < .9 and abs(s - 1.54) < 1.45 + .20 * max(0, -f) or 0 <= f < 3.2 and abs(s - 1.54) < 1.4: continue      # (the lane for the camera; and room before his wheel)
            p = e + u * f + r * s; along = float((p - top) @ ax); foot_ = float(np.hypot(*(top - plan.FOOT))); h = (y0 + .0) if along > .3 else plan.PLAZA + float(np.interp(foot_ + along, [t[0] for t in T], [t[1] for t in T]))
            if along < .3 and abs(float((p - top) @ np.array((ax[1], -ax[0])))) < 3.5: continue      # (the ramp's kerb)
            x, z = rd.xz(*p); P.append([round(x, 2), round(z, 2), round(h + .03, 2)])
    return P
N9 = lambda v: np.array(v, float) / np.hypot(*v)
def relay():
    """the company of the morning: nobody until Columbia Avenue, hundreds on the Parkway, all of them up the steps"""
    k = [(was(2280), 0), (was(2400), 1), (FRANKFORD - 300, 1), (FRANKFORD, 2), (AMERICAN, 2), (GIRARD, 3), (GIRARD + 400, 4), (BROAD1, 5), (COLLEGE, 7), (COLLEGE2 + 60, 9), (BREWERY, 12), (KELLY + 200, 13), (SEDGLEY, 17), (FAIRMOUNT + 200, 24), (CREST, 40), (BROAD2 + 100, 60), (was(17400), 80), (HALLIN, 100), (PARKWAY + 100, 135), (LOGANOUT, 165), (OVAL, 198), (END, 198)]      # (31 Dec, the owner: fewer, earlier; as many as before at the end)
    out = [(0, 2.2, 3.6), (ELIN - 40, 2.2, 3.4), (ELOUT + 20, 2.2, 3.6), (PK0 - 30, 2.2, 3.4), (PK0 - 6, 2.0, 2.5), (PK1 + 6, 2.0, 2.5), (PK1 + 30, 2.2, 3.6), (GIRARD, 2.2, 4.4), (BREWERY, 2.2, 3.9), (FAIRMOUNT, 2.2, 4.1), (BROAD2 + 60, 2.2, 5.4), (HALLOUT, 2.2, 5.0), (LOGANOUT + 60, 2.0, 4.6), (OVAL - 90, 1.75, 4.6), (RAMP0 - 60, 1.7, 5.0), (RAMP0 - 6, 3.7, 9.5), (LASTSTEP - 6, 3.7, 12), (LASTSTEP + 4, 2.4, 9), (END + 6, 2.2, 9)]
    h = []; last = None
    for m in range(0, int(END), 10):
        v = half(m)
        if v != last: h += ([[m - 10, last]] if last else []) + [[m, v]]; last = v
    return {'count': [list(q) for q in k], 'lat': [list(q) for q in out], 'half': h, 'mid': [[0, .75], [OVAL - 120, .75], [OVAL - 60, 1.4], [RAMP0 - 60, 1.4], [RAMP0 - 10, .5], [LASTSTEP, 0]], 'tight': [[HALLOUT, 0], [LOGANOUT + 60, .3], [OVAL - 60, .9], [RAMP0 - 30, 1], [LASTSTEP, 1], [LASTSTEP + 3, 0]], 'round': {'fromM': LASTSTEP + 1, 'spots': spots()}, 'steps': {'fromM': city.FOOT_M, 'ramp': 3.36, 'y0': plan.PLAZA, 'at': [[round(city.FOOT_M + a, 2), b] for a, b in sights.TREADS]}, 'bikes': [[0, 1], [ELIN, 1], [ELOUT + 60, .7], [GIRARD, .5], [COLLEGE2, .34], [BROAD2, .30], [HALLOUT, .22], [RAMP0 - 220, .16], [RAMP0 - 90, 0]], 'kids': [[0, 1], [GIRARD, .95], [COLLEGE2, .8], [FAIRMOUNT, .62], [BROAD2, .5], [END, .5]], 'kerbM': .15, 'toM': END - 26, 'endM': END, 'raceLat': [[0, 3.9], [BROAD2, 3.9], [BROAD2 + 80, 4.6], [END, 4.6]], 'clear': [[TROLLEY[0] - 40, TROLLEY[1] + 60, -1], [town_().CREW[0] - 20, town_().CREW[1] + 30, -1]], 'aheadM': 48,
            'first': {'stretches': [[ELOUT - 60, GIRARD - 40], [GIRARD + 300, was(10900)], [COLLEGE2 - 200, town_().CREW[0] - 90], [BREWERY + 40, KELLY + 150], [BOATS + 100, CREST], [BROAD2 + 200, HALLIN], [PARKWAY + 150, RAMP0 - 30]], 'lat': -2.35, 'lead': 7.5, 'h': .68, 'hat': '#d0201a', 'coat': '#3f5f8c', 'legs': '#4a3a2c', 'skin': '#83543a'}}


def person(m, d, face, clip='idle', y=None, **o):
    """someone at metre m, d right of the middle; face: a direction on the map (east, north)"""
    x, z = rd.xz(*off(m, d)); return {'x': round(x, 2), 'z': round(z, 2), 'y': round(height(m) + (city.T_ if abs(d) > half(m) else 0) if y is None else y, 2), 'yaw': round(math.atan2(face[0], -face[1]), 2), 'clip': clip, **o}


SMOKE = []
def crowd(a, b, sd, every, clips, lat=.9, wob=.5):
    """people along the kerb from a to b, looking at the road and a little at whoever comes"""
    o = []
    for m in np.arange(a, b, every):
        q = m + R.uniform(-every, every) * .4; r = rd.right(q); o.append(person(q, sd * (half(q) + lat + R.uniform(0, wob)), -r * sd - way(q) * R.uniform(.2, .9), R.choice(clips)))
    return o
def movers():
    """what goes by: a train overhead, one on the great bridge, a trolley at his side, two eights on the river"""
    P = lambda p: LL(p); y = 5.4 + 2.1; a, b = ELIN + 6, ELOUT - 18; ua, ub = way(a), way(b)
    line = [at(b) + ub * d for d in np.arange(230, 0, -20.0)] + [at(m) for m in np.arange(b, a, -10.0)] + [at(a) - ua * d for d in np.arange(0, 231, 20.0)]; ys = [height(b) + y] * 12 + [height(m) + y for m in np.arange(b, a, -10.0)] + [height(a) + y] * 12
    r = lambda p, i: p + 2.75 * np.array((-(line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)])[1], (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)])[0])) / np.hypot(*(line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]))
    M = [{'kind': 'line', 'cars': ['el_car'] * 5, 'gapM': 15.9, 'path': [P(r(p, i)) for i, p in enumerate(line)], 'ys': [round(v, 2) for v in ys], 'speed': 11, 'restM': 420, 'meet': {'atM': ELIN + 250, 'fromM': ELIN - 60, 'pathM': 640}}]
    M.append({'kind': 'ridden', 'asset': 'hb_tug', 'y': .0, 'scale': 1.25, 'path': [[round(float(m)), *P(off(m + a, d))] for m, a, d in TUG]})
    B = city.BRIDGE; c, u, v = B['c'], B['u'], B['v']; M.append({'kind': 'line', 'cars': ['el_car'] * 6, 'gapM': 15.9, 'path': [P(c + v * 16.6 + u * d) for d in (900, 700, 400, 0, -300, -480)], 'ys': [42.0] * 6, 'speed': 14, 'restM': 500, 'meet': {'atM': BFB - 110, 'fromM': BFB - 560, 'pathM': 880}})
    M.append({'kind': 'escort', 'asset': 'ca_trolley', 'fromM': TROLLEY[0], 'toM': TROLLEY[1], 'off': [[13]], 'lats': [[TROLLEY[0], -3.25], [TROLLEY[1] + 400, -3.25]]})
    M.append({'kind': 'escort', 'asset': 'ca_plow', 'fromM': FITZWATER + 300, 'toM': CHESTNUT - 95, 'off': [[27]], 'lats': [[FITZWATER, -2.5], [CHESTNUT + 400, -2.5]]})
    for d, lead, s0, s1 in ((24, 34, KELLY + 120, BOATS - 90), (34, 25, KELLY + 300, BOATS - 60)):
      for k in range(6): M.append({'kind': 'ridden', 'asset': f'ro8_{k}', 'frame': [k, 6, 2.1, d * .02], 'y': .72, 'scale': 1.15, 'path': [[round(float(m)), *P(off(m + lead + 5 * math.sin(m / 70), min(d, d)))] for m in np.arange(s0, s1, 25.0)]})
    return M
TROLLEY = (GIRARD + 90, BROAD1 - 40); QUAYFIRES = tuple(map(was, (4340, 4585, 5235, 5410, 5640)))

# the tug: down the river ahead of him, out round the end of the pier, in again under the great bridge, until the freighter hides it. (his metre as first built, how far ahead of him, how far out)
_T = np.array([(4225, 104, 42), (4370, 88, 44), (4430, 100, 78), (4480, 126, 160), (4540, 130, 166), (4600, 128, 126), (4660, 116, 84), (4800, 92, 78), (4900, 66, 80), (5010, 10, 80)], float)
TUG = [(m, float(np.interp(m, [was(v) for v in _T[:, 0]], _T[:, 1])), float(np.interp(m, [was(v) for v in _T[:, 0]], _T[:, 2]))) for m in np.arange(was(4225), was(5010), 9.0)]


def QF(m): from .land import quay; return max(11.2, quay(m) - 6.5) if quay(m) > 20 else quay(m) - 4.2
def apply(S, api):
    H = []
    for m, d, sd in city.VENDORS:      # behind the stalls, looking over them at the road
        r = rd.right(m); a = R.uniform(-.7, .7); f = -r * sd * math.cos(a) + way(m) * math.sin(a) - way(m) * .35; H.append(person(m, d, f, R.choice(['idle', 'look', 'chat', 'wave', 'idle', 'chat'])))
    for m, d, sd in city.FIRES:      # two or three at every fire, hands to the warmth
        for a in R.sample([.2, 1.5, 2.6, 3.6, 4.6], R.choice((2, 3))):
            v = np.array((math.cos(a), math.sin(a))) * .82; p = off(m, d) + v; q = (p - rd.at(m)) @ rd.right(m)
            if abs(q) < half(m, sd) + .25: continue
            H.append(person(m + v @ way(m), q, -v, R.choice(['idle', 'look', 'chat'])))
    for c, sd in city.TRUCKS:      # two men unload the truck
        for dm, dd, f, cl in ((-1.5, 1.5, 1, 'chat'), (-3.3, 1.7, -1, 'look')): H.append(person(c + dm, sd * (half(c, sd) + dd), way(c) * f, cl))
    for m, d, sd in city.GUESTS:      # who buys, between two stalls
        if R.random() < .62: H.append(person(m, d, way(m) * R.choice((-1, 1)) + rd.right(m) * sd * .5, R.choice(['pockets', 'look', 'chat', 'idle'])))
    mid = (city.SQ0 + city.SQ1) / 2; q0 = city.ma(mid)      # round the big fire on the crossing, two deep where there is room
    for i in range(26):
        ring = i >= 13; a = (i % 13) / 13 * 6.283 + .24 * ring + R.uniform(-.1, .1); v = np.array((math.cos(a), math.sin(a))); p = city.ax(mid, city.BIG_D) + v * (R.uniform(2.05, 2.35) if not ring else R.uniform(3.2, 3.8)); m = find(*p, q0 - 12, q0 + 12); q = float((p - rd.at(m)) @ rd.right(m))
        if q > -(half(m, -1) + .35): continue
        H.append(person(m, q, -v, R.choice(['idle', 'look', 'chat', 'pockets', 'crossed', 'clap'] if not ring else ['idle', 'chat', 'pockets', 'phone'][:3])))
    for sd in (-1,):      # some look on from in front of the shops
        for a in (city.SQ0 + 14, city.SQ1 - 15): p = city.ax(a, sd * R.uniform(12.6, 13.6)); m = find(*p, q0 - 30, q0 + 30); H.append(person(m, float((p - rd.at(m)) @ rd.right(m)), -city.AR * sd, R.choice(['pockets', 'chat', 'look'])))
    from . import town as TW
    white = {'shirts': ['#eef0ee', '#e2e6e6'], 'pants': ['#d9dcdc', '#3a3f48'], 'sleeves': 1, 'jackets': 1, 'caps': 1, 'beanies': 0, 'skirts': 0, 'packs': 0, 'kids': 0}; red = {'shirts': ['#b8252a'], 'pants': ['#1f2430'], 'sleeves': 1, 'jackets': 1, 'caps': 1, 'beanies': 0, 'skirts': 0, 'packs': 0, 'kids': 0}
    for L_, lk in ((TW.AWAKE, None), (TW.WORKERS, white), (TW.BAND, red)):
        for p, f, y, cl in L_: x, z = rd.xz(*p); H.append({'x': round(x, 2), 'z': round(z, 2), 'y': round(y, 2), 'yaw': round(math.atan2(f[0], -f[1]), 2), 'clip': cl, **({'look': lk} if lk else {})})
    # a milkman, a paper boy, men at their fires on the quay, people at their doors
    for m, d, cl in ((was(2416), -(half(was(2416)) + .5), 'look'), (CHESTNUT + 59, -(half(CHESTNUT + 59) + 1.0), 'wave')): H.append(person(m, d, way(m), cl))
    from . import land
    for m in QUAYFIRES:
        for a in (.3, 1.7, 3.3, 4.7): p = off(m, QF(m)) + .85 * np.array((math.cos(a), math.sin(a))); x, z = rd.xz(*p); H.append({'x': round(x, 2), 'z': round(z, 2), 'y': round(height(m) - .1, 2), 'yaw': round(math.atan2(-math.cos(a), math.sin(a)), 2), 'clip': R.choice(['idle', 'chat', 'look'])})
    for a, b, e in ((GIRARD + 20, BROAD1, 120), (BROAD1 + 20, COLLEGE - 40, 95), (COLLEGE2 + 30, BREWERY - 60, 64), (BOATS, SEDGLEY, 46), (FAIRMOUNT + 40, CREST, 26), (CREST, BROAD2 - 20, 12.5), (BROAD2 + 20, was(17300), 7), (was(17300), HALLOUT, 4.4), (PARKWAY, LOGANOUT + 50, 3.0), (LOGANOUT + 50, OVAL - 60, 2.2), (OVAL - 60, RAMP0 - 24, 1.25)):
        for sd in (-1, 1): H += crowd(a, b, sd, e, ['wave', 'clap', 'cheer', 'wave', 'cheer', 'photo'] if a > FAIRMOUNT else ['wave', 'idle', 'wave', 'clap', 'look'], .55 if a > BROAD2 else 1.9, .9)
    S['catches'] = [{'atM': city.ORANGE_M, 'lat': -(half(city.ORANGE_M + 11, -1) + .42), 'leadM': 11, 'upM': 1.55, 'color': '#ff8a14', 'sizeM': .062, 'seconds': 1.15}]
    S['streetPeople'] = {'seed': 1976, 'dogs': 0, 'smooth': True, 'kerbM': .25, 'look': {'shirts': ['#3a4048', '#4a3a30', '#2f3a34', '#5a2f2a', '#6a6458', '#2a3348', '#7a6a4a', '#403440'], 'pants': ['#23262c', '#3a342c', '#2c3446', '#4a443a'], 'sleeves': 1, 'skirts': .12, 'jackets': .85, 'beanies': .55, 'caps': .2, 'packs': 0, 'kids': .02}, 'here': H,
        'zones': [{'fromM': a, 'toM': b, 'per100': n, 'side': s, 'walk': w} for s in ('left', 'right') for a, b, n, w in ((MORRIS + 12, MORRIS + 140, 6, [2.3, 3.0]), (FITZWATER - 75, FITZWATER - 8, 5, [1.8, 2.4]), (FITZWATER + 20, FRONT1 - 20, 2, [1.6, 2.6]), (DELAWARE + 30, FRANKFORD - 20, 2, [1.6, 2.7]), (FRANKFORD + 20, ELOUT - 20, 3, [1.8, 2.7]), (AMERICAN + 20, PK0 - 14, 2, [1.8, 3.0]), (PK1 + 14, BROAD1, 2.5, [1.8, 3.0]), (BROAD1, BREWERY - 60, 3.5, [1.8, 3.0]), (FAIRMOUNT + 30, BROAD2 - 20, 6, [1.8, 3.0]), (BROAD2 + 20, HALLOUT, 14, [2, 4]))]}
    S['shoreFires'] = {'points': [[*LL(off(m, d)), round(height(m) + city.T_ + .74, 2)] for m, d, _ in city.FIRES] + [[*LL(off(m, QF(m))), round(height(m) + .64, 2)] for m in QUAYFIRES] + [[*LL(city.ax((city.SQ0 + city.SQ1) / 2 + a, city.BIG_D + d)), round(height(q0) + city.T_ + u, 2), k] for a, d, u, k in ((0, 0, .5, 4.2), (.45, .35, .35, 2.8), (-.4, .4, .35, 2.6), (.3, -.5, .3, 2.7), (-.5, -.3, .35, 2.4))], 'dry': True, 'sizeM': .50, 'farK': 0, 'fromM': 0, 'fullM': 1, 'smoke': 0, 'windDeg': 285}
    from . import town
    S['relay'] = relay(); S['relay']['parked'] = sorted([[round(float(m), 1), int(sd)] for m, sd in town.CARS]); S['company'] = 0
    X = lambda m, d, up: [round(float(v), 1) for v in (rd.xz(*off(m, d))[0], height(m) + up, rd.xz(*off(m, d))[1])]
    S['cityHaze'] = {'glows': [], 'beams': [], 'steam': [[*X(m, d, .1), 5.0, 1.9, '#ffc090', .45] for m, d in [(q, sd * (half(q, sd) + .9)) for q, sd in ((MORRIS + 60, 1), (MORRIS + 120, -1), (MORRIS + 178, 1), (MORRIS + 232, -1), (MORRIS + 290, 1))]] + [[*X(m, sd * (half(m, sd) + 2.4), 1.9), 4.6, 1.7, '#ffd2a0', .55] for m, sd in ((MORRIS + 398, 1), (MORRIS + 414, -1), (MORRIS + 440, 1), (MORRIS + 462, -1), (MORRIS + 486, 1), (MORRIS + 505, -1), (MORRIS + 534, 1), (MORRIS + 556, -1))] + [[*TW.KETTLE, 2.6, .8, '#ffe0b8', .35]] + [[*X(m, d, .9), 3.6, 1.1, '#e8a884', .22] for m, d, _ in city.FIRES[::2]] + [[*X(m, .4, .05), 5.5, 2.0, '#c8d2e4', .42] for m in (150, 262)] + [[*X(m, -(half(m) - 1.4), .05), 5.0, 1.5, '#c8d2e4', .30] for m in map(was, (2150, 2700, 3180, 6400, 8150))] + [[*X(m, d, .2), 7.0, 1.5, '#c4d4e6', .30] for m, d in ((PK0 + 14, -5), (PK0 + 40, 5), (PK0 + 66, -6), (PK0 + 88, 4))] + [[*X(m, .3, .05), 6.0, 2.0, '#d8c8c0', .42] for m in (FITZWATER + 430, FITZWATER + 668)] + SMOKE}
    S['motoCrew'] = {'fromM': town.CREW[0], 'toM': town.CREW[1], 'bikes': 4, 'quads': 2, 'near': -.35, 'out': -4.6}
    S['street']['movers'] = movers(); town.glints(S)
