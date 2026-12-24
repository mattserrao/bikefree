"""What stands beside the road in the towns, who is there, and what moves on the water."""
from . import drop
from .road import at, kerb, walk

WALLS = (770, 830, 880, 900, 920, 940, 950, 960, 970, 980, 1010, 1110, 1120, 9540, 10880, 10890, 10910, 10940, 11020, 11840, 11850, 13530, 13670)


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']; items, movers, fences = T['items'], T['movers'], T['fences']; P = S['place']; name = {1: 'right', -1: 'left'}
    street, X = S['avenue']['streets'], S['avenue']['crossings']; mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in street) or any(abs(c - s) < pad + 1 for c in X)
    used = {1: [], -1: []}; free = lambda s, sd, r: not mouth(s, sd, r + 1.6) and not any(abs(a - s) < r + b for a, b in used[sd]); edge = lambda s, sd: kerb(s, sd) + walk(s, sd); top = lambda s: round(float(M.y(s)) + .25, 2)
    def it(a, s, sd, lat, r=.6, hold=True, **o):
        if hold: used[sd].append((s, r))
        items.append({'asset': a, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    def near(a, s, sd, lat, r, **o):
        d = next((d for d in (0, 3, -3, 6, -6, 9, -9) if free(s + d, sd, r)), None)
        if d is not None: it(a, s + d, sd, lat, r, **o)
    rows = S['treeRows']; single = lambda s, sd, lat, sp, k: rows.append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(lat, 1), 'everyM': 5, 'species': [sp], 'sides': name[sd], 'scale': round(k * R.uniform(.88, 1.12), 2)})
    crowds = [(q['fromM'] - 3, q['toM'] + 3) for q in S['raceDay']['crowd']]; packed = lambda s: any(a < s < b for a, b in crowds)
    drop(S, lambda a, m, sd: 10530 < m < 10830 and a.startswith('za_') and a not in ('za_treiler', 'za_treilerb', 'za_skuit')); P = S['place']      # (where the camera swings round to look back at the peak)
    # garden walls that the ground swallows or leaves in the air (tools/polish/place_check.py)
    drop(S, lambda a, m, sd: a.startswith('za_tuinmuur') and any(abs(m - q) < 7 for q in WALLS)); P = S['place']
    # ---- lamps
    for a, b, step, sides in ((22710, 22950, 30, (1, -1)), (22970, 23950, 27, (-1, 1)), (23990, 26870, 34, (-1, 1)), (26890, 27970, 26, (1, -1)), (27990, 29890, 26, (-1, 1)), (29910, 30370, 22, (1, -1))):
        s, k = a + 6, 0
        while s < b: sd = sides[k % 2]; near('cp_lamp', s, sd, kerb(s, sd) + .6, .5); s += step; k += 1
    # ---- palms: two rows on the beach side of Camps Bay, one along the promenade, a few in Clifton's gardens
    for a, b, step, sd, off, k in ((22975, 23950, 13, -1, 3.4, 1.15), (22985, 23940, 21, -1, 9.5, 1.3), (22990, 23950, 29, 1, 3.6, 1.05), (27990, 29890, 21, -1, 9.0, 1.2), (28010, 29880, 47, 1, 2.8, 1.0), (24010, 26860, 58, 1, 7.5, .95), (24030, 26860, 73, -1, 5.2, .85), (26900, 27960, 38, 1, 2.3, .95), (29915, 30365, 17, 1, 7.5, 1.15), (29920, 30365, 17, -1, 7.5, 1.15)):
        s = a
        while s < b:
            if free(s, sd, 1.0): single(s, sd, kerb(s, sd) + off, 'palmizio0', k); used[sd].append((s, .8)) if off < 4 else None
            s += step * R.uniform(.88, 1.12)
    # ---- the beach at Camps Bay: parasols and tents by turns, huts, a lifeguard, a game; the sea shows between them
    for i, a in enumerate(range(22995, 23900, 118)):
        for j in range(10): it(f'cp_parasol{(i + j) % 3}', a + 6 * j + R.uniform(-1, 1), -1, 24 + 9 * (j % 2) + R.uniform(-2, 2), hold=False, rot=180 + R.uniform(-15, 15))
        for j in range(3): it(f'cp_tent{(i + j) % 2}', a + 9 * j + 14, -1, 43 + R.uniform(-2, 2), hold=False, rot=180 + R.uniform(-9, 9))
    for i in range(7): it(f'cp_hut{i % 5}', 23470 + 3.1 * i, -1, 19.5, hold=False, rot=180)
    for s, l in ((23110, 40), (23560, 40), (23840, 38)): it('cp_guard', s, -1, l, hold=False, rot=180)
    for s in (23330, 23690): it('cp_boards', s, -1, 17.5, hold=False)
    for s, t in ((23400, 0), (23430, 180)): it('cp_goal', s, -1, 33, hold=False, face='along', rot=t, foot=False)
    it('cp_ball', 23417, -1, 32, hold=False)
    for s, sd, l in ((23050, -1, 14.5), (23610, -1, 14.5), (28240, -1, 16), (28760, -1, 16), (29330, -1, 16), (29700, -1, 16)): it('cp_kiosk', s, sd, l, hold=False, rot=0)
    it('cp_art', 28430, -1, 16.5, hold=False, rot=0)
    for s in (28120, 29120): it('cp_gym', s, -1, 17, hold=False)
    # ---- Clifton: heads of the stairs down to its four beaches; garden walls and gates above the road
    for s in (24420, 24790, 25210, 25640, 26080, 26470): near('cp_steps', s, -1, edge(s, -1) + .3, 2.4, rot=180)
    # garden walls with bougainvillea wherever a house leaves the hill road open; the sea side keeps its views
    k = 0
    for a, b, sd, share in ((21670, 22690, 1, .8), (21670, 22690, -1, .45), (23975, 26870, 1, .82), (23975, 26870, -1, .34)):
        s = a
        while s < b - 12:
            e = min(b, s + R.choice((24, 32, 44, 28)))
            if R.random() < share: fences.append({'fromM': s, 'toM': e, 'side': name[sd], 'asset': f'cp_wall{(k * 2 + k // 3) % 3}', 'back': .25, 'stepM': 4}); k += 1
            s = e + R.choice((0, 0, 4))
    # ---- the promenade: its wall over the rocks, boulders below
    n = round((29890 - 27990) / 12)
    for i in range(n): s = 27990 + (i + .5) * (29890 - 27990) / n; it('cp_seawall', s, -1, 21.5, hold=False, foot=False, y=round(float(M.y(s)) - .15, 2), rot=180)
    for i in range(110): s = 28010 + i * 17; it(f'cp_rocks{i % 3}', s, -1, 24.5 + R.uniform(0, 2), hold=False, foot=False, y=round(float(M.y(s)) - 2.6, 2), rot=180) if s < 29870 else None
    # ---- parked cars, two red buses
    paint = ('#e9ebea', '#c9ccce', '#f1f2f0', '#9fb4c0', '#b8463c', '#2b2e33', '#2f6f9a', '#d9c8a8')
    for a, b, sd, gap in ((22970, 23950, -1, 4), (22970, 23950, 1, 6), (27990, 29840, 1, 13), (27990, 29840, -1, 15)):
        s = a + 4
        while s < b:
            if free(s, sd, 2.7) and not packed(s): it(R.choice(('hatch', 'sedan', 'suv')), s, sd, kerb(s, sd) - .98, 2.5, face='along', rot=(180 if sd < 0 else 0) + R.uniform(-1.5, 1.5), paint=R.choice(paint)); s += 5.2 + gap * R.random() ** 1.8
            else: s += 2
    for s, sd in ((23262, -1), (28640, -1)): near('cp_bus', s, sd, kerb(s, sd) - 1.35, 6, face='along', rot=180 if sd < 0 else 0); near('cp_stop', s + 11, sd, kerb(s, sd) + 1.7, 2.4)
    # ---- small things
    def ev(a, b, things, sd, off, step, r=1.1):
        s, k = a + 3, R.randrange(len(things))
        while s < b:
            if free(s, sd, r) and not packed(s): it(things[k % len(things)], s, sd, kerb(s, sd) + off, r, rot=round(R.uniform(-8, 8), 1)); k += 1; s += step * R.uniform(.85, 1.15)
            else: s += 1.5
    ev(22970, 23950, ('cp_tables', 'cp_pots', 'cp_tables', 'cp_bed0', 'cp_tables', 'bikes'), 1, 3.1, 8); ev(22975, 23950, ('cp_bench', 'cp_pots', 'cp_cart', 'cp_bench', 'bikes'), -1, 2.6, 17)
    ev(26890, 27970, ('cp_pots', 'cp_bench', 'scooter', 'cp_tables', 'cp_pots'), 1, 2.0, 15); ev(26890, 27970, ('cp_pots', 'bikes', 'cp_pots', 'cp_bench'), -1, 2.0, 17); ev(27990, 29890, ('cp_pots', 'cp_tables', 'cp_pots', 'scooter'), 1, 2.4, 13); ev(27990, 29890, ('cp_bench', 'cp_bench', 'cp_cart2', 'cp_bench', 'bikes'), -1, 4.9, 24)
    ev(24000, 26870, ('cp_pots', 'cp_bench'), 1, 1.5, 62); ev(29910, 30240, ('cp_bed0', 'cp_bed1', 'cp_bed2'), 1, 5.2, 15, r=1.6); ev(29910, 30240, ('cp_bed1', 'cp_bed2', 'cp_bed0'), -1, 5.2, 15, r=1.6)
    # ---- on the water: sails off Camps Bay and Sea Point
    path = lambda *q: [M.spot(s, l) for s, l in q]
    for pts, v, o in ((((22900, -420), (23600, -460), (24300, -430)), 3.2, 100), (((28100, -330), (28900, -300), (29700, -340)), 3.4, 60), (((29600, -520), (28800, -480), (28000, -540)), 3.0, 500), (((16200, -620), (17000, -560), (17900, -600)), 3.0, 40)): movers.append({'kind': 'line', 'cars': ['cp_sail'], 'path': path(*pts), 'y': .1, 'speed': v, 'offsetM': o, 'restM': 60})
    # ---- wings over the promenade, seals on their rock at Hout Bay, the pool
    pin = lambda a, s, l, y, rot=0, k=1: P.append({'asset': a, **dict(zip(('lat', 'lon'), M.spot(s, l))), 'rot': rot, 'pinned': True, 'overRoad': True, 'yAbs': y, 'scale': k, 'keep': True})
    for i, (s, l, y) in enumerate(((28560, -70, 34), (28680, 46, 62), (28830, -52, 22), (29060, -96, 48), (25300, 120, 150), (25560, 150, 175))): pin(('cp_sailwing', 'cp_sailwingb')[i % 2], s, l, y, R.randrange(360), 1.35)
    pin('cp_kransseal_wornrock', 10648, -84, .1, 30, 1.6); pin('cp_kranspool_wornrock', 23765, -112, 0, 20, 1)
    import math
    from .ground import PEAK
    A = M.at(10615); v = [float(q) for q in M.xy(*PEAK)]; u = math.hypot(v[0] - A[0], v[1] - A[1]); d = ((v[0] - A[0]) / u, (v[1] - A[1]) / u)      # (moored boats in the water before the peak: metres towards it, metres aside)
    for a, f, l, rot, k in (('za_treiler', 118, -30, 70, 1.15), ('za_treilerb', 150, 34, 110, 1.15), ('za_skuit', 92, 8, 40, 1.2), ('za_treiler', 215, 78, 80, 1.15), ('za_treilerb', 240, -72, 60, 1.15), ('za_skuit', 180, 4, 95, 1.2), ('za_skuit', 128, 58, 150, 1.2), ('za_treiler', 310, 20, 100, 1.15), ('za_skuit', 270, 120, 20, 1.2)):
        la, lo = M.ll(float(A[0] + d[0] * f - d[1] * l), float(A[1] + d[1] * f + d[0] * l))[:2]; P.append({'asset': a, 'lat': la, 'lon': lo, 'rot': rot, 'pinned': True, 'overRoad': True, 'yAbs': -.1, 'scale': k, 'keep': True})
    for sd in (1, -1): it('cp_tub', 21649.6, sd, 5.95, hold=False, face='along', foot=False, y=round(float(M.y(21650)) - .05, 2))      # (where the pavements begin)
    # ---- past the line: palms and lamps on the lawns, tents, beds of flowers, towards the stadium
    u, n = M.dir(END - 6), M.right(END - 6); o = M.at(END)
    for f, l, k in ((30, 21, 1.2), (52, -24, 1.2), (60, 30, 1.0), (88, -34, 1.2), (96, 38, 1.15), (128, -46, 1.1), (134, 50, 1.2)):
        la, lo = M.ll(float(o[0] + u[0] * f + n[0] * l), float(o[1] + u[1] * f + n[1] * l))[:2]; P.append({'asset': 'za_palmrock', 'lat': la, 'lon': lo, 'rot': R.randrange(360), 'pinned': True, 'overRoad': True, 'scale': k, 'keep': True})
    for i, (f, l) in enumerate(((14, -13), (18, 15), (38, -15), (44, 22), (36, -26), (70, -22), (76, 26), (20, 27), (104, -30), (110, 33))):
        q = o + u * f + n * l; items.append({'asset': ('cp_bed0', 'cp_bed1', 'cp_lamp', 'cp_lamp', 'cp_bed2', 'cp_lamp', 'cp_lamp', 'cp_bed1', 'cp_bed0', 'cp_bed2')[i], 'atM': round(END - 4, 1), 'side': 'right', 'lat': 20, 'r': .1, 'xz': [round(float(q[0]), 2), round(float(q[1]), 2)], 'yaw': R.randrange(360), 'foot': False})
    q = o + u * 560 + n * 26; items.append({'asset': 'cp_bowl', 'atM': round(END - 4, 1), 'side': 'right', 'lat': 20, 'r': .1, 'xz': [round(float(q[0]), 2), round(float(q[1]), 2)], 'yaw': 20, 'foot': False})
    for l, f in ((-9.2, -.6), (5.1, .3)): p = o + u * f + n * l; items.append({'asset': 'cp_tub', 'atM': round(END - 4, 1), 'side': 'right', 'lat': 20, 'r': .1, 'xz': [round(float(p[0]), 2), round(float(p[1]), 2)], 'yaw': round(math.degrees(math.atan2(-float(n[1]), float(n[0]))), 1), 'foot': False})      # (the pavements' ends)
    la, lo = M.ll(float(q[0]), float(q[1]))[:2]; S['places']['none'].append([round(la, 6), round(lo, 6), 165]); P[:] = [q for q in P if q['asset'] != 'za_stadion']
    # ---- people
    look = {'hairs': [0, 0, 1, 1, 2], 'jackets': 0, 'sleeves': .15, 'shorts': .55, 'skirts': .3, 'caps': .3, 'packs': .08, 'hoodies': .04, 'shirts': ['#f7f3e8', '#e2849a', '#f2b92e', '#2f6f9a', '#1f7a4c', '#ffffff', '#e2433a', '#7fc4c9']}
    from old_town import cut
    Zn = lambda a, b, n, w, **o: {'fromM': a, 'toM': b, 'per100': n, 'walk': list(w), **o}
    zones = [Zn(22970, 23950, 13, (1.0, 3.9), side='right'), Zn(22970, 23950, 10, (1.0, 4.2), side='left', jog=1), Zn(22990, 23940, 15, (9, 38), side='left'), Zn(23400, 23430, 24, (22, 31), side='left', jog=20), Zn(23990, 26870, 2.6, (.6, 1.6)), Zn(26890, 27970, 7, (.8, 2.5)), Zn(27990, 29890, 13, (1.0, 5.4), side='left', jog=3), Zn(27990, 29890, 6, (8, 15), side='left'), Zn(27990, 29890, 6, (.9, 3.1), side='right'), Zn(29910, 30300, 6, (.8, 3.4))]
    S['streetPeople'] = {'seed': 57, 'smooth': 1, 'look': look, 'zones': [{**z, 'fromM': round(u, 1), 'toM': round(v, 1), 'side': name[sd]} for z in zones for sd in ((1, -1) if 'side' not in z else (1,) if z['side'] == 'right' else (-1,)) for u, v in cut(z['fromM'], z['toM'], sorted((q['s'] - q['hw'] - 1.5, q['s'] + q['hw'] + 1.5) for q in street if q['side'] == sd)) if v - u > 9]}
    grp = lambda m, sd, lat, n, pose='mixed', face='away', **o: {'atM': m, 'side': name[sd], 'lat': lat, 'count': n, 'pose': pose, 'face': face, **o}
    S['roadsidePeople'] = [grp(4400, -1, [7, 11], 8), grp(8455, 1, [6.5, 9], 4, face='around'), grp(11720, 1, [5.2, 6.4], 5, 'cheer'), grp(12240, -1, [5.2, 6.4], 4), grp(12815, -1, [5.0, 6.0], 6, 'cheer'), grp(13330, 1, [5.2, 6.4], 5), grp(13760, -1, [5.2, 6.4], 4, 'cheer'), grp(16400, -1, [4.9, 5.6], 5, alongM=7), grp(17850, -1, [7, 11], 7), grp(18990, 1, [7, 10], 5, face='around'), grp(20470, -1, [4.8, 5.8], 9, 'cheer', alongM=9), grp(21400, -1, [4.9, 5.6], 4)]
    for q in S['raceDay']['barriers']: q['toM'] = 30373 if q['toM'] == 30410 else q['toM']
    S['visitors'] = {**S['visitors'], 'spots': []}
    for q in S['raceDay']['crowd']:
        if q['toM'] == 30410: q['toM'] = 30373
        if q['fromM'] > 22000 or q['fromM'] < 200: q['perM'] = round(q['perM'] * .72, 2)
    for i, m in enumerate((8380, 8440)): P.append({'asset': 'za_bobbejaan', 'atM': m, 'side': 'left', 'lateralM': 6.6, 'clearM': 2, 'keep': True, 'scale': 1.3})
