"""The forest in storeys: bananas and giant bamboo below, broad crowns and tree ferns, then low bearded trees."""


def loose(a, b, lo, hi, every, sp, side='left', gap=.15, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, 'sides': side, **o}


def apply(S, api):
    V = S['vegetation']; Z = V['zones']; Z['steep'] = [1.7, 2.6]; Z['maxSlope'] = 2.2
    Z['bands'] = [{'maxM': 2060, 'mix': {'guamo': .30, 'yarumo': .24, 'platano': .14, 'guadua': .20, 'palma': .12}, 'wet': {'guadua': .6, 'platano': .4}},
                  {'maxM': 2160, 'mix': {'guamo': .30, 'yarumo': .26, 'sarro': .26, 'roble': .18}, 'wet': {'sarro': .6, 'yarumo': .4}},
                  {'maxM': 2290, 'mix': {'roble': .34, 'encenillo': .26, 'sarro': .40}, 'wet': {'sarro': .7, 'encenillo': .3}},
                  {'mix': {'encenillo': .70, 'roble': .14, 'sarro': .16}, 'wet': {'encenillo': .7, 'sarro': .3}}]
    from . import fall, land, way
    clear = [(s, max(11, l + 2)) for s, y, w, l, r, b in fall.LINE]; n = int(clear[-1][0] - clear[0][0]) // 11; import numpy as np
    pts = [(clear[0][0] + 11 * k) for k in range(n + 1)]; at = lambda s, u=0: land.latlon(fall.HEAD[0] + fall.FE * s + fall.FN * u, fall.HEAD[1] + fall.FN * s - fall.FE * u)
    S['viewLanes'] = S.get('viewLanes', []) + [{'lat': at(s)[0], 'lon': at(s)[1], 'widthM': round(2 * float(np.interp(s, *zip(*clear))))} for s in pts]
    # nothing grows wild on the citadel's lawns
    S['viewLanes'] += [{'lat': a, 'lon': b, 'widthM': 50} for e in range(-170, 200, 34) for n_ in range(-310, 440, 34) if land.built(e, n_) > .2 for a, b in [land.latlon(e, n_)]]
