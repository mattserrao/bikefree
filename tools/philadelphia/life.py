"""Who and what lives in Philadelphia this morning. All metres are the ride's own. [philadelphia, 30 Dec 2026]"""
import math, random
import numpy as np
from . import plan, rd
from .rd import FITZWATER, MORRIS, height, off, way
from .road import half, walk
from . import city
LL = lambda p: [round(float(v), 7) for v in plan.ll(p[0], p[1])]
R = random.Random(228)
def stand(api): pass


def person(m, d, face, clip='idle', y=None, **o):
    """someone at metre m, d right of the middle; face: a direction on the map (east, north)"""
    x, z = rd.xz(*off(m, d)); return {'x': round(x, 2), 'z': round(z, 2), 'y': round(height(m) + (city.T_ if abs(d) > half(m) else 0) if y is None else y, 2), 'yaw': round(math.atan2(face[0], -face[1]), 2), 'clip': clip, **o}


def apply(S, api):
    H = []
    for m, d, sd in city.VENDORS:      # behind the stalls, looking over them at the road
        r = rd.right(m); a = R.uniform(-.7, .7); f = -r * sd * math.cos(a) + way(m) * math.sin(a) - way(m) * .35; H.append(person(m, d, f, R.choice(['idle', 'look', 'chat', 'idle'])))
    for m, d, sd in city.FIRES:      # two or three at every fire, hands to the warmth
        for a in R.sample([.2, 1.5, 2.6, 3.6, 4.6], R.choice((2, 3))):
            v = np.array((math.cos(a), math.sin(a))) * .82; p = off(m, d) + v; q = (p - rd.at(m)) @ rd.right(m)
            if abs(q) < half(m) + .25: continue
            H.append(person(m + v @ way(m), q, -v, R.choice(['idle', 'look', 'chat'])))
    S['streetPeople'] = {'seed': 1976, 'smooth': True, 'kerbM': .25, 'look': {'shirts': ['#3a4048', '#4a3a30', '#2f3a34', '#5a2f2a', '#6a6458', '#2a3348', '#7a6a4a', '#403440'], 'pants': ['#23262c', '#3a342c', '#2c3446', '#4a443a'], 'sleeves': 1, 'skirts': .12, 'jackets': .85, 'beanies': .55, 'caps': .2, 'packs': 0, 'kids': .02}, 'here': H,
        'zones': [{'fromM': MORRIS + 10, 'toM': FITZWATER, 'per100': 9, 'side': s, 'walk': [1.7, 2.5]} for s in ('left', 'right')]}
    S['shoreFires'] = {'points': [[*LL(off(m, d)), round(height(m) + city.T_ + .74, 2)] for m, d, _ in city.FIRES], 'dry': True, 'sizeM': .62, 'farK': 0, 'fromM': 0, 'fullM': 1, 'smokeM': 5.5, 'smoke': .16, 'windDeg': 285}
    S['company'] = 0
