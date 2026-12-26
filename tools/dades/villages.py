"""Where people live and trade: hamlets beside the road, kasbahs near and on the far bank, villages in steps at the foot of the hills; houses, shops, animals and people are Tichka's (models/tichka/street.json), kasbahs and finds the Dadès's own."""
import math
from . import plan as P, way as W
WIDE = (8.6, 7.0, 10.0, 7.8, 10.8, 7.4, 9.2, 6.4); SHOP = (8.0, 7.4, 8.8, 9.6, 7.6, 6.8, 8.2); sg = lambda s: -1 if s == 'left' else 1
# kasbahs: model, metre, metres right (− left) of the road's middle, turned
KASBAHS = [('kasa', 1905, 92, 10), ('kasc', 2700, 86, -20), ('kasb', 3440, -17, 4), ('kasruine', 4010, 84, 14), ('kasb', 4640, 96, -12), ('kasc', 5392, -16, -6), ('kasa', 5920, 82, 0), ('kasb', 6640, 92, 18), ('kasa', 7845, 21, -8), ('kasc', 7990, 25, 10), ('kasb', 9305, 20, -6), ('kasb', 10275, 16, 6), ('kasruine', 11066, -16, -8), ('kasc', 12292, -17, 8), ('kasb', 13040, -18, -4), ('kasa', 14800, -17, 0),
           ('kasb', 15060, 96, 8), ('kasc', 15330, 108, -14), ('kasruine', 16326, -16, 6), ('kasa', 18100, -17, -8), ('kasb', 18020, 72, 8), ('kasc', 18150, 84, -10), ('kasc', 18692, -16, 6), ('kasa', 19330, 78, -10), ('kasruine', 19990, 76, 12), ('cigognes', 20304, -13, 0), ('kasb', 20880, -18, -5), ('kasa', 21150, 82, 14), ('kasc', 21920, -16, 0), ('kasa', 22762, -18, 6), ('kasb', 23180, 88, -16),
           ('kasruine', 23690, -15, -8), ('kasc', 23950, 82, 10), ('kasb', 24552, -18, 8), ('kasa', 24420, 86, -12), ('kasc', 25070, 17, -4)]
# villages on the far bank: metre, metres right, houses
DOUARS = [(2250, 116, 12), (3130, 112, 10), (4330, 112, 14), (5040, 104, 9), (6230, 112, 12), (6880, 118, 9), (15210, 124, 14), (18330, 100, 10), (19130, 102, 11), (19720, 100, 9), (20450, 98, 12), (21020, 104, 8), (22080, 104, 12), (22620, 106, 10), (23420, 104, 10), (24180, 104, 13), (8300, 96, 10), (9640, 92, 12), (10640, 96, 12), (13680, 92, 12)]
# hamlets by the road, one after another along the level places of the hill's side: houses and shops, then what makes each its own
ROWS = [(), (), ('5', 'h3', '1'), ('h1', '7'), ('0', 'h3', '4', 'h0'), (), ('3', 'h5', '6', '1'), (), ('h4', '0', 'h2', '7'), ('5', 'h1', '3'), ('7', '4', 'h3', '2', 'h0', '6'), ('1', 'h6', '5'), ('0', '3', 'h2'), ('h5', '4', 'h1', '2'), (), ('6', 'h0', '7'), (), (), ('h3', '0'), ('5', 'h4'), (), (), ('4', 'h2'), (), ('h6', '3'), ('7', 'h5'), ('h0', '1', 'h3', '4', 'h1'), (), (), ('h2', '6', '1'), ('3', 'h4', '0'),
        (), (), ('h1', '5', '7'), (), ('6', 'h0'), ('4', 'h5', '1'), (), ('0', 'h3', '2')]


