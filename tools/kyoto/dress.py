"""What stands before the houses, on the water, in the gardens: lamps, lanterns, stalls, willows, decks, silk, bamboo, farms, boats, and the small finds. plan.py's metres."""
import math, random
import numpy as np
from shapely.geometry import Point
from shapely.geometry import LineString, Point
from . import land, plan
from .plan import END, BR, at, find, height, off, river, way
from .plan import GATES, MARKET0, HALL, LANE, BENDP, GION, SHIRA, HEIAN, TORII, PATH, NIGHT, BANK, KAMO, PALACE, WEAVE, TEA, KIN0, KINB, KIN1, CEDAR, STONE, NINNA, CHERRY, POND, FARMS, BAMBOO, QUAY, TOGE, FARB, LAST, FIN
unit = lambda v: np.array(v, float) / np.hypot(*v)


def stand(api):
    from . import city; put, beside, G, edge, TOP, ground, perp = city.put, city.beside, city.G, city.edge, city.TOP, city.ground, (lambda v: np.array((v[1], -v[0]))); R = random.Random(1200); spots = api.setdefault('spots', []); SKEW = lambda k: R.uniform(-k, k)
    def lamp(m, d, a='la_post', **o): beside(a, m, d, 'along' if a == 'la_post' else 'road', **o)
    def spot(p, r, k, col='#ffc890'): spots.append((p, r, k, col))
    def line(a, b, step, lat, kind, both=True, stagger=True, **o):
        for sd in ((-1, 1) if both is True else (both,)):
            for m in np.arange(a + (step / 2 if stagger and sd > 0 else 0), b, step): beside(kind, m, sd * (lat(m, sd) if callable(lat) else lat), 'along' if kind == 'la_post' else 'road', **o)
    kerb = lambda m, sd: city.road.half(m)[0] + .62
    # ---- 0  the shrine's forecourt: foxes, stone lanterns, stalls along the houses
    for sd in (-1, 1):
        beside('in_fox', 66, sd * 6.3, 'back', scale=1.35); beside('in_fox', 26, sd * 6.6, 'back', scale=1.2); [beside('la_stone', m, sd * 7.0, 'road', scale=1.25) for m in (14, 34, 52, 78)]; beside('la_rack', 73, sd * 11.2, 'back')
        [beside(f'st_stall{(k + (sd > 0)) % 4}', m, sd * 9.4, 'road') for k, m in enumerate((8, 18, 44))]
    # ---- the gates: lanterns between them low down, a resting place in the gap with tea under a red umbrella
    for m in np.arange(GATES[0] + 4, GATES[1], 9.7):
        for sd in (-1, 1): 318 < m < 338 or beside('la_andon', m + (sd > 0) * 4.8, sd * 5.6, 'road', y=ground(*off(m + (sd > 0) * 4.8, sd * 5.6)) + .02)
    g = lambda m, d: ground(*off(m, d))
    beside('st_nodate', 324, 7.4, 'road', y=g(324, 7.4)); beside('st_nodate', 332, 7.8, 'road', y=g(332, 7.8)); beside('in_fox', 328, -6.6, 'road', y=g(328, -6.6), scale=1.3); [beside('la_stone', m, -6.4, 'road', y=g(m, -6.4), scale=1.2) for m in (322, 334)]
    for k in range(7): put(f'in_torii{k % 4}', off(328, -10 - 1.3 * k), perp(way(328)), g(328, -10 - 1.3 * k) - .1, scale=.42)      # (a path of small ones up the bank)
    # ---- the market lane, the streets: posts at the kerb, strings from eave to eave, benches, pots, casks
    def lane(a, b, posts=26, strings=None, stuff=True, off_=0, kinds=('la_string0', 'la_string1', 'la_string2')):
        for i, m in enumerate(np.arange(a + 6, b - 3, posts)): sd = -1 if i % 2 else 1; lamp(m, sd * kerb(m, sd))
        if strings: [put(kinds[i % len(kinds)], at(m), -way(m), height(m) + .12) for i, m in enumerate(np.arange(a + 14, b - 6, strings))]
        if stuff:
            for sd in (-1, 1):
                m = a + 9 + (sd > 0) * 5
                while m < b - 5:
                    k = R.choices(['st_pots', 'st_nodate', 'st_barrels', 'la_andon', None, 'st_ricksha'], [4, 1.2, .8, 3, 4, .35])[0]
                    if k and edge(m, sd) + off_ > 5.6 or k in ('st_pots', 'la_andon'): e = edge(m, sd) + off_; beside(k, m, sd * (e - (.5 if k in ('st_pots', 'la_andon') else 1.1)), 'road' if k != 'st_ricksha' else 'along', turn=SKEW(8))
                    m += R.uniform(9, 19)
    lane(MARKET0[0] + 4, 1235, 25, 17); lane(1240, HALL[0] - 50, 28, None); lane(HALL[1] + 66, LANE[0] - 24, 27, None)
    for m, sd in ((1820, 1), (1856, -1), (1902, 1), (1960, -1), (2020, 1)): beside('st_barrels', m, sd * (edge(m, sd) - .55), 'road')
    # ---- the long hall behind its court: pines are green.py's; a fence, lanterns, a row of braziers up to its steps
    hm = (HALL[0] + HALL[1]) / 2
    for m in np.arange(HALL[0] - 34, HALL[1] + 40, 4.02): abs(m - hm) > 7 and beside('ga_fence', m, edge(m, 1) + .5, 'road')
    for m in np.arange(HALL[0] - 28, HALL[1] + 36, 16): beside('la_stone', m, 8.6, 'road', scale=1.4)
    for d in (12, 18, 24, 30): [put('la_stone', off(hm + s * 5, d), -perp(way(hm)), TOP(hm) - .1, scale=1.3) for s in (-1, 1)]
    for s in (-1, 1): put('pa_brazier', off(hm + s * 13, 26), -perp(way(hm)), TOP(hm) - .1, scale=1.3); spot(off(hm + s * 13, 26), 17, .8, '#ffa860'); [spot(off(hm + s * e, 31), 18, .55) for e in (12, 34, 52)]
    # ---- the pagoda lane: few lamps, all low; its court
    line(LANE[0], LANE[1], 21, lambda m, sd: edge(m, sd) - .32, 'la_andon'); c, u = city.PAGODA, city.LINE; n = perp(u)
    for e in (-34, -27): [put('la_stone', c + u * e + n * s * 5, -u, height(BENDP) + .1, scale=1.4) for s in (-1, 1)]
    for s in (-1, 1): [spot(c + u * e + n * s * 12, 26, .7) for e in (-22, 4)]; [put('ky_wall', c + n * s * (22 + .3) + u * e, -n * s, height(BENDP) + .1) for e in np.arange(-26, 24, 5.02)]
    beside('st_cat', 2476, 4.75, 'road', dy=1.42); beside('st_ricksha', BENDP + 34, 5.2, 'along')
    # ---- Gion: red lanterns are the houses' own; willows and low lamps at the canal
    line(GION[0] - 20, GION[1] - 8, 24, kerb, 'la_post')
    for i, m in enumerate(np.arange(SHIRA[0] + 4, SHIRA[1] - 26, 23)): beside('gi_willow', m, -6.3, 'road', turn=40 * i, scale=.9); beside('la_andon', m + 7, -5.3, 'road'); beside('la_andon', m + 15, -5.3, 'road')
    for m in (3440, 3560, 3650): put('ca_bridge', off(m, -5.9), perp(way(m)), TOP(m) - .02)
    beside('st_ricksha', 3486, 5.0, 'along'); beside('ka_heron', 3532, -11.4, 'along', y=plan.W_SHIRA - .12, scale=1.25)
    # ---- the great torii: stone lanterns in two rows, stalls behind them, braziers before the gate
    for m in np.arange(HEIAN[0] + 16, HEIAN[1] - 20, 13.5): [beside('la_stone', m, sd * 9.2, 'road', scale=1.7) for sd in (-1, 1) if abs(m - TORII) > 7]
    for k, m in enumerate(np.arange(HEIAN[0] + 26, HEIAN[1] - 60, 27)): [beside(f'st_stall{(k + s) % 4}' if (k + s) % 3 else 'st_nodate', m + 5, (-1, 1)[s] * 14.6, 'road') for s in (0, 1) if abs(m + 5 - TORII) > 16]
    for m in np.arange(HEIAN[0] + 8, HEIAN[1] - 34, 5.02): [beside('ky_wall', m, sd * 21.6, 'road') for sd in (-1, 1)]
    c, u = city.SHRINE, city.AV; n = perp(u)
    for s in (-1, 1): [put('pa_brazier', c - u * e + n * s * 13, -u, height(HEIAN[1]) + .1, scale=1.5) for e in (17, 34)]; [spot(c - u * 20 + n * s * e, 24, .8, '#ffb070') for e in (10, 28)]
    spot(np.array(at(TORII)), 26, .5, '#ffc090'); [put('la_stone', c - u * e + n * s * 9, n * -s, height(HEIAN[1]) + .05, scale=1.8) for e in (24, 36, 48, 60) for s in (-1, 1) if city.ROAD.distance(Point(*(c - u * e + n * s * 9))) > 6]; [spot(c - u * e + n * s * 9, 18, .6) for e in (32, 54) for s in (-1, 1)]
    for i, m in enumerate(np.arange(HEIAN[1] + 66, PATH[0] - 22, 3.1)): put(f'um_sky{i % 3}', at(m), -way(m), height(m) + .1)      # a street under paper umbrellas, from the shrine to the canal
    [spot(at(m), 14, .8, '#ffc9a0') for m in np.arange(HEIAN[1] + 66, PATH[0] - 22, 12)]
    # ---- the cherry canal: lamps between the trees, small bridges, a boat of petals
    line(land.PATH0 + 8, PATH[1] - 6, 21, 5.25, 'la_andon', -1); line(land.PATH0 + 14, PATH[1] - 6, 27, 4.7, 'la_post', 1)
    for m in np.arange(land.PATH0 + 70, PATH[1] - 60, 118): put('ca_bridge', off(m, -5.9), perp(way(m)), TOP(m) - .02)
    m = PATH[0] + 56.
    while m < PATH[1] + 40: w = lambda v: 11.5 + 1.2 * math.sin(v / 60); beside('ky_fence', m, w(m), 'road', y=g(m, 12) + .1); m += 5.02 / max(.6, math.dist(off(m + 2, w(m + 2)), off(m - 2, w(m - 2))) / 4)      # (closer together round the outside of a bend)
    beside('st_nodate', 5075, 6.8, 'road'); beside('st_kasa', 5410, 8.2, 'road')
    # ---- the lantern market: stalls both sides, three lines of lanterns close over the road
    for k, m in enumerate(np.arange(NIGHT[0] + 9, NIGHT[1] - 4, 3.9)):
        for s in (0, 1):
            if (k + 3 * s) % 7 == 6: beside('st_nodate' if k % 2 else 'st_kasa', m + .6, (-1, 1)[s] * 7.7, 'road'); continue
            beside(f'st_stall{(k * 3 + s) % 4}', m, (-1, 1)[s] * 7.5, 'road', turn=SKEW(3))
    for m in np.arange(NIGHT[0] + 4, NIGHT[1] + 2, 11.5): put('la_ropes', at(m), -way(m), height(m) - .1)
    for s in (-1, 1): beside('la_rack', NIGHT[0] - 3, s * 8.6, 'back'); beside('la_rack', NIGHT[1] + 6, s * 8.6, 'along')
    # ---- the Kamo: decks over the water from the bank, turtles to step on, a heron, lamps on the bridge
    for m in np.arange(BANK[0] - 6, BANK[1] - 4, 10.4): put('ka_yuka', off(m, 6.6), -perp(way(m)), TOP(m) + .05)
    line(BANK[0], BANK[1], 21, lambda m, sd: 3.95, 'la_andon', 1, False); b = next(q for q in BR if q['kind'] == 'stone'); u = way(b['m']); n = perp(u)
    for e in np.arange(-b['half'] + 5, b['half'] - 3, 2.7): put('ka_turtle', np.array(at(b['m'])) + u * e + n * (27 + 1.6 * math.sin(e / 7)), n if R.random() < .5 else -n, plan.W_KAMO + .02, scale=1.15)
    for e, d in ((-20, 20), (8, 35), (22, -24)): put('ka_heron', np.array(at(b['m'])) + u * e + n * d, u, plan.W_KAMO - .05, scale=1.4)
    for e in np.arange(-b['half'] + 6, b['half'], 14): [beside('br_lamp', b['m'] + e, sd * 4.72, 'road', y=height(b['m'] + e) + .3) for sd in (-1, 1)]
    for y in np.arange(5022, 5410, 10.6): put('ka_yuka', (208 + (y - 4985) * .128 - 5.6, y), (-1, .128), height(KAMO - 60) + .1)
    for y in np.arange(4730, 4966, 10.6): put('ka_yuka', (208 + (y - 4985) * .152 - 5.6, y), (-1, .152), height(KAMO - 60) + .1)
    # ---- along the palace: braziers at the gate, stone lanterns on the gravel
    pm = (PALACE[0] + PALACE[1]) / 2
    for s in (-1, 1): [put('pa_brazier', off(pm + s * e, d), -perp(way(pm)), TOP(pm) - .05, scale=1.35) for e, d in ((8, 12.5), (13, 15))]; spot(off(pm + s * 9, 14), 22, .9, '#ffa860')
    for m in np.arange(PALACE[0] + 26, PALACE[1] - 14, 24): abs(m - pm) > 20 and (beside('la_stone', m, 12.4, 'road', scale=1.5), spot(off(m, 15), 15, .5))
    line(PALACE[0] + 10, PALACE[1], 27, kerb, 'la_post', -1); lane(KAMO + 54, PALACE[0] + 8, 24, None)
    # ---- the weavers' street: silk over the road
    for i, m in enumerate(np.arange(WEAVE[0] + 4, WEAVE[1] + 14, 7.6)): put(f'we_silk{(i * 3 + i // 4) % 4}', at(m), -way(m), height(m) + .3)
    line(WEAVE[0], WEAVE[1] + 20, 23, kerb, 'la_andon'); line(PALACE[1] - 12, WEAVE[0] + 2, 13, 6.2, 'la_stone', scale=1.35); [spot(off(m, l), 17, 1.0) for m in np.arange(PALACE[1] - 14, WEAVE[0] + 8, 14) for l in (-10, 10)]; [beside('st_pots', PALACE[1] + 10 + 9 * i, sd * 8.2, 'road') for i in range(3) for sd in (-1, 1)]
    for m, sd in ((7930, 1), (8010, -1), (8092, 1), (8180, -1), (8262, 1), (8330, -1)): beside('we_wheel', m, sd * (edge(m, sd) - .5), 'road')
    lane(WEAVE[1] + 34, TEA[0] + 8, 26, None)
    # ---- up through the tea: rows on both sides, lanterns at the road's edge, two farms, the umbrella maker's yard
    for m in np.arange(TEA[0] + 34, TEA[1] - 52, 4.6):
        for sd in (-1,):
            u = way(m); n = perp(u) * sd
            for d in np.arange(12.5, 62, 9.3):
                p = off(m, sd * d); q = LineString([tuple(np.array(p) - n * 4.4), tuple(np.array(p) + n * 4.4)]).buffer(.75, cap_style=2)
                if city.ROAD.distance(q) < 7.4 or G.hit(q, .1) or math.dist(p, land.KNOLL[:2]) < 39: continue
                if any(m0 - 14 < m < m0 + 14 and sd == s0 for m0, s0 in ((8790, -1), (9130, -1), (9210, -1), (8905, -1))): continue
                a, b_ = ground(*(np.array(p) - n * 4)), ground(*(np.array(p) + n * 4)); put('te_row', p, u, min(a, b_) - .06 + abs(a - b_) * .2); G.add(q)
    for k, l in enumerate(np.arange(12.2, 73, 3.5)):      # on the right it climbs in long rows, one above the other
        for m in np.arange(TEA[0] + 60 + (k % 3) * 3.1, TEA[1] - 70, 9.75 * (1 + l / 900)):
            p = off(m, l); u = way(m); q = LineString([tuple(np.array(p) - u * 4.6), tuple(np.array(p) + u * 4.6)]).buffer(.75, cap_style=2)
            if city.ROAD.distance(q) < 7.0 or G.hit(q, .1) or (k % 6 == 5): continue      # (a path between every five)
            a, b_ = ground(*(np.array(p) - u * 4)), ground(*(np.array(p) + u * 4)); put('te_row', p, perp(u), (a + b_) / 2 - .16); G.add(q)
    c, u, L = land.STAIR; c = np.array(c); n = perp(u); s = 0.      # a small shrine's red gates climb the hillside by the pond, a lantern beside every third
    for k in range(400):
        p = c + u * s; y = ground(*p); up = max(.02, (ground(*(p + u * 1.2)) - ground(*(p - u * 1.2))) / 2.4); put('st_stair', p, -u, y + .06, scale=1.25)
        if k % 3 == 0: put(f'in_torii{k // 3 % 4}', p, -u, y - .1, scale=.62); k % 9 or [put('la_stone', p + n * sd * 3.6, -u, ground(*(p + n * sd * 3.6)) - .05, scale=.95) for sd in (-1, 1)]; k % 9 or spot(p, 11, .9, '#ffb880')
        s += min(1.2, .56 / up)
        if s > L: break
    p = c + u * (L + 7); put('ev_shrine', p, -u, ground(*p) - .2, scale=1.25); spot(p, 16, 1.0)
    for m in np.arange(KIN1 + 60, NINNA - 60, 17): sd = -1 if int(m) % 2 else 1; [(put('la_andon', off(m + a, s_ * l), way(m), g(m + a, s_ * l) + .02), spot(off(m + a, s_ * l), 9, .75, '#ffd9a0')) for s_ in (-1, 1) for a, l in ((0, 10.5), (7, 17.5)) if not G.hit(Point(*off(m + a, s_ * l)).buffer(.6))]      # low lights in the moss under the cedars
    for i, m in enumerate(np.arange(KIN1 + 96, NINNA - 70, 23)):      # open umbrellas lit from inside stand among the cedars, now left, now right
        for sd in ((-1, 1) if i % 3 == 0 else (-1 if i % 2 else 1,)):
            p = np.array(off(m, sd * (8.0 + 2.4 * (i % 2)))); q = Point(*p).buffer(1.6)
            if not G.hit(q): put('st_kasa', p, -perp(way(m)) * sd + way(m) * -.45, ground(*p) - .02, scale=1.25); G.add(q); spot(p, 12, .35, '#ffb890')
    lane(10380, 10500, 40, 15, False)
    for m in np.arange(NINNA - 40, NINNA + 42, 5.02): beside('ky_wall', m, -13, 'road', y=g(m, -13) + .05)      # a temple wall across from the great gate, cherries over it
    for m in (NINNA - 32, NINNA - 16, NINNA, NINNA + 16, NINNA + 32): beside('la_stone', m, -8.2, 'road', y=g(m, -8.2), scale=1.5); spot(off(m, -10), 15, .8)
    for m in np.arange(QUAY[0] - 58, QUAY[0] - 24, 8): beside('la_andon', m, 8.6, 'road', y=height(m) + .02); spot(off(m, 9.5), 13, 1.0)
    for i, m in enumerate(np.arange(LAST[0] + 48, FIN - 20, 26)): beside('st_nodate', m, -9.2, 'road', y=g(m, -9.2)); spot(off(m, -9), 12, .8)
    for m in np.arange(LAST[0] + 24, END - 26, 6.5): beside('la_andon', m, -7.4, 'road', y=g(m, -7.4) + .02)
    kx, ky = land.KNOLL[:2]; q = np.array(at(8720)) - (kx, ky); f = unit(q); top = ground(kx, ky); put('te_house', (kx, ky), f, top + .35, scale=1.7); spot(np.array((kx, ky)), 24, 1.0, '#ffc484')
    foot_ = np.array(at(find(kx, ky))); c = np.array((kx, ky)); n = unit(foot_ - c); [put('la_stone', c + n * t + perp(n) * s * 1.7, f, ground(*(c + n * t + perp(n) * s * 1.7)) - .05, scale=1.15) for t in (14, 19, 24, 29) for s in (-1, 1)]; [spot(c + n * t, 13, .7) for t in (13, 23)]; put('st_nodate', c + f * 12.4 + perp(f) * 9, f, ground(*(c + f * 12.4 + perp(f) * 9)))
    line(TEA[0] + 30, TEA[1] - 40, 25, 5.5, 'la_stone', scale=1.15)
    for m, sd, k in ((8790, -1, 0), (9210, -1, 1), (9130, -1, 1)): p = off(m, sd * 15); f = -perp(way(m)) * sd; put(f'fa_house{k}', p, f, max(ground(*p), TOP(m) - .3)); spot(off(m, sd * 10), 17, .6)
    for e in (-6, 1.5, 9): beside('st_kasa', 8905 + e, -(8.6 + .3 * abs(e)), 'road', y=max(g(8905 + e, -9), TOP(8905) - .2), scale=1.2)
    spot(off(8905, -9), 15, .8, '#ffb0a0')
    # ---- the golden pavilion: fences and lanterns to it, tea by the pond, pines are green.py's
    for sd in (-1, 1):
        for m in np.arange(KIN0 + 66, KINB - 22, 4.02): beside('ga_fence', m, sd * 6.0, 'road')
        for m in np.arange(KIN0 + 70, KINB - 26, 15): beside('la_stone', m, sd * 7.6, 'road', scale=1.35)
    for m in np.arange(KINB + 8, KIN1 + 44, 4.02): beside('ga_fence', m, 6.5, 'road')
    for m in np.arange(KINB + 12, KIN1 + 30, 21): beside('la_andon', m, 5.7, 'road'); beside('la_stone', m + 9, -6.2, 'road', scale=1.3)
    beside('st_nodate', KINB + 70, -7.2, 'road'); beside('st_nodate', KINB + 78, -7.6, 'road'); P = land.PAV; [spot(P + np.array(v), 26, 1.0, '#ffd070') for v in ((14, -6), (0, 14), (-12, -10))]
    # ---- the temples: stone lanterns under the cedars, the garden behind its low fence, braziers at the gate
    for m in (PATH[1] + 22, PATH[1] + 46, PATH[1] + 66): beside('la_stone', m, 5.6, 'road', scale=1.3); beside('la_stone', m + 8, -5.6, 'road', scale=1.3); spot(off(m, 9), 14, .7); spot(off(m, -9), 14, .7)
    for m in np.arange(NIGHT[0] + 6, NIGHT[1], 21): spot(off(m, 6.5), 15, .75, '#ffc48c'); spot(off(m + 10, -6.5), 15, .75, '#ffc48c')
    for m in np.arange(15140, 15212, 14): beside('la_stone', m, -6.4, 'road', scale=1.4); spot(off(m, -11), 16, .7, '#ffc4b0')
    put('in_romon', at(10210), -way(10210), height(10210) + .02, scale=1.22); [spot(off(10210 + a, b), 20, .85) for a in (-12, 6) for b in (-7, 7)]      # the cedar road's gate, at the end of the pond
    for m in np.arange(KINB + 20, KIN1 + 50, 15): spot(off(m, 6), 15, .7)
    pond = next(w[1] for w in land.WATERS if w[0] == 'Hirosawa')      # the moon pond's near shore: boats at their moorings, a deck to watch the moon from, reeds
    def shore(m, deep): return next((off(m, -l) for l in np.arange(5, 90, 1.) if pond.contains(Point(*off(m, -l))) and pond.exterior.distance(Point(*off(m, -l))) > deep), None)
    for m, k in ((11690, 5), (11900, 5.5), (11925, 9), (12210, 6.37), (12330, 7), (12350, 11)):
        p = shore(m, k); p is None or put('bo_yakata', p, way(m), plan.W_POND - .1)
    for m in (12020, 12031, 12042):
        p = shore(m, 1.0); p is None or (put('ka_yuka', p, perp(way(m)), height(m) - .1), spot(p, 18, .8))
    for j_, d in ((1, .3), (6, .6), (12, .4), (9, .2)): p = np.array(land.PADDY[j_].centroid.coords[0]); put('ka_heron', p + way(find(*p)) * (d * 20 - 8), perp(way(find(*p))), next(w[2] for w in land.WATERS if w[0] == f'Paddy {j_}') - .1, scale=1.2)
    for m in np.arange(HALL[0] - 52, HALL[0] + 14, 6.0): r_ = perp(way(m)); put('pa_wall', off(m, 13.2), -r_, TOP(m))      # the hall's garden wall, cherries behind it
    for m in np.arange(HALL[0] - 46, HALL[0] + 10, 18): spot(off(m, 12), 16, .5)
    q0 = 10540; r = perp(way(q0)); y = ground(*off(q0, -14)) + .05; put('ky_gate', off(q0, -13.4), r, y, scale=1.5); [put('pa_wall', off(q0 + s * e, -14), r, y) for e in np.arange(6.4, 32, 6.0) for s in (-1, 1)]; [put('la_stone', off(q0 + a, -9.6), r, y, scale=1.7) for a in (-5, 5)]; spot(off(q0, -9), 20, .85); spot(off(q0 - 18, -10), 16, .6); spot(off(q0 + 18, -10), 16, .6)      # a temple's wall among the cedars
    q1 = 10345; r = perp(way(q1)); y = ground(*off(q1, 13)); put('in_torii0', off(q1, 11.5), -r, y, scale=1.3); put('in_torii0', off(q1, 14.5), -r, y, scale=1.3); [put('in_fox', off(q1 + a, 9.6), -r, y, scale=1.3) for a in (-3.4, 3.4)]; put('la_stone', off(q1 + 6, 9), -r, y, scale=1.5); spot(off(q1, 11), 15, .9, '#ffb080')      # a small shrine
    for m in np.arange(KIN1 + 70, NINNA - 60, 12.5):
        for sd in (-1, 1): (abs(m - STONE) > 40 or sd < 0) and beside('la_stone', m + (sd > 0) * 6, sd * 6.0, 'road', y=g(m + (sd > 0) * 6, sd * 6.0) + .05, scale=1.55)
    for m in np.arange(STONE - 26, STONE + 27, 4.02): beside('ga_fence', m, 5.4, 'road')
    [spot(off(STONE + a, 20), 18, .8) for a in (-16, 0, 16)]; r = perp(way(NINNA))
    for s in (-1, 1): put('pa_brazier', off(NINNA + s * 13, 15), -r, TOP(NINNA) - .05, scale=1.5); spot(off(NINNA + s * 12, 15), 22, .9, '#ffa860'); [put('la_stone', off(NINNA + s * e, 10), -r, TOP(NINNA) - .05, scale=1.8) for e in (6, 20, 32)]
    # ---- down to the moon's pond: a red gate in the water, reed-side lamps, tea for moon viewers
    line(CHERRY[0] + 30, POND[0] - 40, 30, 5.2, 'la_stone', y=None); q = np.array(land.POND_ISLE.centroid.coords[0]); v = unit(np.array(at((POND[0] + POND[1]) / 2)) - q); put('in_torii0', q + v * 21, v, plan.W_POND - .7, scale=1.15); put('la_stone', q + v * 8, v, plan.W_POND + .5, scale=2.2); spot(q + v * 14, 14, .9)
    for m in np.arange(POND[0] - 8, POND[1] + 20, 17): beside('la_andon', m, -5.0, 'road')
    for m in (POND[0] + 60, POND[0] + 70, POND[0] + 190, POND[0] + 200): beside('st_nodate', m, 6.4, 'road', y=g(m, 6.4) + .04)
    # ---- the farms: thatch beside the road, sheaves on their racks, a water wheel that turns
    for i, (m, sd, k) in enumerate(((12560, 1, 0), (12690, 1, 1), (12780, -1, 0), (12890, 1, 1), (13035, -1, 0), (13092, -1, 1), (13236, 1, 0), (13372, -1, 1), (13532, 1, 1), (13622, -1, 1))):
        p = off(m, sd * (12.5 if m in (13236, 13035) else 17)); f = -perp(way(m)) * sd; f = f + way(m) * SKEW(.25); Q = city.foot(p, f, 13, 9, 1.5)
        if city.ROAD.distance(Q) < 7 or G.hit(Q) or land.WET.distance(Q) < 4: continue
        put(f'fa_house{k}', p, f, ground(*p) + .15); G.add(Q); spot(off(m, sd * 11), 16, .65); beside('la_stone', m + 9, sd * 6.0, 'road', y=g(m + 9, sd * 6)); [beside('fa_rack', m - 20 - 9 * j, sd * (15 + 6 * j), 'along', y=g(m - 20 - 9 * j, sd * (15 + 6 * j)), turn=90 + SKEW(8)) for j in range(3)]; beside('st_pots', m - 5, sd * 8.6, 'road', y=g(m - 5, sd * 8.6))
    for i, (m, sd, l) in enumerate(((12860, -1, 64), (12915, -1, 70), (13046, 1, 62), (13150, 1, 66), (13182, -1, 68), (13290, -1, 62), (13326, 1, 64), (13440, 1, 60), (13462, -1, 66), (13530, -1, 70), (12750, 1, 74), (12620, -1, 60))):      # over the flooded fields, their lights in the water
        p = off(m, sd * max(l + 9, 74)); f = -perp(way(m)) * sd + way(m) * SKEW(.3); Q = city.foot(p, f, 13, 9, 1.5)
        if G.hit(Q) or land.WET.distance(Q) < 3 or city.ROAD.distance(Q) < 9: continue
        put(f'fa_house{i % 2}', p, f, ground(*p) + .1, scale=round(R.uniform(.9, 1.15), 2)); G.add(Q); spot(p + perp(way(m)) * -sd * 6, 18, .8); [put('la_stone', p + perp(way(m)) * -sd * 9 + way(m) * a, -perp(way(m)) * sd, ground(*(p + perp(way(m)) * -sd * 9 + way(m) * a)), scale=1.3) for a in (-7, 7)]
    for k, m in enumerate(np.arange(FARMS[0] + 10, FARMS[1], 34)): sd = 1 if k % 2 else -1; beside('la_stone', m, sd * 5.6, 'road', y=g(m, sd * 5.6), scale=1.15)
    for i, P in enumerate(land.PADDY):
        lv = next(q[2] for q in land.WATERS if q[0] == f'Paddy {i}'); a0, b0, sd, t_, _ = land._T[i]
        for b in (-2.6, 2.6):
            a = a0 + 6
            while a < b0 - 4:
                l = sd * (17.5 + 19 * t_ + b); Q = off(a, l); u = np.array(off(a + 2, l)) - off(a - 2, l); k_ = math.hypot(*u) / 4; P.buffer(.6).contains(city.foot(Q, perp(way(a)), 9, 5, .2)) and put('fa_rice', Q, perp(way(a)), lv); a += 9.6 / max(k_, .5)
    for a, b, sd in land._F:      # little lamps on the banks between the fields, their light in the water
        for l in (27.4, 46.4):
            for m in np.arange(a + 9.5, b - 4, 13): p = off(m, sd * l); put('la_andon', p, -way(m), ground(*p) + .05)
    for a, b, sd, l0, l1 in ((12470, 12700, -1, 8, 34), (12505, 12586, 1, 10, 30), (13200, 13268, 1, 9, 30), (12590, 12680, 1, 26, 46), (12708, 12830, 1, 8, 36), (12930, 12990, 1, 26, 46), (13585, 13690, 1, 8, 30), (13636, 13690, -1, 10, 30), (11640, 11720, 1, 12, 34), (11860, 11990, 1, 10, 34)):      # rape in flower beside the road
        for m in np.arange(a, b, 10.2):
            for l in np.arange(l0 + 3.5, l1, 7.1):
                p = off(m, sd * l); f = -perp(way(m)) * sd; Q = city.foot(p, f, 10, 6, 1.1)
                if not G.hit(Q) and land.WET.distance(Q) > 3 and city.ROAD.distance(Q) > 5.5: put('fa_rape', p, f, ground(*p) - .05); G.add(Q)
        for m in np.arange(a + 10, b, 24): spot(off(m, sd * (l0 + 5)), 17, .6)
    for i in range(70): m = R.uniform(FARB[0] + 6, FARB[1] - 30); l = R.uniform(8, 27); p = off(m, -l); land.WET.distance(Point(*p)) > 3 and put('la_andon', p, -way(m), ground(*p) - .04)      # little lamps up the slope below the last straight
    for m in np.arange(FARB[0] + 14, FARB[1] - 30, 22): spot(off(m, -15), 17, .55)
    w = off(12986, -10.2); y = ground(*w); api['wheel'] = (w, y + 2.1 * 1.35); put('fa_wheel', w, unit(way(12986)), y, scale=1.35); spot(w, 12, .7); beside('la_stone', 12976, -7.4, 'road', y=g(12976, -7.4), scale=1.3)
    # ---- the bamboo: five rows a side, their heads together over the road, a wall of leaves behind; lamps at their feet, a fence of twigs
    A, B = BAMBOO
    for sd in (-1, 1):
        for i, (l, step) in enumerate(((5.7, 2.6), (7.4, 3.2), (9.6, 4.6), (12.8, 7.0))):
            m = A + 2 + R.random() * 3 + i
            while m < B - 2:
                k = 3 + R.randrange(2) if i < 2 else R.randrange(3); d = sd * (l + SKEW(.5)); p = off(m, d); beside(f'ba_take{k}', m, d, 'road', y=ground(*p) - .05, turn=SKEW(28), scale=round(R.uniform(.98, 1.3), 2)); m += step * R.uniform(.8, 1.2)
        for m in np.arange(A + 2, B, 5.6): beside('ba_thicket', m, sd * 19.5, 'road', y=g(m, sd * 19.5) - .1, scale=1.25); [beside('ba_moss', m + (j % 2) * 2.4, sd * d, 'road', y=g(m + (j % 2) * 2.4, sd * d) - .02, turn=90 * R.randrange(4), scale=1.15) for j, d in enumerate((7.6, 12.6))]
        for m in np.arange(A, B, 4.02): beside('ba_fence', m, sd * 4.75, 'road', y=height(m) + .05)
        for m in np.arange(A + 3 + (sd > 0) * 4, B, 8): beside('ba_spot', m, sd * 5.4, 'road', y=g(m, sd * 5.4) + .02)
    # ---- the lane to the river; the quay: moored boats with their lanterns, the bridge's lamps, boats on the far side
    lane(B + 16, QUAY[0] - 62, 23, 21); line(QUAY[0] - 30, QUAY[1] - 6, 22, kerb, 'la_post', -1)
    for i, m in enumerate(np.arange(QUAY[0] + 6, QUAY[1] - 14, 12.5)): i % 4 == 3 or beside('bo_yakata', m, 13.4 + (i % 2) * 1.2, 'along' if i % 3 else 'back', y=plan.W_OI - .1, turn=SKEW(4))
    b = next(q for q in BR if q['kind'] == 'timber')
    for e in np.arange(-b['half'] + 9, b['half'] - 7, 10.4): [beside('br_lamp', b['m'] + e, sd * 4.72, 'road', y=height(b['m'] + e) + .3) for sd in (-1, 1)]
    for m in np.arange(FARB[1] + 6, LAST[0] + 16, 17): beside('la_andon', m, -5.0, 'road'); beside('la_stone', m + 8, 5.4, 'road', scale=1.4); spot(off(m, 11), 15, .7, '#ffc0b0')
    for m in np.arange(FARB[0] + 2, FARB[1], 21): beside('la_andon', m, 5.1, 'road'); beside('la_stone', m + 10, -5.4, 'road', scale=1.4)
    # ---- the last straight: the festival's towers at the line, walls of lanterns, stalls under the trees, and past the end a court that looks over the river
    put('fi_towers', at(FIN), -way(FIN), height(FIN) + .1)
    for m in np.arange(LAST[0] + 20, FIN - 12, 17): beside('la_stone', m, -6.6, 'road', scale=1.5)
    for k, m in enumerate(np.arange(LAST[0] + 40, FIN - 20, 13)): beside(f'st_stall{k % 4}', m, 11.4, 'road', y=max(g(m, 11.4), TOP(m) - .1))
    [spot(np.array(river(a, -272)), 30, .8, '#ffc0b0') for a in (-60, 0, 60, 120, 180)]; e, u = np.array(at(END - 1)), way(END - 2); n = perp(u); y = height(END) + .2
    [put('st_court', e + u * a + n * b, -u, y - .02) for a, b in ((4.5, -12), (4.5, 0), (4.5, 12), (12.5, -12), (12.5, 0), (12.5, 12), (-3.5, -12), (-3.5, 0), (-3.5, 12), (-11.5, -12))]; [put('ga_fence', e + u * 17 + n * d, -u, y) for d in np.arange(-18, 15, 4.02)]; [put('la_stone', e + u * 15.5 + n * d, -u, y, scale=1.6) for d in (-13, -5, 5, 13)]; [put('la_rack', e + u * 14 + n * d, -u, y) for d in (13, 19)]; put('st_nodate', e + u * 9 + n * 9, -u, y); [put(f'st_stall{k}', e + u * (2.5 + 4.4 * k) + n * 17.6, -n, y) for k in range(3)]; [spot(e - n * b + u * a, 19, .6) for a in (-14, 4) for b in (15, 28)]; spot(e + u * 9, 20, .7); api['court'] = (e, u)
