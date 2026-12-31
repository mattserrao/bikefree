"""The city along the ride, chapter by chapter: which houses stand in a row, where a side street opens, what is parked, what crosses over. All metres are the ride's own. [philadelphia, 30 Dec 2026]"""
import math
import numpy as np
from . import city, forms, land, plan, rd, rows
from .city import R, BRICKS, N8, T_, beside, put, side_street
from .rd import *
from .rd import at, find, height, off, way
from .road import half, walk
SIZE = forms.SIZE; STREETS = []; CARS = []
RO = rows.ROWS; CO = [f'co_{k}' for k in 'abcdeghilmnopqrst']; LOFT = ['co_c', 'co_f', 'co_a', 'co_e', 'co_k', 'co_l', 'co_n', 'co_o', 'co_p', 'co_r', 'co_t', 'co_q']; ML = ['ml_a', 'ml_b', 'ml_c', 'ml_d', 'ml_f']
PAINT = ['#3b4a5c', '#6a2f28', '#c9bfa4', '#2f4a3c', '#7a6a4a', '#8a9296', '#4a3040', '#b08a3a', '#23282e', '#5a7a86']


def row(a, b, sd, kinds, every=112.0, first=60.0, back=0.0, wall=True, sides=True, skip=(), side_row=None, lamp=False, n=4):
    """houses wall to wall on one side from metre a to b, a side street every so often; back: that much behind the pavement"""
    m, last, nxt = a, [], a + first
    if not hasattr(kinds, '__call__'): K = kinds; kinds = lambda m: K
    while m < b - 3:
        s = next((q for q in skip if q[0] - 1 < m < q[1]), None)
        if s: m = s[1]; nxt = max(nxt, m + 30); continue
        if sides and m > nxt and b - m > 24 and not any(m < q[0] < m + 24 for q in skip): c = m + 5; side_street(c, sd, n=n, row=side_row or RO, first=back); STREETS.append((c, sd)); m += 10; nxt = m + every; continue
        k = kinds(m); A = R.choice([q for q in k if q not in last] or k); W = SIZE[A][0]; last = (last + [A])[-min(8, len(set(k)) - 1):]
        if m + W > b + 2: break
        if any(q[0] < m + W and m < q[1] for q in skip): m = max(q[1] for q in skip if q[0] < m + W and m < q[1]); continue
        q = m + W / 2; d = half(q) + walk(q, sd) + back + .02; f = 1 + 0 * d; g = 1 / max(.5, 1 - 0); beside(A, q, sd * d, paint=R.choice(BRICKS), m_=0) if False else put(A, off(q, sd * d), -rd.right(q) * sd, height(q) + T_, m=q, paint=R.choice(BRICKS)); m += (W + .02) * stretch(q, sd, d)
def stretch(m, sd, d):
    """how many metres of the ride a metre of house front takes, d m out in a bend"""
    p, q = off(m - 3, sd * d), off(m + 3, sd * d); return 6 / max(2.0, float(np.hypot(*(q - p))))
def lamps(a, b, every=34.0, d=.75, sides=(-1, 1)):
    for i, m in enumerate(np.arange(a, b, every)):
        for sd in sides: beside('st_lamp' if R.random() < float(np.interp(m, [GIRARD, COLLEGE, BREWERY], [1.15, .5, -.1])) else 'st_lampo', m + (every / 2 if sd > 0 else 0), sd * (half(m) + d))
def parked(a, b, sd, share=.6, skip=()):
    m = a
    while m < b:
        if R.random() < share and not any(abs(m - c) < 9 and s == sd for c, s in STREETS) and not any(q[0] - 4 < m < q[1] + 4 for q in skip): n = 'cn_' + R.choice('aabcd') + ('s' if R.random() < float(np.interp(m, [0, was(4000), was(8671), GIRARD + 140], [1, .8, .5, 0])) else ''); beside(n, m, sd * (half(m) - 1.12), 'back' if sd > 0 else 'along', y=height(m) + .02, turn=90 + R.uniform(-1.5, 1.5), paint=R.choice(PAINT)); CARS.append((m, sd))
        m += R.uniform(6.4, 9.5)
def drifts(a, b, share=.4):
    for m in np.arange(a, b, 7.0):
        for sd in (-1, 1): R.random() < share and beside('st_drift', m + R.uniform(-2, 2), sd * (half(m) - .22), y=height(m) + .01, turn=R.uniform(-2, 2), foot=False)
def heaps(a, b, k0, k1):
    """what was shovelled off the pavements: along the kerb and against the fronts, less and less"""
    for m in np.arange(a, b, 9.5):
        for sd in (-1, 1):
            if any(abs(m - c) < 11 and s == sd for c, s in STREETS): continue
            k = float(np.interp(m, [a, b], [k0, k1]))
            if R.random() < k: beside(f'st_heap{R.randrange(3)}', m + R.uniform(-1, 1), sd * (half(m) + .62), foot=False, turn=R.uniform(-2, 2), scale=round(R.uniform(.8, 1.0), 2))
            if R.random() < k * .5: beside(f'st_heap{R.randrange(3)}', m + R.uniform(-3, 3), sd * (half(m) + walk(m, sd) - .42), foot=False, turn=R.uniform(-2, 2), scale=round(R.uniform(.6, .8), 2))