def apply(S, api):
    R = api['R']; items = S['roadKit']['items']; it = lambda a, m, s, lat, **o: items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})

    def line(a, s, what, lat=11.5, gap=(1.2, 3.4)):      # side by side from metre a on, by the length of their own line
        m, last = a, None
        for q in what:
            w = SHOP[int(q[1])] if q[0] == 'h' else WIDE[int(q)]; l = lat + (R.uniform(0, 1.6) if q[0] != 'h' else 0); c = m + w / 2; need = last and (last[2] + w) / 2 + R.uniform(*gap)
            while last and math.dist(W.pos(c, sg(s) * l), last[:2]) < need: c += .5
            it(f'hanut{q[1]}' if q[0] == 'h' else f'dar{q}', c, s, l, rot=0 if q[0] == 'h' else R.randrange(-5, 6), foot=False); last = (*W.pos(c, sg(s) * l), w); m = c + w / 2 + gap[0]
        return m

    def folk(m, s, lat, n, spread=7):
        for _ in range(n): it(f'gens{R.randrange(8)}', m + R.uniform(-spread, spread), s, lat + R.uniform(-.6, 1.6), rot=R.randrange(-70, 70))

    def tea(m, s, lat): it('the', m, s, lat); it('assis', m, s, lat, rot=180)

    def douar(m, right, n, seed):
        """a village at the foot of the far hills: rows of houses along the contour, a tower among them, no two nearer than 9 m"""
        cx, cy = W.pos(m, right); h0 = math.radians(W.head(m)); fx, fy = math.sin(h0), math.cos(h0); rx, ry = fy, -fx; done = []
        for r in range(4):
            for q in (0, 1, -1, 2, -2, 3, -3):
                if len(done) >= n: break
                a, b = q * 11.2 + (r % 2) * 5.4 + R.uniform(-1.4, 1.4), r * 12 + R.uniform(-1.2, 1.2); x, y = cx + fx * a + rx * b, cy + fy * a + ry * b; near = float(W.near(x, y)[0]); d, half, _ = (float(v) for v in P.river(x, y)); h = [W.ground(x + p, y + o) for p, o in ((-4.5, 0), (4.5, 0), (0, -4.5), (0, 4.5))]
                if near < 26 or d < half + 9 or max(h) - min(h) > 6.5 or any(math.hypot(x - p, y - o) < 9.4 for p, o in done + KS): continue
                done.append((x, y)); it('cigognes' if False else f'dar{(3, 0, 5, 2, 7, 1, 6, 4)[(len(done) * 3 + seed) % 8]}', m, 'right', 50, ll=W.ll7(x, y), yaw=round(math.degrees(math.atan2(rx, -ry)) + R.uniform(-9, 9), 1), foot=False, up=round((max(h) - min(h)) * .2, 2))
        return len(done)

    KS = [W.pos(m, r) for _, m, r, _ in KASBAHS]
    for a, m, r, rot in KASBAHS:
        x, y = W.pos(m, r); s = 'right' if r > 0 else 'left'; it(a, m, s, abs(r), rot=rot, foot=False, scale=1.0 if abs(r) < 40 else 1.15)
        if abs(r) < 30: [it('murette', m + d, s, abs(r) - 7.6, foot=False, up=-.1) for d in (-14, -10, -6, 6, 10, 14)]; it(f'mule{R.randrange(5)}', m - 8, s, abs(r) - 5.6, rot=R.randrange(60, 120)); folk(m + 4, s, abs(r) - 6, 3, 8)
    n = [douar(m, r, k, i) for i, (m, r, k) in enumerate(DOUARS)]; print('  houses in the villages across the river:', n)
    # ---- by the road
    L = [b for b in P.BENCHES if b[2] == 'left']; at = {}
    for (a, b, s, r1, up), what in zip(L, ROWS):
        at[a] = (a, b); free = b - a; taken = any(k[2] < 0 and a - 2 < k[1] < b + 2 for k in KASBAHS)
        if what: e = line(a + 3 if not taken or free > 110 else a + 3, s, what if not taken else what[:1]); 
        if not taken or free > 110: folk((a + b) / 2, s, 8.6, 4, free / 3)
    # ---- Boumalne goes on past its old street: a market on both sides, the mosque, houses that thin out towards the river
    line(200, 'left', ('h1', 'h5', '3', 'h2', 'h0', '6', 'h3', '4', 'h4', '1', '7', 'h6', '5', '0'), 10.4); line(200, 'right', ('h4', 'h0', '2', 'h6', 'h3', '1', 'h2'), 10.4); it('mosquee', 306, 'right', 13, foot=False); line(322, 'right', ('h5', '4', 'h1', '0', 'h3', '7', '3', 'h2'), 10.4)
    line(352, 'left', ('2', 'h1', '7', 'h5', '4', 'h3', '1', 'h2', '6'), 10.8); line(436, 'right', ('6', 'h2', '1'), 10.8); line(642, 'left', ('h3', '1', '7', 'h5', '2', 'h2', '5', '1'), 11.8); line(668, 'right', ('3', 'h2', '6', '2', 'h5', '4', '0', '7'), 11.8)
    line(566, 'left', ('h2', '3', '6', 'h1', '0', '4'), 11.5); line(606, 'right', ('5', 'h4', '1', '7', 'h0'), 11.5); [it('banc', 250 + 3.4 * i, 'left', 7.4) for i in range(5)]; tea(292, 'left', 7.8); it('potrow', 356, 'right', 7.6); it('potrow', 360.4, 'right', 7.6); [it(f'stall{(0, 2, 3, 1)[i]}', 398 + 8 * i, 'right', 7.9) for i in range(4)]; it('mule0', 440, 'left', 7.8, rot=70); folk(260, 'left', 7.6, 9, 60); folk(400, 'left', 7.6, 8, 60); folk(260, 'right', 7.6, 7, 60); folk(410, 'right', 7.0, 8, 50); folk(660, 'left', 8.4, 5, 70); folk(690, 'right', 8.4, 5, 70)
    def deco(a, k):
        a, b = at[a]; m = b - 26
        if k == 'potier': it('four', m, 'left', 13.5); [it('potrow', a + 6 + 4.3 * i, 'left', 8.0) for i in range(5)]
        if k == 'tapis': [it('ligne', m + 8 * i, 'left', 8.8) for i in range(3)]
        if k == 'laine': [it('laine', m + 7 * i, 'left', 8.6) for i in range(3)]
        if k == 'the': tea(m + 6, 'left', 8.2); [it('banc', m + 11 + 3.4 * i, 'left', 7.8) for i in range(3)]
        if k == 'ruches': [it('ruche', m + 9 * i, 'left', 9 + 3.4 * j) for i in range(3) for j in range(2)]
        if k == 'puits': it('puits', m + 8, 'left', 9.6); it('mule0', m + 14, 'left', 9.4, rot=60)
        if k == 'stalls': it('stall3', m, 'left', 8.6); it('stall1', m + 7.4, 'left', 8.6); it('stall0', m + 15, 'left', 8.6)
        if k == 'aire': it('aire', m + 4, 'left', 16); it('mule3', m, 'left', 14.5, rot=70); it('mule0', m + 8, 'left', 17.8, rot=250); it('gens7', m + 10, 'left', 12.8, rot=200)
        if k == 'tente': it('khaima', m, 'left', 15); tea(m + 11, 'left', 10); it('mule3', m + 16, 'left', 10.5, rot=40)
    for a, k in ((1480, 'puits'), (2150, 'potier'), (3380, 'laine'), (4300, 'the'), (5340, 'tapis'), (6200, 'stalls'), (7020, 'ruches'), (7760, 'the'), (8560, 'tapis'), (9900, 'aire'), (10180, 'stalls'), (11020, 'puits'), (11600, 'potier'), (12240, 'the'), (12960, 'laine'), (13620, 'tapis'), (14180, 'tente'), (15660, 'the'), (16280, 'puits'), (16880, 'stalls'), (17180, 'tapis'), (18640, 'aire'), (19140, 'potier'), (19640, 'the'), (20820, 'tapis'), (21360, 'ruches'), (21880, 'puits'), (22620, 'stalls'), (23160, 'the'), (24100, 'laine'), (24500, 'tapis')):
        if a in at: deco(a, k)
    # ---- Aït Youl, Imdiazen, Aït Oudinar: both sides of the road
    line(8030, 'right', ('h2', '3'), 12); it('mosquee', 7794, 'right', 15, foot=False); folk(7900, 'right', 9, 8, 80); line(10186, 'right', ('h6', '5', 'h1'), 13); line(10306, 'right', ('4', 'h3', '1'), 13); folk(10270, 'right', 9.4, 7, 60)
    line(25006, 'right', ('h0', '3', 'h5'), 11.5); line(25346, 'right', ('5', 'h4', '1', 'h2'), 12); [it('banc', 25350 + 3.4 * i, 'right', 8) for i in range(4)]; folk(25390, 'right', 8.6, 6, 36); line(25786, 'right', ('h3', '0', 'h1'), 12); it('stall2', 25834, 'right', 8.8); it('stall0', 25842, 'right', 8.8); folk(25830, 'right', 8.4, 5, 26); it('mosquee', 22690, 'left', 15, foot=False)
    # ---- small finds
    it('passerelle', 6060, 'right', P.side(6060, P.LOWER, 1) + 0, y=0, face='along') if False else None
    for m, r in ((4860, None), (19560, None), (22480, None)):
        x, y, lev, yaw = over(m); it('passerelle', m, 'right', 30, ll=W.ll7(x, y), yaw=yaw, y=round(lev + 1.7, 2), foot=False)
    x, y, lev, yaw = over(5180, 9.6); it('laveuses', 5180, 'right', 30, ll=W.ll7(x, y), yaw=yaw + 90, foot=False, scale=1.45); x, y, lev, yaw = over(19440, 8.6); it('pecheur', 19440, 'right', 20, ll=W.ll7(x, y), yaw=yaw + 90, foot=False, scale=1.9)
    x, y, lev, yaw = over(21060, 9.6); it('laveuses', 21060, 'right', 30, ll=W.ll7(x, y), yaw=yaw + 90, foot=False, scale=1.45)
    for m, s, l in ((3620, 'left', 7.4), (13350, 'right', 7.4), (20160, 'left', 7.4), (24340, 'left', 7.4)): it('ane', m, s, l, face='along', rot=180 if m == 13350 else 0, scale=1.15)
    for m, s, k in ((12700, 'left', 4), (15820, 'left', 5), (21900, 'left', 3), (6380, 'left', 4)): it('gens1', m + 4 * k, s, 7.6, face='along'); [it(f'mule{(0, 1, 2, 4, 1)[i]}', m + 3.9 * i, s, 7.8 + .3 * (i % 2), face='along') for i in range(k)]
    for m, s, l, k in ((9080, 'left', 12, 22), (12830, 'left', 13, 26), (14060, 'left', 11, 24), (16700, 'right', 11, 16), (17080, 'left', 12, 20), (11840, 'left', 12, 24), (13560, 'left', 12, 20), (16080, 'right', 10, 18)):      # flocks where the land is bare
        near = []
        for i in range(k):      # (each with ground of its own, or they run into one dark heap)
            for _ in range(40):
                u, v = R.uniform(-20, 20), R.uniform(0, 14)
                if all(math.hypot(u - c, v - d) > 2.5 for c, d in near): break
            near.append((u, v)); it(('mouton0', 'mouton0', 'mouton1', 'mouton0', 'chevre1', 'mouton0', 'mouton2')[i % 7], m + u, s, l + v, rot=R.randrange(360), scale=round(R.uniform(1.15, 1.4), 2))
        it('gens5', m + 13, s, l - 1.6, rot=R.randrange(-40, 40))
    it('arganier', 14440, 'left', 13, scale=1.4)
    it('tapis', 9585, 'left', 6.5, foot=False, up=.5); it('stall1', 9602, 'left', 7.4); folk(9600, 'left', 6.9, 2, 3); it('tapis', 14055, 'right', 6.5, foot=False, up=.5)
    # ---- one thing of size more on every stretch that had none: a rock by the road, a lone tower, a tent, a goat tree, a threshing floor
    BUSY = [(a, b) for a, b, *_ in P.BENCHES] + [(m - 14, m + 14) for _, m, r, _ in KASBAHS if abs(r) < 30]; kinds = ('bancb', 'tour', 'banca', 'bance', 'bancc', 'tente', 'bancd', 'ruine', 'banca', 'puits')
    for i, m in enumerate(range(840, 25900, 172)):
        s = 'left' if m < P.BRIDGE else 'right'
        if any(a - 26 < m < b + 26 for a, b in BUSY) or any(a - 12 < m < b + 12 and q == s for a, b, q in P.ROCK): continue
        h = [W.beside(m + d, sg(s) * l) for d in (-7, 7) for l in (10, 22)]; steep = max(h) - min(h); k = kinds[i * 3 % 10]
        if steep > 5 and not k.startswith('banc'): k = ('bancb', 'bancc', 'banca')[i % 3]
        if k.startswith('banc'): c = round(R.uniform(.95, 1.35), 2); S['place'].append(api['put'](f'dd_{k}_vrachosbeds', m, s, round(8.6 + 5.2 * c, 1), rot=R.randrange(-14, 15), scale=c, clearM=5, unlessBuilt=0)); [it(f'roc{j}', m + (-1) ** j * (6 + 3 * j) * c, s, 9 + j, scale=(1.4, .9, .6)[j], rot=70 * j + i * 31, up=-.3) for j in range(3)]
        if k == 'tour': it('tour', m, s, 14, rot=R.randrange(-14, 15), foot=False); folk(m + 6, s, 9, 2, 4)
        if k == 'ruine': it('kasruine', m, s, 15, rot=R.randrange(-14, 15), foot=False, scale=.85)
        if k == 'arganier': it('arganier', m, s, 12.5, scale=1.4); it('gens5', m + 9, s, 9, rot=30)
        if k == 'tente': it('khaima', m, s, 14.5, rot=R.randrange(-12, 13)); tea(m + 9, s, 9.6); it('mule3', m - 10, s, 11, rot=60)
        if k == 'puits': it('puits', m, s, 10); it('mule0', m + 5, s, 9.6, rot=70); [it(f'mouton{j % 3}', m - 4 - 2 * j, s, 10 + (j * 3) % 5, rot=80 * j) for j in range(6)]
    # ---- the people: long coats, headscarves, turbans; in the race too
    from tichka.land import LOOK
    S['raceDay'].update(look=LOOK, mild=True, ownLook=True, trousers=True, hats=.12, tops=LOOK['shirts'] + ['#e8d8b8', '#f4f2ea', '#8a6a4a', '#6a4a36']); S['people'] = {'region': 'maghreb', 'tempC': 21}


