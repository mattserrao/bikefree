"""Where everything stands along the ride, in the ride's own metres (rd.py). [philadelphia, 30 Dec 2026]"""
import importlib.util, json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from . import east, forms, houses, land, marks, market, park, plan, rd, rows, sights, things, more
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


# ---- the market, in four short scenes. The houses' fronts stand straight along 9th Street; the road between them swings from side to side (plan.py SWING) and closes in (road.py), so everything at the kerb goes by the ride's metre and everything of the houses by the street's own.
A0 = at(0); AU = N8(at(1900) - at(0)); AR = np.array((AU[1], -AU[0]))
_al = (rd.L[:1300] - A0) @ AU
ma = lambda a: float(np.interp(a, _al, rd.S[:1300]))      # a metre of the street -> the ride's
am = lambda m: float(np.interp(m, rd.S[:1300], _al))
ax = lambda a, d=0: A0 + AU * a + AR * d
swing = lambda m: float((at(m) - A0) @ AR)      # how far right of the street's middle the ride goes there
C1, SQ0, SQ1, C2, END9 = 450, 640, 682, 816, 946      # the first cross street, the square, the second cross street, the last front
def front(a, sd=1): return 6.3 if a < C1 else 4.7 if a < SQ0 else (9.7 if sd > 0 else 14.8) if a < SQ1 else 4.9
room = lambda m, sd: front(am(m), sd) - sd * swing(m) - half(m, sd)      # from the kerb to the houses
CROSS = [C1, C2]; FIRES = []; VENDORS = []; TRUCKS = []; GUESTS = []
def side_street(m, sd, n=5, row=None, lamp=True, end=True, first=0, y=None, axis=None):
    """a street that opens between two rows: its bed, the houses along it, one across its end (axis: a metre of 9th Street, in the market)"""
    if axis is None: d0 = half(m) + walk(m, sd) + first; o, u, r = at(m), way(m), rd.right(m) * sd
    else: d0 = front(axis - 6 if axis != (SQ0 + SQ1) / 2 else axis, sd); o, u, r = ax(axis), AU, AR * sd; m = ma(axis)
    h = height(m) + T_ if y is None else y; row = row or rows.ROWS; put('st_side', o + r * (d0 - .05), -r, h - .12, m=m, foot=False)
    for e in (-1, 1):
        t = d0 + 9.25
        for i in range(n): a = R.choice(row); w = SIZE[a][0]; put(a, o + r * (t + w / 2) + u * e * 4.95, -u * e, h, m=m, paint=R.choice(BRICKS)); t += w + .02
    need = walk(m, sd) if axis is None else d0 - sd * swing(m) - half(m, sd); w = min(marks.MOUTHS, key=lambda q: abs(q - need) if axis is None else (q < need - .05, q))
    if y is None and not first and 2.3 < need < 5.4 and axis != (SQ0 + SQ1) / 2: put(f'st_mouth{int(w * 10)}', o + r * d0, -r, h + .06, m=m, foot=False)
    if end:
        for i in (-1, 0, 1): a = R.choice(row); put(a, o + r * (d0 + 36) + u * i * 4.9, -r, h, m=m, paint=R.choice(BRICKS))
    if lamp: put('st_lamp', o + r * (d0 + 13) + u * 3.6, -r, h, m=m)
ORANGE_M = round(ma(570)) - 11      # where the orange leaves the hand; he stands 11 m on, on the left, where the road has swung away from him
TRUCKS9 = [(338, -1), (384, 1), (426, -1)]      # what the road swings round while the market sets up
def fronts(a, b, sd, kinds):
    """shops wall to wall from a to b, metres of the street"""
    last = []
    while a < b - 3.4:
        fit = [q for q in kinds if a + SIZE[q][0] <= b + .3]
        if not fit: break
        n = R.choice([q for q in fit if q not in last] or fit); W = SIZE[n][0]; last = (last + [n])[-3:]; q = ma(a + W / 2); put(n, ax(a + W / 2, sd * front(a + W / 2, sd)), -AR * sd, height(q) + T_, m=q, paint=R.choice(BRICKS)); a += W + .02