MARKS = {1: [(GIRARD + 215, 'gi_diner', 0), (was(10590), 'gi_fire', 0), (was(12420), 'gi_coal', 0)], -1: [(GIRARD + 120, 'gi_bank', 1.2), (GIRARD + 430, 'gi_cinema', 0), (was(10660), 'gi_school', 0)]}      # what stands out along Girard Avenue: (metre, model, set back)
def gaps(sd): return [(m - SIZE[n][0] / 2 - .3, m + SIZE[n][0] / 2 + .3) for m, n, _ in MARKS[sd]]
def trees(a, b, sd, d, every, kinds=('tr_oak', 'tr_plane', 'tr_elm'), wob=2.5, sc=(.75, 1.1), ground=True):
    for m in np.arange(a, b, every): p = off(m + R.uniform(-wob, wob), sd * (d + R.uniform(-wob, wob))); put(R.choice(kinds), p, (math.cos(m), math.sin(m)), (land.ground(*p) if ground else height(m) + .1) - .05, m=m, scale=round(R.uniform(*sc), 2))


CREW = (COLLEGE2 + 390, BREWERY - 45)      # where the dirt bikes ride along
AWAKE, KETTLE = [], []      # who is up on the first street: (place, way he looks, height, what he does)
def alone():      # 0 to 0.3 km: rowhouses and marble steps, all asleep but three: a kitchen lit, a man at his snow, a door that opens
    at_ = {}
    for sd, want, street in ((1, [('ro_kitchen', 92), ('ro_i', 156)], 126), (-1, [('ro_open', 210)], 60)):      # wall to wall, each of the three when its place comes; one side street each
        m, last = -40.0, []
        while m < MORRIS + 1:
            if m > street: c = m + 5; side_street(c, sd, n=4); STREETS.append((c, sd)); m += 10; street = 1e9; continue
            if want and m + 2.4 > want[0][1]: A = want.pop(0)[0]; at_[A] = m + SIZE[A][0] / 2
            else: A = R.choice([q for q in RO if q not in last])
            W = SIZE[A][0]; q = m + W / 2; last = (last + [A])[-4:]; put(A, off(q, sd * (half(q) + walk(q, sd) + .02)), -rd.right(q) * sd, height(q) + T_, m=q, paint=R.choice(BRICKS)); m += W + .02
    K, D, B = at_['ro_kitchen'], at_['ro_open'], at_['ro_i']      # the kitchen (right), the open door (left), the man with the shovel (right)
    for sd in (-1, 1): parked(6, MORRIS - 20, sd, .5, skip=[(K - 8, K + 7), (B - 9, B + 5)] if sd > 0 else [(D - 12, D + 6)])
    p = off(K, half(K) + walk(K, 1)); X = rd.xz(*p); KETTLE[:] = [round(X[0], 1), round(height(K) + 3.0, 1), round(X[1], 1)]
    r, u, h = rd.right(B), way(B), height(B) + T_; p = off(B - .6, half(B) + 1.35); AWAKE.append((p, N8(-u - r * .35), h, 'fish')); f = N8(-u - r * .35); put('st_shovel', p + f * .42, f, h, m=B); [put(f'st_heap{i % 3}', off(B - 2.4 - 2.2 * i, half(B) + .55), -r, h, m=B, foot=False, scale=1.15) for i in range(3)]
    d0 = half(D) + walk(D, -1); p = off(D, -(d0 - .62)) + way(D) * -1.40 * 1; AWAKE.append((p, rd.right(D) - way(D) * .8, height(D) + T_ + .36, 'crossed'))
    lamps(10, MORRIS, 36); drifts(0, MORRIS, .75); [beside('st_steam', m, .4, y=height(m) + .01, foot=False) for m in (150, 262)]
