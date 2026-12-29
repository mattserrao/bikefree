"""Where everything stands, and the city's neon set down with it. Metres are the ride's own (rd.py); + is right of the road. [lasvegas, 28 Dec 2026]"""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from circuit import parts
from . import forms, plan, rd
from . import canyon, grand, relics, resorts, resorts2, sights, things      # noqa: F401 (their sizes: forms.SIZE)
from .rd import END, at, find, height, off, right, way
from .ways import chapter
_J = lambda n: json.load(open(os.path.join(plan.ROOT, 'tools/lasvegas', n)))
ITEMS, STROKES, POOLS, SEATS, COL, PLAZA, WALLS = [], [], [], [], [], [], []; R = random.Random(1955)
colour = lambda c: COL.index(c) if c in COL else (COL.append(c), len(COL) - 1)[1]
NEON = _J('neon.json'); PIECE = _J('pieces.json'); SIZE = forms.SIZE
BACK, LIGHT, SANDS, STRIP, CORNER, HARMON, HOME = 560, 1424, 2110, 3066, 5030, 5165, 5930
G0 = np.array(plan.GLOBE); LANTERN = G0 + np.array((0, 0))
RESORTS = [('lv_rocket', 3172, 1, 23, 1), ('lv_steamer', 3262, -1, 25, 1.2), ('lv_jukebox', 3428, 1, 25, 1.25), ('hc_laguna', 3441, -1, 24, 1), ('lv_glasshouse', 3590, -1, 25, 1.12), ('hc_aurelia', 3700, 1, 29, 1), ('lv_ice', 3930, -1, 26, 1.2), ('hc_miravalle', 4343, 1, 66, 1.4), ('lv_oasis', 4164, -1, 25, 1.05), ('hc_lumiere', 4341, -1, 22, 1), ('lv_musicbox', 4540, -1, 25, 1.3), ('hc_boroughs', 4790, 1, 24.5, 1), ('hc_lionheart', 4758, -1, 22, 1)]
SIGNS = [('rocket', 3106, 1), ('steamer', 3190, -1), ('jukebox', 3350, 1), ('laguna', 3390, -1), ('glasshouse', 3514, -1), ('aurelia', 3618, 1), ('ice', 3858, -1), ('miravalle', 4076, 1), ('oasis', 4094, -1), ('lumiere', 4284, -1), ('musicbox', 4466, -1), ('boroughs', 4714, 1), ('lionheart', 4696, -1)]
# the canyon: podiums shoulder to shoulder behind the crowd (what, metre, side, the show on its wall, its colours), the giants behind them (what, metre, how far out)
PODS = [('cn_arcade', 3100, 1), ('cn_theatre', 3246, 1), ('cn_screen', 3271, 1, 'road', '#ff5a8c', '#4a7cff', 1), ('cn_porte', 3296, 1), ('cn_arcade', 3320.5, 1), ('cn_porte', 3083, -1), ('cn_screen', 3108, -1, 'sun', '#ff4f7c', '#5a48d8'), ('cn_theatre', 3133, -1), ('cn_garden', 3158.5, -1)]
# where nothing stands yet, the row is closed with these in turn, each stretched a little so that they meet (side, from, to)
GAPS = [(-1, 3340, 3394), (-1, 3486, 3520), (-1, 3660, 3862), (-1, 3998, 4099), (-1, 4229, 4288), (-1, 4394, 4469), (-1, 4611, 4695), (-1, 4821, 5010), (1, 3503, 3624), (1, 3776, 4090), (1, 4600, 4718), (1, 4862, 5016)]
CYCLE = {1: ['cn_diner', 'cn_porte', 'cn_screen', 'cn_theatre', 'cn_arcade', 'cn_garden', 'cn_theatre', 'cn_porte', 'cn_arcade', 'cn_screen', 'cn_theatre'], -1: ['cn_theatre', 'cn_diner', 'cn_arcade', 'cn_screen', 'cn_porte', 'cn_theatre', 'cn_garden', 'cn_arcade', 'cn_theatre', 'cn_screen', 'cn_porte']}
PLAYS = [('bloom', '#ff5aa8', '#ffb040'), ('disc', '#46e0d8', '#ff70b0'), ('wave', '#ffb040', '#ff4f8c'), ('stars', '#7a5cff', '#1c2c6c'), ('bloom', '#46d8ff', '#b070ff'), ('road', '#ff9a40', '#30a0d8'), ('disc', '#ffc850', '#8c5cff'), ('wave', '#46e0e0', '#7a5cff')]
GIANTS = [('cn_steps1', 3222, 66), ('cn_steps2', 3118, 82), ('cn_curve2', 3334, 70), ('cn_wings2', 3440, 92), ('cn_wings1', 3112, -50), ('cn_curve1', 3258, -66), ('cn_rocket', 3362, -57)]
TALL = ['cn_curve2', 'cn_steps3', 'cn_wings3', 'cn_curve3', 'cn_steps2', 'cn_wings1', 'cn_curve1', 'cn_steps1', 'cn_wings2']      # (what rises behind the rest, in turn)
# the garden of old signs along Harmon Avenue (what, metre, how far out)
RELICS = [('nevada', 5226, 17), ('boot', 5238, -16), ('star', 5312, 17), ('heart', 5296, -17), ('arrow', 5366, 16), ('moon', 5352, -17), ('sun', 5426, 19), ('rooms', 5410, -15), ('coffee', 5484, 16), ('shoe', 5468, -17), ('cactus', 5540, 15.5), ('hat', 5528, -18), ('atom', 5596, 16), ('boot', 5700, 16), ('nevada', 5590, -18), ('heart', 5762, 17), ('sun', 5650, -20), ('coffee', 5712, -16), ('star', 5768, -18), ('arrow', 5824, 16), ('moon', 5872, 17), ('rooms', 5826, -15), ('cactus', 5884, -16)]
BRIDGES = [(3345, 0), (3648, 1), (4058, 2), (4618, 3)]; CLOSED = (3040, 5030)      # (from, to: where the canyon stands)
E2 = 2 * END
def comes_on(m): return 3425 + .36 * (m - 3060) if CLOSED[0] < m < 5170 else m      # (on the first lap the Strip lights up ahead of the rider, nearly three times as fast as he rides)
LAKE = (4096, 4590, 13, 50)      # from, to, near and far shore (m right of the road)