def free(m, sd, e=3.0): return not any(abs(am(m) - c) < 4.6 + e for c in CROSS) and not (sd < 0 and abs(m - ORANGE_M - 11) < 2.4) and not any(s == sd and -2.4 - e < am(m) - t < 7.4 + e for t, s in TRUCKS9)
def between(m, sd, r):      # what stands where there is no room for a stall
    a = R.choice(['mk_box1', 'mk_crates', 'mk_sacks', 'mk_box2', 'mk_crush', 'mk_bins'] if r > .75 else ['mk_box2', 'mk_box1']); beside(a, m, sd * (half(m, sd) + (.22 if r > .9 else .06) + .42 * (a == 'mk_crush')), turn=R.uniform(-8, 8), scale=1.0 if r > .75 else .8)
def stalls(a, b, sd, goods, share=1.0, early=(), fires=5, gap=.22):
    """at the kerb from a to b, metres of the street: a stall wherever the road leaves room for one, boxes and sacks where it does not"""
    m, end, last, k = ma(a), ma(b), None, R.randrange(3)
    while m < end - 2.6:
        if not free(m + 1.3, sd): m += 1.0; continue
        r = room(m + 1.3, sd)
        if r < 1.55: r > .5 and between(m + .8, sd, r); m += 2.0; continue
        if R.random() > share: m += R.uniform(2.5, 5); continue
        n = R.choice([q for q in goods + list(early) if q != last]); W = SIZE[n][0]; last = n; q = m + W / 2; beside(n, q, sd * (half(q, sd) + .10)); k += 1
        r > 2.0 and VENDORS.append((q + R.uniform(-.5, .5), sd * (half(q, sd) + 1.46 + R.uniform(0, .12)), sd)); m += W + gap
        if r > 3.4: beside(R.choice(['mk_crates', 'mk_sacks', 'mk_box1']), q + R.uniform(-.6, .6), sd * (half(q, sd) + 2.5), 'away', turn=R.uniform(-10, 10))
        if k % fires == fires - 1 and room(m + .7, sd) > 1.5 and free(m + .7, sd): FIRES.append((m + .75, sd * (half(m, sd) + .62), sd)); beside('mk_drum', *FIRES[-1][:2]); m += 1.6
        elif k % 3 == 1: GUESTS.append((m + .35, sd * (half(m, sd) + .62), sd)); m += .9
