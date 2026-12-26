"""The snow: rags from km 17.3, closed from Franzenshöhe, cut walls on the hill's side from km 18.5, over a rider's head on the last bends; the falling side stays open, for the view (js/world/toolbox/roadside/snow-walls.js)."""
import math
from . import way

# metre: (hill side, falling side) in metres
HIGH = [(17240, 0, 0), (17300, .5, 0), (17380, .3, 0), (17470, .8, 0), (17560, .4, 0), (17660, .9, 0), (17760, .6, 0), (17820, 0, 0), (17990, 0, 0), (18040, .9, 0), (18200, 1.1, 0), (18330, .9, 0), (18480, 1.5, 0), (18700, 1.9, 0), (18950, 2.2, 0), (19250, 2.0, 0), (19560, 2.6, 0), (19800, 2.9, 0), (20150, 2.5, 0), (20450, 3.1, 0), (20800, 3.6, 0), (21150, 3.3, 0), (21450, 4.2, 0), (21750, 4.6, 0),
        (22050, 4.0, 0), (22300, 4.8, 1.2), (22520, 5.4, 1.4), (22700, 5.0, 0), (22900, 5.6, 0), (23050, 6.0, 0), (23250, 6.4, 1.6), (23420, 6.2, 0), (23600, 5.4, 0), (23720, 4.2, 0), (23850, 3.2, .6), (23990, 2.4, 0), (24040, 0, 0), (24230, 0, 0)]
CROWD = [(17590, 17800, 8.6), (23440, 24070, 8.4)]      # (from, to, metres from the road's middle): behind the crowds the snow stands further back
from .bends import BAYS
NICHES = [(m, sd, h, o) for m, sd, h, o in BAYS]     # (metre, side, half as long, how far back)
FROM, STEP = 17240, 10


def lerp(m, k):
    for a, b in zip(HIGH, HIGH[1:]):
        if a[0] <= m <= b[0]: u = (m - a[0]) / (b[0] - a[0]); return a[k] * (1 - u) + b[k] * u
    return 0


def foot(m, side):
    d = 4.42
    for a, b, l in CROWD: k = max(0, min(1, (m - a + 40) / 40, (b + 40 - m) / 40)); d = max(d, 4.42 + (l - 4.42) * k)
    for q, sd, half, l in NICHES:
        if sd == side: k = max(0, min(1, (half + 12 - abs(m - q)) / 12)); d = max(d, 4.42 + (l - 4.42) * k * k * (3 - 2 * k))
    return d


def tall(m, right):
    if 23470 < m < 23575 or any(abs(m - q) < 17 and (sd == 'left') == right for q, sd, *_ in BAYS): return 0      # (none on the inside of a bend's tip)      # the height there, by the side the hill is on
    s = sum(way.side_up(m + q) for q in (-8, 0, 8)) / 3; w = max(0, min(1, .5 + s / 5)); up, dn = lerp(m, 1), lerp(m, 2); h = dn + (up - dn) * (w if right else 1 - w); l = foot(m, 'right' if right else 'left'); fall = min(way.beside(m + q, (l + o) * (1 if right else -1)) for q in (-8, 0, 8) for o in (2, 5, 8))
    return h * max(0, min(1, (fall + 3.2) / 2.2))      # (none where the land falls away behind it: its back would hang over the leg below)


def apply(S, api):
    ms = range(FROM, HIGH[-1][0] + 1, STEP); dm = lambda f: [round(10 * f(m)) for m in ms]
    S['mountainRoad']['snowWalls'] = {'fromM': FROM, 'stepM': STEP, 'left': dm(lambda m: tall(m, False)), 'right': dm(lambda m: tall(m, True)), 'latL': dm(lambda m: foot(m, 'left')), 'latR': dm(lambda m: foot(m, 'right')), 'backM': 12, 'crisp': 1, 'ragsToM': 18040, 'seed': 9}
    S['place'] = [p for p in S['place'] if not p['asset'].startswith('ic_neve')]; S['mountainRoad'].pop('snowbanks', None); S['snowLineM'] = 2150
    S['snowPatches'] = []; S['verge']['poles'] = [{'fromM': 16400, 'toM': 17250, 'spacingM': 45}]; S['verge']['debris'] = []
