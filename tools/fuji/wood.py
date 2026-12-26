"""What grows along the climb, one wood after the other, and what lies on the ground when nothing grows any more: cinder, bombs of lava, old snow."""
import random
from . import GAL, G4, JUK, OKU, SPUR, STREET, WOODS as W, land, way


def rows(a, b, l, sp, e, sd='both', **o): return {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({} if sd == 'both' else {'sides': sd}), **o}


def apply(S, api):
    H = api['H']; put, clearings, sight = (H[k] for k in ('put', 'clearings', 'sight')); PEAK = (35.3606, 138.7274); R = random.Random(29)
    V = S['vegetation'] = H['spring']([{'maxM': 1080, 'mix': {'akamatsu': .55, 'konara': .3, 'sakura': .15}}, {'maxM': 1390, 'mix': {'konara': .5, 'yamazakura': .1, 'akamatsu': .4}}, {'maxM': 1620, 'mix': {'konara': .36, 'afir': .34, 'alarch': .3}}, {'maxM': 1930, 'mix': {'alarch': .36, 'afir': .34, 'bjork': .3}}, {'maxM': 2030, 'mix': {'afir': .3, 'arolle': .4, 'bjork': .3}}, {'mix': {'arolle': .8, 'bjork': .1, 'rogn': .1}}],
        {'akamatsu': .5, 'konara': .5}, {'konara': .8, 'yamazakura': .2}, {'afir': .6, 'aspruce': .4}, cover=('shibakusa', 'kayakusa', 'shibakusa', 'sumire', 'sasa'), canopyM=15, forestDensity=.84, vergeDensity=.72)
    V['windows'].update(everyM=900, at=[5570, 12700, 14000, 15600, 16600, 17700, G4, 20700, 22000, OKU, 24300], atLengthM=300)
    Z = V['zones']; Z['broadleafMaxM'] = 1620; Z['alpine'] = {'arolle': 1}; Z['crowns'] = {**H['CROWNS'], 'alarch': [3, 4], 'afir': [2.8, 4], 'aspruce': [3, 4], 'bjork': [3, 4.5], 'arolle': [3, 3]}
    Z['roles'] = {**H['ROLES'], 'moistShrub': ['tsutsuji', 'tsutsuji'], 'chute': ['tsutsuji', 'tsutsuji'], 'openPlant': ['shibakusa', 'shibakusa'], 'dryPlant': 'shibakusa', 'dryShrub': 'tsutsuji', 'creekShrub': 'tsutsuji', 'krummholz': ['arolle1', 'arolle1'], 'talus': ['iwa0', 'iwa1'], 'stone': 'iwa0'}
    Z['under'] = ['sasa', 'shibakusa', 'sasa', 'shibakusa']; g = [['shibakusa', .6], ['kayakusa', .75], ['sasa', 1]]; Z['grasses'] = {'east': g, 'valley': g, 'subalpine': [['shibakusa', .66], ['sasa', 1]], 'alpine': [['shibakusa', .7], ['sasa', 1]]}; Z['swap'] = {**H['SWAP'], 'shrub0': 'tsutsuji', 'sage': 'tsutsuji', 'beargrass': 'shibakusa', 'rock0': 'iwa0', 'rock1': 'iwa1'}
    Z['stands'] = [{'fromM': W[k][0], 'toM': W[k][1], 'reachM': 60, 'share': 1, 'mix': mix, **o} for k, mix, o in (('pine', {'akamatsu': 1}, {}), ('glades', {'konara': .8, 'yamazakura': .2}, {}), ('cypress', {'sugi': 1}, {}), ('larch', {'alarch': 1}, {}), ('mixed', {'konara': .4, 'afir': .6}, {}), ('birch', {'bjork': 1}, {}), ('firs', {'aspruce': .7, 'afir': .3}, {}), ('lava', {'arolle': .5, 'bjork': .5}, {}), ('slag', {'arolle': .8, 'rogn': .1, 'bjork': .1}, {}), ('bare', {'arolle': .9, 'rogn': .1}, {}))]
    Z['high'] = {'aboveM': 1708, 'overM': 12, 'cover': ['sasa', 'sasa', 'sasa', 'shibakusa']}
    V['coverBands'] = [{'maxM': 1270, 'cover': ['shibakusa'], 'keep': .55}, {'maxM': 1400, 'cover': ['shibakusa'], 'keep': 1}, {'maxM': 1508, 'cover': ['shibakusa'], 'keep': .25}, {'maxM': 1645, 'cover': ['shibakusa'], 'keep': .7}, {'maxM': 1862, 'cover': ['sasa'], 'keep': 1}, {'maxM': 2004, 'cover': ['sasa'], 'keep': .3}, {'cover': ['shibakusa'], 'keep': .06}]
    T = S['treeRows']
    # cherries out of the town, then the pines by the toll gate
    T += [rows(STREET + 40, 2560, 10.5, ('sakura0', 'sakura1'), 14, 'right', gap=.08), rows(STREET + 40, 2560, 27, ('sakura0', 'sakura1'), 17, 'left', gap=.12)] + [rows(a, b, l, ('akamatsu0',), 11, sd, gap=.12) for a, b, l, sd in ((2560, 2660, 9.5, 'right'), (2760, 3560, 9.5, 'right'), (2960, 3560, 19, 'left'))]
    def without(a, b, holes):      # a planted row, open where something stands to be seen
        for p, q in holes: yield a, p; a = q
        yield a, b
    T += [rows(a, b, 9.2, ('sugi0',), 13, gap=.1) for a, b in without(*W['cypress'], ((8120, 8180), (8372, 8446), (8866, 8910), (9430, 9500)))] + [{**rows(a, b, 9.5, ('alarch0',), 9, gap=.04), 'rows': 3, 'rowM': 7.5} for a, b in without(*W['larch'], ((10768, 10812), (11585, 11664)))]
    T += [{**rows(a, b, 9.5, ('aspruce0', 'aspruce0', 'afir0'), 6.5, gap=.05), 'latToM': 30} for a, b in ((16300, 16560), (17500, 18240))]
    # views: no tree between the road and the cone where the land leaves it free, none on the way out over the cloud
    S['viewLanes'] += [{'fromM': 0, 'toM': STREET + 120, 'widthM': 34}, {'fromM': STREET, 'toM': 2560, 'widthM': 12}] + sight('fuji', PEAK, ((1200, 2640), (2760, 3300), (3620, 4460), (4570, 4820), (5010, 6060), (6560, 6820), (7260, 7640), (12880, 13420), (14040, 14240), (17240, 17460), (17580, 17940), (18340, 18920), (21780, 22040), (23680, 23900), (24480, 24640)), dist=(16, 30, 46, 64, 84, 104, 126, 150), width=16)
    F = clearings('fuji')
    S['viewLanes'] += [{'fromM': W['larch'][0], 'toM': W['larch'][1], 'widthM': 29}]
    for k, step, lat, r in (('glades', 130, 24, 21), ('cypress', 190, 30, 17), ('birch', 110, 32, 20), ('lava', 170, 22, 19), ('slag', 90, 26, 22), ('bare', 70, 26, 24)):
        a, b = W[k]
        for m in range(a + 60, min(b, SPUR), step): F.glade(m, (-1, 1)[m // step % 2], lat, r)
    for a, b, sd in ((9040, 9160, 1), (12520, 12760, 1), (13940, 14100, 1), (16290, 16520, 1), (16620, 17560, 1), (18640, 19180, 1), (19300, 19760, -1), (20580, 20740, -1), (22040, 22200, 1), (22400, 22640, -1), (23270, 23370, -1)): F.fan(a, b, sd)
    for a, b, sd, deep in ((12500, 12760, 1, 190), (16560, 17200, 1, 260)):      # the two great views: the slope below them kept low
        for m in range(a, b, 24): [F.spot(m, sd * d, 0, 17, grid=15) for d in range(20, deep, 24)]
    for m in range(16480, 17240, 22): [F.spot(m, -d, 0, 14, grid=12) for d in (12, 26, 40)]      # (…and the slope behind him, where the camera draws back to)
    F.lots(S['lookouts']); S['viewLanes'] += F.out + [{'fromM': SPUR, 'toM': int(way.END), 'widthM': 46}]
    S['petals'] = H['petals']((STREET - 200, 2100, .85), (2100, 2700, .4))
