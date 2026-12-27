"""Five woods in the valley, one kind of tree each, and open places between them; beech in the cloud; above it grass, a few thorns and stone."""
from . import plan as P, way as W

# open places: from, to, how wide (m to each side)
GLADES = [(470, 760, 90), (1080, 1300, 60), (1700, 2010, 90), (2700, 2900, 70), (3190, 3700, 130), (4180, 4330, 60), (4640, 5060, 110), (5330, 6420, 190), (6900, 7010, 34)]


def apply(S, api):
    V = S['vegetation']; Z = V['zones']
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 170, 'share': .96, 'mix': m} for a, b, m in ((470, 1720, {'ash': 1.}), (1720, 3180, {'castagno': 1.}), (3180, 3720, {'tilleul': 1.}), (3720, 4640, {'roverella': 1.}), (4640, 5520, {'fieldmaple': 1.}), (6300, 8700, {'beech': 1.}))]
    Z['bands'] = [{'maxM': 700, 'mix': {'castagno': .5, 'roverella': .3, 'ash': .2}, 'wet': {'ash': .6, 'saule': .4}}, {'mix': {'beech': 1.}}]; Z['conifer'] = {'beech': 1.}; Z['alpine'] = {'beech': 1.}; Z['broadleaf'] = {'castagno': .5, 'beech': .5}
    V.update(forestDensity=.6, vergeDensity=.7, bareAboveM=1010, bareKeep=0, canopyM=15, windows={'everyM': 1e5, 'lengthM': 100, 'reachM': 100, 'at': [], 'keep': 0, 'atLengthM': 100, 'downhill': False, 'downhillM': 0})
    row = lambda a, b, l, sp, e, sd='both', to=None, k=1., **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .15, 'scale': k, **({} if sd == 'both' else {'sides': sd}), **({'latToM': to} if to else {}), **o}
    S['treeRows'] = [row(780, 1070, 9.5, ('ash0',), 15, to=20), row(1310, 1690, 9.5, ('ash0',), 14, to=20), row(2030, 2680, 10, ('castano0', 'castano1'), 17, to=24), row(2920, 3170, 10, ('castano0', 'castano1'), 16, to=24),
                     row(3215, 3700, 14, ('tilleul0', 'oak0'), 10, 'left', 15), row(3215, 3700, 21, ('oak0', 'tilleul0'), 10, 'left', 22), row(3215, 3700, 15, ('tilleul0', 'oak0'), 10, 'right', 14), row(3215, 3700, 23, ('tilleul0', 'oak0'), 10, 'right', 24),
                     row(3740, 4170, 10, ('carballo0',), 17, to=22), row(4340, 4620, 10, ('carballo0',), 17, to=22), row(4660, 4980, 10, ('fieldmaple0',), 24, 'left', 16), row(5070, 5320, 9, ('fieldmaple0',), 10, to=24),
                     row(6430, 6880, 8.6, ('haya0',), 12, to=20), row(7030, 8300, 8.6, ('haya0', 'haya0', 'haya1'), 12, to=22), row(8300, 8560, 9, ('haya1',), 13, to=18),
                     row(8900, 9500, 12, ('walnut0',), 46, to=26, k=.9), row(9780, 10240, 12, ('walnut0',), 44, to=24, k=.9)]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in GLADES] + [{'fromM': P.SUN - 20, 'toM': round(W.END), 'widthM': 420}]
    S['keepClear'] = True; S['treeTileM'] = 512
