"""Who and what lives in Monaco on race day: yachts at every quay, lamps, palms, cafe tables, flags, people; the great moment (fireworks over the harbour on the last lap) and the small finds (old racing cars before the pits, a waiter, a party on a sun deck, washing and a cat over the climb). [monaco, 27 Dec 2026]"""
import math, random
import numpy as np
from shapely.geometry import LineString, Point
from . import land, plan, rd, things, ways
from .city import G, N8, SIZE
from .land import foot
from .rd import CHICANE, DEVOTE, END, HAIRPIN, LAST, MASSENET, MIRABEAU, POOL, PORTIER, RASCASSE, ROAD, SQUARE, TABAC, TUN0, TUN1, at, find, height, off, way
T_ = ways.QTOP; BOATS = {'yb_1': (14, 4.4), 'yb_7': (18, 5), 'yb_2': (24, 6.2), 'yb_3': (38, 8.2), 'yb_4': (38, 8.2), 'yb_party': (38, 8.2), 'yb_5': (58, 11), 'yb_6': (78, 13.5), 'yb_s1': (12, 3.8), 'yb_s2': (20, 5.2), 'yb_tender': (7, 2.4)}
AFLOAT = []
LANE = rd.strip(TUN0 + 4, TUN1 - 2, -82, -60)      # the speedboat's own water along the tunnel
POOL_E = 1
KNOTS = []      # people in little groups on the forecourts: (place, how many, height)


