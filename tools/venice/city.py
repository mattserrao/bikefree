"""Where everything stands. Houses go up side by side along the quays and lanes, none on another, none in the road, none in a canal; roofs fill the land behind them; the sights have their own places. All in plan.py's metres; put() turns them into the scene's own."""
import json, math, os, random
import numpy as np
from shapely import STRtree
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from . import land, plan
from .plan import BR, END, L, QUAY, S, at, find, height, off, reach, way
from .land import EDGE, GC, RIALTO, SALUTE, line, strip
TOP = QUAY + .27; ROAD = LineString(L); R = random.Random(1204)
RED_ = ['#d98f6a', '#e0a987', '#c9694a', '#e9d2a6', '#d9a45c', '#e2c2a8', '#cf8a76', '#f0e2cc', '#b95c44', '#e4b48c', '#d8b48a', '#c97a58']
BRIGHT = ['#d8343a', '#2f7fc4', '#f2b51e', '#2f9a5a', '#e85a9a', '#f07a24', '#7a4ab0', '#19a7b0', '#f4d84a', '#c22a6a', '#5ab4e8', '#8ac23a', '#e8553a', '#3a56b8', '#f59ab8', '#fbe9c8']
ITEMS, TAKEN, BOXES = [], [], []
N8 = lambda v: np.array(v, float) / np.hypot(*v)


def put(asset, p, f=(0, -1), y=TOP, **o):
    """asset at the map place p, its front looking along f (east, north)"""
    m = find(*p); ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': m, 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(y), 2), **o})
def beside(asset, m, d, face='road', y=TOP, turn=0, **o):
    """asset d metres right of the road at metre m; it looks at the road, along it, or away"""
    u = way(m); r = np.array((u[1], -u[0])); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); put(asset, off(m, d), f, y, **o)
def foot(p, f, W, D, grow=0): f = N8(f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
RI = []; G = Grid(); DRY = land.TOWNS
def reserve(poly): G.add(poly)
def clear(g, road=5.3, wet=.05): return not G.hit(g) and ROAD.distance(g) > road and g.difference(DRY).area < g.area * wet


def row(P, side, names, colours, SIZE, gap=.05, wet=.05, skip=(), y=TOP, road=5.3, seed=0, step=1.5):
    """houses wall to wall along the line P, fronts on it, looking to its right (side 1) or left (−1)"""
    rr = random.Random(seed); ln = LineString(P); t, last, lc, n = 0.0, [], [], 0
    while t < ln.length - 3:
        pick = [q for q in names if q not in last[-2:]] or list(names); rr.shuffle(pick); done = False
        for a in sorted(pick, key=lambda q: (SIZE[q][0] + t > ln.length + .5)):
            W, D = SIZE[a]
            if t + W > ln.length + .6: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = N8(B - A); f = side * np.array((u[1], -u[0])); bow = max([0] + [-float((np.array(ln.interpolate(t + W * k).coords[0]) - A) @ f) for k in (.25, .5, .75)]); p = (A + B) / 2 - f * (bow + .02); g = foot(p, f, W - .1, D)
            if any(g.intersects(s) for s in skip) or not clear(g, road, wet): continue
            c = rr.choice([q for q in colours if q not in lc[-3:]]); put(a, p, f, y, paint=c); G.add(g); BOXES.append(g); last.append(a); lc.append(c); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n


def pts(a, b, d, step=3): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]
def shore(geom, near, step=3):      # the part of an outline inside `near`, as lines
    q = geom.intersection(near); return [l for l in getattr(q, 'geoms', [q]) if l.geom_type == 'LineString' and l.length > 6]


# ---- the squares: known to the floors (ways.py) and to whoever stands on them
X0, X1, PY = -182, 48, 62      # St Mark's Square from its west end to the basilica, the road's line through it
PIAZZA = Polygon([(X0, 24), (X0, 100), (X1, 100), (X1, 31), (69, 24), (69, -113), (143.2, -113), *[tuple(off(m, -8.7)) for m in np.arange(find(139, -140, 2500, 4400), find(-44, -140, 2500, 4400), -5)], (-44, -127.5), (-14, -127.5), (-14, 24)]).buffer(0)
MOLO = find(28, -140, 2500, 4400)
SAL = (-405, -352); CAMPO = Polygon([(-592, -375), (-592, -300), (-230, -300), (-230, -430), (-592, -430)]).intersection(land.DORSO.buffer(-1.0))
def squares():
    a_ = find(3440, 2790, 9500) - 4; e_ = next(m for m in np.arange(a_, a_ + 200, 2) if off(m, 8.0)[1] < 2752); BP = Polygon([(3300, 2752), (3300, 2850), (3460, 2850), (3460, 2801), *[tuple(off(m, 8.0)) for m in np.arange(a_, e_ + .1, 2)]]).buffer(0)
    return {'piazza': PIAZZA, 'burano': BP}
