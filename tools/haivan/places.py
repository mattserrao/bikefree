"""What stands beside the road, as one street kit (scene "roadKit", models: street_kit.py): the villages, the lagoon's boats and huts, the bridge, the fort on the saddle with its two gates, viewpoints, finds, the beach at the finish; and what sails."""
import math, random
import numpy as np
from . import layout, way
from .ground import BRIDGE, GATE, SHORE

CAST = [f'nguoi{k}' for k in range(10)]
AVENUE = (19880, 20310)
STOP = ((4560, 'giay', 'xemay5'), (5060, 'sap2', 'xemay3'), (6430, 'giay', 'xemay5'), (7930, 'lociot', None), (9640, 'trada', 'xemay3'), (11180, 'lociot', None), (14220, 'giay', 'xemay3'), (17900, 'sap0', 'xemay5'), (19780, 'giay', 'xemay3'))      # small stops on the hill side
LAYBY = ((5860, 20), (6860, 20), (10850, 20), (15480, 20), (18950, 20), (20620, 20))
NORTH, SOUTH = GATE - 14, GATE + 34      # the two gates, by metre


def apply(S, api):
    R = random.Random(41); items = []; END = way.END; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(lat, 2), **o})
    G = __import__('haivan.land', fromlist=['Land']).Land()

    def folk(m, sd, lat, n, spread=7., face=None, deep=1.4):
        for _ in range(n): it(R.choice(CAST), m + R.uniform(-spread, spread), sd, lat + R.uniform(-deep / 2, deep / 2), rot=R.randrange(-80, 80) if face is None else face + R.randrange(-25, 25))

    def water(a, m, lat, yaw=0., up=0., **o): x, z = way.plan(m, lat); items.append({'asset': a, 'll': list(way.latlon(x, z)), 'yaw': round((yaw - way.head(m)) % 360, 1), 'y': round(up, 2), 'foot': False, **o})      # (yaw 0: the way the road runs)

    def line(a, m0, m1, lat, step, up=0., turn=0, **o):
        """pieces end to end along the road, each on the chord between its own two ends"""
        m, q = m0, step
        while m < m1 - .5:
            for _ in range(5): (x0, z0), (x1, z1) = way.plan(m, lat), way.plan(m + q, lat); q = max(1.5, min(3 * step, q * step / max(.4, math.hypot(x1 - x0, z1 - z0))))      # (each as long as the piece itself, in bends too)
            (xa, za), (xb, zb) = way.plan(m, lat), way.plan(m + q, lat); ya, yb = way.ele(m), way.ele(min(END, m + q)); items.append({'asset': a, 'll': list(way.latlon((xa + xb) / 2, (za + zb) / 2)), 'yaw': round((math.degrees(math.atan2(-(zb - za), xb - xa)) + turn) % 360, 1), 'y': round((ya + yb) / 2 + up, 2), 'lean': round((yb - ya) / step * (-1 if turn else 1), 4), 'foot': False, **o}); m += q

    for k, (a, m, sd, lat, rot) in enumerate(layout.HOUSES): it(a, m, sd, lat + (.7 * ((k * 37 % 10) / 10 - .4) if lat < 30 else 0), foot=False, **({'rot': rot} if rot else {}), scale=(.96, 1.0, 1.05, .98, 1.03)[k * 3 % 5])
    # ---- the villages' footways
    for a, b, sides, lats in ((2, 640, (-1,), (5.6, 9.1)), (2, 244, (1,), (5.6, 9.1)), (23010, 24150, (-1, 1), (5.6,)), (24440, END - 2, (1,), (5.6, 9.1)), (24560, END - 2, (-1,), (5.6, 9.1))):
        for sd in sides:
            for j, l in enumerate(lats): line(f'le{(j + (sd > 0)) % 3}', a, b, sd * l, 4.0, .06 + .03 * j, 180 if sd > 0 else 0)
    # ---- Lăng Cô's street and its shore
    for m, sd, a in ((262, -1, 'sap0'), (306, -1, 'quanpho'), (420, -1, 'sap3'), (458, -1, 'caphe'), (520, -1, 'sap1'), (565, -1, 'trada'), (620, -1, 'sap6')): it(a, m, sd, 7.4)
    for m in (330, 640, 905, 1190): it('giay', m, 1, 11.5); it('thung1', m + 16, 1, 17); folk(m + 6, 1, 8.2, 2, 5)
    for m in (268, 398, 520, 735, 830, 1010, 1120, 1290): it('luoi', m, 1, 15.5, rot=R.randrange(-14, 14))
    for m, l, a, y in ((290, 46, 'ghe0', 20), (352, 58, 'ghe2', 200), (452, 44, 'ghe1', 172), (560, 62, 'ghe3', 30), (600, 45, 'ghe0', 188), (705, 66, 'ghe1', 12), (800, 48, 'ghe2', 165), (960, 58, 'ghe0', 8), (1090, 46, 'ghe3', 195), (1240, 60, 'ghe1', 20), (1330, 47, 'ghe2', 175), (1450, 58, 'ghe0', 30)): water(a, m, l, y, .0)
    for k, (m, l) in enumerate(((250, 88), (318, 96), (420, 84), (497, 104), (640, 92), (760, 100), (880, 84), (1000, 98), (1150, 88), (1210, 112), (1370, 92), (1480, 84), (1560, 118))): water(f'nhasan{k % 3}', m, l, R.randrange(60, 120) + (180 if k % 4 == 1 else 0), 0., scale=1.12)
    for k in range(26): water('thung0', R.uniform(180, 1560), R.uniform(38, 82), R.randrange(360), 0.)
    for a, b in ((680, 812), (860, 1032), (1084, 1330)): line('rao', a, b, -8.3, 4.0, 0.)
    [folk(m, -1, 7.8, 2, 12) for m in range(230, 640, 62)]; it('xemay5', 236, -1, 7.2); it('xemay3', 486, -1, 7.2); it('ga', 770, -1, 9.5); it('ga', 1180, -1, 9.5); it('hoagiay', 640.5, -1, 14, face='along', rot=180, foot=False)
    # (where the row of houses leaves a gap: a garden wall, a tree in a yard behind it)
    for a, b, sd, lat in ((210, 640, -1, 10.2), (23010, 24150, 1, 9.6), (23010, 24110, -1, 9.6)):
        at_ = [a] + [v_ for h in sorted((q for q in layout.HOUSES if q[2] == sd and q[3] == lat and a <= q[1] <= b), key=lambda q: q[1]) for v_ in (h[1] - layout.W[h[0]] / 2, h[1] + layout.W[h[0]] / 2)] + [b]
        for p, q in zip(at_[::2], at_[1::2]):
            if q - p > 6: n = max(1, round((q - p) / 4)); [it('rao', p + (q - p) * (k + .5) / n, sd, lat + .3, foot=False, scale=round((q - p) / n / 4, 3)) for k in range(n)]; it('xemay3', (p + q) / 2, sd, lat - 1.6); it('hoagiay', p + .3, sd, lat + 4, face='along', rot=180, foot=False)
    # ---- the bridge over the lagoon's mouth; boats on both sides of it
    line('cau', *BRIDGE, 0., 8.0, -.02)
    for m in range(BRIDGE[0] + 14, BRIDGE[1], 40): it('denc', m, 1, 5.0, foot=False, y=round(way.ele(m), 2)); it('denc', m + 20, -1, 5.0, foot=False, y=round(way.ele(m + 20), 2))
    for m, l, a, y in ((1640, 34, 'ghe1', 60), (1720, 52, 'ghe0', 240), (1790, 30, 'ghe3', 80), (1880, 70, 'ghe2', 110), (1960, 40, 'ghe1', 30), (1680, -40, 'ghe2', 250), (1760, -62, 'ghe0', 70), (1850, -36, 'ghe1', 95), (1930, -58, 'ghe3', 260), (2020, -34, 'ghe0', 80)): water(a, m, l, y)
    for k, (m, l) in enumerate(((1660, 78), (1730, 104), (1820, 92), (1900, 120), (1990, 86), (1700, -98), (1800, -120), (1900, -96), (1980, -110))): water(f'nhasan{(k + 1) % 3}', m, l, 70 + 24 * k, 0., scale=1.12)
    for k in range(20): m = R.uniform(1600, 2080); water('thung0', m, R.choice((-1, 1)) * R.uniform(16, 60), R.randrange(360))
    # ---- between hill and water
    for m, l, a, y in ((2230, -38, 'ghe3', 20), (2330, -52, 'ghe0', 190), (2470, -36, 'ghe2', 10), (2620, -48, 'ghe1', 170), (2790, -40, 'ghe0', 25), (2930, -56, 'ghe2', 200), (3080, -48, 'ghe3', 40)): water(a, m, l, y)
    for k, (m, l) in enumerate(((2280, -76), (2400, -92), (2560, -78), (2720, -96), (2880, -84), (3030, -98))): water(f'nhasan{k % 3}', m, l, 200 + 35 * k, 0., scale=1.12)
    for m in (2260, 2540, 2860): it('luoi', m, -1, 11, rot=R.randrange(-12, 12))
    for k in range(14): water('thung0', R.uniform(2200, 3100), -R.uniform(30, 66), R.randrange(360))
    it('giay', 2690, -1, 9); folk(2712, 1, 9, 3, 8)
    # ---- posts on the valley's edge where the bank falls; walls one can sit on at the views
    v = lambda m: -1 if G.over(m, -26) < G.over(m, 26) else 1
    VIEW = ((3390, 3520), (3960, 4030), (5180, 5250), (6000, 6180), (9030, 9190), (11540, 11700), (13150, 13420), (15560, 15680), (17020, 17100), (17380, 17470), (18170, 18250), (19560, 19660))
    for a, b in VIEW: sd = v((a + b) / 2); line('tuongvoi', a, b, sd * 5.7, 4.0, -.05, 180 if sd > 0 else 0)
    for m in range(3300, 22020, 5):
        if NORTH - 70 < m < SOUTH + 60 or any(a - 3 < m < b + 3 for a, b in VIEW): continue
        for sd in (-1, 1):
            if G.over(m, sd * 14) < -2.4 and not 14740 < m < 14860 and not 16370 < m < 16414 and not (sd > 0 and SOUTH + 50 < m < SOUTH + 200) and not (sd < 0 and 22330 < m < 22520): it('coc', m, sd, 5.0, foot=False)
    for m, sd, l, a in ((3465, -1, 9, 'caphe'), (6090, -1, 9, 'trada'), (13290, 1, 8.6, 'trada'), (15600, -1, 8.6, 'caphe')): folk(m, sd, 7.2, 3, 9)
    # ---- the fort: in through the north gate, over the court, out of the south gate
    e = way.ele(GATE); at = lambda a, m, lat, **o: it(a, m, 1 if lat >= 0 else -1, abs(lat), face='along', rot=180, foot=False, y=round(way.ele(m) - .06, 2), **o)
    at('quan_bac', NORTH, 0); at('quan_nam', SOUTH, 0)
    for s in (-1, 1):
        for j in range(4): at('thanh' if j < 2 else 'thanh2', NORTH, s * (13.6 + 3.7 + 7.8 * j)); at('thanh' if j < 1 else 'thanh2', SOUTH, s * (12.2 + 3.7 + 7.8 * j))
        for j in range(5): it('thanh2', NORTH + 8 + 8 * j, s, 30.5, foot=False, y=round(e - .06, 2))
    for m, l, r in ((GATE + 4, 21, 0), (GATE - 96, 27, 30), (GATE + 92, -25, 0)): it('lociot', m, 1 if l > 0 else -1, abs(l), rot=r)
    for m, sd, l, a in ((GATE - 2, -1, 15.5, 'quanpho'), (GATE + 10, -1, 15.5, 'sap0'), (GATE + 18, -1, 15.5, 'caphe'), (GATE + 6, 1, 13.5, 'trada'), (GATE + 16, 1, 15, 'sap3')): it(a, m, sd, l, y=round(e, 2))
    [folk(GATE + 8, sd, 11.5, 7, 13, deep=5) for sd in (-1, 1)]
    for sd in (-1, 1):
        for j in range(7): line(f'le{j % 3}', NORTH + 4.2, SOUTH - 3.6, sd * (5.6 + 3.32 * j), 3.72, .05 + .004 * j, 180 if sd > 0 else 0, lean=0)
    # beyond it: a wall to sit on over the drop, silver grass, people who have come up from the other side
    line('tuongvoi', SOUTH + 60, SOUTH + 190, 7.2, 4.0, -.05, 180); folk(SOUTH + 84, 1, 6.2, 5, 14); it('giay', SOUTH + 36, 1, 10.5); it('xemay5', SOUTH + 24, 1, 8.4); it('xemay3', SOUTH + 48, -1, 8.4)
    for k in range(46): it('lau', SOUTH + 8 + k * 2.6 + R.uniform(-1, 1), R.choice((-1, -1, 1)), R.uniform(9, 19), rot=R.randrange(360), scale=round(R.uniform(.55, .95), 2))
    for m, sd, l, k in ((SOUTH + 30, -1, 17, 1), (SOUTH + 64, -1, 16, 0), (SOUTH + 14, 1, 20, 1), (SOUTH + 110, -1, 15, 2)): it(f'da{k}', m, sd, l, rot=40 * k, up=-.5)
    # ---- on the mountain: boulders in the grass, silver grass in flower, monkeys on a wall, the coffee stop on its ledge
    stone = lambda a, b, every, near, far, kinds: [it(f'da{R.choice(kinds)}', m + R.uniform(-every * .3, every * .3), sd, R.uniform(near, far), rot=R.randrange(360), scale=round(R.uniform(.75, 1.2), 2), up=-.95) for m in np.arange(a, b, every) for sd in (-1, 1) if R.random() < .62 and abs(G.over(m, sd * 16) - G.over(m, sd * 10)) < 3.4 and not AVENUE[0] - 10 < m < AVENUE[1] + 10 and not (sd == v(m) and any(p - 40 < m < q + 20 for p, q in VIEW))]
    stone(4300, 6900, 120, 9.5, 13, (0, 2)); stone(7100, 12000, 105, 9.5, 13, (0, 2, 2)); stone(13480, 15250, 46, 10.5, 17, (0, 1, 1, 2)); stone(15900, 16700, 60, 9.5, 14, (0, 2)); stone(17700, 21300, 130, 10, 14, (0, 2))
    for m, sd, l, k, s in ((8480, 1, 17, 3, 1.), (10140, 1, 16, 3, .9), (14040, 1, 17, 3, 1.), (14380, -1, 16, 1, 1.2), (14700, 1, 17, 3, 1.1), (15060, 1, 18, 3, 1.25)): it(f'da{k}', m, sd, l, scale=s)
    for a, b, every in ((13060, 15400, 7), (17480, 18400, 16), (3420, 4100, 22)):
        for m in np.arange(a, b, every):
            for sd in (-1, 1):
                if R.random() < .72: it('lau', m + R.uniform(-3, 3), sd, R.uniform(7.2, 11.5), rot=R.randrange(360), scale=round(R.uniform(.5, .82), 2))
    line('tuongvoi', 14760, 14832, -5.7, 4.0, -.05); it('khi', 14800, -1, 5.65, foot=False, scale=1.35, y=round(way.ele(14800) + .84, 2))
    m0 = 17040; sd = v(m0); [it('dai', m0 + d, sd, 7.0, face='away', foot=False, y=round(way.ele(m0 + d) - .05, 2)) for d in (-5, 5)]; it('giay', m0 + 30, sd, 8.2); it('sap2', m0 + 44, sd, 7.6); it('caphe', m0 - 22, sd, 7.6); it('hotoc', m0 + 62, -sd, 7.6, scale=1.2); it('xemay5', m0 + 12, -sd, 7.2); it('xemay3', m0 - 16, -sd, 7.2); folk(m0, sd, 8.5, 6, 12); folk(m0 + 40, sd, 7.6, 3, 8)
    # ---- lay-bys let into the bank: tank lorries that have stopped to cool their brakes (only they and motorbikes still take the old road), a fruit stall, someone with tea
    S['niches'] = [{'atM': m, 'side': 'right', 'halfM': h, 'deepM': 15} for m, h in LAYBY] + [{'atM': m, 'side': 'right', 'halfM': 11, 'deepM': 15} for m in (8330, 10430)] + [{'atM': m, 'side': 'right', 'halfM': 9, 'deepM': 14} for m, *_ in STOP]
    for m, a, b in STOP: y = round(way.ele(m) - .02, 2); it(a, m, 1, 10.6 if a == 'lociot' else 8.6, y=y, **({'foot': False} if a == 'lociot' else {})); b and (it(b, m - 7, 1, 7.6, y=y), [it(R.choice(CAST), m + 5 + 1.6 * q, 1, 7.2, rot=R.randrange(-70, 70), y=y) for q in range(2)])
    for k, (m, h) in enumerate(LAYBY):
        y = lambda q: round(way.ele(q) - .02, 2); it(f'xebon{k // 2}', m - 5, 1, 9.6, face='along', rot=180, foot=False, y=y(m - 5)) if k % 2 == 0 else [it(a_, m + d_, 1, l_, y=y(m + d_)) for a_, d_, l_ in (('giay', -9, 8.8), ('xemay5', 2, 7.8))]; it(('sap0', 'trada', 'sap2')[k % 3], m + 12, 1, 9.0, y=y(m + 12)); [it(R.choice(CAST), m + 7 + 2.1 * q, 1, 7.4 + .5 * (q % 2), rot=R.randrange(-60, 60), y=y(m + 7)) for q in range(3)]
    # ---- Nam Ô
    for k, (m, sd) in enumerate(((23060, 1), (23110, -1), (23190, 1), (23300, -1), (23360, 1), (23450, -1), (23560, 1), (23610, -1), (23720, 1), (23840, -1), (23880, 1), (23990, -1), (24080, 1))): it(('sap0', 'quanpho', 'sap3', 'trada', 'sap1', 'caphe', 'sap6')[k % 7], m, sd, 7.5); it('xemay5' if k % 2 else 'xemay3', m + 14, sd, 7.0); folk(m + 6, sd, 6.6, 4, 14); folk(m + 20, -sd, 6.6, 3, 12)
    for m in range(23040, 24150, 44): it(f'denlong{(m // 44) % 3}', m, 1, 0, face='along', up=6.4, foot=False)
    it('ga', 22290, 1, 9); it('trau1', 22310, 1, 15); it('trau1', 22130, -1, 16, rot=70); it('trau1', 22524, -1, 14, rot=200)
    # the wall between the road and itself, km 22.3–22.5
    from .ground import upper; from .street_kit import KE
    for m in range(22340, 22512, 4): u, d_ = upper(m + 2); h = max(1.6, (u - way.ele(m + 2) + .5) * min(1, (22530 - m) / 60)); line(f'ke{min(KE, key=lambda k: (k < h - .3, abs(k - h)))}', m, m + 3.9, -6.5, 4.02, -.05, 180)
    for a, b, sd in ((21970, 22270, 1), (22340, 22590, 1), (22690, 22950, 1), (22180, 22330, -1), (22580, 22950, -1)): line('rao', a, b, sd * 8.4, 4.0, 0., 180 if sd > 0 else 0)
    for m, l, r in ((24200, 24, 30), (24236, 34, 200), (24290, 22, 80), (24330, 40, 150)): it('trau1', m, -1, l, rot=r)
    line('rao', 24160, 24440, -9.4, 4.0, 0.); it('luoi', 24400, -1, 16); it('ghe2', 24480, -1, 34, rot=60, foot=False, up=.45)
    for k, m in enumerate(range(24462, 25010, 26)): folk(m, 1, 8.2, 3, 9); k % 3 == 0 and it(('sap0', 'trada', 'sap3', 'caphe', 'quanpho', 'sap6', 'sap1')[k // 3 % 7], m + 8, 1, 9.2); k % 3 == 1 and it('xemay5' if k % 2 else 'xemay3', m + 9, 1, 8.8); k % 2 and folk(m + 13, -1, 7.6, 2, 8)
    # the beach: boats drawn up, baskets, nets, shades; the find: a basket boat being tarred
    for k, m in enumerate(range(24800, 25220, 38)): it(f'ghe{k % 4}', m, -1, 30 + 5 * (k % 3), rot=(20, -25, 40, 5)[k % 4], foot=False, up=.45); it('thung1', m + 20, -1, 20 + 4 * (k % 2), rot=40 * k)
    for m in (24600, 24704, 24790, 24980, 25070): it('luoi', m, -1, 15, rot=R.randrange(-12, 12))
    for m in (24668, 24850, 25020, 25140): it('giay', m, -1, 13.5, rot=180); folk(m, -1, 11.5, 2, 6)
    it('thung2', 24926, -1, 10.4, rot=165, scale=1.6)
    for k in range(16): m = R.uniform(24700, END); water('thung0', m, -R.uniform(72, 130), R.randrange(360))
    for k, (m, l) in enumerate(((24720, -120), (24840, -150), (24930, -106), (25040, -170), (25110, -120), (25200, -150), (25230, -108))): water(f'ghe{k % 4}', m, l, 40 * k)
    j = way.idx(END - 2)
    def past(a, ahead, right, turn=0, up=0., **o): x, z = way.plan(END - 2, right); x += way.FX[j] * ahead; z += way.FZ[j] * ahead; items.append({'asset': a, 'll': list(way.latlon(x, z)), 'yaw': round((-way.head(END - 2) + turn) % 360, 1), **({'y': round(up, 2), 'foot': False} if up is not None else {}), **o})
    for k in range(9): past(f'ghe{k % 4}', 90 + 52 * k, -(62 + 34 * (k * 5 % 4)) + .05 * k * k * 8, 50 * k)
    for k, (a, r) in enumerate(((14, 13), (30, 13), (47, 13.5), (66, 14), (84, 16), (104, 19), (22, 34), (44, 36), (68, 38))): past(f'nha{k % 6}', a, r, 90, way.ele(END) - .1)
    for k, (a, r) in enumerate(((30, -22), (52, -26), (76, -18), (60, 6), (90, 2))): past(('ghe1', 'ghe3', 'thung1', 'giay', 'luoi')[k], a, r, (30, -30, 0, 200, 90)[k], None)
    # ---- the railway by the sea
    train(S, G, items)
    items[:] = [q for q in items if 'atM' not in q or q['lat'] < 8 or q['asset'][:3] in ('qua', 'tha', 'nha', 'ong') or float(way.near(*[np.array([v]) for v in way.plan(q['atM'], q['lat'] * (1 if q['side'] == 'right' else -1))])[0][0]) > (min(11.5, q['lat'] - .8) if q['asset'][:2] == 'da' else 6.8)]      # (nothing on another leg of the road)
    items.sort(key=lambda q: q['asset'][:2] != 'le')
    foot = [(2, 640, -1, 9.0, 11.4), (2, 244, 1, 9.0, 11.4), (23010, 24150, -1, 5.6, 7.9), (23010, 24150, 1, 5.6, 7.9), (24440, 25240, 1, 9.0, 11.2), (24560, 25240, -1, 9.0, 11.2)]
    for q in items:      # (who and what stands on the footway stands on top of it)
        m, lat = q.get('atM'), q.get('lat', 0)
        if m is not None and 'y' not in q and 'up' not in q and q['asset'][:3] not in ('nha', 'ong', 'coc') and any(a < m < b and 3.6 < lat < hi and (1 if q['side'] == 'right' else -1) == s for a, b, s, lo, hi in foot): q['y'] = round(way.ele(m) + .12, 2)
    bare = [[round(m), sd * (lat + 1), 6.5] for a, m, sd, lat, _ in layout.HOUSES if lat < 30] + [[m, 15, 7] for m in range(250, 1400, 9)] + [[m, sd * 9, 9] for m in range(NORTH - 40, SOUTH + 40, 8) for sd in (-1, 1)] + [[m, sd * 22, 9] for m in range(NORTH, SOUTH + 8, 8) for sd in (-1, 1)] + [[m, -15, 9] for m in range(24560, 25240, 9)] + [[m, -30, 11] for m in range(24560, 25240, 12)] + [[17040 + d, sd * 9, 7] for d in range(-28, 56, 7)]
    S['roadKit'] = {'kit': 'models/haivan/street.json', 'items': items, 'lie': {}, 'bare': bare, 'shadow': {'none': ['ray', 'thung0', 'lau', 'le0', 'le1', 'le2']}}
    S['streams'] = [{'name': 'Suối Lương', 'path': [list(way.at(16392, l)) for l in (60, 48, 34, 20, 8, -8, -22, -40, -60)], 'widthM': 5, 'minRoadM': 0, 'belowRoadM': 3.2, 'bedM': .6, 'color': '#3f5a50', 'riffle': .6, 'mirror': '#2f4a2c', 'bank': False, 'foam': .5, 'roadKeepM': 7}]
    S['bridges'] = [{'fromM': 16380, 'toM': 16404, 'name': 'Suối Lương', 'style': 'haunch'}, {'fromM': BRIDGE[0], 'toM': BRIDGE[1], 'name': 'Cầu Lăng Cô', 'style': 'placed', 'halfM': 5.2}]
    # ---- what the shared Vietnamese dressing had put here
    S['place'] = [q for q in S['place'] if q['asset'] == 'vk_moc']; S['homes'].update(villages=[], fields=[]); S['mountainRoad']['guardwalls'] = []; S['poles'] = {**S['poles'], 'gaps': [[0, 21900], [24300, END]]}
    S['places'] = {**S['places'], 'buildingsM': 60, 'powerM': 0}; S['shoreCellM'] = 5; S['coastRocks'] = False; S['roadStub'] = {'lengthM': 4}; S['keepClear'] = True


def train(S, G, items):
    """the line from Huế to Đà Nẵng runs below the road along the sea: a bank and arches on one height, and a train that keeps the rider company twice"""
    from .street_kit import RAIL_Y
    lst = []; from scipy.ndimage import gaussian_filter1d
    for along, a, b, seek, ride, cars in (('x', -500, 2500, (-4700, 600), ((5700, 12), (5990, 22), (6100, 28), (6250, 36), (6900, 64)), 7), ('z', 700, 4350, (5200, 1500), ((17000, 78), (18150, 119), (18260, 126), (19000, 160), (19600, 192), (20100, 206)), 7)):
        u = np.arange(a, b, 24.); w = []
        for q in u:
            t = np.linspace(*seek, 500); h = G.h(np.full_like(t, q), t) if along == 'x' else G.h(t, np.full_like(t, q)); i = int(np.argmax(h > RAIL_Y - 7)); w.append(t[i])
        w = gaussian_filter1d(np.array(w), 9, mode='nearest'); X, Z = (u, w) if along == 'x' else (w, u); s = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Z)))]; t = np.arange(0, s[-1] - 24, 24.); xa, za, xb, zb = np.interp(t, s, X), np.interp(t, s, Z), np.interp(t + 24, s, X), np.interp(t + 24, s, Z)
        for k in range(len(t)): items.append({'asset': 'ray', 'll': list(way.latlon((xa[k] + xb[k]) / 2, (za[k] + zb[k]) / 2)), 'yaw': round(math.degrees(math.atan2(-(zb[k] - za[k]), xb[k] - xa[k])) % 360, 1), 'y': RAIL_Y, 'foot': False})
        # (its place by the ride's metre: [metre, how far along its line, in 24 m lengths], so that it passes where the road can see it)
        ms = np.linspace(ride[0][0], ride[-1][0], 18); at_ = np.interp(ms, *zip(*ride)) * 24.
        for c in range(cars): lst.append({'asset': f'hv_tau{0 if c == 0 else 1}', 'path': [[round(float(m)), *way.latlon(float(np.interp(q - c * 29.4, s, X)), float(np.interp(q - c * 29.4, s, Z)))] for m, q in zip(ms, at_)], 'scale': 1.5, 'rollDeg': 0})
    # fishing boats out on both bays, further on their way at every bend
    B = lambda k, a, b, p, q, s=2.2: lst.append({'asset': f'hv_ghe{k}', 'path': [[a, *way.latlon(*p)], [b, *way.latlon(*q)]], 'scale': s, 'wakeM': 60, 'wakeWideM': 16, 'phase': k * .23})
    for k, (p, q) in enumerate((((-900, -5400), (900, -5600)), ((-200, -6000), (1800, -5200)), ((800, -4900), (2600, -4700)), ((-1500, -7000), (1200, -7000)), ((1600, -6200), (3600, -5200)))): B(k % 4, 3000, 12200, p, q, 2.4)
    for k, (p, q) in enumerate((((5200, 2300), (3900, 4600)), ((5900, 3400), (4200, 5400)), ((4600, 4200), (3000, 5900)), ((6600, 4600), (4400, 6600)), ((5200, 5600), (3000, 6500)), ((4400, 3000), (4100, 5000)))): B(k % 4, 12800, 25240, p, q, 2.4)
    S['kits'] = [k for k in S['kits'] if 'italia' not in k] + ['models/haivan/sea.json']; S['rideBoats'] = {'list': lst, 'y': 0}
