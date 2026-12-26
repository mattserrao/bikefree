"""The ice: the Crowfoot hanging over its cliff, the glacier behind Bow Lake, what breaks off as the rider comes, and the blocks that lie where older falls ended."""
import math
import numpy as np
from icefields import land, plan, way as W
from icefields.squeeze import LAT0, LON0, KX, KY, ll

BREAKS, REACHES, GONE = 13300, 13880, 14480      # it lets go; its snow reaches the road; the air is clear again
FALL = [(3010, -4600), (3035, -4440), (3070, -4290), (3130, -4120), (3215, -3930), (3305, -3740), (3400, -3560), (3490, -3390), (3580, -3230), (3660, -3080)]


def xy(m, right=0.): la, lo = W.at(m, right); return (lo - LON0) * KX, (la - LAT0) * KY


def apply(S, api):
    look = {'Crowfoot': dict(reachM=1150, cellM=8, seracM=9, dirt=.05, ash=[[-.9, .10, .6], [.9, .10, .6], [.25, .03, .5]], wallM=520, pillarM=1.7), 'Crowfoot toe': dict(reachM=700, cellM=8, seracM=8, dirt=.06, ash=[[-.9, .12, .6], [.9, .12, .6]], wallM=380, pillarM=1.4),
            'Bow Glacier': dict(reachM=2700, cellM=11, seracM=11, brokenM=1500, dirt=.10, ash=[[-.95, .09, .9], [-.42, .022, .95], [.10, .016, .7], [.40, .026, .95], [.95, .09, .9]], wallM=1100, pillarM=1.8)}
    S['iceTongues'] = {'origin': [LAT0, LON0], 'pale': .5, 'list': [{'name': n, 'path': [[float(v) for v in p] for p in P], 'footM': plan.FOOT[n], 'raggedM': plan.RAGGED[n], 'edge': plan.EDGE[n], 'seeM': 12000, **look[n]} for n, P in plan.TONGUES.items()]}
    S['cloudFall'] = [{'path': [[round(float(v), 6) for v in ll(x, y)] for x, y in FALL], 'widthM': [300, 560], 'count': 620, 'sizeM': [48, 150], 'mps': 30, 'deepM': 85, 'amount': 1, 'seed': 41, 'keys': [[BREAKS - 30, 0], [BREAKS + 10, 1], [13700, 1], [13850, .42], [13980, .22], [14260, .14], [GONE, 0]], 'front': [[BREAKS, 0], [REACHES, 1]]}]
    # blocks of older falls, blue inside, from the cliff's foot to the road's edge
    r = np.random.default_rng(26); L = []
    for _ in range(4000):
        if len(L) >= 74: break
        m = r.uniform(13960, 14760); off = -(13 + 330 * r.random() ** 1.35); s = .7 + 5.2 * r.random() ** 2.2; x, y = xy(m, off)
        if off > -20 and s > 2.6 or abs(m - 14205) < 34 and off > -40 or any(math.hypot(x - q[0], y - q[1]) < (s + q[2]) * .9 + 2 for q in L): continue
        L.append([round(x, 1), round(y, 1), round(s, 2), int(r.choice([0, 1, 2, 3, 5, 6])), int(r.integers(0, 360)), 0, 0, None])
    S['icebergs'] = {'origin': [LAT0, LON0], 'list': L}
    la, lo = W.at(1950, -120); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 1430, 'toM': 2360, 'easeM': 70, 'ripple': .55, 'strong': .78, 'whole': True}