def oldcity():      # 0.95 to 3.1: a street asleep, and what is awake in it: a chemist's, an hotel, a club at its last set, the press, a chapel; then sleeping lofts, the old state house
    HALL = HALL6 + 6; F = FITZWATER; S = {1: [(F + 370, 'nn_drugs'), (F + 690, 'nn_jazz'), (F + 880, 'nn_chapel')], -1: [(F + 520, 'nn_hotel'), (F + 785, 'nn_press')]}; Q = {1: [(HALL + 215, 'bd_clock')], -1: [(CHESTNUT + 75, 'bd_bank'), (HALL - 128, 'bd_club')]}
    hole = lambda L: [(m - SIZE[n][0] / 2 - .05, m + SIZE[n][0] / 2 + .05) for m, n in L]
    for sd in (-1, 1): row(F + 8, CHESTNUT - 15, sd, lambda m: RO + ['co_h', 'co_i', 'co_b'] if m < F + 420 else ['co_a', 'co_e', 'co_h', 'co_c', 'ro_d', 'ro_k', 'co_g', 'co_d', 'ro_b'], first=50 + 40 * (sd > 0), skip=hole(S[sd])); parked(F + 30, CHESTNUT - 30, sd, .42, skip=[(F + 768, F + 804)])
    row(CHESTNUT + 16, FRONT1 - 6, -1, lambda m: LOFT + ['co_h'], first=112, skip=hole(Q[-1])); row(CHESTNUT + 16, FRONT1 - 6, 1, lambda m: LOFT + ['co_h'], first=70, skip=[(HALL - 62, HALL + 62), *hole(Q[1])]); [parked(CHESTNUT + 40, FRONT1 - 20, sd, .3, skip=[(HALL - 60, HALL + 60)]) for sd in (-1, 1)]
    for sd in (-1, 1): [put(n, off(m, sd * (half(m) + walk(m, sd) + .02)), -rd.right(m) * sd, height(m) + T_, m=m, foot=False, paint=['#7a3c30', '#6a3a34'][n == 'nn_jazz']) for m, n in S[sd] + Q[sd]]
    m = F + 793; [put('ca_van', off(m + 7.4 * i - 3.7, -(half(m) - 1.2)), way(m), height(m) + .02, m=m) for i in range(2)]; r, u, h = rd.right(m), way(m), height(m) + T_      # the vans at the dock, and who loads them
    for a, d, f, c in ((-6, .9, 1, 'chat'), (-3.2, 1.3, -1, 'fish'), (1.4, .8, -1, 'look'), (4.6, 1.5, 1, 'fish')): AWAKE.append((off(m, -(half(m) + d)) + u * a, r * f + u * .3, h, c))
    for i in range(7): put('st_paper', off(m - 14 - 9 * i, R.uniform(-3, 3)), (math.cos(i), math.sin(i)), height(m) + .02, m=m - 14 - 9 * i, foot=False)
    m = F + 690; p = off(m, half(m) + 1.7) + way(m) * -1.2; f = N8(-rd.right(m) - way(m) * .8); AWAKE.append((p, f, height(m) + T_, 'fish')); put('bn_horn', p + f * .10, f, height(m) + T_ + .02, m=m, foot=False); AWAKE.append((p + way(m) * 1.9, -rd.right(m) - way(m), height(m) + T_, 'clap'))      # the trumpeter in the doorway
    put('si_hall1', off(HALL, half(HALL) + walk(HALL, 1) + 15), -rd.right(HALL), height(HALL) + T_, m=HALL, foot=False)
    for m in np.arange(HALL - 55, HALL + 56, 11): abs(m - HALL) > 6 and put('tr_elm', off(m, half(m) + 7.5), (math.cos(m), math.sin(m)), height(m) + .1, m=m, scale=.85)
    for i, s in enumerate((-1, 1)): put('pa_hall', off(HALL + s * 50, 34), -rd.right(HALL), height(HALL) + T_, m=HALL, foot=False, scale=.8)
    lamps(F + 14, FRONT1, 30); drifts(F, FRONT1, .45); M = was(2420); beside('ca_van', M, -(half(M) - 1.15), 'along', y=height(M) + .02, turn=90)
def water():      # 4.1 to 6.1: the avenue by the river
    q = land.QUAY_D; Q = land.quay; near = lambda m: Q(m) < 20
    m = DELAWARE + 40.0
    while m < FRANKFORD - 62:      # the quay's wall; where the river comes close it is level with the road, so that nothing hides the water
        p, r = off(m - 12, Q(m - 12)), off(m + 12, Q(m + 12)); u = N8(r - p); put('hb_wall', (p + r) / 2, np.array((-u[1], u[0])), height(m) - (.74 if near(m) else .1), m=m, foot=False); m += 23.4
    for m in map(was, (4640, 5060, 5300, 5700)): put('hb_pier', off(m, q + 1), -rd.right(m), height(m) - .1, m=m, foot=False)
    m = was(5490); put('hb_ship', off(m, 84), -rd.right(m), .2, m=m, foot=False)
    for i, m in enumerate(map(was, (4555, 4600, 5180, 5240, 5745))): put('hb_crane', off(m, q - 9), rd.right(m) if i in (0, 3) else -rd.right(m), height(m) - .1, m=m)
    for m in np.arange(DELAWARE + 44, FRANKFORD - 70, 16.0): put('hb_piles', off(m, Q(m) - 2.2), -rd.right(m), height(m) - .1, m=m)
    for m in np.arange(DELAWARE + 66, FRANKFORD - 70, 47.0): Q(m) > 26 and put('hb_cargo', off(m, q - 15 + R.uniform(-1.5, 1.5)), -rd.right(m), height(m) - .12, m=m)
    for a, b in land.NEAR:
        for m in np.arange(max(a, DELAWARE + 50), b, 58.0): put('st_bench', off(m, Q(m) - 3.4), rd.right(m), height(m) - .08, m=m)
    row(DELAWARE + 10, BFB - 60, -1, ['ml_b', 'ml_e', 'ml_d', 'ml_f'], every=70, first=80, back=4, n=3); row(BFB + 60, FRANKFORD - 14, -1, ['ml_e', 'ml_d', 'ml_b', 'ml_f', 'ml_a'], every=75, first=80, back=5, n=3)
    S0 = was(4950); put('hb_ship', off(S0, q + 9.6), -rd.right(S0), -.3, m=S0, foot=False); put('hb_gangway', off(S0 + 22, q - 9.6), -rd.right(S0), height(S0) - .1, m=S0, foot=False)      # the freighter along the quay, its gangway down
    for m in (S0 - 40, S0 - 6, S0 + 40): put('hb_cargo', off(m, q - 5.5), -rd.right(m), height(m) - .12, m=m)
    lamps(DELAWARE + 20, FRANKFORD, 42); drifts(DELAWARE, FRANKFORD, .5)
    for m in np.arange(DELAWARE + 80, FRANKFORD - 80, 23.0): R.random() < (0 if Q(m) < 26 or abs(m - was(4950)) < 84 else .5) and put('ca_box', off(m, q - 6.5), way(m), height(m) - .15, m=m)
    c = off(BFB, 0); u = N8((math.sin(math.radians(118)), math.cos(math.radians(118)))); v = np.array((u[1], -u[0])); y0 = 0.0      # the bridge crosses at right angles to the river
    put('br_tower', c + u * 118, u, y0, m=BFB, foot=False); put('br_tower', c + u * (118 + 533), u, y0, m=BFB, foot=False); put('br_anchor', c - u * 158, -u, 2.0, m=BFB, foot=False); put('br_anchor', c + u * (118 + 533 + 220), u, 2.0, m=BFB, foot=False)
    for i in range(-14, 28): put('br_span', c + u * (36 * i), -u, y0, m=BFB, foot=False)
    for d in (-60, -100): put('br_pier', c + u * d, u, 2.0, m=BFB, foot=False)
    city.BRIDGE = dict(c=c, u=u, v=v)
