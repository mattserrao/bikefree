"""Km 0 to 0.7: the town by the sea in the days of the gods. Houses shoulder to shoulder, a market hall, a painted temple on its square, a spring house, a column with a sphinx; the town gate."""
import random
from olympus import plan, way as W
from olympus.place import Ground, off_road


def apply(S, api):
    G = api['G'] = Ground(); R = random.Random(12); put = G.put
    put('pyli', 676, 'right', 0, face='along', check=False, up=-.05)
    G.items.append(off_road('katofli', 0, 0, W.head(4) + 180, y=round(W.ele(0) + .02, 2))); put('naiskos', 148, 'left', 17, bare=13); put('sfigga', 128, 'left', 9.4); put('stoa', 176, 'left', 10.2); put('stoab', 60, 'right', 10.4); put('krini', 236, 'right', 8.6); put('stoab', 452, 'left', 10.6); put('naiskos', 516, 'right', 19, bare=12); put('sfigga', 498, 'right', 9.4)
    for m, sd in ((20, 'right'), (92, 'left'), (206, 'right'), (330, 'left'), (404, 'right'), (538, 'left')): put('pagkos', m, sd, 7.4)
    for row, lat in ((0, 10.9), (1, 24.5)):
        for sd in ('left', 'right'):
            m = -6 + 3 * (sd == 'left')
            while m < 668:
                if 560 < m < 636: m = 640
                k = R.randrange(6); ok = put(f'oikia{k}', m, sd, lat + R.uniform(-.2, .5) + row * R.uniform(0, 3), rot=R.uniform(-2, 2) + row * R.choice((0, 0, 90, 180)), gap=.15 + row * 1.2, bare=8 if row else 7); m += {0: 5.6, 1: 5, 2: 6.4, 3: 5, 4: 6, 5: 4.6}[k] * (1 if ok else .35) + (R.uniform(0, 5) if row and ok else 0)
    for m in range(8, 660, 23): put(R.choice(('amforeis', 'amforeis', 'pyr', 'erma')), m + R.uniform(-5, 5), R.choice(('left', 'right')), 6.3, gap=.1)
    for m, sd in ((286, 'right'), (470, 'right')): put('amaxa', m, sd, 7.6, face='along')
    for m in (0, 700): [put('pyr', m + 4, sd, 6.4, gap=.1, scale=1.15) for sd in ('left', 'right')]
    S['paving'] = [{'fromM': 0, 'toM': 566, 'reachM': 16, 'color': '#cdb892', 'pattern': 'plain', 'mesh': False, 'town': False}, {'fromM': 630, 'toM': 690, 'reachM': 14, 'color': '#cdb892', 'pattern': 'plain', 'mesh': False, 'town': False}]
