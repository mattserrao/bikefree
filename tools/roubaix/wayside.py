"""What stands along the road, chapter by chapter: the canal's water and boats, the rail bridge, puddles, the open plain's mill and pylons, the party at the crossroads, streets' lamps and pennants, the small finds."""
import math, random
import numpy as np
from shapely.geometry import Point
from . import ground, plan, way
from .lay import foot
from .plan import C, CANAL_M, CH, FIN, IN, SECT, TRACK_Y, at, height, off


def apply(S, api):
    m, Y = api['m'], api['yard']; R = random.Random(1896); B = Y.beside; ug = lambda q: plan.way(q); taken = lambda p, r=1.2: Y.hit(Point(*p).buffer(r), .02)
    # ---- the canal
    W0 = ground.WATER; CN = ground.CANAL; S['streams'] = [{'name': 'Canal de Roubaix', 'path': [way.ll(*p) for p in CN[::3]], 'widthM': ground.CW + 1, 'minRoadM': 9, 'levelM': W0, 'bedM': 2.6, 'roadKeepM': 8, 'color': '#4a5a50', 'bank': False, 'mirror': '#6a4a3a'}]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(CN, axis=0).T))]; g = lambda s: np.array((np.interp(s, d, CN[:, 0]), np.interp(s, d, CN[:, 1]))); near = [s for s in np.arange(0, d[-1], 8.0) if plan.ROADT.query(g(s))[0] < 420]
    for s in near:
        p, u = g(s), g(s + 1) - g(s - 1); u /= np.hypot(*u); n = np.array((u[1], -u[0]))
        for sd in (-1, 1): Y.put('cn_quay', p + n * sd * (ground.CW / 2 + .3), -n * sd, y=W0, foot=False)
    def boat(a, m_, r, turn=0): q = off(m_, 31 + r); u = ug(m_); a_ = math.radians(turn); Y.put(a, q, (u[0] * math.cos(a_) - u[1] * math.sin(a_), u[0] * math.sin(a_) + u[1] * math.cos(a_)), y=W0 - .1, foot=False)
    boat('cn_barge1', 17990, 7.5); boat('cn_barge2', 18240, 7.8, 180); boat('cn_barge0', 18620, -7.2); boat('cn_barge1', 18905, 7.4); boat('cn_barge0', 19060, -7.2, 180); boat('cn_barge2', 19190, 7.6); q = g(d[np.argmin(np.hypot(*(CN - at(CANAL_M)).T))] - 95); u = g(d[np.argmin(np.hypot(*(CN - at(CANAL_M)).T))] - 90) - q; Y.put('cn_barge2', q, u, y=W0 - .1, foot=False)
    Y.put('cn_bridge', at(CANAL_M), -ug(CANAL_M), y=round(plan.rode(CANAL_M), 2), foot=False)
    # ---- the pit's edge, the rail bridge before the wood
    for m_, l, t in ((2210, 13, 8), (2620, -14, -6), (3420, 13, 4)): B('mn_wagon', m_, l, 'along', t + 90)
    q = CH['forest'][0] + 158; Y.put('hp_bridge', at(q), -ug(q), y=round(plan.rode(q), 2), foot=False)
    # ---- the open plain
    for m_, l in ((8480, 40), (10110, -46)): p = off(m_, l); f = -np.array(plan.H(250)); Y.put('fd_mill', p, f, m=m_, scale=1.45); y = None; Y.items.append({'asset': 'fd_sails', 'atM': m(m_), 'll': way.ll(*(p + f * 4.7 * 1.45)), 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'spin': {'rpm': 3.2, 'up': 15.3 * 1.45}, 'scale': 1.45, 'foot': False}); Y.add(Point(*p).buffer(9))
    a, h = off(7350, 430), plan.H(338); f = np.array((-h[1], h[0]))      # the power line: across the plain, over the road between the plots
    for i in range(-2, 22): p = a + h * 240 * i; (plan.ROADT.query(p)[0] > 14) and Y.put('fd_pylon', p, f, m=plan.find(*p))
    for a, m_, l in (('fd_tower', 7980, -58), ('fd_tower', 16250, 64), ('fd_tower', 19330, -70)): B(a, m_, l, 'road'); Y.add(Point(*off(m_, l)).buffer(9))
    p = off(9060, -38); Y.put('fd_strawbike', p, off(8985, 0) - p, m=9060, scale=1.15); Y.add(Point(*p).buffer(10))
    for m_, l in ((9040, -24), (9075, -26), (9090, -40), (16020, -14), (16060, 13), (16420, -13)): B('rc_bales', m_, l, 'road')
    for m_, l in ((7650, 9.5), (8700, -9.8), (9480, 9.6), (10560, -9.8), (13260, 9.8), (15640, -9.6), (16700, 9.8), (17480, -9.8)): B('fd_beets', m_, l, 'road')
    for m_, l, t in ((8130, 24, 30), (10250, -30, -50), (16140, 26, 70), (14950, -22, 12)): B('fd_tractor', m_, l, 'along', t)
    for m_, l in ((8790, 11.8), (9180, -11.5), (9360, 11.8), (13980, 12.5), (16040, 11.5), (15120, 12), (16620, -11.5)): B('fd_trailer', m_, l, 'road', 90 if l > 0 else -90)
    for m_, l, a in ((8010, 70, 'vl_barn'), (9250, 85, 'vl_cense'), (10420, -88, 'vl_cense'), (15600, 64, 'vl_cense'), (16900, -76, 'vl_cense'), (16350, 92, 'vl_barn'), (7300, -72, 'vl_barn'), (13420, -86, 'vl_cense')): p = off(m_, l); f = off(m_, 0) - p; G = foot(p, f, 54 if 'cense' in a else 24, 50 if 'cense' in a else 13, 2); (not Y.hit(G)) and (Y.put(a, p, f, m=m_), Y.add(G))
    for p, k in ((off(9900, -1900), 1.0), (off(8200, 2100), 1.0), (off(16200, 1700), 1.0), (off(14500, -2300), 1.05)): Y.put('vl_church', p, (0, -1), m=plan.find(*p))      # other villages' spires on the horizon
    # ---- the crossroads: two corners and the straight between them turned into a fairground
    X0, X1 = C[16], C[17]      # its two corners
    P = [('rc_stand0', 13800, -15, 0), ('rc_stand1', 14010, 14.5, 0), ('rc_stand2', 14100, -15, 0), ('rc_stand0', 14230, 15, 0), ('rc_stand1', 14360, -15.5, 0), ('rc_stand2', 14560, 16, 0), ('rc_stand0', 14680, -15, 0)]
    for a, m_, l, t in P: l += math.copysign(1.6, l); B(a, m_, l, 'road', t, scale=1.5); B('rc_queue', m_ + 1, l - math.copysign(4.8, l), 'away', 0); Y.add(Point(*off(m_, l + math.copysign(1.5, l))).buffer(5))
    for a, m_, l in (('rc_tent', 13905, 17), ('rc_tent', 14290, -17), ('rc_tent', 14440, 18)): B(a, m_, l, 'road'); Y.add(foot(off(m_, l), off(m_, 0) - off(m_, l), 16, 10, 1))
    m_ = 14150; l = 13.6; B('rc_dais', m_, l, 'road'); Y.add(foot(off(m_, l), off(m_, 0) - off(m_, l), 11, 8, 1))
    for k, e, o in ((5, 0, -1.5), (1, -3.4, .7), (4, -2.1, .6), (1, -.8, .7), (4, .6, .6), (3, 2.0, .7), (1, 3.3, .8), (0, -2.8, 2.4), (0, -.9, 2.5), (2, 1.3, 2.4), (3, 3.0, 2.5)): B(f'rc_band{k}', m_ + e, l + o + .4, 'road', turn=(180 if k == 5 else e * 3), up=.55 if o > -1 else 0, scale=1.12)
    for m_ in np.arange(13690, 14900, 5.5):
        for sd in (-1, 1):
            l = sd * R.uniform(13, 34); p = off(m_ + R.uniform(-3, 3), l)
            if not taken(p, 1.8) and plan.ROADT.query(p)[0] > 13: Y.put('rc_table' if R.random() < .6 else 'rc_queue', p, off(m_, 0) - p, m=m_); Y.add(Point(*p).buffer(2))
    for m_ in (13850, 13874, 13892, 14470, 14488, 14506): [B('rc_bales', m_ + e, 6.4 * (1 if m_ < 14000 else -1), 'road') for e in (-3.8, 0, 3.8)]
    # the lane that crosses here, its inn on the corner, cars and tractors left along it, more tents behind the first
    LN = ground.LANE; u, p0 = ug(LN), at(LN); r = np.array((u[1], -u[0])); inn = off(LN - 13, -27); Y.put('vl_h2', inn, u, m=LN); Y.add(foot(inn, u, 9, 10, 1)); inn2 = off(LN - 13, -36.6); Y.put('vl_h1', inn2, u, m=LN); Y.add(foot(inn2, u, 12, 10, 1)); b_ = off(LN + 13, 34); Y.put('vl_barn', b_, -u, m=LN); Y.add(foot(b_, -u, 23, 12, 1))
    for i, q in enumerate((58, 65, 72, 80, 88, 96, 104, 113)):
        for sd in (-1, 1): p = p0 + r * sd * q + u * 4.4 * (1 if i % 2 else -1); Y.put('fd_tractor' if (i * 3 + sd) % 7 == 0 else 'rc_car', p, r * sd, m=LN, paint=['#b8322a', '#e8e4da', '#2f5a8a', '#3f6a4a', '#d8b83a', '#5a6066'][(i * 5 + sd) % 6]); Y.add(Point(*p).buffer(2.4))
    for a, m_, l in (('rc_tent', 13800, 36), ('rc_tent', 14020, -34), ('rc_tent', 14330, 38), ('rc_tent', 14560, -34), ('rc_stand1', 13900, -33), ('rc_stand2', 14400, 36), ('rc_stand0', 14060, 34), ('rc_stand2', 14720, 30), ('rc_screen', 14020, 27)):
        G = foot(off(m_, l), off(m_, 0) - off(m_, l), 15 if 'tent' in a else 8, 9 if 'tent' in a else 4, .5); (not Y.hit(G)) and (B(a, m_, l, 'road'), Y.add(G))
    for i, m_ in enumerate(np.arange(13690, 14900, 27)): p = off(m_, (9.4 if i % 2 else -9.4)); taken(p, .4) or Y.put('rc_flag%d' % (i % 4), p, ug(m_), m=m_)
    TORCH = [(13730, 6.9, '#e8482e'), (13790, -7.1, '#f0c419'), (13930, 7.2, '#f0c419'), (14040, -7.0, '#2f7fd0'), (14080, 7.2, '#e8e4da'), (14200, -7.2, '#e8482e'), (14330, 7.0, '#f0c419'), (14410, -7.2, '#2f7fd0'), (14520, 7.4, '#e8482e'), (14600, -7.1, '#f0c419'), (14740, 7.2, '#e8482e'), *((a, b, c) for a, b, c in zip((4420, 4980, 5110, 5240, 5380, 5520, 5660, 5800, 6150, 6420), (7.4, -7.4, 7.4, -7.4, 7.4, -7.4, 7.4, -7.4, 7.4, -7.4), ('#e8e4da', '#e8482e', '#e8482e', '#f0572e', '#e8482e', '#f0572e', '#e8482e', '#e8482e', '#e8e4da', '#f0c419'))), (21420, 9.4, '#e8482e'), (21420, -9.4, '#f0c419')]
    S['fanSmoke'] = [{'atM': m(a), 'right': b, 'color': c, 'highM': 15, 'wideM': 8, 'puffs': 46} for a, b, c in TORCH]
    S['roadDust'] = [{'fromM': m(SECT['arenberg'][0] - 60), 'toM': m(SECT['arenberg'][1] + 40), 'color': '#a9b4b4', 'amount': .55, 'highM': 3.4, 'wideM': 13}, {'fromM': m(SECT['arbre'][0] + 100), 'toM': m(SECT['arbre'][1]), 'color': '#d9bd92', 'amount': 1.0, 'highM': 3.4, 'wideM': 9}, {'fromM': m(SECT['hem'][0] - 30), 'toM': m(SECT['hem'][1] + 40), 'color': '#ecc48a', 'amount': 1.6, 'highM': 4.4, 'wideM': 10}]
    # ---- streets: lamps, pennants over the way, benches and tubs, painted walls
    def lamps(a, b, l, step=34):
        for i, q in enumerate(np.arange(a, b, step)):
            for sd in ((1, -1)[i % 2],): any(abs(m(q) - s['s']) < 8 for s in S['avenue']['streets']) or B('tw_lamp', q, sd * l, 'road')
    lamps(20, C[4] - 60, 6.1); lamps(11345, 12960, 6.0); lamps(19830, 20760, 6.0); lamps(20800, 21530, 9.2, 26)
    for a, b, k, h, step in ((150, 470, '', 6.6, 78), (11620, 12900, '', 6.4, 31), (20140, 20760, '', 7.4, 38), (20830, 21500, '2', 8.6, 30)):
        for q in np.arange(a, b, step): Y.put('tw_bunting' + k, at(q), ug(q), m=q, y=round(plan.rode(q) + h, 2), foot=False)
    for a, b, l in ((60, 2050, 6.2), (11350, 12950, 6.25), (19840, 20760, 6.25), (20810, 21500, 9.6)):
        q = a
        while q < b: sd = R.choice((-1, 1)); any(abs(m(q) - s['s']) < 8 for s in S['avenue']['streets']) or B(R.choice(('tw_tub', 'tw_tub', 'tw_bench')), q, sd * l, 'road'); q += R.uniform(14, 34)
    # ---- small finds
    B('fn_pony', 2790, 11.5, 'road', scale=1.45); Y.put('fn_shoulders', off(plan.GATE_M - 24, 7.4), off(plan.GATE_M - 24, 0) - off(plan.GATE_M - 24, 7.4), m=plan.GATE_M - 24, scale=1.25); p = off(11215 + 14, 29.8); Y.put('fn_wheel', p, off(11215, 0) - off(11215, 30), m=11229, scale=1.35)
    import finish
    G = lambda n, a, z, m_, r_, t, dg, **o: dict(name=n, fromM=m(a), toM=m(z), lat=way.ll(*off(m_, r_))[0], lon=way.ll(*off(m_, r_))[1], topM=t, maxDeg=dg, backM=3, wideDeg=4, easeM=60, **o)
    finish.glances()['roubaix'] = [G('The slag heap', 2560, 2680, 3150, -300, 40, 26), G('The pit pony', 2730, 2768, 2790, 11.5, 2, 26), G('The windmill', 8330, 8430, 8480, 46, 12, 28), G('The band at the crossroads', 14070, 14125, 14150, 15, 4, 11), G('The mills', 18330, 18430, 18500, 60, 12, 34), G('The barge’s crew', 18560, 18596, 18626, 24, 1, 30)]
    # ---- inside the track: the podium, riders lying where they stopped
    yy = TRACK_Y + .06; Y.put('vd_podium', (4, 34), (.25, -1), m=IN, y=yy); Y.put('fn_fallen', (26, 40), (.5, -1), m=IN, y=yy); Y.put('fn_fallen', (28, -12), (1, .2), m=IN, y=yy); Y.put('rc_tent', (-14, 6), (1, 0), m=IN, y=yy); Y.put('rc_tent', (-14, -14), (1, 0), m=IN, y=yy)
