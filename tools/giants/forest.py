"""The wood, chapter by chapter, and every tree beside the road set by hand's rule: the planter makes the distance, grand-trees.js what one rides past. Planted names → the engine's trees: js/engine/routes.js "giants"."""
import math, random
from . import plan, way

OLD, TALL, YOUNG, TAN, MAPLE, LOW, BURNT, SPAR = 'avold', 'avtall', 'avyoung', 'avtanoak', 'avmaple', 'avmaplelow', 'avburnt', 'avspar'
RAD = {OLD: 2.5, TALL: 2.0, YOUNG: .5, TAN: .3, MAPLE: .5, LOW: .3, BURNT: 1.6, SPAR: 1.4}      # a bole's foot at size 1, m
# from, to, metres along between two trees of a side, nearest foot (m from the road's middle to the bark), furthest, {kind: share}, [smallest, largest], sides
ROWS = [
    (30, 2250, 13, 5.2, 24, {OLD: .62, TALL: .38}, (.85, 1.3), 'both'),
    (2250, 2860, 15, 5.4, 26, {OLD: .5, TALL: .25, TAN: .25}, (.85, 1.2), 'both'), (3140, 3950, 15, 5.4, 26, {OLD: .5, TALL: .25, MAPLE: .25}, (.85, 1.2), 'both'),
    (4640, 5230, 30, 7, 20, {MAPLE: .45, LOW: .55}, (.7, 1.1), 'left'), (5420, 5900, 17, 5.6, 26, {TALL: .5, MAPLE: .5}, (.8, 1.1), 'both'),
    (5372, 5640, 6, 15, 60, {MAPLE: .35, YOUNG: .4, LOW: .25}, (.7, 1.15), 'right'), (12560, 12900, 9, 14, 50, {YOUNG: .5, LOW: .5}, (.7, 1.1), 'right'), (12000, 12560, 6, 26, 95, {TALL: .4, YOUNG: .35, MAPLE: .25}, (.75, 1.15), 'right'), (15580, 15632, 9, 7, 18, {YOUNG: .5, LOW: .5}, (.6, .9), 'both'),
    (5900, 6460, 15, 5.2, 24, {OLD: .7, TALL: .3}, (.85, 1.2), 'both'), (6460, 7060, 15, 5.4, 24, {OLD: .7, TAN: .3}, (.9, 1.2), 'left'), (6460, 7060, 17, 20, 34, {OLD: .8, TALL: .2}, (.9, 1.2), 'right'), (7060, 7920, 14, 5.2, 24, {OLD: .55, TALL: .25, MAPLE: .2}, (.85, 1.2), 'both'),
    (7960, 9860, 15, 5.4, 30, {BURNT: .82, SPAR: .18}, (.8, 1.25), 'both'), (9900, 10850, 15, 5.4, 24, {TALL: .55, TAN: .25, MAPLE: .2}, (.8, 1.1), 'both'),
    (10850, 11370, 14, 5.6, 26, {OLD: .5, TALL: .3, MAPLE: .2}, (.85, 1.2), 'both'), (11865, 12000, 14, 5.4, 22, {OLD: .6, MAPLE: .4}, (.8, 1.1), 'both'), (12050, 14000, 24, 13, 34, {TALL: .5, MAPLE: .3, OLD: .2}, (.75, 1.1), 'right'), (14020, 14440, 14, 5.4, 24, {OLD: .6, TAN: .4}, (.85, 1.2), 'both'), (14600, 14960, 13, 5.4, 24, {OLD: .8, TALL: .2}, (1, 1.3), 'both'),
    (14960, 15580, 15, 9, 40, {OLD: 1}, (1.05, 1.4), 'both'), (15860, 16900, 15, 5.4, 26, {TALL: .4, MAPLE: .3, TAN: .3}, (.8, 1.15), 'left'), (15860, 16900, 34, 9, 24, {MAPLE: .6, TALL: .4}, (.7, 1), 'right'),
    (16900, 17900, 13, 5.2, 24, {OLD: .5, TALL: .2, TAN: .3}, (.85, 1.2), 'both'), (17900, 19870, 12, 5.2, 24, {OLD: .85, TALL: .15}, (.9, 1.3), 'both')]


