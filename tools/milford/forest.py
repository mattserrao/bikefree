"""The rainforest in acts: flax flats, tall beech and rimu over tree ferns, wet woods at The Chasm, hill beech thinning out under the walls, then boulders.
The planter's names stay the pack's, which the Classic world draws; the engine grows its own trees for them (js/engine/routes.js, trees; js/engine/rain-trees.js)."""
BEECH, RIMU, FERN, POLE, UNDER, HILL = ('tawhai0',), ('rimu0',), ('ponga0', 'ponga1'), ('poplar0',), ('poplar1',), ('tawhairiki0',)
TREES_END = 13500      # beyond it the valley is boulders


def loose(a, b, lo, hi, every, sp, gap=.1, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def split(r, holes):
    """The row in pieces, nothing planted in the holes [(from, to)]."""
    out = [r]
    for a, b in holes: out = [{**q, 'fromM': f, 'toM': t} for q in out for f, t in (((q['fromM'], min(q['toM'], a)), (max(q['fromM'], b), q['toM'])) if q['fromM'] < b and q['toM'] > a else ((q['fromM'], q['toM']),)) if t - f > 12]
    return out


def apply(S, api):
    V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 45, 'mix': {'tawhai': .52, 'rimu': .16, 'ponga': .32}}, {'maxM': 300, 'mix': {'tawhai': .56, 'rimu': .16, 'ponga': .28}}, {'maxM': 430, 'mix': {'tawhai': .62, 'tawhairiki': .20, 'ponga': .18}}, {'mix': {'tawhairiki': 1}}]
    Z['town'] = {'tawhai': .5, 'ponga': .4, 'tikouka': .1}; Z['crowns'] = {**Z['crowns'], 'tawhai': [4.6, 7.5], 'rimu': [3.4, 7], 'ponga': [2.8, 3.4], 'poplar': [2.2, 1.2], 'tawhairiki': [3.0, 3]}; Z['sinkM'] = .4
    S['treeTileM'] = 900
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': v} for a, b, v in ((0, 720, 30), (1812, 1852, 22), (1960, 2120, 26), (3480, 3680, 26), (5545, 5628, 24), (6090, 6330, 34), (6985, 7060, 26), (7800, 8080, 26), (8760, 8940, 20), (9440, 9546, 26), (10156, 10230, 22), (11690, 11860, 46), (12850, 13500, 16), (13500, 16720, 30))]
    V['windows'].update(at=[3570, 8850, 11050, 12400, 13100], everyM=1500, lengthM=200, atLengthM=240)
    S['treeRows'] = [
        *[loose(a, b, 8.0, 24, 21, BEECH, .15) for a, b in ((760, 1950), (2130, 3420))], *[loose(a, b, 7.6, 14, 17, FERN, .2) for a, b in ((760, 1950), (2130, 3420))], *[loose(a, b, 7.4, 13, 21, UNDER, .2) for a, b in ((760, 1950), (2130, 3420))], loose(1300, 1940, 9, 22, 46, RIMU, .2), loose(2140, 3420, 9, 22, 46, RIMU, .2),
        # tall beech, close and dim
        loose(3700, 5000, 8.0, 18, 22, BEECH, .1), loose(3700, 5000, 7.4, 13, 32, FERN, .2), loose(3700, 5000, 8.2, 15, 34, UNDER, .15), loose(3800, 5000, 7.8, 14, 60, POLE, .2),
        # a gully of tree ferns, frond to frond over the verge
        loose(5000, 5760, 7.3, 9.6, 6.5, FERN, .05), loose(5000, 5760, 9.6, 14, 9, FERN, .1), loose(5000, 5760, 12, 22, 30, BEECH, .15),
        # the river's bend: open on the right
        loose(5760, 6080, 8.0, 20, 18, BEECH, .15), loose(5760, 6080, 7.4, 13, 17, FERN, .15), loose(6080, 6340, 7.6, 14, 24, FERN, .2, sides='left'), loose(6080, 6340, 9, 20, 22, BEECH, .15, sides='left'),
        # the giants
        loose(6340, 7560, 8.8, 20, 21, BEECH, .1, scale=1.3), loose(6340, 7560, 8.6, 18, 34, RIMU, .1, scale=1.2), loose(6340, 7560, 7.4, 12, 34, FERN, .2), loose(6340, 7560, 8.2, 15, 44, UNDER, .2),
        # beside the Cleddau: the water shows between the trunks
        loose(7560, 8380, 8.0, 19, 17, BEECH, .15, sides='left'), loose(7560, 8380, 7.4, 13, 13, FERN, .15, sides='left'), loose(7560, 8380, 7.6, 11, 34, BEECH, .2, sides='right'), loose(7560, 8380, 7.4, 10, 40, FERN, .2, sides='right'),
        loose(8960, 11000, 7.8, 19, 17, BEECH, .15), loose(8960, 11000, 7.4, 12, 11, FERN, .12), loose(9000, 11000, 7.6, 14, 24, UNDER, .15),
        loose(11060, 12850, 7.8, 20, 17, HILL, .15), loose(11060, 12700, 8.4, 22, 40, BEECH, .2), loose(11060, 12300, 7.4, 13, 26, FERN, .2), loose(12850, TREES_END, 8.5, 26, 30, HILL, .3, scale=.8),
    ]
    # single giants at the verge, twice the size of the rest: a gate at km 1.4, 2.4, 10.6 and 12.3
    S['treeRows'] += [loose(m, m + 26, 7.8, 9.4, 13, sp, 0, scale=1.75) for m, sp in ((1395, RIMU), (2430, BEECH), (4350, BEECH), (10590, RIMU), (12290, BEECH))]
    # open before the falls beside the road
    S['treeRows'] = [q for r in S['treeRows'] for q in split(r, ((1806, 1858), (5540, 5634), (6965, 7064), (9434, 9552), (10150, 10232), (11690, 11860)))]
    # the Classic world (phones): the two names it knows as gold poplars are green there
    S['suite']['trees'] = {**S['suite']['trees'], 'poplar0': 'tawhairiki', 'poplar1': 'tawhairiki', 'ponga0': 'treefern'}
