"""Who and what lives there: boats, posts and lamps, laundry, tables, people; the three great moments (sails at sunrise, the rowing regatta, carnival at St Mark's: the owner's "All three") and the small finds (pigeons, the glass furnace, flamingos, the lacemaker). plan.py's metres."""
import math, random
import numpy as np
from shapely.geometry import LineString, Point
from . import land, plan
from .plan import BR, END, QUAY, at, find, off, reach, way
from .land import EDGE, GC, RIALTO
TOP = QUAY + .27; W0 = .06      # the water
LV = land.LEAVE
PAINT = ['#2f7fc4', '#d8343a', '#f2b51e', '#2f9a5a', '#f07a24', '#f4efe2', '#19a7b0', '#7a2f5a']; POLES = ['#2f5fa8', '#b8322a', '#2f7a5a', '#c98a2f', '#7a3f8a']
city_road = LineString(plan.L)
bridged = lambda m, pad=0: any(abs(m - b['m']) < reach(b) + pad for b in BR)
LANDS = land.unary_union([land.LAND, *land.MARSH]); floats = lambda p, r=1.6: not LANDS.intersects(Point(*p).buffer(r))


def stand(api):
    put, beside = api['put'], api['beside']; R = random.Random(505); lamps = []
    # ---- lamps: at the water's edge along the quays, at the walls in the lanes, down the middle of the causeways
    def lamp(m, d, a='la_lamp', **o): beside(a, m, d, 'along', **o); lamps.append((m, d))
    for a, b, sd in land.QUAYS:
        m = a + 9
        while m < b - 4:
            if not bridged(m, -6): lamp(m, sd * (EDGE - 1.15))
            m += 25
    dry = lambda m, sd: not land.wet(m, sd) and not bridged(m, -4)
    for a, b, sd, step in ((RIALTO + 96, 3900, -1, 50), (12, RIALTO - 96, 1, 50), (4600, 5140, 1, 34), (8450, 10500, 1, 34), (8470, 10480, -1, 40), (13700, 15040, -1, 36), (5270, 5420, 1, 30)):
        m = a
        while m < b:
            if dry(m, sd): lamp(m, sd * 4.55)
            m += step
    for a, b in ((land.LEAVE + 12, land.G0 - 8), (land.G1 + 8, land.GI - 6)):
        m = a
        while m < b: lamp(m, -6.0, 'la_cause', y=plan.height(m) + .27); m += 30
    # ---- the Grand Canal: gondolas at their striped posts, boats under way are movers (apply)
    def berth(m, d, kinds, n=1, pole=True):
        for i in range(n):
            mm = m + i * 11.8; p = off(mm, d); 
            if not floats(p) or bridged(mm, 3): continue
            k = R.choice(kinds); beside(k, mm, d, R.choice(('along', 'back')), y=W0 - .18, turn=R.uniform(-4, 4), **({'paint': R.choice(PAINT)} if k in ('bo_sandolo', 'bo_topo', 'go_lights') else {}))
            if pole: c = R.choice(POLES); [beside('po_palina', mm + e, d + s * 1.5 * np.sign(d), y=0, paint=c) for e in (-5.6, 5.6) for s in (-.72, .8)]
    sg = lambda m: -1 if m < RIALTO else 1
    for m in range(24, 3860, 62):
        if RIALTO - 110 < m < RIALTO + 110: continue
        s = sg(m); berth(m, s * (EDGE + 1.75), ['go_moored', 'go_moored', 'go_lights', 'go_moored'], R.choice((1, 2, 3))); mm = m + 30
        if m % 124 < 62: berth(mm + 12, s * (EDGE + 1.9), ['bo_topo', 'bo_taxi', 'bo_sandolo'], 1, False)
        for e in range(-24, 30, 13):      # the far palaces' own posts and boats
            if floats(off(m + e, s * (EDGE + 2 * GC - 2.4)), .5) and m < 3300: c = R.choice(POLES); [beside('po_palina', m + e + q, s * (EDGE + 2 * GC - 2.2), y=0, paint=c) for q in (-1.6, 1.6)]; R.random() < .5 and beside(R.choice(('go_moored', 'bo_taxi', 'bo_sandolo')), m + e + 6, s * (EDGE + 2 * GC - 2.4), 'along', y=W0 - .18, paint=R.choice(PAINT))
    for i, m in enumerate(np.arange(4010, 4120, 9.0)):      # the rank before St Mark's: bows to the quay
        p = off(m, EDGE + 7.2); floats(p) and beside('go_moored' if i % 3 else 'go_lights', m, EDGE + 7.4, 'road', y=W0 - .18, paint='#2f4f9a'); [beside('po_palina', m + 4.5, EDGE + d, y=0, paint='#2f5fa8') for d in (2.2, 11.6)]
    # ---- the back canals and Burano's: painted boats nose to tail, washing over the water
    for i, (a, b, sd, w) in enumerate(land.ALONG):
        m = a + 7; bur = 8450 < a < 10600
        while m < b - 4:
            for d in ((EDGE + 1.25, EDGE + 2 * w - 1.2) if bur else (EDGE + 1.3,) if R.random() < .75 else (EDGE + 2 * w - 1.3,)):
                if floats(off(m, sd * d), .7) and not bridged(m, 0): k = R.choice(['bo_sandolo', 'bo_topo', 'bo_sandolo'] if bur else ['bo_sandolo', 'go_moored', 'bo_topo']); beside(k, m, sd * d, R.choice(('along', 'back')), y=W0 - .15, paint=R.choice(PAINT), scale=.92 if k == 'bo_topo' else 1); beside('po_pole', m + 4.4, sd * (d + .9), y=0)
            m += R.uniform(8.5, 13)
        for m in np.arange(a + 12, b - 8, 21): beside(f'wa_line{R.choice((1, 2))}', m, sd * (EDGE + 2 * w - .75), 'road', y=TOP + (3.9 if bur else 6.6))
    for m in (6400, 6460, 6530, 6610, 6660, 6740, 6800, 6880, 6950, 7030): beside(R.choice(('bo_topo', 'bo_sandolo', 'bo_taxi')), m, -(EDGE + 1.5), 'along', y=W0 - .15, paint=R.choice(PAINT)); beside('po_pole', m + 5, -(EDGE + .7), y=0)
    # washing over the lanes, wall to wall
    for i, m in enumerate(np.arange(15078, 15320, 17)): put(f'wa_line{2}', off(m, 0), way(m), y=TOP + 7.4 + .9 * (i % 3) * .5, scale=.985)
    # ---- before the houses: tables, pots, oleanders, stalls
    zone = [(14, RIALTO - 100, 1), (RIALTO + 100, 3980, -1), (4600, 5130, 1), (4770, 5140, -1), (6370, 7080, 1), (8450, 10500, 1), (8470, 10480, -1), (12000, 12690, 1), (13720, 15040, -1), (14260, 15040, 1)]
    for a, b, sd in zone:
        m = a + 5
        while m < b - 4:
            if dry(m, sd) and dry(m + 5, sd) and all(abs(m - q) > 1.8 for q, d in lamps if d * sd > 0):
                k = R.choices(['st_cafe', 'st_oleander', 'st_pots', 'st_market', 'st_bench', 'st_crates', None], [3, 3, 4, 1 if not 8400 < m < 10600 else .4, 1, 2 if 4500 < m < 11000 else .4, 4])[0]
                if k: beside(k, m, sd * (7.0 if k in ('st_cafe', 'st_market') else 8.2), 'road', paint=R.choice(['#f0e6d0', '#c9543a', '#2f7a7a', '#e2b04a', '#f0e6d0']) if k in ('st_cafe', 'st_market') else None, foot=True)
            m += R.uniform(5, 13)
    for m0, m1 in ((8322, 8352), (10640, 10668)):      # the landing between the vines and the bridge
        for i, m in enumerate(np.arange(m0, m1, 5.2)): bridged(m, -6) or beside(['st_oleander', 'st_pots', 'st_oleander', 'st_cafe', 'st_bench'][i % 5], m, 10.4 if i % 5 != 3 else 11.5, 'road', foot=True, paint='#f0e6d0' if i % 5 == 3 else None)
    put('ba_arrivo', at(15504 + 26), way(15530) * -1, y=TOP - .1); put('ba_line', at(15530), way(15530) * -1, y=QUAY + .16)
    # market day in Burano's square: stalls along the kerb and before the tower, tables under the houses
    mk = find(3440, 2790, 9500)
    for i, m in enumerate(np.arange(mk - 14, mk + 34, 6.4)): beside('st_market', m, 11.0, 'road', y=TOP - .02, foot=True, paint=['#c9543a', '#f0e6d0', '#2f7a7a', '#e2b04a'][i % 4])
    for i in range(6): put('st_market', (3368 + 8.6 * i, 2779 + 1.6 * i), (.18, -1), y=TOP - .02, foot=True, paint=['#e2b04a', '#2f7a7a', '#c9543a', '#f0e6d0'][i % 4])
    for i in range(8): put(['st_cafe', 'st_oleander', 'st_cafe', 'st_pots'][i % 4], (3312 + 12.5 * i, 2757.5), (0, 1), y=TOP - .02, foot=True, paint=['#c9543a', '#2f7a7a'][i % 2])
    for i in range(6): put(['st_oleander', 'st_cafe', 'st_bench'][i % 3], (3306, 2762 + 15 * i), (1, 0), y=TOP - .02, foot=True, paint='#e2b04a')
    for i in range(9): put(['st_oleander', 'st_cafe', 'st_pots'][i % 3], (3316 + 15 * i, 2842), (0, -1), y=TOP - .02, foot=True, paint='#c9543a' if i % 3 == 1 else None)
    put('st_pozzo', (3398, 2806), (1, 0), y=TOP - .02)
    for x, y in ((3330, 2772), (3368, 2800), (3400, 2822), (3432, 2826), (3352, 2832), (3386, 2768)): put('la_lamp', (x, y), (0, -1), y=TOP - .02)
    r = next(b['m'] for b in BR if b['name'] == 'Ponte dei Sospiri'); [put('wa_line2', off(r, -d), way(r), y=TOP + 6.2) for d in (22, 30)]
    beside('fi_lacemaker', 8566, 7.4, 'road', turn=-24, foot=True, scale=1.12); beside('st_pots', 8569, 8.1, 'road')
    # ---- the open corners between houses: a well, oleanders, benches, tables, a lamp, wherever the rider can see one
    from .city import G; from shapely.geometry import Polygon; seen = []
    for m in np.arange(20, 15345, 8.5):
        for sd in (-1, 1):
            for d in (12.6, 19.5, 26.5):
                p = off(m, sd * d); g = Point(*p).buffer(2.1)
                if plan.L is None or not land.TOWNS.contains(g) or land.ISLA.difference(land.LANDING).intersects(g) or city_road.distance(g) < 7.6 or G.hit(g, .01) or any(math.dist(p, q) < 6.8 for q in seen): continue
                if G.hit(LineString([tuple(off(m, sd * 6)), tuple(p)]).buffer(.2), .3): continue
                k = R.choices(['st_oleander', 'st_bench', 'st_cafe', 'st_crates', 'la_lamp', 'st_pozzo', 'st_market', None], [5, 2, 3, 1.4, 2, 1, .8, 2])[0]; seen.append(p)
                if k: beside(k, m, sd * d, 'road', turn=R.uniform(-20, 20), foot=True, paint=R.choice(['#f0e6d0', '#c9543a', '#2f7a7a', '#e2b04a']) if k in ('st_cafe', 'st_market') else None)
    print('  corners dressed', len(seen))
    # where the two roads draw together before a causeway: a planted strip between them
    outw = LineString([tuple(at(q)) for q in np.arange(5200, 8400, 5)]); n_ = 0
    for m0, m1 in ((land.H_GI - 70, land.H_GI - 4), (land.H1 + 6, land.H1 + 80), (land.H0 - 80, land.H0 - 6)):
        for i, m in enumerate(np.arange(m0, m1, 6.5)):
            w = outw.distance(Point(*at(m)))
            if not 11.5 < w < 24: continue
            p = off(m, -w / 2)
            if not land.TOWNS.contains(Point(*p).buffer(1.1)): continue
            put(['st_oleander', 'st_pots', 'st_oleander', 'st_bench'][i % 4], p, way(m), y=TOP - .02, foot=True); n_ += 1
    print('  planted between the roads', n_)
    # ---- the lagoon: channel marks, huts on stilts with their nets, reeds and wading flamingos
    def lagoon(a, b, sd, d, k, step, **o):
        for m in np.arange(a, b, step):
            p = off(m, sd * d(m))
            if floats(p): beside(k, m, sd * d(m), 'road', y=0, turn=R.uniform(-40, 40), **o)
    lagoon(5440, 6330, 1, lambda m: 30 + 6 * math.sin(m / 90), 'po_bricola', 34); lagoon(5450, 6330, 1, lambda m: 118, 'po_light', 110); lagoon(12740, 13610, 1, lambda m: 76, 'po_bricola', 38); lagoon(7120, 8010, 1, lambda m: 27 + 5 * math.sin(m / 60), 'po_bricola', 38); lagoon(11160, 11950, 1, lambda m: 30, 'po_bricola', 40); lagoon(11180, 11950, 1, lambda m: 90, 'po_light', 160)
    HUTS = [(7575, 1, 27, 0), (7535, 1, 34, 1), (7440, 1, 30, 1), (7230, 1, 46, 0), (7345, 1, 74, 1), (7470, 1, 52, 1), (7640, 1, 84, 0), (7800, 1, 50, 0), (7905, 1, 78, 1), (11250, 1, 50, 1), (11390, 1, 82, 0), (11640, 1, 54, 0), (11830, 1, 70, 1), (6060, 1, 170, 0), (13380, 1, 160, 1)]
    for m, s, d, k in HUTS: beside(f'lg_hut{k}', m, s * d, 'road', y=0, turn=R.uniform(-30, 30), paint=R.choice(['#c9543a', '#5a8a9a', '#e2c08a', '#7a9a6a', '#d8a060']), scale=1.15); beside('bo_sandolo', m + 9, s * (d - 6), 'along', y=W0 - .15, paint=R.choice(PAINT)); beside('lg_nets', m - 16, s * (d - 9), 'road', y=0, turn=20)
    for g in land.MARSH:      # the salt marsh
        x0, y0, x1, y1 = g.bounds
        for _ in range(int(g.area / 34)):
            p = (R.uniform(x0, x1), R.uniform(y0, y1))
            if g.contains(Point(*p)): put(f'lg_reed{R.randrange(2)}', p, (R.uniform(-1, 1), 1), y=.35, scale=R.uniform(.8, 1.3))
    for i in range(46): m, d = R.uniform(7640, 7780), 20 + 24 * R.random() ** .8; beside('lg_flamingo', m, d, 'along', y=-.05, turn=R.uniform(-170, 170), scale=R.uniform(1.25, 1.6))
    # ---- St Mark's Square at carnival: masked figures in twos and threes, crimson banners, stands of masks, a well
    from .city import PY, X0, X1
    for x in (X0 + 178, X0 + 178): pass
    for y in (43, 62.0001, 81): put('ba_gonfalon', (30, y + (0 if y != 62.0001 else 12)), (-1, 0), y=TOP - .1) if y != 62.0001 else None
    # ---- the Piazzetta and the campo before the Salute: lamps, benches, tables; the Arsenal's yard and Burano's last corner
    for x in (20, 41, 62):
        for y in (-104, -80, -56, -32, -8): put('la_lamp', (x, y), (0, -1), y=TOP - .1)
    for i in range(7): put('st_cafe' if i % 2 else 'st_bench', (66.2, -100 + 14 * i), (-1, 0), y=TOP - .1, foot=True, paint='#7a1f2e')
    for x in range(-575, -250, 27): put('la_lamp', (x, -336 if x < -420 else -341), (0, 1), y=TOP - .1)
    for i, x in enumerate(range(-570, -470, 17)): put(['st_oleander', 'st_cafe', 'st_bench'][i % 3], (x, -352), (0, 1), y=TOP - .1, foot=True, paint='#f0e6d0')
    ar = next(b['m'] for b in BR if b['name'].endswith('Arsenale'))
    for e, d, k in ((-13, -12, 'la_lamp'), (-13, -24, 'la_lamp'), (13, -12, 'la_lamp'), (13, -24, 'la_lamp'), (-17, -14, 'st_crates'), (-22, -20, 'st_oleander'), (-27, -13, 'st_cafe'), (-18, -28, 'st_bench'), (17, -16, 'st_oleander'), (21, -24, 'st_cafe'), (18, -30, 'st_crates')): beside(k, ar + e, d, 'road', foot=True, paint='#c9543a' if k == 'st_cafe' else None)
    for m in np.arange(10506, 10570, 6.5):
        for sd in (-1, 1): k = R.choice(['st_oleander', 'st_pots', 'st_cafe', 'st_crates', 'st_bench', 'st_oleander']); bridged(m, -9) or beside(k, m, sd * (10.6 + 3.4 * (int(m) % 2)), 'road', foot=True, paint=R.choice(['#f0e6d0', '#c9543a', '#2f7a7a']) if k == 'st_cafe' else None)
    for m, sd, k in ((15312, 1, 'la_lamp'), (15312, -1, 'la_lamp'), (15322, 1, 'st_masks'), (15322, -1, 'st_masks'), (15330, 1, 'ba_gonfalon'), (15330, -1, 'ba_gonfalon')): beside(k, m, sd * 9.4, 'road', foot=k != 'ba_gonfalon')
    for m, d, k in ((15304, 11, 'st_cafe'), (15310, 15, 'st_cafe'), (15318, 13.5, 'st_oleander'), (15312, 22, 'st_pozzo'), (15322, 20, 'st_cafe'), (15305, 21, 'st_oleander'), (15316, 28, 'st_market'), (15326, 28, 'st_oleander'), (15306, -10.5, 'st_oleander'), (15318, -11.5, 'st_cafe'), (15324, -15, 'st_oleander')): beside(k, m, d, 'road', foot=True, paint=['#c9543a', '#e2b04a', '#2f7a7a'][int(m) % 3] if k in ('st_cafe', 'st_market') else None)
    for m, d in ((10512, 19), (10528, -19), (10543, 18), (10520, -24)): beside('lg_nets', m, d, 'road', turn=12, y=TOP - .1)
    spots = []
    def free(p, r): return all(math.dist(p, q) > r + s for q, s in spots)
    for i in range(9):
        for sd in (-1, 1): p = (X0 + 26 + 19 * i + R.uniform(-2, 2), PY + sd * 33.5); put('st_masks' if i % 3 == 1 else 'st_cafe', p, (0, -sd), y=TOP - .1, foot=True, paint=R.choice(['#f0e6d0', '#7a1f2e', '#c9a03a'])); spots.append((p, 2.4))
    n = 0
    while n < 74:
        x, sd, d = R.uniform(X0 + 12, 22), R.choice((-1, 1)), 5.4 + 18 * R.random() ** 1.7; p = (x, PY + sd * d)
        if not free(p, 1.9) or math.dist(p, (0, 0)) < 17: continue
        spots.append((p, 1.6)); k = R.choice((1, 2, 2, 3)); a0 = R.uniform(0, 6.28)
        for j in range(k):
            a = a0 + j * 6.283 / k; q = (p[0] + .85 * math.cos(a) * (k > 1), p[1] + .85 * math.sin(a) * (k > 1)); f = (p[0] - q[0], p[1] - q[1]) if k > 1 and d > 9 else (-.55 + R.uniform(-.5, .5), -sd); put(f'ma_figure{R.randrange(6)}', q, f, y=TOP - .1, foot=True, scale=R.uniform(1.04, 1.14)); n += 1
    for i in range(16): p = (R.uniform(8, 56), R.uniform(-112, -20)); put(f'ma_figure{R.randrange(6)}', p, (R.uniform(-1, 1), -1), y=TOP - .1, foot=True, scale=1.08)
    put('st_pozzo', (30, -64), (0, -1), y=TOP - .1); api['lamps'] = lamps
    # the last metres: masks and banners in two half circles round the wind rose
    for i in range(18):
        a = math.radians(38 + 104 * (i % 9) / 8) * (1 if i < 9 else -1); r = 15.4 + .9 * (i % 2); p = (X1 - 50 + r * math.cos(a), PY + r * math.sin(a)); put(f'ma_figure{(i * 5 + 1) % 6}', p, (X1 - 50 - p[0], PY - p[1]), y=TOP - .1, foot=True, scale=1.12)
    for a in (50, 90, 130):
        for s_ in (-1, 1): put('ba_gonfalon', (X1 - 50 + 18.6 * math.cos(math.radians(a)), PY + s_ * 18.6 * math.sin(math.radians(a))), (0, -s_), y=TOP - .1)
    # the Piazzetta by lamplight: cafes under the palace and the library, close to the road
    for i, x in enumerate(range(-40, 66, 13)): put('st_cafe' if i % 3 else 'st_oleander', (x, -121 if -14 < x < 68 else -124.5), (0, -1), y=TOP - .1, foot=True, paint=['#7a1f2e', '#f0e6d0', '#c9a03a'][i % 3])
    for x in (-34, -8, 28, 60): put('la_lamp', (x, -127.0 if x < 60 else -125), (0, -1), y=TOP - .1)
    # the garden island: a pergola heavy with grapes over the way out, the harvest on the way home, a planted point at the lagoon's gate
    for m in np.arange(8120, 8206, 12): put('gd_pergola', at(m), way(m), y=TOP - .27)
    for m, d in ((11010, 8.8), (11046, 9.2), (8060, 8.8)): beside('gd_cart', m, d, 'along', foot=True)
    for a, b in ((LV - 44, LV + 40),):
        for m in np.arange(a, b, 6.2):
            p = off(m, -6.6 if m > LV - 6 else -9.4)
            if land.WEDGE.contains(Point(*p).buffer(.9)): put('gd_bed', p, way(m), y=TOP - .1)
    for t in (.22, .42, .62): put('st_oleander', np.array(land.WEDGE.centroid.coords[0]) + way(LV) * 26 * (t - .42), (0, -1), y=TOP - .06, scale=1.25)


