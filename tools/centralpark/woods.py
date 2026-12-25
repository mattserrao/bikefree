"""Which trees grow where, along the drive and in the park round it. South of the Reservoir the park keeps its mixed colours; each part of the north has its own."""
from . import sights

# (from, to, what grows, how often a wild tree of the open ground stays)
CHAPTERS = [(3270, 3930, 'water', .5), (3930, 4960, 'meadow', .45), (4960, 5540, 'meer', 1), (5540, 6310, 'wood', 1), (6310, 6560, 'hill', 1), (6560, 6790, 'pool', 1), (6790, 7440, 'red', .6), (7440, 8110, 'water', .5), (8110, 8385, 'pines', 1)]
KINDS = {'water': [('cherry0', 7), ('cherry1', 6), ('elm0', 2), ('linden0', 2)], 'meadow': [('sugar0', 6), ('linden0', 5), ('linden1', 4), ('scarlet0', 3)], 'meer': [('willow0', 5), ('bald0', 5), ('bald1', 3), ('linden0', 2), ('tupelo0', 2)],
         'wood': [('northoak0', 9), ('northoak1', 8), ('hickory0', 5), ('hickory1', 4), ('beech0', 6), ('beech1', 5)], 'hill': [('linden0', 6), ('linden1', 6), ('hickory0', 3), ('sugar1', 2)], 'red': [('scarlet0', 8), ('sugar1', 5), ('redoak0', 2)], 'pines': [('parkpine0', 9), ('parkpine1', 6), ('scarlet0', 2)], 'pool': [('willow0', 7), ('willow1', 5), ('bald0', 3), ('tupelo0', 4)]}


def chapter(m): return next(((k, s) for a, b, k, s in CHAPTERS if a <= m < b), (None, 1))


def loose(a, b, lo, hi, every, sp, sd=None, gap=.08, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **({'sides': sd} if sd else {}), **o}
def row(a, b, l, sd, sp, e, **o): return {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, 'sides': sd, **o}


def cut(rows):
    """The rows without what would stand in an opened view."""
    out = []
    for q in rows:
        for sd in ([q['sides']] if 'sides' in q else ['left', 'right']):
            bits = [(q['fromM'], q['toM'])]
            for s, a, b in sights.OPEN:
                if s == sd: bits = [v for x, y in bits for v in ((x, min(y, a)), (max(x, b), y)) if v[1] - v[0] > 4]
            out += [{**q, 'sides': sd, 'fromM': x, 'toM': y} for x, y in bits]
    return out


