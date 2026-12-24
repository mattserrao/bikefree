"""What stands beside the road in the towns, who is there, and what moves on the water."""
from . import drop
from .road import at, kerb, walk

PALM = ('palmizio0',)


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
    # ---- the promenade: its wall over the rocks, boulders below
    n = round((29890 - 27990) / 12)
    for i in range(n): s = 27990 + (i + .5) * (29890 - 27990) / n; it('cp_seawall', s, -1, 21.5, hold=False, foot=False, y=round(float(M.y(s)) - .15, 2), rot=180)
    for i in range(110): s = 28010 + i * 17; it(f'cp_rocks{i % 3}', s, -1, 24.5 + R.uniform(0, 2), hold=False, foot=False, y=round(float(M.y(s)) - 2.6, 2), rot=180) if s < 29870 else None
    # ---- parked cars, two red buses
    paint = ('#e9ebea', '#c9ccce', '#f1f2f0', '#9fb4c0', '#b8463c', '#2b2e33', '#2f6f9a', '#d9c8a8')
    for a, b, sd, gap in ((22970, 23950, -1, 4), (22970, 23950, 1, 6), (27990, 29840, 1, 6), (27990, 29840, -1, 11)):
        s = a + 4
        while s < b:
            if free(s, sd, 2.7) and not packed(s): it(R.choice(('hatch', 'sedan', 'suv')), s, sd, kerb(s, sd) - 1.05, 2.5, face='along', rot=(0 if sd < 0 else 180) + R.uniform(-1.5, 1.5), paint=R.choice(paint)); s += 5.2 + gap * R.random() ** 1.8
            else: s += 2
    for s, sd in ((23260, 1), (28640, -1)): near('cp_bus', s, sd, kerb(s, sd) - 1.35, 6, face='along', rot=0 if sd < 0 else 180); near('cp_stop', s + 11, sd, kerb(s, sd) + 1.7, 2.4)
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
    pin('cp_seal_wornrock', 10690, -62, .1, 30, 1.5); pin('cp_pool_wornrock', 23765, -92, 0, 20, 1)
    # ---- people
    look = {'hairs': [0, 0, 1, 1, 2], 'jackets': 0, 'sleeves': .15, 'shorts': .55, 'skirts': .3, 'caps': .3, 'packs': .08, 'hoodies': .04, 'shirts': ['#f7f3e8', '#e2849a', '#f2b92e', '#2f6f9a', '#1f7a4c', '#ffffff', '#e2433a', '#7fc4c9']}
    from old_town import cut
    Zn = lambda a, b, n, w, **o: {'fromM': a, 'toM': b, 'per100': n, 'walk': list(w), **o}
    zones = [Zn(22970, 23950, 13, (1.0, 3.9), side='right'), Zn(22970, 23950, 10, (1.0, 4.2), side='left', jog=1), Zn(22990, 23940, 15, (9, 38), side='left'), Zn(23400, 23430, 24, (22, 31), side='left', jog=20), Zn(23990, 26870, 2.6, (.6, 1.6)), Zn(26890, 27970, 7, (.8, 2.5)), Zn(27990, 29890, 13, (1.0, 5.4), side='left', jog=3), Zn(27990, 29890, 6, (8, 15), side='left'), Zn(27990, 29890, 6, (.9, 3.1), side='right'), Zn(29910, 30300, 6, (.8, 3.4))]
    S['streetPeople'] = {'seed': 57, 'smooth': 1, 'look': look, 'zones': [{**z, 'fromM': round(u, 1), 'toM': round(v, 1), 'side': name[sd]} for z in zones for sd in ((1, -1) if 'side' not in z else (1,) if z['side'] == 'right' else (-1,)) for u, v in cut(z['fromM'], z['toM'], sorted((q['s'] - q['hw'] - 1.5, q['s'] + q['hw'] + 1.5) for q in street if q['side'] == sd)) if v - u > 9]}
    grp = lambda m, sd, lat, n, pose='mixed', face='away', **o: {'atM': m, 'side': name[sd], 'lat': lat, 'count': n, 'pose': pose, 'face': face, **o}
    S['roadsidePeople'] = [grp(4400, -1, [7, 11], 8), grp(8455, 1, [6.5, 9], 4, face='around'), grp(16400, -1, [4.9, 5.6], 5, alongM=7), grp(17850, -1, [7, 11], 7), grp(18990, 1, [7, 10], 5, face='around'), grp(20470, -1, [4.8, 5.8], 9, 'cheer', alongM=9), grp(21400, -1, [4.9, 5.6], 4)]
    S['visitors'] = {**S['visitors'], 'spots': []}
    for q in S['raceDay']['crowd']:
        if q['fromM'] > 22000 or q['fromM'] < 200: q['perM'] = round(q['perM'] * .72, 2)
    for i, m in enumerate((8380, 8440)): P.append({'asset': 'za_bobbejaan', 'atM': m, 'side': 'left', 'lateralM': 5.2, 'clearM': 2, 'keep': True, 'scale': 1.3})
