"""All the ice: the three tongues, the road's way through Kvíárjökull, the bergs of the two lagoons, those on their way to the sea, those the surf has laid on the black sand, and the great one that turns over beside the bridge."""
import math
import numpy as np
from jokulsarlon import plan, land, way as W
from jokulsarlon.squeeze import LAT0, LON0, KX, KY
CAVE = plan.CAVE
ROLL = dict(x=-108, y=176)      # where the great berg lies, just inside the lagoon, left of the bridge
FOOT = {'Kvíárjökull': 13., 'Fjallsjökull': plan.FJALLS, 'Breiðamerkurjökull': 10.}; RAG = {'Kvíárjökull': 26, 'Fjallsjökull': 95, 'Breiðamerkurjökull': 170}      # (as in land.py ice())


def xy(m, right=0.): la, lo = W.at(m, right); return (lo - LON0) * KX, (la - LAT0) * KY


def tongues():
    look = {'Kvíárjökull': dict(reachM=2100, cellM=6.5, seracM=6, dirt=.10, ash=[[-.85, .16, .8], [.86, .14, .8], [.22, .05, .55]], openM=[CAVE[0], CAVE[1]], wallM=620, pillarM=.8),
            'Fjallsjökull': dict(reachM=2300, cellM=8.5, seracM=8, dirt=.05, edge=.40, ash=[[-.92, .10, .8], [.93, .09, .8], [.30, .035, .7]], wallM=900, pillarM=1.7),
            'Breiðamerkurjökull': dict(reachM=2700, cellM=12, seracM=8, dirt=.05, edge=.40, ash=[[-.95, .07, .8], [-.18, .030, .85], [.36, .045, .85]], wallM=1300, pillarM=1.9)}
    return {'origin': [LAT0, LON0], 'list': [{'name': n, 'path': [[float(v) for v in p] for p in P], 'footM': FOOT[n], 'raggedM': RAG[n], **look[n]} for n, P in plan.TONGUES.items()]}


def water(R, ring, X, Y): return land.inside(X, Y, ring)


