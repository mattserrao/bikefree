"""Where everything stands. Houses go up side by side along the streets, none on another, none in the road; painted boxes climb the slopes behind them; the sights have their own places. plan.py's map, the ride's own metres (rd.py). [guanajuato, 28 Dec 2026]"""
import importlib.util, json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import forms, houses, land, plan, rd, sights, things      # (sights, things: their models' names go into forms.THINGS)
from .land import BASILICA, MARKETHALL, THEATRE_, foot, surface
from .rd import K, CANDLE0, CANDLE1, END, LOOKOUT, MID0, MID1, ROAD, ROOF, SUNK, UNDER0, UNDER1, at, find, height, off, over, way
SIZE = forms.SIZE; T_ = .16; BASE = 2000.0; R = random.Random(1741); ITEMS = []
PAINT = ['#c65a38', '#d99a3a', '#b04450', '#4a7f8c', '#dcb450', '#7d4a68', '#6f9466', '#d8845f', '#ead9b8', '#a84e36', '#54779c', '#d8b48c', '#c98488', '#8aaca0', '#bd6c38', '#e6cfa0']
N8 = lambda v: np.array(v, float) / np.hypot(*v)
BIG = land.BIG
FR = list(houses.FRONTS); HI = list(houses.HILL)


def put(asset, p, f=(0, 1), y=None, **o):
    """asset at the map place p, its front looking along f (east, north), y over the sea (the town's ground if not said)"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': find(*p), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(surface(*p) if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y=None, turn=0, **o):
    u = way(m); r = rd.right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); put(asset, off(m, d), f, height(m) + T_ if y is None else y, **o)
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
G = Grid()
_ln = lambda M: LineString([tuple(at(m)) for m in M])
OPEN = _ln(np.arange(SUNK[0][1] - 30, SUNK[1][0] + 30, 2)).union(_ln(np.arange(SUNK[1][1] - 20, END + SUNK[0][0] + 40, 2))).union(_ln(np.arange(MID0, MID1 + 1, 2)))      # where the road lies open (over the sunk streets one may build)
dist_open = lambda g: OPEN.distance(g)


def row(P, sd, names, y=None, gap=.04, road=7.1, seed=0, step=1.5, ok=None, colours=PAINT, under=True):
    """houses wall to wall along the line P, fronts on it, looking to its right (sd 1) or left (-1)"""
    rr = random.Random(seed); ln = LineString(P); t, last, lc, n = 0.0, [], [], 0
    while t < ln.length - 5:
        pick = [q for q in names if q not in last[-3:]] or list(names); rr.shuffle(pick); done = False
        for a in sorted(pick, key=lambda q: SIZE[q][0] + t > ln.length + .5):
            W, D = SIZE[a]
            if t + W > ln.length + .8: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = N8(B - A); f = sd * np.array((u[1], -u[0])); bow = max([0] + [-float((np.array(ln.interpolate(t + W * k).coords[0]) - A) @ f) for k in (.25, .5, .75)]); p = (A + B) / 2 - f * (bow + .02); g = foot(p, f, W - .1, D)
            if G.hit(g) or dist_open(g) < road or g.intersects(land.LAKE) or (ok and not ok(a, p, f, g)): continue
            c = rr.choice([q for q in colours if q not in lc[-4:]]); h = y(p, f, W) if callable(y) else y if y is not None else height(find(*(p + f * 6))) + T_; put(a, p, f, h, paint=c); under and stand_on(a, p, f, g, h); G.add(g); last.append(a); lc.append(c); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n
def stand_on(a, p, f, g, h):      # a stone footing where the ground falls away under a house
    low = h - min(surface(*q) for q in list(g.exterior.coords)[:4])
    if low > 1.0: put(f"gb{a[1:]}{'s' if low < 4.6 else 'd'}", p, f, h)
def pts(a, b, d, step=3): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]


def slope(x, y): return np.array(((surface(x + 8, y) - surface(x - 8, y)) / 16, (surface(x, y + 8) - surface(x, y - 8)) / 16))
VIEW = Polygon([tuple(off(m, -8)) for m in range(LOOKOUT - 330, LOOKOUT + 30, 10)] + [tuple(off(m, -46)) for m in range(LOOKOUT + 20, LOOKOUT - 331, -10)]).buffer(0)      # (nothing tall right under the lookout's parapet)
ALLEYS = ((K(330), 1), (K(500), -1), (K(1930), 1), (K(2120), -1), (K(2430), 1), (K(2600), 1), (K(7180), -1), (K(7420), 1))      # metre, side
def lay():
    if ITEMS: return ITEMS
    n = {}
    for m, sd in ALLEYS:      # stepped alleys kept free between the houses
        p, f = off(m, sd * (7.0 if not K(2320) < m < K(2900) else 6.0)), -rd.right(m) * sd; g = foot(p, f, 4.5, 15); G.add(g); put('gs_callejon', p, f, y=height(m) + T_)
    for a, q, W, D, h in (('gs_basilica', BASILICA, 30 * BIG, 52 * BIG, 2021.0), ('gs_theatre', THEATRE_, 34, 40, 2020.85), ('gs_market', MARKETHALL, 62, 26, 2006.75)):
        G.add(foot(*q, W, D, 1))
        if a in forms.THINGS and a != 'gs_basilica': put(a, *q, y=h)      # (the basilica is lit from foot to tower as the rider comes out of the second tunnel, so it has a batch of its own: life.py 'lampRise')
    G.add(land.SQUARE.buffer(-1)); G.add(land.GARDEN); G.add(land.LAKE.buffer(6))
    # ---- the streets, wall to wall: round the square and past the theatre, the market street, the way up, the gardens' road
    n['centre'] = row(pts(K(10), K(620), -7.3), 1, FR, seed=1) + row(pts(16, K(640), 7.3), -1, FR, seed=2)
    n['cuts'] = 0
    for a, b in ((K(640), UNDER0 - 6), (MID0 + 4, MID1 - 4), (UNDER1 + 6, UNDER1 + 66), (SUNK[1][0], CANDLE0 - 6)):      # on the rims of the open cuts
        for sd in (-1, 1): n['cuts'] += row(pts(a, b, sd * 8.6), -sd, FR, seed=int(a) + sd, road=7.2, under=False, y=lambda p, f, W: height(find(*(p + f * 6))) + over(find(*(p + f * 6))) + .02)
    n['market'] = row(pts(UNDER1 + 68, K(2320), -7.3), 1, FR, seed=3) + row(pts(UNDER1 + 68, K(2320), 7.3), -1, FR, seed=4)
    n['climb'] = row(pts(K(2325), LOOKOUT - 340, 6.4), -1, FR[:4] + FR[5:9] + HI[:4], seed=5, road=5.9) + row(pts(K(2325), K(2620), -6.4), 1, FR[:4] + HI, seed=6, road=5.9)
    n['gardens'] = row(pts(K(7010), SUNK[1][0], -7.3), 1, FR + HI[:3], seed=7) + row(pts(K(7010), SUNK[1][0], 7.3), -1, FR + HI[:3], seed=8)
    n['villas'] = row(pts(K(5880), K(6990), -11), 1, FR[:9], seed=9, gap=13, road=9) + row(pts(K(5880), K(6990), 11), -1, FR[:9], seed=10, gap=15, road=9)
    n['walls'] = 0
    for sd in (-1, 1):      # garden walls from house to house among the villas
        for m in np.arange(K(5890), K(6990), 6.05):
            p, f = off(m, sd * 11.2), -rd.right(m) * sd; g = foot(p, f, 6.0, .8)
            if not G.hit(g, .9) and ROAD.distance(g) > 9 and abs(surface(*p) - height(m)) < 2.6: put('st_tapia', p, f, y=height(m) + .02, paint=PAINT[int(m) % len(PAINT)]); G.add(g); n['walls'] += 1
    n['green walls'] = 0
    for q in [q for q in ITEMS if q['asset'][:3] == 'gf_' and K(5870) < q['m'] < K(7000)]:      # bougainvillea up the side walls that look at who comes
        W, D = SIZE[q['asset']]; a = math.radians(q['yaw']); f = np.array((-math.sin(a), math.cos(a))); u = way(q['m']); s = np.array((-f[1], f[0])); s = s if s @ u < 0 else -s; p = np.array(q['p']) + s * (W / 2 + .06) - f * min(D * .5, 3.2)
        if (int(q['m']) % 3) and ROAD.distance(Point(*p)) > 8: put('st_buga', p, s, y=q['y'], foot=True); n['green walls'] += 1
    for m, d in ((K(3560), -13), (K(6720), 14)):
        p, f = off(m, d), -rd.right(m) * np.sign(d); g = foot(p, f, 16, 31, 1)
        if 'gs_church' in forms.THINGS and not G.hit(g) and ROAD.distance(g) > 7: put('gs_church', p, f, y=max(height(m) - .4, surface(*p))); G.add(g)
    if 'fe_panteon' in forms.THINGS:
        for m in (K(3560) - 27, K(3560) + 27):
            p, f = off(m, -15.5), rd.right(m); g = foot(p, f, 24, 13, 1)
            if not G.hit(g): put('fe_panteon', p, f, y=max(surface(*p), height(m) - .5) + .05, foot=True); G.add(g)
    n['look'] = row(pts(LOOKOUT - 334, LOOKOUT + 80, 13.5), -1, FR[:4] + FR[5:9], seed=23, gap=1.2, road=9)
    p, f = off(K(4250), -19), rd.right(K(4250)); g = foot(p, f, 34, 27, 1)
    if not G.hit(g): put('gs_mina', p, f, y=max(surface(*p), height(K(4250)) - .8)); G.add(g)
    n['ridge'] = row(pts(K(3380), K(4900), 27), -1, ['gh_2', 'gh_5', 'gh_3'], seed=21, gap=74, road=20) + row(pts(K(3700), K(4900), -40), 1, ['gh_5', 'gh_2', 'gh_3'], seed=22, gap=95, road=20)
    # ---- over the sunk streets: the street above them, houses on both sides of it
    n['above'] = 0
    for a, b in ((UNDER0 + 3, MID0 - 2), (MID1 + 2, UNDER1 - 3), (CANDLE0 + 3, CANDLE1 - 14)):
        for sd in (-1, 1): n['above'] += row(pts(a, b, sd * 3.9), -sd, FR + HI, seed=int(a) + 7 * sd, road=8, under=False, y=lambda p, f, W: height(find(*(p + f * 3))) + ROOF + .02)
    # ---- second and third rows up the slope behind every street, looking down it
    n['behind'] = 0
    for a, b, ds in ((0, K(640), (-24, -38, 24, 38)), (UNDER0, UNDER1 + 60, (22, 37, 52, -22, -37, -52)), (UNDER1 + 68, K(2320), (-24, -38, 24, 38)), (K(2330), K(2900), (20, 33, -24, -38)), (K(7010), CANDLE1 - 20, (-23, -36, -50, 23, 36, 50))):
        for d in ds: n['behind'] += row(pts(a, b, d, 6), 1 if d < 0 else -1, HI, seed=int(a + d) + 900, gap=.3, road=8, step=3, y=lambda p, f, W: max(surface(*p), surface(*(p - f * 5))) - .4, ok=lambda a_, p, f, g: not VIEW.intersects(g) and np.hypot(*slope(*p)) < 1.0 and R.random() < .80)
    # ---- the slopes all round, in clusters that climb them
    n['clusters'] = 0; C = list(houses.CLUSTER.items())
    for x in np.arange(-1180, 760, 17.):
        for y in np.arange(-1050, 640, 17.):
            p = np.array((x + R.uniform(-5, 5), y + R.uniform(-5, 5))); d = ROAD.distance(Point(*p))
            if d < 40 or d > 330 or (p[0] < -100 and p[1] < -330) or (d > 215 and R.random() < .62): continue
            s = slope(*p); k = np.hypot(*s)
            if k > .86 or surface(*p) > 2128: continue
            f = N8(-s) if k > .05 else N8(at(find(*p)) - p); a = min(C, key=lambda q: abs(q[1] - k) + R.random() * .10)[0]; g = foot(p, f, 33, 29)
            if G.hit(g, 14) or dist_open(g) < 63 or VIEW.intersects(g) or land.LAKE.buffer(20).intersects(g): continue
            put(a, p, f, surface(*p) + .1); G.add(g); n['clusters'] += 1
    print('  houses', n, 'in all', len(ITEMS)); return ITEMS


def apply(S_, api):
    T = S_['street'] = {'name': 'City houses', 'stone': True, 'shadow': {}, 'kit': 'models/guanajuato/town.json', 'kits': ['models/guanajuato/feast.json', 'models/guanajuato/ways.json'], 'fade': True, 'nearK': .38, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}
    if not os.path.exists(os.path.join(plan.ROOT, 'models/guanajuato/feast.json')): T['kits'] = T['kits'][1:]
    lay(); api['put'], api['beside'] = put, beside
    for n, p in json.load(open(os.path.join(plan.ROOT, 'tools/guanajuato/pieces.json'))).items(): put(n, p, (0, 1), y=BASE)
    if importlib.util.find_spec('guanajuato.life'): from . import life; life.stand(api)
    for q in ITEMS: x, z = rd.xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': round(q['m'], 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(x, 2), round(z, 2)], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    T['fine'] = [q for q in T['items'] if q['asset'][:5] == 'wy_gu']; T['items'] = [q for q in T['items'] if q['asset'][:5] != 'wy_gu']      # (the setts along the kerbs: phones hide them under their road)
    S_['cityBlocks']['dayGlass'] = True; print('  things', len(T['items']))
