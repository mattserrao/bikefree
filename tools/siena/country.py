"""The clay hills, km 0–13.5: farms on the ridges with a drive of cypresses, single cypresses against the sky, wheat, olives, vines, one short oak wood (km 8.6–9.1: ground.py lays its floor)."""
from row_fields import rows

CY = ['cipresso0', 'cipresso1']; OLIVE = ['olivo0', 'olivo1']; OAK = ['roverella0', 'leccio0']
# (metre, side, how far off, what kind of farm)
FARMS = [(560, 'right', 218, 'big'), (820, 'right', 268, 'tower'), (1420, 'left', 246, 'big'), (2920, 'left', 262, 'stone'), (3700, 'right', 252, 'tower'), (4300, 'right', 158, 'big'), (5080, 'left', 170, 'stone'), (6180, 'right', 64, 'stone'),
         (7300, 'right', 22, 'big'), (7620, 'left', 236, 'tower'), (8190, 'right', 196, 'big'), (9260, 'left', 262, 'tower'), (10420, 'right', 268, 'big'), (10620, 'left', 232, 'stone'), (11020, 'left', 118, 'tower'), (11680, 'right', 84, 'stone'), (13160, 'left', 268, 'big'),
         (640, 'left', 20, 'stone'), (1330, 'right', 19, 'tower'), (1880, 'left', 21, 'big'), (6990, 'left', 19, 'stone'), (9190, 'left', 19, 'stone'), (12130, 'right', 18, 'tower'),
         (5430, 'left', 15, 'stone'), (11257, 'left', 40, 'big'), (12340, 'left', 17, 'stone'), (12930, 'left', 15, 'tower')]


def farm(m, sd, off, kind):
    H = lambda a, dm, do, turn=0: dict(asset=a, atM=m + dm, side=sd, offM=off + do, turn=turn)
    return {'big': [H('ts_colonica', 0, 0), H('ts_fienile', 27, 7, 90), H('ts_casetta', -23, 5)], 'tower': [H('ts_colombaia', 0, 0), H('ts_fienile', -25, 6, 90)], 'stone': [H('ts_pietra', 0, 0), H('ts_casetta', 21, 6)]}[kind]


