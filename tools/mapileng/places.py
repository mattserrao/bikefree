"""What stands beside the road, as one street kit (scene "roadKit", models: street_kit.py): the towns, the hamlets with their walls, gates and maize, stalls and people, the white kerb blocks on the edge of the drop, the small finds."""
import math, random
import numpy as np
from . import layout, way

CAST = [f'nguoi{k}' for k in range(10)]


def apply(S, api):
    R = random.Random(23); items = []; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(lat, 2), **o})
    END = way.END; G = __import__('mapileng.land', fromlist=['Land']).Land()

    def folk(m, sd, lat, n, spread=7., face=None, deep=1.4):
        for _ in range(n): it(R.choice(CAST), m + R.uniform(-spread, spread), sd, lat + R.uniform(-deep / 2, deep / 2), rot=R.randrange(-80, 80) if face is None else face + R.randrange(-25, 25))

    def walls(a, b, sd, lat, kind='tuong', gaps=(), wave=.35):
        for k in range(int((b - a) / 3.86)):
            m = a + 3.86 * (k + .5)
            if any(p < m < q for p, q in gaps): continue
            it(kind, m, sd, lat + wave * math.sin(m / 17), face='road', foot=False)

    # ---- houses
    for k, (a, m, sd, lat, rot, _) in enumerate(layout.HOUSES): it(a, m, sd, lat + (.5 * ((k * 37 % 10) / 10 - .3) if a[:3] == 'pho' else 0), foot=False, **({'rot': rot} if rot else {}), **({'scale': (.95, 1.0, 1.06, .98, 1.03)[k * 3 % 5]} if a[:3] == 'pho' else {}))
    # ---- the towns' footways, from the asphalt's edge to the houses
    for a, b, lat in ((2, 716, 5.2), (20436, 21150, 5.25), (21150, way.END - 1, 5.25)):
        for k in range(int((b - a) / 4)): [it(f'le{(k * 7 + (sd > 0)) % 3}', a + 4 * k + 2, sd, lat, foot=False, y=round(way.ele(a + 4 * k + 2) + .07, 2)) for sd in (-1, 1)]
    if True:      # (the new town's houses stand further back: a second row of flags)
        for k in range(int((way.END - 20437) / 4)): [it(f'le{(k * 5 + (sd > 0)) % 3}', 20438 + 4 * k, sd, 8.7, foot=False, y=round(way.ele(20438 + 4 * k) + .11, 2)) for sd in (-1, 1)]
    for k in range(13): [it(f'le{(k * 3 + j) % 3}', 296 + 4 * k, 1, 8.7 + 3.5 * j, foot=False, y=round(way.ele(296 + 4 * k) + .11 + .04 * j, 2)) for j in range(2)]
    # ---- Đồng Văn: stalls before the houses, lanterns over the street, the market
    for m in range(272, 700, 34): it('day', m, 1, 0, face='along', up=6.6, foot=False)
    for k, m in enumerate((276, 283, 303, 311, 327, 335)): it(f'sap{k}', m, 1, 9.4)
    for k, (m, sd) in enumerate(((352, -1), (376, 1), (408, -1), (436, 1), (455, -1), (497, 1), (520, -1), (548, 1), (580, -1), (640, 1), (668, -1))): it(f'sap{(k * 3 + 1) % 8}', m, sd, 5.9, scale=.86)
    for m, sd in ((296, -1), (424, 1), (530, 1), (600, -1), (655, -1)): it('ngoi', m, sd, 6.4)
    [folk(m, sd, 5.7, 4, 12) for m in (252, 276) for sd in (-1, 1)]; folk(318, 1, 7.6, 12, 26); [folk(m, sd, 5.7, 3, 11) for m in range(360, 700, 48) for sd in (-1, 1)]; it('nong', 470, -1, 6.1); it('ga', 706, 1, 7.5); it('nghe', 716, -1, 8, rot=70)
    # ---- the country between: walls of broken limestone, posts where the bank falls, people on their way
    keep = [(m - layout.W[a] / 2 - 2, m + layout.W[a] / 2 + 2, sd) for a, m, sd, lat, _, _ in layout.HOUSES if lat < 20] + [(t['atM'] - t['w'] * .75, t['atM'] + t['w'] * .75, 1 if t['side'] > 0 else -1) for t in layout.towers() if abs(t['side']) < 34]
    keep += [(m - 3.4, m + 3.4, sd) for m, sd, _ in layout.LANES]
    clear = lambda m, sd: not any(a < m < b and s == sd for a, b, s in keep)
    for a, b in ((760, 8060), (15620, 20390)):
        for sd in (-1, 1):
            m = a + R.uniform(0, 80)
            while m < b - 60:
                L = R.uniform(46, 170)
                if R.random() < .62: walls(m, min(b, m + L), sd, R.choice((6.6, 6.9, 7.4)), R.choice(('tuong', 'tuong', 'tuong2')), [(p, q) for p, q, s in keep if s == sd] + [(m + L * .5, m + L * .5 + 5)])
                m += L + R.uniform(20, 120)
    for m, sd, lat, a, o in ((1310, -1, 9.5, 'cong', {}), (1341, -1, 9, 'rom', {}), (1378, 1, 9.6, 'gian', {}), (1412, -1, 9.5, 'trau1', {'rot': 80}), (2346, -1, 9.6, 'gian', {}), (2362, -1, 10, 'rom', {}), (3003, -1, 9.5, 'cong', {}), (3052, -1, 9.4, 'gian', {}), (3970, -1, 10, 'rom', {}), (4022, 1, 9, 'cong', {}), (4030, -1, 9.6, 'gian', {}), (4506, -1, 9.4, 'cong', {}), (4532, -1, 9.2, 'gian', {}), (4556, -1, 9.6, 'rom', {}), (4616, 1, 9.4, 'gian', {}), (4644, 1, 9.6, 'rom', {}), (4680, -1, 9.2, 'nong', {}), (4705, 1, 9.2, 'cong', {}), (4736, 1, 9.6, 'gian', {}), (5941, -1, 9, 'gian', {}), (7154, -1, 9.4, 'rom', {}),
                             (16166, -1, 9.2, 'cong', {}), (16211, -1, 9.4, 'gian', {}), (16234, -1, 9.5, 'rom', {}), (16259, -1, 9.2, 'gian', {}), (16286, -1, 9.6, 'rom', {}), (16176, 1, 9.2, 'cong', {}), (16202, 1, 9.4, 'rom', {}), (16250, 1, 9.4, 'gian', {}), (16275, 1, 9.4, 'nong', {}), (16324, 1, 9.4, 'gian', {}), (17042, 1, 9.4, 'gian', {}), (17752, 1, 9.4, 'gian', {}), (17732, 1, 9.6, 'rom', {}), (18533, 1, 9.4, 'gian', {}), (18558, 1, 9.6, 'rom', {}), (19274, 1, 9.4, 'gian', {}), (19893, 1, 9.4, 'cong', {}), (19918, 1, 9.4, 'gian', {}), (19946, 1, 9.6, 'rom', {})): it(a, m, sd, lat, **o)
    for m, sd, lat, n in ((1360, 1, 7, 3), (1770, -1, 6.4, 2), (2350, -1, 7.4, 2), (3030, -1, 7.4, 3), (3560, 1, 6.2, 2), (4000, -1, 7.4, 3), (4540, -1, 7.2, 5), (4640, 1, 7.4, 6), (4960, 1, 6.2, 2), (5560, -1, 6.4, 2), (5945, -1, 7.4, 2), (6620, -1, 6.2, 2), (7146, -1, 7.4, 2), (15800, 1, 6.2, 2), (16200, -1, 7.4, 6), (16250, 1, 7.4, 6), (16300, -1, 7.4, 4), (17046, 1, 7.4, 2), (17740, 1, 7.4, 3), (18550, 1, 7.4, 4), (19270, 1, 7.4, 2), (19920, 1, 7.4, 5)): folk(m, sd, lat, n, 12)
    for m, sd, lat in ((4560, -1, 8.4), (4650, 1, 8.6), (16228, -1, 8.2), (16262, 1, 8.2), (18540, 1, 8.4), (19925, 1, 8.4)): it('ga', m, sd, lat); it('lon', m + 18, sd, lat + .6)
    for m, sd, lat, k in ((2840, 1, 9, 0), (5480, 1, 9, 1), (6260, -1, 9, 2), (15640, 1, 9.6, 0), (17560, -1, 9, 2), (19380, 1, 10, 1)): [it(f'de{(k + j) % 4}', m + 3.1 * j, sd, lat + (j * 5 % 4) * .9, rot=57 * j) for j in range(5)]
    # ---- the finds: a man asleep on his buffalo; goats on a rock over the ledge; the road builders' stone; boats far below
    it('trau', 17905, 1, 8.6, rot=-20, scale=1.25); it('trau2', 17918, 1, 13, rot=50); it('trau1', 17930, 1, 10.5, rot=140); [it(f'trau{1 + k % 2}', m, sd, l, rot=60 * k) for k, (m, sd, l) in enumerate(((15930, 1, 12), (15943, 1, 15), (18860, 1, 13), (18872, 1, 10), (20210, 1, 12)))]
    it('khoan', 8252, -1, 15.5, scale=1.15, rot=-18, foot=False); folk(8246, -1, 8.4, 4, 5)
    from .ground import course
    C, lev = course(); [items.append({'asset': f'thuyen{k % 3}', 'll': list(way.latlon(C[j][0] + o, C[j][1])), 'yaw': round(math.degrees(math.atan2(C[j + 3][0] - C[j][0], C[j + 3][1] - C[j][1])) + 90, 1), 'y': round(float(lev[j]) - 1.75, 2), 'scale': 1.9, 'foot': False}) for k, (j, o) in enumerate(((196, 6), (232, -10), (262, 8), (292, -6), (322, 10), (356, -8), (396, 5)))]
    # ---- the edge of the drop: whitewashed kerb blocks, three and a gap; posts elsewhere where the bank falls away
    from .ledge import ON
    tea = [(m - 16, m + 16, sd) for m, sd in layout.TEA]
    for k in range(int((ON[1] - ON[0] - 20) / 2.75)):
        m = ON[0] + 10 + 2.75 * k
        if k % 5 == 4: continue
        for sd in (-1,):
            if G.over(m, sd * 11) < -3.2 and G.over(m, sd * 15) < -5 and not any(a < m < b and s == sd for a, b, s in tea): it('khoi', m, sd, 3.55, foot=False, y=round(way.ele(m) - .04, 2))
    for m in range(1500, 20300, 4):
        if ON[0] - 6 < m < ON[1] + 6: continue
        for sd in (-1, 1):
            if G.over(m, sd * 13) < -2.6 and clear(m, sd): it('coc', m, sd, 4.9, foot=False)
    # ---- the foot of the cliff: a gutter and a low wall of laid stone, higher and lower by turns, open at the lay-bys and under the falls
    from .looks import layby
    free = [(a - 1, b + 1) for a, b in layby()] + [(10772, 10852), (9074, 9096), (14468, 14492)]; m = ON[0] + 16.
    while m < ON[1] - 16:
        (x0, z0), (x1, z1) = way.plan(m, 3.85), way.plan(m + 1, 3.85); step = 3.98 / max(.35, min(1.9, math.hypot(x1 - x0, z1 - z0))); c = m + step / 2
        if not any(a < c < b for a, b in free):
            v = math.sin(c / 61) + .7 * math.sin(c / 23 + 1); (xa, za), (xb, zb) = way.plan(m, 3.85), way.plan(m + step, 3.85); items.append({'asset': f'ran{0 if v > .55 else 1 if v > -.5 else 2}', 'll': list(way.latlon((xa + xb) / 2, (za + zb) / 2)), 'yaw': round(math.degrees(math.atan2(-(zb - za), xb - xa)), 1), 'foot': False, 'y': round(way.ele(c) + .05, 2), 'lean': round((way.ele(c + 3) - way.ele(c - 3)) / 6, 4)})
        m += step
    for m in range(9764, 10330, 14): it('co', m, -1, 4.35, y=round(way.ele(m) - .1, 2), rot=(m * 7) % 40 - 20)
    # ---- village lanes
    for q in layout.LANES:
        P = layout.lane(*q); end_ = float(G.h(*P[4])[0]) + .12 - way.ele(q[0])      # (its first 16 m are one ramp from the road down or up to the land)
        for k, ((x0, z0), (x1, z1)) in enumerate(zip(P, P[1:])): items.append({'asset': 'loi', 'll': list(way.latlon((x0 + x1) / 2, (z0 + z1) / 2)), 'yaw': round(math.degrees(math.atan2(-(z1 - z0), x1 - x0)), 1), **({'y': round(way.ele(q[0]) - .10 + end_ * (k + .5) / 4, 2), 'lean': round(end_ / 16, 3)} if k < 4 else {'up': .14}), 'foot': False})
    # ---- the first thing seen of each town: a climber in flower over the blind end walls
    it('leo', 20439.6, -1, 15.2, face='along', rot=180, foot=False); it('leo', 20439.6, 1, 15.2, face='along', rot=180, foot=False)
    for k, (m, sd, l) in enumerate(((20508, 1, 15.2), (20668, 1, 15.2), (20778, 1, 15.2), (20584, -1, 15.2), (20708, -1, 15.2), (20870, -1, 15.2), (346, 1, 13.2), (203, -1, 13.2), (477, 1, 13.2), (566, -1, 13.2))): it('leo', m - .2, sd, l, face='along', rot=180, foot=False, scale=(.92, .8, 1.0)[k % 3])
    # ---- tea over the gorge
    for m, sd in layout.TEA:
        it('dai', m, sd, 4.9, face='away', foot=False, y=round(way.ele(m) - .05, 2)); it('ngoi', m + 1.5, sd, 8.2, y=round(way.ele(m), 2)); [it(CAST[(k * 3 + int(m)) % 10], m - 3.6 + 1.9 * k, sd, 9.2, face='away', y=round(way.ele(m), 2), rot=15 * k - 20) for k in range(4)]
    # ---- the lay-bys of the ledge: a stall, a table, people who have stopped to look, their motorbikes
    for k, (m, stall) in enumerate(((11362, True), (12296, False), (13592, True), (14072, True), (12992, True), (9142, False))):
        if stall: it(('sap3', 'sap6', 'sap0')[k % 3], m + 3, 1, 9.6, y=round(way.ele(m + 3) - .1, 2)); it('ngoi', m - 4, 1, 8.8, y=round(way.ele(m - 4) - .1, 2))
        [it(CAST[(k * 3 + q) % 10], m + 14 + 1.7 * q, -1, 4.6, face='away', y=round(way.ele(m + 14), 2), rot=20 * q - 30) for q in range(4)]
    # ---- Mèo Vạc: the market street
    it('congcho', 21150, 1, 0, face='along', rot=180, foot=False, y=round(way.ele(21150) - .1, 2), scale=1.12)
    for m in range(20462, 21140, 52): folk(m, -1, 6.8, 2, 14); folk(m + 20, 1, 6.8, 2, 14)
    for k, (m, sd) in enumerate(((20572, -1), (20654, 1), (20856, -1), (20943, 1))): it(f'sap{k * 2 % 8}', m - 3, sd, 9.4); it(f'sap{(k * 2 + 3) % 8}', m + 3, sd, 9.4); it('ngoi', m, sd, 7.4)
    k = 0
    for m in range(21170, 21640, 8):
        for sd in (-1, 1): k += 1; it('sapden' if k % 7 == 3 else f'sap{(k * 5) % 8}', m + (4 if sd > 0 else 0), sd, 9.0 if m > 21180 else 7.6)
    for m in range(21176, 21640, 26): it('day', m, 1, 0, face='along', up=7.0, foot=False)
    # ---- the market place behind the finish: the road runs into it, its hall across the end, stalls round it
    def sq(a, ahead, right, turn=0, **o):
        j = way.idx(way.END - 2); x, z = way.plan(way.END - 2, right); x += way.FX[j] * ahead; z += way.FZ[j] * ahead; h = way.head(way.END - 2); items.append({'asset': a, 'll': list(way.latlon(x, z)), 'yaw': round((-h + turn) % 360, 1), 'y': round(way.ele(way.END) + o.pop('up', 0), 2), 'foot': False, **o})
    for i in range(-9, 10):
        for j in range(2, 21): sq(f'le{(i * 3 + j * 5) % 3}', 3.45 * j - 2, 4.0 * i, 180)
    sq('cho', 62, 0, 180); sq('congcho', 24, 0, 180, scale=1.25)
    for k, (a, r) in enumerate(((30, -15), (37, -15), (44, -15), (51, -15), (30, 15), (37, 15), (44, 15), (51, 15))): sq(('sapden' if k % 3 == 0 else f'sap{(k * 3) % 8}'), a, r, 90 if r > 0 else -90)
    for k, (a, r) in enumerate(((16, -20), (16, 20), (10, -28), (10, 28), (36, -33), (36, 33), (50, -33), (50, 33))): sq(f'pho{k % 6}' if k < 4 else f'ong{k % 6}', a, r, 90 if r > 0 else -90)
    for k in range(26): sq(CAST[(k * 7) % 10], R.uniform(26, 56), R.uniform(-11, 11), R.randrange(360), up=.08)
    for a, r in ((34, -7), (42, 7), (50, -5)): sq('ngoi', a, r, 40, up=.08)
    for a in (33, 46): sq('day', a, 0, 180, up=6.6)
    items.sort(key=lambda q: q['asset'][:2] != 'le')      # (the footways first: the things are set down on the drawn ground in this order)
    # the towns' flags lie in one plane with their street; who and what stands on them stands on top
    for q in items:
        m, lat = q.get('atM'), q.get('lat', 0)
        if m is None or not (m < 716 or m > 20436): continue
        if q['asset'][:2] == 'le' and 'y' in q: q['lean'] = round((1 if q['side'] == 'right' else -1) * (way.ele(min(END, m + 6)) - way.ele(max(0, m - 6))) / (min(END, m + 6) - max(0, m - 6)), 4)
        elif 'y' not in q and 'up' not in q and 3.6 < lat < (15.6 if 294 < m < 346 and q['side'] == 'right' else 6.9 if m < 716 else 10.4) and q['asset'][:3] not in ('pho', 'ong', 'cho', 'nha', 'coc', 'tuo'): q['y'] = round(way.ele(m) + (.15 if lat < 6.95 else .18), 2)
    S['roadKit'] = {'kit': 'models/mapileng/street.json', 'items': items, 'lie': {'tuong': 4, 'tuong2': 4, 'le0': 4, 'le1': 4, 'le2': 4, 'loi': 4}, 'bare': [[m, sd * (lat + 1), 6.5] for a, m, sd, lat, _, _ in layout.HOUSES if 760 < m < 20380 and lat < 20] + [[m, sd * l, r] for m in range(0, 724, 4) for sd in (-1, 1) for l, r in ((4.6, 3.2), (9, 4.5))] + [[m, sd * l, r] for m in range(20436, int(END), 4) for sd in (-1, 1) for l, r in ((4.8, 3.2), (10, 5.5))]}
    S['place'] = [q for q in S['place'] if q['asset'] == 'vk_moc']; put = api['at']; S['place'] += put('vk_xemay5', (150, 'left', 6.4), (640, 'right', 6.4), (20720, 'left', 7), (21040, 'right', 7), (11346, 'right', 9), (12312, 'right', 8.6), (13578, 'right', 9), (14084, 'right', 8), clear=1)
    S['company'] = 4
    # the map's own houses: out where the street, the seats and the fields are, and the great white blocks everywhere
    S['places']['none'] = none(); S['homes']['villages'] = []; S['homes']['fields'] = []; S['homes']['map'] = True


def none():
    """circles without map houses: along the two towns and round every seat; and each big block of flats, wherever it stands"""
    import gzip, json, os, struct, subprocess
    out = [[*way.at(m), 62] for m in range(0, 760, 50)] + [[*way.at(m), 66] for m in range(20400, int(way.END), 50)] + [[*way.at(way.END), 110]] + [[*way.at(m, sd * lat), 26] for a, m, sd, lat, _, _ in layout.HOUSES if 760 < m < 20380] + [[*way.at(m), 30] for m in range(760, 20400, 25)]
    f = os.path.join(way.ROOT, 'tools/mapileng/blocks.json'); return out + json.load(open(f))
