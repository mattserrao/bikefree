"""What stands beside the road: pale ledges on the uphill bank, timber and signposts in the woods, the truffle hunter, the shepherd's fold, a spring, snow fences and cairns on the white mountain; and who lives there."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from polish.banks import Banks


def scatter(R, a, b, step):
    m, out = a, []
    while m < b: out.append(round(m)); m += step * R.uniform(.62, 1.38)
    return out


def apply(S, api):
    put, R, END, FIN, REYNARD, TEMPETES = (api[k] for k in ('put', 'R', 'END', 'FIN', 'REYNARD', 'TEMPETES')); P = S['place']; B = Banks('ventoux'); S['kits'] = S['kits'] + ['models/ventoux/mountain.json']
    taken = [(6400, 6490), (6850, 6930), (7350, 7440), (18200, 18330), (18660, 18725), (18900, 18960), (19170, 19290), (11600, 11690), (REYNARD - 120, REYNARD + 200), (17330, 17430), (TEMPETES - 130, TEMPETES + 130), (16380, 16560), (19840, 19920), (6870, 6910), (7750, 7950), (9590, 9760)]
    free = lambda m, r=12: all(not a - r < m < b + r for a, b in taken)
    # ledges on the bank above the road: the oaks grow on bare rock; fewer in the deep woods; tall ones above the trees
    for a, b, step, kinds, lat in ((5960, 8280, 105, ('vx_ledge', 'vx_ledgeb', 'vx_ledgeb'), 9.4), (8450, 13000, 330, ('vx_ledgeb', 'vx_boulder'), 9.8), (13100, 14950, 240, ('vx_ledgeb', 'vx_ledge', 'vx_boulder'), 9.6), (15420, 20450, 150, ('vx_crag', 'vx_cragc', 'vx_crag'), 10.6)):
        for m in scatter(R, a, b, step):
            up = B.up(m); s = -1 if up == 'left' else 1; rise = B.off(m, s * 14)
            if not free(m) or not .5 < rise < 9: continue
            k = R.choice(kinds) if rise > 1.5 else 'vx_boulder'; q = round(R.uniform(.82, 1.12), 2); P.append(put(k, m, up, lat + (1.4 if k == 'vx_cragc' else 0), clearM=6, unlessBuilt=4, scale=q, y=-.35, rot=round(R.uniform(-9, 9))))
    for m in scatter(R, 6000, 20400, 190):      # single blocks that rolled down
        if free(m, 0): P.append(put('vx_boulder', m, R.choice(('left', 'right')), round(R.uniform(6.6, 9.5), 1), clearM=2, unlessBuilt=3, scale=round(R.uniform(.35, .75), 2), rot=R.randrange(360), y=-.1))
    # the woods: felled trunks in stacks, walkers' posts where paths leave
    P += [put('vx_timber', m, sd, 9.6, clearM=5, unlessBuilt=4, rot=r) for m, sd, r in ((8700, 'right', 6), (9990, 'right', -8), (10035, 'right', 10), (12010, 'right', 4), (13560, 'right', -6), (14610, 'left', 8))]
    P += [put('vx_sign', m, sd, 5.9, rot=r) for m, sd, r in ((6130, 'right', 10), (8840, 'left', -14), (10960, 'right', 8), (12960, 'left', 12), (15470, 'left', -10), (18060, 'left', 10))]
    P += [put('vx_truffle', 6890, 'right', 7.6, clearM=3)]
    # two clearings: a bee-keeper's in the oaks, a forester's in the cedars
    S['viewLanes'] = S.get('viewLanes', []) + [{'fromM': 7760, 'toM': 7940, 'widthM': 34}, {'fromM': 9600, 'toM': 9750, 'widthM': 30}] + [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((6410, 6480, 26), (6850, 6930, 22), (7360, 7430, 26), (8840, 8930, 24), (9200, 9270, 20), (10060, 10130, 22), (10440, 10520, 24), (11600, 11690, 22), (12330, 12400, 22))]      # (glades: the sun on the wood's floor)
    P += [put('fr_ruches', m, 'right', l, clearM=4, rot=r) for m, l, r in ((7810, 11, 8), (7822, 13, -6), (7836, 10.5, 4))] + [put('vx_borie', 7885, 'left', 13, clearM=8), put('vx_sign', 7915, 'right', 6, rot=8)]
    P += [put('vx_timber', m, sd, l, clearM=5, rot=r) for m, sd, l, r in ((9640, 'right', 11, 5), (9668, 'right', 13, -9), (9705, 'left', 11, 4))]
    def walls(spans, lat=5.6):      # old field walls at the foot of the bank (italy_scenes.walls, but from the route's own baked ground)
        out = []
        for a, b in spans:
            for m in range(a, b, 6):
                s = B.up(m, 13)
                if B.off(m, 13 if s == 'right' else -13) > .8 and R.random() > .05: out.append(put('it_muretto', float(m), s, lat, facing='along', rot=90, unlessBuilt=3))
        return out
    P += [put('vx_borie', 6450, 'left', 11, clearM=6), put('vx_timber', 7395, 'left', 9.5, clearM=5, rot=7), put('vx_timber', 10485, 'right', 10, clearM=5, rot=-6), put('vx_refuge', 18262, 'left', 12, clearM=10), put('vx_belvedere', 18692, 'left', 11.5, clearM=9, y=.9), put('vx_bigbike', 18930, 'right', 13, clearM=9, rot=18, y=-.1), put('vx_needles', 19232, 'left', 15, clearM=10, y=-.8)]
    P += walls(((6500, 6660), (7440, 7560), (8330, 8700), (9790, 9960)))      # an old forest wall under the first cedars
    # the white mountain: the fold on its shelf, the spring, fences against the snow, cairns
    P += [put('vx_borie', 21095, 'left', 12, clearM=26)]      # (a stone shelter where a map building stood yellow against the sky)
    P += [put('vx_fold', 16460, 'right', 15, clearM=16, y=-.2), put('vx_spring', 17380, 'right', 6.8, clearM=4)]
    P += [put(k, m, B.up(m), l, clearM=6, scale=q, y=-.35) for k, m, l, q in (('vx_crag', 16790, 11, 1), ('vx_cragc', 16890, 12.5, .9), ('vx_crag', 17185, 11, 1.1), ('vx_crag', 17560, 11, 1), ('vx_cragc', 17980, 13, 1), ('vx_crag', 18700, 11, 1))]
    for a, sd, n, lat in ((15860, 'left', 5, 13), (16890, 'left', 5, 12), (17660, 'right', 6, 14), (18340, 'right', 5, 15), (19880 + 160, 'right', 5, 13)): P += [put('vx_fence', a + k * 7.1, sd, lat + .35 * (k % 2), y=-.1) for k in range(n)]
    P += [put('vx_cairn', m, sd, l, scale=k, y=-.05) for m, sd, l, k in ((15560, 'right', 8.5, 1), (17130, 'left', 8, 1.15), (17760, 'left', 7.6, 1), (18520, 'left', 7.4, 1), (18830, 'right', 7.6, 1.1), (19270, 'right', 8.5, 1.25), (19700, 'left', 7.6, 1), (20330, 'left', 8, 1.1))]
    S['herdSpots'] = [{'atM': 6888, 'side': 'right', 'lat': 6.6, 'kind': 'collie', 'count': 1, 'spreadM': 1.2, 'walk': 0}, {'atM': 11620, 'side': 'left', 'lat': 11, 'kind': 'boar', 'count': 3, 'spreadM': 4, 'walk': .3, 'scale': 1.45, 'faceDeg': 148}, {'atM': 11622, 'side': 'left', 'lat': 12.5, 'kind': 'boarYoung', 'count': 6, 'spreadM': 5, 'faceDeg': 148, 'walk': .6, 'scale': 1.35},
                      {'atM': 16470, 'side': 'right', 'lat': 22, 'kind': ['sheep', 'sheepSuffolk'], 'count': 16, 'spreadM': 13, 'walk': .3}, {'atM': 16430, 'side': 'left', 'lat': 12, 'kind': 'sheep', 'count': 9, 'spreadM': 9, 'walk': .3}, {'atM': 16449, 'side': 'right', 'lat': 9.5, 'kind': 'collie', 'count': 1, 'spreadM': 2},
                      {'atM': 18960, 'side': 'right', 'lat': 19, 'kind': 'chamois', 'count': 5, 'spreadM': 9, 'walk': .3}, {'atM': 19560, 'side': 'left', 'lat': 15, 'kind': 'chamois', 'count': 3, 'spreadM': 6, 'walk': .3}]
    S['life'].pop('sheep', None)      # (the old flocks stood 90 m off, seen by nobody)
