"""[cairo, 25 Dec 2026] Km 4.9-8.9, the green land: canals with papyrus and water wheels, sugar cane, date palms in groves, two mud-brick villages with their pigeon towers, and the edge where it all stops."""
import math
import numpy as np
from shapely.geometry import LineString, Point
from . import layout as Y, plan as P
from .models import SIZE
from .place import G, R, ROAD, beside, foot, ground, pts, put, row
from .plan import at, find, height, off, way
MUDC = ['#ffffff']


def apply(S, api):
    m = api['m']; F = P.BR1; T = S.setdefault('treeRows', []); H = S.setdefault('herdSpots', []); Q = S.setdefault('roadsidePeople', [])
    def palms(a, b, lat, every, sides='both', to=None, gap=.1): T.append({'fromM': m(a), 'toM': m(b), 'everyM': every, 'lateralM': lat, 'species': ['dattier0', 'dattier1'], 'gap': gap, **({'sides': sides} if sides != 'both' else {}), **({'latToM': to} if to else {})})
    palms(P.QUAY + 20, P.BR0 - 40, 6.9, 15, 'right', gap=0); palms(P.QUAY + 28, P.BR0 - 60, 8.0, 15, 'left', gap=0)      # the river road's own avenue
    palms(F + 20, F + 300, 7.2, 17, gap=.05); palms(F + 330, F + 900, 21, 13, 'right', 60, .2); palms(F + 1040, F + 1800, 22, 14, 'left', 64, .2); palms(F + 960, F + 1500, 8.2, 24, 'right'); palms(Y.V1[1] + 10, Y.V2[0] - 10, 8.5, 8, 'both', 40, .12); palms(Y.V2[1] + 10, P.EDGE - 130, 9, 11, 'both', 34, .15); palms(Y.V1[0] - 40, Y.V1[1], 26, 12, 'both', 60, .2); palms(Y.V2[0], Y.V2[1], 26, 12, 'both', 60, .2)
    spot = lambda q, d, kind, n, spread=5, **o: H.append({'atM': m(q), 'side': 'right' if d > 0 else 'left', 'lat': abs(d), 'kind': kind, 'count': n, 'spreadM': spread, 'walk': .12, **o})
    people = lambda q, d, n, pose='mixed', along=8, **o: Q.append({'atM': m(q), 'side': 'right' if d > 0 else 'left', 'lat': [abs(d) - 1.4, abs(d) + 1.4], 'alongM': along, 'count': n, 'pose': pose, 'face': 'road', **o}); api['people'] = people; api['spot'] = spot
    # ---- the bridge's iron, the river wall's balusters
    a, b = P.BR0 - 8, P.BR1 + 4
    for q in np.arange(a, b - .1, 4.35): [beside('nl_rail', (q + min(b, q + 4.35)) / 2, sd * 5.19, 'road', y=.13) for sd in (-1, 1)]
    for q in np.arange(P.QUAY - 18, P.BR0 - 6.1, 4.0):
        p0, p1 = (off(k, Y.bank(k) - .25) for k in (q, min(P.BR0 - 6, q + 4))); u = p1 - p0; np.hypot(*u) > 3.2 and put('nl_bal', (p0 + p1) / 2, (-u[1], u[0]), y=float(height(q + 2)) + .12)
    # ---- the canals: reeds, lotus, egrets, wheels
    for a, b, l, w in Y.CANALS:
        sd = 1 if l > 0 else -1; wy = -1.12
        for i, q in enumerate(np.arange(a + 8, b - 8, 11)): beside('gr_papyrus', q, l - sd * (w / 2 + .4), 'road', y=wy, turn=R.uniform(-60, 60), scale=R.uniform(.8, 1.15)) if i % 3 else beside('gr_papyrus', q, l + sd * (w / 2 + .4), 'road', y=wy, scale=1.1); i % 4 == 1 and beside('nl_lotus', q + 5, l, 'road', y=wy, turn=R.uniform(0, 180)); i % 3 == 0 and [beside('gr_egret', q + R.uniform(-4, 4), l - sd * (w / 2 + R.uniform(.9, 1.5)), 'along', y=-.1, turn=R.uniform(-180, 180), scale=1.15) for _ in range(2)]
        beside('vl_saqiya', a + 90, l + sd * (w / 2 + 2.6), 'away', y=-.15); beside('vl_shaduf', (a + b) / 2, l - sd * (w / 2 + 2.6), 'away', y=-.15); beside('nl_moored', b - 60, l, 'along', y=wy - .1, scale=.55)
        spot(a + 76, l - sd * 9 if abs(l) > 17 else sd * 8.4, 'donkey', 1, 1); people(a + 100, l - sd * (w / 2 + 3.4), 2, 'talk', 4)
    # ---- cane in tall blocks right at the road, sheaves, carts, workers in the fields
    for a, b, d in ((F + 330, F + 620, -8.6), (F + 1040, F + 1330, 9.2), (F + 1560, F + 1800, 9.2), (F + 2110, F + 2240, -8.6)):
        for q in np.arange(a, b, 5.0): [beside('gr_cane0', q, d + (2.4 if d > 0 else -2.4) * j, 'road' if R.random() < .5 else 'away', y=-.2, scale=R.uniform(.92, 1.12)) for j in range(3)]
    for q, d in ((F + 700, -11), (F + 760, -15), (F + 820, -10), (F + 1420, 13), (F + 1470, 10), (F + 1900, -12), (F + 1960, 12), (F + 2300, -11), (F + 2380, -14), (F + 3350, 12), (F + 3420, -12)): beside('vl_sheaves', q, d, 'road', y='land')
    for q, d in ((F + 230, 6.8), (F + 960, -6.9), (F + 1500, 7.2), (F + 2060, -6.8), (F + 3310, 7.0)): beside('vl_cart', q, d, 'along', y='land'); spot(q + 5.6, d * 1.02, 'donkey', 1, .2)
    for q, d, n in ((F + 740, -17, 5), (F + 1440, 18, 5), (F + 1930, -17, 4), (F + 2330, -18, 5)): people(q, d, n, 'mixed', 22)
    for q, d, k, n in ((F + 640, -20, 'sheep', 12), (F + 1480, 26, 'goatBrown', 10), (F + 2000, 20, 'waterbuffalo', 5), (F + 3380, -22, 'goatBrown', 12)): spot(q, d, k, n, 9)
    for q, d, n in ((F + 960, 17, 5), (F + 1900, -19, 6), (F + 700, -22, 5), (F + 2680, 15, 6), (F + 2640, -17, 5), (F + 1400, 24, 6), (F + 3480, 18, 5), (F + 2020, 16, 4)):      # the harvest: stooks in rows
        [beside('vl_sheaves', q + 7 * (j % 3) + R.uniform(-1, 1), d + (6 if d > 0 else -6) * (j // 3) + R.uniform(-1, 1), 'road', y='land', turn=R.uniform(-60, 60), scale=R.uniform(.9, 1.25)) for j in range(n)]
    # ---- a lone farm and its pigeon towers between the villages, seen from far
    for q, d, k in ((F + 560, -34, 'vl_dove0'), (F + 1000, 30, 'vl_dove1'), (F + 1660, 34, 'vl_dove0'), (F + 2440, -30, 'vl_dove1'), (F + 3400, 30, 'vl_dove0'), (F + 1250, -52, 'vl_dove1')): p = off(q, d); put(k, p, at(q) - p, y=ground(p) - .1); G.add(Point(*p).buffer(8))
    for q, d in ((F + 590, -46), (F + 1020, 44), (F + 1690, 48), (F + 3370, 44)): p = off(q, d); put(f'vl_house{R.randrange(4)}', p, at(q) - p, y=ground(p) - .1)
    # ---- the villages: houses close to the road, doves, ovens, awnings, children
    for vi, (a, b) in enumerate((Y.V1, Y.V2)):
        for sd in (-1, 1):
            for j in range(3): p = off(a + (b - a) * (.2 + .3 * j) + 20 * sd, sd * 13); put(f'vl_dove{(j + vi) % 2}', p, at(find(*p)) - p, y=ground(p) - .1); G.add(Point(*(p + (p - at(find(*p))) * .25)).buffer(5.5))
            holes, ln = row(pts(a, b, sd * 7.6), -sd, [f'vl_house{k}' for k in range(4)], MUDC, SIZE, gap=.9, road=6.4, seed=70 + vi * 2 + sd)
            row(pts(a + 6, b - 6, sd * 21), -sd, [f'vl_house{k}' for k in range(4)], MUDC, SIZE, gap=3.0, road=15, seed=80 + vi * 2 + sd)
        for i, q in enumerate(np.arange(a + 12, b - 8, 14)): sd = 1 if i % 2 else -1; beside(['vl_oven', 'st_pots', 'st_tea', 'vl_sheaves', 'st_fruit', 'st_rugs', 'st_bread'][i % 7], q, sd * 6.0, 'road', y=-.05, scale=.85); i % 3 == 0 and beside('ds_torch', q + 7, -sd * 5.6, 'road', scale=.8)
        for i, q in enumerate(np.linspace(a + 60, b - 60, 4)): beside(f'ca_shade{i % 3}', q, .01, 'back', y=.0); beside('ca_strings', q + 24, .01, 'back', y=.2)
        for i, q in enumerate(np.arange(a + 30, b - 20, 37)): beside('ca_wallv', q, (6.9 if i % 2 else -6.9), 'road', y=-.1, scale=.9); beside('st_tree', q + 17, (6.6 if i % 2 else -6.6), 'road', y=-.1, scale=.9)
        people((a + b) / 2, 5.9, 9, 'cheer', 60, kids=.6); people((a + b) / 2 + 20, -5.9, 8, 'mixed', 70, kids=.4); spot(a + 60, 6.6, 'goatWhite', 3, 2)
