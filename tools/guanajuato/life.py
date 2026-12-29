"""Who and what fills the streets on the evening of the Day of the Dead: lamps, cut paper, altars, stalls, families with candles, singers in cloaks, an old man with his donkey, the great lady of bones; the procession that draws apart, the petals that light the way, the lamps of the ravine and the fireworks over it. The ride's own metres. [guanajuato, 28 Dec 2026]"""
import math, random
import numpy as np
from shapely.geometry import Point, Polygon
from . import land, plan, rd
from .city import ALLEYS, G, N8, SIZE, dist_open, slope
from .land import BASILICA, MARKETHALL, THEATRE_, foot, surface
from .rd import K, CANDLE0, CANDLE1, DAM, END, GARDENS, LOOKOUT, MARKET, MID0, MID1, PASEO, RAVINE, RIDGE, ROAD, SUNK, THEATRE, UNDER0, UNDER1, at, find, height, off, over, way
from .ways import edge, LANTERNS, NESTS, TW, c_, u_
SKIN = ['#c08a62', '#b07a54', '#a06c48', '#cc9a72', '#94623f']; T_ = .16; TREES = []
OPENED = [(LOOKOUT - 330, LOOKOUT + 20, -1), (RIDGE - 40, RIDGE + 170, -1), (DAM - 330, DAM + 250, -1), (K(4110), K(4275), -1), (K(5110), K(5250), 1), (K(4680), K(4800), 1)]      # where the camera looks out to one side: no tree there
WOOD = {'fig': ['roverella0'], 'pepper': ['castagno0'], 'jaca': ['mimosa0'], 'oak': ['leccio0', 'olivo0']}


