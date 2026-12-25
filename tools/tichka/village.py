"""Where people live and trade beside the road: hamlets, shops, tea, pots, fossils, rugs, and the villages that stand in steps on the slopes across the valley."""
import math
from tichka.ground import ground_at
from tichka.places import DOUARS, GREEN
WIDE = (8.6, 7.0, 10.0, 7.8, 10.8, 7.4, 9.2, 6.4); SHOP = (8.0, 7.4, 8.8, 9.6, 7.6, 6.8, 8.2)


def apply(S, api):
    R, W, row = api['R'], api['W'], api['row']; items = S['roadKit']['items']; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o}); sg = lambda sd: -1 if sd == 'left' else 1

    def line(a, sd, what, lat=10.4, gap=(1.2, 3.4)):      # houses ('3') and shops ('h0') side by side from metre a on, by the length of their own line (on the inside of a bend it is shorter than the road's)
        m, last = a, None
        for q in what:
            w = SHOP[int(q[1])] if q[0] == 'h' else WIDE[int(q)]; l = lat + (R.uniform(0, 1.2) if q[0] != 'h' else 0); c = m + w / 2; need = last and (last[2] + w) / 2 + R.uniform(*gap)
            while last and math.dist(W.pos(c, sg(sd) * l), last[:2]) < need: c += .5
            it(f'hanut{q[1]}' if q[0] == 'h' else f'dar{q}', c, sd, l, rot=0 if q[0] == 'h' else R.randrange(-5, 6), foot=False); last = (*W.pos(c, sg(sd) * l), w); m = c + w / 2 + gap[0]

    def folk(m, sd, lat, n, spread=7, face=None):
        for k in range(n): it(f'gens{R.randrange(8)}', m + R.uniform(-spread, spread), sd, lat + R.uniform(-.7, 1.6), rot=R.randrange(-70, 70) if face is None else face + R.randrange(-20, 20))

    def tea(m, sd, lat): it('the', m, sd, lat); it('assis', m, sd, lat, rot=180)

    def douar(cx, cy, n, seed):
        """a village in steps on a slope: house by house along the contour, row above row, every front the way the hill falls; no two houses nearer than 9 m, none by the road"""
        g = lambda x, y, d=14: ((ground_at(x + d, y) - ground_at(x - d, y)) / (2 * d), (ground_at(x, y + d) - ground_at(x, y - d)) / (2 * d)); gx, gy = g(cx, cy, 30); L = math.hypot(gx, gy) or 1; ux, uy = gx / L, gy / L; done = []      # (u: up the slope)
        for r in (0, 1, -1, 2, -2, 3, -3, 4):
            for q in (0, 1, -1, 2, -2, 3, -3, 4, -4):
                if len(done) >= n: break
                a, b = q * 10.6 + (r % 2) * 5 + R.uniform(-1.3, 1.3), r * 11.4 + R.uniform(-1, 1); x, y = cx - uy * a + ux * b, cy + ux * a + uy * b; la, lo = W.ll(x, y); near = float(W.near(la, lo)[0]); h = [ground_at(x + p, y + o) for p, o in ((-4.5, 0), (4.5, 0), (0, -4.5), (0, 4.5))]
                if near < 27 or max(h) - min(h) > 5.4 or any(math.hypot(x - p, y - o) < 9 for p, o in done): continue
                sx, sy = g(x, y); k = math.hypot(sx, sy); fx, fy = (-sx / k, -sy / k) if k > .04 else (-ux, -uy); done.append((x, y)); it(f'dar{(3, 0, 5, 2, 7, 1, 6, 4)[(len(done) * 3 + seed) % 8]}', float(W.near(la, lo)[1]), 'left', 50, ll=[round(float(la), 7), round(float(lo), 7)], yaw=round(math.degrees(math.atan2(-fx, fy)) + R.uniform(-8, 8), 1), foot=False, up=round((max(h) - min(h)) * .22, 2))
        return len(done)

    # ---- a real house before each blank end wall of the old streets, its windows to the rider
    for m, l, r in ((11380.5, 'dar3', 'dar2'), (15524.5, 'dar0', 'dar6'), (17270, 'dar6', 'dar3')): it(l, m, 'left', 6.3, foot=False, rot=0); it(r, m - .4, 'right', 6.3, foot=False)
    # ---- Zerkten: the street goes on as a market outside the last houses
    line(212, 'left', ('h1', 'h5', '3', 'h2', '7')); it('stall3', 268, 'left', 7.6) if False else None; folk(250, 'left', 8.2, 6, 20); it('mule0', 296, 'left', 7.8, rot=70); it('potrow', 224, 'left', 8.4)
    # ---- hamlets by the road: (houses, then what makes each its own)
    line(648, 'left', ('4', '1', 'h6')); it('mule3', 703, 'left', 9, rot=40); folk(690, 'left', 8.4, 3)
    line(886, 'left', ('0', '7', 'h3', '2')); line(888, 'right', ('1', '5', '3'), 11); tea(921, 'left', 7.7); folk(930, 'right', 8.6, 4, 16); it('puits', 1004, 'left', 9.5)
    line(1908, 'left', ('h4', 'h3', '6')); line(1905, 'right', ('0', 'h5', '4', '7')); [it('banc', m, 'left', 7.6) for m in (1946, 1952, 1958)]; folk(1935, 'left', 8, 6, 14); folk(1960, 'right', 8.6, 4, 18); it('mule0', 2050, 'right', 9, rot=90)
    it('four', 3650, 'left', 13); line(3672, 'left', ('h1', '1'), 11); [it('potrow', 3616 + 4.2 * k, 'left', 8.0) for k in range(7)]; folk(3634, 'left', 9.8, 3, 10); it('mule2', 3704, 'left', 8.6, rot=80)
    line(5256, 'left', ('5',), 24) if False else it('kasbah', 5290, 'left', 24, rot=8, foot=False); it('cairn', 5262, 'left', 9.5); folk(5312, 'left', 9, 2)
    line(6328, 'left', ('h0', '1', 'h6')); it('stall0', 6392, 'left', 8.6); it('ammonite', 6406, 'left', 9.2, rot=20, scale=.7); folk(6388, 'left', 7.6, 3)
    line(6888, 'left', ('3', '6', 'h3', '7')); tea(6931, 'left', 7.6); folk(6920, 'left', 8.2, 4, 20)
    [it('ruche', 7372 + 11 * k, 'left', 9.0 + 3.4 * j) for k in range(5) for j in range(2)]; it('stall3', 7424, 'left', 8.8); folk(7420, 'left', 7.7, 2, 3)
    it('puits', 8452, 'right', 12); line(8388, 'right', ('4',), 25); folk(8450, 'right', 9.6, 2, 4)
    line(8990, 'left', ('1', '0')); [it('laine', 9022 + 7 * k, 'left', 8.2) for k in range(3)]; folk(9036, 'left', 9.8, 3)
    line(9570, 'left', ('7', 'h2', '3')); [it('ligne', 9612 + 8 * k, 'left', 9.4) for k in range(3)]; folk(9616, 'left', 8, 3)
    line(10096, 'left', ('2', 'h5', '5', '1')); it('mule3', 10178, 'left', 9.4, rot=60); folk(10140, 'left', 8.2, 4, 25)
    # the school and its field: children at football
    line(10506, 'right', ('4', '2'), 13); it('but', 10566.2, 'right', 22, face='along', foot=False); it('but', 10599.8, 'right', 22, face='along', rot=180, foot=False)
    line(11742, 'left', ('h1', '6', 'h1')); [it('potrow', 11780 + 4.3 * k, 'left', 8.2) for k in range(8)]; [it('potrow', 11780 + 4.3 * k, 'left', 10.2, scale=1.25) for k in range(8)]; folk(11795, 'left', 7.2, 3, 12)
    line(12628, 'left', ('h3', 'h0', '3')); tea(12645, 'left', 7.7); [it('banc', 12660 + 3.4 * k, 'left', 7.4) for k in range(3)]; folk(12650, 'left', 8, 5, 18)
    it('kasbah', 13024, 'left', 25, rot=-12, foot=False); line(13040, 'left', ('7',), 12); it('mule1', 12996, 'left', 9, rot=100)
    it('moulin', 13512, 'left', 15, foot=False); it('mule2', 13496, 'left', 9.6, rot=90); folk(13500, 'left', 9, 2, 5)
    it('ammonite', 13976, 'left', 9.6, rot=24, scale=1.15); it('stall2', 13990, 'left', 8.7); it('stall0', 13997, 'left', 8.7); line(14006, 'left', ('h6', '1')); folk(13994, 'left', 7.5, 4, 9)
    # ---- Taddert's tea stop: before and behind the street
    line(15944, 'left', ('h3', '5')); line(15946, 'right', ('h5', '3')); [it('banc', 15947 + 3.2 * k, 'left', 7.5) for k in range(3)]; tea(15963, 'left', 7.8); folk(15955, 'left', 8.2, 5, 9)
    line(16588, 'right', ('0', '7', '4')); it('mule0', 16650, 'right', 9.4, rot=80); folk(16620, 'right', 8.6, 3, 15)
    line(17496, 'left', ('h0', 'h3', '6', '1')); line(17498, 'right', ('h2', '3', 'h4', '7')); [it('ligne', 17548 + 8 * k, 'right', 8.4) for k in range(2)]; [it('banc', 17512 + 3.4 * k, 'left', 7.6) for k in range(4)]; folk(17530, 'left', 8, 5, 25); folk(17530, 'right', 8.3, 4, 25)
    # ---- the corners of the bare climb, each with its own goods
    it('stall0', 18590, 'right', 8.8); it('stall2', 18597, 'right', 8.8); line(18606, 'right', ('h6',), 11.5); it('mule2', 18636, 'right', 9.5, rot=70); folk(18597, 'right', 7.6, 3, 7)
    it('arganier', 19112, 'right', 13, scale=1.4); it('gens5', 19122, 'right', 10, rot=30); [it(f'chevre{k}', 19098 + 5 * k, 'right', 9 + (k * 3) % 5, rot=70 * k) for k in range(5)]
    line(19526, 'right', ('h3', '1')); tea(19556, 'right', 8); [it('banc', 19532 + 3.3 * k, 'right', 7.6) for k in range(3)]; folk(19540, 'right', 8.2, 4, 12); it('mule0', 19592, 'right', 9.2, rot=60)
    line(20216, 'right', ('h2', 'h0', 'h1', '4')); line(20220, 'left', ('3', '1')); [it('ligne', 20262 + 8 * k, 'right', 8.6) for k in range(4)]; folk(20250, 'right', 8.0, 6, 28)
    it('stall1', 20880, 'right', 8.6); it('stall0', 20887, 'right', 8.6); it('ammonite', 20898, 'right', 9, rot=-14, scale=.85); line(20906, 'right', ('1',)); folk(20886, 'right', 7.5, 3, 6)
    # ---- Imouzzer
    line(22026, 'right', ('5', 'h2', '0', '7', '3')); line(22184, 'left', ('h6', '3', '1')); line(22188, 'right', ('h3', 'h1')); [it('potrow', 22222 + 4.3 * k, 'right', 8.2) for k in range(5)]; [it('banc', 22256 + 3.4 * k, 'right', 8.2) for k in range(5)]; tea(22250, 'right', 8.4); folk(22225, 'right', 8, 7, 34); folk(22070, 'right', 8.2, 4, 25)
    it('stall2', 22756, 'right', 8.4); it('stall3', 22763, 'right', 8.4); it('mule1', 22776, 'right', 8.8, rot=-70); line(22784, 'right', ('7',)); folk(22762, 'right', 7.4, 3, 6)
    line(23576, 'left', ('h0', '1')); it('stall1', 23608, 'left', 8.4); it('stall0', 23615, 'left', 8.4); it('ammonite', 23628, 'left', 9.2, rot=18); folk(23608, 'left', 7.4, 3, 8)
    # ---- the belvedere's own row
    line(25564, 'left', ('h3', 'h0', '2', 'h2', 'h4', '6')); [it('banc', 25568 + 3.3 * k, 'left', 7.5) for k in range(3)]; [it('ligne', 25604 + 8 * k, 'right', 10.5) for k in range(2)]; [it('potrow', 25660 + 4.3 * k, 'right', 9.4) for k in range(4)]; folk(25620, 'left', 8.2, 8, 48)
    [it('ligne', 26268 + 8.2 * k, 'left', 9) for k in range(6)]; line(26316, 'left', ('1',)); folk(26290, 'left', 7.8, 2, 10)
    line(27406, 'left', ('h3', '0', 'h5')); line(27410, 'right', ('h4', '4', '1', '5')); [it('banc', 27411 + 3.3 * k, 'left', 7.6) for k in range(4)]; tea(27440, 'left', 8); folk(27430, 'left', 8.2, 5, 22); folk(27450, 'right', 8.6, 4, 25); it('mule0', 27500, 'right', 10, rot=60)
    # ---- one thing more on every stretch that had none
    line(1592, 'left', ('6', '1')); [it('ligne', 1617 + 8 * k, 'left', 8.8) for k in range(3)]; folk(1620, 'left', 7.8, 2, 8)
    line(3280, 'left', ('h5', '3')); it('mule0', 3318, 'left', 8.8, rot=70); it('banc', 3302, 'left', 7.5); folk(3300, 'left', 7.8, 3, 10)
    line(4222, 'left', ('7', '4')); it('puits', 4262, 'left', 9.6); folk(4256, 'left', 8.4, 3, 5)
    it('stall3', 8716, 'left', 8.6); it('mule2', 8732, 'left', 9.2, rot=60); it('stall1', 8708, 'left', 8.6); folk(8712, 'left', 7.4, 2, 5)
    [it('laine', 12076 + 7 * k, 'left', 8.4) for k in range(5)]; folk(12090, 'left', 9.8, 3)
    [it('ruche', 14842 + 11 * k, 'left', 9 + 3.4 * j) for k in range(4) for j in range(3)]; folk(14888, 'left', 8.2, 2, 3)
    line(15196, 'left', ('0', 'h2', '7')); it('mule3', 15236, 'left', 9, rot=50); folk(15220, 'left', 8.2, 3, 14)
    it('aire', 16955, 'left', 17); it('mule3', 16951, 'left', 15.6, rot=70); it('mule0', 16958, 'left', 18.6, rot=250); it('gens7', 16962, 'left', 13.8, rot=200); it('gens4', 16940, 'left', 10, rot=20); it('dar1', 16978, 'left', 13, foot=False)
    it('stall1', 17892, 'right', 8.6); [it('potrow', 17900 + 4.3 * k, 'right', 8.2) for k in range(5)]; line(17924, 'right', ('h1',), 11); folk(17904, 'right', 7.4, 3, 9)
    it('gens1', 18290, 'right', 8.4, face='along'); [it(f'mule{(0, 1, 2, 4)[k]}', 18284 - 4 * k, 'right', 8.6, face='along') for k in range(4)]; it('gens5', 18264, 'right', 8.4, face='along')
    it('stall2', 19892, 'right', 8.6); [it('ligne', 19901 + 8 * k, 'right', 9) for k in range(3)]; line(19920, 'right', ('5',), 12); folk(19896, 'right', 7.5, 3, 6)
    line(21230, 'left', ('h3', '2', 'h0')); [it('banc', 21232 + 3.3 * k, 'left', 7.5) for k in range(3)]; folk(21250, 'left', 7.9, 4, 18); it('ammonite', 21278, 'left', 9.4, rot=16, scale=.9)
    line(21626, 'left', ('h5', '3', 'h1')); it('mule1', 21674, 'left', 9, rot=70); folk(21645, 'left', 8, 3, 14)
    line(22496, 'left', ('6', '1', 'h2')); [it('ligne', 22528 + 8 * k, 'left', 8.6) for k in range(2)]; folk(22520, 'left', 7.8, 3, 14)
    [it('ligne', 23126 + 8.2 * k, 'left', 9) for k in range(5)]; folk(23140, 'left', 7.7, 2, 10)
    it('stall0', 23872, 'right', 8.4); it('stall2', 23879, 'right', 8.4); line(23887, 'right', ('h6',), 11.4); folk(23877, 'right', 7.4, 3, 6)
    line(24526, 'left', ('h0', '0', 'h1')); it('stall2', 24568, 'left', 8.6); [it('potrow', 24540 + 4.3 * k, 'left', 7.9) for k in range(2)]; folk(24550, 'left', 7.7, 4, 16)
    line(24946, 'left', ('h3', '3', 'h5')); tea(24956, 'left', 7.8); it('mule2', 24992, 'left', 9, rot=70); folk(24966, 'left', 8, 3, 14)
    it('ammonite', 25957, 'left', 9.8, rot=20, scale=1.1); it('stall0', 25968, 'left', 8.8); it('stall2', 25975, 'left', 8.8); line(25983, 'left', ('h6',), 11.5); folk(25971, 'left', 7.6, 3, 7)
    it('khaima', 26606, 'left', 15); it('mule3', 26622, 'left', 10.5, rot=40); it('the', 26594, 'left', 9.6); it('assis', 26594, 'left', 9.6); folk(26612, 'left', 9, 2, 4)
    line(27166, 'left', ('4', '7')); it('puits', 27198, 'left', 9.8); it('mule0', 27206, 'left', 9.4, rot=70); folk(27200, 'left', 8.4, 3, 6)
    it('azib', 28376, 'left', 13, foot=False); [it('cairn', 28392 + 6 * k, 'left', 9.5 + k, scale=1 + .2 * k) for k in range(3)]; it('gens5', 28384, 'left', 9, rot=20)
    it('khaima', 30330, 'left', 15); it('mule1', 30346, 'left', 10, rot=60); it('mule2', 30351, 'left', 11.5, rot=20); line(30356, 'left', ('h5',), 12); folk(30342, 'left', 8.6, 3, 9)
    line(2446, 'left', ('7',), 16) if False else None
    line(17020, 'left', ('4', 'h5', '7', '0')); it('puits', 17076, 'left', 9.6); folk(17050, 'left', 8.2, 4, 20); it('mule2', 17070, 'left', 8.8, rot=60)
    line(16276, 'right', ('3', '1', '5')); folk(16300, 'right', 8.4, 3, 18); it('laine', 16322, 'right', 8.4)
    it('stall0', 22272, 'left', 8.6); it('stall1', 22279, 'left', 8.6); [it('ligne', 22290 + 8 * k, 'left', 8.8) for k in range(3)]; it('ammonite', 22318, 'left', 9.4, rot=16); folk(22290, 'left', 7.5, 5, 18)
    line(24010, 'right', ('h3', '4')); it('stall3', 24042, 'right', 8.6); [it('banc', 24012 + 3.3 * k, 'right', 7.5) for k in range(3)]; it('mule0', 24056, 'right', 9, rot=60); folk(24028, 'right', 7.7, 4, 14)
    # by the kasbahs: a low wall of earth, a well, people about their day
    for c, l in ((5290, 24), (13024, 25)):
        [it('mur', c + d, 'left', l - 8.5, foot=False) for d in (-14, -10, -6, 6, 10, 14)]; it('the', c + 9, 'left', l - 12); it('assis', c + 9, 'left', l - 12); it('mule0', c - 8, 'left', l - 11, rot=80); it('mule2', c - 4, 'left', l - 12.4, rot=100); folk(c, 'left', l - 13, 4, 9)
    # walls along the contour on the terraces nearest the road, so that the steps are steps
    from tichka import Road
    for x, y, rad in GREEN:
        z0 = ground_at(x, y); n = 0
        for lv in (-15, -10, -5, 0, 5, 10, 15, 20):
            gx, gy = ground_at(x + 12, y) - ground_at(x - 12, y), ground_at(x, y + 12) - ground_at(x, y - 12); L = math.hypot(gx, gy) or 1; ux, uy = gx / L, gy / L; t = lv / (L / 24 or 1)
            if abs(t) > rad * .8: continue
            for e in (-1, 1):
                a, b = x + ux * t, y + uy * t
                for _ in range(int(math.sqrt(max(0, (rad * .85) ** 2 - t * t)) / 4)):
                    for _ in range(3):      # (down or up the slope to this wall's own height)
                        hx, hy = (ground_at(a + 5, b) - ground_at(a - 5, b)) / 10, (ground_at(a, b + 5) - ground_at(a, b - 5)) / 10; g2 = hx * hx + hy * hy
                        if g2 < .006: break
                        d = (z0 + lv - ground_at(a, b)) / g2; a += hx * d * .7; b += hy * d * .7
                    if g2 < .006: break
                    k = math.sqrt(g2); vx, vy = -hy / k * e, hx / k * e; la, lo = W.ll(a, b); r = float(W.near(la, lo)[0])
                    if 13 < r < 210: it('murhaut', 0, 'left', 50, ll=[round(float(la), 6), round(float(lo), 6)], yaw=round(math.degrees(math.atan2(hx / k, -hy / k)), 0), foot=False, up=-.3); n += 1
                    a += vx * 4; b += vy * 4
    # ---- villages in steps on the slopes the road looks at, green terraces beside them
    for k, (x, y, n, km) in enumerate(DOUARS): print(f'  village seen from km {km}: {douar(x, y, n, k)} houses')
    S['vineTerraces'] = {'spots': [[*(round(float(v), 6) for v in W.ll(x, y)), r] for x, y, r in GREEN], 'topM': 1760, 'stepM': 2.5, 'leaf': '#66743a', 'leaf2': '#8a8748', 'wall': '#a98766', 'soil': '#9c7852'}