def apply(S, api):
    at = api['way'].at; P = S['place']
    P[:] = [q for q in P if not (q['asset'] == 'it_vigna' or q['asset'] == 'it_muretto' and q.get('atM', 0) < 13500)]
    V = S['vegetation']; V['forestDensity'] = .36; V['windows'] = {**V['windows'], 'everyM': 300, 'lengthM': 260, 'reachM': 420, 'keep': .04}; Z = V['zones']
    Z['bands'] = [{'maxM': 9000, 'mix': {'roverella': .72, 'leccio': .28}, 'sunny': {'roverella': .8, 'cipresso': .2}, 'shady': {'roverella': .7, 'leccio': .3}, 'wet': {'roverella': 1}}]; Z['broadleaf'] = {'roverella': .7, 'leccio': .3}; Z['conifer'] = {'cipresso': 1}
    Z['town'] = {'cipresso': .4, 'olivo': .35, 'leccio': .25}
    row = lambda a, b, lat, sd, sp, e, s=1., gap=.06, **o: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': [sd], 'species': sp, 'scale': s, 'gap': gap, **o}
    ring = lambda a, b, l0, l1, sp, gap, s=1., g=.05: {'ring': [list(at(m, l)) for m, l in ((a, l0), (b, l0), (b, l1), (a, l1))], 'species': sp, 'spacingM': gap, 'edgeM': .5, 'scale': s, 'gap': g}
    T = []
    # a drive of cypresses from the road to each farm, a few round it, an old oak in the yard
    for m, sd, off, kind in FARMS:
        k = 1 if sd == 'right' else -1; a = m - 34 if off > 90 else m - 26
        if off > 90: T += [ring(a + d, a + d + 5, k * 13, k * (off - 6), CY, 11, .86, 0) for d in (-4, 6)]
        T += [ring(m + 38, m + 52, k * (off - 14), k * (off + 22), CY, 9, .95), ring(m - 6, m + 14, k * (off + 20), k * (off + 34), OAK, 13, .95)]
    # lone cypresses and pairs on the open land; rows of them where the road runs along a crest
    for m, l, n in ((350, -120, 1), (1010, 60, 1), (1240, -46, 2), (1760, 150, 3), (2080, -88, 1), (2560, 70, 1), (3350, -64, 1), (3560, 110, 3), (5250, 74, 1), (5560, -52, 1), (5700, -170, 3), (6340, -90, 1), (6720, 58, 1), (6980, -130, 3), (7960, -58, 1), (9640, -120, 3), (10120, 66, 1), (10760, 40, 1), (11300, -60, 1), (11880, 130, 3), (12330, -84, 1), (12860, 96, 2)):
        T.append(ring(m, m + 9 * n, l - 4, l + 4, CY, 8, 1.12, 0))
    T += [row(4120, 4400, 8.6, 'left', CY, 15, .95), row(4660, 4900, 8.4, 'right', CY, 14, 1.), row(6010, 6200, 8.6, 'left', CY, 13, 1.), row(10560, 10700, 8.6, 'left', CY, 13, .95), row(11420, 11640, 8.6, 'both' if 0 else 'left', CY, 14, 1.), row(12560, 12780, 8.6, 'right', CY, 13, .95)]
    T += [ring(5930, 5944, 14, 34, CY, 8, .95, 0)]
    # olive groves
    T += [ring(a, b, l0, l1, OLIVE, 9.5, .85, .06) for a, b, l0, l1 in ((2620, 2820, -58, -11), (3140, 3290, 11, 50), (6440, 6660, -60, -11), (8300, 8450, 15, 52), (11180, 11360, 11, 58), (11060, 11170, 14, 60), (12080, 12300, -62, -11), (12960, 13200, 11, 56))]
    # the oak wood, close on both sides: the one place in the shade
    T += [ring(8590, 9060, 7.6, 70, OAK, 9.5, 1.05, .10), ring(8590, 9060, -70, -7.6, OAK, 9.5, 1.05, .10)]
    S['treeRows'] = [q for q in S['treeRows'] if q.get('fromM', 0) > 13500] + T
    S['rowFields'], _ = rows('siena', [('vine', 1660, 'right', 120, 74), ('vine', 3420, 'left', 92, 66), ('vine', 4990, 'right', 110, 70), ('vine', 6840, 'left', 120, 74), ('vine', 7760, 'right', 110, 70), ('vine', 8090, 'left', 104, 66), ('vine', 9720, 'right', 100, 66), ('vine', 11820, 'left', 116, 70), ('vine', 12660, 'left', 116, 72), ('vine', 13330, 'right', 90, 60)])
    S['homes'] = {'set': 'tuscany', 'map': True, 'seed': 528, 'place': [h for f in FARMS for h in farm(f[0], f[1], f[2], f[3])],
                  'fields': [dict(fromM=a, toM=b, side=sd, offM=[o, p], asset=['fm_rotoballe'], crop=0, extras=0, plotM=90) for a, b, sd, o, p in ((900, 1180, 'left', 16, 90), (2300, 2520, 'right', 16, 80), (5330, 5520, 'right', 16, 90), (7060, 7230, 'left', 16, 80), (10880, 11080, 'right', 18, 90))]}
    S['homes']['place'].append(dict(asset='ts_pieve', atM=8266, side='left', offM=15, turn=0)); S['homes']['place'].append(dict(asset='ts_pieve', atM=5912, side='right', offM=17, turn=0))
    S['paving'] = [{'fromM': m - 2.5, 'toM': m + 2.5, 'reachM': off, 'color': '#d2c09c', 'pattern': 'plain', 'town': False} for m, sd, off, k in FARMS if off < 25] + S['paving']      # (a white track from the road to each farm's gate)
    S['homes']['place'] += [dict(asset='fm_trattore', atM=m, side=sd, offM=o, turn=t) for m, sd, o, t in ((1075, 'left', 13, 30), (5475, 'right', 15, -20), (10290, 'left', 14, 40))]
    api['none'] += [[*at(7300, 24), 46], [*at(9300, 20), 26]]      # the plain block, and a house square in the way of the view of Siena
