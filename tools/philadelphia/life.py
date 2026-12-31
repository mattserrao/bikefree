"""Who and what lives in Philadelphia this morning. All metres are the ride's own. [philadelphia, 30 Dec 2026]"""
import math, random
import numpy as np
from . import plan, rd
from .rd import AMERICAN, BOATS, BREWERY, BROAD1, BROAD2, COLLEGE, COLLEGE2, CREST, ELOUT, END, FAIRMOUNT, FITZWATER, GIRARD, HALLIN, HALLOUT, KELLY, LOGANOUT, MORRIS, OVAL, PARKWAY, RAMP0, SEDGLEY, height, off, way
from .road import half, walk
from . import city, sights
LL = lambda p: [round(float(v), 7) for v in plan.ll(p[0], p[1])]
R = random.Random(228)
def stand(api): pass


def relay():
    """the company of the morning: nobody until Columbia Avenue, hundreds on the Parkway, all of them up the steps"""
    k = [(ELOUT - 120, 0), (ELOUT + 60, 3), (AMERICAN + 200, 5), (GIRARD, 8), (9600, 11), (BROAD1, 15), (COLLEGE, 20), (COLLEGE2 + 60, 27), (BREWERY, 28), (KELLY + 200, 24), (SEDGLEY, 30), (FAIRMOUNT + 200, 44), (CREST, 58), (BROAD2 + 100, 72), (17400, 88), (HALLIN, 100), (PARKWAY + 100, 135), (LOGANOUT, 165), (OVAL, 198), (END, 198)]
    out = [(0, 2.2, 3.6), (GIRARD, 2.2, 4.4), (BREWERY, 2.2, 3.9), (FAIRMOUNT, 2.2, 4.2), (BROAD2 + 60, 2.2, 5.4), (HALLOUT, 2.2, 5.6), (RAMP0 - 60, 2.2, 5.6), (RAMP0 - 8, 5.6, 13), (END - 24, 5.8, 20), (END - 10, 4.6, 13), (END + 6, 3.6, 12)]
    h = []; last = None
    for m in range(0, int(END), 10):
        v = half(m)
        if v != last: h += ([[m - 10, last]] if last else []) + [[m, v]]; last = v
    return {'count': [list(q) for q in k], 'lat': [list(q) for q in out], 'half': h, 'mid': [[0, .75], [RAMP0 - 60, .75], [RAMP0 - 10, 0]], 'steps': {'fromM': city.FOOT_M, 'ramp': 5.0, 'y0': plan.PLAZA, 'at': [[round(city.FOOT_M + a, 2), b] for a, b in sights.TREADS]}, 'bikes': [[0, .7], [GIRARD, .5], [COLLEGE2, .34], [BROAD2, .30], [HALLOUT, .22], [RAMP0 - 220, .16], [RAMP0 - 90, 0]], 'kids': [[0, 1], [GIRARD, .95], [COLLEGE2, .8], [FAIRMOUNT, .62], [BROAD2, .5], [END, .5]], 'kerbM': .15, 'toM': END - 26, 'endM': END, 'raceLat': 4.5, 'aheadM': 48,
            'first': {'stretches': [[ELOUT - 60, GIRARD - 40], [9300, 10900], [COLLEGE2 - 200, BREWERY + 200], [BOATS + 100, CREST], [BROAD2 + 200, HALLIN], [PARKWAY + 150, RAMP0 - 30]], 'lat': -2.35, 'lead': 7.5, 'h': .68, 'hat': '#d0201a', 'coat': '#3f5f8c', 'legs': '#4a3a2c', 'skin': '#83543a'}}


def person(m, d, face, clip='idle', y=None, **o):
    """someone at metre m, d right of the middle; face: a direction on the map (east, north)"""
    x, z = rd.xz(*off(m, d)); return {'x': round(x, 2), 'z': round(z, 2), 'y': round(height(m) + (city.T_ if abs(d) > half(m) else 0) if y is None else y, 2), 'yaw': round(math.atan2(face[0], -face[1]), 2), 'clip': clip, **o}


def apply(S, api):
    H = []
    for m, d, sd in city.VENDORS:      # behind the stalls, looking over them at the road
        r = rd.right(m); a = R.uniform(-.7, .7); f = -r * sd * math.cos(a) + way(m) * math.sin(a) - way(m) * .35; H.append(person(m, d, f, R.choice(['idle', 'look', 'chat', 'wave', 'idle', 'chat'])))
    for m, d, sd in city.FIRES:      # two or three at every fire, hands to the warmth
        for a in R.sample([.2, 1.5, 2.6, 3.6, 4.6], R.choice((2, 3))):
            v = np.array((math.cos(a), math.sin(a))) * .82; p = off(m, d) + v; q = (p - rd.at(m)) @ rd.right(m)
            if abs(q) < half(m) + .25: continue
            H.append(person(m + v @ way(m), q, -v, R.choice(['idle', 'look', 'chat'])))
    for c, sd in city.TRUCKS:      # two men unload the truck
        for dm, dd, cl in ((-.9, 1.9, 'chat'), (1.0, 2.1, 'look')): H.append(person(c + dm, sd * (half(c) + dd), rd.right(c) * sd * (1 if dm < 0 else -1), cl))
    S['catches'] = [{'atM': city.ORANGE_M, 'lat': -(half(city.ORANGE_M) - .15), 'leadM': 11, 'upM': 1.55, 'color': '#ff8a14', 'sizeM': .062, 'seconds': 1.15}]
    S['streetPeople'] = {'seed': 1976, 'smooth': True, 'kerbM': .25, 'look': {'shirts': ['#3a4048', '#4a3a30', '#2f3a34', '#5a2f2a', '#6a6458', '#2a3348', '#7a6a4a', '#403440'], 'pants': ['#23262c', '#3a342c', '#2c3446', '#4a443a'], 'sleeves': 1, 'skirts': .12, 'jackets': .85, 'beanies': .55, 'caps': .2, 'packs': 0, 'kids': .02}, 'here': H,
        'zones': [{'fromM': MORRIS + 10, 'toM': FITZWATER, 'per100': 17, 'side': s, 'walk': [1.7, 2.5]} for s in ('left', 'right')]}
    S['shoreFires'] = {'points': [[*LL(off(m, d)), round(height(m) + city.T_ + .74, 2)] for m, d, _ in city.FIRES], 'dry': True, 'sizeM': .50, 'farK': 0, 'fromM': 0, 'fullM': 1, 'smoke': 0, 'windDeg': 285}
    S['relay'] = relay(); S['company'] = 0
    X = lambda m, d, up: [round(float(v), 1) for v in (rd.xz(*off(m, d))[0], height(m) + up, rd.xz(*off(m, d))[1])]
    S['cityHaze'] = {'glows': [], 'beams': [], 'steam': [[*X(m, d, .1), 5.0, 1.9, '#ffc090', .45] for m, d in [(q, (-1) ** i * (half(q) - .7)) for i, q in enumerate(np.arange(MORRIS + 60, FITZWATER - 30, 52.0))]] + [[*X(m, d, .9), 3.6, 1.1, '#e8a884', .22] for m, d, _ in city.FIRES[::2]]}