def apply(S, api):
    m, END_ = api['m'], api['END']; T = S['street']; LL = lambda p: [round(float(v), 6) for v in plan.ll(*p)]; M = T['movers']; R = random.Random(88)
    lane = lambda a, b, d, step=24: [LL(off(q, d)) for q in np.arange(a, b, step if b > a else -step)]
    def line(cars, path, speed, y=W0 - .16, gap=0, offset=0, **o): M.append({'kind': 'line', 'cars': cars, 'path': path, 'y': y, 'speed': speed, **({'gapM': gap} if gap else {}), 'offsetM': offset, 'restM': 20, **o})
    # ---- gondolas and boats under way on the Grand Canal
    for i in range(9): d = -(EDGE + 11 + 7 * (i % 3)); q = lane(20, RIALTO - 120, d); line(['go_lights' if i % 3 != 1 else 'go_gondola'], q if i % 2 else q[::-1], 1.0 + .15 * (i % 4), offset=190 * i, paints=['#7a1f2e' if i % 2 else '#2f4f9a'])
    for i in range(9): d = EDGE + 11 + 7 * (i % 3); q = lane(RIALTO + 130, 3900, d); line([['go_gondola', 'go_lights', 'bo_taxi'][i % 3]], q if i % 2 else q[::-1], 1.0 + .2 * (i % 4) + (i % 3 == 2) * 1.2, offset=215 * i, paints=['#7a1f2e'])
    # ---- the first great moment: the painted sails, running beside the causeway into the rising sun
    k = 0
    for d, n, v in ((22, 9, 2.6), (36, 9, 3.0), (54, 8, 2.8), (80, 7, 3.1)):
        for i in range(n): line([f'sv_vela{(k * 5 + i) % 6}'], lane(land.LEAVE + 30, land.G0 + (0 if d > 60 else -20), d + 3 * math.sin(i * 2.1)), v, y=0, offset=(i + .5 * (k % 2)) * 880 / n, scale=1.12); k += 1
    for i in range(6): line([f'sv_vela{(i * 5 + 2) % 6}'], lane(land.LEAVE + 40, land.G0 - 20, -(34 + 16 * (i % 3))), 2.7, y=0, offset=i * 150, scale=1.1)
    # ---- the second: the historic regatta, gilded barges first, then the racing crews, rowing home to Venice beside you
    a, b = land.H0 + 20, land.BACK + 30
    for i in range(8): line([f're_parade{i % 4}'], lane(a, b, 15 + 5 * (i % 2)), 2.6, offset=i * 105 + 20 * (i % 2), scale=1.25)
    for i in range(42): line([f're_racer{i % 6}'], lane(a, b, 22 + 5.5 * (i % 4)), 3.0 + .18 * (i % 5), offset=i * 20.5, scale=1.3)
    for i in range(5): line([f'sv_vela{i}'], lane(a, b, 62 + 9 * (i % 2)), 1.6, y=0, offset=i * 180, scale=1.1)
    for i in range(9): line([f'sv_vela{(i * 5 + 1) % 6}'], lane(land.H_GI + 130, land.H1 - 40, 21 + 13 * (i % 4)), 1.5, y=0, offset=i * 92, scale=1.1)
    for i in range(6): line([['bo_topo', 'bo_sandolo'][i % 2]], lane(land.H1 - 70, land.H_GI + 130, 15 + 6 * (i % 2)), 1.7, offset=i * 130, paints=[PAINT[i]])
    for i in range(4): line([['bo_topo', 'bo_sandolo', 'bo_taxi', 'bo_topo'][i]], lane(land.G1 + 90, land.GI - 130, 58 + 9 * i), 1.8, offset=i * 200, paints=[PAINT[i]])
    # ---- people: walkers by stretch, a crowd at the start, along the regatta's quay and in the square
    z = lambda a, b, n, **o: {'fromM': m(a), 'toM': min(END_, m(b)), 'per100': n, **o}; QU = [1.0, 1.9]; HO = [1.2, 3.0]
    S['streetPeople'] = {'seed': 1204, 'smooth': True, 'kerbM': .5, 'look': {'shirts': ['#f2efe6', '#c9543a', '#2f5a8a', '#e2b04a', '#d9c3a0', '#7a9ab0', '#e8b0a0', '#3f6a5a', '#f4f1ea', '#a83a4a'], 'pants': ['#2c3446', '#8b7a5c', '#e4dccb', '#4a5060', '#3c3f45'], 'sleeves': .45, 'skirts': .3, 'jackets': .2, 'caps': .06, 'packs': .08},
        'zones': [z(150, RIALTO - 100, 12, side='right', walk=HO), z(150, RIALTO - 100, 5, side='left', walk=QU), z(RIALTO + 100, 3950, 12, side='left', walk=HO), z(RIALTO + 100, 4120, 5, side='right', walk=QU), z(4240, 4570, 14, side='left', walk=HO), z(4600, 5140, 10, side='right', walk=HO), z(4770, 5140, 7, side='left', walk=HO), z(6380, 7070, 12, side='right', walk=HO), z(8450, 10500, 14, side='right', walk=HO), z(8470, 10480, 8, side='left', walk=HO), z(12010, 12690, 10, side='right', walk=HO), z(14260, 15050, 12, side='right', walk=HO), z(14260, 15050, 7, side='left', walk=HO), z(15080, 15300, 12, walk=[.7, 1.5])]}
    from .way import scene_xz
    H = []; crowd = lambda x, y, n, r, clips=('look', 'phone', 'chat', 'idle', 'chat'): [H.append((x + r * math.sqrt(R.random()) * math.cos(t), y + r * math.sqrt(R.random()) * math.sin(t), R.uniform(-3.1, 3.1), R.choice(clips))) for t in [R.uniform(0, 6.28) for _ in range(n)]]
    for x, y, n in ((30, -70, 7), (52, -40, 6), (30, -20, 6), (28, -112, 6), (55, -92, 5), (-60, 36, 6), (-110, 36, 5), (-150, 90, 5), (-90, 88, 6), (-20, 90, 5), (-540, -338, 6), (-490, -340, 6), (-420, -338, 7), (3362, 2790, 7), (3390, 2820, 6), (3420, 2805, 6), (3380, 2774, 9), (3396, 2776, 9), (3412, 2778, 9), (3424, 2774, 8), (3436, 2788, 8), (3340, 2766, 6), (3324, 2776, 5), (-197, 50, 7), (-198, 75, 7), (-206, 86, 5), (40, -122, 6), (0, -124, 5), (62, -118, 5), (-10, -116, 5), (90, -122, 6), (120, -121, 5), (15, -108, 6), (48, -128, 5), (-14, 44, 6), (-14, 80, 6), (6, 78, 5), (8, 46, 5)): crowd(x, y, n, 9)
    BRG = [(off(land.RIALTO + e, s * 4.62), plan.height(land.RIALTO + e) + .26, R.uniform(-3, 3), R.choice(('look', 'chat', 'idle', 'phone'))) for e in (-36, -30, -24, -17, -11, 12, 18, 25, 31) for s in (-1, 1) if R.random() < .72]
    ar = next(b['m'] for b in BR if b['name'].endswith('Arsenale')); [crowd(*off(ar + e, d), 4, 4) for e, d in ((-20, -16), (18, -20), (-22, -26))]; [crowd(*off(q, d), 3, 2.5) for q, d in ((10510, 12), (10525, -13), (10545, 13), (8335, 9), (8066, 9.5), (11014, 10), (11030, 12), (11050, 10.6))]
    def spot(x, y, a, c): q = scene_xz(x, y); return {'x': round(float(q[0]), 2), 'z': round(float(q[1]), 2), 'y': round(TOP - .06, 2), 'yaw': round(a, 2), 'clip': c}
    S['streetPeople']['hereLook'] = {'shirts': ['#f4f1ea', '#e8c49a', '#e2b04a', '#d98a7a', '#9ac0d0', '#c9d8b0', '#f0b0a0'], 'pants': ['#8b7a5c', '#e4dccb', '#6a7a90'], 'skirts': .35, 'jackets': .1}
    S['streetPeople']['here'] = [spot(*q) for q in H] + [{**spot(p[0], p[1], a_, c), 'y': round(float(y), 2)} for p, y, a_, c in BRG]
    from italy_scenes import race
    C = [(4, 131, .8, 2, .9, 'Partenza'), (13740, 14021, .55, 2, .9, 'Fondamenta'), (15362, 15531, .5, 2, .97, 'Piazza San Marco')]
    S['raceDay'] = {**race(END_ - 60, END_, [(m(a), min(END_, m(b)), p, r, c, n) for a, b, p, r, c, n in C], words=['LAGUNA', 'BURANO', 'SAN MARCO', 'VAI VAI', 'DUCA'], seed=1204, heli=False), 'barriers': [{'fromM': 0, 'toM': m(140)}, {'fromM': m(15350), 'toM': m(15532)}], 'kmToGo': [10, 5, 3], 'paint': [], 'spray': False, 'ownLook': True, 'ownArch': True, 'cheers': ['DAI DAI DAI', 'VAI!', 'FORZA!', 'ANDIAMO!']}
    # ---- birds: pigeons in the square, gulls on the causeway, flamingos that go up
    S['groundFlocks'] = [{'atM': m(15420), 'side': 'left', 'lat': 9, 'count': 60, 'spreadM': 10, 'riseM': 44, 'span': .72, 'body': '#8a90a0', 'back': '#6f7686', 'wing': '#a4aab8'}, {'atM': m(4075), 'side': 'left', 'lat': 15, 'count': 46, 'spreadM': 9, 'riseM': 40, 'span': .72}, {'atM': m(7735), 'side': 'right', 'lat': 24, 'count': 30, 'spreadM': 13, 'riseM': 62, 'span': 1.7}, {'atM': m(13900), 'side': 'left', 'lat': 6, 'count': 0, 'spreadM': 6}][:3]
    # ---- confetti over the last street
    S['petals'] = {'zones': [], 'light': 1, 'storm': {'fromM': m(15345), 'toM': END_, 'count': 7000, 'wind': 2.6, 'from': 'left', 'colors': ['#f2c14a', '#d8343a', '#2f7fc4', '#f4f1ea', '#2f9a5a', '#e85a9a', '#f07a24'], 'size': .62, 'base': .8, 'calm': .5, 'nearM': 2.2}}
    S['life'] = {'kit': 'coast', 'name': 'the lagoon', 'gulls': 14, 'moments': []}
    S['boards'] = []