def lay_market():
    G1, G2, G3 = ['mk_citrus', 'mk_apples', 'mk_peppers', 'mk_greens', 'mk_roots'], ['mk_fish', 'mk_shell', 'mk_butcher', 'mk_fish'], ['mk_bread', 'mk_cheese', 'mk_nuts', 'mk_bread']; EARLY = ('mk_frame', 'mk_frame', 'mk_table', 'mk_table', 'mk_frame'); mid = (SQ0 + SQ1) / 2
    for sd in (-1, 1):
        # one: setting up. Half the fronts still dark, trucks at the kerb, bare frames
        fronts(306, C1 - 4.6, sd, ['ms_a', 'ms_x', 'ms_b', 'ms_y', 'ms_h', 'ms_x', 'ms_c']); stalls(312, C1 - 6, sd, G1, .62, EARLY + EARLY[:3], 3, .7)
        # two: the crush
        fronts(C1 + 4.6, SQ0 - .4, sd, ['ms_d', 'ms_e', 'ms_a', 'ms_c', 'ms_b', 'ms_h', 'ms_i']); stalls(C1 + 6, 545, sd, G1, 1.0, (), 6, .12); stalls(546, SQ0 - 4, sd, G2, 1.0, (), 7, .12)
        # three: the square: houses look into it from its far end, two or three along each side with a street between them
        for a, u, K in ((SQ1, -AU, ['ms_i'] if sd > 0 else ['ms_h', 'ms_f']),):
            d = 4.72
            for n in K[:1 if sd > 0 else 2]: W = SIZE[n][0]; put(n, ax(a, sd * (d + W / 2)), u, height(ma(a)) + T_, m=ma(a), paint=R.choice(BRICKS)); d += W + .02
        for a0, a1, K in ((SQ0 + .4, mid - 4.7, ['ms_e', 'ms_a', 'ms_g', 'ms_d']), (mid + 4.7, SQ1 - .4, ['ms_b', 'ms_c', 'ms_f', 'ms_h'])): fronts(a0, a1, sd, K)
        side_street(None, sd, n=4, axis=mid)
        if sd > 0: stalls(SQ0 + 2, mid - 5, 1, G1, 1.0, (), 99, .3); stalls(mid + 5, SQ1 - 2, 1, G3 + G1[:1], 1.0, (), 99, .3)
        for a, n in () if sd > 0 else ((SQ0 + 7, 'mk_greens'), (SQ0 + 10.4, 'mk_fish'), (SQ1 - 10.5, 'mk_nuts'), (SQ1 - 7, 'mk_citrus')): q = ma(a); put(n, ax(a, sd * 10.6), -AR * sd, height(q) + T_, m=q); p = ax(a, sd * 12.1); VENDORS.append((q, float((p - at(q)) @ rd.right(q)), sd))
        for a, d in () if sd > 0 else ((SQ0 + 4.6, 7.4), (SQ1 - 4.4, 7.6)): q = ma(a); put('mk_box3', ax(a, sd * d), -AR * sd, height(q) + T_, m=q)
        put(f'mk_wall{int(sd > 0)}', ax(SQ1 + 4.55, sd * 4.70), -AR * sd, height(ma(SQ1)) + T_, m=ma(SQ1 + 4.5), foot=False)
        for a in () if sd > 0 else (SQ0 + 2.5, SQ1 - 2.5): put('st_lamp', ax(a, sd * 9.4), -AR * sd, height(ma(a)) + T_, m=ma(a))
        # four: the bakers; the last bulbs
        fronts(SQ1 + 9.1, C2 - 4.6, sd, ['ms_f', 'ms_g', 'ms_h', 'ms_i', 'ms_f', 'ms_i']); stalls(SQ1 + 9.5, C2 - 6, sd, G3, 1.0, (), 9, .3); fronts(C2 + 4.6, 872, sd, ['ms_i', 'ms_g', 'ms_h', 'ms_x']); fronts(872, END9, sd, ['ms_y', 'ms_x', 'ro_a', 'ro_b', 'ro_g', 'ro_c']); stalls(C2 + 6, 876, sd, G3, .7, (), 5, 1.2); stalls(880, 934, sd, ['mk_frame', 'mk_table'], .3, ('mk_frame',), 99, 3)
        for c in CROSS: side_street(None, sd, n=4, axis=c); d = front(c - 6) + .9; put('st_lamp', ax(c - 3.6, sd * d), -AR * sd, height(ma(c)) + T_, m=ma(c)); [put('mk_box3', ax(c + e, sd * (front(c - 6) - .9)), -AR * sd, height(ma(c)) + T_, m=ma(c)) for e in (-2.2 * sd, 2.0 * sd)]
    for a, sd in TRUCKS9: m = ma(a); q = m + 3.2; put('mk_truck', at(q) + rd.right(q) * sd * (half(q, sd) + 1.42) - way(q) * 3.2, -way(q), height(m) + T_, m=m); TRUCKS.append((m, sd)); beside('mk_crates', m - 2.4, sd * (half(m, sd) + 2.3)); beside('mk_truckle', m - 1.9, sd * (half(m, sd) + .55), turn=20)
    for c, sd in ((C1, 1), (C2, -1)):      # a fire at one corner of each cross street
        m = ma(c + 3.6); d = front(c - 6) - 1.5 - sd * swing(m); FIRES.append((m, sd * d, sd)); beside('mk_drum', *FIRES[-1][:2])
    q = ma(C2); put('mk_truck', ax(C2 + 1, -(front(C2 - 6) + 1.2)), AR, height(q) + .1, m=q)
    # the big fire in the square: the road goes round it on the right
    p = ax(mid, BIG_D); q = ma(mid); put('mk_bonfire', p, -AU, height(q) + T_, m=q, foot=False)
    for i, (n, a, d) in enumerate((('mk_dog', mid - 3.4, BIG_D - 1.2), ('mk_sacks', mid + 3.6, BIG_D - 2.6), ('mk_crates', mid - 4.2, BIG_D - 3.4), ('mk_bins', mid + 4.6, BIG_D + .2))): put(n, ax(a, d), AU if i == 0 else -AU, height(ma(a)) + T_, m=ma(a))
    for i, (q, d, sd) in enumerate(FIRES): i % 6 == 2 and beside('mk_cat', q + 1.05, d + sd * .1, 'road', turn=20)
    m, e9 = ma(308), ma(930)
    while m < e9:      # boxes in the gutter against the stalls
        sd = R.choice((-1, 1)); free(m, sd, .4) and not SQ0 < am(m) < SQ1 and (lambda n: beside(n, m, sd * (half(m, sd) + (.42 + .30 * (n == 'mk_crush') if sd > 0 else -.06)), y=height(m) + .01, turn=R.uniform(-10, 10), scale=round(R.uniform(.70, .92), 2)))(R.choice(['mk_box1', 'mk_box2', 'mk_crush', 'mk_box1', 'mk_box1'])); m += R.uniform(3.4, 7)
    for m in np.arange(ma(306), e9, 3.1):      # litter over the stones
        for d in (R.uniform(-half(m, -1) + .5, 0), R.uniform(.4, half(m) - .5)): beside(f'mk_litter{R.randrange(3)}', m + R.uniform(-1, 1), d, 'road', y=height(m) + .012, turn=R.uniform(-25, 25), foot=False)
        for sd in (-1, 1): room(m, sd) > 2.6 and R.random() < .5 and beside(f'mk_litter{R.randrange(3)}', m, sd * (half(m, sd) + R.uniform(1.6, room(m, sd) - .7)), y=height(m) + T_ + .01, turn=R.uniform(-25, 25), foot=False)
    for m in np.arange(ma(308), e9, 5.6):
        for sd in (-1, 1):
            if R.random() < (.8 if am(m) < C1 or am(m) > 870 else .35): beside('mk_bank', m + R.uniform(-1, 1), sd * (half(m, sd) - .13), 'road', y=height(m) + .01, turn=R.uniform(-2, 2), foot=False)
    # over the street: canvas close behind canvas in the crush, a few among the bakers, bulbs on wires
    for a in (*np.arange(C1 + 16, SQ0 - 12, 13.5), SQ1 + 18, SQ1 + 46, SQ1 + 88): q = ma(a); put('mk_tarp', ax(a), AU, height(q) + T_ - (.35 if a < SQ0 else 0), m=q, foot=False)
    for a in np.arange(310, 868, 8.5): q = ma(a); abs(a - mid) > 24 and put('mk_wire', ax(a), N8(AU + AR * R.uniform(-.08, .08)), height(q) + T_, m=q, foot=False, scale=1.3 if a < C1 else 1.0)