def stand(api):
    put, beside = api['put'], api['beside']; R = random.Random(78)
    def boat(k, p, b, gap=.9):
        """a boat with its middle at p, its bow towards b"""
        L, B = BOATS[k]; b = N8(b); t = np.array((-b[1], b[0])); p = np.array(p, float); from shapely.geometry import Polygon
        g = Polygon([p + b * L / 2 + t * B / 2, p + b * L / 2 - t * B / 2, p - b * L / 2 - t * B / 2, p - b * L / 2 + t * B / 2])
        if g.difference(land.SEA).area > .4 or g.intersects(LANE) or any(g.distance(q) < gap for q in AFLOAT): return False
        AFLOAT.append(g); put(k, p, (-b[1], b[0]), y=.05); return True
    def shore(m):      # how far to the left the water begins
        for d in np.arange(6, 34, .5):
            if land.SEA.contains(Point(*off(m, -d))): return d
    # ---- stern to the quay, bows to the harbour, all along the street
    n = 0
    boat('yb_party', off(2215, -((shore(2215) or 9) + 21)), -rd.right(2215))
    for a, b, big in ((CHICANE + 40, TABAC - 10, ['yb_3', 'yb_4', 'yb_2', 'yb_3', 'yb_s2']), (TABAC + 12, POOL + 20, ['yb_2', 'yb_7', 'yb_s2', 'yb_1', 'yb_3']), (2640, RASCASSE - 20, ['yb_7', 'yb_2', 'yb_s1', 'yb_1', 'yb_s2'])):
        m = a
        while m < b:
            k = R.choice(big); d = shore(m); L = BOATS[k][0]
            if d and boat(k, off(m, -(d + 1.8 + L / 2)), -rd.right(m)): n += 1; m += BOATS[k][1] * .5
            m += 2.5
    # ---- pontoons where the real ones lie, boats on both sides of each
    for P in land.O['piers']:
        ln = LineString(P); c = list(ln.simplify(1).coords)
        if ln.length < 30: continue
        a, b = max(((c[i], c[j]) for i in range(len(c)) for j in range(i)), key=lambda q: math.dist(*q)); a, b = np.array(a), np.array(b); u = N8(b - a); t = np.array((-u[1], u[0])); L = math.dist(a, b)
        for s in np.arange(6, L - 3, 12): p = a + u * s; land.SEA.contains(Point(*p)) and put('hb_pontoon', p, t, y=0)
        for sd in (-1, 1):
            s = 5
            while s < L - 4:
                k = R.choice(['yb_1', 'yb_s1', 'yb_7', 'yb_2', 'yb_s2', 'yb_1', 'yb_s1']); n += boat(k, a + u * s + sd * t * (1.8 + BOATS[k][0] / 2), sd * t); s += BOATS[k][1] * .5 + 2.2
    # ---- the great ones along the moles and at anchor
    for k, p, b in (('yb_6', (150, -36), (.17, -1)), ('yb_5', (236, 10), (.2, -1)), ('yb_6', (300, -150), (.66, .75)), ('yb_5', (60, -290), (1, .2)), ('yb_5', (20, -130), (.9, -.3)), ('yb_4', (-70, -210), (1, .1)), ('yb_3', (110, -170), (-1, .2)), ('yb_5', (560, 180), (.3, 1)), ('yb_6', (690, 20), (-.4, 1)), ('yb_3', (600, 330), (1, .4)), ('yb_5', (520, -260), (1, .3))): n += boat(k, p, b, 4)
    for _ in range(260):
        p = (R.uniform(-220, 200), R.uniform(-400, 40)); n < 190 and boat(R.choice(['yb_1', 'yb_s1', 'yb_tender', 'yb_s2']), p, (R.choice((-1, 1)), R.uniform(-.4, .4)), 9) and (n := n + 1)
    for p in ((176, -92), (206, -178)): put('hb_light', p, y=3.4)
    put('hb_mole', (506, 556), (0, -1), y=0); put('hb_light', (506, 490), y=2.1, scale=1.25); [boat(k, (506 + sd * 7.5, y), (0, 1), .4) for k, sd, y in (('yb_s1', 1, 528), ('yb_1', -1, 512), ('yb_s2', -1, 536), ('yb_7', 1, 508))]      # Portier's mole with its light
    for x in range(462, 690, 13): p = (x, 562); land.ground(*p) > 2 and (put('tr_palm2', p, (1, 0), y=3.2), G.add(Point(*p).buffer(.8)))
    print('  afloat', len(AFLOAT))
    # ---- lamps on alternate sides, masts over the stands, palms along the water
    TERR = rd.strip(HAIRPIN + 8, HAIRPIN + 116, *sorted((ways._side(HAIRPIN + 63, 1180) * 5.9, ways._side(HAIRPIN + 63, 1180) * 13)))      # (the planted terrace between the Hairpin's legs)
    VIEW = LineString([at(745), land.CASINO[0]]).buffer(15).difference(ROAD.buffer(9))      # (the first look at the Casino)
    free = lambda p, r=.8, road=6.0: land.ROCK.distance(Point(*p)) > r and not VIEW.contains(Point(*p)) and not G.hit(Point(*p).buffer(r), .05) and ROAD.distance(Point(*p)) > road and not TERR.contains(Point(*p)) and not land.SEA.buffer(.4).contains(Point(*p))
    for i, m in enumerate(np.arange(10, END - 8, 25)):
        if TUN0 - 6 < m < TUN1 + 6: continue
        for sd in ((-1, 1) if i % 2 else (1, -1)):
            if free(off(m, sd * 6.3), .4, 5.8): beside('st_lamp', m, sd * 6.3, 'along'); break
    for a, b, d, step, k in ((LAST + 40, END - 300, -8.4, 13, 2), (CHICANE - 90, CHICANE - 40, 8.0, 9, 2), (PORTIER + 4, TUN0 - 6, 8.6, 9, 1), (TABAC - 4, POOL, -8.0, 14, 2), (2660, RASCASSE - 20, -8.2, 14, 1), (RASCASSE + 8, LAST + 20, -9, 8, 2), (MIRABEAU + 30, HAIRPIN - 40, 8.4 if ways._side(MIRABEAU + 90, 1300) < 0 else -8.4, 10, 3)):
        for m in np.arange(a, b, step): p = off(m, d); free(p) and put(f'tr_palm{k}', p, (R.uniform(-1, 1), R.uniform(-1, 1)), y=height(m) + .05, scale=R.uniform(.88, 1.12)); G.add(Point(*p).buffer(.7)) if free(p) else None
    # ---- Casino Square: a ring of palms, flower beds, tables, a waiter; gardens running up behind the cafe
    c = np.array((150, 356)); inside = lambda p, r=1: land.SQ.buffer(-r).contains(Point(*p)) and ROAD.distance(Point(*p)) > 7.8
    for i in range(10): a = i / 10 * 6.283; p = c + 10.5 * np.array((math.cos(a), math.sin(a))); inside(p) and put('gd_bed', p, N8(c - p), y=43.65)
    for i, m in enumerate(np.arange(SQUARE - 120, SQUARE + 50, 11)):
        for sd in (-1, 1): p = off(m, sd * (10.5 if sd > 0 else 15.6)); inside(p) and math.dist(p, c) > 9 and put('st_lamp' if i % 3 == 1 else 'tr_palm1', p, way(m), y=43.65, scale=1 if i % 3 == 1 else R.uniform(.9, 1.1))
    cf = np.array(land.CAFE[0]); f = N8(land.CAFE[1]); t = np.array((-f[1], f[0]))
    for i in range(7):
        for r in (5.6, 9.4): p = cf + t * (-15 + 5 * i) + f * r; ROAD.distance(Point(*p)) > 7.6 and put('st_cafe', p, f, y=43.7, foot=True, paint=['#c8202c', '#f7f5f0'][(i + int(r)) % 2])
    m = SQUARE - 34; p = off(m, -7.0); put('fi_waiter', p, rd.right(m), y=height(m) + T_, scale=1.12, foot=True)
    cs = np.array(land.CASINO[0]); f = N8(land.CASINO[1]); t = np.array((-f[1], f[0]))
    for s in (-1, 1):
        for i in range(4): p = cs + t * s * (13 + 6.6 * i) + f * (7 + (i % 2) * 5); ROAD.distance(Point(*p)) > 8 and put('gd_bed' if i % 2 else 'tr_palm1', p, f, y=43.7)
        for i in range(3): p = cs + t * s * 13 + f * (10 + 10 * i); inside(p) and put('st_lamp', p, f, y=43.7)
    for i, m in enumerate(np.arange(SQUARE - 72, SQUARE - 6, 5.2)):      # a row of open tourers drawn up along the square, noses to the road
        p = off(m, -11.6); u = way(m); r = rd.right(m); g_ = .82 * r + .57 * u
        if land.SQ.buffer(-1).contains(Point(*p)) and ROAD.distance(Point(*p)) > 9.4: put(f'fi_tour{i % 6}', p, g_, y=43.68, foot=True, scale=1.12); G.add(Point(*p).buffer(2.4))
    for i in range(5): p = np.array(land.HOTEL[0]) + N8(land.HOTEL[1]) * 9.5 + np.array((-N8(land.HOTEL[1])[1], N8(land.HOTEL[1])[0])) * (-14 + 7 * i); ROAD.distance(Point(*p)) > 9 and inside(p) and put(f'fi_tour{(i + 3) % 6}', p, N8(land.HOTEL[1]), y=43.68, foot=True, scale=1.12)
    for i in range(4): p = cs + f * (15 + 1.2 * (i % 2)) + t * (-9 + 6 * i); ROAD.distance(Point(*p)) > 9 and put(f'fi_racer{(i + 1) % 5}', p, N8(f + .5 * t), y=43.75, foot=True, scale=1.2)
    for i, m in enumerate(np.arange(698, SQUARE - 30, 13.5)):      # the gardens on the last bend: lamps and benches on the walks, cypresses, palms and pines behind, all clear of the first look
        for d, k in ((13.0, 'st_lamp' if i % 2 else 'st_bench'), (31.0, 'st_oleander' if i % 2 else 'st_lamp'), (40.0, 'tr_palm1'), (49.0, 'st_bench' if i % 2 else 'st_oleander'), (58.0, 'tr_pine' if i % 2 else 'tr_palm2')):
            p = off(m, -d); big = k[:2] == 'tr'
            if (big or k == 'st_lamp' and d > 20) and VIEW.buffer(4).contains(Point(*p)) or not free(p, 1.2, 9): continue
            put(k, p, rd.right(m), y=land.ground(*p) + .2, foot=not big); G.add(Point(*p).buffer(3 if big else 1.4))
    # ---- the pits: old cars drawn up on the apron, flags, light masts; tyres at the bends
    for i in range(6): m = END - 224 + 27 * i; beside(f'fi_racer{i % 5}', m, 9.4, 'road', y=height(m) + .1, turn=28, foot=True, scale=1.25)
    for m in np.arange(END - 250, END + 20, 30): beside('rc_flag', m, 7.2, 'along')
    for m in np.arange(8, 160, 38): beside('rc_flag', m, 7.2, 'along')
    for m, d in ((60, -17.6), (END - 60, -17.6), (END - 170, -17.6), (2300, 17), (2420, 18), (2680, 18), (2800, 18), (1240, -17)): put('st_mast', off(m, d), rd.right(m) * np.sign(d), y=height(m))
    for m0, sd in ((DEVOTE - 4, -1), (MIRABEAU - 4, -1), (HAIRPIN, 1), (PORTIER - 14, -1), (CHICANE + 6, 1), (TABAC, 1), (RASCASSE + 6, -1), (LAST + 2, -1)):
        for e in (-9, -4.5, 0, 4.5, 9): free(off(m0 + e, sd * 5.75), .2, 5.4) and beside('rc_tyres', m0 + e, sd * 5.75, 'road')
    beside('ms_gantry', 0, 0, 'along', y=height(0)); [beside('rc_post', m, sd * 6.35, 'road', y=height(m) + T_) for m, sd in ((DEVOTE + 14, 1), (MIRABEAU + 12, -1), (HAIRPIN + 20, 1), (PORTIER + 12, -1), (CHICANE - 20, 1), (POOL + 14, -1), (RASCASSE - 14, -1))]; beside('rc_podium', 34, 11.6, 'road', y=height(34) + .1)
    beside('fi_washing', 520, -5.9, 'road', y=height(520) + 7.4, scale=1.25); beside('fi_washing', 1010, -6.0, 'road', y=height(1010) + 6.6, scale=1.25)
    for m, d, k in ((904, 17, 'gd_bed'), (904, 26, 'gd_bed'), (916, 20, 'st_oleander'), (916, 34, 'gd_bed'), (928, 15, 'gd_bed'), (928, 26, 'st_oleander'), (934, 36, 'tr_palm3'), (908, 40, 'tr_palm3')): put(k, off(m, -d), rd.right(m), y=land.ground(*off(m, -d)) + .14); G.add(Point(*off(m, -d)).buffer(2.5))      # (the lawn beside the Casino)
    for i, m in enumerate(np.arange(TUN0 + 6, TUN1 - 4, 15)): sd = -1 if i % 2 else 1; put('tn_lamp', off(m, sd * 5.3), way(m), y=height(m))      # (lamps on the tunnel's walls: they light the road)
    # ---- the fair: the big wheel on the mole beside the pool, a merry-go-round and a market on the quay, a bandstand inside the last bends
    api['wheel'] = (-172.0, -200.0); put('hb_wheelfoot', api['wheel'], (-.88, .47), y=3.42); G.add(Point(*api['wheel']).buffer(12)); api['ring'] = off(2748, -25); G.add(Point(*api['ring']).buffer(7.5))
    p = off(2992, 30); G.add(Point(*p).buffer(7)); put('gd_band', p, N8(at(2992) - p), y=land.stand(*p) + .05)
    for i, m in enumerate(np.arange(2652, 2700, 5.4)): p = off(m, -9.6); (free(p, 1.6, 7.6) and (put(f'gd_stall{i % 3}', p, rd.right(m), y=height(m) + .12, foot=True), G.add(Point(*p).buffer(1.9))))
    for m in np.arange(104, 250, 6.5):      # pines and palms on the slope behind the chapel, before the blocks' bare feet
        for d in (38, 47, 57): p = off(m + R.uniform(-2, 2), -d); free(p, 2.6, 20) and (put(R.choice(['tr_pine', 'tr_pine', 'tr_palm2']), p, (1, 0), y=land.ground(*p), scale=R.uniform(1.0, 1.35)), G.add(Point(*p).buffer(3)))
    m0 = END - 262 - 8.1; put('rc_mural', off(m0, 18.9), -way(m0), y=height(m0) + 1.3)      # a painted wall where the pits begin
    from .city import ITEMS      # a painted wall on the lone house at Tabac, the side a rider comes upon
    q0 = min((q for q in ITEMS if q['asset'][:2] == 'mv'), key=lambda q: math.dist(q['p'], off(2366, 18))); W_, D_0 = SIZE[q0['asset']]; a = math.radians(q0['yaw']); f0 = np.array((-math.sin(a), math.cos(a))); t0 = np.array((-f0[1], f0[0])); c0 = np.array(q0['p']) - f0 * D_0 / 2
    n0, h0 = max(((f0, D_0 / 2), (-f0, D_0 / 2), (t0, W_ / 2), (-t0, W_ / 2)), key=lambda e: float(e[0] @ N8(off(2338, 0) - c0))); put('rc_mural', c0 + n0 * (h0 + .22), n0, y=q0['y'] + 2.6, scale=.95)
    from shapely.ops import unary_union      # the moles: palms, lamps, tables, so that they are quays and not slabs
    M_ = unary_union(land.MOLES).difference(land.SEA.buffer(3.2)); x0, y0, x1, y1 = M_.bounds; i = 0
    for y in np.arange(y0 + 5, y1, 13):
        for x in np.arange(x0 + 5, x1, 13):
            p = np.array((x + R.uniform(-2, 2), y + R.uniform(-2, 2))); k = ('tr_palm1', 'st_lamp', 'tr_pine', 'st_cafe', 'tr_palm2', 'tr_palm3', 'st_lamp')[i % 7]
            if not M_.contains(Point(*p)) or not free(p, 2.2, 9): continue
            i += 1; put(k, p, (0, 1), y=3.42, foot=k[:2] != 'tr', **({'paint': R.choice(['#c8202c', '#f7f5f0', '#2fa6b8'])} if k == 'st_cafe' else {})); G.add(Point(*p).buffer(2.4))
    print('  on the moles', i)
    # ---- the forecourts [monaco 3]: something to look at every fifteen metres, people round it in twos to fives
    SC = [('cafe', 'st_cafe', 'st_cafe'), ('stall', 'gd_stall0', 'st_pots'), ('cars', 'fi_tour1', 'fi_tour4'), ('bed', 'gd_bed', 'st_bench'), ('cafe', 'st_cafe', 'st_oleander'), ('stall', 'gd_stall2', 'gd_bed'), ('cars', 'fi_tour3', 'fi_tour0')]; q = 0
    for a, b, sd, D_ in ((6, 128, 1, (12.5, 19.5)), (2496, 2560, -1, (10.5, 17)), (2600, 2650, -1, (11, 18.5)), (2712, 2850, -1, (11.5, 19)), (2872, 3026, -1, (11.5, 20)), (2986, 3040, 1, (12, 19)), (2104, 2112, 1, (10, 16))):
        for m in np.arange(a + 5, b, 13.5):
            for d in D_:
                kind, k0, k1 = SC[q % len(SC)]; q += 1; p = off(m + (3 if d == D_[1] else 0), sd * d)
                if not free(p, 2.6, 7.6): continue
                y = land.stand(*p) + .03; u = way(m); r = rd.right(m) * sd
                for i, k in enumerate((k0, k1)): z = p + u * (-1.9 + 3.8 * i); free(z, 1.6, 7.6) and put(k, z, -r if kind != 'cars' else N8(-r + .55 * u), y=land.stand(*z) + .03, foot=True, **({'paint': R.choice(['#c8202c', '#f7f5f0', '#e2b04a', '#2fa6b8'])} if k == 'st_cafe' else {}), **({'scale': 1.15} if kind == 'cars' else {}))
                G.add(Point(*p).buffer(3.4)); KNOTS.append((p - r * 2.6, R.randint(2, 5), y))
    for m0, m1, sd, K in ((2528, 2584, 1, ('gd_bed', 'st_bench', 'st_pots', 'gd_bed', 'st_oleander')), (1925, 2075, -1, ('st_cafe', 'gd_bed', 'st_bench', 'tr_palm3', 'gd_stall1', 'st_cafe', 'st_oleander'))):      # in front of the pool, and the quay past the tunnel: low things and little groups of people
        i = 0; DONE = []
        for m in np.arange(m0, m1, 5.5):
            for d in (9.5, 13, 17) if sd < 0 else (9.5, 14, 19, 24, 29):
                p = off(m + (d * 1.3) % 4, sd * d); k = K[i % len(K)]
                u_, r_ = way(2600), rd.right(2600); q = p - off(2600, 27.5); by_pool = sd > 0 and abs(q @ u_) < 35 and abs(q @ r_) < 18.5      # (the pool itself and its steps)
                if sd > 0 and (by_pool or ROAD.distance(Point(*p)) < 7.8 or any(math.dist(p, z) < 4.6 for z in DONE)) or sd < 0 and not free(p, 1.9, 7.6) or land.SEA.buffer(1.5).contains(Point(*p)): continue
                DONE.append(p); y = height(m) + T_ if d < 9 else land.stand(*p) + .03; i += 1; put(k, p, -rd.right(m) * sd, y=y, foot=True, **({'paint': R.choice(['#c8202c', '#f7f5f0', '#2fa6b8'])} if k == 'st_cafe' else {})); G.add(Point(*p).buffer(2.3))
                if i % 3 == 0: KNOTS.append((off(m + 2.7, sd * (d + .5)), R.randint(2, 4), y))
        print('  forecourt', m0, i)
    # ---- the open corners: oleanders, benches, tables, pines, wherever a rider sees bare paving
    n = 0
    for m in np.arange(4, END, 7):
        if TUN0 - 10 < m < TUN1 + 10: continue
        for sd in (-1, 1):
            for d in (8.6, 13.5, 20, 28):
                p = off(m, sd * d)
                if not free(p, 1.9, 7.6) or DEVOTE + 24 < m < 662 and sd > 0 and d < 16 or land.ground(*p) > height(m) + 4 or land.ground(*p) < height(m) - 1.6 or R.random() < .3: continue
                k = R.choice(['st_oleander', 'gd_bed', 'st_cafe', 'st_bench', 'st_pots', 'tr_palm3', 'st_oleander'] if d < 16 else ['tr_palm1', 'tr_pine', 'tr_palm2', 'st_oleander']); y = height(m) + T_ if d < 9 else land.stand(*p) + .03; put(k, p, -rd.right(m) * sd, y=y, foot=True, **({'paint': R.choice(['#c8202c', '#f7f5f0', '#e2b04a'])} if k == 'st_cafe' else {})); G.add(Point(*p).buffer(3.4 if k == 'tr_pine' else 1.9)); n += 1
    print('  corners dressed', n)