def apply(S, api):
    END = api['END']; A = ('elm0', 'sugar0', 'elm1', 'pinoak0'); B = ('elm1', 'scarlet0', 'plane1', 'elm0')
    T = [row(330, 560, 11.5, 'right', A, 27, scale=.9), row(560, 900, 11.5, 'right', A, 16, scale=.9), row(340, 560, 12.8, 'left', B, 27, scale=.9), row(560, 1180, 12.8, 'left', B, 16, scale=.9), row(1150, 2050, 11.5, 'right', ('plane0', 'elm0', 'sugar0', 'elm1', 'redoak0'), 14, scale=.92), row(1230, 1910, 12.8, 'left', ('elm0', 'elm1', 'scarlet1', 'elm0'), 14, scale=.95),
         row(2215, 3300, 12, 'right', ('elm0', 'pinoak0', 'sugar0', 'plane0', 'scarlet0', 'elm1'), 18, scale=.9), row(2184, 3300, 13.4, 'left', ('redoak0', 'elm1', 'sugar1', 'late0', 'plane1'), 19, scale=.9),
         # the Reservoir, both times: low cherries, far apart, on the water's side; elms along the city's
         row(3300, 3930, 12, 'right', ('elm0', 'linden0', 'elm1'), 21, scale=.9), row(7440, 8110, 12, 'right', ('elm0', 'pinoak0', 'linden0'), 21, scale=.9),
         # the open meadows: a tree here and there, wide apart
         row(3945, 4940, 13, 'right', ('linden0', 'sugar0', 'linden1'), 34, scale=.95), row(3960, 4940, 14.5, 'left', ('sugar0', 'linden0', 'scarlet0'), 62), row(6800, 7430, 13, 'right', ('scarlet0', 'sugar1', 'scarlet0'), 21, scale=1.05), row(6800, 7430, 14.5, 'left', ('scarlet0', 'scarlet0', 'sugar1'), 30, scale=1.05),
         # down to the Meer: willows and bald cypress by the water, lindens above the road
         row(4960, 5275, 12.5, 'right', ('linden0', 'bald0', 'linden1'), 19), row(4960, 5540, 13, 'left', ('linden0', 'tupelo0', 'linden1', 'sugar0'), 19),
         # the North Woods: close and tall on both sides, two trees deep
         row(5545, 5592, 10.6, 'left', ('northoak0', 'beech0', 'northoak1'), 12), row(5706, 6305, 10.6, 'left', ('northoak0', 'beech0', 'northoak1', 'hickory0'), 12), row(5545, 6305, 10.6, 'right', ('northoak1', 'hickory1', 'northoak0', 'beech1'), 12), loose(5550, 6300, 16, 27, 10, ('northoak0', 'beech0', 'hickory0', 'northoak1', 'beech1')),
         # the Great Hill in pale gold; willows round the Pool
         row(6310, 6560, 12, 'right', ('linden0', 'linden1', 'hickory0'), 17), row(6310, 6790, 13, 'left', ('linden1', 'tupelo0', 'linden0'), 18), row(6765, 6800, 13, 'right', ('willow0',), 18),
         row(8115, 8385, 12, 'right', ('parkpine0', 'parkpine1', 'parkpine0', 'scarlet0'), 17), row(8115, 8385, 13.4, 'left', ('parkpine1', 'parkpine0'), 16), loose(8120, 8380, 20, 46, 9, ('parkpine0', 'parkpine1', 'parkpine0')), row(8385, END - 350, 12, 'right', ('elm0', 'pinoak0', 'sugar0', 'plane0', 'scarlet0', 'elm1'), 18, scale=.9), row(8385, END - 350, 13.4, 'left', ('redoak0', 'elm1', 'sugar1', 'late0', 'plane1'), 19, scale=.9),
         row(10, 330, 19, 'left', ('elm0', 'elm1'), 36, scale=.85), row(END - 340, END - 10, 17, 'left', ('elm0', 'sugar0', 'elm1', 'plane0'), 30, scale=.85), row(END - 340, END - 10, 17, 'right', ('elm0', 'sugar0', 'elm1', 'plane0'), 30, scale=.85)]
    S['treeRows'] = cut(T) + [row(3345, 3880, 14, 'left', ('cherry0', 'cherry1'), 88, scale=.9), row(7525, 8060, 14, 'left', ('cherry1', 'cherry0'), 92, scale=.9)]
    from . import hills      # (the groups of trees on the low hills of km 4–5)
    S['treeRows'] += hills.groups(api['W'])
    # the Mall's great elms, in their four rows beyond the lawn
    S['treeRows'].append({'ring': [[40.770150, -73.973180], [40.772420, -73.971700], [40.772290, -73.971310], [40.770020, -73.972790]], 'species': ['elm0', 'elm1'], 'spacingM': 10.5, 'scale': 1.05})
    # a few trees each on slopes that lay bare
    S['treeRows'] += [loose(4870, 4960, 22, 44, 17, ('linden0', 'sugar0', 'hickory0'), 'right'), loose(9395, 9500, 24, 60, 17, ('elm0', 'sugar0', 'redoak0'), 'left')]
    S['treeRows'].append({'ring': S.pop('_isle'), 'species': ['willow0', 'scarlet0', 'sugar1'], 'spacingM': 9, 'scale': .8})      # (the wooded point Bow Bridge leads to)
    S['treeTileM'] = 1024; S['parkGrounds'].update(tileM=768, path='#7f7b73', bridle='#74604a')      # (large pieces: half the draws)
    S['suite']['trees'].update(willow0='willow', willow1='willow', bald0='predoak', bald1='predoak', northoak0='predoak', northoak1='predoak', hickory0='pelm', hickory1='pelm', beech0='psugar', beech1='psugar', cherry0='pscarlet', cherry1='pscarlet', linden0='pginkgo', linden1='pginkgo', parkpine0='whitepine', parkpine1='whitepine')
    # the finish looks at Midtown: no crown between the last straight and the towers
    W = api['W']; S['viewLanes'] += api['lanes'](40.7660, -73.9795, (9560, 9620, 9680, 9730, 30, 90, 150, 210), 15, upto=.55)      # (what the version for phones grows; the engine's own: js/engine/park-trees.js)
