"""What stands beside the road and in the water, as one street kit (scene "roadKit", models: kit.py), and what moves by itself (scene "street" movers: rowers, a flock of ducks). Metres and sides of the plan (plan.py); y: a height of its own over the sea."""
import math, os, random
import numpy as np
from PIL import Image
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.prepared import prep
from . import layout, plan, towers, way as W
WET = plan.unary_union([g for _, g in plan.water()]); IN = prep(WET.buffer(-1.5)); Y = plan.WATER


def apply(S, api):
    R = random.Random(23); I = []; m = W.m
    def it(a, p, sd, lat, **o): I.append({'asset': a, 'atM': round(m(p), 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(lat, 2), **o})
    def pl(a, px, py, yaw, **o): I.append({'asset': a, 'll': list(W.place(px, py)), 'yaw': round(yaw % 360, 1), **o})      # yaw: degrees, 0 its front to the north, counted anticlockwise from above
    wet = lambda p, r: IN.contains(Point(*plan.at(p, r))); free = lambda p, r, d=4.: towers.near(*plan.at(p, r))[0] > abs(r) * .8 and all(math.hypot(plan.at(p, r)[0] - t['x'], plan.at(p, r)[1] - t['y']) > t['w'] * .62 + d for t in towers.LIST)
    CAST = [f'nguoi{k}' for k in range(8)]
    def folk(p, sd, lat, n, spread=6., face=None):
        for _ in range(n): it(R.choice(CAST), p + R.uniform(-spread, spread), sd, lat + R.uniform(-.7, .7), rot=R.randrange(-75, 75) if face is None else face + R.randrange(-25, 25))
    # ---- houses
    for k, (a, p, sd, lat, rot) in enumerate(layout.HOUSES): it(a, p, sd, lat, foot=False, **({'rot': rot} if rot else {}), **({'scale': (.96, 1.0, 1.05, .98, 1.03)[k * 3 % 5]} if a[:3] == 'pho' else {}))
    for k, (a, p, sd, lat, _) in enumerate(layout.HOUSES):      # a farm's hedge, bananas, straw, hens, someone at home
        if a[:3] != 'nha': continue
        w = layout.W[a] / 2; [it('hang', p + s * (w * .5 + 2.6), sd, 7.4, foot=False) for s in (-1, 1)]; it(f'chuoi{k % 2}', p - w - 2.4, sd, lat + 3, rot=70 * k); it(f'chuoi{(k + 1) % 2}', p + w + 2.6, sd, lat + 5, rot=50 * k); k % 2 and it('rom', p + w + 4.5, sd, lat - 1.5); k % 3 == 0 and it('ga', p - 1.5, sd, lat - 3.2); folk(p, sd, 7.0 if k % 2 else lat - 2.6, 1 + k % 3, 4)
    # ---- Tam Cốc: brick underfoot, the quay, boats, lanterns over the street
    pave = lambda a, b, sd, kinds, lat=6.32: [it(f'lat{kinds[j % len(kinds)]}', a + 4 * j + 2, sd, lat, foot=False, y=round(W.ele(m(a + 4 * j + 2)) + .07, 2)) for j in range(int((b - a) / 4))]
    pave(0, 460, 1, (0, 1)); pave(0, 460, -1, (0, 1)); pave(plan.END - 64, plan.END, 1, (0, 1)); pave(plan.END - 64, plan.END, -1, (0, 1))
    for a, b in ((-62, 194), (232, 458)):
        for j in range(int((b - a) / 6)): p = (a + 6 * j + 3) % plan.END; it('ke1' if j % 6 == 3 else 'ke0', p, -1, 9.0, face='away', y=round(W.ele(m(p)) + .02, 2), foot=False)
    it('ben', 213, -1, 11.5, foot=False, y=round(W.ele(m(213)) - .30, 2)); [it('lat0', 197 + 4 * j, -1, 11.4, y=round(W.ele(m(213)) + .05, 2), foot=False) for j in range(8) if not 6 < abs(197 + 4 * j - 213) < 0]
    for p in range(34, 450, 38): it('daylong', p, 1, 0, face='along', up=0, y=round(W.ele(m(p)), 2), foot=False)
    for p in range(18, 452, 24): it('denkhom', p, -1, 5.3, rot=0)
    for j in range(46):      # boats at the steps, nose to the quay; more further out
        p, r = 4 + 9.6 * (j % 23) + R.uniform(-1.5, 1.5), -(12.9 if j < 23 else 21.5) - R.uniform(0, 1.6); q = p if p < 190 else p + 48
        if wet(q, r): it(f'do{(0, 0, 0, 1, 0, 2, 0)[j % 7]}', q, -1, -r, face='road', rot=R.uniform(-14, 14) + (0 if j < 23 else 60), y=Y, foot=False)
    for j, p in enumerate((60, 118, 172, 262, 350, 408)): it(('quan', 'ganh', 'xedap', 'ganh', 'quan', 'xedap')[j], p, 1 if j % 2 else -1, 6.9, foot=False)
    [folk(p, sd, 6.8, 3, 9) for p in range(214, 452, 34) for sd in (-1, 1)]; it('cong', 474, 1, 0, face='along', y=round(W.ele(m(474)), 2) - .1, foot=False); it('da', 498, 1, 16.5); it('quan', 494, -1, 8.4); folk(500, 1, 8.5, 5, 7); it('co_xi', 462, 1, 7.6); it('co_xi', 462, -1, 7.6)
    # ---- the two stone bridges, the long one over the lake
    up = lambda p: round(plan.head(p), 1)
    x, y = plan.at(plan.SWAP); pl('cau_da', x, y, -up(plan.SWAP), y=Y, foot=False); x, y = plan.at(plan.OUTLET); pl('cau_ben', x, y, -up(plan.OUTLET), y=Y, foot=False)
    a, b = plan.BRIDGE; n = round((b - a + 8) / 8)
    for j in range(n):
        p = a - 4 + (b - a + 8) * (j + .5) / n; x, y = plan.at(p); pl('cau_dai', x, y, -up(p), y=round(W.ele(m(p)) + .02, 2), foot=False)
        if j % 4 == 2: [it('denkhom', p, s, 4.85, y=round(W.ele(m(p)) + 1.2, 2), scale=.8, foot=False) for s in (-1, 1)]
    # ---- the river between the towers: lift nets, farmers in their fields, buffaloes, egrets
    for p, sd in ((640, -1), (1330, -1), (1880, -1), (2700, 1), (3130, 1)): it('vo', p, sd, 11.6, face='away', y=Y, foot=False)
    for a_, p, sd, lat, o in (('cay', 820, 1, 17, {}), ('trau_co', 905, 1, 14, {'rot': 30}), ('gat', 1180, 1, 15, {}), ('co3', 1262, 1, 13, {}), ('cayruong', 1385, 1, 18, {'rot': 14}), ('quan', 1585, 1, 8.6, {}), ('da', 1612, 1, 17, {}), ('ganh', 1560, 1, 5.7, {'rot': 90}), ('trau1', 1830, 1, 13, {'rot': 70}), ('trau2', 1842, 1, 17, {'rot': 200}), ('cay', 2030, 1, 15, {'rot': 180}), ('xedap', 2085, 1, 5.8, {'rot': 90}),
                             ('co3', 2420, -1, 12, {}), ('cayruong', 2500, -1, 17, {}), ('trau_co', 2660, -1, 13, {'rot': -30}), ('gat', 2790, -1, 14, {}), ('luabo', 2806, -1, 9, {}), ('rom', 2822, -1, 11, {}), ('co', 2960, -1, 9, {}), ('cay', 3040, -1, 15, {}), ('ganh', 3200, -1, 5.7, {'rot': -90})): it(a_, p, sd, lat, **o)
    # ---- the causeway: shoots in the flooded fields, low banks between them, open water left to mirror the towers
    ma = lambda p, r, k: wet(p, r) and free(p, r) and it(f'ma{k % 3}', p, -1 if r < 0 else 1, abs(r), y=Y, foot=False, rot=90 * 0)
    F = [(3430, 1, 12, 4, 3), (3590, -1, 12, 5, 2), (3800, 1, 13, 4, 4), (3990, -1, 12, 6, 3), (4260, 1, 40, 5, 3), (4400, -1, 12, 4, 2), (4600, 1, 12, 5, 3), (4830, -1, 46, 5, 3), (4880, 1, 12, 3, 2), (5060, -1, 12, 5, 4), (5250, 1, 13, 5, 3), (5460, -1, 12, 4, 3), (5640, 1, 12, 5, 4), (5800, -1, 14, 4, 2), (5930, 1, 12, 5, 3)]
    for p0, sd, lat, nx, nz in F:
        [ma(p0 + 12.2 * (i - (nx - 1) / 2), sd * (lat + 3.5 + 7.2 * j), i + 2 * j) for i in range(nx) for j in range(nz)]; w, d = nx * 12.2, nz * 7.2
        for z in (lat - 1.2, lat + d + 1.0): [wet(p0 + 12 * (i - (nx - 1) / 2), sd * z) and it('bo', p0 + 12.05 * (i - (nx - 1) / 2), sd, z, y=Y, foot=False) for i in range(nx)]
        for e in (-1, 1): [wet(p0 + e * (w / 2 + .8), sd * (lat + 5 + 12 * j)) and it('bo', p0 + e * (w / 2 + .8), sd, lat + 5 + 12 * j, y=Y, foot=False, face='along') for j in range(max(1, round(d / 12)))]
    for a_, p, sd, lat, o in (('cay', 3600, -1, 15, {}), ('cayruong', 3560, 1, 21, {}), ('cay', 3806, 1, 19, {'rot': 180}), ('trau_tam', 3900, -1, 15, {}), ('co3', 4080, 1, 13, {}), ('cay', 4004, -1, 22, {}), ('trau_tam', 4180, 1, 18, {'rot': 40}), ('cay', 4604, 1, 16, {}), ('cayruong', 4720, -1, 20, {'rot': 180}), ('vo', 4790, -1, 10.8, {'face': 'away'}), ('co3', 4960, -1, 12, {}), ('cay', 5070, -1, 18, {}), ('trau_tam', 5180, 1, 15, {}), ('cay', 5262, 1, 20, {'rot': 180}), ('vo', 5380, 1, 10.8, {'face': 'away'}), ('cay', 5650, 1, 16, {}), ('co3', 5720, -1, 13, {}), ('cayruong', 5890, -1, 22, {})): it(a_, p, sd, lat, **{'y': Y - (.28 if a_ == 'cay' else 0 if a_ in ('vo', 'trau_tam') else .12), 'foot': False, **o})
    # ---- the cave's two mouths: boats that wait, lamps that lead in
    [it('denkhom', plan.CAVE[0] - 8 - 15 * j, sd, 5.2) for j in range(5) for sd in (-1, 1)]; [it(f'do{k}', plan.CAVE[0] - q, -1, r, y=Y, face='along', rot=o, foot=False) for q, r, k, o in ((14, 12, 1, 0), (26, 17, 0, 20), (40, 12.5, 2, 8), (58, 19, 0, -30), (70, 13, 0, 0))]; [it('denkhom', plan.CAVE[1] + 8 + 15 * j, sd, 5.2) for j in range(3) for sd in (-1, 1)]; folk(plan.CAVE[0] - 60, 1, 7, 4, 8)
    # ---- Tràng An: the temple straight ahead, pavilions, the landing under old trees
    x, y = plan.TEMPLE; pl('den_ho', x, y, 180 - plan.head(7100) + 14, y=Y, scale=1.9, foot=False)
    for p, r, k in ((8240, -58, 1.15), (9330, 66, 1.1), (8010, 96, 1.)): x, y = plan.at(p, r); pl('thuydinh', x, y, -plan.head(p) + (90 if r < 0 else -90), y=Y, scale=k, foot=False)
    it('da', 7600, 1, 19); it('da', 7738, 1, 24, rot=80, scale=.86); it('ben', 7668, 1, 18, foot=False, face='road'); it('quan', 7630, 1, 8.6); it('quan', 7712, 1, 8.8, rot=8); folk(7668, 1, 8.2, 9, 24); [it('denkhom', 7580 + 28 * j, 1, 5.3) for j in range(8)]; it('da', 9170, -1, 20, scale=.9); it('quan', 9148, -1, 8.6); folk(9160, -1, 7.6, 5, 12); [it(f'chuoi{j % 2}', p, sd, l, rot=70 * j) for j, (p, sd, l) in enumerate(((7574, 1, 12), (7770, 1, 11), (9090, -1, 11), (9250, -1, 12)))]
    for j in range(34):      # boats under way or at rest on the two lakes
        p, r = R.uniform(6900, 9900), R.choice((-1, 1)) * R.uniform(12, 90)
        if wet(p, r) and free(p, r, 8): it(f'do{(1, 2, 1, 0, 4)[j % 5]}', p, -1 if r < 0 else 1, abs(r), y=Y, face='along', rot=R.uniform(0, 360), foot=False)
    for j in range(60):
        p, r = R.uniform(6880, 9900), R.choice((-1, 1)) * R.uniform(9.5, 24)
        if wet(p, r) and free(p, r): it('sung' if j % 4 else f'sen{j % 3}', p, -1 if r < 0 else 1, abs(r), y=Y, rot=R.uniform(0, 360), foot=False)
    # ---- Hoa Lư
    for g, a_ in ((plan.GATE1, 0), (plan.GATE2, 180)):
        it('cong_hl', g, 1, 0, face='along', rot=a_, y=round(W.ele(m(g)) - .06, 2), foot=False); [it('tuong', g, sd, 16.0 + 8 * j, face='along', rot=a_, foot=False) for sd in (-1, 1) for j in range(17)]; [it('co_xi', g + s * 7, sd, 9.4) for s in (-1, 1) for sd in (-1, 1)]; [folk(g + s * 12, sd, 7.6, 2, 5) for s in (-1, 1) for sd in (-1, 1)]
    H = plan.HOA; it('den', H, -1, 40, foot=False); it('lu', H, -1, 26); [it('voi' if j % 2 else 'ngua', H - s * 7.5, -1, 14 + 6 * j / 1.0, face='along', rot=90 * s, foot=False) for j in range(4) for s in (-1, 1)]; it('dinh', H, 1, 25, foot=False); it('da', H - 48, -1, 26); it('da', H + 50, -1, 27, rot=130); it('da', H + 44, 1, 26, rot=200, scale=.85); [it('co_xi', H + 14 * q, sd, 6.2) for q in range(-4, 5) for sd in (-1, 1)]
    for p, sd in ((H - 200, -1), (H - 170, 1), (H + 170, -1), (H + 205, 1)): it('nha1' if sd < 0 else 'nha3', p, sd, 17, foot=False); it('chuoi1', p + 9, sd, 19); it('rom', p - 9, sd, 15)
    it('da', plan.GATE1 - 95, 1, 32, scale=.9); [it('sung', plan.GATE1 - 40 * j - 30, sd, 16, y=Y, foot=False) for j in range(5) for sd in (-1, 1)]; [it(f'sen{j % 3}', plan.GATE2 + 26 + 30 * j, sd, 17, y=Y, foot=False) for j in range(6) for sd in (-1, 1)]; it('do3', plan.GATE1 - 70, -1, 17, y=Y, face='along', foot=False)
    for a_, p, sd, lat, o in (('trau1', 10440, 1, 13, {'rot': 40}), ('ganh', 10500, 1, 5.8, {'rot': 90}), ('cay', 11780, 1, 15, {}), ('trau_co', 12180, -1, 13, {'rot': 40}), ('gat', 12320, 1, 14, {}), ('luabo', 12340, 1, 9, {}), ('cayruong', 12520, -1, 17, {}), ('xedap', 12580, 1, 5.8, {'rot': 90}), ('co3', 12780, 1, 11, {}), ('da', 12860, -1, 17, {}), ('quan', 12838, -1, 8.6, {})): it(a_, p, sd, lat, **o)
    # ---- the lotus valley
    for g in plan.LOTUS:
        pass
    j = 0
    for p in range(12960, 15770, 9):
        for sd in (-1, 1):
            for lat, share in ((12.2, .92), (19.4, .86), (26.8, .62), (36, .40), (48, .30), (62, .22)):
                j += 1
                if R.random() < share and wet(p, sd * lat) and wet(p + 3, sd * (lat - 2.6)) and free(p, sd * lat): it(f'sen{j % 3 if lat < 30 else 1 + j % 2}', p + R.uniform(-1, 1), sd, lat + R.uniform(-1, 1), y=Y, rot=R.choice((0, 180)) + R.uniform(-12, 12), scale=round(R.uniform(.95, 1.2), 2), foot=False)
    for p, sd, lat, k in ((13120, -1, 17, 3), (13350, 1, 15, 3), (13520, -1, 23, 3), (13760, 1, 16, 0), (13960, 1, 30, 3), (14210, -1, 15, 3), (14520, 1, 18, 3), (14640, -1, 16, 0), (14900, 1, 22, 3), (15100, -1, 16, 3), (15340, 1, 14.5, 3), (15600, 1, 20, 3)): it(f'do{k}', p, sd, lat, y=Y, face='along', rot=R.uniform(-40, 40), foot=False)
    for a_, p, sd, lat, o in (('co3', 13280, 1, 9, {}), ('quan', 13415, 1, 9.4, {}), ('trau_be', 14178, 1, 11.5, {'rot': 24, 'scale': 1.7}), ('trau1', 14192, 1, 17, {'rot': 120}), ('ganh', 14436, -1, 5.8, {'rot': -90}), ('co3', 14660, 1, 9.4, {}), ('trau_co', 15035, 1, 13, {'rot': 210}), ('quan', 15206, -1, 9.4, {}), ('co', 15440, 1, 8.8, {}), ('xedap', 15640, -1, 5.8, {'rot': -90})): it(a_, p, sd, lat, **o)
    for p in (13415, 15206): folk(p, 1 if p == 13415 else -1, 6.6, 3, 6)
    it('cong', 15815, 1, 0, face='along', y=round(W.ele(m(15815)) - .1, 2), foot=False); it('da', 15790, -1, 16); folk(15800, 1, 7.4, 5, 9); it('phoi', 15868, 1, 5.3, foot=False); it('phoi', 15920, -1, 5.3, foot=False)
    # ---- the climb: needles of rock over the inner edge, a low wall on the outer, the stairs, the dragon
    A, T = plan.FOOT, plan.TOP; bend1, bend2 = plan.find(875, 3200, A, T), plan.find(788, 3600, A, T)
    outer = lambda p: 1 if p < bend1 else -1 if p < bend2 else 1      # (the valley's side)
    for a_, b_, sd in ((A + 130, bend1 + 57, 1), (bend1 + 63, bend2 + 57, -1), (bend2 + 63, plan.DOWN - 220, 1)):      # each piece where the last one ends, along the wall's own line, so round a bend too
        k = lambda p: (lambda i, f: (np.array(plan.at(2 * i, sd * 5.6)) * (1 - f) + np.array(plan.at(2 * i + 2, sd * 5.6)) * f, W.ele(m(2 * i)) * (1 - f) + W.ele(m(2 * i + 2)) * f))(int(p // 2), p / 2 - p // 2); p = a_
        while p < b_:
            (u, h0), e = k(p), p + 2.
            while math.dist(u, k(e)[0]) < 3.97 and e < p + 8: e += .02
            v, h1 = k(e); pl('tuongda', *((u + v) / 2), math.degrees(math.atan2(v[1] - u[1], v[0] - u[0])), foot=False, y=round((h0 + h1) / 2 - .08, 3), lean=round((h1 - h0) / 3.97, 4)); p = e
    # the dragon on its bed of needles beside the crest, its head towards those who come up; the stairs to the pavilion on the top of the ridge
    x0, y0 = plan.DRAGON; h0 = plan.head(plan.TOP + 128); g0 = max(api['ground'](*plan.at(plan.TOP + 128 + q, -29)) for q in (-40, -20, 0, 20, 40)); pl('rong', x0, y0, 90 - h0 + 180 - 180, y=round(g0 + 1.6, 2), scale=1.5, foot=False)
    X1, Y1 = plan.PEAK; q0, q1 = plan.at(plan.CREST[1] - 60, -9), (X1 - 3, Y1 - 5); L_ = math.dist(q0, q1); n = max(1, round(L_ / 3.9)); yaw = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0])); [pl('bac', q0[0] + (q1[0] - q0[0]) * (j + .5) / n, q0[1] + (q1[1] - q0[1]) * (j + .5) / n, yaw, foot=False) for j in range(n)]; pl('vongcanh', X1, Y1, 0, foot=False, scale=1.5, up=1.2)
    it('quan', plan.CREST[1] - 20, -1, 8.6); [it('co_xi', plan.CREST[0] + 30 * q, -1, 6.4) for q in range(12)]
    for j, (p, lat) in enumerate(((A + 330, 11), (bend1 - 20, 15), (bend1 + 180, 12), (bend2 + 150, 13), (plan.TOP - 330, 12), (plan.CREST[1] + 180, 12), (plan.CREST[1] + 420, 11))): sd = -outer(p); [it(f'de{(j + i) % 4}', p + 2.7 * i, sd, lat + (i * 5 % 4) * .9, rot=67 * i, foot=True) for i in range(5)]
    it('quan', bend1, 1, 12.5); it('quan', bend2, -1, 12.5); folk(bend1, 1, 8, 6, 10); folk(bend2, -1, 8, 6, 10); [it('co_xi', b_ + 14 * q, sd, 7.4) for b_, sd in ((bend1, 1), (bend2, -1)) for q in range(-3, 4)]
    # ---- home through ripe rice
    for a_, p, sd, lat, o in (('gat', 19620, 1, 14, {}), ('luabo', 19640, 1, 8.4, {}), ('trau2', 19700, -1, 12, {'rot': 40}), ('rom', 19722, -1, 11, {}), ('phoi', 19800, 1, 5.3, {}), ('ganh', 19850, 1, 5.8, {'rot': 90}), ('gat', 19900, 1, 15, {}), ('luabo', 19925, 1, 9, {}), ('cong', 20064, 1, 0, {'face': 'along', 'y': round(W.ele(m(20064)) - .1, 2)}), ('da', 20040, 1, 16, {}), ('phoi', 20122, 1, 5.3, {}), ('phoi', 20198, -1, 5.3, {}), ('phoi', 20250, 1, 5.3, {}), ('gat', 20400, -1, 14, {}), ('luabo', 20420, -1, 9, {}), ('rom', 20440, -1, 11, {}),
                             ('trau_co', 20560, -1, 12, {'rot': 60}), ('chan_vit', 20706, 1, 6.6, {}), ('vit0', 20718, 1, 8.8, {}), ('vit0', 20728, 1, 11.6, {'rot': 25}), ('vit1', 20736, 1, 7.6, {'rot': -20}), ('gat', 20860, -1, 15, {}), ('luabo', 20880, -1, 9, {}), ('xedap', 20930, -1, 5.8, {'rot': -90}), ('rom', 21010, -1, 11, {}), ('rom', 21020, -1, 15, {}), ('gat', 21160, -1, 14, {}), ('co3', 21230, -1, 10, {}), ('trau1', 21300, -1, 13, {'rot': 30}), ('cayruong', 21380, -1, 17, {}), ('luabo', 21500, -1, 9, {}), ('phoi', 21520, -1, 5.3, {}), ('gat', 21560, -1, 15, {}), ('da', 21760, -1, 17, {}), ('quan', 21782, -1, 8.6, {}), ('ganh', 21840, -1, 5.8, {'rot': -90}), ('co3', 21930, -1, 10, {})): it(a_, p, sd, lat, foot=a_ in ('rom', 'da', 'quan'), **o)
    for p, sd, lat in ((20980, 1, 0), (21330, 1, 0), (21640, 1, 0)):      # nets on the river's bank
        r = next((q for q in range(7, 40) if wet(p, q + 4.037)), None); r and r < 24 and it('vo', p, sd, r + 1.5, face='away', y=Y, foot=False)
    # white posts with red heads along the water; reeds at its edge, in stands with open water between
    BUSY = [(plan.SWAP - 26, plan.SWAP + 26), (plan.BRIDGE[0] - 14, plan.BRIDGE[1] + 14), (plan.OUTLET - 26, plan.OUTLET + 26), (plan.CAVE[0] - 84, plan.CAVE[1] + 52), (7560, 7780), (9130, 9190)]; busy = lambda p: any(a <= p <= b for a, b in BUSY); shore = lambda p, sd:   next((q / 2 for q in range(10, 44) if wet(p, sd * (q / 2 + 1.537))), None)
    # (1.537: never exactly on a bank's edge, where two machines may disagree)
    for a, b in ((3300, 6100), (6800, 9900), (12970, 15740)):
        for q in range(int((b - a) / 11)):
            p = a + 11 * q
            for sd in (-1, 1):
                if not busy(p) and (shore(p, sd) or 99) < 13: it('coc', p, sd, 4.45, foot=False)
    for a, b, every in ((560, 2250, 17), (2330, 3300, 17), (3300, 6060, 23), (6810, 9900, 19), (10560, 10780, 10), (11480, 11640, 12), (12960, 15740, 31), (20900, 22100, 18)):
        p = a
        while p < b:
            p += every * R.uniform(.5, 1.6); sd = R.choice((-1, 1)); r = shore(p, sd)
            if busy(p) or r is None or math.sin(p / 61 + sd) < -.25: continue
            for q in range(R.choice((1, 2, 2, 3))): it(f'say{R.choice((0, 0, 1))}', p + 2.7 * q, sd, r + 1.3 + R.uniform(-.5, .7), y=Y, rot=R.uniform(-25, 25) + (180 if R.random() < .5 else 0), scale=round(R.uniform(.75, 1.2), 2), foot=False)
    # the causeway's own events: a fisherman's hut, bamboo arches with lanterns, lotus boats close by, a lone pavilion
    for p, sd, lat in ((4085, -1, 15), (5405, 1, 16), (1455, -1, 17), (9480, 1, 16), (21210, 1, 17)): (wet(p, sd * lat) and free(p, sd * lat, 3)) and (it('choi', p, sd, lat, y=round(Y - .15, 2), foot=False), it('do0', p + 5.2, sd, lat - 1.5, y=Y, face='along', rot=12, foot=False))
    for j in range(7): it('congtre', 4640 + 14 * j, 1, 0, face='along', y=round(W.ele(m(4640 + 14 * j)) - .12, 2), foot=False)
    for j in range(9):
        p, sd, r = 5010 + 13 * j + R.uniform(-3, 3), 1, 12.5 + (j * 5 % 3) * 3.4
        if wet(p, sd * r) and free(p, sd * r, 5): it(f'do{(3, 3, 1, 3, 4, 3, 2, 3, 3)[j]}', p, sd, r, y=Y, face='along', rot=R.uniform(-22, 22), foot=False)
    x, y = plan.at(5560, -40); wet(5560, -40) and pl('thuydinh', x, y, -plan.head(5560) + 90, y=Y, scale=1.1, foot=False)
    it('do1', 3521, -1, 11.6, y=Y, face='along', rot=14, scale=1.3, foot=False)      # (he rows with his feet, close to the bank)
    for p, lat in ((T - 300, 13), (T - 190, 19), (plan.CREST[1] - 60, 14), (plan.CREST[1] + 40, 12)): [it(f'de{(i * 3 + 1) % 4}', p + 2.6 * i + R.uniform(-1, 1), -1, lat + (i * 7 % 5) * 1.3, rot=80 * i, foot=True) for i in range(6)]; it('giay0', p - 7, -1, lat - 4.6, foot=False, scale=1.4)
    for j, (e, n_) in enumerate(((-62, 10), (-84, -34), (-70, -70), (-118, 22), (-128, -52), (-96, 64), (-160, -8), (-150, 70))):      # boats in the picture at the finish
        if IN.contains(Point(e, n_)): pl(f'do{(1, 3, 2, 1, 4, 2, 1, 3)[j]}', e, n_, 60 + 47 * j, y=Y, foot=False)
    # the climb: lanterns on its inner side, flowers over its wall; flowers too by the farms and on the last kilometre
    for q in range(int((T - 90 - A - 40) / 28)): p = A + 40 + 28 * q; it('denkhom', p, -outer(p), 5.0)
    for q in range(46):
        p = A + 150 + (plan.DOWN - 260 - A - 150) * (q + .7 * R.random()) / 46
        if T - 66 < p < plan.CREST[1] + 20: continue
        sd = outer(p); it(f'giay{(0, 2, 1, 0, 2)[q % 5]}', p, sd, 6.05, rot=0, foot=False, y=round(W.ele(m(p)) - .12, 2), scale=round(R.uniform(.9, 1.25), 2)); q % 3 == 0 and it(f'giay{q % 2}', p + 9, -sd, 7.4, rot=R.randrange(360), foot=False, scale=round(R.uniform(1., 1.5), 2))
    for k, (a_, p, sd, lat, _) in enumerate(layout.HOUSES):
        if a_[:3] == 'nha': it(f'giay{k % 3}', p + layout.W[a_] / 2 - .4, sd, lat - 1.1, foot=False, scale=1.35); it(f'giay{(k + 1) % 2}', p - layout.W[a_] / 2 - 5.2, sd, 7.6, foot=False, scale=1.1)
    for j, p in enumerate(range(21600, 22040, 22)): sd = 1 if j % 2 else -1; it(f'giay{(0, 1, 2, 0)[j % 4]}', p, sd, 6.9, rot=R.randrange(360), foot=False, scale=round(R.uniform(1.1, 1.6), 2))
    it('quan', 21905, 1, 8.8); it('rom', 21930, 1, 13); it('rom', 21938, 1, 17); folk(21950, 1, 6.6, 5, 9); folk(21990, -1, 6.6, 6, 12); it('xedap', 21868, 1, 5.8, rot=90); [it('co_xi', 21840 + 24 * j, sd, 6.3) for j in range(9) for sd in (-1, 1)]
    fields(I, m)
    # nothing in the lane, nothing twice in one place
    S['roadKit'] = {'shadow': {'none': ['lat0', 'lat1', 'coc', 'phoi', 'sen0', 'sen1', 'sen2', 'sung', 'bo', 'ma0', 'ma1', 'ma2']}, 'kit': 'models/ninhbinh/street.json', 'kits': [], 'items': I, 'lie': {'bac': 4}}
    move(S, m)


