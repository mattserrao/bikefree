"""Where everything stands. Buildings go up side by side along the streets, none on another, none in the road. plan.py's map, the ride's own metres (rd.py). [chicago, 28 Dec 2026, after tools/monaco/city.py]"""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from . import forms, houses, sights, land, plan, rd, road, ways
from .land import ground
from .rd import *
from .rd import way
SIZE = forms.SIZE; T_ = ways.QTOP; ITEMS = []; N8 = lambda v: np.array(v, float) / np.hypot(*v)
BRICKS = ['#b4644c', '#9c5644', '#c07a5c', '#a8745c', '#8c4c40', '#c49a78', '#b08468', '#d0b090']; PALE = ['#efe6d4', '#e2d6bc', '#f4eee0', '#d8c8a8', '#e8dcc8', '#cfc4ae']; GREY = ['#d8d0c0', '#c8bca8', '#b87a62', '#e0d6c4', '#a86450', '#cbb498']
def foot(p, f, W, D, grow=0): f = N8(f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
def put(asset, p, f=(0, 1), y=None, **o):
    """asset at the map place p, its front looking along f (east, north), y over the lake"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': find(*p), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(ground(*p) if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y=None, **o):
    u = way(m); r = rd.right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; put(asset, off(m, d), f, height(m) + T_ if y is None else y, **o)
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
G = Grid(); WATER = land.RIVER.union(land.SOUTHBR)
def pts(a, b, d, step=3): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]
def row(P, sd, names, colours, y=None, gap=.04, road=None, seed=0, step=1.5, ok=None):
    """buildings wall to wall along the line P, fronts on it, looking to its right (sd 1) or left (-1)"""
    rr = random.Random(seed); ln = LineString(P); t, last, lc, n = 0.0, [], [], 0
    while t < ln.length - 5:
        pick = [q for q in names if q not in last[-2:]] or list(names); rr.shuffle(pick); done = False
        for a in sorted(pick, key=lambda q: SIZE[q][0] + t > ln.length + .5):
            W, D = SIZE[a]
            if t + W > ln.length + .8: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = N8(B - A); f = sd * np.array((u[1], -u[0])); p = (A + B) / 2 - f * .02; g = foot(p, f, W - .1, D)
            if G.hit(g) or ROAD.distance(g) < (road or 7.2) or g.intersects(WATER) or (ok and not ok(a, p, f, g)): continue
            C = colours[a[:2]] if isinstance(colours, dict) else colours; c = rr.choice([q for q in C if q not in lc[-2:]]); h = y(p, f, W) if callable(y) else y if y is not None else height(find(*(p + f * 6))) + T_; put(a, p, f, h, paint=c); G.add(g); last.append(a); lc.append(c); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n
SEATS = []
COL = {'cl': BRICKS, 'cs': PALE, 'cg': GREY}
# ---- the city's grid: streets that cross the ride's (x of those that run north, y of those that run east), kept free of houses and laid as side streets
NS = [(-1360, -1150, 2100), (-1230, 470, 2100), (-1112, -1150, 200), (-990, -1150, 2100), (-880, -1150, 200), (-880, 330, 2100), (-762, -1150, 200), (-762, 330, 2100), (-640, -1150, 200), (-640, 330, 2100), (-499, -1150, 200), (-499, 330, 2100), (-345, -1150, 200), (-345, 480, 2100), (-206, -1150, 340), (-190, 480, 1650), (-20, 560, 1700), (180, 560, 1500), (390, 560, 1250)]
EW = [(-1031, -1500, -190), (-905, -1500, -190), (-792, -1500, -190), (-678, -1500, -190), (-548, -1500, -190), (-415, -1500, -190), (-292, -1500, -190), (-170, -1500, -190), (-44, -1500, -190), (85, -1500, 30), (466, -1500, 640), (562, -1500, 640), (652, -1500, 640), (744, -1500, 640), (838, -1500, 640), (934, -1500, 620), (1030, -1500, 560), (1130, -1500, 510), (1232, -1500, 460), (1338, -1500, 400), (1440, -1500, 350), (1545, -1500, 300), (1650, -1500, 250), (1752, -1500, 60), (1860, -1500, -60), (1980, -1500, -160), (2106, -1500, -200)]
LINES = [LineString([(x, a), (x, b)]) for x, a, b in NS] + [LineString([(a, y), (b, y)]) for y, a, b in EW]
def _own(ln):
    """a street without the lengths where the ride itself runs along it: there the ride is the street"""
    (x0, y0), (x1, y1) = ln.coords; u = N8((x1 - x0, y1 - y0)); M = [m for m in np.arange(0, END, 12.0) if abs(way(m) @ u) > .9 and ln.distance(Point(*at(m))) < 42]
    g = ln.difference(unary_union([Point(*at(m)).buffer(46) for m in M])) if M else ln; return [q for q in getattr(g, 'geoms', [g]) if q.length > 30]
def near(m, d=30): return ROAD.distance(Point(*off(m, d)))


def side_streets():
    """where a street of the grid meets the ride: a real mouth of a street, both ways, unless water, the lower road or the ride itself lies there"""
    out = []; bad = [(ways.DOWN0 - 170, ways.DOWN1 + 14), *[(a - 8, b + 8) for a, b in ways.DECK.values()], (0, OAK + 20)]
    for ln in LINES:
        (x0, y0), (x1, y1) = ln.coords; u = N8((x1 - x0, y1 - y0)); hits = []
        for m in np.arange(60, END - 60, 1.0):
            p = at(m); d = abs((p[0] - x0) * u[1] - (p[1] - y0) * u[0]); s = (p - (x0, y0)) @ u
            if d < .8 and -4 < s < ln.length + 4 and abs(way(m) @ u) < .35: hits.append(m) if not hits or m - hits[-1] > 20 else None
        for m in hits:
            if any(a < m < b for a, b in bad): continue
            for sg in (-1, 1):
                L = 84; w = u * sg; c = at(m); e = c + w * L; r = rd.right(m) @ w; s = (e - (x0, y0)) @ u
                if not -30 < s < ln.length + 30: continue
                path = [c + w * k for k in np.arange(0, L + 1, 6)]; own = [q for q in path[4:] if ROAD.distance(Point(*q)) < 9 or WATER.buffer(4).contains(Point(*q)) or q[0] > 640]
                if own: L = max(0, 6 * (path.index(own[0]) if False else next(i for i, q in enumerate(path) if q is own[0])) - 14); path = [q for q in path if (q - c) @ w <= L]
                if L < 34: continue
                out.append({'s': round(float(m), 1), 'side': 1 if r > 0 else -1, 'hw': 4.4, 'L': L, 'way': [[round(v, 1) for v in rd.xz(*q)] for q in path], 'one': 1, **({'cars': 1} if L > 60 and len(out) % 3 == 0 else {})})
    return out


def lay():
    if ITEMS: return ITEMS
    n = {}; front = lambda m, sd: ways.half(m) + ways.walk(m, sd)
    for ln in LINES: [G.add(q.buffer(7.2, cap_style=2)) for q in _own(ln)]
    def sight(a, p, f, k=1, grow=2, y=None, **o): W, D = SIZE.get(a, (10, 10)); put(a, p, f, y, **({'scale': k} if k != 1 else {}), **o); G.add(foot(p, f, W * k, D * k, grow))
    # ---- the sights
    m = find(-190, 545, MICH, OVER); sight('sg_clock', off(m, front(m, 1) + 2.4), -rd.right(m), y=height(m) + T_); m = find(-182, 600, MICH, OVER); sight('sg_gothic', off(m, -front(m, -1) - 2.4), rd.right(m), y=height(m) + T_)
    m = 10372; sight('sg_theatre', off(m, front(m, 1) + .1), -rd.right(m), y=height(m) + T_)
    p = off(2, 0) - way(2) * 84; put('sg_planetarium', p, way(2), 4.3); G.add(Point(*p).buffer(30))
    sight('sg_mart', (-1098, 346), (0, -1), .82, y=8.2); m = find(-192, -560, MICHLAKE2, CONGRESS); sight('sg_museum', off(m, -front(m, -1) - 14), rd.right(m), y=height(m) + .12, grow=6)
    put('sg_fountain', plan.FOUNTAIN, (0, 1), 5.15); G.add(Point(*plan.FOUNTAIN).buffer(100)); from .scene import HERO; sight('sk_meridian', HERO, (0, 1), 1.22, y=5.8, grow=3)
    # ---- the lake
    put('lk_pierhead', (752, 774), (-1, 0), 2.25); [put('lk_pierhall', (905 + 104 * i, 774), (0, -1), 2.25) for i in range(5) if i != 2]; put('lk_pierdome', (1492, 774), (-1, 0), 2.25); put('lk_wheelfoot', (1113, 774), (0, -1), 2.25); put('lk_light', (1240, 562), (-1, 0), 2.2); m = 4300; put('lk_beachhouse', off(m, 34), -rd.right(m), max(1.7, ground(*off(m, 34))) + .1)
    # ---- the houses, stretch by stretch: each has its own kind
    L_, ST = list(houses.LOFTS), list(houses.STONES); GR = list(houses.GREYS)
    RICH = {'cl_1': ['cl_7'], 'cl_3': ['cl_8'], 'cl_4': ['cl_9'], 'cs_1': ['cs_6', 'cs_7'], 'cs_3': ['cs_9'], 'cs_4': ['cs_8', 'cs_0'], 'cs_2': ['cs_0']}
    def rows(k, a, b, sds, names, seed, extra=0, y=None, road=None, dd=None):
        names = list(dict.fromkeys([*names, *(r for q in names for r in RICH.get(q, []))]))
        for sd in sds: n[k] = n.get(k, 0) + row(pts(a, b, sd * ((dd if dd else front((a + b) / 2, sd)) + extra)), -sd, names, COL, seed=seed + sd, y=y, road=road)
    rows('drive', 3420, 4180, (-1,), ['cs_1', 'cs_4', 'cs_2', 'cs_5'], 11, 34); rows('oak', 4180, 5310, (-1,), ['cs_4', 'cs_2', 'cs_1', 'cs_3'], 12, 10); rows('off', 5338, 5360, (-1,), GR, 13)
    rows('division', 5385, 5900, (-1, 1), GR, 14, 1.8); rows('division2', 5905, 6150, (-1, 1), ['cl_5', 'cl_3', 'cg_4', 'cl_6'], 15); rows('wells1', 6195, 6560, (-1, 1), ['cl_5', 'cl_3', 'cg_4', 'cg_2', 'cl_6'], 16); rows('wells2', 6560, 7110, (-1, 1), ['cl_3', 'cl_1', 'cl_5', 'cg_4', 'cl_6'], 17); rows('wells3', 7110, 7760, (-1, 1), ['cl_1', 'cl_2', 'cl_4', 'cl_6'], 18); rows('wells4', 7760, 7915, (-1, 1), ['cl_4', 'cl_2', 'cl_6'], 19)
    rows('loop1', 8050, 8640, (-1, 1), L_ + ['cs_1', 'cs_4'], 20); rows('loop2', 8640, 9150, (-1, 1), ['cs_1', 'cs_4', 'cl_2', 'cl_4', 'cs_3'], 21); rows('vanburen', 9180, 9768, (-1, 1), ['cl_1', 'cl_4', 'cl_6', 'cl_2', 'cs_4'], 22); rows('wabash1', 9796, 10290, (-1, 1), ['cs_4', 'cl_6', 'cs_1', 'cl_2'], 23); rows('wabash2', 10290, 10735, (-1, 1), ['cs_1', 'cs_4', 'cs_3', 'cl_6'], 24); rows('lake', 10770, 10885, (-1, 1), ['cs_4', 'cl_4', 'cs_1'], 25); rows('ramp', 10912, 11040, (-1, 1), ['cs_1', 'cs_4', 'cs_3'], 26)
    up = plan.UPPER + .11; rows('upper', 11130, 12030, (-1,), ['cs_1', 'cs_2', 'cs_3', 'cs_4', 'cs_5'], 27, 0, y=up, road=9, dd=21.6); rows('wacker', 12030, 12590, (-1,), ['cs_5', 'cs_2', 'cs_1', 'cs_3', 'cs_4'], 28, 5, y=up, road=9)
    rows('orleans', 12770, 12880, (-1,), ['cl_2', 'cl_4'], 29); rows('kinzie', 12905, 13600, (-1, 1), ['cl_1', 'cl_2', 'cl_4', 'cl_5', 'cl_3'], 30); rows('state', 13630, 13950, (-1, 1), ['cl_4', 'cs_4', 'cl_2', 'cl_6'], 31); rows('ohio', 13980, 14268, (-1, 1), ['cs_4', 'cl_6', 'cl_2', 'cs_1'], 32)
    rows('mag', 14300, 14396, (-1, 1), ['cs_1', 'cs_3', 'cs_4'], 33); rows('mich', 14800, 16125, (1,), ['cs_1', 'cs_3', 'cs_4', 'cs_2', 'cs_5'], 34); rows('michl', 14800, 15120, (-1,), ['cs_1', 'cs_3', 'cs_2'], 35)
    # the north bank of the river, seen across the water; the corners a rider looks into
    n['bank'] = row([(-330, 470), (-478, 352), (-970, 346)], -1, ['cl_2', 'cs_1', 'cl_4', 'cs_3', 'cs_4', 'cl_1'], COL, y=7.2, seed=40) + row([(-1262, 352), (-1700, 360)], -1, ['cl_4', 'cl_2', 'cl_1'], COL, y=5, seed=41, road=12) + row([(-160, 492), (560, 452)], -1, ['cs_1', 'cs_3', 'cs_4', 'cs_2'], COL, y=6.0, seed=42)
    n['bend'] = row([(-1268, 372), (-1268, 560)], 1, ['cl_2', 'cl_4', 'cl_1', 'cl_6'], COL, seed=44, road=9, y=9) + row([(-1290, 470), (-1290, 470.1)], 1, ['cl_2'], COL, seed=45)
    # the streets that go straight on where the ride turns off, houses on both sides
    n['on'] = 0
    for i, (p, q) in enumerate(ways.ON):
        C = ways.Walk(p, q); north = p[1] > 480; K = (GR + ['cl_6', 'cl_3']) if p[1] > 1900 else ['cl_1', 'cl_2', 'cl_4', 'cl_6', 'cs_4'] if i < 6 else ['cs_1', 'cs_3', 'cs_4', 'cs_2']
        for sd in (-1, 1): P = [tuple(C.off(m, sd * 9.2)) for m in np.arange(10, C.len, 3)]; n['on'] += row(P, -sd, K, COL, seed=60 + i * 2 + sd, road=6, y=lambda p_, f_, W_: ground(*(p_ + f_ * 5)) + .2)
        G.add(LineString([p, q]).buffer(6.5))
        for m in np.arange(18, C.len - 6, 34): put('st_lamp', C.off(m, 5.6), C.u, C.h(m) + .05)
    rows('plaza', 14400, 14548, (-1, 1), ['cs_1', 'cs_3', 'cs_4', 'cl_2'], 81, 40)      # the houses round the square before the two towers
    for m in np.arange(14410, 14540, 13.0):
        for sd in (-1, 1): put('bh_umb%d' % (int(m) % 3), off(m, sd * (front(m, sd) + 5.5)), way(m), ground(*off(m, sd * (front(m, sd) + 5.5))) + .1, scale=1.15); put('st_planter', off(m + 6, sd * (front(m, sd) + 2.2)), way(m), height(m) + T_)
    # behind the fronts: second rows along the grid, then the towers
    R = random.Random(1871); n['behind'] = 0; n['towers'] = 0
    HX, HY = HERO; order = []
    for x in np.arange(-1500, 620, 34):
        for y in np.arange(-1180, 2080, 34): order.append((x + R.uniform(-8, 8), y + R.uniform(-8, 8)))
    R.shuffle(order); hole = LineString([(-1130, 270), (-3600, 275)]).buffer(150); T = 0
    lake_view = LineString([at(6300), HERO]).buffer(26)
    for pas in (0, 1):
        for x, y in order:
            d = ROAD.distance(Point(x, y)); park = x > -150 and y < -70 or x > 330 and y < 330; loop = -1300 < x < -215 and -1180 < y < 190; north = 480 < y < 1750
            if y > 1150 and find(x, y) > 3380 and find(x, y) < 5420 and (np.array((x, y)) - at(find(x, y))) @ rd.right(find(x, y)) > 0: continue      # the lake's side of the Drive stays open
            if park or hole.contains(Point(x, y)) or WATER.buffer(14).contains(Point(x, y)) or not land.LAND.contains(Point(x, y)) or x > 560: continue
            if pas == 0 and (loop or (north and x > -420)) and d > 34 and n['towers'] < 74:
                k = R.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 3, 7]); a = f'sk_{k}'; W, D = SIZE[a]; s = R.uniform(.72, 1.02) * (1.08 if loop else .92); f = R.choice([(0, 1), (0, -1), (1, 0), (-1, 0)]); g = foot((x, y), f, W * s, D * s, 4)
                if G.hit(g, 1) or ROAD.distance(g) < 26 or math.hypot(x - HX, y - HY) < 95 or lake_view.intersects(g): continue
                if any(math.hypot(x - q['p'][0], y - q['p'][1]) < (170 if q['asset'] == a else 62) for q in ITEMS if q['asset'][:3] == 'sk_'): continue
                put(a, (x, y), f, 5.6, scale=round(s, 2)); G.add(g); n['towers'] += 1
            if pas == 1 and 20 < d < 330 and n['behind'] < 230:
                a = R.choice(['cl_2', 'cl_4', 'cs_1', 'cs_3', 'cs_4', 'cl_1'] if not (y > 1300 and x < -240) else ['cl_1', 'cl_3', 'cg_4', 'cl_5']); W, D = SIZE[a]; f = R.choice([(0, 1), (0, -1), (1, 0), (-1, 0)]); g = foot((x, y), f, W, D, .3)
                if G.hit(g, .5) or ROAD.distance(g) < 15 or g.intersects(WATER.buffer(4)): continue
                put(a, (x, y), f, 5.8, paint=R.choice(COL[a[:2]])); G.add(g); n['behind'] += 1
    # the rest of the city out to the edge of sight, whole blocks at a time
    n['blocks'] = 0; sun_ = LineString([(-1130, 270), (-3700, 275)]).buffer(95); R3 = random.Random(77)
    for x in np.arange(-3500, 700, 122):
        for y in np.arange(-3000, 3900, 96):
            p = (x + R3.uniform(-4, 4), y); f = (0, 1) if R3.random() < .5 else (0, -1); g = foot(p, f, 98, 74, 3); d = ROAD.distance(g)
            mm = find(*p)
            if 3300 < mm < 5400 and (np.array(p) - at(mm)) @ rd.right(mm) > 0 and p[0] > -330: continue
            if d < 60 or G.hit(g, 40) or sun_.intersects(g) or WATER.buffer(12).intersects(g) or not land.LAND.buffer(-30).contains(g) or (x > -190 and y < 60) or d > 1700: continue
            put(f'sq_{R3.choice([0, 0, 1, 1, 2] + ([3] if -1500 < x and -1600 < y < 900 else []))}', p, f, 4.6); G.add(g); n['blocks'] += 1
    # the harbour: boats at their moorings
    R4 = random.Random(5)
    for i in range(34):
        m = 1500 + 46 * i + R4.uniform(-12, 12); p = off(m, 62 + 34 * (i % 4) + R4.uniform(-7, 7)); q = Point(*p)
        if m < 3050 and not land.LAND.buffer(9).contains(q): a = R4.uniform(-.25, .25); put(f"bt_sail{'abcd'[i % 4]}", p, (math.sin(a), math.cos(a)), .02)
    # ---- lamps along every street, small things at the kerb
    lo = lambda m: ways.DOWN0 - 60 < m < ways.DOWN1 + 6
    for i, m in enumerate(np.arange(40, END - 20, 27)):
        if lo(m) or any(a - 6 < m < b + 6 for a, b in ways.DECK.values()): continue
        sds = (-1, 1) if m > 14290 or m < 1000 else ((1,) if i % 2 else (-1,))
        for sd in sds:
            if sd < 0 and m > 16480: continue      # the camera swings out here to look at the fountain
            e = ways.half(m) + (.95 if ways.walk(m, sd) > 2 else .6); p = off(m, sd * e)
            if any(ln.distance(Point(*p)) < 5.6 for ln in LINES) and m > OFF: continue
            beside('st_flag' if i % 2 == 0 or m < OFF else 'st_lamp', m, sd * e, 'back', paint=road.chapter(m)[3])
    R2 = random.Random(7)
    for m in np.arange(OFF + 40, END - 30, 13.0):
        if lo(m) or any(a - 6 < m < b + 6 for a, b in ways.DECK.values()): continue
        for sd in (-1, 1):
            q = R2.random(); e = ways.half(m) + ways.walk(m, sd) - .75; p = off(m, sd * e)
            if q < .42 and not (sd > 0 and 12030 < m < 12520) and not any(ln.distance(Point(*p)) < 6.5 for ln in LINES): beside(R2.choice(['st_planter', 'st_hydrant', 'st_box', 'st_planter', 'st_news']) if ways.walk(m, sd) > 3 else 'st_hydrant', m, sd * (e if q < .3 else ways.half(m) + .8), 'road', foot=True)
    for i, m in enumerate(np.arange(ways.DOWN0 + 5.5, ways.DOWN1 - 1, 14.0)): beside('lo_amber' if i % 3 or abs(m - UNDER) < 30 else 'lo_green', m, -3.3 if i % 2 else 3.0, 'along', y=ways.CEIL - .42)
    for p, q in ways.PATHS:      # lamps along the park's paths
        C = ways.Walk(p, q)
        for m in np.arange(14, C.len - 8, 46):
            z = C.off(m, 3.2)
            if ROAD.distance(Point(*z)) > 14: put('st_lamp', z, C.u, C.h(m) - .1)
    for i, m in enumerate([*np.arange(8066, 9130, 23.0), *np.arange(9812, 10730, 27.0), *np.arange(12930, 13580, 38.0), *np.arange(13650, 13930, 38.0)]):
        sd = -1 if i % 2 else 1; e = front(m, sd) - .04; m = float(m)
        if abs(m - 10372) > 24 and not any(ln.distance(Point(*off(m, sd * e))) < 8.5 for ln in LINES): beside(f'sn_{i * 5 % 6}', m, sd * e, 'road', y=height(m) + T_ + 5.0)
    # old advertisements on the side walls a rider rides towards, where a street opens the view on them
    from shapely.strtree import STRtree
    H_ = [q for q in ITEMS if q['asset'][:2] in ('cl', 'cs')]; Fp = [foot(q['p'], (-math.sin(math.radians(q['yaw'])), math.cos(math.radians(q['yaw']))), *SIZE[q['asset']]) for q in H_]; Tr = STRtree(Fp); last = -999; n['painted'] = 0
    for q, F0 in sorted(zip(H_, Fp), key=lambda v: v[0]['m']):
        m = q['m']; W, D = SIZE[q['asset']]; a = math.radians(q['yaw']); f = np.array((-math.sin(a), math.cos(a))); p = np.array(q['p']); u = way(m)
        if not 6200 < m < 14300 or lo(m) or 12040 < m < 12900 or np.hypot(*(p - at(m))) > 11 or abs(f @ u) > .3 or D < 16 or m - last < 150: continue
        e = p - f * 8.2 - u * (W / 2 + .1); see = LineString([tuple(e - u * 3.6), tuple(e - u * 11)]).buffer(3)
        if any(Fp[i].intersects(see) for i in Tr.query(see)): continue
        put(f"gs_{n['painted'] % 4}", e, -u, q['y'] + 6.4); n['painted'] += 1; last = m
    C = ways.Walk(*ways.PAST)      # the drive past the line: lamps, flowers
    for i, m in enumerate(np.arange(16, 166, 21)): [put('st_lamp' if i % 2 == 0 else 'st_planter', C.off(m, sd * (6.6 if i % 2 == 0 else 7.6)), C.u, height(END - 1) + .12 - .012 * m) for sd in (-1, 1)]
    R5 = random.Random(8)      # umbrellas on the beach
    for i in range(1500):
        x, y = R5.uniform(-190, 420), R5.uniform(1350, 2160); q = Point(x, y)
        if ways.SAND.buffer(-3).contains(q) and ground(x, y) > .4 and ROAD.distance(q) > 17 and not any(math.hypot(x - o['p'][0], y - o['p'][1]) < 7.5 for o in ITEMS if o['asset'][:3] == 'bh_'): put(f'bh_umb{i % 3}', (x, y), (math.sin(i), math.cos(i)), ground(x, y) + .08)
    # ---- flower beds in the wide pavements of the Drive and of Michigan Avenue; bathing huts along the beach
    CR = __import__('chicago.life', fromlist=['CROWDS']).CROWDS; quiet = lambda m: not any(a - 6 < m < b + 6 for a, b, *_ in CR)
    for a, b, k in ((150, OFF - 60, 0), (14830, 16080, 2)):
        for i, m in enumerate(np.arange(a, b, 13.5)):
            if any(u - 9 < m < v + 9 for u, v in ways.DECK.values()): continue
            for sd in (-1, 1):
                d = sd * (ways.half(m) + (3.4 if a < 1000 else 2.9)); p = off(m, d)
                if quiet(m) and not any(ln.distance(Point(*p)) < 11 for ln in LINES if m > OFF): beside(f"st_bed{(int(m // 160) + (sd > 0)) % 3}", m, d)
    for i, m in enumerate(np.arange(4420, 5250, 5.2)):
        if 4270 < m < 4335 or i % 9 in (7, 8): continue
        p = off(m, 19 + .8 * (i % 2)); q = Point(*p)
        if ways.SAND.buffer(-2).contains(q): put(f'bh_hut{(i // 2) % 4}', p, -rd.right(m), ground(*p) + .06, scale=1.15)
    # ---- grandstands: at the start, on the river's far bank, on the square before the towers, round the fountain
    def stand(p, f, y, rows, g, W=12.0):
        f = N8(f); t_ = np.array((-f[1], f[0])); q = foot(p, f, W, rows * .85 + .4, .1)
        if ROAD.distance(q) < 9.2 or WATER.intersects(q) or not land.LAND.buffer(1).contains(q): return
        put(f'st_tier{rows}', p, f, y, paint=road.chapter(find(*p))[3])
        for r in range(rows):
            for i in range(int(W / .56)):
                if R9.random() < .10: continue
                s = np.array(p) + t_ * (-W / 2 + .3 + .56 * i + R9.uniform(-.08, .08)) - f * (.75 + .85 * r); X, Z = rd.xz(*s); SEATS.append((float(X), float(Z), y + .95 + .42 * r, math.atan2(f[0], -f[1]) + R9.uniform(-.2, .2), r / max(1, rows - 1), g))
    R9 = random.Random(77)
    for m in np.arange(16, 134, 12.6):
        for sd in (-1, 1): stand(off(m, sd * 12.8), -rd.right(m) * sd, ground(*off(m, sd * 14.5)) + .15, 5, 1)
    for x in np.arange(-960, -490, 12.6): yb = 338.6 if x > -700 else 337.8; stand((x, yb), (0, -1), 5.75, 4, 2 if x < -720 else 3)
    for m in np.arange(14418, 14536, 12.6):
        for sd in (-1, 1): stand(off(m, sd * (front(m, sd) + 9.5)), -rd.right(m) * sd, ground(*off(m, sd * (front(m, sd) + 12))) + .1, 6, 4)
    for m in np.arange(16196, END - 60, 12.9): stand(off(m, -13.2), rd.right(m), ground(*off(m, -15)) + .1, 6, 5 if m < 16440 else 6)
    # ---- the finds
    beside('fd_bass', 8377, 6.4, scale=1.5); beside('fd_bench', 9325, -6.2, scale=1.4)      # half way between two posts of the railway, near the kerb: seen from far down the street; beside('fd_door', 10398, front(10398, 1) - .6)
    m = 12112; put('fd_heron', off(m, ways.bank(m) + 1.5), -rd.right(m), height(m) - 2.6, scale=2.1)
    # ---- keepers' houses at the bridges
    a, b = ways.DECK['michigan']; w = ways.half(MBRIDGE) + ways.walk(MBRIDGE, 1) + 3.7
    for m in (a - 3, OVER - 24):
        for sd in (-1, 1): beside('br_house', m, sd * w, 'road', y=height(m) + .1, scale=1.25)
    for x in (-762, -880): [put('br_house', (x + s * 12.4, y), (0, 1), up) for s in (-1, 1) for y in (330,)]
    for m, s in ((ways.DECK['franklin'][0] + 2, 1), (ways.DECK['franklin'][1] + 3, 1)): [beside('br_house', m, sd * 11.4, 'road', y=height(m) + .1) for sd in (-1, 1)]
    ITEMS[:] = [q for q in ITEMS if q['asset'][:3] not in ('st_', 'fd_') or ROAD.distance(Point(*q['p'])) > ways.half(q['m']) + (.45 if q['asset'] in ('st_lamp', 'st_flag', 'st_hydrant') else .95)]      # nothing stands in a bend
    print('  buildings', n, 'in all', len(ITEMS)); return ITEMS


def apply(S_, api):
    T = S_['street'] = {'name': 'City houses', 'skin': {'k': 1, 'y0': 13, 'y1': 25, 'gold': 1}, 'shadow': {}, 'near': {'k': .65, 'fromM': 1400, 'toM': 2300}, 'order': True, 'seen': 'models/chicago/seen.json', 'kit': 'models/chicago/city.json', 'kits': ['models/chicago/ways.json'], 'fade': .35, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}; lay(); api['put'], api['beside'] = put, beside
    for n, p in json.load(open(os.path.join(plan.ROOT, 'tools/chicago/pieces.json'))).items(): put(n, p, (0, 1), y=0)
    C = ways.TRACK; S_['cityBlocks']['roof'] = [{'path': [[*(round(float(v), 7) for v in plan.ll(*C.at(s))), round(C.h(s), 1)] for s in np.arange(ways.T_IN - 300, ways.T_OUT + 200, 18)], 'halfM': 4.4, 'softM': 7, 'dark': .52}]; LL = lambda p: [round(float(v), 7) for v in plan.ll(*p[:2])]
    for tr, o in [(sd * 2.1, k * 503 + (250 if sd < 0 else 0)) for sd in (1, -1) for k in range(8)]:      # trains on both tracks, one every few hundred metres
        P = [(*C.off(s, tr), C.h(s) + 1.13) for s in np.arange(4, C.len - 4, 7)]; P = P if tr > 0 else P[::-1]; T['movers'].append({'kind': 'line', 'cars': ['el_cab', 'el_car', 'el_car', 'el_cab'], 'gapM': 14.9, 'path': [LL(p) for p in P], 'ys': [round(p[2], 2) for p in P], 'speed': 9, 'offsetM': o, 'restM': 60})
    from circuit.parts import crowd_file; B = []; k = 0
    for g in sorted({q[5] for q in SEATS}):
        Q = [q[:5] for q in SEATS if q[5] == g]; X, Z = (sum(q[i] for q in Q) / len(Q) for i in (0, 1)); p = (float((X - rd._ox) / rd._sx), float((Z - rd._oz) / rd._sz)); n_ = f'models/chicago/crowd{g}.json'; k += crowd_file(os.path.join(plan.ROOT, n_), Q, rd.xz(*p), "Everyone's place on one of Chicago's grandstands: tools/chicago/city.py"); B.append({'file': n_, **dict(zip(('lat', 'lon'), LL(p)))})
    S_['bowlCrowd'] = {**B[0], 'more': B[1:], 'floodK': .4, 'yM': 0, 'shirts': ['#c8463a', '#22466a', '#f4efe0', '#3f7a5c', '#e2a63c', '#7a5a9a', '#f4f1ea', '#d8688a'], 'paints': [['#22466a', '#f7f5f0', '#c8463a']], 'roar': [[0, .7], [200, .3], [11900, .3], [12100, .6], [12600, .4], [14350, .6], [14700, .2], [16100, .5], [16500, .8], [16768, .95]], 'nearM': 58, 'reachM': 420, 'thinM': 160}
    print('  seats', k)
    from . import life; api['S'] = S_; life.stand(api)
    for q in ITEMS: x, z = rd.xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': round(q['m'], 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(x, 2), round(z, 2)], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    print('  things', len(T['items']))