def tidy(S):
    """no rock stands in another, in a house, a tent or a terrace wall"""
    I = [(*W.pos(q['atM'], sg(q['side']) * q['lat']), 13 if q['asset'].startswith(('kas', 'mosq')) else 8.5 if q['asset'].startswith(('dar', 'han', 'tour', 'kha', 'arg', 'sta', 'aire', 'cig')) else 3.5) for q in S['roadKit']['items'] if 'll' not in q and q['asset'].startswith(('kas', 'mosq', 'dar', 'han', 'tour', 'kha', 'arg', 'sta', 'aire', 'cig', 'mur', 'tapis', 'ane', 'pot', 'ligne', 'laine', 'the', 'ruche'))]; I += [(*W.pos(m, sg(r['sides']) * r['lateralM']), 4) for r in S['treeRows'] if r.get('sides') == 'left' for m in range(r['fromM'], r['toM'], 9)]; out, had = [], []
    for p in S['place']:
        if 'vrachos' in p['asset'] and 'atM' in p:
            L = {'a': 8.5, 'b': 12.5, 'c': 5.2, 'd': 14.5, 'e': 4.2}[p['asset'][7]] * p.get('scale', 1); x, y = W.pos(p['atM'], sg(p['side']) * p['lateralM'])
            if any(math.hypot(x - a, y - b) < c + L * .85 for a, b, c in I + had) or any(a - L - 4 < p['atM'] < b + L + 4 and s == p['side'] for a, b, s in P.ROCK): continue
            had.append((x, y, L * .85))
        out.append(p)
    print('  rocks left out:', len(S['place']) - len(out)); S['place'][:] = out


