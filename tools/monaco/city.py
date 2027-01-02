"""Where everything stands. Houses go up side by side along the streets, none on another, none in the road; the hillside has a house where the real town has one; the sights have their own places. plan.py's map, the ride's own metres (rd.py). [monaco, 27 Dec 2026]"""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import forms, houses, land, plan, rd, sights, things, ways
from .land import CAFE, CASINO, HOTEL, foot, ground, stand as standing
from .rd import CHICANE, DEVOTE, END, HAIRPIN, LAST, MASSENET, MIRABEAU, POOL, PORTIER, RASCASSE, ROAD, SQUARE, TABAC, TUN0, TUN1, at, find, height, off, way
SIZE = forms.SIZE; T_ = ways.QTOP; R = random.Random(1929); ITEMS, SEATS = [], []
WALL_ = ['#f6e7c8', '#ecc890', '#e8a184', '#f7efe0', '#eab07e', '#e9b5a4', '#f2dcac', '#dd9468', '#f0cbb4', '#f3dcb0', '#e6a45c', '#cddcd0']; ROCK_ = ['#f0b98a', '#e89a78', '#f4d08c', '#f2c3b0', '#e8b06a', '#f5dcb0', '#d98a70', '#f3e2c4']; PALE = ['#f7f0e2', '#f2d9b8', '#eec3a2', '#f3dfae', '#e6cfc0', '#f0b898', '#ecd8c4', '#dfe0d2']
N8 = lambda v: np.array(v, float) / np.hypot(*v)


def put(asset, p, f=(0, 1), y=None, **o):
    """asset at the map place p, its front looking along f (east, north), y over the sea (the ground's own if not said)"""
    ITEMS.append({'asset': asset, 'p': (float(p[0]), float(p[1])), 'm': find(*p), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round(float(standing(*p) if y is None else y), 2), **o})
def beside(asset, m, d, face='road', y=None, turn=0, **o):
    u = way(m); r = rd.right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); f = np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a))); put(asset, off(m, d), f, height(m) + T_ if y is None else y, **o)
