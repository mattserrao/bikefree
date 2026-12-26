"""km 22-24: up through the old forest, black hemlocks first, then copper beeches and gold birches, out on to the open hilltop; the finish looks back down the meadow to the aqueduct and the canal."""
from . import AQ, WATER, way
from .layout import CREEK, LOCK, STORE
from .village import edge
from .water import kit
HEMLOCK, BEECH, GOLD, MAPLE = ('ahemlock0', 'ahemlock1'), ('awalnut0', 'awalnut1'), ('tulip0', 'tulip1'), ('amaple0', 'amaple1')


def apply(S, api):
    it = kit(S); END, row = api['END'], api['row']; W = way(); spot = lambda m, r, w: (lambda q: {'lat': q[0], 'lon': q[1], 'widthM': w})(W.at(m, r))
    edge(it, 'postfence', 22100, 22240, 'right', 8); [it('bench', m, 'left', 7) for m in (22130, 23160)]; edge(it, 'stonewall', 22820, 23020, 'left', 7.6)
    edge(it, 'boardfence', 23440, 23780, 'left', 8.0); edge(it, 'boardfence', 23440, 23780, 'right', 8.0); [it('goldbale', m, sd, l, rot=r, scale=1.25) for m, sd, l, r in ((23500, 'left', 15, 0), (23520, 'left', 25, 50), (23560, 'right', 14, 20), (23580, 'right', 23, 80), (23640, 'left', 16, 110), (23700, 'right', 15, 40), (23722, 'right', 26, 0))]
    S['treeRows'] += [row(22100, 22760, 8.6, 'both', HEMLOCK, 11, latToM=22), row(22760, 23380, 8.6, 'both', BEECH + GOLD, 11, latToM=22), row(23440, 23800, 36, 'right', MAPLE + GOLD, 34, latToM=80)]
    # what the rider is to see stays open
    V = S['viewLanes'] = [{'fromM': 1990, 'toM': 2440, 'widthM': 56}, {'fromM': 16800, 'toM': 17440, 'widthM': 60}, {'fromM': 20480, 'toM': 20860, 'widthM': 60}, {'fromM': 23420, 'toM': END, 'widthM': 30}]
    V += [spot(m, r, 60) for m in range(19560, 20560, 70) for r in (13, 40, 90)] + [spot(m, r, 60) for m in (20600, 20680, 20760) for r in (30, 70, 110, 150)] + [spot(m, -r, 60) for m in (17060, 17130, 17190) for r in (40, 80)] + [spot(LOCK, -14, 26), spot(2196, 14, 24), spot(3560, 20, 18), spot(3560, -30, 18), spot(CREEK, 12, 24), spot(CREEK, -14, 26), spot(STORE, 18, 30), spot(12690, -20, 24), spot(21730, -18, 22), spot(9840, 20, 22), spot(7970, 14, 26), spot(7996, 16, 26), spot(8620, 22, 26), spot(14895, -12, 20), spot(14920, -16, 22)]
    V += [spot(m, s * r, 17) for m in (8041, 12877) for s in (-1, 1) for r in range(14, 196, 13)] + [spot(20632, -40, 40), spot(20580, -20, 24), spot(13000, 18, 34), spot(13060, 18, 34), spot(18976, 14, 12), spot(6206, 10, 22)]
    e, a = W.xy(END - 4), W.xy(AQ); n = 16
    for k in range(1, n): t = k / n; w = 70 + 190 * t * (1 - .25 * t); la, lo = W.ll(e[0] + (a[0] - e[0]) * t, e[1] + (a[1] - e[1]) * t); V.append({'lat': la, 'lon': lo, 'widthM': round(w)})
    import math
    for b in range(90, 142, 13):
        for d in (60, 130, 220, 320, 430, 550): la, lo = W.ll(e[0] + math.sin(math.radians(b)) * d, e[1] + math.cos(math.radians(b)) * d); V.append({'lat': la, 'lon': lo, 'widthM': round(40 + d * .22)})
    S['scrub'].update(perHa=0, tufts=.6, edge={'bracken': 3, 'bush': 1}); S['finishView'].update(bearingDeg=145, side='right', liftM=-26, pushM=505, pitchDeg=-5.8, wideDeg=-32, clearM=300, holdS=8, swingS=9); S['noGantryM'] = [END - 60]