def finds():
    from . import life
    for m in life.QUAYFIRES: put('mk_drum', off(m, life.QF(m)), -rd.right(m), height(m) - .1, m=m)
    m = was(8440); put('st_gym', off(m, half(m) + walk(m, 1) + .02), -rd.right(m), height(m) + T_, m=m)      # the man at the bag
    m = next(c for c, s in CARS if s > 0 and c > GIRARD + 60); p = off(m, half(m) - 1.12) - way(m) * 1.85; put('mk_cat', p, -rd.right(m) + way(m) * .5, height(m) + .02 + .97, m=m)      # the cat on a warm bonnet
    beside('ca_dray', BREWERY - 186, -(half(BREWERY - 186) + 1.25), 'along', foot=False)
    # smoke from the mills and the brewery
    for q in list(city.ITEMS):
        if q['asset'] in ('ml_a', 'ml_c', 'ml_brew'):
            W, D = SIZE[q['asset']]; a = math.radians(-q['yaw']); f = np.array((math.sin(a), math.cos(a))); r = np.array((-f[1], f[0])); st = [(W / 2 - 5, D + 4, 36)] if q['asset'] != 'ml_brew' else [(16, 26, 39), (23, 26, 39)]
            for x, z, y in st: p = np.array(q['p']) - r * -x * -1 - f * z; X = rd.xz(*p); life.SMOKE.append([round(X[0], 1), round(q['y'] + y, 1), round(X[1], 1), 34, 5.5, '#b9b4c0', .55])
WORKERS = []
def packing():
    """the hall over the road, its rails full"""
    m0 = (PK0 + PK1) / 2; put('pk_front', at(PK0), -way(PK0), height(PK0) + .02, m=PK0, foot=False); put('pk_back', at(PK1), way(PK1), height(PK1) + .02, m=PK1, foot=False)
    for m in np.arange(PK0 + 6, PK1, 12.0):
        put('pk_bay', at(m), -way(m), height(m) + .0, m=m, foot=False)
        for sd in (-1, 1):
            for xr in (4.5, 6.5, 8.6):
                for a in np.arange(-5.2, 6, 1.72): R.random() < .86 and put(f'pk_beef{R.randrange(3)}', off(m + a + R.uniform(-.15, .15), sd * xr), -rd.right(m) * sd + way(m) * R.uniform(-.5, .5), height(m) + 3.06, m=m, foot=False, scale=round(R.uniform(.90, 1.06), 2))
    for a, d, sd, c in ((10, 3.95, -1, 'fish'), (19, 5.4, 1, 'look'), (30, 3.9, 1, 'wave'), (41, 5.5, -1, 'fish'), (52, 3.95, -1, 'clap'), (60, 5.5, 1, 'fish'), (70, 3.9, 1, 'chat'), (72, 3.95, 1, 'look'), (83, 5.5, -1, 'wave')): m = PK0 + a; WORKERS.append((off(m, sd * d), -rd.right(m) * sd - way(m) * .5, height(m) + .26, c)); a % 3 == 1 and put('pk_block', off(m, sd * (d + .1)) + way(m) * .9, -rd.right(m) * sd, height(m) + .26, m=m)
def kensington():      # 6.1 to 8.7: a shopping street, 700 m under the railway, mills and freight tracks
    for sd in (-1, 1): row(FRANKFORD + 18, ELIN - 160, sd, RO + CO, first=70 + 30 * (sd > 0)); row(ELIN - 145, ELIN - 14, sd, CO + LOFT, sides=False); row(ELIN + 14, ELOUT - 14, sd, CO, every=95, first=80 + 30 * (sd > 0)); row(ELOUT + 16, AMERICAN - 14, sd, lambda m: RO + ['ml_f'], every=120, first=70)
    for m in np.arange(ELIN + 6, ELOUT - 18, 15.0): beside('el_bay', m, 0, 'back', y=height(m) + .02, foot=False)
    for k, (a, s) in enumerate(((ELIN + 6, -1), (ELOUT - 18, 1))):      # it goes on over the roofs at both ends
        u = way(a) * s; [put('el_deck' if k and i < 2 else 'el_bay', at(a) + u * 15 * (i + (0 if s > 0 else 0)) + (u * 15 if s > 0 else 0), (-u if s > 0 else -u), height(a) + .02, m=a, foot=False) for i in range(0, 16)]
    for m in np.arange(ELIN + 28, ELOUT - 20, 30.0): beside('el_lamp', m, 0, 'back', y=height(m) + 5.3, foot=False)
    beside('el_station', ELIN + 330, 0, 'back', y=height(ELIN + 330) + .02, foot=False)
    row(AMERICAN + 16, GIRARD - 14, -1, ML, every=80, first=60, back=3, n=3, skip=[(PK0 - 3.4, PK1 + 3.4)]); row(AMERICAN + 16, GIRARD - 14, 1, ML, every=80, first=95, back=3, n=3, skip=[(PK0 - 3.4, PK1 + 3.4), (was(8440) - 4, was(8440) + 4.4)]); parked(FRANKFORD + 30, ELIN - 170, 1, .5); parked(FRANKFORD + 30, ELIN - 170, -1, .5); [parked(AMERICAN + 40, GIRARD - 40, sd, .35, skip=[(PK0 - 9, PK1 + 9)]) for sd in (-1, 1)]; packing()
    lamps(FRANKFORD + 10, ELIN, 32); lamps(ELOUT + 10, GIRARD, 34); drifts(FRANKFORD, GIRARD, .4)
