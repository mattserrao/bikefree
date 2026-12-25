"""[cairo, 25 Dec 2026] Old Cairo, km 0-2.7: houses wall to wall along the lanes, squares with coffee houses, stalls, lanterns and shades overhead, the gate, domes and minarets over the roofs, the Citadel at the end of the first lane; then the river road."""
import math
import numpy as np
from shapely.geometry import LineString, Point, box
from . import layout as Y, plan as P
from .models import SIZE
from .place import G, ITEMS, R, ROAD, beside, foot, ground, pts, put, row
from .plan import at, find, height, off, way
HOUSES = ['ca_h1', 'ca_h2', 'ca_h3', 'ca_h4', 'ca_h5', 'ca_h6', 'ca_h7', 'ca_h8', 'ca_h9']; SHOPS = ['ca_h1', 'ca_h3', 'ca_h5', 'ca_h6', 'ca_h7', 'ca_h2']
WALL = ['#e9d2ac', '#dcb98c', '#e6c49a', '#d8a878', '#efe0c4', '#cfa07a', '#e2b890', '#d9c3a0', '#e8caa8', '#c99874']
STALLS = ['st_spice', 'st_fruit', 'st_copper', 'st_lamps', 'st_bread', 'st_cloth']


def apply(S, api):
    # ---- the sights first; what they need stays free
    c = P.CITADEL; f = np.array((at(300) - np.array(c[:2]))); f = f / np.hypot(*f); put('ca_citadel', c[:2], f, y=c[4] - 1); G.add(foot(c[:2], f, 230, 120))
    g = P.GATE; put('ca_gate', at(g), -way(g), y=float(height(g)) + .05); [G.add(foot(off(g + 7, s * 11.2), (0, 1), 12, 12)) for s in (-1, 1)]; G.add(LineString([tuple(at(m)) for m in np.arange(g - 3, g + 17, 2)]).buffer(17.6, cap_style=2))
    for m, d, k in ((330, 17.4, 'ca_dome'), (1290, -16.4, 'ca_dome'), (2412, 16.4, 'ca_dome')): u = way(m); r = np.array((u[1], -u[0])) * np.sign(d); p = off(m, d); put(k, p, -r, y=float(height(m)) + .1); G.add(foot(p, -r, 26, 26))
    for m, d in ((652, -14.5), (1012, 8.6), (1552, 9.8)): beside('ca_sabil', m, d); G.add(Point(*off(m, d * 1.3)).buffer(4.6))
    # ---- the houses, both sides; a wall with vines wherever none fits
    b = Y.CITY1
    for sd in (-1, 1):
        holes, ln = row(pts(0, b - 4, lambda m: sd * Y.wide(m, sd) * 1.0 if Y.wide(m, sd) > Y.LANE else sd * Y.LANE), -sd, HOUSES + SHOPS, WALL, SIZE, seed=5 + sd, road=4.4)
        for a_, b_ in holes:
            t = a_ + 3.1
            while t < b_ + 1:
                A, B = (np.array(ln.interpolate(min(ln.length, max(0, q))).coords[0]) for q in (t - 3, t + 3)); u = B - A
                if np.hypot(*u) > 3:
                    u = u / np.hypot(*u); fr = -sd * np.array((u[1], -u[0])); p = (A + B) / 2 - fr * .3; q = foot(p, fr, 6, .6)
                    if ROAD.distance(q) > 4.3 and not G.hit(q, 1.2): put('ca_wallv', p, fr, y=float(height(find(*p))) + .1, paint=R.choice(WALL))
                t += 6.1
    # ---- roofs behind them
    town = LineString([tuple(at(m)) for m in np.arange(0, b, 10)]).buffer(82); n = 0
    for x in np.arange(6990, 8480, 21):
        for y in np.arange(800, 2520, 20):
            p = (x + R.uniform(-3, 3), y + R.uniform(-3, 3)); k = R.randrange(4); W, D = SIZE[f'ca_block{k}']; q = foot((p[0], p[1] + D / 2), (0, 1), W, D)
            if not town.contains(Point(*p)) or ROAD.distance(q) < 9 or G.hit(q, 25) or p[0] < 7010: continue
            put(f'ca_block{k}', p, (0, 1), y=ground(p) - .4, paint=R.choice(WALL)); G.add(q); n += 1
    for p in ((7560, 2080), (7760, 2330), (7930, 1960), (8000, 1700), (8330, 1720), (8330, 1500), (7700, 1330), (7960, 1250), (7480, 1240), (7330, 950), (7180, 1200), (7620, 980), (7900, 2290)): put(f'ca_minaret{R.randrange(2)}', p, (0, 1), y=ground(p) + 5)
    # ---- what hangs over the lanes and stands in them
    for m in np.arange(96, b - 30, 15.5):
        if Y.wide(m, 1) <= Y.LANE + .1 and Y.wide(m, -1) <= Y.LANE + .1 and abs(m - g - 7) > 22: beside('ca_strings', m, .01, 'back', y=0)
    for a_, b_ in ((410, 600), (1080, 1225), (1600, 1800)):
        for i, m in enumerate(np.arange(a_, b_, 10.5)): beside(f'ca_shade{i % 3}', m + 5, .01, 'back', y=.4)
    last = None
    for sd in (-1, 1):
        for m in np.arange(30 + 9 * (sd > 0), b - 20, 13.0):
            w = Y.wide(m, sd)
            if abs(m - g - 7) < 14: continue
            if w > Y.LANE + 2:
                for d in np.arange(5.4, w - 1.8, 3.4): k = R.choice([q for q in ['st_tea', 'st_tea', 'st_tree', 'st_rugs', 'st_cart', *STALLS] if q != last]); last = k; beside(k, m + R.uniform(-1, 1), sd * d, 'road', turn=R.uniform(-14, 14))
            else: k = R.choice([q for q in ['st_pots', 'st_tea', 'st_pots', 'st_cart'] if q != last]); last = k; k != 'st_cart' and beside(k, m + R.uniform(-2, 2), sd * (4.95 if k == 'st_tea' else 5.2), 'road', scale=.8 if k == 'st_tea' else .85)
    for a_, b_, l, r in Y.WIDER:      # stalls at the edge of each square, a lamp at its corners
        for sd, w in ((-1, l), (1, r)):
            if w > Y.LANE + 2: [beside('ca_lamp', m, sd * 4.7, 'road') for m in (a_ + 4, b_ - 4)]
    beside('ca_arch0', 62, .01, 'back', y=0)
    # ---- the river road: lamps, palms (treeRows), moored boats, stalls under the wall
    a, e = P.QUAY + 14, P.BR0 - 30
    for i, m in enumerate(np.arange(a, e, 26)): beside('ca_lamp', m, 4.8 if i % 2 else -4.8, 'road')
    for i, m in enumerate(np.arange(a + 30, e - 20, 47)): beside(['st_tea', 'st_cart', 'st_fruit', 'st_tea', 'st_lamps', 'st_rugs'][i % 6], m, 8.6 if Y.bank(m) > 10 else 7.4, 'road')
    for i, m in enumerate(np.arange(a + 20, e - 40, 58)): beside('nl_moored' if i % 5 != 3 else 'nl_house', m, Y.bank(m) + (4.6 if i % 5 != 3 else 8), 'along', y=None if 0 else -float(height(m)) + .02, turn=R.uniform(-5, 5))
    holes, ln = row(pts(P.QUAY + 40, e, lambda m: -15.5), 1, ['ca_h1', 'ca_h5', 'ca_h9', 'ca_h3', 'ca_h7'], WALL, SIZE, gap=7.5, seed=31, road=9)
    for m in np.arange(P.QUAY + 46, e, 23): beside('st_tree', m, -11.4, 'road')
    for x in np.arange(6985, 7060, 23):
        for y in np.arange(-260, 900, 22):
            p = (x + R.uniform(-3, 3), y + R.uniform(-3, 3)); k = R.randrange(4); W, D = SIZE[f'ca_block{k}']; q = foot((p[0], p[1] + D / 2), (0, 1), W, D)
            if ROAD.distance(q) < 30 or G.hit(q, 25): continue
            put(f'ca_block{k}', p, (0, 1), y=ground(p) - .4, paint=R.choice(WALL)); G.add(q); n += 1
    print('  blocks', n)
    # ---- the bridge: pylons with their lions, lamps
    for m in (P.BR0 + 4, P.BR1 - 8):
        for sd in (-1, 1): beside('nl_pylon', m, sd * 8.4, 'back' if m < P.BR0 + 50 else 'along')
    for i, m in enumerate(np.arange(P.BR0 + 24, P.BR1 - 20, 21.75)): [beside('ca_lamp', m, sd * 4.95, 'road', scale=.95) for sd in (-1, 1)]
    for i, m in enumerate(np.arange(P.BR0 + 24 + 10.9, P.BR1 - 30, 43.5)): beside('ca_strings', m, .01, 'back', y=.13)      # lanterns over the whole bridge
    ll = lambda p: [round(float(v), 6) for v in P.ll(*p)]; M = S['street']['movers']
    lane = lambda x, y0, y1: [ll((x + 18 * math.sin(y / 240), y)) for y in np.arange(y0, y1, 40 if y1 > y0 else -40)]
    for i, (x, v) in enumerate(((6872, 1.5), (6846, 1.9), (6800, 1.7), (6742, 2.1), (6680, 1.8), (6610, 2.2), (6530, 1.6), (6440, 2.0), (6330, 1.8), (6220, 2.2))):      # sails up and down the river, under and past the bridge only where it is open: north of it and south of it
        for j, (y0, y1) in enumerate(((-160, 1250), (-330, -1500))): q = lane(x, y0, y1); q = q if (i + j) % 2 else q[::-1]; [M.append({'kind': 'line', 'cars': [f'nl_felucca{(i + j + k) % 3}'], 'path': q, 'y': -.05, 'speed': v, 'offsetM': 130 * i + k * 430, 'restM': 10, 'scale': 1.05}) for k in range(3 if j == 0 else 2)]