BIG_D = -1.9      # the big fire, metres right of the street's middle


# ---- the Parkway, the oval and the steps
from .rd import BROAD2, END, HALLIN, HALLOUT, LOGANIN, LOGANOUT, OVAL, PARKWAY, RAMP0
FOOT_M = find(*plan.FOOT, RAMP0 - 40)      # the first step
AXIS = N8(np.subtract(plan.TOP, plan.FOOT))
def lay_parkway():
    top = np.array(plan.TOP, float); foot = np.array(plan.FOOT, float); r = np.array((AXIS[1], -AXIS[0]))
    put('si_fore', foot, -AXIS, plan.PLAZA, m=RAMP0, foot=False); put('si_steps', foot, -AXIS, plan.PLAZA, m=RAMP0, foot=False); put('si_ramp', at(RAMP0 - 16), -AXIS, plan.PLAZA, m=RAMP0, foot=False); put('si_museum', top, -AXIS, plan.SUMMIT, m=END, foot=False, scale=1.25)
    put('si_swann', plan.SWANN, -AXIS, height(LOGANIN) + .1, m=LOGANIN, foot=False); q = RAMP0 - 78; g = height(q) + .1; put('si_hedge', off(q, 21.5), way(q), g, m=q, foot=False); put('si_rider', off(q, 21.5), way(q), g + .3, m=q, foot=False); put('si_basin', off(q, -21.5), way(q), g, m=q, foot=False)
    for k, d in enumerate((24, 33, 42, 51, 60, 70)):      # close rows of bare trees both sides, as they stand before the steps
        for i, m in enumerate(np.arange(RAMP0 - 330, RAMP0 - (100 if d < 34 else 66), 8.5)):
            for sd in (-1, 1): p_ = off(m, sd * d, R.uniform(-1.2, 1.2)); put(('tr_plane', 'tr_oak', 'tr_elm')[(i + k) % 3], p_, (math.cos(i + k * 2), math.sin(i + k * 2)), float(land.ground(*p_)) - .05, m=m, scale=round(R.uniform(.72, .90), 2))
    for along, d, turn in ((455, -175, 25), (560, -250, 10), (690, -205, 30), (840, -290, 15)):      # four pale blocks of flats of 1959 on the river side
        f0 = foot - AXIS * along - r * -d * -1; put('fl_slab', f0, N8(AXIS * math.cos(math.radians(turn)) + r * math.sin(math.radians(turn))), float(land.ground(*f0)), m=RAMP0 - along, foot=False)
    TR = ['tr_oak', 'tr_plane', 'tr_elm']; i = 0
    for m in np.arange(PARKWAY + 60, RAMP0 - 335, 11.5):
        if LOGANIN - 45 < m < LOGANOUT + 45: continue
        for sd in (-1, 1):
            i += 1; d = half(m) + walk(m, sd)
            for k, e in enumerate((d + 6, d + 16, d + 25)): put(TR[(i + k) % 3], off(m, sd * e, R.uniform(-1.4, 1.4)), (math.cos(i * 2.1 + k), math.sin(i * 2.1 + k)), height(m) + (.1 if k else .12), m=m, scale=round(R.uniform(.82, 1.12), 2))
    for j, m in enumerate(np.arange(PARKWAY + 40, RAMP0 - 60, 17.0)):
        if LOGANIN + 10 < m < LOGANOUT - 10: continue
        for sd in (-1, 1): beside(f'st_flag{(j * 2 + (sd > 0)) % 6}', m, sd * (half(m) + .55), 'along' if sd < 0 else 'along', turn=R.uniform(-9, 9))
    for m in np.arange(PARKWAY + 30, RAMP0 - 40, 34.0):
        for sd in (-1, 1): beside('st_lampo', m, sd * (half(m) + 1.6))
    for m in np.arange(PARKWAY + 70, OVAL, 46.0):
        if not LOGANIN - 30 < m < LOGANOUT + 30:
            for sd in (-1, 1): beside('st_bench', m, sd * (half(m) + 3.9))
    A = [(m_, s_, n_, d_ + 9) for m_, s_, n_, d_ in [(PARKWAY + 90, -1, 'fl_e', 46), (PARKWAY + 150, 1, 'fl_b', 46), (PARKWAY + 190, -1, 'fl_a', 46), (PARKWAY + 250, 1, 'fl_c', 46), (PARKWAY + 300, -1, 'fl_d', 48), (PARKWAY + 330, 1, 'pa_hall', 44), (LOGANOUT + 120, 1, 'pa_hall', 46), (LOGANOUT + 150, -1, 'fl_b', 50), (LOGANOUT + 215, 1, 'pa_school', 48), (LOGANOUT + 250, -1, 'pa_school', 50), (LOGANOUT + 330, 1, 'fl_f', 50), (LOGANOUT + 350, -1, 'fl_d', 56), (LOGANOUT + 420, 1, 'pa_hall', 52), (LOGANOUT + 450, -1, 'fl_f', 52), (LOGANOUT + 520, 1, 'fl_a', 54), (LOGANOUT + 560, -1, 'fl_e', 62), (LOGANOUT + 620, 1, 'fl_c', 56), (LOGANOUT + 660, -1, 'fl_c', 56)]]
    for m, sd, n, d in A: n = modest(n, off(m, sd * d)); put(n, off(m, sd * d), -rd.right(m) * sd, height(m) + .05, m=m, foot=False)
    c = np.array(plan.SWANN); u, v = AXIS, r      # the circle: two like palaces on its north side, the rest open
    for a, n in ((-62, 'pa_court'), (52, 'pa_library')): p = c + v * 118 + u * a; put(n, p, -v, height(LOGANIN) + .1, m=LOGANIN, foot=False)
    for a, n in ((-70, 'fl_d'), (0, 'fl_a'), (66, 'fl_b')): p = c - v * 122 + u * a; n = modest(n, p); put(n, p, v, height(LOGANIN) + .1, m=LOGANIN, foot=False)
    for a in np.arange(0, 6.28, .33):
        for q in (33, 88): p = c + q * np.array((math.cos(a), math.sin(a))); math.hypot(*(at(find(*p, LOGANIN - 60, LOGANOUT + 60)) - p)) > 11 and put(TR[int(a * 3) % 3], p, (1, 0), height(LOGANIN) + .1, m=LOGANIN, scale=round(R.uniform(.8, 1.05), 2))
    for s in (-1, 1):      # the terraces beside the steps
        for a in range(-50, 10, 9):
            for b in (42, 52, 63): p = np.array(land.hillat(a, s * b)); put(TR[(a + b) % 3] if (a + b) % 5 else 'tr_pine', p, (1, 0), land.ground(*p) - .1, m=RAMP0, scale=round(R.uniform(.7, 1.0), 2))


