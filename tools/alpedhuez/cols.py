"""The road before the climb, 111 km in ten chapters, each with its own trees, its own openness and one or two things of size: Col Bayard in the morning, the farms of the Champsaur, bare Col du Noyer, the bowl of the Dévoluy, the Souloise gorge, the Sautet lake and Corps, orchards of the Beaumont, the poplars of the Bonne, dark woods up to the Col d'Ornon, the gorge down to the Oisans."""
import random
from . import plan, way
from .base import adder, crowd, people
OPEN = [(40700, 43560, 15), (3300, 3900, 40), (4880, 6050, 40), (5700, 7600, 26), (8300, 10200, 30), (13000, 14900, 44), (16300, 17200, 40), (22550, 25500, 60), (26300, 28400, 44), (29000, 29700, 30), (33300, 34600, 50), (36000, 36700, 30), (46300, 49200, 44), (51250, 52700, 22), (53300, 54600, 34), (56100, 57900, 34), (59700, 60600, 40), (62600, 64200, 46), (66200, 67500, 30), (69100, 70200, 34), (75700, 76700, 30), (80600, 82900, 34), (88700, 90200, 30), (96700, 99100, 60), (99800, 101200, 40), (108900, 110950, 34)]
STANDS = [(300, 4800, {'oak': .6, 'scots': .4}), (5300, 7700, {'scots': .5, 'aspruce': .5}), (7700, 18600, {'ash': .7, 'oak': .3}), (18900, 22600, {'alarch': 1}), (25300, 31500, {'blackpine': .75, 'alarch': .25}), (34600, 40300, {'beech': .7, 'afir': .3}), (40300, 43200, {'ash': .7, 'aspruce': .3}), (43200, 46300, {'aspruce': .8, 'afir': .2}), (49200, 55000, {'ash': .5, 'oak': .5}), (57900, 60000, {'walnut': .7, 'ash': .3}), (60000, 62600, {'blackpine': .85, 'oak': .15}), (64200, 66100, {'beech': 1}), (66100, 69000, {'oak': .7, 'ash': .3}), (70200, 75700, {'beech': 1}), (76700, 80600, {'ash': .8, 'walnut': .2}), (83000, 88700, {'beech': .4, 'aspruce': .6}), (90200, 96700, {'aspruce': .85, 'alarch': .15}), (101200, 104900, {'beech': .9, 'ash': .1}), (105400, 108900, {'ash': .5, 'aspruce': .5}), (113200, 116000, {'walnut': .75, 'ash': .25}), (116000, 121200, {'alarch': 1}), (121200, 125200, {'alarch': .8, 'aspruce': .2})]
FLOCK = 23560