def fields(I, m):
    """harvesters and sheaves belong in ripe rice, planters in young, a buffalo on grass: each that stands in the wrong field goes to the nearest right one (the painted picture says which is which: surface.py)"""
    from . import surface as F
    A = np.asarray(Image.open(F.FIELDS)); n = A.shape[0]; red = lambda x, y: int(A[min(n - 1, max(0, int((F.Y1 - y) / F.CELL))), min(A.shape[1] - 1, max(0, int((x - F.X0) / F.CELL)))])
    kind = lambda x, y: ('none', 'young', 'ripe')[red(x, y)]; WANT = {'gat': 'ripe', 'luabo': 'ripe', 'cay': 'young', 'trau1': 'none', 'trau2': 'none', 'trau_co': 'none', 'trau_be': 'none'}
    for q in I:
        if q.get('y') is not None or 'atM' not in q: continue
        if q['asset'] == 'cayruong': q['asset'] = 'trau1'      # (one ploughs under water only)
        w = WANT.get(q['asset']); sd = -1 if q['side'] == 'left' else 1
        if not w: continue
        base = q['atM'] / m(20000) * 20000; best = None
        for dp in range(-90, 91, 5):
            for lat in np.arange(9.5 if w != 'none' else 8.4, 21, 1.5):
                c = [plan.at(base + dp + a, sd * (lat + b)) for a, b in ((0, 0), (3, 0), (-3, 0), (0, 2))]
                if all(kind(*p) == w and not IN.contains(Point(*p)) for p in c): s = abs(dp) + 4 * abs(lat - q['lat']); best = min(best or (1e9,), (s, dp, float(lat)))
        if not best and w == 'ripe': q['asset'] = None
        if best: q['atM'] = round(q['atM'] + best[1], 1); q['lat'] = round(best[2], 1)
    I[:] = [q for q in I if q['asset']]


