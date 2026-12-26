"""The plain under the wall of mountains, its haystacks, farms and buffaloes; then the Cârțișoara beside the road, three times under it or its brooks, a mill, footbridges, boulders in white water."""
import random
import numpy as np
from . import plan, way
from .village import adder, fence, kit, people


def path(P, step=2): return [[round(float(v), 7) for v in plan.ll(q[0], q[1])] for q in P[::step]]
def river_lat(m): q = np.array(plan.RIVER, float); return float(np.interp(m, q[:, 0], q[:, 1]))


def bridge(it, a, b):      # stone parapets along the deck, a round arch to be seen from the bank
    [it('tf_podul', m, sd, 4.75, foot=False, y=round(way.h(m) - .02, 2)) for sd in ('left', 'right') for m in np.arange(a + 2, b - 1, 4.)]; m = (a + b) / 2; k = (b - a) / 26.
    [it('tf_arc', m, sd, 5.0, face='away', foot=False, y=round(way.h(m), 2), scale=round(min(1.25, k), 2)) for sd in ('left', 'right')]


def apply(S, api):
    it = adder(S); R = random.Random(1974); W = plan.waters(); T = kit(S)
    S['streams'] = [{'name': n, 'path': path(q), 'widthM': w, 'minRoadM': 0, 'roadKeepM': 5, 'belowRoadM': 3, 'bedM': .5, 'color': c, 'bank': False, 'wild': .5, 'riffle': .7, 'foam': f} for n, q, w, c, f in ((n, q, 2 * float(q[:, 2].mean()) - .6, '#4f7f80' if len(q) > 60 else '#4a6f6c', .34 if n == 'Cârțișoara' else .5) for n, q in W.items())]
    S['bridges'] = [{'fromM': a, 'toM': b, 'style': 'quay', 'name': n} for (a, b), n in zip(plan.BRIDGES, ('Laița', 'Cârțișoara', 'Pârâul Morii', 'Pârâul Rece'))]; [bridge(it, a, b) for a, b in plan.BRIDGES]
    # ---- the plain: one large thing every few hundred metres
    def put(a, m, sd, l, r=4, most=2.2, **o):
        q = way.level(m, sd, l, r, 60, most, 16)
        if q: it(a, q[0], sd, q[1], **o)
        return q
    for m, sd, l in ((1500, 'left', 15), (1540, 'left', 24), (1575, 'left', 14), (1900, 'right', 16), (1935, 'right', 27), (1970, 'right', 15), (2010, 'right', 24), (2440, 'left', 15), (2480, 'left', 25), (2760, 'right', 16), (2800, 'right', 26), (3300, 'right', 15), (3340, 'right', 24), (3900, 'right', 15), (3935, 'right', 25), (3975, 'right', 16), (4600, 'right', 16), (4640, 'right', 26), (5060, 'right', 15)): put('tf_capita', m, sd, l, 2.4, rot=R.randrange(360), scale=round(R.uniform(1.05, 1.35), 2))
    for m, sd, l in ((1700, 'right', 24), (2620, 'left', 24), (3560, 'right', 24), (4320, 'right', 26)): q = put('tf_catun', m, sd, l, 9, 3); q and it('tf_sura', q[0] + 20, sd, q[1] + 8, rot=12); q and fence(it, int(q[0]) - 14, int(q[0]) + 30, sd, q[1] - 6, 'tf_nuiele')
    for a, b, sd in ((1660, 1760, 'left'), (2100, 2240, 'left'), (2700, 2900, 'right'), (3160, 3290, 'right'), (4100, 4240, 'right'), (4700, 4860, 'right')): fence(it, a, b, sd, 7.2)
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': 11, 'walk': .25, 'scale': s} for m, sd, l, k, n, s in ((1840, 'left', 17, ['buffalo'], 9, 1.15), (2360, 'right', 17, ['sheep', 'sheepSuffolk'], 22, 1.2), (3040, 'right', 18, ['haflinger'], 6, 1.15), (3780, 'right', 17, ['buffalo'], 8, 1.15), (4960, 'right', 17, ['sheep'], 20, 1.2))]
    # ---- beside the river
    m = 3700
    while m < 7440:
        l = river_lat(m)
        if abs(l) > 13 and min(abs(m - q) for q in (5742, 6030, 6860)) > 14:
            for _ in range(R.choice((1, 1, 2, 3))): q = l + R.uniform(-6, 6); it(f'sv_bachfels{R.choice((0, 0, 1, 1, 2))}', m + R.uniform(-6, 6), 'right' if q > 0 else 'left', max(11, abs(q)), rot=R.randrange(360), scale=round(R.uniform(.7, 1.3), 2), up=-.3, foot=False)
        m += R.uniform(12, 24)
    it('tf_moara', 5742, 'right', 31, y=round(way.h(5742) - .6, 2)); T.append({'asset': 'sv_wasserrad', 'atM': 5748, 'side': 'right', 'lat': 29.4, 'face': 'road', 'foot': False, 'up': 0, 'spin': {'rpm': 4.5, 'up': 1.2}})
    for m in (4240, 6030, 6860): l = river_lat(m); it('sv_steg', m, 'right' if l > 0 else 'left', abs(l), face='along', y=round(way.h(m) - 1.2, 2), foot=False)
    people(S, (6030, 'right', [river_lat(6030) - 5, river_lat(6030) - 3], 1, 2, 'cheer', 'road'), (5700, 'right', [7, 10], 8, 5, 'mixed', 'road'), (4240, 'left', [12, 14], 3, 3, 'cheer', 'road'))
