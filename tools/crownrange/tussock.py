"""The last four kilometres: red tussock and nothing else, schist standing out of it, a miner's hut, low walls where the road looks out over the basin, torn cloud over the ridge, a little of the first snow at the saddle."""
import math, random
from britain import walls
from . import plan as P, way
from .town import DRY, LOW


def apply(S, api):
    T = walls.kit(S); R = random.Random(41); it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o}); W = lambda a, b, sd, lat, k=LOW, **o: walls.beside(T, way, a, b, sd, lat, k, **{'ruin': False, **o})
    S['mountainRoad']['guardwalls'] = []; S['lookouts'] = [{'atM': m, 'side': 'ocean', 'widthM': d - 1.5, 'lengthM': 2 * h - 4, 'color': '#8f8a80', 'benches': 0} for m, h, sd, d in P.LOOKOUTS]
    # where one stops and looks: a level of trodden gravel, a low wall round its edge, a stone seat
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 200]
    for m, h, sd, d in P.LOOKOUTS:
        g = 1 if sd == 'right' else -1; a, b, l = m - h, m + h, 5 + d - .8; walls.over(T, way, [way.plan(a + 1.5, g * 6.4), way.plan(a + 1.5, g * l), way.plan(m, g * (l + .6)), way.plan(b - 1.5, g * l), way.plan(b - 1.5, g * 6.4)], LOW, seed=m, clear=5.4)
        [it('cr_seat', m + u, sd, l - 2.2, face='away') for u in (-h * .45, h * .45)]
        for e in (-1, 1): [it(k, m + e * (h + w), sd, q, rot=r, foot=False, up=-.25) for k, w, q, r in (('cr_slabd', 1.5, 4.4 + d, 40), ('cr_slabb', .2, 1.6 + d, 110), ('cr_slaba', 1.8, 9.2, 200))]      # a few blocks at its two ends keep the cars in
        S['roadKit'].setdefault('bare', []).extend([[round(u, 1), g * (5 + d * .5), d * .5 + .6] for u in range(int(m - h + 4), int(m + h - 2), 6)])
    # whoever has stopped stands on the gravel
    S['place'] = [q for q in S['place'] if not (q['asset'] in ('nz_waka', 'nz_wakab', 'nz_ute') and (7950 < q['atM'] < 8100 or 13100 < q['atM'] < 14700))]
    S['place'] += [{'asset': a, 'atM': m, 'side': 'right', 'lateralM': l, 'facing': 'along', 'rot': r, 'roadYM': .1, 'unlessBuilt': 0} for a, m, l, r in (('nz_waka', 8012, 10.5, 14), ('nz_ute', 13220, 11, 10), ('nz_wakab', 14512, 12.5, 24), ('nz_ute', 14519, 13.5, 24), ('nz_waka', 14545, 13, 200))]
    # low walls on the outer side, open where the view is best
    rim = {k: v for k, v in S['terraceWalls'][0].items() if k not in ('fromM', 'toM', 'side', 'gaps')}
    for a, b in ((12400, 12700), (12850, 13185), (13290, 13460), (13580, 13800), (13900, 14060), (14260, 14470), (14860, 15040)):
        S['terraceWalls'].append({'fromM': a, 'toM': b, 'side': 'right', **rim, 'maxM': 3, 'parapetM': .55, 'color': '#8f897c', 'cope': '#9d978a', 'stones': ['#8b867b', '#9c9688', '#77736a', '#8f8470']}); [it('cr_slabb', m, 'right', 5.6, rot=r, foot=False, up=-.1, scale=1.05) for m, r in ((a - 1.5, 20), (b + 1.5, 200))]
    for m in range(12300, 15960, 90): it('cr_snowpole', m, 'left' if (m // 90) % 2 else 'right', 4.9)
    for a, m, sd, off, _, _ in P.FARM[3:]: it(a, m, sd, off, foot=False, up=.8)
    S['roadKit'].setdefault('bare', []).extend([[13705, -19, 6], [13702, -11, 4]])      # (the grass trodden down before the hut)
    W(13670, 13690, 'left', 8.5, DRY); W(13722, 13745, 'left', 8.5, DRY)
    # an old sheepfold, a ring of dry stone with a gap, and the few that found shelter in it
    c = way.plan(14640, -18); ring = [(c[0] + 8.5 * math.cos(q), c[1] + 7.5 * math.sin(q)) for q in [.35 + i * (2 * math.pi - .7) / 14 for i in range(15)]]; walls.over(T, way, ring, DRY, seed=5, clear=6.0); S['herdSpots'].append({'atM': 14640, 'side': 'left', 'lat': 18, 'kind': 'sheepMerinoDust', 'count': 9, 'spreadM': 4.2, 'walk': .1})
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
    S['cloudShreds'] = {'fromM': 14900, 'toM': 15560, 'windDeg': 135, 'mps': 15, 'count': 40, 'sizeM': [14, 36], 'highM': [18, 70], 'acrossM': 420, 'amount': .38}
    S['snowPatches'] = [{'atM': m, 'side': sd, 'lat': l, 'longM': a, 'wideM': b, 'deepM': .22, 'turn': t, 'seed': i, 'old': .4} for i, (m, sd, l, a, b, t) in enumerate(((15470, 'left', 26, 13, 4, 10), (15640, 'left', 17, 9, 3, -15), (15700, 'right', 24, 10, 3.5, 20), (15820, 'left', 22, 14, 4.5, 5), (15905, 'right', 17, 8, 3, -10), (15975, 'left', 27, 15, 5, 12)))]
