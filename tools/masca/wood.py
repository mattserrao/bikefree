"""Km 10.4–12.4: the trade wind's cloud pours over the ridge into the laurel forest: dark mossy trees over the road, ferns, fallen trunks, nets that comb the water out of the cloud. The cloud itself: cloudFall here, fogSky and rideLight in js/engine/routes.js. The trees: js/engine/laurel-trees.js."""
import random
from . import way as W
from .build import put
A, Z = 10380, 12340


def apply(S, api):
    R = random.Random(1077); V = S['vegetation']['zones']
    V['stands'] = [{'fromM': A, 'toM': Z, 'reachM': 210, 'share': .97, 'mix': {'beech': .74, 'ash': .26}}]
    row = lambda a, b, e, lat, to, side, sp, k=1., g=.12: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'latToM': to, 'sides': side, 'species': list(sp), 'scale': k, 'gap': g}
    S['treeRows'] += [row(A + q, Z - q, e, l0, l1, sd, sp, k) for sd in ('left', 'right') for q, e, l0, l1, sp, k in ((20, 6.5, 7.0, 9.5, ('beech1', 'beech0', 'ash0'), .95), (0, 6.5, 10, 16, ('beech0', 'beech1'), 1.05), (-40, 7, 17, 26, ('beech0', 'ash0'), 1.05), (-60, 8, 27, 40, ('beech0',), 1.1), (-60, 9, 41, 60, ('beech0',), 1.15))]
    m = A + 10
    while m < Z - 10:
        sd = R.choice(('left', 'right')); q = R.random(); n, l, k = ('mc_helecho', R.uniform(6.4, 8.6), R.uniform(1.2, 1.9)) if q < .74 else ('mc_tocon', R.uniform(7, 9), R.uniform(.9, 1.3)) if q < .90 else ('mc_tronco', R.uniform(8, 10), 1.1)
        put(S, n, m, sd, l, scale=round(k, 2), rot=R.randrange(360) if n != 'mc_tronco' else R.choice((-25, 12, 30, 200))); m += R.uniform(2.6, 5.5)
    m = A
    while m < Z:      # deeper in, under the trees
        put(S, 'mc_helecho', m, R.choice(('left', 'right')), R.uniform(9, 19), scale=round(R.uniform(1.3, 2.3), 2), rot=R.randrange(360)); m += R.uniform(2.2, 4.4)
    for m, sd, l in ((10290, 'left', 13), (10312, 'left', 14), (10334, 'left', 15)): put(S, 'mc_atrapa', m, sd, l, rot=20)
    # over the ridge (left of the road in the first bends, from the north-east) down into the bowl of El Palmar
    at = lambda m, r: list(W.at(m, r)); S['cloudFall'] = [{'path': PATHS[0], 'widthM': [620, 760], 'count': 460, 'sizeM': [80, 190], 'mps': 7, 'deepM': 64, 'seed': 77, 'keys': [[9500, 1], [9880, .28], [10120, .28], [10500, 1]]}]


PATHS = [[[28.333077, -16.847686], [28.330022, -16.851258], [28.327956, -16.85432], [28.327103, -16.856157], [28.325531, -16.858096], [28.323554, -16.860137], [28.321578, -16.861974]]]