def girard():      # 8.7 to 13.1: shops wake; the college behind its wall; the brewery
    W0, W1 = COLLEGE - 40, COLLEGE2 + 10
    ch = GIRARD + 540
    for sd in (-1, 1): row(GIRARD + 16, BROAD1 - 6, sd, lambda m: CO + RO if m < GIRARD + 380 else CO + LOFT + ['ro_d', 'ro_h'], first=80 + 40 * (sd > 0), skip=sorted(gaps(sd) + ([(ch - 10, ch + 12)] if sd > 0 else []))); parked(GIRARD + 40, BROAD1 - 30, sd, .45); side_street(BROAD1, sd, n=6, row=CO); STREETS.append((BROAD1, sd)); row(BROAD1 + 6, W0 - 30, sd, lambda m: CO + RO, first=80 + 40 * (sd < 0), skip=gaps(sd)); [beside('tr_small', m, sd * (half(m) + .8), foot=False, scale=round(R.uniform(.62, .8), 2)) for m in np.arange(BROAD1 + 30, W0 - 40, 19.0) if not any(abs(m - c) < 8 and s == sd for c, s in STREETS)]; parked(BROAD1 + 40, W0 - 40, sd, .45)
    for sd in (-1, 1): [beside(n, m, sd * (half(m) + walk(m, sd) + .02 + e), foot=False) for m, n, e in MARKS[sd]]
    beside('co_church', ch, half(ch) + walk(ch, 1) + 3, foot=False)
    # the college: its wall on the right hand of the road that goes round it, the temple behind
    for m in np.arange(W0, W1, 24.0): abs(m - (COLLEGE + 210)) > 14 and beside('si_wall', m, half(m) + walk(m, 1) + .3, foot=False)
    g = COLLEGE + 210; beside('si_gate', g, half(g) + walk(g, 1) + .3, foot=False); put('si_college', off(g, 96), -rd.right(g), height(g) + .3, m=g, foot=False); trees(W0 + 20, W1 - 20, 1, half(W0) + 16, 15, ground=True); trees(W0 + 20, W1 - 20, 1, half(W0) + 36, 21, ground=True)
    row(W0 - 20, W1, -1, RO, first=90); parked(W0, W1, -1, .5)
    for m, i in ((COLLEGE + 6, 0), (COLLEGE + 55, 3), (COLLEGE + 104, 1), (COLLEGE + 153, 2), (COLLEGE + 285, 4)): beside(f'mu_{i}', m, half(m) + walk(m, 1) + .20, foot=False)      # the gym's murals on the college's wall
    B = BREWERY - 190
    for sd in (-1, 1): row(W1 + 20, BREWERY - 60, sd, lambda m: RO + ['co_b', 'co_d', 'co_i'], first=60 + 50 * (sd > 0), skip=[(B - 42, B + 42)] if sd < 0 else gaps(1)); parked(W1 + 30, CREW[0] - 40, sd, .4)
    beside('ml_brew', B, -(half(B) + walk(B, -1) + 1.5), foot=False, paint='#7e4636')
    lamps(GIRARD + 12, BREWERY - 30, 34); drifts(GIRARD, BREWERY - 40, .3)
def river():      # 13.1 to 14.85: down to the Schuylkill, the boathouses, evergreens before the museum's hill
    for sd in (-1, 1): trees(BREWERY + 6, KELLY + 30, sd, half(BREWERY) + 9, 11); trees(BREWERY + 6, KELLY + 60, sd, half(BREWERY) + 21, 14)
    for d, e in ((9, 13), (19, 15), (31, 17)): trees(KELLY + 40, FAIRMOUNT - 60, -1, half(KELLY) + d, e, ('tr_oak', 'tr_elm', 'tr_plane', 'tr_pine', 'tr_pine2'), 4)
    trees(KELLY + 60, BOATS - 60, 1, 11.5, 46, ('tr_plane', 'tr_elm'), 2)
    for m in np.arange(BREWERY - 20, SEDGLEY, 9.0):      # the far bank's woods
        for d in (150, 185, 230, 290): p = off(m + R.uniform(-5, 5), d + R.uniform(-16, 16)); g = land.ground(*p); g > .8 and put(R.choice(('tr_oak', 'tr_elm', 'tr_plane', 'tr_oak', 'tr_pine')), p, (math.cos(m), math.sin(m)), g - .1, m=m, scale=round(R.uniform(.9, 1.3), 2))
    trees(FAIRMOUNT - 14, FAIRMOUNT + 46, 1, half(FAIRMOUNT) + 7, 5.5, ('tr_pine',), 1.2, (.6, .85), False)
    for i, m in enumerate(np.linspace(BOATS + 22, SEDGLEY - 24, 11)): put('bh_' + 'abcdeadbeca'[i], off(m, half(m) + walk(m, 1) + 7.5), -rd.right(m), height(m) + .1, m=m, foot=False)
    lamps(KELLY + 20, SEDGLEY, 40, sides=(1,)); trees(SEDGLEY + 14, FAIRMOUNT - 10, 1, half(SEDGLEY) + 9, 7.5, ('tr_pine', 'tr_pine2'), 2.0, (.95, 1.25)); trees(SEDGLEY + 8, FAIRMOUNT - 20, 1, half(SEDGLEY) + 17, 8, ('tr_pine', 'tr_pine', 'tr_oak'), 2.5, (.95, 1.3))
    for m in np.arange(KELLY + 60, BOATS - 40, 58.0): beside('st_bench', m, half(m) + 2.2, 'away')