def apply(S, api):
    it = adder(S); R = random.Random(1986); V = S['vegetation']; Z = V['zones']
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 200, 'share': .96, 'mix': m} for a, b, m in STANDS]; S['viewLanes'] = S.get('viewLanes', []) + [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in OPEN]
    for q in Z['bands']: q['mix'].pop('fieldmaple', None); [q[k].pop('fieldmaple', None) for k in ('sunny', 'shady', 'wet') if k in q]
    Z['broadleaf'].pop('fieldmaple', None)
    row = lambda a, b, lat, sp, e=9, sd='both', to=None, k=1.: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': sd, 'species': sp, 'scale': k, 'gap': .1, **({'latToM': to} if to else {})}
    P = ['fieldmaple0']      # (planted as a poplar: js/engine/routes.js "trees")
    S['treeRows'] = S.get('treeRows', []) + [row(15150, 16250, 8.2, ['ash0', 'ash1'], 15), row(48100, 49000, 8.2, ['walnut0'], 17), row(66300, 67400, 8.2, ['walnut0'], 16), row(77300, 79300, 9.5, P, 9, 'left'), row(81000, 82700, 9.5, P, 9), row(109650, 110850, 9.5, P, 9, 'right'), row(5750, 7500, 14, ['aspruce0', 'scots0'], 48, to=34), row(8350, 10100, 13, ['ash0', 'oak0'], 46, to=36), row(26400, 28300, 15, ['blackpine0'], 42, to=40), row(33400, 34500, 16, ['blackpine0', 'alarch0'], 38, to=44),
                                             row(46400, 48000, 13, ['ash0', 'oak0'], 52, to=36), row(63500, 64100, 13, ['oak0'], 48, to=34), row(88800, 90100, 13, ['ash0', 'aspruce0'], 46, to=30), row(57000, 57850, 12, ['oak0'], 9, 'right', 13), row(57000, 57850, 21, ['oak0'], 9, 'right', 22), row(59800, 60500, 12, ['oak0'], 9, 'right', 13), row(59800, 60500, 21, ['oak0'], 9, 'right', 22)]
    from row_fields import rows
    F, clear = rows('alpedhuez', [('lavender', 3420, 'right', 90, 60), ('lavender', 3560, 'left', 110, 55), ('lavender', 3740, 'right', 120, 60), ('vine', 113320, 'left', 90, 46), ('lavender', 59640, 'left', 130, 50)]); S['rowFields'] = F; S['viewLanes'] += clear
    # farm things, spread so that something of size comes by every few hundred metres
    def field(a, b, sd, what='sunflowers', near=9, deep=3, e=7.6, step=5.):
        m = a
        while m < b: [it(what, m, sd, near + step * k, foot=False) for k in range(deep)]; m += e
    field(13350, 13480, 'right'); field(63000, 63140, 'left'); field(69500, 69600, 'right'); field(110150, 110290, 'left', 'corn'); field(56590, 56710, 'right'); field(60190, 60300, 'right', 'corn'); field(65750, 65860, 'right'); field(81600, 81720, 'right', 'corn')
    for a, b in ((13050, 14850), (16350, 17100), (46400, 49000), (62700, 64100), (66300, 67400), (69200, 70100), (75800, 76600), (110000, 110900), (8400, 10100), (33400, 34500)):
        for m in range(a, b, 210): sd = R.choice(('left', 'right')); k = way.rise(m, 15 if sd == 'right' else -15, 4)[0]; k < 1.6 and it('ah_balles' if R.random() < .7 else 'hayrack', m + R.randrange(60), sd, R.uniform(13, 22), rot=R.randrange(-30, 30))
    for m, sd, a in ((2350, 'right', 'ah_charrette'), (9100, 'left', 'fd_tractor'), (13700, 'left', 'fd_tractor'), (47200, 'right', 'fd_tractor'), (63700, 'right', 'ah_charrette'), (76100, 'left', 'fd_tractor')): it(a, m, sd, 13, rot=25)
    [it('ah_strawman', m, sd, 15) for m, sd in ((16700, 'left'), (47700, 'left'))]; it('ah_velo', 14300, 'right', 26, scale=1.2); it('ah_velo', 82300, 'left', 24)
    # groups of people by the road, now and then: a family, a village's table
    for i, m in enumerate((2900, 6200, 9300, 14330, 16680, 20800, 27200, 31000, 34200, 38300, 47690, 50200, 53900, 57300, 60200, 63400, 66900, 71800, 75900, 78400, 82280, 86500, 91500, 94800, 100300, 103000, 107300, 109800)): sd = way.uphill(m); people(S, (m, sd, [6, 8.4], 6, 4 + i % 4, ('cheer', 'mixed', 'cheer')[i % 3], 'road')); i % 3 == 1 and it('rc_table', m + 9, sd, 9.4)
    # ---- Col Bayard: the painted sundial, flags, balloons rising out of the Champsaur beyond it
    up = way.uphill(5010); it('ah_cadran', 5020, up, 13); crowd(S, 4860, 5150, 1.0, 3, name='Col Bayard'); [it(f'rc_flag{i % 4}', 4890 + 40 * i, ('left', 'right')[i % 2], 8.6) for i in range(6)]
    S['balloons'] = {'list': [{'atM': a, 'side': sd, 'latM': l, 'upM': u, 'r': r, 'paints': p, 'swayM': 5} for a, sd, l, u, r, p in ((6100, 'right', 170, 80, 11, ['#c8282c', '#f3efe4']), (6900, 'left', 220, 130, 11, ['#2358a8', '#f2c41c']), (7600, 'right', 260, 60, 11, ['#f2c41c', '#c8282c']), (8900, 'right', 150, 110, 11, ['#ff7a14', '#f3efe4']), (9700, 'left', 260, 170, 11, ['#3f6f45', '#f2c41c']))]}
    # ---- Col du Noyer: bare turf and pale stone, a flock over the road, the refuge
    side = way.uphill(24880); it('ah_refuge', 24870, side, 15); crowd(S, 24560, 24840, .7, 2, barrier=False, name='Col du Noyer'); crowd(S, 24846, 25010, 1.2, 3, name='Col du Noyer'); it('sv_fernrohr', 24960, side, 7.5); it('ah_table', 24985, side, 10)
    fu = way.uphill(FLOCK); S['herdCrossing'] = S.get('herdCrossing', []) + [{'atM': FLOCK + d, 'from': fu, 'kind': ['sheep', 'sheep', 'sheepSuffolk'], 'count': 50, 'flock': True, 'fromLat': 15 + 2 * i, 'toLat': 9, 'leadM': 160, 'clearM': 44, 'fileM': 34, 'slantM': 20, 'scale': 1.15} for i, d in enumerate((-14, 0, 12))]; [it('tf_tarc', FLOCK - 52 + 4 * i, fu, 10, foot=False) for i in range(7)]
    for m, k, sd in ((23420, 30, None), (26700, 14, None), (28150, 12, None), (33800, 16, None)): S.setdefault('herdSpots', []).append({'atM': m, 'side': sd or way.uphill(m), 'lat': 17, 'kind': ['sheep', 'sheepSuffolk'], 'count': k, 'spreadM': 15, 'walk': .2, 'scale': 1.15})
    for i in range(130):
        m = R.uniform(*R.choice(((22500, 25400), (26000, 29000), (33300, 34600), (96800, 99000)))); sd = R.choice(('left', 'right')); l = R.uniform(9, 26); k, near = way.rise(m, l if sd == 'right' else -l, 2.8)
        if k < 1.7 and near > 8.2: it(f'tf_stanca{i % 3}', m, sd, l, rot=R.randrange(360), scale=round(R.uniform(.8, 1.7), 2), up=-.35)
    # ---- the Dévoluy: ponies that run along, a sheepfold
    S['herdRun'] = S.get('herdRun', []) + [{'fromM': 27050, 'toM': 27420, 'side': 'right', 'lat': 15, 'outLat': 60, 'kind': 'tolterDun', 'count': 7, 'leadM': 14, 'spreadM': 8}]; it('tf_stana', 33776, 'left', 16); it('sv_trog', 29400, way.uphill(29400), 8)
    # ---- the Souloise gorge: pale walls close in on the road, the stream runs white beside it
    pale = {'reachM': 60, 'steep': 1.05, 'stepM': 3.2, 'bedM': 3.4, 'jointM': 8.5, 'deepM': 2.7, 'merge': .3, 'bare': True, 'wet': .3, 'color': '#a59f90', 'color2': '#8b8578', 'rim': '#97917f', 'roadM': 6.5}; C = S['cliffFaces'] = S.get('cliffFaces', []); n = 0
    for a in range(plan.GORGE[0], plan.GORGE[1] - 40, 84):
        b = a + 142      # (each wall runs out over 16 m at either end: they overlap by half)
        if a < 41640 and b > 41530: a, b = (min(a, 41420), 41528) if a < 41510 else (41632, max(b, 41730))
        for sd in (1, -1):
            hill = (sd > 0) == (b < 42760)
            if not hill and b > 42720: continue
            o = 6.0 if hill else 22; p, q = way.at(a, sd * o), way.at(b, sd * o); y = way.h((a + b) / 2); C.append({'from': list(p), 'to': list(q), 'into': round((way.head((a + b) / 2) + 90 * sd) % 360, 1), 'low': round(y - 3, 1), 'high': round(y + 58, 1), 'seed': n, **pale}); n += 1
    for a0, b0, sd in ((73790, 73970, 1), (106960, 107170, -1)):      # (two smooth banks of rock further on get beds and joints too)
        for a in range(a0 - 30, b0 - 30, 60): b = a + 120; p, q = way.at(a, sd * 6.6), way.at(b, sd * 6.6); y = way.h((a + b) / 2); C.append({'from': list(p), 'to': list(q), 'into': round((way.head((a + b) / 2) + 90 * sd) % 360, 1), 'low': round(y - 3, 1), 'high': round(y + 34, 1), 'seed': n, **pale}); n += 1
    brook = [way.at(m, -(15.5 + 2.2 * __import__('math').sin(m / 47))) for m in range(40300, 41500, 12)], [way.at(m, -(16 + 2.2 * __import__('math').sin(m / 41))) for m in range(41660, 42680, 12)]
    S['streams'] = S.get('streams', []) + [{'name': 'La Souloise', 'path': [list(p) for p in b], 'widthM': 8, 'minRoadM': 11, 'belowRoadM': 3.2, 'bedM': .8, 'color': '#3f7a78', 'bank': '#b8b2a4', 'wild': .4, 'riffle': .4, 'foam': .35, 'roadKeepM': 10} for b in brook]
    # ---- the Beaumont and the Bonne: orchards (the oaks in rows), bees, a well
    [it('ah_ruches', m, sd, 10) for m, sd in ((57100, 'left'), (60050, 'left'), (77000, 'right'))]; it('ah_tour', 72300, way.uphill(72300), 17); it('ah_chapelle', 65100, way.uphill(65100), 14); it('ah_chapelle', 88000, 'left', 14); it('sv_wasserrad', 84700, 'left', 13); it('sv_brunnen', 80300, 'right', 11)
    for m, k in ((59900, 7), (75950, 8), (81800, 9), (89300, 8), (99900, 9), (100700, 8)): S['herdSpots'].append({'atM': m, 'side': way.uphill(m) if k % 2 else ('left' if way.uphill(m) == 'right' else 'right'), 'lat': 18, 'kind': ['angus' if False else 'cow'], 'count': k, 'spreadM': 14, 'walk': .15, 'scale': 1.1})
    # ---- Col d'Ornon: grass, cows with bells, the great wooden marmot
    ou = way.uphill(98560); it('ah_marmotte', 98570, ou, 14, scale=1.15); crowd(S, 98300, 98530, .7, 2, barrier=False, name="Col d'Ornon"); crowd(S, 98540, 98700, 1.2, 3, name="Col d'Ornon"); it('ah_cloche', 98130, way.uphill(98130), 12); S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': 17, 'kind': ['cow'], 'count': 9, 'spreadM': 16, 'walk': .15, 'scale': 1.1} for m, sd in ((97000, 'left'), (97500, 'right'), (98000, 'left'))]
    [it('ah_grimpeurs', m, way.uphill(m), 16) for m in (106100,)]
