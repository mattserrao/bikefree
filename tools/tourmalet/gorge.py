"""The gorge of the Bastan: white water beside the road, hay barns with stepped gables, a watermill, a stone bridge to the meadows over the river, footbridges, field walls, cows."""
import random
import numpy as np
from . import plan, way
from .village import adder, kit, people, wall


def path(P, step=2): return [[round(float(v), 7) for v in plan.ll(q[0], q[1])] for q in P[::step]]


def apply(S, api):
    it = adder(S); R = random.Random(1910); T = kit(S)
    S['streams'] = [{'name': n, 'path': path(q), 'widthM': round(2 * float(q[:, 2].mean()) - .6, 1), 'minRoadM': 0, 'roadKeepM': 12, 'belowRoadM': 3, 'bedM': .5, 'color': '#4f8286', 'bank': False, 'beck': .28} for n, q in plan.waters().items()]
    def put(a, m, sd, l, r=5, most=2.6, reach=60, **o):
        q = way.level(m, sd, l, r, reach, most, 12)
        if q: it(a, q[0], sd, q[1], **o); return q
        print('no level ground for', a, m, sd)
    # boulders in the white water
    for n, P in plan.RUNS.items():
        m = P[1][0]
        while m < P[-2][0]:
            l = plan.river_lat(m)
            if min(abs(m - q) for q in (plan.MILL, plan.BRIDGE, *plan.FOOTBRIDGES)) > 14:
                for _ in range(R.choice((1, 2, 2, 3))): q = l + R.uniform(-6, 6); it(f'sv_bachfels{R.choice((0, 0, 1, 1, 2))}', m + R.uniform(-6, 6), 'right' if q > 0 else 'left', max(12, abs(q)), rot=R.randrange(360), scale=round(R.uniform(.7, 1.4) * (.8 if m > 12000 else 1), 2), up=-.3, foot=False)
            m += R.uniform(12, 24)
    l = plan.river_lat(plan.MILL); it('tm_moulin', plan.MILL, 'left', abs(l) + 7.5, y=round(way.h(plan.MILL) - 2.4, 2), face='road'); T.append({'asset': 'sv_wasserrad', 'atM': plan.MILL + 5.6, 'side': 'left', 'lat': round(abs(l) + 6.2, 1), 'face': 'road', 'foot': False, 'y': round(way.h(plan.MILL) - 1.6, 2), 'spin': {'rpm': 4.5, 'up': 0}})
    for m in plan.FOOTBRIDGES: l = plan.river_lat(m); it('tm_passerelle', m, 'left', abs(l), face='along', y=round(way.h(m) - 2.3, 2), foot=False)
    l = plan.river_lat(plan.BRIDGE); it('tm_pont', plan.BRIDGE, 'left', abs(l), face='along', y=round(way.h(plan.BRIDGE) - 4.8, 2), foot=False)      # (the old bridge; the chapel; the sawmill: something large in each wood)
    T.append({'asset': 'tm_chapelle', 'atM': plan.CHAPEL, 'side': 'right', 'lat': 31, 'rot': 0}); it('tm_ferme', 6598, 'right', 14, rot=-6); put('tm_scierie', plan.SAWMILL, 'right', 11.5, 7, 3.2, 14)
    # hay barns and farms, one group every few hundred metres; walls and cows about them
    for i, (m, sd, l) in enumerate(((1130, 'right', 12), (1390, 'left', 12), (1720, 'right', 11), (1950, 'right', 13), (2420, 'right', 11), (2680, 'right', 12), (3060, 'right', 12), (3250, 'right', 12), (3560, 'right', 12), (3860, 'right', 12), (4400, 'right', 12), (4700, 'right', 12), (4930, 'right', 12), (5400, 'right', 11), (5760, 'right', 12), (6060, 'right', 12), (6330, 'right', 12), (7640, 'right', 12), (7900, 'right', 12), (8300, 'right', 12))):
        farm = i % 4 == 2; q = put('tm_ferme' if farm else 'tm_grange', m, sd, l, 7 if farm else 5, 4.2 if farm else 3.8, 90, rot=(i * 17) % 13 - 6)
        if q: wall(it, q[0] - 26, q[0] - (12 if farm else 8), sd, 6.8); wall(it, q[0] + (12 if farm else 8), q[0] + 26, sd, 6.8); i % 3 == 0 and put('tm_grange', q[0] + 24, sd, l + 8, 5, 4.4, 40, rot=20)
    it('tm_forge', plan.FORGE, 'right', 9.5); it('tm_ferme', plan.FORGE + 20, 'right', 13); people(S, (plan.FORGE + 9, 'right', [8, 10], 3, 3, 'talk', 'around'))
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': 11, 'walk': .2, 'scale': 1.15} for m, sd, l, k, n in ((1300, 'right', 17, plan.COWS, 6), (2780, 'right', 17, plan.COWS, 7), (4560, 'right', 18, plan.COWS, 6), (5880, 'right', 17, plan.COWS, 6), (8120, 'right', 17, ['sheep'], 14))]
    people(S, (plan.MILL - 14, 'left', [7, 9], 8, 5, 'cheer', 'road'), (2010, 'left', [15, 17], 2, 2, 'cheer', 'road'), (3615, 'left', [6.6, 8], 6, 4, 'cheer', 'road'), (plan.CHAPEL + 6, 'right', [20, 26], 9, 6, 'talk', 'around'), (plan.SAWMILL + 20, 'right', [6.6, 8], 5, 3, 'cheer', 'road'), (4400, 'right', [6, 8], 10, 5, 'cheer', 'road'), (5400, 'right', [6, 8], 10, 4, 'cheer', 'road'), (930, 'right', [7, 10], 12, 6, 'mixed', 'road'))