BAND = []
def square(q):
    """a small park between the houses, its bandstand, and the school's band drawn up at the kerb"""
    d0 = half(q) + walk(q, -1); h = height(q) + T_; r, u = rd.right(q), way(q); put('bn_stand', off(q, -(d0 + 19)), r, h - .1, m=q, foot=False); put('ci_star', off(q, -(d0 + 19)), r, h - .06, m=q, foot=False, scale=.72)
    for a in (-19, -10, 10, 19):
        for d in (7, 31, 40): put(R.choice(('tr_oak', 'tr_plane', 'tr_elm')), off(q, -(d0 + d)) + u * a, (math.cos(a), math.sin(a)), h - .1, m=q, scale=.72)
    for a in np.arange(-21, 22, 4.9): put(R.choice(RO), off(q, -(d0 + 48)) + u * a, r, h, m=q, paint=R.choice(BRICKS))
    [put('st_bench', off(q, -(d0 + 12)) + u * a, r, h - .1, m=q) for a in (-9, 9)]; f = N8(r - u * .35)
    for i in range(4):
        for j in range(5):
            p = off(q, -(half(q) + 1.0 + 1.25 * i)) + u * (-5.4 + 2.7 * j + .5 * (i % 2)); BAND.append((p, f, h, 'fish' if i < 3 else 'hips')); n = ['bn_horn', 'bn_snare', 'bn_horn', 'bn_tuba'][i] if (i, j) != (3, 2) else 'bn_drum'; put(n, p + f * (.10 if n == 'bn_horn' else .34 if n == 'bn_snare' else .38 if n == 'bn_drum' else .0), f, h, m=q, foot=False)
def fairmount():      # 14.85 to 16.6: the old prison, then low roofs on the right and the sun
    P0, P1 = was(15560), was(15790); mid = (P0 + P1) / 2; SQ = CREST + 372; E1, E2 = CREST + 300, CREST + 520
    row(FAIRMOUNT + 30, BROAD2 - 14, -1, lambda m: RO + ['co_b', 'co_d', 'co_g', 'co_i'], first=70, skip=[(P0 - 4, P1 + 4), (SQ - 23, SQ + 23)]); row(FAIRMOUNT + 52, was(15500), 1, RO + ['co_g', 'co_i'], first=90); row(was(15500), CREST + 260, 1, ['ro_b', 'ro_e', 'ro_g', 'ro_i'], every=64, first=30, back=0, n=0 or 2); row(CREST + 260, BROAD2 - 14, 1, lambda m: ['ro_b', 'ro_e', 'ro_g', 'ro_i', 'co_b', 'co_d'], first=50, skip=[(E1 - SIZE['gi_fire'][0] / 2, E1 + SIZE['gi_fire'][0] / 2), (E2 - 9, E2 + 9)]); square(SQ); beside('gi_fire', E1, half(E1) + walk(E1, 1) + .02, foot=False); beside('co_church', E2, half(E2) + walk(E2, 1) + 3, foot=False); [put('bn_flags', at(m), way(m), height(m) + T_, m=m, foot=False) for m in np.arange(CREST + 40, BROAD2 - 24, 23.0)]
    for m in np.arange(P0 + 15, P1, 30.0): abs(m - mid) > 24 and beside('si_prison', m, -(half(m) + walk(m, -1) + 5), foot=False)
    beside('si_keep', mid, -(half(mid) + walk(mid, -1) + 3), foot=False); [parked(FAIRMOUNT + 50, BROAD2 - 30, sd, .4, skip=[(P0, P1), (SQ - 26, SQ + 26)] if sd < 0 else [(E1 - 9, E1 + 9)]) for sd in (-1, 1)]; lamps(FAIRMOUNT + 20, BROAD2, 34)
def glints(S):
    """what the harbour's lamps draw on the black water: the quay's, the piers', the ship's, and the far shore's"""
    q = land.QUAY_D; P = []; ll = lambda p: [round(float(v), 7) for v in plan.ll(p[0], p[1])]
    for m in np.arange(DELAWARE + 60, FRANKFORD - 70, 23.0): P.append([*ll(off(m, land.quay(m) + R.uniform(24, 60))), R.choice(['#ffcf94', '#ffb870', '#ffe0b4']), round(R.uniform(16, 30)), round(R.uniform(.7, 1.3), 1)])
    for m in map(was, (4640, 5060, 5300, 5700)):
        for d, e in ((60, 15), (112, 15), (118, -8), (118, 4)): P.append([*ll(off(m + e, q + d)), '#ffc888', 46, 1.4])
    for a, b, d in ((DELAWARE, was(4600), 620), (was(4600), FRANKFORD, 560)):
        for m in np.arange(a, b, 26.0): P.append([*ll(off(m, d + R.uniform(-60, 60))), R.choice(['#ffc07a', '#ffd8a8', '#cfe0ff', '#ff9a5a']), round(R.uniform(90, 190)), round(R.uniform(1.6, 3.0), 1)])
    S['glints'] = {'points': P, 'waterM': .5, 'k': 1.0, 'reachM': 900}