def floors_wanted(F):
    F.clear(); q = squares(); road = LineString(L[(S > END - 300) & (S < 15536)]).buffer(3.45, cap_style=2); P = q['piazza'].difference(road); bands = [box(x - .45, -140, x + .45, 101) for x in np.arange(X0 + 6, X1, 14.2)] + [box(X0, y - .45, X1 + 30, y + .45) for y in (30, 52.5, 71.5, 94)]
    fine = [box(x - .035, -140, x + .035, 101) for x in np.arange(X0, 144, 2.37)] + [box(X0, y - .035, 144, y + .035) for y in np.arange(-139, 100, 1.9)]; keep = LineString(L[(S > END - 300)]).buffer(8.4, cap_style=2); cx, cy = X1 - 50, PY; bands = [b_.difference(keep) for b_ in bands]; wet = box(-60, -160, 160, 23.9)
    F.append((P.difference(wet), QUAY + .085, '#aba292', ('#e6dfd0', bands, fine))); F.append((P.intersection(wet), QUAY + .085, '#a89a86', ('#e6dfd0', bands, fine), 'wet'))
    # before the basilica's doors: a sill of white stone where the road ends, and a wind rose in marble that the ride rolls out on
    ring = lambda r0, r1: Point(cx, cy).buffer(r1, 48).difference(Point(cx, cy).buffer(r0, 48)); star = lambda n, r0, r1, a0=0: Polygon([(cx + r * math.cos(a0 + math.pi * i / n), cy + r * math.sin(a0 + math.pi * i / n)) for i in range(2 * n) for r in ((r1, r0)[i % 2],)])
    for q_, c_, h_ in ((ring(0, 12.4), '#d9cdb8', .014), (ring(11.4, 12.4), '#8a3a34', .022), (ring(10.2, 10.6), '#5f6f78', .022), (star(8, 3.6, 9.8, math.pi / 8), '#8f9aa0', .022), (star(4, 3.0, 10.2), '#8a3a34', .03), (star(4, 2.0, 6.0, math.pi / 4), '#c9a03a', .036), (ring(0, 1.5), '#efe8da', .044)): F.append((q_, QUAY + .165 + h_, c_, None)); F.append((q['burano'], TOP - .02, '#a89c88', ('#ddd4c2', [box(x - .35, 2600, x + .35, 2880) for x in range(3270, 3480, 16)] + [box(3270, y - .35, 3480, y + .35) for y in range(2640, 2880, 16)], [box(x - .03, 2600, x + .03, 2880) for x in np.arange(3270, 3480, 3.2)] + [box(3270, y - .03, 3480, y + .03) for y in np.arange(2640, 2880, 1.6)])))
    F.append((CAMPO, TOP - .03, '#b3a994', ('#d8d0bf', [box(x - .4, -440, x + .4, -290) for x in range(-590, -230, 18)], [box(-600, y - .04, -220, y + .04) for y in range(-430, -300, 3)])))
    for a, b, l0, l1 in OPEN: F.append((strip(a, b, l0, l1), TOP - .01, '#b9ad98', None))
_AR = next(b['m'] for b in BR if b['name'].endswith('Arsenale')); OPEN = [(_AR - 32, _AR - 9.2, -42, -8.7), (_AR + 9.2, _AR + 26, -42, -8.7)]      # other bare places beside the pavement: from, to, left, right