def rows(taken, seed=11):
    """[[metre, right, kind, size], …]: loose, never two boles in one another, none within the space that `taken` ([metre, right, radius along, radius across]) asks for"""
    R = random.Random(seed); out = []
    for a, b, step, near, far, mix, (s0, s1), sides in ROWS:
        for sd in (('left', 'right') if sides == 'both' else (sides,)):
            g = -1 if sd == 'left' else 1; m = a + R.uniform(0, step)
            while m < b:
                k = R.choices(list(mix), list(mix.values()))[0]; s = R.uniform(s0, s1); off = near + RAD[k] * s * 1.6 + (far - near) * R.random() ** 1.7; q = g * off
                if all(((m - t[0]) / (t[2] + RAD[k] * s)) ** 2 + ((q - t[1]) / (t[3] + RAD[k] * s)) ** 2 > 1 for t in taken) and all(math.hypot(m - p[0], q - p[1]) > (RAD[k] * s + RAD[p[2]] * p[3]) * 1.7 + .8 for p in out[-14:]): out.append([round(m, 1), round(q, 1), k, round(s, 2)])
                m += step * R.uniform(.55, 1.45)
    return out


def apply(S, api):
    V = S['vegetation']; Z = V['zones']; S['treeTileM'] = 640
    V.update(forestDensity=.72, treeScale=[.8, 1.15], edge={'mownM': 22, 'shrubM': 26}, coverBoost=1.0, vergeDensity=.5); V.pop('windows', None)
    mix = {'giantredwood': .7, 'molid': .12, 'fag': .18}
    Z.update(bands=[{'mix': mix}], broadleaf=mix, conifer=mix, alpine=mix, town=mix, broadleafMaxM=9000)
    Z['crowns'] = {'giantredwood': [3.5, 22], 'molid': [3.4, 5], 'fag': [5, 4], 'paltin': [6, 5], 'scots': [2, 9]}
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': r, 'share': s, 'mix': m} for a, b, r, s, m in ((3950, 5900, 200, .75, {'paltin': .5, 'fag': .3, 'molid': .2}), (7900, 9880, 420, 1, {'scots': 1}), (9900, 10900, 200, .5, {'paltin': .5, 'fag': .5}), (12000, 14050, 160, .6, {'paltin': .5, 'molid': .5}), (15800, 16900, 160, .5, {'paltin': .6, 'fag': .4}))]
    lane = lambda a, b, w: {'fromM': a, 'toM': b, 'widthM': w}
    S['viewLanes'] = [lane(4330, 5385, 100), lane(11375, 11860, 46), lane(12060, 13980, 105), lane(15640, 15820, 80)] + [{'lat': way.at(m, r)[0], 'lon': way.at(m, r)[1], 'widthM': w} for m, r, w in ((4660, 75, 60), (4760, 90, 75), (4870, 95, 75), (4980, 90, 70), (5090, 85, 65), (5200, 70, 55), (4300, -60, 45), (4400, -80, 55), (15600, 90, 60), (15820, 100, 70), (3560, -52, 34), (3680, -56, 36), (7560, -48, 30))]
    la, lo = way.at(way.END, 0); lb, lc = way.at(way.END - 10, 0); S['viewLanes'] += [{'lat': la + (la - lb) * q, 'lon': lo + (lo - lc) * q, 'widthM': 20} for q in range(5, 25, 2)]      # (nothing stands in the road beyond the line)
    S['viewLanes'] += [{'lat': way.at(18333, -17)[0], 'lon': way.at(18333, -17)[1], 'widthM': 26}]
    taken0 = [[(plan.CANYON[0] + plan.CANYON[1]) / 2, 0, 112, 15]]; boles = [{**b, **({'lit': 1} if b['atM'] > 18600 else {})} for b in plan.BOLES]; boles += [dict(kind='stand', atM=round(way.END - .5, 1), right=r, r=k, seed=900 + p, lit=1, past=p) for p, r, k in ((26, -11.4, 4.4), (44, 10.8, 4.2), (70, -10.6, 4.4), (92, 11.4, 4.6))]; taken = [[b['atM'] + (b.get('longM', 0) / 2), b['right'], b.get('longM', 0) / 2 + b['r'] * 1.7 + 1.5, b['r'] * 1.7 + 1.5] for b in boles] + [list(q) for q in plan.ROOM] + taken0
    S['grandTrees'] = {'boles': boles, 'trees': rows(taken), 'phone': {OLD: 'giantredwood0', TALL: 'giantredwood1', YOUNG: 'molid0', TAN: 'fag0', MAPLE: 'paltin0', LOW: 'paltin1', BURNT: 'scots0', SPAR: None, 'avcrown': 'giantredwood0'}}
