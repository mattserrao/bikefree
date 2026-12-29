"""Where everything stands. Metres are plan.py's in the tables (T turns them into the ride's own); + is right of the road. [monza, 28 Dec 2026]"""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from circuit import parts
from . import forms, ground, houses, plan, rd, things, ways, way as W      # noqa: F401 (their sizes: forms.SIZE)
from .rd import END, at, find, height, off, right, way
T = W.m; SIZE = forms.SIZE; ITEMS, TAKEN, SEATS, LAMPS, FLOORS = [], [], [], [], []; R = random.Random(1922)
OVAL = [(T(a), T(b)) for a, b, _ in plan.BANKS]
# the ground nothing may stand on: the road, and under the bankings all the slab with its frames
ROAD = LineString(np.r_[rd.L, rd.L[:1]]).buffer(4.6)
SLAB = [Polygon([tuple(off(m, 6)) for m in np.arange(a, b, 8)] + [tuple(off(m, -19.5)) for m in np.arange(a, b, 8)][::-1]).buffer(0) for a, b in OVAL]
LL = lambda p, d=7: [round(float(v), d) for v in plan.ll(*p)]
gy = lambda p: ground.ground(*p) + .02


def rect(p, f, W_, D, grow=0): f = np.array(f, float) / np.hypot(*f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W_ / 2 + grow) + f * grow, p - t * (W_ / 2 + grow) + f * grow, p - t * (W_ / 2 + grow) - f * (D + grow), p + t * (W_ / 2 + grow) - f * (D + grow)])
def free(g, road=0): return not (ROAD.buffer(road) if road else ROAD).intersects(g) and not any(q.intersects(g) for q in SLAB) and not any(g.intersects(q) for q in TAKEN)
def put(asset, p, f=(0, 1), y=None, scale=1, up=0, **o):
    """asset at the map place p, its front looking along f (east, north); y: its foot over the sea (else on the ground as the game draws it)"""
    f = np.array(f, float) / np.hypot(*f); yaw = math.degrees(math.atan2(-f[0], f[1])); q = {'asset': asset, 'll': LL(p), 'yaw': round(yaw, 1), **({'y': round(float(y), 2)} if y is not None else {'up': up} if up else {}), **({'scale': round(scale, 3)} if scale != 1 else {}), **o}
    if forms.FOOT.get(asset) == 0: q['foot'] = False
    ITEMS.append(q)
def aim(m, d, face, turn=0):
    u, r = way(m), right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; a = math.radians(turn); return np.array((f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a)))
def beside(asset, m, d, face='road', turn=0, grow=1.0, need=True, floor=False, lamp=0, **o):
    """asset beside metre m of the plan, d right of the road; its ground is taken. floor: a round of gravel under it; lamp: a pool of light at its feet after dark"""
    m = T(m); p, f = off(m, d), aim(m, d, face, turn); k = o.get('scale', 1); W_, D = SIZE[asset]; g = rect(p, f, W_ * k, D * k, grow)
    if need and not free(g): print('   no room for', asset, round(m), d); return None
    if floor: put('pk_floor', p - f * .8, f, up=.02); FLOORS.append((p, 5.2))
    put(asset, p, f, **o); TAKEN.append(g); lamp and LAMPS.append([*LL(p, 6), 10, lamp]); return p, f
def lamps(a, b, d, every):
    for m in np.arange(a, b, every):
        p = off(T(m), d)
        if free(Point(*p).buffer(.5)): put('pk_lamp', p, aim(T(m), d, 'road')); TAKEN.append(Point(*p).buffer(.6)); LAMPS.append([*LL(p, 6), 12, 1])
def fences(a, b, d):
    m = a
    while m < b - 6:
        p, q = off(T(m), d), off(T(m + 6), d); c = (p + q) / 2; u = (q - p) / np.hypot(*(q - p)); f = np.array((-u[1], u[0]))
        if free(LineString([p, q]).buffer(.2)): put('pk_fence', c, f, scale=float(np.hypot(*(q - p)) / 6)); TAKEN.append(LineString([p, q]).buffer(.35))
        m += 6


