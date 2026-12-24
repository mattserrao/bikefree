"""The rainforest in acts: flax flats, tall beech and rimu over tree ferns, wet woods at The Chasm, hill beech thinning out under the walls, then boulders.
The planter's names stay the pack's, which the Classic world draws; the engine grows its own trees for them (js/engine/routes.js, trees; js/engine/rain-trees.js)."""
BEECH, RIMU, FERN, POLE, UNDER, HILL = ('tawhai0',), ('rimu0',), ('ponga0', 'ponga1'), ('poplar0',), ('poplar1',), ('tawhairiki0',)
TREES_END = 13500      # beyond it the valley is boulders


def loose(a, b, lo, hi, every, sp, gap=.1, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def apply(S, api):
    V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 45, 'mix': {'tawhai': .52, 'rimu': .16, 'ponga': .32}}, {'maxM': 300, 'mix': {'tawhai': .56, 'rimu': .16, 'ponga': .28}}, {'maxM': 430, 'mix': {'tawhai': .62, 'tawhairiki': .20, 'ponga': .18}}, {'mix': {'tawhairiki': 1}}]
    Z['town'] = {'tawhai': .5, 'ponga': .4, 'tikouka': .1}; Z['crowns'] = {**Z['crowns'], 'tawhai': [4.6, 7.5], 'rimu': [3.4, 7], 'ponga': [2.8, 3.4], 'poplar': [2.2, 1.2], 'tawhairiki': [3.0, 3]}; Z['sinkM'] = .4
    S['treeTileM'] = 900
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': v} for a, b, v in ((0, 720, 30), (3480, 3680, 26), (8760, 8940, 20), (12850, 13500, 16), (13500, 16720, 30))]
    V['windows'].update(at=[3570, 8850, 11050, 12400, 13100], everyM=1500, lengthM=200, atLengthM=240)
    S['treeRows'] = [
        loose(760, 3420, 8.0, 24, 21, BEECH, .15), loose(760, 3420, 7.6, 14, 17, FERN, .2), loose(760, 3420, 7.4, 13, 21, UNDER, .2), loose(1300, 3420, 9, 22, 46, RIMU, .2),
        loose(3700, 8380, 8.0, 20, 17, BEECH, .12), loose(3700, 8380, 7.4, 13, 13, FERN, .15), loose(3700, 8380, 8.2, 16, 25, UNDER, .15), loose(3700, 8380, 8.4, 20, 52, RIMU, .15), loose(5200, 7400, 7.6, 14, 24, POLE, .2),
        loose(8960, 11000, 7.8, 19, 17, BEECH, .15), loose(8960, 11000, 7.4, 12, 11, FERN, .12), loose(9000, 11000, 7.6, 14, 24, UNDER, .15),
        loose(11060, 12850, 7.8, 20, 17, HILL, .15), loose(11060, 12700, 8.4, 22, 40, BEECH, .2), loose(11060, 12300, 7.4, 13, 26, FERN, .2), loose(12850, TREES_END, 8.5, 26, 30, HILL, .3, scale=.8),
    ]
    # the Classic world (phones): the two names it knows as gold poplars are green there
    S['suite']['trees'] = {**S['suite']['trees'], 'poplar0': 'tawhairiki', 'poplar1': 'tawhairiki', 'ponga0': 'treefern'}