def rect(p, f, W, D, grow=0): f = np.array(f, float) / np.hypot(*f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
TAKEN, OPEN = [], []      # (what stands already; where nothing tall may stand, because a sight is looked at across it)
def free(g, road=7.4): return rd.ROAD.distance(g) > road and not any(g.intersects(q) for q in TAKEN)
def put(asset, p, f=(0, 1), y=None, own=None, scale=1, wall=(), **o):
    """asset at the map place p, its front looking along f (east, north), its foot y over the sea; own: the lap metre at which the rider meets it (its neon comes on ahead of him there, from the lap its stage says)"""
    m = find(*p); y = height(m) + .10 if y is None else y; f = np.array(f, float) / np.hypot(*f); yaw = math.atan2(-f[0], f[1]); X, Z = rd.xz(*p); c, n = math.cos(yaw), math.sin(yaw); own = m if own is None else own
    ITEMS.append({'asset': asset, 'atM': round(m, 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(X, 2), round(Z, 2)], 'yaw': round(math.degrees(yaw), 1), 'y': round(y, 2), 'foot': False, **({'scale': round(scale, 3)} if scale != 1 else {}), **o}); ph = R.random()
    for x, h, z, sw, sh, show, c1, c2, you in canyon.SCREENS.get(asset, ()): show, c1, c2, you = (*wall, *(show, c1, c2, you)[len(wall):]) if wall else (show, c1, c2, you); q = p + scale * (np.array((f[1], -f[0])) * -x - f * z); la, lo = plan.ll(*q); WALLS.append({'lat': round(float(la), 7), 'lon': round(float(lo), 7), 'y': round(y + scale * h, 2), 'faceDeg': round(math.degrees(math.atan2(*f)) % 360, 1), 'w': sw * scale, 'h': sh * scale, 'show': show, 'color': c1, 'color2': c2, 'onM': round(comes_on(own)), **({'youM': round(2 * END + 2600)} if you else {})})
    for kind, col, prog, p0, pm, w, gap, pw, P, stage in NEON.get(asset, ()): STROKES.append((kind, colour(col), prog, p0 + (ph if prog == 4 else 0), pm, stage * END + own if stage else comes_on(own), w * scale, gap, pw, [(X + scale * (x * c + z * n), y + scale * h, Z + scale * (-x * n + z * c)) for x, h, z in P]))
def beside(asset, m, d, face='road', turn=0, **o):
    u = way(m); r = right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); put(asset, off(m, d), f, o.pop('y', height(m) + .16), **o); return off(m, d), f
def block(asset, m, d, grow=2, face='road', **o): p, f = beside(asset, m, d, face, y=height(m) + .1, **o); k = o.get('scale', 1); TAKEN.append(rect(p, f, SIZE[asset][0] * k, SIZE[asset][1] * k, grow))
def pool(p, r, col, k): la, lo = plan.ll(*p); POOLS.append({'lat': round(float(la), 7), 'lon': round(float(lo), 7), 'r': r, 'color': col, 'p': k})      # (by its place on the map: x and z are not read)
STAND = [0]
def stands(a, b, d):
    """covered stands in a row; each row is a crowd of its own"""
    n = 0; m = a + 6; STAND[0] += 1
    while m < b - 5:
        p, f = off(m, d), -right(m) * np.sign(d); g = rect(p, f, 12, 8.6)
        if not free(g, 6.6): m += 3; continue
        put('ct_stand', p, f, height(m)); TAKEN.append(g); n += 1; t = np.array((-f[1], f[0]))
        for x, yy, z, r in parts.seats(R): q = p - t * x - f * z; X, Z = rd.xz(*q); SEATS.append((X, Z, height(m) + yy, math.atan2(f[0], -f[1]), r / 9, STAND[0]))
        m += 12.15
    return n