def lay():
    """everything, once"""
    if ITEMS: return ITEMS
    from . import houses, sights, things; SZ = houses.SIZE
    PAL = ['ve_p1', 've_p2', 've_p3', 've_p4', 've_p5', 've_p6', 've_p7', 've_p8']; MIX = ['ve_h7', 've_h8', 've_h9', 've_p1', 've_p4', 've_p6', 've_p8', 've_h2', 've_h5', 've_h6', 've_p7', 've_h1']; LANE = ['ve_h7', 've_h9', 've_h8', 've_h1', 've_h3', 've_h4', 've_h5', 've_h2', 've_p4']; BUR = ['bu_a', 'bu_b', 'bu_c', 'bu_d', 'bu_e', 'bu_f', 'bu_g', 'bu_shop']
    # ---- the sights first; what they need stays free
    def sight(a, p, f, W, D, grow=0, **o): put(a, p, f, **o); reserve(foot(p, f, W, D, grow))
    reserve(PIAZZA); reserve(squares()['burano'].buffer(-.5))
    b = next(q for q in BR if q['kind'] == 'rialto'); u = way(b['m']); put('ri_ponte', at(b['m']), -u, y=QUAY + .02); RI.append(LineString([tuple(at(m)) for m in np.arange(b['m'] - 74, b['m'] + 75, 4)]).buffer(11.6, cap_style=2)); reserve(RI[0])
    sight('sa_salute', SAL, (.10, 1), 98, 100, y=TOP - .1, scale=1.25); reserve(CAMPO); sight('gi_chiesa', (268, -566), (-.05, 1), 36, 62); sight('gi_campanile', (318, -640), (0, 1), 12, 12)
    sight('sm_basilica', (X1 + .3, 62), (-1, 0), 62, 59, y=TOP - .1); sight('sm_campanile', (0, 2), (0, 1), 17, 17, y=TOP - .1); sight('sm_ducale', (106, -114), (0, -1), 74, 64, y=TOP - .1)
    r = next(q for q in BR if q['name'] == 'Ponte dei Sospiri'); q = off(r['m'], -44); u = way(r['m']); put('sm_sospiri', q, -np.array((-u[1], u[0])), y=TOP - .4, scale=1.3)
    sight('sm_clock', (12, 100.5), (0, -1), 26, 9, y=TOP - .1); sight('ve_p5', (69.5, 4), (-1, 0), 26, 17, paint='#ffffff', y=TOP - .1); sight('ve_p3', (70, -30), (-1, 0), 17, 14, paint='#fff6ea', y=TOP - .1)
    for x in (-16 - 14 - 28 * k for k in range(5)): sight('sm_arcade', (x, 100.5), (0, -1), 28, 12, y=TOP - .1)
    for x in (-37 - 28 * k for k in range(5)): sight('sm_arcade', (x, 23.5), (0, 1), 28, 12, y=TOP - .1)
    for y in (32.6, -.1 - 28 + 28 * 0): pass
    sight('sm_arcade', (-28.6, -127.8), (0, -1), 28, 12, y=TOP - .1); sight('sm_arcade', (X0 - .3, 37.6), (1, 0), 28, 12, y=TOP - .1); sight('sm_arcade', (X0 - .3, 86.4), (1, 0), 28, 12, y=TOP - .1); put('sm_ala', (X0 - .3, 62), (1, 0), y=TOP - .1); reserve(foot((X0, 62), (1, 0), 21, 12))
    for y in (-3, -31, -59): sight('sm_arcade', (-14.3, y - 12), (1, 0), 28, 12, y=TOP - .1)
    put('sm_colonna', (13, -119), (0, -1), y=TOP - .1); put('sm_colonna2', (46, -119), (0, -1), y=TOP - .1)
    a = next(q for q in BR if q['kind'] == 'wood' and q['m'] < 6000); u = way(a['m']); r_ = np.array((u[1], -u[0])); g = off(a['m'], -46); put('ar_gate', g, r_, y=TOP - .2); reserve(foot(g + r_ * 5, r_, 86, 12)); reserve(strip(a['m'] - 30, a['m'] + 26, -42, -7))
    T = squares()['burano'].centroid; sight('bu_tower', (3346, 2790), (1, 0), 9, 9); sight('bu_church', (3338, 2822), (1, -.12), 17, 30)
    for n, p in (('ve_tower1', (-1330, 640)), ('ve_tower2', (-690, 640)), ('ve_tower1', (-520, 330)), ('ve_tower2', (-120, 640)), ('ve_tower1', (-880, -470)), ('ve_tower2', (-640, -480)), ('ve_tower1', (420, 250)), ('ve_tower2', (300, 40)), ('ve_tower1', (860, 470)), ('ve_tower2', (-1060, 1100)), ('ve_tower1', (560, 560))): sight(n, p, (0, -1), 8, 8)
    # ---- the Grand Canal: the quay side, then the far bank out of the water
    kw = dict(SIZE=SZ, colours=RED_); n = {}
    n['quay 1'] = row(pts(-40 + 42, RIALTO - 88, 8.85), -1, MIX, seed=1, **kw); far = lambda a, b, d: pts(a, b, d)
    n['far 1'] = row(far(0, RIALTO - 100, -(EDGE + 2 * GC) - .3), 1, PAL, wet=.12, y=TOP, seed=2, **kw)
    n['rialto w'] = row(pts(RIALTO - 90, RIALTO - 48, 13.5), -1, MIX, seed=3, **kw) + row([(-520, 830), (-420, 700), (-372, 612), (-330, 585)], 1, PAL, seed=4, wet=.2, **kw)
    n['rialto e'] = row(pts(RIALTO + 40, RIALTO + 104, -13.0), 1, MIX, seed=5, **kw) + row(pts(RIALTO + 60, RIALTO + 112, 13.5), -1, MIX, seed=6, **kw)
    n['quay 2'] = row(pts(RIALTO + 96, find(-46, -140, 2500, 4400), -8.85), 1, MIX, seed=7, **kw); n['far 2'] = row(far(RIALTO + 118, 3420, EDGE + 2 * GC + .3), -1, PAL, seed=8, wet=.12, **kw)
    # ---- the waterfront past the palace, the back canals, the Arsenal
    n['riva'] = row(pts(4204, 4600, -8.85), 1, ['ve_p2', 've_p7', 've_h6', 've_p1', 've_p8', 've_h2'], seed=9, **kw)
    n['inland'] = row(pts(4598, 5140, 8.85), -1, LANE + ['ve_p6'], seed=10, **kw) + row(pts(4590, 4760, -(EDGE + 11.2)), 1, LANE + ['ve_p8'], seed=11, wet=.1, **kw) + row(pts(4770, 5150, -8.85), 1, LANE + ['ve_p6'], seed=12, **kw) + row(pts(4876, 5136, EDGE + 12.2), -1, LANE + ['ve_p4'], seed=13, wet=.1, **kw) + row(pts(5262, 5400, 8.85), -1, LANE, seed=14, **kw) + row(pts(5270, 5400, -8.85), 1, LANE, seed=15, **kw)
    # ---- the glassmakers' island, both ways
    MU = ['ve_h8', 've_h2', 've_h5', 've_h3', 've_h1', 've_p4', 've_h6']; fm = land.G0 + 330; put('gl_furnace', off(fm, 8.9), -np.array((way(fm)[1], -way(fm)[0])), y=TOP); reserve(foot(off(fm, 8.9), -np.array((way(fm)[1], -way(fm)[0])), 11.4, 9))
    n['glass'] = row(pts(land.G0 + 34, land.G1 - 30, 8.85), -1, MU, seed=16, **kw) + row(pts(land.H1 + 30, land.H0 - 34, 8.85), -1, MU, seed=17, **kw); put('gl_lighthouse', off(land.G1 - 6, 24), (0, -1)); reserve(Point(*off(land.G1 - 6, 24)).buffer(6)); put('gl_lighthouse', off(land.G0 + 10, 60), (0, -1), scale=.62); reserve(Point(*off(land.G0 + 10, 60)).buffer(5))
    # ---- Burano: cottages on both sides, on the canals' far banks too
    kb = dict(SIZE=SZ, colours=BRIGHT); a, b_ = 8450, 10510
    n['burano'] = row(pts(a, b_, 8.85), -1, BUR, seed=18, **kb) + row(pts(a, b_, -8.85), 1, BUR, seed=19, **kb)
    for i, (x, y, sd, w) in enumerate(land.ALONG):
        if 8450 < x < 10600: n['burano'] += row(pts(x - 6, y + 6, sd * (EDGE + 2 * w + .25)), -sd, BUR, seed=20 + i, wet=.1, **kb)
    n['campo'] = row([(3298.6, 2753), (3298.6, 2850)], 1, BUR, seed=62, **kb) + row([(3300, 2851), (3458, 2851)], 1, BUR, seed=63, **kb) + row([(3412, 2751), (3299, 2751)], 1, BUR, seed=61, **kb)
    # ---- home: the north quay, the canal, the lanes to the square
    n['home'] = row(pts(13720, 14235, -8.85), 1, MIX, seed=40, **kw) + row(pts(14240, 14990, 8.85), -1, LANE + ['ve_p6'], seed=41, **kw) + row(pts(14991, 15060, 9.4), -1, LANE, seed=46, **kw) + row(pts(14962, 15060, -9.4), 1, LANE, seed=47, **kw) + row(pts(14636, 14960, -(EDGE + 10.2)), 1, LANE + ['ve_p4'], seed=42, wet=.1, **kw) + row(pts(14240, 14640, -8.85), 1, LANE, seed=43, **kw) + row(pts(15060, 15334, 6.15), -1, LANE, seed=44, road=5.0, **kw) + row(pts(15060, 15334, -6.15), 1, LANE, seed=45, road=5.0, **kw)
    # ---- the small canals' own banks, then roofs over the rest of the land
    for i, g in enumerate(land.SMALL):
        for l in shore(land.TOWNS.boundary, g.buffer(1.5).intersection(ROAD.buffer(230))):
            if l.length < 14: continue
            bur = l.centroid.x > 3300
            for sd in (1, -1):
                m = l.interpolate(l.length / 2); d = l.interpolate(l.length / 2 + 1); u = N8((d.x - m.x, d.y - m.y)); w = Point(m.x + sd * u[1] * 2, m.y - sd * u[0] * 2)
                if not land.TOWNS.contains(w): row(list(l.coords), sd, BUR if bur else LANE, BRIGHT if bur else RED_, SZ, seed=60 + i, wet=.1, road=14)
    n['landing'] = sum(row(pts(a, b, sd * 9.6), -sd, BUR, seed=int(a) + sd, **kb) for a, b in ((8296, 8362), (10596, 10696)) for sd in (-1, 1))
    # ---- the garden island: the cloister among its vines, a flowering edge all along
    for a, b, conv in ((land.GI + 8, 8290, land.GI + 210), (10702, land.H_GI - 6, 10980)):
        u = way(conv); f = -np.array((u[1], -u[0])); q = off(conv, 36); put('gd_convento', q, f, y=TOP - .15, paint=None, scale=1 if a < 9000 else .86); reserve(foot(q, f, 50, 38, 1)) if a < 9000 else (reserve(foot(q, f, 44, 34, 1)))
        for m in np.arange(a, b, 6.2): p = off(m, 7.0); g = Point(*p).buffer(.8); G.hit(g, .01) or beside('gd_bed', m, 7.0, 'road', y=TOP - .16)
        for d in np.arange(10.2, 62, 3.3):
            for m in np.arange(a + 4, b, 10.1):
                p = off(m, d); c = foot(p, f, 9.6, 1.0)
                if abs(m - conv) < 6 or not land.ISLA.buffer(-5).contains(c) or not clear(c, 8.6, .01): continue
                put('gd_sun' if a > 9000 and m < conv - 26 else 'gd_vine', p, -np.array((way(m)[1], -way(m)[0])), y=TOP - .16)
    RI.append(land.ISLA.buffer(-2).intersection(ROAD.buffer(90))); reserve(RI[1])
    # ---- fronts, not backs, on every shore the rider looks at over the water
    n['shores'] = 0; done = unary_union([g.buffer(3) for g in land.SMALL])
    for i, l in enumerate(shore(unary_union([land.VENICE, land.DORSO, land.MURANO]).difference(land.WATER).boundary.difference(done), ROAD.buffer(230))):
        q = list(l.simplify(.8).coords)
        for a, b_ in zip(q, q[1:]):
            if math.dist(a, b_) < 9: continue
            u = N8((b_[0] - a[0], b_[1] - a[1])); mx, my = (a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2
            for sd in (1, -1):
                f = sd * np.array((u[1], -u[0]))      # out over the water
                if not land.TOWNS.contains(Point(mx + f[0] * 3, my + f[1] * 3)) and land.TOWNS.contains(Point(mx - f[0] * 3, my - f[1] * 3)): P_ = [tuple(np.array(v) - f * 2.6) for v in (a, b_)]; n['shores'] += row(P_, sd, PAL if i % 2 else MIX, RED_, SZ, seed=90 + i, wet=.06, road=14)
    n['roofs'] = fill(SZ)
    print('  houses', n, 'in all', len(ITEMS)); return ITEMS


def fill(SZ):
    k = 0; rr = random.Random(77); near = ROAD.buffer(98), ROAD.buffer(54)
    for poly, names, cols in ((land.VENICE, ['ve_m2', 've_m4', 've_m1', 've_m3'], RED_), (land.DORSO, ['ve_m1', 've_m2', 've_m3'], RED_), (land.MURANO, ['ve_h1', 've_h4', 've_m3'], RED_), (land.BURANO, ['bu_a', 'bu_d', 'bu_g', 'bu_b'], BRIGHT)):
        x0, y0, x1, y1 = poly.bounds; st = 9 if names[0][0] == 'b' else 15
        for y in np.arange(y0, y1, st):
            for x in np.arange(x0, x1, st):
                p = np.array((x + rr.uniform(-2, 2), y + rr.uniform(-2, 2)))
                if not near[names[0][0] == 'b'].contains(Point(*p)): continue
                m = find(*p); u = way(m); a = math.atan2(u[1], u[0]) + rr.choice((0, math.pi / 2, math.pi)); f = np.array((math.cos(a), math.sin(a))); d = ROAD.distance(Point(*p))
                if names[0][:4] == 've_m' and d > 90 and rr.random() < .2: continue
                for q in ((rr.sample(['ve_h1', 've_h4', 've_h5', 've_h3'], 4) if names[0][:4] == 've_m' and d < 48 else []) + rr.sample(names, len(names))):
                    g = foot(p, f, *SZ[q])
                    if clear(g, 17, .002): put(q, p, f, paint=rr.choice(cols)); G.add(g); k += 1; break
    return k


def apply(S_, api):
    from .way import scene_xz
    T = S_.setdefault('street', {'name': 'City houses', 'kit': 'models/venice/city.json', 'kits': ['models/venice/lagoon.json', 'models/venice/ways.json'], 'fade': True, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}); lay(); api['put'], api['beside'] = put, beside
    W = json.load(open(os.path.join(plan.ROOT, 'tools/venice/pieces.json')))
    for n, p in W.items(): put(n, p, (0, 1), y=0)
    from . import life
    life.stand(api)
    for q in ITEMS: x, z = scene_xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': api['m'](q['m']), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [x, z], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    P = S_['avenue']['stretches'] = []; m = api['m']; END_ = api['END']
    for a, b, l, r in walks(): P.append({'fromM': m(a) if a else 0, 'toM': min(END_, m(b)), 'left': 3.6, 'right': 3.6, 'walkL': l, 'walkR': r, 'beyond': 'none'})
    print('  things', len(T['items']))


def walks():
    """the pavements' widths, left and right, by stretch"""
    W = [(0, END + 9, 5.25, 5.25)]
    def cut(a, b, l, r):
        nonlocal W; o = []
        for x, y, p, q in W:
            if y <= a or x >= b: o.append((x, y, p, q)); continue
            if x < a: o.append((x, a, p, q))
            o.append((max(x, a), min(y, b), l if l is not None else p, r if r is not None else q))
            if y > b: o.append((b, y, p, q))
        W = o
    k = lambda v: 5 * round(v / 5)
    for a, b, sd in land.QUAYS: cut(k(a), k(b), *((land.EDGE - 4.2, None) if sd < 0 else (None, land.EDGE - 4.2)))
    cut(k(land.LEAVE - 20), k(land.G0), 2.35, 1.35); cut(k(land.G1), k(land.GI), 2.35, 1.35); cut(k(land.H_GI), k(land.H1), 2.35, 1.35); cut(k(land.H0), k(land.BACK + 20), 2.35, 1.35); cut(15070, 15325, 2.45, 2.45); cut(k(land.GI + 10), 8290, None, 2.1); cut(10700, k(land.H_GI - 8), None, 2.1)
    for b in BR: cut(k(b['m'] - reach(b)), k(b['m'] + reach(b)), 1.25 if b['kind'] != 'causeway' else 1.25, 1.25)
    cut(k(find(X0 - 12, PY, 15000)), END + 9, 0, 0); cut(0, 20, 0, 0); return sorted(W)      # (the first metres too: the street's end takes its shape from its beginning)
