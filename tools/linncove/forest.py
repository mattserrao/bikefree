"""The woods in October, chapter by chapter. The planter's names stay the packs' (sugar, elm, redoak …), which the Classic world draws in their fall colours; the engine grows
its own trees for them (js/engine/routes.js "linncove", trees):
elm tulip poplar and hickory, sugar maple, scarlet red maple, redoak oak, late green oak and beech, ahemlock hemlock and spruce, awalnut0 rhododendron, awalnut1 red heath, aredbud0 dogwood, aredbud1 apple, plane0 birch."""
MAPLE, RED, OAK, TULIP, BEECH, BIRCH, DARK = ('sugar0', 'sugar1'), ('scarlet0', 'scarlet1'), ('redoak0', 'redoak1'), ('elm0', 'elm1'), ('late1',), ('plane0',), ('ahemlock0', 'ahemlock1')
RHODO, HEATH, APPLE, DOGWOOD, RIDGE = ('awalnut0',), ('awalnut1',), ('aredbud1',), ('aredbud0',), ('pinoak0', 'tupelo0', 'ginkgo0', 'plane1', 'pinoak1')


def loose(a, b, lo, hi, every, sp, gap=.1, sides=None, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **({'sides': sides} if sides else {}), **o}
def lane(a, b, w): return {'fromM': a, 'toM': b, 'widthM': w}


def clear(rows, pads):      # no bushes on an overlook's paving, nor in front of its view
    out = []
    for r in rows:
        parts = [(r['fromM'], r['toM'])]
        if r.get('sides') != 'right' and r['lateralM'] < 12 and r.get('latToM', 0) <= 20:
            for a, b in pads: parts = [q for u, v in parts for q in ((u, min(v, a)), (max(u, b), v)) if q[1] - q[0] > 6]
        out += [{**r, 'fromM': u, 'toM': v} for u, v in parts]
    return out