def stand(api):
    put, beside = api['put'], api['beside']; R = random.Random(1102)
    OWN = type(G)()      # (what stands on the open squares, which the houses' own grid keeps free as a whole)
    free = lambda p, r=.8, road=5.4: not (OWN if land.SQUARE.contains(Point(*p)) or land.GARDEN.contains(Point(*p)) else G).hit(Point(*p).buffer(r), .05) and ROAD.distance(Point(*p)) > road
    def claim(p, r): G.add(Point(*p).buffer(r)); OWN.add(Point(*p).buffer(r))
    MARCH = (CANDLE0 - 268, CANDLE0 - 58)      # the procession's own street: nothing else stands or walks on its pavements
    def spot(asset, m, d, r=1.5, face='road', road=5.2, **o):
        p = off(m, d)
        if not free(p, r, road) or MARCH[0] < m < MARCH[1]: return False
        beside(asset, m, d, face, foot=True, **o); claim(p, r); return True
    for m, sd in ALLEYS: claim(off(m, sd * 6.0), 2.7); claim(off(m, sd * 5.2), 2.2)      # nothing stands before an alley's steps
    # ---- the square: altars, candles in circles, the great lady, tables under the laurels
    b, f = np.array(BASILICA[0], float), N8(BASILICA[1]); t = np.array((-f[1], f[0])); OWN.add(foot(b, f, 40, 69, 2)); OWN.add(Polygon([b + f * 8 + t * 24, b + f * 8 - t * 24, b + f * 21 - t * 20, b + f * 21 + t * 27])); sq = land.SQUARE.buffer(-1.5); Y = 2020.06
    put('fe_altar3', b + f * 17 + t * 12, f, y=Y, foot=True); put('fe_altar1', b + f * 16 - t * 12, f, y=Y, foot=True); put('fi_lady', b + f * 13 + t * 21, N8(f - .4 * t), y=Y, foot=True, scale=1.1)
    for i, (x, y) in enumerate(((-122, 138), (-84, 138), (-150, 158), (-64, 78), (-96, 158), (-70, 144), (-60, 122), (-88, 112), (-44, 118))):
        p = np.array((x, y), float)
        if free(p, 3.6, 9.6): put('fe_ring', p, (1, 0), y=Y, foot=True); claim(p, 3.9)
    p0, p1 = np.array((-126., 152.)), b + f * 33 + t * 3; u = N8(p1 - p0); far_ = np.hypot(*(p1 - p0))      # the way of petals over the square, from the finish to the church's door
    from shapely.geometry import LineString; WAY = LineString([(-150, 168), tuple(p1)])
    for s_ in np.arange(1, far_ - 5, 14.2):
        p = p0 + u * s_
        if sq.contains(Point(*p)) and ROAD.distance(Point(*p)) > 9: put('fe_carpet', p, u, y=Y, foot=True); OWN.add(foot(p, u, 6.4, 14))
    n = 0
    for i in range(900):
        p = np.array((R.uniform(-190, -10), R.uniform(20, 180)))
        if not sq.contains(Point(*p)) or not free(p, .9, 6.6): continue
        k = R.choice(['fi_vela', 'tr_laurel', 'fi_kin0', 'fi_kin1', 'fi_vela', 'fi_kin2', 'st_table', 'fi_kin3', 'fi_vela']); k = 'fi_vela' if k == 'tr_laurel' and (not free(p, 2.4, 9) or R.random() < .5 or WAY.distance(Point(*p)) < 17) else k; q = at(find(*p)); put(k, p, N8(q - p) if k[:6] == 'fi_kin' else (R.uniform(-1, 1), R.uniform(-1, 1)), y=Y, foot=True); claim(p, 1.25); n += 1
        if n > 165: break
    for i in range(700):      # both sides of the way between the tunnel's mouth and the square: the same feast, right up to the road
        m = R.uniform(CANDLE1 + 9, END + 16); d = R.choice((-1, 1)) * R.uniform(8.6, 30); p = off(m, d)
        if sq.contains(Point(*p)) or G.hit(Point(*p).buffer(1.0), .05) or OWN.hit(Point(*p).buffer(1.0), .05) or ROAD.distance(Point(*p)) < 8.3: continue
        k = R.choice(['fi_vela', 'fi_vela', 'fi_kin0', 'fi_kin2', 'st_table', 'fe_altar2', 'st_pots', 'fi_kin1', 'fe_stall2']); q = at(find(*p)); put(k, p, N8(q - p), y=surface(*p) + .03, foot=True); claim(p, 1.7 if k[:2] == 'fe' else 1.3)
    # ---- the garden: laurels in a ring, the bandstand, benches, lamps
    sq0 = None; c = np.array((22., -14.)); put('gs_kiosk', c, (-.4, -1), y=2020.7, foot=True); claim(c, 4.6); g = land.GARDEN.exterior; L = g.length
    for i in range(int(L // 7)):
        q = g.interpolate(i * 7); p = np.array(q.coords[0]) * .86 + c * .14
        if ROAD.distance(Point(*p)) > 7.6: put('tr_laurel' if i % 2 else 'st_bench', p, N8(c - p), y=2020.65, foot=True, scale=1 if i % 2 else 1); claim(p, 1.2)
    # ---- lamps: posts in the open streets, lanterns on the tunnel walls, nests of candles in the second one
    for a, e, gap in ((4, SUNK[0][0], 21), (SUNK[0][1], K(2320), 21), (K(7000), SUNK[1][0], 24), (SUNK[1][1] + 4, END - 4, 17)):
        for i, m in enumerate(np.arange(a, e, gap)): sd = 1 if i % 2 else -1; free(off(m, sd * 6.0), .3, 5.4) and beside('st_farol', m, sd * 6.0, 'along')
    for i, m in enumerate(np.arange(K(2330), K(3420), 27)): sd = 1 if i % 2 else -1; beside('st_farol', m, sd * 5.05, 'along') if not LOOKOUT - 345 < m < LOOKOUT + 96 else None
    for m in np.arange(LOOKOUT - 335, LOOKOUT + 92, 27): beside('st_farol', m, 11.4, 'along')      # (at the lookout behind the pavement, by the houses: at the kerb a lantern as big as a house stood in the camera's eye)
    for i, m in enumerate(np.r_[np.arange(K(3430), K(4960), 28), np.arange(K(5790), K(7000), 25)]): beside('st_farolito' if m < K(5870) else 'st_farol', m, (1 if i % 2 else -1) * 5.05, 'along')
    for i, m in enumerate(np.arange(K(5860), K(6980), 56)): put('st_string', at(m), way(m), y=height(m))
    for m, sd, x in LANTERNS: beside('tn_lamp', m, sd * (TW - .02 + x), 'road')      # (these and the nests of candles stand where the tunnels' light was worked out from: ways.py, light.py)
    for m in (CANDLE1 + 2.2, CANDLE1 + 5.6): [beside('tn_glow', m, sd * 6.75, 'road', foot=True) for sd in (-1, 1)]      # (the mouth's own corners)
    for m, sd, d in NESTS: beside('tn_glow', m, sd * d, 'road', foot=True)
    for a, e, gap in ((MID0 + 6, MID1 - 4, 14), (SUNK[0][0] + 24, UNDER0 - 6, 14), (UNDER1 + 8, SUNK[0][1] - 20, 14), (SUNK[1][0] + 18, CANDLE0 - 3, 9)):
        for i, m in enumerate(np.arange(a, e, gap)): beside('tn_lamp', m, (1 if i % 2 else -1) * (TW - .02), 'road')
    for a, e in ((UNDER0 + 6, MID0 - 4), (MID1 + 6, UNDER1 - 4)):      # the first sunk street keeps the feast too: fewer candles, cut paper under the crown
        for i, m in enumerate(np.arange(a + 20, e - 8, 34)): put(f'st_papel{i % 3}', at(m), way(m), y=height(m) - 1.6)
    for i, m in enumerate(np.arange(CANDLE0 - 222, CANDLE0 - 3, 4.6)): beside('tn_glow', m, (1 if i % 2 else -1) * (TW - .35 if m > SUNK[1][0] + 10 else 6.75), 'road', foot=True)      # (the procession's way is laid with candles, or its people are only shadows)
    # ---- over the street: cut paper in the centre and the market, lamps on wires by the gardens; marigold arches where a chapter begins
    for i, m in enumerate(np.arange(K(118), SUNK[0][0] - 20, 17)): put(f'st_papel{i % 3}' if i % 4 != 3 else 'st_string', at(m), way(m), y=height(m))
    for i, m in enumerate(np.arange(SUNK[0][1] + 30, K(2310), 15)): put(f'st_papel{i % 3}' if i % 3 != 2 else 'st_string', at(m), way(m), y=height(m))
    for i, m in enumerate(np.arange(K(7030), SUNK[1][0] - 10, 24)): put('st_string' if i % 3 != 1 else f'st_papel{i % 3}', at(m), way(m), y=height(m))
    for m in np.arange(c_(.30) + 12, c_(.62) - 6, 14): put(f'st_papel{int(m) % 3}', at(m), way(m), y=height(m) - 1.35)
    for m in (SUNK[0][1] + 14, 2322, 5000, 7008, SUNK[1][0] + 8): put('fe_arch', at(m), way(m), y=height(m) + .1)
    for i, m in enumerate(np.arange(K(2345), LOOKOUT - 340, 19)): put(f'st_papel{i % 3}' if i % 3 else 'st_string', at(m), way(m), y=height(m))      # the climb dressed too, all the way up
    for i, m in enumerate(np.arange(K(2340), LOOKOUT - 345, 7.5)): sd = 1 if i % 2 else -1; beside(['st_pots', 'fi_vela', 'fi_kin1', 'st_pots', 'fe_altar2', 'fi_kin3', 'tn_glow'][(i * 5) % 7], m, sd * 5.3, 'road', foot=True, scale=.78) if ROAD.distance(Point(*off(m, sd * 5.3))) > 4.7 else None
    put('fe_meta', at(END - .4), way(END - .4), y=height(END - .4) - .02)
    # ---- the market street: stalls on both pavements, altars in the doorways, the lady at its head
    n = [0, 0]
    for m in np.arange(SUNK[0][1] + 22, K(2316), 9.5):
        for sd in (-1, 1):
            if R.random() < (.62 if 1720 < m < 2000 else .34): n[0] += spot(f'fe_stall{R.randint(1, 4)}', m + R.uniform(-1.5, 1.5), sd * 6.05, .95, road=4.85, scale=.92)
            elif R.random() < .3: n[1] += spot(R.choice(['fe_altar2', 'fi_vela', 'st_pots']), m, sd * 6.2, .8, road=5.2)
    for a, e, k in ((K(112), SUNK[0][0] - 8, .26), (K(7015), SUNK[1][0], .24)):
        for m in np.arange(a, e, 10):
            for sd in (-1, 1):
                if R.random() < k: spot(R.choice(['fe_altar2', 'st_pots', 'fi_vela', 'st_table', 'fe_stall1', 'st_pots']), m, sd * 6.1, .85, road=5.0)
    spot('fi_lady', MARKET + 40, -6.4, 1.2, road=5, scale=.9)
    # ---- families with candles at the road's edge, thick where the feast is, thinner between
    for a, e, gap in ((K(150), SUNK[0][0], 19), (SUNK[0][1], K(2310), 17), (K(2340), K(2720), 52), (LOOKOUT - 330, LOOKOUT + 40, 24), (K(4980), K(5300), 40), (K(5650), K(6900), 88), (K(7010), SUNK[1][0], 21)):
        m = a
        while m < e: sd = R.choice((-1, 1)); sd = 1 if LOOKOUT - 330 < m < LOOKOUT else sd; d = 5.55 if a in (K(150), K(7010)) or a == SUNK[0][1] else 4.85; spot(f'fi_kin{R.randint(0, 3)}', m, sd * d, .8, road=4.4); m += gap * R.uniform(.7, 1.3)
    for m, sd, k in ((u_(.18), 1, 'fi_kin0'), (u_(.42), -1, 'fi_kin2'), (u_(.55), 1, 'fe_altar2'), (u_(.80), -1, 'fi_kin1'), (MID0 + 22, 1, 'fe_stall1'), (MID0 + 40, -1, 'fe_altar2'), (MID1 + 40, 1, 'fi_kin3'), (MID1 + 120, -1, 'fi_kin0'), (MID1 + 190, 1, 'fe_altar2'), (CANDLE0 + 60, -1, 'fe_altar2'), (CANDLE0 + 120, 1, 'fi_kin1'), (c_(.70), -1, 'fi_kin2'), (c_(.80), 1, 'fe_altar2'), (c_(.90), -1, 'fi_kin0')): beside(k, m, sd * 5.25, 'road', foot=True, scale=.92)
    # ---- the small finds
    beside('fi_tuna', c_(.46), 6.35, 'road', foot=True, scale=1.12); beside('fe_altar3', c_(.54), -6.9, 'road', foot=True); beside('fi_tuna', 560, 5.9, 'road', foot=True) if False else spot('fi_tuna', K(330), -5.75, 1.6, road=4.2)
    beside('fi_burro', u_(.62), -5.2, 'along', foot=True, scale=1.1); beside('fi_burro', K(2452), 5.0, 'back', foot=True, scale=1.15)
    # ---- the ridge keeps the feast too: wayside altars in the walls' gaps, candles along the kerbs, an arch of flowers where the fields begin and end
    for i, m in enumerate(np.arange(K(3352), K(5230), 23)): sd = -1 if i % 2 == 0 else 1; k = ('fe_altar2', 'st_pots', 'fi_kin1', 'fi_vela', 'fe_altar2', 'st_bench', 'fi_kin3', 'st_pots')[i % 8]; w_ = any(edge(q, sd) for q in (m - 3, m, m + 3)); beside('st_pots' if w_ and k in ('fe_altar2', 'st_bench') else k, m, sd * (4.95 if w_ else 6.1), 'road', foot=True, scale=.9); w_ or [G.add(Point(*off(m, sd * d_)).buffer(2.1)) for d_ in (8, 11, 14, 17)]      # (behind each gap a path runs into the fields)
    for i, m in enumerate(np.arange(K(3330), K(5240), 17)): beside('tn_glow', m, (1 if i % 3 else -1) * 5.0, 'road', foot=True)
    for m in (K(3322), K(4300)): put('fe_arch', at(m), way(m), y=height(m) + .1)
    for m in np.arange(K(3420), K(4900), 58): put(f'st_papel{int(m) % 3}', at(m), way(m), y=height(m)); [beside('fe_palo', m, sd * 5.35, 'road') for sd in (-1, 1)]
    q = off(K(4770), 10.6); G.add(Point(*q).buffer(3.6)); put('fe_craneo', q, N8(at(K(4735)) - q), y=max(surface(*q), height(K(4770)) - .3), foot=True, scale=1.12)      # a sugar skull as tall as a house
    e_ = off(K(5205), 47); f_ = N8(at(K(5165)) - e_); put('gs_ermita', e_, f_, y=surface(*e_) + .3, scale=1.35); G.add(foot(e_, f_, 32, 22, 1)); a_ = off(K(5205), 7.4)      # the chapel on the hill above the dam, a way of candles up to it
    for i in range(34):
        t = (i + .5) / 34; p = a_ + (e_ + f_ * 5 - a_) * t + rd.right(K(5205)) @ np.array(((0, 1), (-1, 0))) * 9 * math.sin(t * 9.4) * (1 - t * .5)
        put('tn_glow', p, f_, y=surface(*p) + .05, foot=True, scale=1.9); G.add(Point(*p).buffer(2.2))
    # ---- the garden below the dam, km 5.5 to 5.9: raised beds along both pavements, stairs between them, a bandstand, a fountain, jacarandas behind (the plainest stretch of the first round)
    GA, GB = K(5290), K(5835); nb = 0
    for sd in (-1, 1):
        m = GA + (4 if sd > 0 else 0); i = 0
        while m < GB:
            st = i % 4 == 3; w = 5.6 if st else 8.7; q = off(m + w / 2, sd * 6.5)
            if not land.LAKE.buffer(4).contains(Point(*q)) and free(q, 1.2, 5.9): beside('jd_steps' if st else f'jd_bed{(i + (sd > 0)) % 2}', m + w / 2, sd * 6.35, 'road', foot=True); nb += 1; G.add(__import__('guanajuato.city', fromlist=['foot']).foot(q + rd.right(m) * sd * .2, -rd.right(m) * sd, w, 4.4))
            m += w; i += 1
    for a_, m, d, sc in (('gs_kiosk', K(5640), 19, 1.0), ('st_fuente', K(5560), 15.5, 1.3), ('st_fuente', K(5745), -15.5, 1.3)):
        q = off(m, d)
        if free(q, 3.6, 9): put(a_, q, -rd.right(m) * np.sign(d), y=max(surface(*q), height(m)) + .05, foot=True, scale=sc); claim(q, 4.8 if a_ == 'gs_kiosk' else 3.0)
    for m in np.arange(GA + 5, GB, 12.5):
        for sd in (-1, 1):
            q = off(m, sd * 12.6)
            if free(q, 2.0, 10) and not land.LAKE.buffer(4).contains(Point(*q)): TREES.append((m, sd, 12.6, 'jaca', round(R.uniform(.78, .98), 2))); claim(q, 2.6)
    print('  garden beds', nb)
    # ---- the dam and its park: boats on the water, old trees, benches; the gardens' road under pepper trees
    for i, (x, y) in enumerate(((905, -1470), (948, -1462), (990, -1500), (1032, -1490), (960, -1522), (1012, -1532))): put('dm_boat', (x, y), (math.cos(i * 1.9), math.sin(i * 1.9)), y=land.WATER + .02, scale=1.25)
    n_sh = 0
    for i in range(900):      # the lake by candlelight, thickest under the road
        p = np.array((R.uniform(*np.array(land.LAKE.bounds)[[0, 2]]), R.uniform(*np.array(land.LAKE.bounds)[[1, 3]]))); e = ROAD.distance(Point(*p))
        if land.LAKE.buffer(-5).contains(Point(*p)) and e < 110 and R.random() < 1.15 - e / 100 and not OWN.hit(Point(*p).buffer(3.4), .05): put('dm_vela', p, (R.uniform(-1, 1), R.uniform(-1, 1)), y=land.WATER + .02, scale=1.5); OWN.add(Point(*p).buffer(3.4))
    for i in range(420):      # families along the shore, between the road and the water: tables, candles, an altar, clipped laurels
        m = R.uniform(5195, 5700); d = -R.uniform(7.6, 24); p = off(m, d); k = R.choice(['fi_vela', 'st_table', 'fi_kin0', 'fi_kin2', 'tr_laurel', 'fi_vela', 'st_table', 'fe_altar2', 'fe_stall4', 'fi_kin3', 'st_bench'])
        if land.LAKE.buffer(3).contains(Point(*p)) or not free(p, 1.5, 7) or abs(land.ground(*p) - height(m)) > 3.5 or n_sh > 74: continue
        q = at(find(*p)); put(k, p, N8(q - p), y=land.ground(*p) + .03, foot=True); claim(p, 2.3 if k[:2] == 'fe' or k == 'tr_laurel' else 1.7); n_sh += 1
    for m in np.arange(LOOKOUT - 320, LOOKOUT + 78, 6.4):      # across from the parapet, those who have come up for the view
        k = R.choice(['fi_vela', 'st_table', 'fe_altar2', 'st_pots', 'fe_stall4', 'fi_kin1', 'st_bench', 'fe_stall1', 'fi_kin3', 'st_pots']); d = R.uniform(7.6, 9.6); p = off(m, d)
        if free(p, 1.5, 6.4): put(k, p, -rd.right(m), y=max(surface(*p), height(m) + .15) + .03, foot=True); claim(p, 1.9)
    for a, e, every, near_, wide, ks in ((K(2480), LOOKOUT - 345, 5.5, 7.6, 24, ['tr_laurel', 'st_table', 'fi_vela', 'fi_kin2', 'fe_stall3', 'st_pots', 'tr_laurel', 'fe_altar1', 'st_bench']), (K(5850), K(7100), 7.0, 7.4, 17, ['tr_laurel', 'st_pots', 'fi_vela', 'st_table', 'pl_agave', 'st_pots', 'fe_altar2', 'st_bench', 'fi_kin0', 'fe_stall1'])):      # wherever the street opens into a yard or a little square, something stands in it
        for m in np.arange(a, e, every):
            for sd in (-1, 1):
                d = R.uniform(near_, wide) if R.random() < .6 else R.uniform(near_, near_ + 3); p = off(m + R.uniform(-2, 2), sd * d); k = R.choice(ks); r = {'tr_laurel': 2.1, 'fe_altar1': 2.2}.get(k, 1.5)
                if free(p, r, 6.2) and abs(surface(*p) - height(m)) < 3: put(k, p, N8(at(find(*p)) - p), y=(max(surface(*p), height(m) + .15) + .02 if K(5830) < m < K(6998) and d < 10.7 else surface(*p)) + .03, foot=True); claim(p, r + .5)
    for i, m in enumerate(np.arange(K(4920), K(5760), 11)): sd = 1 if i % 2 else -1; q = off(m, sd * 4.95); put('tn_glow', q, -sd * rd.right(m), y=height(m) + T_, foot=True, scale=1.1)
    for m in np.arange(K(4990), K(5760), 48): put('st_string', at(m), way(m), y=height(m)); [beside('st_farolito', m, sd * 5.05, 'along') for sd in (-1, 1)]
    n = 0; ends = []; ROWS = [('pl_cempa', K(3300), K(3530), (-1, 1)), ('pl_oro', K(3610), K(3790), (-1, 1)), ('pl_cempa', K(3830), K(4085), (-1, 1)), ('pl_tercio', K(4088), K(4300), (1,)), ('pl_cempa', K(4290), K(4500), (-1, 1)), ('pl_tercio', K(4500), K(4620), (-1,)), ('pl_oro', K(4530), K(4700), (1,)), ('pl_cempa', K(4660), K(4880), (-1, 1)), ('pl_tercio', K(5095), K(5150), (1,)), ('pl_oro', K(5150), K(5255), (1,))]; from .city import foot as _ft
    for k, a, e, sds in ROWS:      # the flower fields of the ridge, both sides, a belt of rows that ends where a house or a grave stands
        for sd in sds:
            for d in (9.2, 14.4, 19.6) + ((24.8, 30.0) if sd < 0 or a > K(5000) else ()):
                for m in np.arange(a, e, 10.4):
                    p = off(m, sd * d); f = -sd * rd.right(m); g = _ft(p + f * 2.6, f, 10.4, 5.2, 0)
                    if G.hit(g, .5) or ROAD.distance(g) < 5.6 or abs(land.ground(*p) - land.ground(*off(m, sd * (d + 2.5)))) > .5 or land.ground(*p) - height(m) < -4: continue
                    put(k, p, f, y=land.ground(*p) - .03, foot=True); G.add(g); n += 1; ends.append((m, sd, d))
            for m in np.arange(a + 24, e - 10, 62): q = off(m, sd * 6.7); put('fi_pick', q, -sd * rd.right(m), y=land.ground(*q) + .03, foot=True, scale=1.05)
    for m, sd, d in ends:      # every row that ends in the open runs out in single bushes
        for s_ in (-1, 1):
            if any(b == sd and c == d and 0 < (a - m) * s_ < 12 for a, b, c in ends): continue
            q = off(m + s_ * 6.5, sd * d)
            if not G.hit(Point(*q).buffer(.8), .4): put('pl_orla', q, -s_ * rd.right(m), y=land.ground(*q) - .03, foot=True, scale=1.0)
    print('  field pieces', n); n = 0
    for a, e, step, ds, ks, thin in ((K(4950), K(5840), 12, (9, 15, 22, 31), ('fig', 'fig', 'pepper', 'oak'), .30), (K(5840), K(7000), 15, (8.4, 15, 24), ('pepper', 'fig', 'jaca', 'pepper'), .34), (K(3280), K(4950), 24, (7.6, 16, 27, 40), ('pepper', 'pl_nopal', 'oak', 'pl_agave', 'pl_nopal', 'oak'), .36), (K(2340), K(2760), 30, (8.4,), ('pepper', 'pl_nopal'), .3)):
        for m in np.arange(a, e, step):
            for sd in (-1, 1):
                for d in ds:
                    q = m + R.uniform(-4, 4); d_ = d + R.uniform(-.8, 1.6); p = off(q, sd * d_); k = R.choice(ks); r = {'fig': 5.2, 'pepper': 4.0, 'oak': 3.4, 'jaca': 4.2}.get(k, 1); look = any(x - 20 < q < y + 20 and s_ == sd for x, y, s_ in OPENED)
                    if R.random() < thin or (d < 12 and DAM - 480 < q < DAM + 40) or look and k[:3] != 'pl_' or not free(p, r * .6, 5.6 + r * .55) or land.LAKE.buffer(2).contains(Point(*p)) or abs(land.ground(*p) - height(q)) > 11: continue
                    if k[:3] == 'pl_': put(k, p, (R.uniform(-1, 1), R.uniform(-1, 1)), y=land.ground(*p) + .02, foot=True, scale=R.uniform(.85, 1.25) * (1.7 if k == 'pl_nopal' else 1.3))
                    else: TREES.append((q, sd, d_, k, round(R.uniform(.72, 1.05) * (.8 if d < 9.5 else 1), 2)))
                    claim(p, r * .72); n += 1
    print('  planted', n, 'things', len(__import__('guanajuato.city', fromlist=['ITEMS']).ITEMS))


def apply(S, api):
    E = api['END']; LL = lambda p: [round(float(v), 7) for v in plan.ll(*p)]; Q = random.Random(9)
    S['treeRows'] = [{'fromM': round(q - .25, 1), 'toM': round(q + .25, 1), 'lateralM': round(d, 1), 'everyM': 5, 'species': WOOD[k], 'sides': 'right' if sd > 0 else 'left', 'gap': 0, 'scale': s} for q, sd, d, k, s in TREES]
    from italy_scenes import race
    S['raceDay'] = {**race(20, E, [], flags=[['h', '#d8327a', '#f0901c', '#6a3f9a']] * 5 + [['h', '#2f8f8a', '#f3ead8']], words=['GUANAJUATO', 'VAMOS', 'ANDALE'], seed=1741, heli=False), 'barriers': [], 'kmToGo': [], 'flammeRouge': False, 'banners': False, 'startM': None, 'paint': [], 'spray': False, 'fanShirts': ['#d8327a', '#f3ead8', '#f0901c', '#6a3f9a'], 'ownLook': True, 'mild': True, 'ownArch': 'all', 'labels': {'finish': 'META', 'flamme': '\u00daLTIMO KM', 'km': '{n} KM', 'start': 'SALIDA'}, 'cheers': ['\u00a1VAMOS!', '\u00a1\u00c1NDALE!', '\u00a1BRAVO!', '\u00a1VENGA!']}
    S['company'] = 4
    z = lambda a, b, n, side, w=(1.5, 2.5): {'fromM': round(a), 'toM': round(b), 'per100': n, 'side': side, 'walk': list(w)}
    S['streetPeople'] = {'seed': 1741, 'smooth': True, 'kerbM': 1.4, 'look': {'shirts': ['#f3ead8', '#d8327a', '#2f8f8a', '#e8a12e', '#6a3f9a', '#c8302c', '#f7f2e8', '#3f73a8'], 'pants': ['#2c2a30', '#3a3446', '#5a4030', '#2f3a4a'], 'sleeves': .75, 'skirts': .45, 'skin': SKIN, 'hairs': [0, 0, 0, 1], 'jackets': 0, 'hoodies': 0, 'beanies': 0, 'caps': .02, 'packs': .02}, 'zones': [z(20, K(640), 7, 'left', (2.7, 3.3)), z(20, K(640), 7, 'right', (2.7, 3.3)), z(SUNK[0][1], K(2320), 6, 'left', (2.7, 3.3)), z(SUNK[0][1], K(2320), 6, 'right', (2.7, 3.3)), z(K(7010), CANDLE0 - 272, 8, 'left'), z(K(7010), CANDLE0 - 272, 8, 'right')]}
    H = []; b, f = np.array(BASILICA[0], float), N8(BASILICA[1]); t = np.array((-f[1], f[0]))
    for x, y, n, r in ((*(b + f * 21), 10, 8), (*(b + f * 27 + t * 12), 9, 7), (*(b + f * 23 - t * 13), 8, 6), (-122, 138, 9, 8), (-150, 158, 8, 7), (-86, 122, 11, 8), (-64, 78, 9, 7), (-98, 154, 7, 7), (22, -14, 9, 8), (-66, -44, 7, 5)):
        for _ in range(n):
            a = Q.uniform(0, 6.28); p = (x + r * math.sqrt(Q.random()) * math.cos(a), y + r * math.sqrt(Q.random()) * math.sin(a))
            if ROAD.distance(Point(*p)) < 7.0: continue
            q = rd.xz(*p); H.append({'x': round(q[0], 2), 'z': round(q[1], 2), 'y': round(max(surface(*p), 2020.0) + .06, 2), 'yaw': round(Q.uniform(-3.1, 3.1), 2), 'clip': Q.choice(['look', 'chat', 'idle', 'chat', 'photo'])})
    S['streetPeople']['here'] = H
    # ---- the procession before the second tunnel; petals that light the way inside it on the second lap, and fall in the square
    S['procession'] = [{'fromM': CANDLE0 - 262, 'toM': CANDLE0 - 6, 'count': 640, 'poles': .55, 'partM': [62, 28], 'speed': .5, 'lat': [.75, 2.7], 'side': [3.95, 5.8], 'kerbM': 3.2, 'costumes': {'rows': 3, 'bandAt': [.60], 'giantsAt': [.12, .30, .47, .82], 'altarAt': [.39]}, 'tops': ['#e6d3b0', '#d8327a', '#e8c22e', '#6a3f9a', '#f0901c', '#1e1a22', '#b0205c', '#2f8f8a'], 'bottoms': ['#b0205c', '#6a2a78', '#c8302c', '#1f6f76', '#e6d3b0', '#8a1c3c', '#d8327a', '#2f3f86', '#e07a1c']}]
    # [second round] the pavements full: people dressed for the day line them, in groups, wherever the feast is; the lamps' breath before the tunnel of candles
    line = lambda a, b, n, **o: {'fromM': round(a), 'toM': round(b), 'count': n, 'stand': True, 'poles': .12, 'clump': .55, 'lat': [1, 2], 'side': [3.95, 4.75], 'kerbM': 3.2, 'costumes': {'rows': 2}, 'tops': TOPS, 'bottoms': BOTS, **o}
    TOPS, BOTS = S['procession'][0]['tops'], S['procession'][0]['bottoms']
    S['procession'] += [line(5, K(104), 230), line(K(150), K(318), 270), line(K(342), K(490), 240), line(K(512), K(640), 190), line(SUNK[0][1] + 24, K(1918), 200), line(K(1942), K(2108), 260, costumes={'rows': 2, 'bandAt': [.5]}), line(K(2132), K(2300), 260), line(K(7035), CANDLE0 - 300, 420),
        line(K(2350), LOOKOUT - 345, 420, side=[4.25, 5.0], kerbM=3.45, clump=.62), line(LOOKOUT - 330, LOOKOUT + 70, 190, side=[4.3, 5.1], kerbM=3.45, sides='right', clump=.5), line(K(3470), K(3700), 90, side=[4.3, 5.0], kerbM=3.45, clump=.75), line(K(4180), K(4420), 80, side=[4.3, 5.0], kerbM=3.45, clump=.8), line(K(5890), K(6990), 640, side=[4.3, 5.0], kerbM=3.45, clump=.98), line(CANDLE1 + 12, E - 6, 26, clump=0)]
    S['candleWake'] = {'atM': CANDLE0, 'toM': CANDLE1, 'lap': 1, 'outM': 30, 'backM': 80, 'leadM': 44, 'low': .10}
    S['petalTrail'] = {'fromM': CANDLE0 + 24, 'toM': round(E) - 2, 'perM': 26, 'wideM': 3.05, 'leadM': 48, 'wakeAt': .93, 'k': 1.0}
    S['petals'] = {'zones': [{'fromM': CANDLE1 + 6, 'toM': round(E), 'k': .8}, {'fromM': 0, 'toM': round(K(110)), 'k': .8}], 'colors': ['#f7a42a', '#f0801c', '#ffc24a'], 'count': 620, 'storm': {'fromM': CANDLE1 - 6, 'toM': round(E), 'count': 1500, 'wind': 3.2, 'from': 'left', 'colors': ['#f7a42a', '#f0801c', '#ffc24a'], 'size': 1.1, 'base': .34, 'calm': .4}}
    # ---- the ravine lights up, seen from the lookout on the second lap: lamps from the square outwards, then rockets over it
    P = []
    for i in range(1500):
        x, y = Q.uniform(-820, 560), Q.uniform(-420, 520); d = ROAD.distance(Point(x, y))
        if d < 38 or land.SQUARE.distance(Point(x, y)) < 75 or (x < -80 and y < -150): continue      # (near by they were great balls of light in the air)
        h = land.ground(x, y)
        if h < 2094: P.append((math.hypot(x + 60, y - 80) + Q.uniform(0, 60), [*LL((x, y)), round(Q.uniform(8.5, 13), 1)]))
        if len(P) > 640: break
    S['lampRise'] = {'flood': [{'kit': 'models/guanajuato/town.json', 'asset': 'gs_basilica', 'at': LL(b), 'y': 2021.0, 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'scale': land.BIG, 'highM': 48, 'fromM': CANDLE1 - 60, 'fullM': round(E) - 2, 'k': 2.3, 'rest': .15}], 'lamps': {'fromM': LOOKOUT - 480, 'fullM': LOOKOUT - 60, 'points': [p for _, p in sorted(P)], 'colors': ['#ffc97a', '#ffb658', '#ffdca0', '#ff9a4a'], 'sizeM': 1.0, 'k': 1.15}, 'wakeAt': .72, 'seenToM': 0}
    F = [(-40, 210), (90, 130), (-190, 190), (160, 20), (-320, 240), (20, 300), (-120, 330)]
    S['fireworks'] = {'atM': 20, 'side': 'left', 'lat': 0, 'reachM': 60, 'seconds': 34, 'from': [[*LL(p), round(max(2020, land.ground(*p)) + 14, 1)] for p in F], 'high': [75, 165], 'sizeK': 2.2, 'salvo': 2, 'sparkK': 1.3, 'duringRide': [round(E + LOOKOUT - 330), round(E + LOOKOUT + 260)]}
    S['kites'] = [{'atM': round(K(3700) + 14 * i), 'side': 'right', 'lat': 16 + 6 * (i % 3), 'upM': 13 + 3 * (i % 4), 'awayM': 34, 'toDeg': 40 + 9 * i, 'sizeM': 3.8, 'paints': [['#d8327a', '#f3ead8'], ['#f0901c', '#6a3f9a'], ['#2f8f8a', '#e8c22e']][i % 3]} for i in range(5)]
    S['life'] = {'kit': 'wildlife', 'name': 'the hills', 'ravens': 3, 'eagles': 1, 'moments': []}
