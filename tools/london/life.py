"""[london treatment, 23 Dec 2026] London: what stands along the streets and moves on the river. apply(S, api). Things: tools/london/street_kit.py → models/london/street.json; people: scene streetPeople; the ship that Tower Bridge opens for: scene drawbridge."""
import math
import numpy as np
from london.ground import C, EMB, M, ST, WALL, shared
from london.sights import WATER, along, rot


def apply(S, api):
    END, FIN, z, it, R = (api[k] for k in ('END', 'FIN', 'z', 'it', 'R')); T, A, CB = S['street'], S['avenue'], S['cityBlocks']; items, movers = T['items'], T['movers']; rows = S['treeRows'] = []
    prof = lambda s: next(q for q in A['stretches'] if q['fromM'] <= s < q['toM'] + .01); X = A['crossings']; busy = {1: [], -1: []}
    mouth = lambda s, sd, pad=5: any(q['side'] == sd and q['s'] - q['hw'] - pad < s < q['s'] + q['hw'] + pad for q in A['streets']); cross = lambda s, pad=5: any(abs(c - s) < pad for c in X)
    free = lambda s, sd, r: not mouth(s, sd, 3.5 + r) and not cross(s, 3 + r) and not any(abs(a - s) < r + b for a, b in busy[sd])
    apart = lambda s, sd, lat: float(np.min(np.hypot(*(M.X - M.off(s, sd * lat)).T))) > min(5.2, lat - .3)      # (clear of every pass, not only of its own)
    def stand(asset, s, sd, lat, r=.6, **o):
        if not apart(s, sd, lat): return
        busy[sd].append((s, r)); items.append(it(asset, round(float(s), 1), 'right' if sd > 0 else 'left', lat=round(float(lat), 2), r=.5, **o))
    kerb = lambda s, sd: prof(s)['right' if sd > 0 else 'left']
    def along_kerb(asset, a, b, step, sides, off, r=.6, **o):
        n = max(1, round((b - a) / step))
        for i in range(n):
            for sd in sides:
                for d in (0, 4, -4, 7, -7):
                    s = a + (i + .5) * (b - a) / n + d
                    if free(s, sd, r): stand(asset, s, sd, kerb(s, sd) + off, r, **o); break
    def tree(s, sd, lat, sp='platane0', k=.7): rows.append({'fromM': round(float(s), 1), 'toM': round(float(s) + .5, 1), 'lateralM': round(float(lat), 1), 'everyM': 5, 'species': [sp], 'sides': 'right' if sd > 0 else 'left', 'scale': round(k * (.9 + .2 * R.random()), 2)})
    # ---- the river wall, its lamps and planes
    n = round((EMB[1] - EMB[0]) / 12)
    for i in range(n): s = EMB[0] + 12 * (i + .5); items.append(it('li_wall', round(s, 1), 'right', lat=WALL, r=.1, rot=180, y=round(M.y(s) + .02, 2)))
    for s in EMB: items.append(it('li_pier', s, 'right', lat=WALL, r=.1, y=round(M.y(s), 2)))
    for i in range(1, n, 3): s = EMB[0] + 12 * (i + .5); items.append(it('li_lamp', round(s, 1), 'right', lat=WALL, r=.1, y=round(M.y(s) + .02, 2)))
    BR = (2450, 2935, 3905); clear = lambda s: s > 2120 and all(abs(b - s) > 26 for b in BR) and not 2680 < s < 2745
    for i in range(1, n): 
        s = EMB[0] + 12 * i
        if i % 3 == 0 and clear(s) and not 2380 < s < 2900: tree(s, 1, 8.3, ('platane0', 'platane1')[i % 2], .62)
        elif i % 3 == 1 and i % 2: items.append(it('bench', round(s + 5, 1), 'right', lat=11.6, r=.1, rot=180))
    for s in range(1900, 2390, 17): tree(s, -1, 9.2 if s % 34 else 16, ('platane0', 'platane1')[s % 2], .68) if not mouth(s, -1, 5) else None
    for s in range(8440, 9540, 18): tree(s, 1, 8.4, ('platane0', 'platane1')[s % 2], .66) if not mouth(s, 1, 5) and all(abs(b - s) > 30 for b in (8450, 9419, 9905)) else None
    for s in range(8470, 9840, 23): tree(s, 1, 19 + 7 * R.random(), ('tilleul0', 'platane1', 'ash0')[s % 3], .62) if not mouth(s, 1, 7) and all(abs(b - s) > 34 for b in (8450, 9419, 9905)) else None
    for s in range(8076, 8300, 24): tree(s, 1, 17 + 15 * (s % 5) / 4, ('ash0', 'tilleul0')[s % 2], .42)
    for k, s in enumerate(range(8066, 8306, 7)): tree(s, 1, 29 + 9 * (k % 3), 'hazel', .55 + .2 * (k % 2)) if k % 9 else None
    # ---- lamps of the streets
    for a, b, sides in ((950, 1050, (1, -1)), (1062, 1630, (1, -1)), (1650, 1845, (1, -1)), (1890, 2390, (-1,)), (4245, 5635, (1,)), (5645, 5740, (1,)), (5748, 5785, (1, -1)), (5795, 6055, (1, -1)), (6065, 6455, (1, -1)), (6465, 6600, (1, -1)), (6615, 8415, (1,)), (8425, 9850, (1,)), (9905, 10240, (1, -1)), (10345, 10420, (1,)), (11270, 11610, (1,)), (11270, 11570, (-1,))): along_kerb('li_twin', a, b, 28, sides, .7, .5, rot=90)
    # ---- the Mall: flags, planes in two rows, lamps
    for a, b in ((30, 836), (10446, 11255)):
        along_kerb('li_flag', a, b, 34, (1,), 1.0, .5, face='along', rot=0); along_kerb('li_twin', a + 17, b - 17, 34, (1,), 1.0, .5, rot=90)
        for i, s in enumerate(np.arange(a, b, 13)):
            if not mouth(s, 1, 4): tree(s, 1, 14.4, ('platane0', 'platane1')[i % 2], .74); tree(s + 6, 1, 22.5, ('platane1', 'platane0')[i % 2], .8)
    # ---- Whitehall: the guards, the phone boxes, buses that wait
    for s in (1203, 1219): items += [it('li_sentry', s, 'right', lat=12.6, r=.5), it('li_guard', s + 1.5, 'right', lat=11.8, r=.4)]
    for i in range(5): stand('li_phone', 1356 + 1.15 * i, 1, 12.2, .6)
    for s, sd in ((1112, -1), (1512, -1)): stand('li_bus', s, sd, 5.9, 6, face='along', rot=0 if sd < 0 else 180)
    for s, sd in ((1290, 1), (1300, 1), (5000, 1), (5007, 1), (5330, 1), (7415, 1), (8210, 1)): stand('li_cab', s, sd, 5.35, 3, face='along', rot=180)
    for s, sd in ((1090, 1), (1500, 1), (1790, -1), (4600, 1), (5600, 1), (6290, -1), (7200, 1), (7800, 1), (9950, 1), (10150, -1)): stand('li_post', s, sd, kerb(s, sd) + 1.0, .5)
    for s, sd in ((1470, -1), (1950, -1), (4800, 1), (7000, 1), (7650, 1), (8900, 1), (10050, 1)): stand('li_stop', s, sd, kerb(s, sd) + 1.4, 2.4)
    for s in (4560, 5480, 7530, 8120, 6180): stand('li_phone', s, 1, kerb(s, 1) + 1.1, .6); stand('li_phone', s + 1.2, 1, kerb(s, 1) + 1.1, .6)
    for c in X:
        for sd in (1, -1):
            if sd < 0 and shared(c): continue
            q = c - 3.4 if sd > 0 else c + 3.4; items.append(it('li_beacon', round(q, 1), 'right' if sd > 0 else 'left', lat=round(kerb(min(q, END - 1), sd) + .5, 2), r=.3))
    # ---- flowers, benches, bicycles, small tables: something else every few metres
    SET = {'state': ('li_box', 'bench', 'li_box', 'borne', 'li_box'), 'city': ('bikes', 'li_box', 'bench', 'cafe', 'li_box', 'scooter', 'cafe'), 'back': ('bikes', 'cafe', 'li_box', 'scooter', 'cafe', 'bikes'), 'river': ('bench', 'li_box', 'bikes', 'bench', 'li_box')}; WIDE = {'li_box': (1.0, 1.3), 'bench': (1.1, 1.0), 'borne': (.4, .6), 'bikes': (2.1, 1.3), 'cafe': (1.7, 3.0), 'scooter': (.7, 1.2)}
    for a, b, set_, gap, sides in ((950, 1050, 'state', 11, (1, -1)), (1065, 1625, 'state', 17, (1, -1)), (1890, 2385, 'river', 24, (-1,)), (4250, 5630, 'city', 13, (1,)), (5650, 5780, 'city', 16, (1,)), (6070, 6450, 'back', 9, (1, -1)), (6620, 7980, 'city', 13, (1,)), (8000, 8056, 'city', 15, (1,)), (8066, 8306, 'river', 21, (1,)), (8318, 8410, 'city', 15, (1,)), (8430, 9840, 'river', 27, (1,)), (9905, 10240, 'city', 13, (1, -1))):
        for sd in sides:
            s, k = a, 0
            while s < b:
                q = SET[set_][k % len(SET[set_])]; r, d = WIDE[q]
                if not free(s, sd, r): s += 1; continue
                stand(q, s, sd, kerb(s, sd) + d, r, rot=180 if q in ('bikes', 'scooter', 'bench') else 0, **({'paint': R.choice(('#7a2e2a', '#2f5c4a', '#e9e2cc', '#2b3a55'))} if q == 'scooter' else {})); s += gap * (.75 + .5 * R.random()); k += 1
    # ---- three public houses at corners where the map leaves room
    for s, sd, lat in ((6120, -1, 11.2), (7462, 1, 11.4), (10098, -1, 13.2)):
        p = M.off(s, sd * (lat + 4)); items.append(it('li_pub', s, 'right' if sd > 0 else 'left', lat=lat, r=1)); CB['areas'].append({'pts': [M.ll(*(p + np.array(q)))[:2] for q in ((-7, -7), (7, -7), (7, 7), (-7, 7))], 'drop': True}); CB['open'].append({'fromM': s - 7, 'toM': s + 7, 'side': 'right' if sd > 0 else 'left', 'outM': 19})
    # ---- the Tower's lawn: ravens, two warders
    for m, l in ((5842, 13.8), (5844.5, 15.2), (5847, 14.2), (5851, 17), (5838, 16.2), (5861, 14.6)): items.append(it('li_raven', m, 'right', lat=l, r=.2, rot=R.randint(0, 359), scale=1.5))
    for m, l in ((5835, 14), (5866, 13.6)): items.append(it('li_warder', m, 'right', lat=l, r=.4))
    for s in range(5450, 5780, 26): tree(s, 1, 15 + 4 * (s % 3), 'platane1', .5) if s > 5650 else None
    # nothing tall under the bridges that cross the street
    over = [M.at(s) for s in (2450, 2935, 3905, 5140)]; at_ = lambda q: M.off(q['atM'], (1 if q.get('side') == 'right' else -1) * q.get('lat', 0)); items[:] = [q for q in items if not (q['asset'] in ('li_twin', 'li_lamp') and any(abs(float((at_(q) - o) @ M.dir(s))) < 17 and np.hypot(*(at_(q) - o)) < 40 for o, s in zip(over, (2450, 2935, 3905, 5140))))]
    rows[:] = [q for q in rows if not any(np.hypot(*(M.off(q['fromM'], (1 if q['sides'] == 'right' else -1) * q['lateralM']) - o)) < 26 for o in over)]
    # ---- on the river
    mid = [(-1500, 1500), (-1010, 900), (-960, 600), (-930, 330), (-860, 90), (-720, -110), (-520, -250), (-250, -360), (0, -392), (260, -390), (560, -382), (860, -350), (1140, -280), (1420, -215), (1700, -120), (1950, -40)]; ll = lambda P: [M.ll(*p) for p in P]; off = lambda k: [tuple(np.array(p) + np.array([(q[1] - p[1]), -(q[0] - p[0])]) / math.dist(p, q) * k) for p, q in zip(mid, mid[1:])]
    for asset, k, v, o, rev in (('li_boat', 34, 8.5, 300, False), ('li_boat', -28, 8, 1500, True), ('li_boat', 40, 8, 2600, False), ('li_barge', -8, 3, 900, True), ('li_barge', 10, 3.2, 2400, False)): P = off(k); movers.append({'kind': 'line', 'cars': [asset], 'path': ll(P[::-1] if rev else P), 'y': WATER + .1, 'speed': v, 'offsetM': o, 'restM': 60})
    for s, l, a in ((2600, 27, 'li_steamer'), (3290, 27, 'li_steamer'), (3640, 25, 'li_barge'), (2230, 24, 'li_boat')): u = M.dir(s); items.append({'asset': a, 'atM': s, 'side': 'right', 'lat': l, 'r': .1, 'xz': [round(float(v), 2) for v in M.off(s, l)], 'yaw': round(rot(*u), 1), 'y': WATER + .1})
    from london.sights import DECKS
    for k, (o, d, y) in enumerate(DECKS):      # buses over the bridges
        n = np.array([-d[1], d[0]])
        for q, rev in ((4.5, False), (-4.5, True)): P = [o + d * t + n * q for t in (-18, 150, 312)]; movers.append({'kind': 'line', 'cars': ['li_bus'], 'path': ll(P[::-1] if rev else P), 'y': round(y + .05, 2), 'speed': 7, 'offsetM': 90 + 140 * k + (60 if rev else 0), 'restM': 90})
    B = S['drawbridge']; bx, bz = (float(v) for v in M.xy(*B['at'])); e = np.array([.985, .17]); P = [np.array([bx, bz]) + e * t for t in (230, 60, 0, -110, -330, -620)]; P[-1] = P[-1] + [0, -40]; B['ship'] = {'asset': 'li_ship', 'path': ll(P), 'y': WATER + .1, 'mps': 6.5, 'scale': 1.3, 'gateM': 120, 'clearM': 330}
    # ---- people
    P = S['streetPeople']; P.update(smooth=1, look={'shorts': .2, 'skirts': .22, 'jackets': .3, 'packs': .14, 'caps': .08, 'hoodies': .06, 'shirts': ['#f4f1e8', '#2b4a78', '#a5322c', '#e9c04c', '#4f7f6b', '#7fa6c9', '#23262d', '#c9a0a8']})
    P['zones'] += [z(a, b, side=sd, per100=n, walk=[lo, hi]) for a, b, sd, n, lo, hi in ((250, 830, 'right', 9, 2.4, 6), (945, 1055, 'left', 26, 2, 5.4), (945, 1055, 'right', 16, 2, 5.4), (1065, 1630, 'right', 13, 1.9, 5.2), (1065, 1630, 'left', 13, 1.9, 5.2), (1650, 1840, 'right', 18, 1.6, 5), (1880, 4200, 'right', 10, 2.6, 4.7), (1890, 2385, 'left', 8, 1.8, 5), (4245, 5630, 'right', 11, 1.4, 4), (5650, 5780, 'right', 16, 1.4, 4.4), (5795, 6050, 'right', 24, 1.6, 5.4),
                                                                                        (6070, 6450, 'right', 14, 1.2, 3.8), (6070, 6450, 'left', 14, 1.2, 3.8), (6620, 8410, 'right', 11, 1.4, 4), (8430, 9840, 'right', 11, 2, 5.2), (9905, 10240, 'right', 15, 1.8, 5.2), (9905, 10240, 'left', 15, 1.8, 5.2), (10440, 11000, 'right', 9, 2.4, 6))]
    S['company'] = 5
    for b in S['boards']: b['front'] = True
    S['fireworks'] = {'atM': 11420, 'side': 'right', 'lat': 40, 'reachM': 260, 'seconds': 28}