TALL = {'fl_e': 78, 'fl_d': 68, 'fl_b': 59, 'fl_a': 52, 'fl_c': 42, 'fl_f': 36, 'pa_hall': 20}
def modest(a, p, k=1.0):
    """from the top of the steps nothing in the city may stand as high as the tower of City Hall: the model that is wanted, or the highest that keeps under it"""
    f = np.array(plan.TOP, float); t = np.array(plan.TOWER, float) - f; v = np.asarray(p, float) - f; d = float(np.hypot(*v))
    if a not in TALL or v @ N8(t) < 0: return a
    side = abs(math.degrees(math.asin(max(-1, min(1, float(v @ np.array((-t[1], t[0]))) / d / float(np.hypot(*t))))))); top = 25 - 9 + (.036 if side < 3.2 else .054) * d; return a if TALL[a] * k <= top else next((n for n in ('fl_d', 'fl_b', 'fl_a', 'fl_c', 'fl_f') if TALL[n] * k <= top), 'pa_hall')
def lay_centre():
    """City Hall, and the middle of the city round it: blocks of stone and brick, none higher than its tower"""
    n = N8(-way(BROAD2 + 700)); e = np.array((n[1], -n[0])); t = np.array(plan.TOWER, float); put('si_hall', t + n * 12.2, n, 12.0, m=HALLIN, foot=False)
    c = np.array(plan.CITYHALL, float); G = np.random.default_rng(76)
    for i in range(-9, 10):
        for j in range(-7, 6):
            p = c + e * (i * 95 + G.uniform(-14, 14)) + n * (j * 88 + G.uniform(-10, 10)); d = min(np.hypot(*(rd.L[::12] - p).T)); r = np.hypot(*(p - c))
            if d < 62 or r < 135: continue
            f0 = np.array(plan.TOP, float); g0 = N8(t - f0); w0 = p - f0; along = float(w0 @ g0); aside = abs(float(w0 @ np.array((g0[1], -g0[0]))))
            if 0 < along < 2060 and aside < 60 + along * .10: a = 'pa_hall' if G.random() < .5 else 'fl_f'; put(a, p, n if G.random() < .5 else e, land.ground(*p), m=HALLIN, foot=False, scale=round(float(G.uniform(.8, 1.0)), 2)); continue
            near = r < 520; a = G.choice(['fl_e', 'fl_d', 'fl_b', 'fl_a', 'pa_hall'] if near else ['fl_a', 'fl_b', 'fl_c', 'fl_f', 'fl_f', 'fl_c']); a = modest(str(a), p, 1.1); put(a, p, n if G.random() < .5 else e, land.ground(*p), m=HALLIN, foot=False, scale=round(float(G.uniform(.85, 1.15)), 2))


def apply(S, api):
    T = S['street'] = {'name': 'City houses', 'shadow': {}, 'skin': {'k': 1, 'y0': 12, 'y1': 24}, 'kit': 'models/philadelphia/town.json', 'kits': ['models/philadelphia/market.json', 'models/philadelphia/works.json'], 'fade': True, 'nearK': .25, **({} if os.environ.get('NOSEEN') else {'seen': 'models/philadelphia/seen.json'}), 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}
    lay_market(); lay_parkway(); lay_centre(); from . import town; town.lay(); api['put'], api['beside'] = put, beside
    if importlib.util.find_spec('philadelphia.life'): from . import life; life.stand(api)
    for q in ITEMS: x, z = rd.xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': round(float(q['m']), 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(x, 2), round(z, 2)], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', True)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    S['cityBlocks']['dayGlass'] = True; S['cityBlocks']['lightCellM'] = 3.6; print('  things', len(T['items']), 'fires', len(FIRES))