def bergs():
    R = land.road_line(); rg = np.random.default_rng(2612); L = []; rings = {n: ring for n, _, ring in land.lagoons(R)}; C = land.coast_line()
    def free(x, y, s, gap=1.): return all((x - q[0]) ** 2 + (y - q[1]) ** 2 > ((s + q[2]) * .62 * gap) ** 2 for q in L)
    def lay(ring, level, front, n, box, sizes, near, far, kinds, power=2.2, gap=1.25, clear=(0, .4)):
        """n bergs in the water of a ring, between near and far metres of the road, small ones many"""
        k = 0
        for _ in range(n * 60):
            if k >= n: break
            x, y = rg.uniform(box[0], box[1]), rg.uniform(box[2], box[3]); s = sizes[0] + (sizes[1] - sizes[0]) * rg.random() ** power; r, m, side, _ = (np.ravel(q)[0] if not isinstance(q, tuple) else q for q in R.near(np.array([x]), np.array([y])))
            if not near + s * .7 < r < far: continue
            if s > 14 and r < 60 + s: continue
            a = np.linspace(0, 6.28, 9)[:-1]; px, py = x + np.cos(a) * s * .75, y + np.sin(a) * s * .75
            if not land.inside(px, py, ring).all() or max(land.ice(front, px, py)[1].max(), -1e9) > -8 or not free(x, y, s, gap): continue
            if math.hypot(x - ROLL['x'], y - ROLL['y']) < 62 + s: continue
            L.append([round(x, 1), round(y, 1), round(s, 1), int(rg.choice(kinds)), int(rg.integers(0, 360)), 0, 0, level]); k += 1
        return k
    # Fjallsárlón: a few, still, most of them far out under the wall
    lay(rings['Fjallsárlón'], plan.FJALLS, 'Fjallsjökull', 34, (-7000, -5850, -3500, -1000), (4, 26), 40, 1100, [0, 1, 2, 3, 5, 0], 2.0)
    lay(rings['Fjallsárlón'], plan.FJALLS, 'Fjallsjökull', 26, (-6300, -5750, -3400, -1100), (.8, 4), 32, 300, [2, 3, 6, 0], 1.6)
    # Jökulsárlón: big ones close to the road first, then a crowd of them out to the glacier's wall, and brash ice between
    J = rings['Jökulsárlón']
    for m, off, s, sh, turn in ((16760, -92, 19, 0, 40), (16960, -70, 13, 5, 120), (17130, -118, 27, 1, 10), (17290, -66, 12, 2, 80), (17440, -96, 21, 4, 5), (17620, -62, 11, 3, 200), (17740, -104, 25, 5, 250), (17880, -66, 14, 0, 300), (18030, -90, 20, 2, 20), (18150, -60, 10, 1, 150),
                                (18690, -78, 15, 5, 30), (18800, -110, 24, 0, 200), (18930, -72, 12, 2, 100), (19060, -98, 20, 1, 270), (19190, -70, 13, 3, 10), (19330, -120, 28, 4, 60), (19450, -76, 15, 0, 130), (19600, -92, 19, 5, 330), (19560, -190, 34, 1, 60), (19640, -300, 42, 4, 150), (19500, -330, 36, 0, 20)): x, y = xy(m, off - s * .25); L.append([round(x, 1), round(y, 1), round(s * 1.4, 1), sh, turn, 0, 0, plan.LAGOON])
    lay(J, plan.LAGOON, 'Breiðamerkurjökull', 95, (-2700, 700, -150, 1500), (6, 34), 80, 1300, [0, 1, 2, 3, 5, 0, 2, 4], 1.7)
    lay(J, plan.LAGOON, 'Breiðamerkurjökull', 44, (-2700, 900, 900, 2600), (16, 52), 900, 2600, [0, 1, 2, 5], 1.4)
    lay(J, plan.LAGOON, 'Breiðamerkurjökull', 240, (-2100, 700, -260, 1300), (.9, 7), 33, 330, [2, 3, 6, 0, 3], 1.5, 1.05)
    # aground on the shore, close by the road: blue ones, taller than the rider
    for m, off, s, sh in ((16640, -27, 6.5, 0), (16830, -24, 8.5, 5), (17010, -26, 5.0, 3), (17200, -23, 10.5, 1), (17360, -25, 6.0, 2), (17530, -24, 9.0, 0), (17700, -25, 7.5, 4), (17840, -22, 5.5, 3), (17985, -25, 11.0, 5), (18120, -23, 6.5, 0), (18640, -23, 8.0, 1), (18780, -26, 11.0, 0), (18960, -24, 7.0, 5), (19120, -26, 9.5, 4), (19270, -24, 6.0, 2)):
        x, y = xy(m, off); L.append([round(x, 1), round(y, 1), s, sh, int(rg.integers(0, 360)), .35, 0, None])
    # the black beach: clear stones of ice where the surf left them, thickest by the river's mouth
    k = 0
    for _ in range(30000):
        if k >= 760: break
        m = rg.uniform(16500, 19300); side = 1; off = 13 + 217 * rg.random() ** 1.5; x, y = xy(m, off); r, _, _, _ = R.near(np.array([x]), np.array([y])); cr, _, cs, _ = C.near(np.array([x]), np.array([y])); sea = float(cr[0] * cs[0]); s = .5 + 3.6 * rg.random() ** 2.4
        want = math.exp(-((m - (18480 if m < 18480 else min(m, 19050))) / (1000 if m < 18480 else 330)) ** 2) * (1 if sea > -75 else .55)
        if r[0] < 13 + s or sea > -6 or sea < -260 or (18725 < m < 18850 and off < 62) or (18990 < m < 19060 and off < 40) or rg.random() > want or land.inside(np.array([x]), np.array([y]), J)[0] or not free(x, y, s, 1.4): continue
        L.append([round(x, 1), round(y, 1), round(s, 2), 6 if rg.random() < .8 else int(rg.choice([0, 3])), int(rg.integers(0, 360)), 0, 0, None]); k += 1
    # stranded on the plain, where the ice has just let go of the land: single blocks, each one an event
    for m, off, s, sh in ((13120, 24, 5.5, 0), (13290, -30, 3.2, 3), (14900, 27, 7.0, 2), (15010, -25, 11.0, 5), (15060, -40, 5.0, 3), (15140, 26, 13.0, 0), (15170, 17, 2.6, 6), (15250, -20, 4.0, 2), (15330, -34, 9.0, 1), (15400, 22, 6.0, 5), (15480, -27, 13.0, 4), (15540, -18, 3.0, 6), (15620, 30, 10.0, 1), (15700, -30, 8.0, 0), (15790, 21, 5.0, 3), (15880, -24, 7.5, 5), (15960, 34, 12.0, 0), (16080, -23, 6.0, 2), (16190, 24, 8.0, 5), (16260, -30, 9.0, 1), (16380, 20, 4.0, 3), (16700, 24, 6.0, 0), (16910, 30, 8.0, 5), (17130, 22, 5.0, 2), (17320, 27, 7.0, 1), (17560, 23, 4.5, 0), (6420, 22, 4.6, 0), (6470, -20, 3.0, 3), (5790, 19, 3.6, 2), (5830, -21, 2.6, 0)): x, y = xy(m, off); L.append([round(x, 1), round(y, 1), s, sh, int(rg.integers(0, 360)), 0, 0, None])
    w = plan.LAGOON - .1; run = [(-230, 370, w), (-110, 300, w), (-20, 238, w), (38, 182, w), (66, 140, w), (86, 90, w), (100, 30, w), (110, -40, w), (124, -95, .3), (162, -175, .1), (215, -260, 0)]
    return {'origin': [LAT0, LON0], 'list': L, 'drift': [{'path': [list(map(float, p)) for p in run], 'level': plan.LAGOON - .1, 'count': 72, 'sizes': [1.6, 9.0], 'speed': .9, 'wideM': 24, 'shapes': [0, 2, 3, 6, 5], 'seed': 4}],
            'rolls': [{**ROLL, 'level': plan.LAGOON, 'sizeM': 48, 'shape': 0, 'seed': 6, 'headDeg': 40, 'fromM': 18165, 'toM': 18900}]}


def apply(S, api):
    S['iceTongues'] = tongues(); S['iceCaves'] = [{'fromM': CAVE[0], 'toM': CAVE[1], 'halfM': 7.6, 'highM': 8.6, 'seed': 3, 'shafts': [CAVE[0] + 92, CAVE[1] - 88], 'archM': 10, 'collarM': 18, 'ash': .3}]; S['icebergs'] = bergs()
