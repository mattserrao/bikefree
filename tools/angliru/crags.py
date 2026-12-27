"""Limestone: the towers beside the upper road, El Aviru's gate, blocks that have come down from them, the seven named stones."""
import json, os, random
from . import plan as P, way as W
from .base import adder
from .plan import WALL

STONES = [(6905, 'left'), (8330, 'right'), (9566, 'left'), (10064, 'right'), (10386, 'right'), (11060, 'right'), (11860, 'left')]      # (each just before its ramp)


def apply(S, api):
    it = adder(S); R = random.Random(86); S['sculptedRock'] = {'file': 'models/angliru/rock.bin.gz', 'nearM': 130, 'farM': 520, 'reachM': 6000, 'thin': True, 'phone': {'_vrachoskarst': .3}}; S['rocks'] = {**S['rocks'], 'cutFace': 0}; S['noGantryM'] = [10120, 10150, 10680, 5800, 12500, 12490, round(W.END) - 40, round(W.END) - 60]
    for i, (m, sd) in enumerate(STONES): it(f'an_piedra{i}', m, sd, 5.6 if i != 4 else 6.2, rot=14 if sd == 'right' else -14, up=-.15)
    m = 8700.
    while m < 12900:
        sd = R.choice(('left', 'right')); g = 1 if sd == 'right' else -1; k = R.choice((0, 0, 1, 1, 2)); r = (1.4, 2.2, 3.3, 4.6)[k]; l = R.uniform(5.2 + r, 11 + 3 * k)
        rise, near = W.rise(m, g * l, r)
        if rise < .7 * r and near > r + 4.6 and W.over(m, g * l) > -4 and not any(abs(m - q[1]) < 12 and (q[2] > 0) == (g > 0) for q in P.TOWERS) and not P.CUENA[0] - 30 < m < P.CUENA[1] + 10 and not (WALL[0] - 6 < m < WALL[1] + 6 and sd == 'right') and abs(m - P.GATE) > 18 and not any(abs(m - q) < 12 and s == sd for q, s in STONES): it(f'an_roca{k}', m, sd, l, rot=R.randrange(360), scale=round(R.uniform(.7, 1.1), 2), up=round(-.3 - .5 * max(0, rise), 2))
        m += R.uniform(22, 60)
    # ---- in the mist of the beech wood: mossy blocks in heaps, a few dark towers
    for a, n in ((6560, 5), (7240, 6), (7560, 7), (7820, 5), (8060, 7), (8240, 5)):
        for i in range(n):
            m = a + R.uniform(-22, 22); sd = R.choice(('left', 'right')); g = 1 if sd == 'right' else -1; k = R.choice((0, 1, 1, 2)); r = (1.4, 2.2, 3.3)[k]; l = R.uniform(5.4 + r, 12); rise, near = W.rise(m, g * l, r)
            if rise < .8 * r and near > r + 4.6 and not any(abs(m - q[1]) < 11 and (q[2] > 0) == (g > 0) for q in P.TOWERS): it(f'an_roca{k}', m, sd, l, rot=R.randrange(360), scale=round(R.uniform(.7, 1.0), 2), up=round(-.35 - .4 * max(0, rise), 2))
    S['wallGoats'] = [{'fromM': WALL[0] - 34, 'overM': 40, 'toM': WALL[1] + 70, 'paths': json.load(open(os.path.join(os.path.dirname(__file__), 'goats.json'))), 'kind': ['goatBrown', 'goatWhite', 'goatBrown'], 'leadM': 24, 'longM': 34, 'out': [-8, 4], 'dropM': 24, 'scale': 1.25}]
