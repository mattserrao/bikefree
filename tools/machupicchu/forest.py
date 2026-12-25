"""The forest in storeys: bananas and giant bamboo below, broad crowns and tree ferns, then low bearded trees."""


def valley(m):
    """+1 where the mountain falls away to the right of the road, -1 to the left: the lower leg lies there"""
    from . import way
    import numpy as np
    h = []
    for r in (45, -45): x, z = way.plan(m, r); d = np.hypot(way.X - x, way.Z - z) + 1e4 * (np.abs(way.M - m) < 130); h.append(way.Y[int(d.argmin())])
    return 1 if h[0] < h[1] else -1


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
    # the valley side stands open where the ride looks down or up at the walls
    from .bends import OPEN, VIEWS
    S['viewLanes'] += [{'lat': way.at(m, sg * r)[0], 'lon': way.at(m, sg * r)[1], 'widthM': w} for a, b in VIEWS + OPEN for sg in [valley((a + b) // 2)] for m in range(a - 10, b + 30, 14) for r, w in ((13, 16), (28, 22), (48, 28))]
    # two crowns that stood before a sight; and a wood on the valley side before the gate, where the cloud hung empty
    S['viewLanes'] += [{'lat': way.at(m, r)[0], 'lon': way.at(m, r)[1], 'widthM': 14} for a, b, rs in ((6715, 6760, (-10, -16, -24)), (7300, 7345, (10, 17, 25))) for m in range(a, b, 9) for r in rs]
    S['treeRows'] = S.get('treeRows', []) + [loose(8230, 8462, l, l + 5, 13, ('encenillo0', 'encenillo1', 'sarro0', 'roble1'), side='right', gap=.25) for l in (13, 21)]
