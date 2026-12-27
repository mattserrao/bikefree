"""The last four kilometres: red tussock and nothing else, schist standing out of it, a miner's hut, low walls where the road looks out over the basin, torn cloud over the ridge, a little of the first snow at the saddle."""
import random
from britain import walls
from . import plan as P, way
from .town import DRY, LOW


def apply(S, api):
    T = walls.kit(S); R = random.Random(41); it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o}); W = lambda a, b, sd, lat, k=LOW, **o: walls.beside(T, way, a, b, sd, lat, k, **{'ruin': False, **o})
    S['mountainRoad']['guardwalls'] = []; S['lookouts'] = []
    # where one stops and looks: a level of trodden gravel, a low wall round its edge, a stone seat
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 200] + [{'fromM': m - h - 4, 'toM': m + h + 4, 'reachM': 5 + d + 2, 'color': '#8f8a80', 'pattern': 'plain', 'mesh': False, 'town': False} for m, h, sd, d in P.LOOKOUTS]
    for m, h, sd, d in P.LOOKOUTS:
        g = 1 if sd == 'right' else -1; a, b, l = m - h, m + h, 5 + d - .8; walls.over(T, way, [way.plan(a - 6, g * 7.2), way.plan(a, g * l), way.plan(m, g * (l + .6)), way.plan(b, g * l), way.plan(b + 6, g * 7.2)], LOW, seed=m, clear=5.4)
        [it('cr_seat', m + u, sd, l - 2.2, face='away') for u in (-h * .45, h * .45)]
    # low walls on the outer side, open where the view is best
    for a, b in ((12420, 12600), (12660, 12900), (12960, 13170), (13290, 13470), (13560, 13780), (13880, 14040), (14230, 14400), (14620, 14760), (14860, 15030), (15140, 15330), (15420, 15560)): W(a, b, 'right', 5.6)
    for m in range(12300, 15960, 90): it('cr_snowpole', m, 'left' if (m // 90) % 2 else 'right', 4.9)
    for a, m, sd, off, _, _ in P.FARM[3:]: it(a, m, sd, off, foot=False)
    W(13670, 13690, 'left', 8.5, DRY); W(13722, 13745, 'left', 8.5, DRY)
    # fallen slabs: below every cutting, and scattered over the hill
    free = lambda m, sd, l, need: way.near(*way.plan(m, l if sd == 'right' else -l))[0] > need
    for a, b, sd, high in P.CUTS:
        for m in range(a - 6, b + 7, 9):
            k = R.choice(('cr_slabc', 'cr_slabc', 'cr_slaba')); u = m + R.uniform(-3, 3)
            if min(abs(u - a), abs(u - b)) < 9: it(R.choice(('cr_slaba', 'cr_slabb')), round(u, 1), sd, round(R.uniform(6.6, 8.6), 1), rot=R.randrange(360), foot=False, up=-.12)
            elif R.random() < .5: it(k, round(u, 1), sd, round(R.uniform(5.0, 5.4), 1), rot=R.randrange(360), foot=False, up=-.05, scale=round(R.uniform(.6, .95), 2))
    for m in range(12150, 15950, 34):
        for sd in ('left', 'right'):
            l, u = R.uniform(8, 34), m + R.uniform(-15, 15); s = R.uniform(.7, 1.5)
            if R.random() < .62 and free(u, sd, l, 7.5): it(R.choice(('cr_slaba', 'cr_slabb', 'cr_slabb', 'cr_slabd', 'cr_slabc')), round(u, 1), sd, round(l, 1), rot=R.randrange(360), foot=False, up=-.18, scale=round(s, 2))
    for m in range(5420, 7900, 46):
        for sd in ('left', 'right'):
            l, u = R.uniform(8, 17), m + R.uniform(-18, 18)
            if R.random() < .4 and free(u, sd, l, 8): it(R.choice(('cr_slaba', 'cr_slabb', 'cr_slabc')), round(u, 1), sd, round(l, 1), rot=R.randrange(360), foot=False, up=-.15, scale=round(R.uniform(.7, 1.2), 2))
    # ---- torn cloud at the saddle; what is left of the first snow in the lee
    S['cloudShreds'] = {'fromM': 15250, 'toM': 16060, 'windDeg': 135, 'mps': 15, 'count': 46, 'sizeM': [16, 46], 'highM': [16, 70], 'acrossM': 420, 'amount': .5}
    S['snowPatches'] = [{'atM': m, 'side': sd, 'lat': l, 'longM': a, 'wideM': b, 'deepM': .22, 'turn': t, 'seed': i, 'old': .4} for i, (m, sd, l, a, b, t) in enumerate(((15470, 'left', 26, 13, 4, 10), (15640, 'left', 17, 9, 3, -15), (15700, 'right', 24, 10, 3.5, 20), (15820, 'left', 22, 14, 4.5, 5), (15905, 'right', 17, 8, 3, -10), (15975, 'left', 27, 15, 5, 12)))]