def link():      # 4.1: down to the river past the fish dock's sheds, lamps both sides; 18.2 to 18.6: the open square beside City Hall, planted
    a, b = FRONT1 + 22, DELAWARE - 24
    for sd in (-1, 1):
        lamps(a, b, 26, sides=(sd,)); [beside('hb_cargo', m, sd * (half(m) + walk(m, sd) + 6.5), foot=False) for m in np.arange(a + 8, b, 24.0)]; [parked(a + 6, b, sd, .5)]
    A = HALLOUT + 20; B = PARKWAY + 70; TR = ('tr_oak', 'tr_plane', 'tr_elm')
    for i, m in enumerate(np.arange(A, B, 10.5)):
        for sd in (-1, 1):
            for k, d in enumerate((7, 17, 27, 40, 54)):
                p = off(m, sd * (half(m) + walk(m, sd) + d)); q = min(np.hypot(*(rd.L[::6] - p).T))
                if q < half(m) + walk(m, sd) + 5 or any(np.hypot(*(np.array(z['p']) - p)) < (34 if z['asset'][:3] in ('fl_', 'pa_') else 6) for z in city.ITEMS if z['asset'][:3] in ('fl_', 'pa_', 'tr_') and abs(z['p'][0] - p[0]) < 40): continue
                put(TR[(i + k) % 3], p, (math.cos(i + k), math.sin(i + k)), land.ground(*p) - .05, m=m, scale=round(R.uniform(.8, 1.05), 2))
        i % 3 == 1 and [beside('st_bench', m, sd * (half(m) + walk(m, sd) + 1.4)) for sd in (-1, 1)]
def broad():      # 14.7 to 16.1: the great street to City Hall, no two landmarks alike side by side
    a, b = BROAD2 + 18, HALLIN - 58; C1, C2 = was(17051), was(17323)
    G = {-1: [(a + 70, 'hotel'), (a + 215, 'opera'), (a + 322, 'clock'), (a + 505, 'motors'), (a + 640, 'deco'), (a + 790, 'bank'), (a + 930, 'club'), (a + 1080, 'hotel'), (a + 1220, 'clock')], 1: [(a + 110, 'bank'), (a + 230, 'deco'), (a + 395, 'club'), (a + 555, 'motors'), (a + 790, 'clock'), (a + 920, 'opera'), (a + 1070, 'deco'), (a + 1235, 'bank')]}
    for sd in (-1, 1):
        S = [(m - SIZE['bd_' + n][0] / 2 - .05, m + SIZE['bd_' + n][0] / 2 + .05) for m, n in G[sd] if m < b - 14]; row(a, b, sd, lambda m: LOFT + ['co_h', 'co_s'] if m < was(17200) else ['co_f', 'co_k', 'co_t', 'co_r', 'co_p', 'co_c'], every=120, first=140 + 50 * (sd > 0), skip=sorted(S + ([(C1 - 11, C1 + 11)] if sd < 0 else [(C2 - 23, C2 + 23)])))
        for i, (m, n) in enumerate(G[sd]): m < b - 14 and put('bd_' + n, off(m, sd * (half(m) + walk(m, sd) + .02)), -rd.right(m) * sd, height(m) + T_, m=m, foot=False)
    beside('co_church', C1, -(half(C1) + walk(C1, -1) + 2), foot=False); beside('pa_hall', C2, half(C2) + walk(C2, 1) + 1, foot=False); lamps(BROAD2 + 10, HALLOUT, 30)
    for i, m in enumerate(np.arange(BROAD2 + 40, HALLIN - 100, 44.0)): [beside(f'st_flag{int(m) % 6}', m, sd * (half(m) + .55), 'along') for sd in (-1, 1)]; [beside('ci_urn', m + 22, sd * (half(m) + 1.3), foot=False) for sd in (-1, 1)]; i % 5 == 2 and beside('ci_clock', m + 11, (1 if i % 2 else -1) * (half(m) + 1.2), 'along', foot=False)
def gardens():
    """before City Hall and in the open square behind it: long beds, urns, a clock, a founder in bronze, stars in the pavement"""
    c = np.array(plan.CITYHALL, float); free = lambda p, r: max(abs(v) for v in (p - c) @ np.c_[way(BROAD2 + 700), rd.right(BROAD2 + 700)]) > 74 + r and min(np.hypot(*(rd.L[HALLIN - 300:PARKWAY + 200:4] - p).T)) > r + 7.5; done = []
    def lay(n, p, f, r, m): any(np.hypot(*(p - q)) < r + s for q, s in done) or not free(p, r) or (done.append((p, r)), put(n, p, f, height(m) + T_ - (.0 if n != 'ci_star' else .02), m=m, foot=False))
    for m, d, n, r in ((HALLIN - 84, 25, 'ci_star', 9), (HALLOUT - 6, -27, 'ci_star', 9), (HALLOUT + 74, 27, 'ci_star', 9), (HALLIN - 84, 25, 'ci_founder', 0), (HALLOUT - 6, -27, 'ci_founder', 0), (HALLOUT + 74, 27, 'ci_founder', 0)): p = off(m, d); (n == 'ci_founder' and free(p, 3) and put(n, p, -rd.right(m) * np.sign(d), height(m) + T_, m=m, foot=False)) or n == 'ci_star' and lay(n, p, way(m), r, m)
    for i, m in enumerate(np.arange(HALLIN - 130, PARKWAY + 60, 15.5)):
        for sd in (-1, 1):
            for k, e in enumerate((3.6, 14.5, 26)): d = sd * (half(m) + walk(m, sd) + e); lay('ci_bed', off(m, d), rd.right(m), 5.2, m)
            q = m + 7.7; p = off(q, sd * (half(q) + walk(q, sd) + 1.0)); free(p, -2.0) and put('ci_urn' if i % 3 else 'ci_clock', p, way(q), height(q) + T_, m=q, foot=False)