class Grid:
    def __init__(s): s.c = {}
    def keys(s, g): x0, y0, x1, y1 = g.bounds; return [(i, j) for i in range(int(x0 // 60), int(x1 // 60) + 1) for j in range(int(y0 // 60), int(y1 // 60) + 1)]
    def add(s, g): [s.c.setdefault(k, []).append(g) for k in s.keys(g)]
    def hit(s, g, tol=.35): return any(o.intersects(g) and o.intersection(g).area > tol for k in s.keys(g) for o in s.c.get(k, ()))
G = Grid()
def sight(a, p, f, W, D, grow=0, **o): put(a, p, f, **o); G.add(foot(p, f, W, D, grow))


def row(P, sd, names, colours, y=None, gap=.05, road=7.0, seed=0, step=1.5, ok=None):
    """houses wall to wall along the line P, fronts on it, looking to its right (sd 1) or left (-1)"""
    rr = random.Random(seed); ln = LineString(P); t, last, lc, n = 0.0, [], [], 0
    while t < ln.length - 5:
        pick = [q for q in names if q not in last[-2:]] or list(names); rr.shuffle(pick); done = False
        for a in sorted(pick, key=lambda q: SIZE[q][0] + t > ln.length + .5):
            W, D = SIZE[a]
            if t + W > ln.length + .8: continue
            A, B = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(min(ln.length, t + W)).coords[0]); u = N8(B - A); f = sd * np.array((u[1], -u[0])); bow = max([0] + [-float((np.array(ln.interpolate(t + W * k).coords[0]) - A) @ f) for k in (.25, .5, .75)]); p = (A + B) / 2 - f * (bow + .02); g = foot(p, f, W - .1, D)
            if G.hit(g) or ROAD.distance(g) < road or g.intersects(land.SEA) or (ok and not ok(a, p, f, g)): continue
            c = rr.choice([q for q in colours if q not in lc[-3:]]); h = y(p, f, W) if callable(y) else y if y is not None else height(find(*(p + f * 6))) + T_; put(a, p, f, h, paint=c); G.add(g); last.append(a); lc.append(c); t += W + gap; n += 1; done = True; break
        if not done: t += step
    return n
def pts(a, b, d, step=3): return [tuple(off(m, d)) for m in np.arange(a, b + .1, step)]
def stands(a, b, d, y=None):
    """grandstands in a row d m beside the road, looking at it; everyone's place goes into SEATS"""
    n = 0; m = a + 6
    while m < b - 5:
        p, f = off(m, d), -rd.right(m) * np.sign(d); g = foot(p, f, 12, 8.4)
        if G.hit(g) or ROAD.distance(g) < 6.4 or g.intersects(land.SEA): m += 3; continue
        h = height(m) if y is None else y; put(('gr_stand', 'gr_standb', 'gr_standc')[n % 3], p, f, h); G.add(g); n += 1; t = np.array((-f[1], f[0])); ang = math.atan2(-f[1], f[0])
        for x, yy, z, r in things.seats(R): q = p - t * x - f * z; SEATS.append((q[0], q[1], h + yy, f, r / 9))
        m += 12.15
    return n


BEL = list(houses.BELLE); BAR_M = 2880
def lay():
    if ITEMS: return ITEMS
    n = {}
    # ---- the sights first; what they need stays free
    sight('ms_casino', *CASINO, 66, 74, 1, y=43.9); sight('ms_hotel', *HOTEL, 46, 24, 1, y=43.6); sight('ms_cafe', *CAFE, 34, 16, 1, y=43.8)
    cp = off(DEVOTE + 6, -31); cf = N8(off(DEVOTE - 26, 0) - cp); sight('ms_chapel', cp, cf, 19, 28, 3, y=9.0, scale=1.55); put('ms_parvis', cp, cf, y=9.0); G.add(foot(cp + cf * 13, cf, 26, 13)); m = (TUN0 + TUN1) / 2 + 40; sight('ms_terrace', off(m, -3), -rd.right(m), 92, 44, 1, y=height(m) + 6.7)
    sight('ms_palace', *land.PALACE, 232, 84, 3, y=land.ROCKTOP); sight('ms_cathedral', (-120, -560), (-.3, 1), 26, 40, 2, y=land.ROCKTOP)
    p = off(BAR_M, 15.4); sight('ms_corner', p, -rd.right(BAR_M), 17, 13, 2.5, y=height(BAR_M) + T_); G.add(land.SQ.buffer(-1)); G.add(rd.strip(TUN0 - 4, TUN1 + 8, -14, 21)); put('gd_fountain', (150, 356), y=43.7)
    # ---- the harbour side: stands, the pool, the pits
    pool = off(2612, 34); sight('hb_pool', pool, (1, .1), 33, 66, 0, y=3.5) if False else (put('hb_pool', off(2600, 27.5), -rd.right(2600), height(2600)), G.add(rd.strip(2562, 2640, 10, 45)))
    for i in range(20): m = END - 262 + 14.05 * i; beside(('ms_pits', 'ms_pits2', 'ms_pits3', 'ms_pits4')[i % 4], m, 14.2, 'road', y=height(m) + .05); G.add(foot(off(m, 14.2), -rd.right(m), 14, 9))
    n['pool'] = stands(2572, 2630, 47.5, y=3.6)
    n['stands'] = stands(2 + LAST + 30, END - 285, 9.2) + stands(END - 250, END - 10, -8.6) + stands(20, 130, -8.6) + stands(TABAC - 70, TABAC - 6, 8.6) + stands(TABAC + 24, POOL + 30, 9) + stands(2650, 2720, 9) + stands(2740, RASCASSE - 24, 9) + stands(HAIRPIN - 14, HAIRPIN + 18, -8.6)
    # ---- streets, wall to wall
    n['boulevard'] = row(pts(LAST + 34, END - 4, -19.5), 1, BEL, WALL_, seed=1) + row(pts(6, DEVOTE - 34, -19.5), 1, BEL, WALL_, seed=2)
    n['climb'] = row(pts(DEVOTE + 38, MASSENET - 30, -7.5), 1, BEL, WALL_, seed=3); n['massenet'] = row(pts(MASSENET + 6, MASSENET + 80, 7.6), -1, BEL, WALL_, seed=4)
    top = lambda p: height(find(*p, DEVOTE + 10, 690)); HL = {q: 4.6 + 3.6 * f + .6 for q, f in (('mc_l1', 1), ('mc_l2', 2), ('mc_l3', 3), ('mc_l4', 5))}
    low = lambda a, p, f, g: 3.4 + HL[a] < top(p) + 1.2 or (int(p[0]) // 75) % 3 == 0 and HL[a] < top(p) + 2.4      # (mostly no higher than the road above them: that is where the harbour shows)
    n['quay'] = row(pts(TUN1 + 16, TABAC - 78, 8.3), -1, list(HL), WALL_, seed=5, ok=low, y=lambda p, f, W: 3.5)
    n['spelugues'] = row(pts(SQUARE + 62, MIRABEAU - 14, -7.6), 1, BEL, WALL_, seed=6) + row(pts(MIRABEAU - 8, MIRABEAU + 40, -8.4), 1, BEL, WALL_, seed=7) + row(pts(HAIRPIN + 84, PORTIER - 22, -8), 1, BEL, WALL_, seed=8)
    n['portier'] = row([(458, 578), (690, 578)], 1, BEL, WALL_, seed=9, y=3.2, road=12)      # a white row of fronts along the bay's promenade, looking at the sea
    sight('ms_grand', off(HAIRPIN - 38, 12.4), -rd.right(HAIRPIN - 38), 46, 24, 1, y=height(HAIRPIN - 30) + .1)      # the grand hotel over the Hairpin: its guests look down on the whole bend
    put('rc_drape', off(SQUARE + 61.2, -11.4), -way(SQUARE + 61), height(SQUARE + 61) + 4.0)      # (over the first house's bare end, seen from the square)
    # ---- the hillside: a house where the real town has one
    n['town'] = 0
    for x, y, W, D, deg, fill, lv, nm in land.O['buildings']:
        p0 = np.array((x, y)); d = ROAD.distance(Point(x, y))
        if 90 < x < 660 and y < 95 and x > 165 or 90 < x < 215 and y < 80 or y < -330 and x > 165: continue      # (nothing on the moles)
        m = find(x, y)
        if TUN0 - 30 < m < TUN1 + 30 and (p0 - at(m)) @ rd.right(m) < 0: continue      # (nothing between the tunnel and the sea)
        if land.ROCK.buffer(3).contains(Point(x, y)) and not land.ROCK.buffer(-30).contains(Point(x, y)): continue      # (the cliff and its rampart stand there: rock.py)
        if d < 13 or land.SEA.buffer(3).contains(Point(x, y)): continue
        v0, v1 = p0 - at(700), np.array(CASINO[0]) - at(700); behind = math.hypot(*v0) > 170 and abs(math.atan2(v0[0] * v1[1] - v0[1] * v1[0], v0 @ v1)) < .42 and d < 420      # (nothing tall behind the Casino, seen from the climb's last bend: it stands out against the hill)
        rock = land.ROCK.buffer(-26).contains(Point(x, y)); near = min(rd.L, key=lambda q: math.dist(q, p0)) if d < 260 else np.array((0, -120)); u = np.array((math.cos(math.radians(deg)), math.sin(math.radians(deg)))); f = np.array((-u[1], u[0])); f = f if f @ (near - p0) > 0 else -f
        want = ['mv_1', 'mv_2', 'mv_3', 'mv_4'] if rock or W * D < 170 else (['mc_a5', 'mc_a7', 'mc_a3', 'mv_5', 'mc_a1', 'mt_6'] if d < 330 else ['mv_5', 'mt_6', 'mt_1', 'mt_3']) if W * D < 520 else ['mt_1', 'mt_5', 'mt_2', 'mt_7', 'mt_3', 'mt_4']; R.shuffle(want)
        if lv > 20 and not rock: want = ['mt_8', 'mt_4'] + want
        elif d < 90 and not rock: want = [q for q in want if q not in ('mt_4', 'mt_8', 'mt_2')] or ['mv_5']
        if behind: want = ['mv_1', 'mv_2', 'mv_3', 'mv_4', 'mv_5']
        for a in want + ['mv_4', 'mv_1']:
            w, dd = SIZE[a]; p = p0 + f * dd / 2; g = foot(p, f, w, dd)
            if G.hit(g, 1.5) or ROAD.distance(g) < 9 or g.intersects(land.SEA): continue
            c = [q for q in g.exterior.coords[:4]]; h = [ground(*q) for q in c]
            if max(h) - min(h) > 15: continue
            if 190 < m < 680 and (p0 - at(m)) @ rd.right(m) > 0 and d < 90 and min(max(h), min(h) + 9) + {'mc': 15, 'mv': 9, 'mt': 22}[a[:2]] > height(m) + 1.5: continue      # (nothing that stands higher than the climb between it and the harbour)
            put(a, p, f, min(max(h), min(h) + 9), paint=R.choice(ROCK_ if rock else PALE if a[:2] == 'mt' else WALL_)); G.add(g); n['town'] += 1; break
    # ---- beyond the map: the slopes above, in terraces that look at the sea
    n['above'] = 0
    for _ in range(5200):
        x, y = R.uniform(-1500, 900), R.uniform(-1300, 1500)
        if -500 < x < 620 and -680 < y < 620: continue
        h = ground(x, y)
        if not 8 < h < 260 or land._g['sea'][int((land.Y1 - y) / 5), int((x - land.X0) / 5)]: continue
        gx, gy = (ground(x + 12, y) - ground(x - 12, y)) / 24, (ground(x, y + 12) - ground(x, y - 12)) / 24; s = math.hypot(gx, gy)
        if s > .62: continue
        f = N8((-gx, -gy)) if s > .03 else N8((-x, -120 - y)); a = R.choice(['mt_1', 'mt_3', 'mt_5', 'mt_7', 'mt_6', 'mt_2', 'mv_5', 'mv_5', 'mv_4'] if h < 130 else ['mv_4', 'mv_5', 'mv_2', 'mt_6']); g = foot((x, y), f, *SIZE[a], 3)
        if G.hit(g, .5): continue
        put(a, (x, y), f, h + s * 4, paint=R.choice(PALE + WALL_)); G.add(g); n['above'] += 1
        if n['above'] > 420: break
    print('  houses', n, 'seats', len(SEATS), 'in all', len(ITEMS)); return ITEMS


def crowd():
    """everyone's place on the stands -> models/monaco/crowd.json (js/world/toolbox/life/bowl-crowd.js)"""
    import base64
    c = np.array((-200., -180.)); Q = np.array([(x - c[0], y, -(z - c[1]), math.atan2(f[0], -f[1]), r) for x, z, y, f, r in SEATS]); Q = Q[np.lexsort((Q[:, 0] // 24, Q[:, 2] // 24))]; q = np.c_[np.round(Q[:, :3] * 40), np.round(Q[:, 3] / np.pi * 8192), np.round(Q[:, 4] * 255)].astype(np.int32); d = np.diff(q, axis=0, prepend=0).astype(np.int16)
    json.dump({'format': 'bikefree-crowd-places-1', 'note': "Everyone's place on Monaco's grandstands: tools/monaco/city.py", 'n': len(q), 's': 40, 'q': base64.b64encode(d.T.tobytes()).decode(), 'flags': []}, open(os.path.join(plan.ROOT, 'models/monaco/crowd.json'), 'w'), separators=(',', ':')); return c


def apply(S_, api):
    """(while houses change: NOSEEN=1 python3 tools/riviera_scenes.py monaco; then node tools/seen.mjs monaco models/monaco/seen.json; then build without it)"""
    m_ = api['m']; T = S_['street'] = {'name': 'City houses', 'shadow': {}, 'stone': True, 'skin': {'k': .6, 'brick': False, 'y0': 7, 'y1': 16, 'gold': 1}, **({} if os.environ.get('NOSEEN') else {'seen': 'models/monaco/seen.json'}), 'kit': 'models/monaco/city.json', 'kits': ['models/monaco/harbour.json', 'models/monaco/ways.json'], 'fade': .35, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}; lay(); api['put'], api['beside'] = put, beside
    for n, p in json.load(open(os.path.join(plan.ROOT, 'tools/monaco/pieces.json'))).items(): put(n, p, (0, 1), y=0)
    for n, x, z, fx, fy, h in json.load(open(os.path.join(plan.ROOT, 'tools/monaco/plants.json'))): put(n, (x, z), (fx, fy), y=h, foot=n[:6] == 'gd_rib')
    from . import life
    life.stand(api)
    c = crowd(); la, lo = plan.ll(*c); S_['bowlCrowd'] = {'floodK': .2, 'file': 'models/monaco/crowd.json', 'lat': round(la, 7), 'lon': round(lo, 7), 'yM': 0, 'shirts': ['#f7f5f0', '#c8202c', '#f2efe6', '#e2b04a', '#2f6fa8', '#d8343a', '#f4f1ea', '#8fb8a8', '#f0a0a8'], 'paints': [['#c8202c', '#c8202c', '#f7f5f0']], 'roar': [[0, .5], [180, .12], [800, .3], [960, .12], [1220, .4], [1300, .1], [2250, .3], [2900, .35], [3100, .6], [3337, .7]], 'nearM': 58, 'reachM': 900, 'cellM': 70, 'simpleM': 70, 'thinM': 190, 'fadeM': 120}
    for q in ITEMS: x, z = rd.xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': round(q['m'], 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(x, 2), round(z, 2)], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    print('  things', len(T['items']))