def apply(S, api):
    END = api['END']; V = S['vegetation']; Z = V['zones']
    V['forestDensity'] = .62; S['treeTileM'] = 900
    V['windows'].update(everyM=5000, at=[600, 1500, 4600, 5300, 5700, 9950, 10450, 10800, 16650, 17450, 18800, 19500, 20700, 21300], atLengthM=420, keep=.03, downhillM=300)
    # pure stands: the woods change every two kilometres or so
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 260, 'share': s, 'mix': m} for a, b, s, m in (
        (0, 2200, .75, {'redoak': .5, 'sugar': .5}), (2200, 4200, .8, {'sugar': .8, 'scarlet': .2}), (6550, 7900, .85, {'late': 1}), (7900, 9500, .7, {'elm': .5, 'scarlet': .5}), (9500, 11250, .8, {'scarlet': .55, 'plane': .45}),
        (11250, 13000, .8, {'ahemlock': .8, 'scarlet': .2}), (13000, 15900, .85, {'elm': 1}), (15900, 16900, .7, {'redoak': .55, 'sugar': .45}), (16900, 17640, .7, {'scarlet': .5, 'elm': .5}), (17640, 18180, .8, {'ahemlock': .5, 'plane': .5}), (18180, 19300, .7, {'redoak': .55, 'sugar': .45}))]
    # room for what is to be seen
    S['viewLanes'] += [lane(0, 700, 70), lane(1150, 1700, 45), lane(4350, 6080, 95), lane(6570, 6950, 58), lane(8500, 8820, 78), lane(12372, 12428, 32), lane(2830, 3080, 28), lane(7640, 7750, 40), lane(1190, 1560, 40), lane(18180, 18280, 44), lane(9240, 9620, 72), lane(9880, 10420, 60), lane(10420, 11080, 48), lane(13440, 13760, 34), lane(16430, 16860, 45), lane(17250, 17600, 40), lane(18560, 19000, 46), lane(20420, 20960, 55), lane(21800, 22860, 20), lane(23290, END, 14)]
    # beside the road: trees the rider passes close by, never in a line
    S['treeRows'] = [
        loose(700, 1150, 9, 22, 20, OAK, .15), loose(1700, 2330, 8.5, 22, 17, OAK + MAPLE, .12),
        loose(2480, 2800, 8.6, 20, 17, MAPLE, .12), loose(3100, 4200, 8.6, 20, 17, MAPLE, .12), loose(2830, 3080, 30, 48, 17, MAPLE, .1), loose(2835, 3075, 6.3, 6.9, 41, RED, .15, scale=.42), loose(3100, 4200, 8, 11, 60, DOGWOOD, .2),
        loose(4250, 4400, 9, 20, 16, MAPLE, .1), loose(4420, 4900, 26, 60, 60, OAK, .2, 'left', scale=1.1), loose(4540, 5040, 13, 44, 34, MAPLE + OAK, .1, 'right'), loose(5060, 5195, 14, 26, 40, MAPLE + OAK, .1, 'right'), loose(1050, 1150, 9, 15, 9, RHODO, .1, 'left'), loose(1230, 1560, 40, 56, 34, OAK, .1, 'right'), loose(5700, 6050, 11, 24, 46, MAPLE + OAK, .2, 'right'),
        *[{'fromM': 5278, 'toM': 5660, 'lateralM': l, 'everyM': 9.5, 'species': list(APPLE), 'gap': .06, 'sides': 'right', 'scale': 1.0} for l in (15, 24, 33)],      # the orchard
        loose(6120, 6560, 9, 20, 20, MAPLE, .15), loose(6560, 6960, 8.0, 21, 13, RED + MAPLE, .1, 'right'), loose(6580, 6900, 62, 90, 26, MAPLE + OAK, .1, 'left'), loose(6980, 7630, 8.0, 21, 12, BEECH, .1), loose(7630, 7760, 8.0, 21, 12, BEECH, .1, 'right'), loose(7760, 7880, 8.0, 21, 12, BEECH, .1),                                            # a beech hall
        loose(8080, 8500, 8.4, 20, 16, TULIP + RED, .12), loose(8830, 9230, 8.4, 20, 16, TULIP + RED, .12), loose(9230, 9620, 8.4, 20, 15, BIRCH, .1, 'right'), loose(9240, 9600, 44, 60, 40, BIRCH, .1, 'left'), loose(9640, 9850, 8.4, 20, 16, BIRCH + RED, .12), loose(8500, 8820, 9, 20, 16, RED, .12, 'right'),
        loose(9880, 11080, 9, 20, 17, BIRCH + RED, .12, 'right'), loose(9860, 10090, 16, 62, 26, BIRCH + RED + OAK, .1, 'left'), loose(4300, 4520, 24, 70, 32, OAK, .1, 'left'), loose(10460, 11060, 9, 13, 120, BIRCH, .2, 'left', scale=.8),
        loose(11150, 13080, 8.4, 20, 13, DARK, .12), loose(11150, 13080, 8.5, 18, 48, RED, .15), loose(11150, 13080, 6.4, 11, 8.5, RHODO, .2),      # the rhododendron tunnel under the hemlocks
        loose(13250, 13440, 8.6, 21, 13, TULIP, .1), loose(13440, 13590, 8.6, 21, 13, TULIP, .1, 'left'), loose(13590, 13770, 8.6, 21, 13, TULIP, .1, 'left'), loose(13780, 15560, 8.6, 21, 13, TULIP, .1), loose(13780, 15560, 6.6, 11, 27, RHODO, .2), loose(13620, 15560, 7.6, 12, 58, DOGWOOD, .2),      # tulip poplars, tall and gold
        loose(15720, 16400, 8.6, 20, 15, OAK + MAPLE, .1), loose(16880, 17620, 8.6, 20, 15, RED + TULIP, .12, 'right'), loose(17640, 18150, 8.4, 20, 13, ('ahemlock1', 'plane0'), .12, 'right'), loose(18300, 18540, 8.6, 20, 15, OAK, .12, 'right'), loose(16900, 17220, 9, 20, 17, RED + TULIP, .12, 'left'), loose(17640, 18160, 8.6, 20, 13, ('ahemlock1', 'plane0'), .12, 'left'), loose(18200, 18520, 9, 20, 17, OAK + MAPLE, .12, 'left'), loose(19020, 19280, 9, 20, 17, OAK, .12),
        loose(16430, 16900, 8.2, 11.5, 24, RHODO, .25, 'right', scale=.85), loose(18560, 19000, 8.2, 11.5, 40, RHODO, .25, 'right', scale=.8),
        loose(19300, 19860, 6.2, 9, 14, HEATH, .3, scale=.7), loose(19860, 20650, 6.2, 12, 9, HEATH, .15), loose(20716, 21000, 6.2, 12, 9, HEATH, .15), loose(21780, 22840, 6.2, 12, 9, HEATH, .15), loose(21000, 21780, 11, 17, 12, HEATH, .2, 'left', scale=.8), loose(19880, 20650, 7.5, 17, 24, RIDGE, .2, 'right'), loose(19300, 19860, 20, 34, 24, RIDGE, .2, 'right'), loose(20716, 20960, 7.5, 17, 24, RIDGE, .2, 'right'), loose(21820, 22840, 7.5, 17, 24, RIDGE, .2, 'right'), loose(19880, 20400, 8, 18, 22, RIDGE, .2, 'left'), loose(19880, 20960, 8, 20, 62, ('ahemlock1',), .2, 'right', scale=.62), loose(21820, 22840, 8, 20, 62, ('ahemlock1',), .2, 'right', scale=.62),
        loose(22925, 23190, 26, 95, 6, RIDGE + HEATH, .1, 'left', scale=.8), loose(23190, END, 12, 75, 8, HEATH, .1, 'left'), loose(23330, END, 6.4, 11, 16, HEATH, .2), loose(23300, END, 16, 60, 32, RIDGE + HEATH, .1, 'right', scale=.9)]
    from . import CONE, BOATS, GREEN, PILOT, WILSON, BOULDER, CREEK, YONA
    S['treeRows'] = clear(S['treeRows'], [(m - w, m + w) for m, w in ((250, 36), (CONE, 30), (BOATS + 40, 24), (GREEN, 32), (PILOT, 25), (WILSON, 30), (BOULDER, 24), (CREEK[0] - 40, 20), (YONA, 27), (12400, 24))])
    S['petals'] = {'zones': [{'fromM': 700, 'toM': 4300, 'k': .3}, {'fromM': 6400, 'toM': 9700, 'k': .4}, {'fromM': 11100, 'toM': 13000, 'k': .15}, {'fromM': 13000, 'toM': 15700, 'k': .8}, {'fromM': 15700, 'toM': 19200, 'k': .4}, {'fromM': 22850, 'toM': 23330, 'k': .55}], 'colors': ['#d9a22b', '#c4662a', '#e2b440', '#a8372a'], 'count': 260}