def corner(C, sd, kinds, a=16.0, b=16.0, back=0.0):
    """the outside of a bend: both rows go on to where they meet, so that a front stands straight ahead of whoever comes"""
    m0, m1 = C - a, C + b; d0, d1 = half(m0) + walk(m0, sd) + back, half(m1) + walk(m1, sd) + back; p, q = off(m0, sd * d0), off(m1, sd * d1); u, v = way(m0), way(m1); s, t = np.linalg.solve(np.c_[u, v], q - p); h = height(C) + T_
    for o, w, L, m in ((p, u, s, m0), (q, -v, t, m1)):
        x = 0.0
        while x < L - 1.5: A = R.choice([k for k in kinds if SIZE[k][0] < L - x + 3.2] or ['ro_e']); W = SIZE[A][0]; f = -rd.right(m) * sd; put(A, o + w * (x + W / 2), f, h, m=m, paint=R.choice(BRICKS)); x += W + .02
    put('st_plaza', off(C, -sd * (half(C) + walk(C, -sd) + 4.2)), way(C), height(C) + T_ - .02, m=C, foot=False)
def corners():
    F2 = find(*plan.e(2609, 2085)[:2], FRANKFORD + 200, ELIN); corner(CHESTNUT, -1, LOFT + ['co_h']); corner(F2, 1, CO + RO); corner(ELIN, -1, CO, 18, 18); corner(ELOUT, 1, CO + RO, 18, 18); corner(AMERICAN, 1, ['ml_f'] + RO, 18, 18); corner(GIRARD, -1, CO + RO, 18, 18); corner(BROAD2, -1, LOFT, 18, 20)
def far_blocks():
    """the rest of the city, block by block, wherever the ride's own houses do not stand"""
    from scipy.spatial import cKDTree
    T = cKDTree(rd.L[::4]); P = np.array([q['p'] for q in city.ITEMS if q['asset'][:3] in ('ro_', 'co_', 'ml_', 'fl_', 'pa_', 'si_', 'bh_', 'hb_', 'br_', 'tr_', 'ms_')]); Q = cKDTree(P); u, v = N8(way(1500)), rd.right(1500); n = 0; from shapely.geometry import Point; W = land.WATER.buffer(45)
    for i in range(-40, 42):
        for j in range(-46, 48):
            p = np.array((0.0, 0.0)) + v * i * 116 + u * j * 76; d, k = T.query(p)
            if d > 1150 or d < 72 or Q.query(p)[0] < 58 or W.contains(Point(*p)): continue
            a, b = land.onhill(p[0], p[1]);
            if -260 < a < 330 and abs(b) < 260 or (p[0] < -1480 and p[1] > 1500): continue      # (the museum's park and the hills by the river stay open)
            if d > 620 and (i + j) % 2: continue
            mid = np.hypot(*(p - plan.CITYHALL)); kind = 'e' if mid < 650 else R.choice('abcd'); put('bk_' + kind, p, u if (i % 2) else -u, land.ground(*p), m=float(k * 4), foot=False); n += 1
    print('  blocks', n)
def lay():
    for f in (alone, oldcity, water, kensington, girard, river, fairmount, broad, gardens, link, corners, finds, far_blocks): f()
    for a, b, k0, k1 in ((0, MORRIS - 12, 1, 1), (FITZWATER + 8, CHESTNUT - 14, .9, .7), (CHESTNUT + 14, FRONT1 - 10, .7, .6), (DELAWARE + 20, FRANKFORD - 12, .6, .5), (FRANKFORD + 14, ELIN - 12, .5, .45), (ELOUT + 14, GIRARD - 12, .45, .4), (GIRARD + 14, COLLEGE - 50, .36, .22), (COLLEGE - 30, BREWERY - 40, .2, .06)): heaps(a, b, k0, k1)
    walls = [q['p'] for q in city.ITEMS if q['asset'][:3] == 'mu_']; city.ITEMS[:] = [q for q in city.ITEMS if not (q['asset'][:7] == 'st_lamp' and any(np.hypot(*np.subtract(q['p'], w)) < 13 for w in walls))]
    city.ITEMS[:] = [q for q in city.ITEMS if not (PK0 - 7 < q['m'] < PK1 + 7 and (q['asset'][:7] in ('st_lamp', 'st_lamo', 'st_heap', 'st_drif', 'st_mout', 'st_side') or q['asset'][:3] == 'cn_') and np.hypot(*(np.array(q['p']) - at(q['m']))) < 40)]; CARS[:] = [c for c in CARS if not PK0 - 7 < c[0] < PK1 + 7]
