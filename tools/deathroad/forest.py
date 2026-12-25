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
                  {'mix': {'encenillo': .52, 'gualanday': .20, 'sarro': .12, 'roble': .16}, 'wet': {'sarro': .5, 'encenillo': .5}}]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((3200, 3520, 22), (6180, 6640, 26), (8800, 9100, 24), (9880, 10080, 22), (11270, 11430, 27), (13090, 13190, 20), (15080, 15200, 24), (16360, 16460, 26), (17660, 18440, 26), (18560, 18740, 27), (18950, 19030, 20), (19420, 19680, 24), (22700, 22860, 22), (24180, 24260, 20), (24520, 24760, 26), (25900, 26350, 26))]      # (where the ride looks out)