def lay():
    if ITEMS: return
    n = {}
    for a, p in PIECE['at'].items(): put(a, p, (0, 1), 0)
    for kind, col, prog, p0, pm, w, gap, pw, P, m in PIECE['neon']: STROKES.append((kind, colour(col), prog, p0, pm, 0, w, gap, pw, [(*(q := rd.xz(x, y))[:1], h, q[1]) for x, y, h in P]))
    # ---- the great sights and the resorts first: what they need stays free
    put('gl_lantern', LANTERN, (0, 1), height(1950) + .1, own=300, scale=1.28); TAKEN.append(Point(*LANTERN).buffer(62)); pool(LANTERN, 130, '#ffb870', 1.0)
    beside('gl_corner', 5062, 17, 'back', y=height(5062) + .1); TAKEN.append(Point(*off(5062, 17)).buffer(7)); pool(off(5062, 6), 34, '#ffc878', .8)
    for a, m, sd in SIGNS: beside('sg_' + a, m, sd * 12.6, 'back', y=height(m) + .1); TAKEN.append(Point(*off(m, sd * 12.6)).buffer(4.5)); TAKEN.append(rd.strip(m - 46, m - 3, *sorted((sd * 9.6, sd * 15.5))))      # (nothing tall before a sign)
    TAKEN.append(rd.strip(LAKE[0] - 4, LAKE[1] + 4, 10, LAKE[3] + 3))
    TINT = dict(laguna=('#ffc0a0', '#ffd890'), aurelia=('#ffe0b0', '#ffc890'), miravalle=('#90e0ff', '#c8e8ff'), lumiere=('#ffc070', '#ffd8a0'), boroughs=('#ff9a88', '#ffd090'), lionheart=('#ffd0b0', '#a8b8ff'), rocket=('#7fe8e0', '#ff9a80'), steamer=('#ffd08a', '#ff8070'), jukebox=('#ff6aa8', '#ffb060'), glasshouse=('#a8ff9a', '#ff9ac8'), mountain=('#ffa050', '#ff7848'), ice=('#9adcff', '#c8d8ff'), geode=('#c88cff', '#ff8ce0'), oasis=('#7ff0e0', '#a8f0a0'), musicbox=('#ff80b0', '#ffd080'), kites=('#90b0ff', '#ffb0a0'))
    for a, m, sd, d, *k in RESORTS:
        k = k[0] if k else 1; block(a, m, sd * d, scale=k); W = SIZE[a][0] * k; a = a[3:]; TAKEN.append(rd.strip(m - W * .30, m + W * .30, *sorted((sd * 9.6, sd * d))))      # (the front itself stays open to the road)
        if a != 'miravalle': [pool(off(m + e, sd * (d - 9)), 19, TINT[a][k % 2], .95) for k, e in enumerate(np.linspace(-W * .42, W * .42, 5))]
        else: [pool(off(m + e, 60), 26, TINT[a][k % 2], .9) for k, e in enumerate((-60, -30, 0, 30, 60))]
    # ---- the canyon
    for a, m, d in GIANTS: block(a, m, d, 0); pool(off(m, d * .8), 40, ('#ffb870', '#ff90b0')[int(m) % 2], .9)
    p = off(3764, -84); put('hc_wheel', p, -way(3764), height(3764) + .1); TAKEN.append(rect(p, -way(3764), 60, 18, 2)); OPEN.append(rd.strip(3764 - 330, 3764, -150, -20)); pool(p, 40, '#b090ff', .9)
    p = off(3905, 74); put('hc_lookout', p, -right(3905), height(3905) + .1); TAKEN.append(Point(*p).buffer(20)); pool(p, 30, '#ff90b0', .9)
    p = at(5030) + way(4980) * 66; put('hc_nile', p, -way(4980), height(5030) + .1, own=4900); TAKEN.append(rect(p, -way(4980), 122, 124, 4)); [pool(p - way(4980) * r, 26, '#ffc070', 1.0) for r in (-8, 14)]
    AUTO = []; plays = 0; turnof = {}
    def kind(a, m):      # (of its variants, the one whose like stands farthest away)
        N = {'cn_theatre': 9, 'cn_porte': 5}.get(a)
        if not N: return a
        U = turnof.setdefault(a, []); k = max(range(N), key=lambda k: (min([abs(m - x) for v, x in U if v == k] or [9e3]), -k)); U.append((k, m)); return f'{a}{k}'
    for sd, a, b in GAPS:
        c = CYCLE[sd]; k = max(1, round((b - a) / 25.5)); w = (b - a) / k
        for j in range(k):
            n['pods'] = n.get('pods', 0) + 1; q = c[(n['pods'] * 1 + (3 if sd > 0 else 0)) % len(c)]; q = c[(n['pods'] + 4) % len(c)] if AUTO and AUTO[-1][0] == q else q; AUTO.append((q, a + w * (j + .5), sd, w / SIZE[q if q in SIZE else q + '0'][0], *(PLAYS[(plays := plays + 1) % len(PLAYS)] if q == 'cn_screen' else ())))
    for i, (a, m, sd, k, *wall) in enumerate([(a, m, sd, 1, *w) for a, m, sd, *w in PODS] + AUTO):
        base = a; a = kind(a, m); block(a, m, sd * 20, 0, wall=wall, scale=k); c = {'cn_theatre': '#ff9a68', 'cn_porte': '#ffd080', 'cn_arcade': '#ffb878', 'cn_screen': (wall or ['', '#80c0ff'])[1], 'cn_theatre0': '#ff9a68', 'cn_theatre1': '#ff90b8', 'cn_theatre2': '#ff90b8', 'cn_garden': '#ffc8a0', 'cn_diner': '#ff90b8'}[base]; pool(off(m, sd * 14), 17, c, 1.1); pool(off(m + 8, sd * 11), 11, c, .55)
        for _ in range(7):
            q = off(m + R.uniform(-11, 11), sd * R.uniform(10.6, 17.4)); X, Z = rd.xz(*q); h = way(m) * R.choice((-1, 1)) + right(m) * sd * R.uniform(-.6, .9); PLAZA.append({'x': round(X, 2), 'z': round(Z, 2), 'y': round(height(m) + .1, 2), 'yaw': round(math.atan2(h[0], -h[1]), 2), 'clip': R.choice(['idle', 'look', 'chat', 'cheer'])})
        if base == 'cn_porte':
            for e, k in ((-7.6, 'cn_taxi'), (-1.8, R.choice(['cn_taxi2', 'cn_convert'])), (6.2, 'cn_limo')): beside(k, m + e, sd * 14.6, 'road', y=height(m) + .1); TAKEN.append(rect(off(m + e, sd * 14.6), -right(m) * sd, 6, 2, .4))
    for row, (d0, step, need) in enumerate(((62, 34, 24), (128, 60, 60), (210, 80, 100))):      # (the giants behind, wherever one fits; each row farther out)
        for sd in (-1, 1):
            m = 3480 + 20 * row; last = None
            while m < 5010:
                k = TALL[(n.get('giants', 0) * 4 + row) % len(TALL)]; k = TALL[(TALL.index(k) + 1) % len(TALL)] if k == last else k; d = d0 + (0, 14, 6)[n.get('giants', 0) % 3]; p, f = off(m, sd * d), -right(m) * sd; g = rect(p, f, *SIZE[k], 0)
                if free(g, need) and not any(g.intersects(q) for q in OPEN): put(k, p, f, height(m) + .1, own=m); TAKEN.append(g); n['giants'] = n.get('giants', 0) + 1; last = k; pool(off(m, sd * d * .85), 40, ('#ffb870', '#ff90b0', '#a8b8ff')[n['giants'] % 3], .8); m += step + 60
                else: m += 12
    for a, deg, r, *wall in (('cn_theatre0', 279, 41), ('cn_screen', 317, 40, 'wave', '#ff5aa0', '#46d8f0'), ('cn_garden', 354, 43)):      # (the turn onto the Strip: what stands straight ahead, and round the outside of the bend)
        c = at(3060) + (0, -4); p = c + r * np.array((math.sin(math.radians(deg)), math.cos(math.radians(deg)))); put(a, p, c - p, height(3060) + .1, own=3060, wall=wall); TAKEN.append(rect(p, c - p, *SIZE[a])); pool(p + (c - p) * .16, 18, '#ffb080', 1.0); pool(p + (c - p) * .4, 14, '#ff90b0', .7)
    put('cn_end', off(3083, -30, -13.1), -way(3083), height(3070) + .1, own=3020, scale=1.03); pool(off(3083, -30, -19), 16, '#ff80c0', 1.0)
    W0 = off(60, 0) + 58 * np.array((math.sin(math.radians(332)), math.cos(math.radians(332)))); wf = np.array((math.sin(math.radians(156)), math.cos(math.radians(156)))); put('cn_welcome', W0, wf, height(100) + .1, own=0, scale=1.75); TAKEN.append(rect(W0, wf, 18, 5, 2)); TAKEN.append(Polygon([tuple(W0), tuple(off(60, -10)), tuple(off(0, -10))]).buffer(5)); pool(W0 + wf * 7, 20, '#ffe0a0', 1.1)      # (in the square: the first thing one sees at the start, and in front of the skyline at the finish)
    for m, kind in BRIDGES:
        [TAKEN.append(rd.strip(m - 64, m - 3, *sorted((s * 9.6, s * 13)))) for s in (-1, 1)]
        beside(f'cn_bridge{kind}', m, 0, 'back', y=height(m)); [TAKEN.append(rect(off(m, s * 18), way(m), 6, 8, 1)) for s in (-1, 1)]; pool(at(m), 15, '#ffb8d8', .8)
        for _ in range(26): e, d = R.uniform(-1.9, 1.9), R.uniform(-14.5, 14.5); q = off(m + e, d); X, Z = rd.xz(*q); h = -way(m) if e < 0 else way(m); h = h if abs(e) > .9 else right(m) * R.choice((-1, 1)); PLAZA.append({'x': round(X, 2), 'z': round(Z, 2), 'y': round(height(m) + 7.32, 2), 'yaw': round(math.atan2(h[0], -h[1]) + R.uniform(-.4, .4), 2), 'clip': R.choice(['cheer', 'cheer', 'look', 'idle'])})
    for sd, m0, m1 in ((1, 5046, 5176), (-1, 5040, 5180)):      # (the corner: fronts wherever the bends leave room)
        m = m0; j = 0
        while m < m1:
            q = ('cn_porte1', 'cn_theatre3', 'cn_arcade', 'cn_theatre4', 'cn_diner', 'cn_garden')[(j + (2 if sd > 0 else 0)) % 6]; q = {'cn_theatre3': 'cn_theatre5', 'cn_theatre4': 'cn_theatre8'}.get(q, q) if sd > 0 else q; p, f = off(m, sd * 21), -right(m) * sd; g = rect(p, f, *SIZE[q], 0)
            if free(g, 15): put(q, p, f, height(m) + .1, own=m); TAKEN.append(g); n['corner'] = n.get('corner', 0) + 1; j += 1; pool(p + f * 5, 17, '#ffc080', 1.0); m += 24
            else: m += 3
    OPEN.append(Polygon([tuple(off(560, 8)), tuple(LANTERN + (-64, 20)), tuple(LANTERN + (64, 20)), tuple(off(1420, 16)), tuple(off(900, 14))])); OPEN.append(rd.strip(1430, 1700, 6, 24))      # (from Backstage; and where the camera swings out on the right)
    OPEN.append(Polygon([tuple(off(m, -6)) for m in np.arange(1436, 1690, 10)] + [tuple(LANTERN)])); OPEN.append(Polygon([tuple(off(m, -6)) for m in np.arange(2094, 2250, 10)] + [tuple(LANTERN)])); OPEN.append(Polygon([tuple(off(m, -6)) for m in np.arange(1880, 1980, 10)] + [tuple(LANTERN)]))
    # ---- the start: garages on the right, stands before and after, the left open to the skyline
    for i in range(25): m = END - 236 + 9 * i; block(f'ct_pit{i % 4}', m, 13.5, 0); PLAZA.extend({'x': (q := rd.xz(*off(m + e, dd)))[0], 'z': q[1], 'y': round(height(m) + .16, 2), 'yaw': round(math.atan2(-right(m)[0], right(m)[1]) + R.uniform(-.8, .8), 2), 'clip': R.choice(['cheer', 'idle', 'chat', 'look'])} for e, dd in ((R.uniform(-3.4, -1), 12.6), (R.uniform(1, 3.4), 12.2)) if R.random() < .75)
    block('ct_gantry', 0, 0, 0, 'back'); TAKEN.pop(); n['stands'] = stands(5936, 6090, -9.4) + stands(18, 108, 9.6) + stands(196, 262, 9.6) + stands(400, 520, 9.6) + stands(1560, 1680, 9.6) + stands(1700, 1790, 9.6) + stands(2872, 3036, -9.6) + stands(2980, 3056, 9.6) + stands(4936, 5012, -9.6)
    # ---- the square by the finish: beds of light, palms, people, and an arc of stands that looks back at the line; over it the lantern and the skyline stay open
    F0 = off(60, 0); br = lambda deg, r: F0 + r * np.array((math.sin(math.radians(deg)), math.cos(math.radians(deg)))); y0 = height(100) + .12; STAND[0] += 1
    OPEN.append(Polygon([tuple(br(290, 40)), tuple(br(300, 330)), tuple(br(303, 900)), tuple(LANTERN + (-90, 0)), tuple(LANTERN + (90, 0)), tuple(br(2, 560)), tuple(br(10, 300)), tuple(br(24, 60))]))
    for a in (276, 287.5, 299, 310.5, 322, 333.5, 11, 22.5):
        p, f = br(a, 66), F0 - br(a, 66); g = rect(p, f, 12, 8.6)
        if not free(g, 9): continue
        n['square'] = n.get('square', 0) + 1; f = f / np.hypot(*f); put('ct_stand', p, f, y0); TAKEN.append(g); t = np.array((-f[1], f[0]))
        for x, yy, z, r in parts.seats(R): q = p - t * x - f * z; X, Z = rd.xz(*q); SEATS.append((X, Z, y0 + yy, math.atan2(f[0], -f[1]), r / 9, STAND[0]))
    AX = math.degrees(math.atan2(*(LANTERN - F0))); ax = np.array((math.sin(math.radians(AX)), math.cos(math.radians(AX)))); sx = np.array((ax[1], -ax[0])); TAKEN.append(Polygon([tuple(F0 + ax * r + sx * d) for r, d in ((30, -4), (1100, -4), (1100, 4), (30, 4))]))      # (an avenue of light towards the great lantern)
    for i, r in enumerate(range(44, 1090, 15 if False else 18)):
        for s_ in (-1, 1): p = F0 + ax * r + sx * s_ * (8.5 + r * .012); g = Point(*p).buffer(1.2); free(g, 10) and (put('gd_star' if i % 2 else 'tr_date', p, F0 - p, y0, own=0, scale=(.62 if i % 2 else .7) * (1 + r / 700)), TAKEN.append(g))
        p = F0 + ax * r; r % 2 == 0 and pool(p, 17, ('#ffb060', '#ff80b0')[i // 2 % 2], .9)
    for a, r in ((280, 34), (300, 40), (320, 31), (335, 44), (8, 40), (290, 52), (326, 50), (268, 48)):
        p = br(a, r); g = Point(*p).buffer(6); free(g, 11) and (put('gd_star', p, F0 - p, y0, own=0, scale=1.2), TAKEN.append(g), pool(p, 15, ('#ffb060', '#ff80b0', '#7fe0e0')[int(a) % 3], .9))
    [pool(br(a, 60), 20, '#ffc890', .9) for a in range(270, 385, 14)]
    for i in range(170):
        a, r = R.uniform(268, 384), 14 + 44 * R.random() ** .8; p = br(a, r); g = Point(*p).buffer(.5)
        if free(g, 10.5): f = F0 - p + np.array((R.uniform(-12, 12), R.uniform(-12, 12))); X, Z = rd.xz(*p); PLAZA.append({'x': round(X, 2), 'z': round(Z, 2), 'y': round(y0, 2), 'yaw': round(math.atan2(f[0], -f[1]), 2), 'clip': R.choice(['cheer', 'cheer', 'idle', 'look', 'chat'])})
    for i in range(60):      # (those who stand before the sign, for the picture at the end)
        a, r = R.uniform(306, 358), R.uniform(20, 52); p = br(a, r)
        if free(Point(*p).buffer(.5), 10.5) or r < 46 and rd.ROAD.distance(Point(*p)) > 11: f = (W0 - p) * R.choice((1, 1, -1)); X, Z = rd.xz(*p); PLAZA.append({'x': round(X, 2), 'z': round(Z, 2), 'y': round(y0, 2), 'yaw': round(math.atan2(f[0], -f[1]) + R.uniform(-.5, .5), 2), 'clip': R.choice(['cheer', 'cheer', 'look', 'chat'])})
    for i, a in enumerate((311, 319, 344, 352)): p = br(a, 47); g = Point(*p).buffer(5); not any(g.intersects(q) for q in TAKEN[-60:] if q.area < 60) and (put('hs_heap0' if False else 'gd_star', p, F0 - p, y0, own=0, scale=1.25), pool(p, 16, ('#ffb060', '#ff80b0', '#7fe0e0', '#ffd080')[i], 1.0))
    for a, r, c in ((312, 30, '#ffc890'), (326, 24, '#ffb0c8'), (340, 28, '#ffd8a0'), (354, 34, '#ffc890'), (330, 42, '#ffe0b0')): pool(br(a, r), 17, c, 1.1)
    TAKEN.append(rd.strip(34, 92, -30, -9.8))      # (nothing tall where the finish camera flies)
    # ---- Backstage: low things on the right, so that the lantern stands over them; the resorts' tall backs on the left
    for k, m, d in (('bk_motel', 640, 20), ('bk_dock', 700, 16), ('bk_dock', 842, 16), ('bk_motel', 906, 20), ('bk_dock', 1052, 16), ('bk_motel', 806, 26), ('bk_dock', 1106, 30), ('bk_motel', 1010, 34), ('bk_dock', 610, -22), ('bk_dock', 676, -22), ('bk_dock', 800, -22), ('bk_motel', 872, -26), ('bk_dock', 960, -22), ('bk_dock', 1086, -22), ('bk_motel', 1146, -26), ('bk_dock', 1240, -22), ('bk_dock', 1330, -22)): block(k, m, d); pool(off(m, d * .8), 17, '#ffc890', .75)
    block('bk_chapel', 1182, 15); pool(off(1182, 13), 14, '#ff90b8', .9)
    for k, m, d, t in (('bk_moon', 768, 13, 0), ('bk_palace', 990, 13, 0), ('bk_moon', 1390, -13, 0), ('bk_palace', 738, -14, 0)): beside(k, m, d, 'road', t, y=height(m) + .1); TAKEN.append(rect(off(m, d), -right(m) * np.sign(d), 18, 4, 1.5)); pool(off(m, d * .9), 13, '#ffd8a0', .7)
    for k, m, sd in (('sg_motel1', 616, 1), ('sg_motel3', 884, 1), ('sg_motel2', 1228, 1)): beside(k, m, sd * 11.6, 'back', y=height(m) + .1); TAKEN.append(rect(off(m, sd * 11.6), -way(m), 8, 3, 1)); pool(off(m, sd * 10), 13, '#ff9ab0', .7)
    # ---- arches over the road, lanterns on ropes, star beds round the great lantern
    for a, m in (('gl_gate', 3124), ('gl_cross', 5012), ('gl_cross', 5152), ('gl_garden', 1448)): beside(a, m, 0, 'back', y=height(m)); [TAKEN.append(Point(*off(m, s * 8.5)).buffer(2)) for s in (-1, 1)]; [pool(off(m, s * 5), 16, '#ffd090', .7) for s in (-1, 1)]
    for i, m in enumerate((1730, 1762, 1794, 1826, 1858, 1958, 1988, 2018, 2048)): beside(f'gl_orbit{i % 3}', m, 0, 'back', y=height(m)); [TAKEN.append(Point(*off(m, s * 12.4)).buffer(2)) for s in (-1, 1)]; pool(at(m), 17, ('#ffb060', '#b890ff', '#ffd070')[i % 3], .8)      # (the lantern's outer rings: one rides through them)
    for i, m in enumerate((1746, 1778, 1810, 1842, 1973, 2003, 2033, 2064)): beside('gl_garland', m, 0, 'back', y=height(m) + .1); [TAKEN.append(Point(*off(m, s * 8.3)).buffer(1)) for s in (-1, 1)]; pool(at(m), 13, ('#ffb060', '#ff8a70', '#c890ff')[i % 3], .6)
    for r_, n_ in ((86, 15), (106, 19), (128, 23), (149, 27), (170, 31)):
        for i in range(n_): a = 2 * math.pi * (i + .3 * (r_ // 20)) / n_; p = LANTERN + r_ * np.array((math.cos(a), math.sin(a))); g = Point(*p).buffer(5); free(g, 11) and (put('gd_star', p, -right(find(*p)), height(1950) + .05, scale=1.0 + .25 * (i % 2)), TAKEN.append(g), pool(p, 12, ('#ffb060', '#d890ff')[i % 2], .7))
    # ---- the monorail: beside Backstage, over the road at Sands Avenue
    for m in np.arange(572, 1400, 24): beside('bk_beam', m, -15.4, 'road', y=height(m)); TAKEN.append(Point(*off(m, -15.4)).buffer(1.6))
    A, B = off(2640, 60), off(2640, -60)
    for k in range(-3, 4):
        p = off(2640, 24 * k); put('bk_beam' if abs(k) > 0 else 'bk_span', p, way(2640), height(2640) - .2); TAKEN.append(Point(*p).buffer(1.8)) if k else None
    # ---- Sands Avenue: garden walls and hoardings that keep the Strip out of sight
    for sd in (-1, 1):
        for m in np.arange(2150, 3030, 12.06):
            p = off(m, sd * 13.2); g = rect(p, -right(m) * sd, 12, .6)
            if free(g, 9) and not 2628 < m < 2652: put(('sn_wall0', 'sn_wall1', 'sn_wall2', 'sn_wall1', 'sn_wall0', 'sn_wall2', 'sn_wall1')[(int(m // 12) * (3 if sd > 0 else 1)) % 7], p, -right(m) * sd, height(m)); TAKEN.append(g)
    # ---- side streets, shut off for the evening; the arcades across the lake
    n['streets'] = 0
    for m, sd in ((575, -1), (780, 1), (1100, 1), (1290, -1), (2330, 1), (2520, -1), (2760, 1), (5268, 1), (5735, 1)):
        for e in (0, 6, -6, 12, -12, 18, -18, 26):
            p, f = off(m + e, sd * 10.4), -right(m + e) * sd; g = rect(p, f, 11.5, 86)
            if rd.ROAD.distance(g) > 9.2 and not any(g.intersects(q) for q in TAKEN if q.area < 5e4): put('sd_road', p, f, height(m) + .06, own=m); TAKEN.append(g); n['streets'] += 1; [pool(off(m + e, sd * r), 13, '#ffd090', .8) for r in (24, 50, 74)]; break
    for m, sd in ((5268, 1), (5735, 1)): p = off(m, sd * 101); g = rect(p, -right(m) * sd, 34, 12); free(g, 30) and (put('bk_motel', p, -right(m) * sd, height(m) + .1), TAKEN.append(g), pool(off(m, sd * 92), 22, '#ffc890', 1.0))      # (a street leads to something)
    for i, m in enumerate((4133, 4180, 4467, 4514, 4561)): beside(f'lk_arcade{i % 2}', m, 57, 'road', y=height(m) + .1); TAKEN.append(rect(off(m, 57), -right(m), 44, 10, 1)); pool(off(m, 54), 22, ('#ff9ac0', '#8fe0f0')[i % 2], .9)
    # ---- Harmon Avenue: low houses behind desert gardens
    beside('hs_gate', 5186, 0, 'back', y=height(5186)); [TAKEN.append(Point(*off(5186, s * 8.5)).buffer(2)) for s in (-1, 1)]; [pool(off(5186, s * 5), 16, '#ffc880', .8) for s in (-1, 1)]
    GLOWS = {'nevada': '#ffb878', 'boot': '#ff9a78', 'star': '#90e0f0', 'heart': '#ff80b0', 'arrow': '#ffb060', 'moon': '#c8b0ff', 'sun': '#ff9050', 'rooms': '#ff90b8', 'coffee': '#ffc890', 'shoe': '#80f0e0', 'cactus': '#90f0a0', 'hat': '#f0a860', 'atom': '#90c8ff'}
    for a, m, d in RELICS:
        k = 'hs_' + a; sd = np.sign(d); beside(k, m, d, 'road' if a == 'nevada' else 'back', 0 if a == 'nevada' else -sd * 34, y=height(m) + .08); p = off(m, d); TAKEN.append(Point(*p).buffer(SIZE[k][0] / 2 + .6) if a != 'nevada' else rect(p, -right(m) * sd, 36, 7)); TAKEN.append(rd.strip(m - 44, m - 4, *sorted((sd * 9.6, d + sd * 3)))); pool(p, 26, GLOWS[a], 1.25); pool(off(m - 6, d * .62), 17, GLOWS[a], 1.1)
        for _ in range(4):      # (visitors, looking up at it)
            q = off(m - R.uniform(4, 11), sd * R.uniform(10.4, abs(d))); h = p - q; X, Z = rd.xz(*q); PLAZA.append({'x': round(X, 2), 'z': round(Z, 2), 'y': round(height(m) + .1, 2), 'yaw': round(math.atan2(h[0], -h[1]) + R.uniform(-.4, .4), 2), 'clip': R.choice(['look', 'look', 'cheer', 'chat'])})
    for k, m, d, r_, c in (('hm_dome', 5925, 26, 9.5, '#6078b0'),):
        p, f = beside(k, m, d, 'road', y=height(m) + .1); TAKEN.append(Point(*p).buffer(r_)); TAKEN.append(rd.strip(m - 40, m - 5, *sorted((np.sign(d) * 9.6, np.sign(d) * (abs(d) + 3))))); pool(p, 26, c, 1.0)
    # ---- behind it all, plain lit towers
    n['towers'] = 0; T = [f'bg_{i}' for i in range(1, 8)]; T2 = ['cn_curve2', 'cn_steps3', 'cn_wings3', 'cn_curve3', 'cn_steps2', 'cn_wings1', 'cn_curve1', 'cn_steps1', 'cn_wings2']
    for a, b, d0, d1, sd, gap, big in (*((*q, 1) for q in ((2170, 2960, 62, 100, 1, 104), (2150, 2600, 74, 130, -1, 110), (2690, 2960, 60, 110, -1, 110), (600, 1330, 84, 150, -1, 130), (5190, 5900, 210, 260, -1, 100), (5210, 5880, 230, 300, 1, 120), (5230, 5880, 330, 420, -1, 110))), *((*q, 0) for q in ((3090, 5020, 100, 190, 1, 44), (3090, 5010, 92, 230, -1, 40), (560, 1400, 62, 150, -1, 46), (1500, 2060, 48, 150, 1, 52), (560, 1240, 150, 330, 1, 48), (640, 1200, 60, 120, 1, 60), (2170, 3000, 60, 170, 1, 70), (2150, 2560, 70, 150, -1, 60), (20, 520, 45, 130, 1, 60), (5060, 5160, 40, 120, 1, 40)))):
        m = a
        while m < b:
            for _ in range(6):
                if CLOSED[0] < m < CLOSED[1]: break
                k = R.choice(T2 if big else T); d = R.uniform(d0, d1); p, f = off(m, sd * d), -right(m) * sd; g = rect(p, f, *SIZE[k], 6)
                if free(g, 34) and not any(g.intersects(q) for q in OPEN): put(k, p, f, height(m), own=0 if d > 60 else m); TAKEN.append(g); n['towers'] += 1; break
            m += gap * R.uniform(.7, 1.3)
    # ---- marshals, tyres, masts
    for m, sd in ((120, 1), (330, -1), (540, 1), (1010, 1), (1418, -1), (1700, 1), (1884, 1), (2070, 1), (2530, 1), (2820, 1), (3062, 1), (3650, 1), (4030, -1), (4700, -1), (5024, 1), (5480, 1), (5940, 1)): g = Point(*off(m, sd * 7.1)).buffer(1.0); beside('ct_post', m, sd * 7.3, 'road', y=height(m) + .16); TAKEN.append(g)
    for m0, sd in ((140, 1), (360, -1), (1428, -1), (1886, 1), (1928, -1), (2078, 1), (3074, 1), (5034, 1)): [beside('ct_tyres', m0 + e, sd * 6.75, 'road', y=height(m0) + .16) for e in (-6.4, -3.2, 0, 3.2, 6.4)]
    for m, d in ((60, 19.5), (230, 19.5), (460, 19.5), (1620, 19.5), (1750, 19.5), (2950, -19.6), (5010, -19.6), (5980, -19.5), (6060, -19.5)): beside('ct_mast', m, d, 'road', y=height(m))
    # ---- lamps: close together on the Strip, far apart where it is meant to be dark
    m = 14
    while m < END - 10:
        gap = 31 if STRIP < m < HARMON or m < BACK or m > HOME else 44 if m < SANDS else 40 if m < STRIP else 74
        for sd in (-1, 1) if gap == 31 else ((1,) if int(m) % 2 else (-1,)):
            p = off(m + (9 if sd > 0 else 0), sd * 8.9); free(Point(*p).buffer(.4), 7.6) and not (m < 3000 and any(q.contains(Point(*p)) for q in OPEN[1:])) and beside('st_lamp', m + (9 if sd > 0 else 0), sd * 8.9, 'along')
        m += gap
    for m, sd in ((3862, 1), (3900, 1), (4000, 1), (4040, 1), (3700, -1), (4120, -1), (4400, -1), (4440, -1), (4660, 1), (4690, -1), (4880, -1), (4920, 1), (4960, 1), (1000, 1), (1086, 1), (1110, 1), (1134, 1), (1000, -1), (1030, -1), (1200, -1), (1290, -1), (5060, -1), (5090, 1)): p = off(m, sd * 19); g = Point(*p).buffer(5); free(g, 11) and (put('gd_star', p, -right(m) * sd, own=m, scale=1.15), TAKEN.append(g), pool(p, 15, chapter(m)[4], .9))
    # ---- the night market: stalls where the pavement would be bare, their fronts to the road, people before them
    n['stalls'] = 0; last = None
    for a, b, sd, dd in ((250, 545, 1, (17, 27)), (425, 545, -1, (17, 26)), (930, 990, 1, (17,)), (1330, 1400, 1, (17,)), (6100, 6190, -1, (18,))):
        for d in dd:
            m = a + R.uniform(0, 9) + (6 if d > 25 else 0)
            while m < b:
                p, f = off(m, sd * d), -right(m) * sd; g = rect(p, f, 7, 4.5, 1.5)
                if free(g, 11) and R.random() < .78:
                    k = R.choice([q for q in range(6) if q != last]); last = k; put(f'gd_stall{k}', p, f, height(m) + .08, own=m); TAKEN.append(g); n['stalls'] += 1; pool(off(m, sd * (d - 2.5)), 9, '#ffc890', .8)
                    for _ in range(R.choice((2, 3, 4))):
                        q = off(m + R.uniform(-3, 3), sd * (d - R.uniform(1.8, 4.2))); h = p - q; X, Z = rd.xz(*q); PLAZA.append({'x': round(X, 2), 'z': round(Z, 2), 'y': round(height(m) + .1, 2), 'yaw': round(math.atan2(h[0], -h[1]) + R.uniform(-.7, .7), 2), 'clip': R.choice(['idle', 'look', 'chat'])})
                m += R.choice((9, 11, 16, 24))
    # ---- planted beds where a forecourt would lie bare, along the Strip and round the corner; desert planting elsewhere
    n['beds'] = 0; k = 0
    for a, b, D in ((5040, 5150, (16, 26)), (430, 550, (30,)), (5945, 6190, (28,))):
        for sd in (-1, 1):
            for d in D:
                m = a + R.uniform(0, 16)
                while m < b:
                    p, f = off(m, sd * d), -right(m) * sd; g = rect(p, f, 13, 2.6, 2.2)
                    if free(g, 13) and R.random() < .8: put(f'gd_bed{k % 3}', p, f, height(m) + .1, own=m, scale=R.uniform(.85, 1.1)); TAKEN.append(g); n['beds'] += 1; k += 1; k % 2 and pool(p, 12, ('#ffc070', '#ff90b8', '#90d8f0')[k % 3], .7)
                    m += R.choice((19, 25, 33))
    for a, b, D, K in ((560, 1410, (17, 25, 34, 46, 60), ['hm_agave', 'hm_joshua', 'hm_rock', 'hm_agave', 'hm_saguaro', 'gd_cactus']), (2130, 3040, (19, 28, 40, 55), ['hm_joshua', 'hm_agave', 'hm_rock'])):
        for sd in (-1, 1):
            for d in D:
                m = a + R.uniform(0, 12)
                while m < b:
                    p = off(m, sd * (d + R.uniform(-3, 3))); g = Point(*p).buffer(1.5); kk = R.choice(K)
                    if free(g, 10): put(kk, p, (R.uniform(-1, 1), R.uniform(-1, 1)), height(m) + .08, scale=R.uniform(.85, 1.3)); TAKEN.append(g)
                    m += R.choice((13, 18, 27))
    n['homes'] = 0      # (a quarter of low lit houses in the dark ground on both sides of the avenue, for the view from the finish)
    for i in range(150):
        a = R.choice((R.uniform(318, 350), R.uniform(355.5, 380))); r = R.uniform(170, 1000); p = br(a, r); f = F0 - p; g = rect(p, f, 22, 12, 7)
        if n['homes'] < 34 and free(g, 34) and np.hypot(*(p - LANTERN)) > 190: put('hm_house', p, f, height(find(*p)) + .1, own=0); TAKEN.append(g); n['homes'] += 1; pool(p + f / np.hypot(*f) * 6, 26, ('#ffc890', '#ffb070')[i % 2], 1.0)
    # ---- the garden's small things: heaps of letters, ropes of bulbs between them
    n['heaps'] = 0
    for sd in (-1, 1):
        for d in (12.2, 27, 40):
            m = 5196 + R.uniform(0, 20)
            while m < 5915:
                p, f = off(m, sd * d), -right(m) * sd; g = rect(p, f, 11, 5, .6)
                if free(g, 9.4): put(f"hs_heap{R.randrange(7)}", p, f, height(m) + .06, own=m, scale=R.uniform(.8, 1.15)); TAKEN.append(g); n['heaps'] += 1; pool(p, 12, ('#ffb878', '#ff90b8', '#90d8f0')[n['heaps'] % 3], .8)
                m += R.uniform(20, 38) * (1 if d < 20 else 1.8)
        for m in np.arange(5205, 5915, 24.6):
            p = off(m, sd * 23.5); g = LineString([tuple(off(m - 12, sd * 23.5)), tuple(off(m + 12, sd * 23.5))]).buffer(.5); free(g, 9) and (put('hs_string', p, -right(m) * sd, height(m) + .06, own=m), TAKEN.append(g), pool(p, 15, '#ffc890', .6))
    # ---- small finds
    beside('fi_wedding', 1206, 9.6, 'road', 8, y=height(1206) + .16, scale=1.5); beside('fi_magician', 3492, 11.2, 'road', -30, y=height(3486) + .12, scale=1.7); beside('fi_stilts', 3672, -11.2, 'road', 28, y=height(3664) + .12, scale=1.35); beside('fi_tortoise', 4010, -11.0, 'back', y=height(4016) + .12, scale=2.4)
    for m, sd, c in ((1206, 1, '#ffb0c8'), (3486, 1, '#ffe0a0'), (3664, -1, '#ffe0a0'), (4016, -1, '#d8f0ff')): pool(off(m, sd * 10), 10, c, 1.0); TAKEN.append(Point(*off(m, sd * 10)).buffer(5.5))
    # ---- palms and gardens, never in an even row; each stretch its own
    n['green'] = 0; S_ = [(4, 550, ['tr_fan', 'gd_cactus', 'tr_date'], (9, 16, 26), 1), (560, 1410, ['tr_fan', 'gd_cactus', 'hm_agave'], (17, 34, 52), 1), (1430, 2100, ['tr_date', 'tr_date', 'gd_cactus', 'hm_agave'], (5, 9, 15), 2), (2130, 3040, ['tr_fan', 'tr_fan', 'tr_date'], (7, 12, 24), 1), (3080, 5000, ['tr_fan', 'tr_fan', 'tr_date', 'gd_cactus', 'gd_cactus'], (7, 10, 15, 28), 1), (5200, 5920, ['hm_agave', 'hm_rock', 'hm_agave', 'hm_joshua', 'gd_cactus'], (9, 14, 22), 2), (5936, END - 6, ['tr_fan', 'gd_cactus'], (12, 18, 30), 1)]
    for a, b, K, gaps, rows in S_:
        for sd in (-1, 1):
            for r in range(rows):
                m = a + R.uniform(0, 8)
                while m < b:
                    k = R.choice(K); d = sd * ((10.2 + R.uniform(0, 1.4)) + 6.5 * r + (R.uniform(0, 4) if r else 0)); p = off(m, d)
                    if k[:2] == 'tr' and any(q.contains(Point(*p)) for q in OPEN): k = R.choice(['gd_cactus', 'hm_agave', 'hm_agave'])
                    if free(Point(*p).buffer(1.1 if k[:2] == 'tr' else 1.6), 9.2): put(k, p, (R.uniform(-1, 1), R.uniform(-1, 1)) if k[:2] != 'gd' else -right(m) * sd, height(m) + .1, scale=R.uniform(.84, 1.18)); TAKEN.append(Point(*p).buffer(.9)); n['green'] += 1
                    m += R.choice(gaps) * R.uniform(.75, 1.25)
    for i in range(26): a = 2.4 * i; p = LANTERN + (80 + 6 * (i % 3)) * np.array((math.cos(a), math.sin(a))); free(Point(*p).buffer(1), 10) and not any(q.contains(Point(*p)) for q in OPEN) and put('tr_date', p, (1, 0), height(1950) + .1, scale=R.uniform(.9, 1.15))
    # ---- the neon's colour on the road
    for m in np.arange(8, END - 6, 22):
        k = .30 if HARMON + 30 < m < HOME - 20 else .16 if m < STRIP - 20 else .42 if CLOSED[0] < m < CLOSED[1] else .34
        if k: pool(off(m, 5 if int(m / 22) % 2 else -5), 15, chapter(m)[4], k)
    print('  placed', n, 'seats', len(SEATS), 'in all', len(ITEMS))


def lights():
    """the city's neon -> models/lasvegas/lights.json (js/world/toolbox/city/show-lights.js)"""
    import gzip
    P = np.array([p for s in STROKES for p in s[9]]); o = [round(float(v)) for v in (P.min(0) + P.max(0)) / 2]; S = 40
    out = [[k, c, g, round(a % 1, 3), round(b, 4), round(on), round(w, 3), round(gap, 3), pw, [int(round((v - o[i]) * S)) for q in pts for i, v in enumerate(q)]] for k, c, g, a, b, on, w, gap, pw, pts in STROKES]
    f = os.path.join(plan.ROOT, 'models/lasvegas/lights.json'); json.dump({'format': 'bikefree-show-lights-1', 'note': "Las Vegas's neon: tools/lasvegas/city.py", 'o': o, 's': S, 'colors': COL, 'strokes': out}, open(f, 'w'), separators=(',', ':'))
    print('  neon strokes', len(out), 'zipped KB', len(gzip.compress(open(f, 'rb').read(), mtime=0)) // 1024)


def apply(S, api):
    lay(); lights(); S['street'] = {'name': 'City houses', 'shadow': {}, 'kit': 'models/lasvegas/city.json', 'kits': ['models/lasvegas/ways.json'], 'fade': .35, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': ITEMS}
    S['livingScreens'] = {'leadM': 380, 'power': 1, 'items': WALLS}
    S['searchLights'] = {'power': 1, 'items': [{**dict(zip(('lat', 'lon'), (round(float(v), 7) for v in plan.ll(*off(m, d))))), 'y': round(height(m) + h, 1), 'color': c, 'azDeg': a, 'tiltDeg': t, 'swingDeg': 13, 'seconds': s, 'highM': 560, 'onM': round(.6 * END)} for m, d, h, c, a, t, s in ((3118, 96, 126, '#dff0ff', 200, 26, 26), (3112, -80, 120, '#ffe8c8', 130, 24, 31), (3440, 122, 120, '#e8e4ff', 230, 25, 28), (3560, -80, 100, '#ffd8ec', 170, 28, 23), (3700, 80, 140, '#fff0d8', 215, 24, 33), (4010, -90, 100, '#d8ecff', 150, 27, 25), (4343, 96, 146, '#c8f0ff', 190, 26, 30), (4540, -70, 80, '#ffe0f0', 165, 28, 27), (4790, 70, 130, '#ffe8d0', 200, 25, 29))] + [{**dict(zip(('lat', 'lon'), (round(float(v), 7) for v in plan.ll(*(at(5030) + way(4980) * 128))))), 'y': round(height(5030) + 92, 1), 'color': c, 'azDeg': az, 'tiltDeg': ti, 'swingDeg': 2, 'seconds': 26 + i, 'highM': h, 'wideDeg': 1.5, 'onM': round(.45 * END)} for i, (az, ti, h, c) in enumerate(((0, 0, 900, '#fff0c8'), (90, 17, 620, '#ffd890'), (270, 17, 620, '#ffd890'), (90, 34, 420, '#ffc070'), (270, 34, 420, '#ffc070')))]}
    S['blackOut'] = {'spans': [[round(E2 + 3004), round(E2 + 3040)]], 'easeM': 7, 'backM': 5}      # (every light goes out before the last time down the Strip)
    S['showLights'] = {'file': 'models/lasvegas/lights.json', 'leadM': 380, 'moveM': [7600, 13000], 'off': .07, 'power': 1}
    S['cityBlocks'].update(dayGlass=True, lightSpots=POOLS)
    B = []; k = 0
    for g in sorted({q[5] for q in SEATS}):
        Q = [q[:5] for q in SEATS if q[5] == g]; X, Z = (sum(q[i] for q in Q) / len(Q) for i in (0, 1)); p = (float((X - rd._ox) / rd._sx), float((Z - rd._oz) / rd._sz)); n_ = f'models/lasvegas/crowd{g}.json'; k += parts.crowd_file(os.path.join(plan.ROOT, n_), Q, rd.xz(*p), "Everyone's place on one of Las Vegas's grandstands: tools/lasvegas/city.py"); la, lo = plan.ll(*p); B.append({'file': n_, 'lat': round(float(la), 7), 'lon': round(float(lo), 7)})
    S['bowlCrowd'] = {**B[0], 'more': B[1:], 'floodK': .5, 'yM': 0, 'shirts': ['#f6ecdc', '#e8743c', '#46b8b0', '#c83c78', '#f0c04c', '#4a6cb0', '#f4f1ea', '#8c5cc0'], 'paints': [['#e8743c', '#e8743c', '#f6ecdc']], 'roar': [[0, .6], [180, .3], [700, .12], [1600, .4], [2300, .15], [2950, .6], [3200, .7], [4000, .45], [5050, .7], [5400, .1], [6000, .6], [6201, .8]], 'nearM': 58, 'reachM': 380, 'thinM': 150}
    print('  things', len(ITEMS), 'on the stands', k)