def apply(S, api):
    m_, E = api['m'], api['END']; T = S['street']; LL = lambda p: [round(float(v), 6) for v in plan.ll(*p)]; M = T['movers']
    def line(cars, P, speed, y=.02, offset=0, **o): M.append({'kind': 'line', 'cars': cars, 'path': [LL(p) for p in P], 'y': y, 'speed': speed, 'offsetM': offset, **{'restM': 30, **o}})
    line(['yb_tender'], [(-150, -90), (-60, -100), (60, -90), (120, -130), (170, -210)], 3.2); line(['yb_tender'], [(80, -330), (40, -240), (-90, -170), (-190, -60)], 2.8, offset=60); line(['yb_s2'], [(760, -420), (620, -120), (640, 180), (760, 460)], 2.2); line(['yb_s1'], [(520, -420), (700, -160), (780, 140)], 1.9, offset=120); line(['yb_2'], [(420, -520), (300, -160), (110, -110), (0, -170)], 2.4, offset=40); line(['yb_s2'], [(900, 520), (820, 160), (720, -260)], 2.0, offset=200)
    ring = lambda x, y, a, b, t0, n=28: [(x + a * math.cos(t0 + 2 * math.pi * i / n), y + b * math.sin(t0 + 2 * math.pi * i / n)) for i in range(n + 1)]      # boats dressed with lamps go round in the open water of the basin; at the far side of its ring each begins again
    for k, P, v, o in (('yb_2', ring(-70, -138, 36, 30, 0), 2.6, 0), ('yb_s1', ring(-70, -138, 24, 19, 0), 1.7, 60), ('yb_party', ring(28, -204, 30, 17, 0), 2.0, 0), ('yb_7', ring(60, -34, 26, 15, .5), 2.2, 20)): line([k], P, v, offset=o, restM=0)
    LLf = lambda p: [round(float(v), 7) for v in plan.ll(*p)]; w = api['wheel']; M.append({'kind': 'spin', 'asset': 'hb_wheel', 'at': LLf(w), 'y': 3.42 + 19.2, 'yaw': round(math.degrees(math.atan2(.88, .47)), 1), 'rpm': .55}); M.append({'kind': 'spin', 'asset': 'hb_carousel', 'at': LLf(api['ring']), 'y': round(land.stand(*api['ring']) + .06, 2), 'yaw': 0, 'rpm': 3.4, 'axis': 'y'})
    S['treeRows'] = []
    from italy_scenes import race
    S['raceDay'] = {**race(20, E, [], flags=[['h', '#c8202c', '#f7f5f0']] * 5 + [['h', '#f7f5f0']], words=['MONACO', 'ALLEZ', 'DAGHE'], seed=1929, heli=True), 'barriers': [], 'kmToGo': [], 'flammeRouge': False, 'banners': False, 'startM': None, 'paint': [], 'spray': False, 'fanShirts': ['#c8202c', '#f7f5f0', '#e2b04a'], 'ownLook': True, 'ownArch': 'all', 'labels': {'finish': 'ARRIV\u00c9E', 'flamme': 'DERNIER KM', 'km': '{n} KM', 'start': 'D\u00c9PART'}, 'cheers': ['ALLEZ !', 'DAGHE !', 'BRAVO !', 'ENCORE !']}
    S['company'] = 4
    z = lambda a, b, n, side, w=(1.7, 2.7): {'fromM': a, 'toM': b, 'per100': n, 'side': side, 'walk': list(w)}
    S['streetPeople'] = {'seed': 1929, 'smooth': True, 'kerbM': 1.4, 'look': {'shirts': ['#f7f5f0', '#c8202c', '#2f5a8a', '#e2b04a', '#f4ead8', '#7a9ab0', '#e8b0a0', '#f4f1ea'], 'pants': ['#2c3446', '#8b7a5c', '#e4dccb', '#4a5060'], 'sleeves': .3, 'skirts': .35, 'jackets': .12, 'caps': .16, 'packs': .05}, 'zones': [z(190, 640, 7, 'left'), z(230, 640, 4, 'right'), z(720, 960, 16, 'left'), z(760, 960, 12, 'right'), z(2100, 2330, 10, 'right'), z(2100, 2330, 6, 'left'), z(2380, 2500, 6, 'left'), z(2660, 2860, 6, 'left')]}
    H = []; Q = random.Random(9)
    for x, y, n, r in ((172, 326, 7, 4), (150, 366, 6, 3), (141, 355, 7, 3), (152, 404, 6, 4), (232, 318, 6, 5), (226, 372, 7, 5), (252, 262, 6, 4), (176, 408, 5, 4), (128, 352, 6, 4)):
        for _ in range(n):
            a = Q.uniform(0, 6.28); p = (x + r * math.sqrt(Q.random()) * math.cos(a), y + r * math.sqrt(Q.random()) * math.sin(a))
            if ROAD.distance(Point(*p)) < 7.2: continue
            q = rd.xz(*p); H.append({'x': round(q[0], 2), 'z': round(q[1], 2), 'y': 43.62, 'yaw': round(Q.uniform(-3.1, 3.1), 2), 'clip': Q.choice(['look', 'phone', 'chat', 'idle', 'chat'])})
    # at the rail, in little groups, facing the road: every bend and every stretch between the stands
    for a, b, sd, gap in ((196, 330, 1, 24), (330, 640, -1, 26), (700, 860, -1, 14), (770, 960, 1, 13), (1000, 1100, 1, 22), (1110, 1215, 1, 14), (1262, 1340, 1, 12), (1345, 1470, 1, 17), (1940, 2100, 1, 20), (2100, 2320, -1, 24), (2352, 2480, -1, 15), (2520, 2640, -1, 17), (2700, 2860, -1, 15), (2870, 2985, -1, 14), (2990, 3060, 1, 13), (3060, 3330, 1, 24)):
        m = a
        while m < b:
            for i in range(Q.randint(2, 5)):
                e = m + i * .75 + Q.uniform(-.15, .15); p = off(e, sd * Q.uniform(5.75, 6.25)); q = rd.xz(*p); c = rd.xz(*off(e, 0)); H.append({'x': round(q[0], 2), 'z': round(q[1], 2), 'y': round(height(e) + .17, 2), 'yaw': round(math.atan2(c[0] - q[0], c[1] - q[1]) + Q.uniform(-.5, .5), 2), 'clip': Q.choice(['cheer', 'look', 'cheer', 'phone', 'idle', 'cheer'])})
            m += gap * Q.uniform(.7, 1.3)
    for p, n, y in KNOTS:      # the knots on the forecourts: they stand round one another
        a0 = Q.uniform(0, 6.28)
        for i in range(n):
            a = a0 + i / n * 6.28; z = np.array(p) + (.55 + .1 * n) * np.array((math.cos(a), math.sin(a)))
            if ROAD.distance(Point(*z)) < 7.3: continue
            g = rd.xz(*z); c = rd.xz(*p); H.append({'x': round(g[0], 2), 'z': round(g[1], 2), 'y': round(float(y), 2), 'yaw': round(math.atan2(c[0] - g[0], c[1] - g[1]) + Q.uniform(-.4, .4), 2), 'clip': Q.choice(['chat', 'look', 'chat', 'idle', 'phone'])})
    u, r = way(2600), rd.right(2600); ph = height(2600)
    for i in range(34):      # round the pool: along its far rim and both ends, turned to the divers
        e = Q.uniform(-27, 27); z = off(2600, 27.5) + u * e + r * (Q.uniform(15.3, 17.5) if i % 3 else Q.uniform(-15, -14)); g = rd.xz(*z); c = rd.xz(*(off(2600, 27.5) + u * e * .4)); H.append({'x': round(g[0], 2), 'z': round(g[1], 2), 'y': round(ph + things.POOL_DECK + .01, 2), 'yaw': round(math.atan2(c[0] - g[0], c[1] - g[1]) + Q.uniform(-.3, .3), 2), 'clip': Q.choice(['cheer', 'look', 'cheer', 'chat', 'idle'])})
    S['streetPeople']['here'] = H
    spot = lambda p, r, k: {'lat': plan.ll(*p)[0], 'lon': plan.ll(*p)[1], 'r': r, 'p': k}
    S['life'] = {'kit': 'coast', 'name': 'the harbour', 'gulls': 16, 'moments': []}
    F = [(-60, -120), (20, -190), (-30, -260), (90, -150), (-110, -190), (60, -60), (-215, -330), (-120, -400), (-240, 250), (-60, 330)]      # (from the water, and from the quay and the slope that lie ahead of the rider on the pool's bends and on the last straight)
    S['fireworks'] = {'atM': 30, 'side': 'right', 'lat': 0, 'reachM': 60, 'seconds': 34, 'from': [[*LL(p), 6] for p in F], 'high': [70, 165], 'sizeK': 2.6, 'salvo': 2, 'sparkK': 1.4, 'duringRide': [round(5 * E + 1960), round(6 * E)]}
    S['cityBlocks']['dayGlass'] = True
    # ---- [monaco 3] the speedboat along the tunnel; a contest at the pool; jets by day and searchlights by night over the climb; water that rises on the square
    S['kits'] = ['models/monaco/boats.json']; mo = plan.ll(513, 520); S['place'] = [{'asset': 'rb_moored', 'lat': round(mo[0], 7), 'lon': round(mo[1], 7), 'rot': 4, 'pinned': True, 'overRoad': True, 'yAbs': .05, 'clearM': 1, 'scale': 1.2}]
    S['lakeFleet'] = {'waterM': .05, 'pace': [{'asset': 'rb_speedboat', 'fromM': TUN0 + 8, 'toM': TUN1 - 8, 'side': 'left', 'lat': 71, 'leadM': 104, 'scale': 3}]}
    hd = lambda v: round(math.degrees(math.atan2(v[0], v[1])) % 360, 1)
    S['cliffDivers'] = [{'atM': 2600 + e * x, 'right': round(27.5 + 10.5 + 2.6 - 1.9 - 3.1, 2), 'upM': h + .05, 'headDeg': hd(-rd.right(2600)), 'waterY': round(ph + things.POOL_W, 2), 'everyS': 7.5, 'phase': round(.33 * i, 2), 'outM': 2.6 + .3 * i, 'scale': 2.0, 'colors': ['#c8202c', '#f7f5f0', '#e2b04a', '#2f5a8a']} for i, (x, h) in enumerate(things.TOWERS) for e in (POOL_E,)]
    S['flypast'] = {'fromM': 318, 'atM': 420, 'path': [[-900, 150, 190], [-250, 46, 104], [200, 12, 92], [800, -60, 130], [1900, -160, 260], [3300, -300, 540]], 'mps': 88, 'lingerS': 60, 'scale': 1.7, 'gapM': 13, 'colors': ['#d8202c', '#f7f5f0', '#d8202c'], 'untilM': round(3 * E + 10)}
    c0 = np.array(land.CASINO[0]); fc = N8(land.CASINO[1]); tc = np.array((-fc[1], fc[0])); S['searchLights'] = {'power': .9, 'items': [{'lat': LL(p)[0], 'lon': LL(p)[1], 'y': 74, 'color': c, 'azDeg': az, 'tiltDeg': t, 'swingDeg': 12, 'seconds': s, 'highM': 460, 'wideDeg': 1.7, 'onM': round(3 * E + 200)} for p, c, az, t, s in ((c0 + tc * 21 - fc * 6, '#ffe9c4', 215, 20, 24), (c0 - tc * 21 - fc * 6, '#fff4e0', 120, 24, 29), (c0 - fc * 40 + tc * 9, '#ffdcae', 300, 26, 33), (c0 - fc * 40 - tc * 9, '#fff4e0', 30, 22, 21))]}
    S['fountainJets'] = [{'lat': LLf((150, 356))[0], 'lon': LLf((150, 356))[1], 'yM': 44.22, 'rings': [{'n': 26, 'r': 5.3, 'to': 2.3, 'high': 2.4, 'thick': .15}, {'n': 10, 'r': 1.7, 'to': 3.6, 'high': 1.2, 'thick': .12, 'up': 1.7}, {'n': 3, 'r': .5, 'to': .5, 'high': 4.6, 'thick': .28, 'up': 1.6}], 'color': '#ffe0b0', 'show': {'fromM': 770, 'toM': 905, 'high': 2.1}}]