def move(S, m):
    """rowers on the river and the lakes by the clock, a flock of ducks on the way to the water"""
    P = lambda pts: [list(W.place(*plan.at(p, r))) for p, r in pts]; M = []; river1 = [(p, -27 - 6 * math.sin(p / 130)) for p in range(2230, 250, -40)] + [(210, -34), (150, -40), (80, -46)]; back1 = [(p, -19 - 4 * math.sin(p / 90)) for p in range(170, 2240, 40)]; r2 = [(p, 27 + 6 * math.sin(p / 120)) for p in range(2320, 3340, 40)]; back2 = [(p, 19 + 3 * math.sin(p / 80)) for p in range(3340, 2320, -40)]
    line = lambda a, pts, v, off, rest=0: M.append({'kind': 'line', 'cars': [a], 'gapM': 9, 'path': P(pts), 'y': Y, 'speed': v, 'offsetM': off, 'restM': rest})
    for pts, L_, v, n in ((river1, 2150, 1.3, 7), (back1, 2060, 1.15, 7), (r2, 1010, 1.2, 4), (back2, 1010, 1.1, 4)): [line(f'do{(1, 2, 4, 1, 3)[k % 5]}', pts, v + .05 * (k % 3), L_ * (k + .3) / n) for k in range(n)]
    for a, b, r, v, n in ((3420, 6020, -17, 1.2, 7), (6020, 3420, 24, 1.1, 7), (6860, 7540, -16, 1.2, 3), (8690, 7000, 26, 1.1, 5), (7300, 8650, -30, 1.2, 4), (9020, 9640, -20, 1.1, 3), (9900, 9040, 22, 1.2, 4)): s = 40 if b > a else -40; pts = [(p, r + math.copysign(5 * math.sin(p / 77), r)) for p in range(a, b, s)]; [line(f'do{(1, 2, 1, 4, 2)[k % 5]}', pts, v + .06 * (k % 3), abs(b - a) * (k + .4) / n) for k in range(n)]
    C = [(x, y) for x, y, _ in plan.curve(plan.RIVER3)[40:]]; low = [list(W.place(*q)) for q in C]; [M.append({'kind': 'line', 'cars': [f'do{(1, 2, 4)[k % 3]}'], 'gapM': 9, 'path': low, 'y': Y, 'speed': 1.2 + .06 * (k % 3), 'offsetM': 230 * k + 60, 'restM': 0}) for k in range(17)]
    S['street'] = {'kit': 'models/ninhbinh/street.json', 'items': [], 'movers': M}