def stands(a, b, d, kinds):
    n = 0
    for i, m in enumerate(np.arange(a + 6, b - 5, 12.0)):
        p, f = off(T(m), d), aim(T(m), d, 'road'); g = rect(p, f, 12, 8.6, -.1)
        if not free(g): continue
        y = height(T(m)) - .12; put('bd_stand' + kinds[(i // 4) % len(kinds)], p, f, y=y); TAKEN.append(rect(p, f, 12, 8.6, 1.5)); n += 1; t = np.array((-f[1], f[0]))
        for x, h, z, r in parts.seats(random.Random(i * 7 + int(a)), 16): SEATS.append((p - t * x - f * z, y + h - .42, math.degrees(math.atan2(f[0], -f[1])), r, T(m)))
    return n


STEPS = []
def steps(q):
    """places on the old steps, for those who bring their lamps there"""
    p, f = q; t = np.array((-f[1], f[0])); g = random.Random(5 + len(STEPS))
    for r in range(6):
        for i in range(11):
            if g.random() < .55: x = -11 + 2.2 * i + g.uniform(-.6, .6); STEPS.append((p - t * x - f * (1.05 * r + .62), gy(p) + .42 * (r + 1), math.degrees(math.atan2(f[0], -f[1])), 0, 0))


def lay():
    PIECE = json.load(open(os.path.join(plan.ROOT, 'tools/monza/pieces.json')))
    for k, p in PIECE.items(): put(k, p, y=0)
    # ---- the start straight: pits to the right of the right lane, stands to the left of the left one, the beam over both, the old scoreboard
    n = 0
    for i, m in enumerate(np.arange(5500, 5905, 9.0)): p, f = off(T(m), 13.4), aim(T(m), 1, 'road'); put(f'bd_pit{(i * 7) % 4}', p, f, y=height(T(m)) - .12); TAKEN.append(rect(p, f, 9, 14, .5)); n += 1
    s = stands(9640, 9925, -11.4, 'gwr') + stands(30, 215, -11.4, 'gwr')
    a, b = off(END - 1, 0), off(T(5718), 0); c = (a + b) / 2; put('bd_gantry', c, -way(END - 1), y=height(END - 1) - .1, scale=1.5); TAKEN.append(Point(*c).buffer(1))
    beside('bd_score', 262, -20, 'back', 8, grow=2); lamps(9490, 9925, -9.2, 36); lamps(12, 330, -9.2, 36)
    beside('pk_caffe', 292, -11.5, 'road', 10, floor=True, lamp=.9); beside('pk_bikes', 318, -10.4, 'road', 20)
    # ---- Curva Grande: the temple stands where the bend looks
    p, f = beside('bd_temple', 1225, -33, 'road', grow=6, scale=1.9); TAKEN.append(LineString([off(T(1010), -4), p]).buffer(9)); [put('pk_lamp', p + 11 * np.array((math.cos(t), math.sin(t)))) or LAMPS.append([*LL(p + 11 * np.array((math.cos(t), math.sin(t))), 6), 12, 1]) for t in np.arange(0, 6.2, 1.05)]
    fences(870, 1130, 7.4); beside('pk_marshal', 1290, -13, 'road'); beside('pk_bench', 1035, 8.4); beside('pk_leaves', 1080, 10.2, 'road', 30)
    # ---- the wood: tables under the oaks, families, a gate in the old wall
    beside('pk_sign', 1486, 7.0, 'back', -14); fences(1500, 1640, -7.2); fences(1770, 2050, -7.2)
    for m, d, t in ((1662, 12, 10), (1684, 15.5, -14), (1706, 11.5, 22), (1728, 15, 5)): beside('pk_table', m, d, 'road', t)
    beside('pk_kids', 1712, 20, 'road', 0, scale=1.35, floor=False); beside('pk_bikes', 1648, 9.4, 'road', -10); beside('bd_gate', 1705, -9.6, 'road'); beside('pk_logs', 1850, 8.4, 'road', 6); beside('pk_logs', 1858, 9.2, 'road', -4); beside('pk_bench', 1920, 8.0); beside('pk_leaves', 2000, 9.2, 'road', 50)
    # ---- Lesmo: chestnuts, music, coffee
    beside('pk_castagne', 2372, 8.6, 'road', 22, scale=1.3, floor=True, lamp=1); beside('pk_accordion', 2386, 9.6, 'road', 26, scale=1.35); beside('pk_bench', 2360, 10.4, 'road', 0); beside('pk_caffe', 2412, 9.4, 'road', 14, scale=1.15, floor=True, lamp=1); beside('pk_bikes', 2428, 9.0); beside('pk_table', 2400, 14, 'road', 20); beside('pk_marshal', 2196, -9.5); beside('pk_marshal', 2560, -9.0); lamps(2386, 2480, 7.2, 34); beside('pk_tyres', 2502, -8.2); beside('pk_tyres', 2512, -8.4)
    # ---- Serraglio: birches, the canal, the painter before the wall
    fences(2690, 2925, 7.2); fences(2990, 3090, 7.4); beside('pk_bench', 2810, -8.2); beside('pk_painter', 3084, -8.4, 'along', 6, scale=1.5, floor=True); beside('pk_sign', 3040, 7.6, 'back', 12); beside('pk_leaves', 2860, -9.6, 'road', 20)
    # ---- Vialone and the back straight: gate, farm, the old car, a kite over the meadow
    beside('bd_gate', 3480, -10.4, 'road'); beside('pk_marshal', 3636, 10, 'road'); beside('pk_caffe', 3812, -10.4, 'road', -8, floor=True, lamp=.9); beside('pk_table', 3826, -13)
    beside('bd_cascina', 4190, 27, 'road', 14, grow=3); beside('bd_shed', 4312, 15, 'road', 40, grow=2); beside('pk_oldcar', 4313.6, 17.0, 'road', 40, need=False, scale=1.18, up=.05); LAMPS.append([*LL(off(T(4312), 15), 6), 9, 1]); beside('pk_logs', 4290, 12, 'road', 12); fences(3850, 4170, 13.5); fences(4340, 4640, 8.0); beside('pk_kids', 4452, -13, 'road', 10, scale=1.4); beside('pk_bench', 4040, -8.4); beside('pk_bikes', 4286, 9.4, 'road', 14)
    # ---- the Parabolica
    beside('pk_marshal', 4735, -10.5); beside('pk_marshal', 4905, -29.5, 'road'); beside('pk_tyres', 4760, -7.8); beside('pk_castagne', 5168, 10.2, 'road', 18, scale=1.3, floor=True, lamp=1); beside('pk_table', 5186, 12.5, 'road', 10); beside('pk_bench', 5150, 9.6)
    [put('bd_standg', (p := off(T(m), 12.5)), (f := aim(T(m), 12.5, 'road')), y=gy(p) - .1) or TAKEN.append(rect(p, f, 12, 8.6, 1)) or [SEATS.append((p - np.array((-f[1], f[0])) * x - f * z, gy(p) - .1 + h - .42, math.degrees(math.atan2(f[0], -f[1])), r, T(m))) for x, h, z, r in parts.seats(random.Random(int(m)), 16)] for m in (5068, 5080, 5092)]      # where the famous bend lets go: a stand on its inside
    # ---- something of size on the plain stretches: a fountain where two walks met, the royal stables
    beside('bd_fountain', 716, 13.5, 'road', floor=False); [beside('pk_bench', 716 + s * 8, 10.5, 'road') for s in (-1, 1)]; [beside('pk_lamp', 716 + s * 12, 8.6) and LAMPS.append([*LL(off(T(716 + s * 12), 8.6), 6), 9, 1]) for s in (-1, 1)]
    beside('bd_stable', 7440, 23, 'road', grow=2); LAMPS.append([*LL(off(T(7440), 20), 6), 9, 1]); beside('pk_bikes', 7422, 14, 'road'); beside('pk_logs', 7462, 13, 'road', 8); beside('bd_fountain', 7960, -13, 'road'); [beside('pk_lamp', 7960 + s * 11, -8.6) and LAMPS.append([*LL(off(T(7960 + s * 11), -8.6), 6), 9, 1]) for s in (-1, 1)]
    # ---- the bankings, on their inner side: the timekeepers' cabin, the old steps
    beside('bd_hut', 6428, 10.4, 'road', grow=2); beside('pk_bench', 6300, 9.4); steps(beside('bd_ruin', 6705, 12.4, 'road', grow=3)); beside('pk_bikes', 6560, 8.8, 'road', 12); lamps(6100, 6900, 8.4, 50)
    steps(beside('bd_ruin', 8560, 12.8, 'road', grow=3)); beside('bd_hut', 8860, 10.8, 'road', grow=2); beside('pk_castagne', 8480, 9.8, 'road', 24, scale=1.3, floor=True, lamp=1); beside('pk_bench', 9010, 9.4); lamps(8350, 9300, 8.4, 50)
    # ---- the inner side of the bankings: benches, tables, fallen trunks, heaps of leaves, never the same twice running
    for a, b in ((6060, 7180), (8300, 9270)):
        for i, m in enumerate(np.arange(a, b, 43.0)):
            k, d = (('pk_leaves', 9.2), ('pk_bench', 8.2), ('pk_logs', 10.5), ('pk_table', 11.5), ('pk_leaves', 11.5), ('pk_bikes', 8.4), ('pk_logs', 8.6))[i % 7]; beside(k, m, d, 'road', (i * 37) % 50 - 25, need=True)
    # ---- the east straight: something of size every two or three hundred metres
    fences(7260, 7500, 7.4); beside('pk_logs', 7340, -8.8, 'road', 5); beside('bd_gate', 7560, 9.8, 'road'); lamps(7520, 7640, 7.6, 40); beside('pk_table', 7655, -14, 'road', 12); beside('pk_table', 7680, -17, 'road', -14); beside('pk_kids', 7668, -9.8, 'road', -8, scale=1.35); beside('pk_caffe', 7700, -9.8, 'road', -12, floor=True, lamp=1); beside('pk_bikes', 7722, -8.4); beside('pk_leaves', 7830, 9, 'road', 40); beside('pk_bench', 7930, 8.4); beside('pk_accordion', 7945, 9.4, 'road', 16, scale=1.35); fences(7990, 8200, -7.4); beside('pk_sign', 8160, 7.2, 'back', -10)
    print('  pits', n, 'stands', s, 'in all', len(ITEMS), 'seats', len(SEATS), 'lamps', len(LAMPS))


CLEAR = {'bd_temple': 34, 'bd_cascina': 40, 'bd_shed': 26, 'bd_hut': 14, 'bd_ruin': 24, 'bd_score': 16, 'bd_gate': 14, 'pk_caffe': 9, 'pk_castagne': 9, 'pk_painter': 9, 'pk_kids': 9}
def apply(S, api):
    lay(); S['keepClear'] = True; S['viewLanes'] = [{'lat': i['ll'][0], 'lon': i['ll'][1], 'widthM': CLEAR[i['asset']]} for i in ITEMS if i['asset'] in CLEAR] + [{'fromM': T(a), 'toM': T(b), 'widthM': w} for a, b, w in ((9400, 9940, 32), (0, 340, 32), (5420, 5990, 32), (6020, 7230, 21), (8240, 9330, 21), (4010, 4190, 14), (4210, 4310, 13), (4740, 5020, 16))]
    S['roadKit'] = {'kit': 'models/monza/park.json', 'kits': ['models/monza/ways.json'], 'live': True, 'fade': .4, 'shadow': {'none': [i['asset'] for i in ITEMS if i['asset'][:5] in ('wy_fl', 'wy_rd', 'wy_kb')] + ['pk_floor']}, 'lie': {'pk_fence': 6}, 'items': ITEMS, 'bare': [[T(m), d, r] for m, d, r in ((4312, 15, 7.5), (4313, 20, 6), (6428, 12, 5), (8860, 12.5, 5), (716, 13.5, 6), (7960, -13, 6), (7440, 20, 9), (7428, 20, 9), (7452, 20, 9), (2372, 9.5, 5), (5168, 11, 5), (5080, 15, 8), (5068, 15, 8), (5092, 15, 8))]}
    S['roadKit']['bare'] = S['roadKit'].get('bare', []) + [[round(T(m), 1), lat, r] for a, b, lat, r, k in ((2126, 2326, -14.5, 6.2, 8), (2476, 2676, -15, 6.6, 8), (3568, 3754, 13.5, 5.6, 8), (4750, 5052, -17, 7.6, 9), (5402, 5990, 9.4, 5.4, 6)) for m in range(a, b, k)]
    S['lampPools'] = {'fromM': 9500, 'laps': True, 'upM': .5, 'color': '#ffbe7c', 'k': .5, 'points': [[a, b, min(r, 9), k] for a, b, r, k in LAMPS]}
    api['TAKEN'] = TAKEN; api['SEATS'] = SEATS; api['STEPS'] = STEPS
