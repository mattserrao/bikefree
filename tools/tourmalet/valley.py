"""Above the last trees: Super-Barèges with the lift's house and stalls, then grass, scree and boulders, shepherds' huts and folds, cows and marmots; torches light bend by bend up the road ahead; a flock crosses with the Pic du Midi behind it."""
import math, random
from . import plan, way
from .village import adder, people, wall


def apply(S, api):
    it = adder(S); R = random.Random(2115); up = way.uphill; down = lambda m: 'left' if up(m) == 'right' else 'right'
    def put(a, m, sd, l, r=5, most=2.4, reach=60, **o):
        q = way.level(m, sd, l, r, reach, most, 14)
        if q: it(a, q[0], sd, q[1], **o); return q
        print('no level ground for', a, m, sd)
    sd = down(sum(plan.SKI) / 2); a, b = plan.SKI; it('tm_telesiege', a + 66, sd, 17); [it('tm_buvette', a + 14 + 11 * i, sd, 10.5) for i in range(3)]; [it('sv_tisch', a + 92 + 5 * i, sd, 10 + 3.4 * (i % 2), rot=30 * i) for i in range(7)]; it('tm_borne', a + 5, sd, 7.6); [it(f'tm_drapeau{i % 3}', a + 6 + 17 * i, sd, 20) for i in range(8)]; people(S, (a + 100, sd, [8, 15], 28, 12, 'talk', 'around'), (a + 26, sd, [6.5, 8.5], 26, 9, 'mixed', 'road'))
    # huts and folds, one every five hundred metres or so
    for i, (m, l) in enumerate(plan.HUTS):
        s, l = plan.hut(m, l); it('tm_cabane', m, s, l, rot=(m // 10) % 13 - 6)
        if i in (0, 2, 5, 7): wall(it, m + 10, m + 38, s, l - 4); S['herdSpots'].append({'atM': m + 24, 'side': s, 'lat': l + 4, 'kind': ['sheep'], 'count': 20, 'flock': True, 'spreadM': 11, 'walk': .1, 'scale': 1.2})
    # the old avalanche walls and the new racks, tier over tier on the open slope
    for m, r0, n, tiers in ((11780, 70, 4, 4), (12560, 74, 4, 4), (13560, 72, 5, 4)):
        for t in range(tiers):
            for i in range(n):
                a, l = m - n * 15 + i * 30 + 15 * (t % 2), r0 + 28 * t
                if way.metre(*way.at(a, l if up(m) == 'right' else -l))[1] > 34: it('tm_ratelier' if t == tiers - 1 else 'tm_paravalanche', a, up(m), l, foot=False)      # (none by the road, where it bends in under them)
    for m, l in ((10540, 14), (10900, 13)): q = way.level(m, down(m), l, 5, 60, 3.8, 14); it('tm_grange' if m < 10800 else 'tm_ferme', q[0], down(m), q[1], rot=8) if q else print('no level ground', m)
    S['herdSpots'] += [{'atM': m, 'side': up(m), 'lat': 18, 'kind': plan.COWS, 'count': n, 'spreadM': 14, 'walk': .2, 'scale': 1.15} for m, n in ((10600, 7), (11860, 7), (12500, 6), (13500, 9))] + [{'atM': 13900, 'side': down(13900), 'lat': 12, 'kind': plan.COWS, 'count': 5, 'spreadM': 8, 'walk': .1, 'scale': 1.15}]
    # boulders that came down with the snow
    m = 11440.
    while m < 18500:
        s = R.choice((up(m), up(m), down(m))); l = R.uniform(8.4, 26); k = R.choice((0, 0, 1, 1, 2)); g = 1 if s == 'right' else -1; r = (1.2, 1.9, 2.8)[k]
        rise, near = way.rise(m, g * l, r)
        if rise < 1.0 * r and near > r + 5.4 and all(abs(m - h) > 13 for h, _ in plan.HUTS) and not any(p - 8 < m < q + 8 for p, q in ((plan.FLOCK - 90, plan.FLOCK + 60), plan.SKI, (17380, 17480), (13130, 13200))) and not (s == down(m) and any(p < m < q for p, q in plan.TERRACES)): it(f'tm_roche{k}', m, s, l, rot=R.randrange(360), scale=round(R.uniform(.5, .95), 2), up=round(-.25 - .45 * max(0, rise), 2))
        m += R.uniform(14, 46)
    # marmots on their mound: two on the watch, two at the grass
    [it(a, 13148 + d, up(13150), l, rot=r, scale=1.5, up=.05) for a, d, l, r in (('tm_marmotte', 0, 7.6, 10), ('tm_marmotte', 3.2, 8.6, -25), ('tm_marmotte1', 5.4, 7.4, 60), ('tm_marmotte1', 1.6, 9.6, -120))]; it('tm_roche0', 13154, up(13154), 9.6, rot=30, scale=.8, up=-.3)
    # the torches: rose at the foot, gold under the pass
    cols = ['#f3746a', '#f58c62', '#f6a562', '#f6bf68', '#f6d472', '#f6e48e']; A, B, out = 14420, 18480, []
    for m, i in [(q, abs(math.sin((q - A) / 95 + math.sin(q / 210)))) for q in range(A, B, 13)]: u = (m - A) / (B - A); out.append({'atM': m, 'right': 6.5 if up(m) == 'left' else -6.5, 'color': cols[min(5, int(u * 6))], 'highM': round((3 + 15 * i) * (1 + .4 * u)), 'wideM': round((5 + 15 * i) * (1 + .3 * u)), 'puffs': 9, 'onM': [round(12860 + 190 * u), 14060], 'farM': 3400})
    S['fanSmoke'] = out + [{'atM': m, 'right': (6.4 if up(m) == 'right' else -6.4), 'color': c, 'highM': 8, 'wideM': 6, 'puffs': 26} for m, c in ((17330, '#ffbc48'), (17520, '#ff5a4a'), (17820, '#3f7fd0'), (18420, '#ffd95c'))]
    # the flock
    f = plan.FLOCK; S['herdCrossing'] = [{'atM': f + d, 'from': up(f), 'kind': ['sheep'], 'count': 60, 'flock': True, 'fromLat': 12 + 2 * i, 'toLat': 17.5, 'climbs': True, 'leadM': (150, 128, 106)[i], 'clearM': (52, 40, 30)[i], 'fileM': 44, 'slantM': 11, 'scale': 1.2} for i, d in enumerate((-16, -5, 6))]
    S['herdSpots'] += [{'atM': f + d, 'side': down(f + d), 'lat': 13, 'kind': ['sheep'], 'count': 26, 'flock': True, 'spreadM': 9, 'walk': .2, 'scale': 1.2} for d in (-52, 14)]
    S['herdSpots'] += [{'atM': f - 100, 'side': up(f), 'lat': 13, 'kind': ['sheep'], 'count': 22, 'flock': True, 'spreadM': 13, 'walk': .3, 'scale': 1.2}, {'atM': f - 34, 'side': down(f), 'lat': 7.4, 'kind': [plan.DOG], 'count': 1, 'spreadM': .6, 'walk': 0, 'scale': 1.7}]; people(S, (f - 28, down(f), [7, 9], 3, 2, 'mixed', 'road'), (f + 44, up(f), [8, 10], 3, 2, 'talk', 'road'))
