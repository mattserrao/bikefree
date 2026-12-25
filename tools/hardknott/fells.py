"""The broken ground beside the road over the passes: ribs of rock that come out of the bracken, boulders under them, thorns and rowans that hold on beside them. So that no kilometre of the open fell is empty."""
import random
from . import way


def apply(S, api):
    P = S['place']; S['kits'].append('models/britain/rocks.json'); R = random.Random(77); put = lambda a, m, sd, l, rot, sc: P.append({'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'facing': 'road', 'turn': rot, 'scale': sc, 'clearM': 0, 'pinned': True})
    def free(a, m, sd, l, rot, sc):      # (on the hairpins the next leg lies where this one's side ends; the gather needs its way free)
        if way.near(*way.plan(m, l if sd == 'right' else -l))[0] > 6.5 and not (sd == 'left' and 13850 < m < 15450): put(a, m, sd, l, rot, sc)
    # crags on the side where the hill rises: metre, side, how far off, which
    C = [(10150, 'right', 17, 1), (10420, 'left', 15, 3), (10540, 'right', 14, 0), (10700, 'right', 20, 2), (10910, 'right', 13, 1), (11060, 'left', 14, 3), (11190, 'right', 15, 0), (11330, 'right', 12, 3), (11520, 'right', 15, 2), (11680, 'right', 12, 1), (11830, 'right', 16, 0), (11990, 'left', 13, 1), (12140, 'right', 17, 2), (12310, 'left', 14, 0), (12720, 'right', 20, 2), (12900, 'left', 13, 3), (13110, 'left', 15, 0), (13350, 'right', 24, 1), (13620, 'left', 17, 2), (13980, 'right', 22, 0), (14470, 'right', 30, 2), (15120, 'right', 30, 2),
         (16230, 'left', 16, 1), (16480, 'right', 18, 0), (16640, 'right', 12, 3), (17500, 'right', 15, 1), (17640, 'left', 14, 0), (17760, 'right', 16, 2), (17900, 'left', 13, 1), (18060, 'right', 14, 0), (18180, 'left', 15, 3), (19120, 'right', 15, 1), (19230, 'left', 17, 0), (19620, 'left', 16, 2), (19780, 'right', 13, 1), (19920, 'right', 14, 0), (20060, 'left', 15, 3)]
    for m, sd, l, k in C:
        j = (0, 1, 3, 2)[k]; put('br_crag' + 'abcd'[j], m, sd, max(l, (10., 13., 8., 16.)[j]), round(R.uniform(-14, 14), 1), round(R.uniform(.9, 1.2), 2))
        for _ in range(R.randrange(2, 5)): s = R.uniform(.5, 1.15); free('br_rock' + 'abc'[R.randrange(3)], round(m + R.uniform(-18, 18), 1), sd, round(max(5.4 + 1.9 * s, l - R.uniform(2, 9)), 1), R.randrange(360), round(s, 2))
    # and scattered over the fell where nothing else is
    for m in range(10150, 20250, 74):
        for sd in ('left', 'right'):
            if R.random() < .55: s = R.uniform(.45, 1.3); free('br_rock' + 'abc'[R.randrange(3)], round(m + R.uniform(-30, 30), 1), sd, round(R.uniform(8, 42), 1), R.randrange(360), round(s, 2))
    # the hairpins: bare rock where the lane is cut into the fell, on the uphill side of every leg: from the valley the whole ladder shows
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': sd, 'footM': 5.0, 'maxM': (3.4, 4.4, 2.8)[i % 3], 'minM': .9, 'backM': 8, 'bedM': (.62, .8, .54)[i % 3], 'jointM': (1.3, 1.9, 1.1)[i % 3], 'deepM': .75, 'plain': True, 'color': '#4b5150', 'color2': '#767c74', 'wet': .3, 'phone': .15, 'seed': i} for i, (a, b, sd) in enumerate(((16600, 16748, 'right'), (16816, 16884, 'left'), (16938, 16996, 'right'), (17170, 17250, 'right'), (17310, 17400, 'left'), (18226, 18286, 'left'), (18338, 18426, 'right'), (18478, 18552, 'left'), (18606, 18680, 'right'), (18732, 18816, 'left'), (18872, 18950, 'right')))]
