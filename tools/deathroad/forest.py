"""One forest in four storeys: bananas, palms and broad crowns below; bamboo and pale yarumos in the gorge; mossy oaks and tree ferns in the cloud; low bearded trees and purple sietecueros above it.
The planter's names stay the pack's, which the phones' world draws; the engine grows its own trees for them (js/engine/routes.js, "deathroad" trees)."""


def loose(a, b, lo, hi, every, sp, side='left', gap=.15, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, 'sides': side, **o}


def apply(S, api):
    V = S['vegetation']; Z = V['zones']; Z['steep'] = [1.7, 2.6]; Z['maxSlope'] = 2.2
    V['windows'] = {'everyM': 300, 'lengthM': 290, 'reachM': 30, 'downhill': True, 'downhillM': 30, 'keep': .04}      # (nothing stands between the saddle and the drop; below that the forest is whole)
    Z['bands'] = [{'maxM': 1430, 'mix': {'platano': .30, 'guamo': .30, 'palma': .16, 'yarumo': .14, 'saman': .10}, 'wet': {'platano': .5, 'guadua': .3, 'palma': .2}},
                  {'maxM': 1660, 'mix': {'guamo': .38, 'yarumo': .26, 'palma': .14, 'platano': .12, 'guadua': .10}, 'wet': {'guadua': .45, 'platano': .3, 'yarumo': .25}},
                  {'maxM': 1960, 'mix': {'guadua': .36, 'yarumo': .24, 'guamo': .26, 'sarro': .14}, 'wet': {'guadua': .5, 'sarro': .5}},
                  {'maxM': 2660, 'mix': {'roble': .36, 'encenillo': .30, 'sarro': .24, 'yarumo': .10}, 'wet': {'sarro': .6, 'encenillo': .4}},
                  {'mix': {'encenillo': .66, 'sarro': .14, 'roble': .20}, 'wet': {'sarro': .5, 'encenillo': .5}}]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((4052, 4118, 10), (21270, 21440, 26), (7915, 7995, 20), (16795, 16855, 20), (21845, 21905, 20), (3200, 3520, 22), (6180, 6640, 26), (8800, 9100, 24), (9880, 10080, 22), (11270, 11430, 27), (13090, 13190, 20), (15080, 15200, 24), (16360, 16460, 26), (17660, 18440, 26), (18560, 18740, 27), (18950, 19030, 20), (19420, 19680, 24), (22700, 22860, 22), (24180, 24260, 20), (24520, 24760, 26), (25900, 26350, 26))]      # (where the ride looks out)
    # bananas on the outer side where the land lets them stand; in the cloud a stretch where the wood closes over the road
    S['treeRows'] = (S.get('treeRows') or []) + [loose(a, b, 6.2, 12, 9, ('platano0', 'platano1'), 'right', .25) for a, b in ((2450, 3050), (4330, 4640), (5080, 5760))] + [loose(20022, 20400, 6.4, 11, 9, ('sarro0', 'sarro1'), 'right', .15), loose(20022, 20400, 7.5, 16, 17, ('encenillo1', 'roble0', 'roble1'), 'right', .1), loose(19880, 19946, 8.5, 14, 12, ('roble0', 'sarro1'), 'right', .1)]
    # three more places where the mountain leaves room on the outer side, each its own wood: a banana garden, tall palms, a tunnel of bamboo
    S['treeRows'] += [loose(5390, 5720, 9.5, 24, 4.5, ('platano0', 'platano1'), 'right', .1), loose(5390, 5720, 13, 26, 5, ('platano1', 'platano0'), 'right', .1), loose(8250, 8460, 6.6, 11, 11, ('palma0', 'palma1'), 'right', .1), loose(8250, 8460, 11, 24, 7, ('palma1', 'palma0', 'platano0'), 'right', .1)]
    S['treeRows'] += [loose(11606, 11754, 5.6, 7.4, 4.2, ('guadua0', 'guadua1'), 'right', .06), loose(11606, 11754, 8, 13, 4.5, ('guadua1', 'guadua0'), 'right', .1), loose(11606, 11754, 6.0, 7.2, 6.5, ('guadua0', 'guadua1'), 'left', .1)]
    # the pass beyond the finish: nothing in front of the valley
    import math; from . import way
    la, lo = way.at(way.END - 10, 0); S['viewLanes'] += [{'lat': la + math.cos(math.radians(258)) * d / way.K, 'lon': lo + math.sin(math.radians(258)) * d / way.KX, 'widthM': w} for d, w in ((34, 24), (75, 42), (130, 62), (210, 95), (330, 140))]
    S['viewLanes'] += [{'lat': way.at(m, r)[0], 'lon': way.at(m, r)[1], 'widthM': w} for m, r, w in ((4090, 6, 9), (4100, 10, 9), (4110, 13, 9))]      # (the lorry seen from the saddle)
    S['treeRows'] += [loose(20766, 20866, 5.4, 7.2, 4.6, ('sarro0', 'sarro1'), 'right', .06), loose(20766, 20866, 8, 15, 5, ('sarro1', 'sarro0'), 'right', .1), loose(22576, 22654, 6.4, 13, 8, ('encenillo1', 'sarro0'), 'right', .1)]      # (a hall of tree ferns; mossy trees before the river)