def pinned(S):
    """everything of size gets its place on the map, so that the measuring tools count it (tools/polish/ride_check.mjs)"""
    for q in S['roadKit']['items']:
        if q['asset'].startswith(('kas', 'dar', 'hanut', 'mosquee', 'dalle', 'tour', 'cigognes', 'arganier', 'khaima', 'cafe', 'stall')) and 'll' not in q and 'face' not in q:
            s = sg(q['side']); h = math.radians(W.head(q['atM'])); fx, fz = math.sin(h), -math.cos(h); nx, nz = fz * s, -fx * s; q['ll'] = list(W.at(q['atM'], s * q['lat'])); q['yaw'] = round(math.degrees(math.atan2(-nx, -nz)) + q.pop('rot', 0), 1)


def over(m, d=0.):
    """the river beside metre m: x, y (d metres from its middle, − towards the road), its height, the yaw of a thing whose length lies across the water"""
    import numpy as np
    from .plan import rivers
    px, py = W.pos(m, 30); r = min(rivers(), key=lambda r: np.hypot(r[:, 0] - px, r[:, 1] - py).min()); i = int(np.hypot(r[:, 0] - px, r[:, 1] - py).argmin()); i = min(max(i, 1), len(r) - 2); t = r[i + 1, :2] - r[i - 1, :2]; t /= np.hypot(*t); nx, ny = t[1], -t[0]
    if (nx * (px - W.pos(m)[0]) + ny * (py - W.pos(m)[1])) < 0: nx, ny = -nx, -ny
    return float(r[i, 0] + nx * d), float(r[i, 1] + ny * d), float(r[i, 3]), round(math.degrees(math.atan2(ny, nx)), 1)
