"""Where everything stands along the ride, in the ride's own metres (rd.py). [philadelphia, 30 Dec 2026]"""
import importlib.util, json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import forms, houses, land, market, plan, rd, rows, things
from .rd import FITZWATER, MORRIS, at, find, height, off, way
from .road import half, walk
SIZE = forms.SIZE; T_ = .15; ITEMS = []; R = random.Random(1976)
N8 = lambda v: np.array(v, float) / np.hypot(*v)
BRICKS = ['#74382c', '#7e4030', '#6a3228', '#844636', '#70362c', '#7a3c30', '#643026', '#86503c']


def put(asset, p, f=(0, 1), y=None, **o):
    """asset at the map place p, its front looking along f (east, north), y over the sea"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': o.pop('m', None) or find(*p), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(land.ground(*p) + .55 if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y=None, turn=0, **o):
    """asset at metre m, d right of the middle (left: below 0), looking at the road, away from it, or along it"""
    u = way(m); r = rd.right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); put(asset, off(m, d), f, height(m) + T_ if y is None else y, m=m, **o)


# ---- the market: three stretches, each with its own goods and shops
M0, M1, M2, M3 = MORRIS + 14, MORRIS + 494, MORRIS + 958, FITZWATER - 6
STRETCH = [(M0, M1, ['mk_citrus', 'mk_apples', 'mk_peppers', 'mk_greens', 'mk_roots', 'mk_citrus', 'mk_peppers'], ['ms_a', 'ms_b', 'ms_h', 'ms_c']), (M1, M2, ['mk_fish', 'mk_shell', 'mk_butcher', 'mk_fish', 'mk_peppers', 'mk_butcher'], ['ms_d', 'ms_e', 'ms_c', 'ms_b']), (M2, M3, ['mk_bread', 'mk_cheese', 'mk_olives', 'mk_nuts', 'mk_bread', 'mk_cheese', 'mk_citrus'], ['ms_f', 'ms_g', 'ms_h', 'ms_a'])]
CROSS = [m for m in np.arange(M0 + 112, M3 - 60, 118.0)]      # streets that cross the market: 7 m of it left open
FIRES = []; VENDORS = []; TRUCKS = []
def crossing(m, e=0): return any(abs(m - c) < 4.6 + e for c in CROSS)
def side_street(m, sd, n=5, row=None, lamp=True, end=True, first=0, y=None):
    """a street that opens between two rows: its bed, the houses along it, one across its end"""
    d0 = half(m) + walk(m, sd) + first; u, r = way(m), rd.right(m) * sd; h = height(m) + T_ if y is None else y; row = row or rows.ROWS; put('st_side', off(m, sd * (d0 - .05)), -r, h - .12, m=m, foot=False)
    for e in (-1, 1):
        t = d0 + 9.25
        for i in range(n): a = R.choice(row); w = SIZE[a][0]; put(a, at(m) + r * (t + w / 2) + u * e * 4.95, -u * e, h, m=m, paint=R.choice(BRICKS)); t += w + .02
    if end:
        for i in (-1, 0, 1): a = R.choice(row); put(a, at(m) + r * (d0 + 36) + u * i * 4.9, -r, h, m=m, paint=R.choice(BRICKS))
    if lamp: put('st_lamp', at(m) + r * (d0 + 13) + u * 3.6, -r, h, m=m)
ORANGE_M = MORRIS + 306      # where the orange is thrown
def lay_market():
    for sd in (-1, 1):
        for si, (a, b, st, sh) in enumerate(STRETCH):
            m, last = a + (2.2 if sd > 0 else 0), None
            while m < b - 3:      # the shops, wall to wall
                if crossing(m + 2.6, 2.6): m = next(c for c in CROSS if abs(m + 2.6 - c) < 9) + 4.8; continue
                n = R.choice([q for q in sh + ['ms_x', 'ms_y'] if q != last]); W = SIZE[n][0]; last = n; q = m + W / 2; beside(n, q, sd * (half(q) + walk(q, sd) + .02), paint=R.choice(BRICKS), y=height(q) + T_); m += W + .02
            m, last, k = a + (1.5 if sd > 0 else 3.6), None, 0
            while m < b - 3:      # the stalls at the kerb, and what stands between them
                if crossing(m + 1.4, 2.0) or sd < 0 and abs(m + 1.4 - ORANGE_M - 11) < 2.2: m += 1.0; continue
                n = R.choice([q for q in st if q != last]); W = SIZE[n][0]; last = n; q = m + W / 2; d = sd * (half(q) + .10); beside(n, q, d); VENDORS.append((q + R.uniform(-.5, .5), sd * (half(q) + 1.46 + R.uniform(0, .12)), sd)); m += W + .25; k += 1
                if k % 4 == (1 if sd > 0 else 3): FIRES.append((m + .75, sd * (half(m) + .62), sd)); beside('mk_drum', *FIRES[-1][:2]); m += 1.6
                elif k % 4 == 2: beside(R.choice(['mk_crates', 'mk_truckle', 'mk_sacks', 'mk_bins', 'mk_box1', 'mk_box2', 'mk_crush', 'mk_box1']), m + .8, sd * (half(m) + .25), turn=R.uniform(-8, 8)); m += 1.7
                elif R.random() < .3: beside('mk_scale', m + .25, sd * (half(m) + .25)); m += .55
    for i, c in enumerate(CROSS):
        for sd in (-1, 1): side_street(c, sd, n=4)
        if i in (1, 5, 9): sd = 1 if i == 5 else -1; put('mk_truck', at(c) + rd.right(c) * sd * (half(c) + 2.9), -rd.right(c) * sd, height(c) + .06, m=c); TRUCKS.append((c, sd))
    for i, (q, d, sd) in enumerate(FIRES): i % 9 == 4 and beside('mk_dog', q - 1.0, d + sd * .35, 'along', turn=140 * sd); i % 7 == 2 and beside('mk_cat', q + 1.05, d + sd * .1, 'road', turn=20)
    for c in CROSS:      # the night's rubbish at every corner
        for sd in (-1, 1): beside('mk_box3', c - sd * 1.9, sd * (half(c) + .85), turn=R.uniform(-20, 20)); beside('mk_box3', c + sd * 1.6, sd * (half(c) + .75), turn=R.uniform(-20, 20)); beside('mk_box2', c - sd * 2.2, sd * (half(c) + .4), turn=R.uniform(-20, 20))
    m = M0 + 2
    while m < M3:      # boxes in the gutter against the stalls, litter over the stones
        sd = R.choice((-1, 1)); beside(R.choice(['mk_box1', 'mk_box2', 'mk_crush', 'mk_box1', 'mk_box1']), m, sd * (half(m) - .16), y=height(m) + .01, turn=R.uniform(-10, 10), scale=round(R.uniform(.78, 1.0), 2)); m += R.uniform(3.2, 7)
    for m in np.arange(M0 + 1, M3, 3.1):
        for d in (R.uniform(-1.9, -.5), R.uniform(.5, 1.9)): beside(f'mk_litter{R.randrange(3)}', m + R.uniform(-1, 1), d, 'road', y=height(m) + .012 + .03 * 0, turn=R.uniform(-25, 25), foot=False)
        if R.random() < .5: beside(f'mk_litter{R.randrange(3)}', m, R.choice((-1, 1)) * (half(m) + 1.9), y=height(m) + T_ + .01, turn=R.uniform(-25, 25), foot=False)
    for m in np.arange(M0 + 3, M3, 5.6):
        for sd in (-1, 1):
            if R.random() < .62: beside('mk_bank', m + R.uniform(-1, 1), sd * (half(m) - .13), 'road', y=height(m) + .01, turn=R.uniform(-2, 2), foot=False)
    for i, m in enumerate(np.arange(M0 + 30, M3 - 20, 43.0)):
        if not crossing(m, 1): beside('mk_tarp', m, 0, 'along', y=height(m) + T_, turn=R.uniform(-3, 3), foot=False)
    for m in np.arange(M0 + 4, M3, 8.5): beside('mk_wire', m, 0, 'along', y=height(m) + T_, turn=R.uniform(-5, 5), foot=False)


def apply(S, api):
    T = S['street'] = {'name': 'City houses', 'shadow': {}, 'skin': {'k': 1, 'y0': 12, 'y1': 24}, 'kit': 'models/philadelphia/town.json', 'kits': ['models/philadelphia/market.json'], 'fade': True, 'nearK': .42, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}
    lay_market(); api['put'], api['beside'] = put, beside
    if importlib.util.find_spec('philadelphia.life'): from . import life; life.stand(api)
    for q in ITEMS: x, z = rd.xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': round(q['m'], 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(x, 2), round(z, 2)], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', True)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    S['cityBlocks']['dayGlass'] = True; S['cityBlocks']['lightCellM'] = 3.6; print('  things', len(T['items']), 'fires', len(FIRES))
