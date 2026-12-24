"""[athens treatment, 24 Dec 2026] The city's streets and who is in them: lamps, the planted strip, traffic that stands (owner, 24 Dec: "Standing only"): queues at red on the far carriageway, cars at the kerb, a rank of yellow taxis; people out for the
race; kiosks, cafés, shelters; the finds; torches down the last street, the flame in the stadium."""
import math
import numpy as np
from athens import RODE, lap
from athens.country import YARDS
from athens.road import CROSS, FAR, MESO, OPEN, WALK, at, divided, kerb, walk

PAINT = ['#eeece6', '#eeece6', '#b9bec0', '#8d9aa3', '#23272b', '#23272b', '#a8322c', '#2f4f78', '#5f6b5c', '#d8d2c2']; TAXI = '#f0b41e'
METRO = [(32700, 1), (34160, 1), (35240, -1), (36360, 1), (37420, 1), (39120, 1), (40060, 1), (40670, -1)]


def apply(S, api):
    M = lap(); T = S['street']; items, every, fences = T['items'], T['every'], T['fences']; name = {1: 'right', -1: 'left'}; END = api['END']; R = api['R']
    streets = S['avenue']['streets']; busy = {1: [], -1: []}; TORCH = (41286, 41716)
    mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in streets); cross = lambda s, pad: any(abs(c - s) < pad for c in CROSS)
    free = lambda s, sd, r: not mouth(s, sd, r + 1.5) and not cross(s, r + 2.6) and not any(abs(a - s) < r + b for a, b in busy[sd])
    def it(a, s, lat, r=.6, **o): items.append({'asset': a, 'atM': round(s, 1), 'side': name[1 if lat > 0 else -1], 'lat': round(abs(lat), 2), 'r': .5, **o}); busy[1 if lat > 0 else -1].append((s, r))
    def find(s, sd, r, reach=16):      # the nearest free place to s
        return next((s + d for k in range(0, reach) for d in (k, -k) if free(s + d, sd, r)), None)
    crowd = [(q['fromM'] - 6, q['toM'] + 6) for q in S['raceDay']['crowd'] if q['fromM'] > 29000 and q['perM'] >= .2]; quiet = lambda s: not any(a < s < b for a, b in crowd); openly = lambda s, sd: any(a - 4 < s < b + 4 and d == sd for a, b, d in OPEN)
    # ---- the underground's stairs, kiosks, shelters first: they need the room
    for s, sd in METRO:
        p = find(s, sd, 4, 40); p and it('metro', p, sd * (kerb(p, sd) + (walk(p, sd) if not (sd < 0 and divided(p)) else WALK[0] - kerb(p, sd) + 2.2) - (1.9 if not (sd < 0 and divided(p)) else 0)), 4, face='along')
    for k, s in enumerate(range(29160, 41200, 430)):
        sd = 1 if divided(s) or k % 2 else -1; p = find(s, sd, 2.4, 60)
        if p and walk(p, sd) >= 3.4 and quiet(p): it('periptero', p, sd * (kerb(p, sd) + walk(p, sd) * .5 + .4), 2.4)
    for k, s in enumerate(range(29080, 41200, 390)):
        p = find(s, 1, 3.2, 60)
        if p and quiet(p): it('stasi', p, kerb(p, 1) + 1.5, 3.2)
    # ---- lamps
    for a, b, kind, step in ((29010, 30550, 'lampa', 36), (30870, 38670, 'lampa', 38), (38690, 39690, 'fanos', 24), (39700, 41260, 'fanos', 26)):
        for sd in (1, -1):
            s = a + (6 if sd > 0 else 6 + step / 2)
            while s < b - 3:
                if sd < 0 and divided(s): items.append({'asset': kind, 'atM': round(s, 1), 'side': 'left', 'lat': round(WALK[0] + .7, 2), 'r': .5, 'rot': 90 if kind == 'lampa' else 0})
                else:
                    p = find(s, sd, .5, 5)
                    if p: it(kind, p, sd * (kerb(p, sd) + .65), .5, rot=90 if kind == 'lampa' else 0)
                s += step
    # ---- the planted strip
    for a, b in ((MESO[0] + 12, MESO[1] - 12),):
        s = a
        while s < b:
            if not cross(s, 5.5): items.append({'asset': 'nisida' if s < 32000 else 'nisida1' if s < 34180 else 'nisida2' if s < 36250 else 'nisida1' if s < 37040 else 'nisida', 'atM': round(s, 1), 'side': 'left', 'lat': 6.35, 'r': .5, 'rot': 180 * (int(s) % 2)})
            s += 8.4
    # ---- traffic, standing
    far_lanes = (FAR[0] + 2.1, FAR[1] - 2.2)
    for k, c in enumerate(CROSS):
        if divided(c):
            items.append({'asset': 'sig', 'atM': c + 3.2, 'side': 'left', 'lat': WALK[0] + .7, 'r': .4, 'rot': 90}); items.append({'asset': 'sig', 'atM': c + 3.2, 'side': 'left', 'lat': FAR[0] - .9, 'r': .4, 'rot': -90})
            for j, l in enumerate(far_lanes):
                s = c + 9.5 + 2 * j; n = 5 + (k * 3 + j * 2) % 5
                for i in range(n):
                    if s > MESO[1] - 14: break
                    big = (i + k + j) % 7 == 3; a = ('leoforeio', 'trolei')[(i + k) % 2] if big else 'taxi' if (i * 3 + k + j) % 5 == 0 else ('sedan', 'hatch', 'suv', 'hatch', 'sedan', 'truck')[(i * 5 + k * 2 + j) % 6]; L = 12.2 if big else 6.0 if a == 'truck' else 4.7; s += L / 2
                    items.append({'asset': a, 'atM': round(s, 1), 'side': 'left', 'lat': round(l, 2), 'r': .5, 'face': 'along', 'rot': 180 + R.uniform(-1, 1), **({} if big else {'paint': TAXI if a == 'taxi' else R.choice(PAINT)})}); s += L / 2 + 1.4 + R.random() * 1.6
        elif 39700 < c < 41200:
            s = c + 9.5
            for i in range(4 + k % 4):
                big = i == 2 and k % 2; a = 'trolei' if big else 'taxi' if i % 3 == 0 else ('sedan', 'suv', 'hatch')[(i + k) % 3]; L = 12.2 if big else 4.7; s += L / 2
                if quiet(s): items.append({'asset': a, 'atM': round(s, 1), 'side': 'left', 'lat': 5.75, 'r': .5, 'face': 'along', 'rot': 180, **({} if big else {'paint': TAXI if a == 'taxi' else R.choice(PAINT)})})
                s += L / 2 + 1.8 + R.random() * 1.4
    def parked(a, b, sd, share, lat, rot):
        s = a + 4
        while s < b - 4:
            if mouth(s, sd, 4.4) or cross(s, 8.5) or not quiet(s) or any(abs(s - q) < w + 1 and 0 for q, w in busy[sd]): s += 2; continue
            if R.random() < share: a_ = R.choice(('hatch', 'hatch', 'sedan', 'sedan', 'suv', 'taxi', 'scooter')); items.append({'asset': a_, 'atM': round(s, 1), 'side': name[sd], 'lat': lat, 'r': .5, 'face': 'along', 'rot': rot, 'paint': TAXI if a_ == 'taxi' else R.choice(PAINT)})
            s += 5.4 + R.random() * 1.2
    parked(29010, 30550, 1, .6, 5.55, 0); parked(29010, 30550, -1, .55, 5.55, 180); parked(30880, 34200, 1, .62, 5.45, 0); parked(34220, 36250, 1, .42, 5.45, 0); parked(37600, 38550, 1, .66, 5.45, 0); parked(38700, 39680, 1, .8, 5.35, 0); parked(39720, 40180, 1, .4, 5.55, 0); parked(40860, 41240, 1, .3, 5.55, 0)
    for i in range(7): items.append({'asset': 'taxi', 'atM': 37450 + i * 5.6, 'side': 'right', 'lat': 5.45, 'r': .5, 'face': 'along', 'rot': 0, 'paint': TAXI})
    # ---- the pavement's things
    def dress(a, b, sd, things, step):
        s, k = a, 0
        while s < b:
            q = things[k % len(things)]; r = {'kafe': 2.3, 'glas': 1.2, 'pagk': 1.2, 'bike': 1.6, 'kado': .9, 'koul': 1.0}.get(q[:4], 1.2)
            if free(s, sd, r) and not openly(s, sd): it(q, s, sd * (kerb(s, sd) + (walk(s, sd) - 1.25 if q.startswith('kafe') or q == 'glastres' else 1.15)), r, rot=180 if q in ('pagkaki', 'bikes') else 0); s += step * (.7 + .6 * R.random()); k += 1
            else: s += 1.5
    dress(29010, 30540, 1, ['glastra', 'kafe1', 'kados', 'glastres', 'pagkaki'], 19); dress(29010, 30540, -1, ['kafe0', 'glastra', 'glastres', 'kados'], 21)
    dress(30880, 32540, 1, ['kafe0', 'glastra', 'bikes', 'glastres', 'kafe1', 'pagkaki', 'kados'], 15); dress(32560, 34200, 1, ['kafe2', 'kafe0', 'glastra', 'glastres', 'pagkaki', 'kafe1', 'koulouria'], 13); dress(34230, 36240, 1, ['glastra', 'pagkaki', 'glastra', 'bikes', 'kafe0'], 19)
    dress(37600, 38660, 1, ['kafe1', 'glastres', 'kafe2', 'glastra', 'kados', 'bikes'], 13)
    for sd in (1, -1): dress(38700, 39680, sd, ['kafe0', 'glastres', 'kafe1', 'glastra', 'kafe2', 'bikes'], 11); dress(39710, 41250, sd, ['glastra', 'pagkaki', 'glastra', 'kafe0', 'glastra'], 17)
    for s in range(30900, 38540, 34):      # the far pavement
        if not openly(s, -1): items.append({'asset': ('glastra', 'kafe0', 'stasi', 'kafe1', 'glastres', 'periptero', 'kafe2', 'pagkaki')[(s // 34) % 8], 'atM': s, 'side': 'left', 'lat': 19.3 if (s // 34) % 8 not in (2,) else 17.9, 'r': .5})
    # ---- parks and gardens behind their railings
    for a, b, sd, l in ((36430, 36990, 1, None), (36310, 36550, -1, WALK[1] + .4), (39890, 40085, 1, None), (40536, 40684, 1, None), (40606, 41230, -1, None), (41240, 41716, 1, None)):
        s = a + 2
        while s < b - 1:
            if not mouth(s, sd, 2) and not abs(s - 36560) < 10 and not abs(s - 36380) < 10: items.append({'asset': 'kagkela', 'atM': round(s, 1), 'side': name[sd], 'lat': round(l or kerb(s, sd) + walk(s, sd) + .3, 2), 'r': .5, 'foot': False})
            s += 4.0
    # ---- under the ring road; the wide corner of Pikermi
    for i, s in enumerate(range(30575, 30860, 17)):
        for sd in (1, -1):
            if not mouth(s, sd, 4) and not abs(s - 30690) < 16: it(('kafe0', 'glastra', 'pagkaki', 'glastra', 'kafe2', 'kados')[(i + sd) % 6], s, sd * 8.6, 1.2)
    for i, s in enumerate(range(22215, 22425, 15)):
        if not mouth(s, 1, 4): it(('glastra', 'kafe1', 'pagkaki', 'kafe0')[i % 4], s, 11.2 + 1.6 * (i % 2), 1.2, foot=False)
    # ---- the square by the white bridge (both sights ahead), the church's square
    for i, s in enumerate(range(37028, 37290, 13)):
        if not mouth(s, 1, 5): it(('kafe0', 'glastra', 'pagkaki', 'kafe1', 'glastra', 'kafe2')[i % 6], s, 14.6 + 2.6 * (i % 2), 1.5, foot=False)
    for i, s in enumerate(range(37300, 37556, 17)):
        if not mouth(s, 1, 4): it(('pagkaki', 'glastra')[i % 2], s, 12.6, 1.2, foot=False)
    for s in range(37040, 37480, 44):
        if not mouth(s, 1, 2): it('simaiostolismos', s, 13.2, .5, face='along')
    for i, s in enumerate(range(32600, 32762, 13)): items.append({'asset': ('kafe1', 'glastra', 'kafe2', 'pagkaki')[i % 4], 'atM': s, 'side': 'left', 'lat': 23.5 + 3 * (i % 2), 'r': .5})
    # ---- finds
    it('gates', 10640, 7.4); it('gates', 33428, 10.2); it('oplitis', 20460, 6.2, face='along', rot=0); it('kastana', 38640, 8.2, 1.5); it('kastana', 41238, 8.4, 1.5); it('louloudia', 41196, 10.2, 2.2); it('koulouria', 37608, 8.4, 1.2)
    it('sinema', 32012, 14.2, 9, foot=False); S['cityBlocks']['areas'].append({'drop': True, 'pts': [list(M.spot(32012 + a, 20 + b))[:2] for a, b in ((-13, -11), (13, -11), (13, 14), (-13, 14))]})
    # ---- the last street: guards at their boxes, torches both sides, gates of laurel and light; the flame
    for s in (41402, 41418, 41560): it('tsolias', s, -8.2, 1, foot=False)
    for s in range(TORCH[0], TORCH[1] + 1, 14):
        for sd in (1, -1):
            if not mouth(s, sd, 1): it('dada', s, sd * (kerb(s, sd) + .75), .5)
    for s in (41300, 41700): items.append({'asset': 'toxo', 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False})
    for s in range(41740, 41910, 14): [it('dada', s, sd * 7.4, .5) for sd in (1, -1)]; [it('simaiostolismos', s + 7, sd * 7.6, .4, face='along') for sd in (1, -1)]
    lev = round(float(M.y(41990)) + .02, 2)
    for s, l in ((41926, 15.5),):
        for sd in (1, -1): items.append({'asset': 'floga', 'atM': s, 'side': name[sd], 'lat': l, 'r': .5, 'foot': False})
    p = M.at(42000 * RODE) + M.dir(42000 * RODE) * 196; items.append({'asset': 'floga', 'atM': 42140, 'side': 'right', 'lat': 12, 'r': .5, 'xz': [round(float(v), 2) for v in p], 'yaw': 0, 'y': lev - .1, 'scale': 1.7, 'foot': False})
    for s in range(41960, 42130, 24): [items.append({'asset': 'dada', 'atM': s, 'side': name[sd], 'lat': 9.6, 'r': .5, 'foot': False}) for sd in (1, -1)]
    for q in items:      # (further out than the stone is level with the pavement a thing would stand on the ground below it)
        s, sd = q['atM'], -1 if q['side'] == 'left' else 1
        if 'y' not in q and 'xz' not in q and s > 29000 and q['lat'] > (WALK[1] if sd < 0 and divided(s) else kerb(s, sd) + walk(s, sd)) + 1 and q['asset'] not in ('kagkela', 'sinema', 'megaron', 'pyrgos', 'thyrorio', 'dromeas', 'floga'): q['y'] = round(float(M.y(s)) + .27, 2)
    # ---- the stadium lit: floodlights behind the tiers, a lamp of iron every sixteen metres round the rim, oil lamps along the middle tier (metres in from its mouth, and to the right)
    o = np.array(M.xy(37.96922, 23.74035)); t = math.radians(-328); u = np.array([math.sin(t), math.cos(t)]); r = np.array([-u[1], u[0]]); lv = 94.62      # (the stadium's own axis: metres in from the middle of its mouth, and to the right)
    def stad(asset, a, l, h, yaw=0, k=1): p = o + u * a + r * l; items.append({'asset': asset, 'atM': 42060, 'side': 'right', 'lat': 9, 'r': .1, 'xz': [round(float(v), 2) for v in p], 'yaw': round(yaw, 2), 'y': round(lv + h, 2), 'scale': k, 'foot': False})
    turn = math.degrees(math.atan2(-u[0], -u[1])); turn_ = lambda l: turn + (90 if l > 0 else -90); tier = lambda k: (18.1 + (k + .55) * 1.3775, 1.1 + (k + 1) * .609); stad('stadio', 0, 0, 0, turn + 180)
    for a in (30, 146):
        for l in (-58, 58): stad('provoleas', a, l, 9, turn_(l))
    for a in range(14, 196, 16): stad('fanos', a, -52.7, 16.9); stad('fanos', a, 52.7, 16.9)
    R1, H1 = tier(11)
    for a in range(6, 196, 5): stad('lychnos', a, -R1, H1); stad('lychnos', a, R1, H1)
    for k in range(1, 12): t = math.pi * k / 12; stad('fanos', 196 + 52.7 * math.sin(t), -52.7 * math.cos(t), 16.9)
    for k in range(1, 20): t = math.pi * k / 20; stad('lychnos', 196 + R1 * math.sin(t), -R1 * math.cos(t), H1)
    for i, a in enumerate(range(8, 194, 7)):      # people on the first tiers, near enough to have faces
        for k in (0, 1, 3):
            for sd in (1, -1):
                if (i * 5 + k * 3 + (sd > 0)) % 7: stad(f'kerkida{(i + k + (sd > 0)) % 3}', a, sd * (18.1 + (k + 1) * 1.3775 + .12), 1.1 + (k + 2) * .609 - .45, turn_(sd))
    for a, l, y in ((158, -9, 200), (164, 9.5, 160)): stad('termatismos', a, l, .05, turn + y)
    # ---- trees of the city: bitter oranges, planes, olives on the strip; narrow and low where the Acropolis stands ahead
    row = lambda a, b, l, sd, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({'sides': name[sd]} if sd else {}), **o}; OR, PL, O = ('tilleul0',), ('platane0', 'platane1'), ('olivo0',)
    S['treeRows'] += [row(30575, 30650, 11, 0, PL, 17, scale=.6), row(30735, 30850, 11, 0, PL, 17, scale=.6), row(22215, 22430, 14.5, 1, PL, 18, scale=.55), row(29020, 30540, 7.6, 1, OR, 13), row(29030, 30540, 7.6, -1, OR, 13), row(30890, 32540, 6.3, -1, O, 25, scale=.72), row(32560, 34170, 6.3, -1, ('cipresso0',), 17, scale=.62), row(34230, 36230, 6.3, -1, ('palma0', 'palma1'), 21), row(36290, 36980, 6.3, -1, O, 22, scale=.72), row(37600, 38540, 6.3, -1, O, 25, scale=.72), row(30890, 31990, 7.7, 1, OR, 12), row(32056, 34200, 7.7, 1, OR, 12), row(34230, 36250, 7.7, 1, PL, 17, scale=.52), row(37620, 38660, 7.7, 1, OR, 12), row(30900, 36290, 17.6, -1, PL, 19, scale=.5), row(37680, 38540, 17.6, -1, PL, 19, scale=.5),
                      row(36440, 36990, 14, 1, ('pinodom0', 'pinodom1'), 15, rows=3, rowM=11), row(36310, 36560, 24, -1, ('pinodom0', 'cipresso0'), 14, rows=3, rowM=10), row(37030, 37170, 17, 1, ('olivo0', 'platane0'), 17, rows=3, rowM=11, scale=.66), row(37060, 37280, 30, -1, ('pinodom0', 'olivo0'), 18, rows=3, rowM=12), row(38700, 39680, 7.5, 1, OR, 11), row(38705, 39680, 6.2, -1, OR, 11), row(39710, 40380, 7.8, 1, OR, 13), row(39710, 40380, 8.8, -1, PL, 18, scale=.48), row(40390, 41250, 7.8, 1, OR, 15, scale=.85), row(40390, 41250, 8.6, -1, OR, 15, scale=.85),
                      row(40540, 40684, 20, 1, ('pinodom0', 'olivo0'), 15, rows=2, rowM=10, scale=.8), row(40610, 41180, 20, -1, ('olivo0',), 13, rows=3, rowM=9), row(41238, 41292, 17, 1, ('olivo0', 'pinodom0'), 9, rows=3, rowM=9, scale=.8), row(41232, 41300, 15, -1, ('olivo0',), 13, rows=2, rowM=9, scale=.55), row(41296, 41712, 6.4, -1, PL, 18, scale=.85), row(41290, 41712, 13.5, 1, PL, 17, rows=2, rowM=11), row(39900, 40080, 34, 1, ('cipresso0', 'olivo0'), 17, scale=.7)]
    # ---- people
    look = {'shorts': .06, 'skirts': .2, 'jackets': .5, 'packs': .14, 'caps': .06, 'skin': ['#e6b98c', '#dcab7c', '#efc79c', '#d6a070'], 'shirts': ['#f4f1e8', '#2b4a78', '#a5322c', '#e9c04c', '#4f7f6b', '#7fa6c9', '#23262d', '#d97a3a']}
    Z = [(20, 226, 0, 16, [1.4, 5], {}), (240, 890, 0, 2, [.7, 1.8], {}), (4566, 4736, 0, 9, [.8, 2.8], {}), (7010, 8820, 0, 1.6, [.7, 1.8], {}), (10360, 12700, 0, 1.6, [.7, 1.8], {}), (13905, 14690, -1, 6, [.9, 2.4], {'jog': 1}), (15580, 18540, 0, 1.4, [.7, 1.8], {}), (20930, 22410, 0, 7, [.9, 2.6], {}), (24900, 25930, 0, 2, [.8, 2], {}), (25970, 27940, 0, 7, [.9, 3], {}), (28000, 28980, 0, 2, [.8, 2], {}),
         (29010, 30540, 0, 5, [1.6, 3.2], {}), (30880, 32540, 1, 9, [1.8, 4.2], {'jog': 1}), (32560, 32940, 1, 20, [1.6, 4.4], {}), (32940, 34210, 1, 10, [1.8, 4.2], {'jog': 1}), (34230, 36250, 1, 8, [1.8, 4.2], {'jog': 1}), (36270, 37560, 1, 6, [1.6, 4.2], {'jog': 2}), (37580, 38660, 1, 13, [1.8, 4.2], {}), (38700, 39680, 0, 12, [1.4, 3], {}), (39710, 41250, 0, 10, [1.8, 5.2], {}), (41740, 41900, 0, 14, [3, 8], {})]
    S['streetPeople'].update(smooth=1, look=look, zones=[{'fromM': a, 'toM': b, 'per100': n, 'walk': w, **({'side': name[sd]} if sd else {}), **o} for a, b, sd, n, w, o in Z]); S['company'] = 5
    for q in S['raceDay']['crowd']:      # (a stretch that 6 m divide shows nobody: a shared fault; and on the pavement, not before the kerb)
        if (q['toM'] - q['fromM']) % 6 == 0: q['toM'] -= 2
        if q['fromM'] < 41000: q['lat'] = [round(kerb(q['fromM'] + 40, sd) + .75, 2) for sd in (-1, 1)]
    S['raceDay']['crowd'][-1].update(toM=42123, perM=.6, rows=2, yAbs=94.65)
    for b in S['boards']: b['front'] = True
