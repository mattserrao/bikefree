"""[athens treatment, 24 Dec 2026] Kilometres 0 to 29, a chapter at a time: Marathon's square; the plain with its olives, glasshouses and vegetable rows, the soldiers' mound; Nea Makri's gardens; pines and the sea below; the hill over Rafina;
vines red with November up to Pikermi and Pallini. Where people live the road has a pavement, and behind it a wall, a hedge or a fence with its gate: no house stands in a meadow."""
from athens import lap
from athens.road import walk, kerb

# settled stretches: from, to, side, the kinds of wall in turn
YARDS = [(236, 896, -1, 'mantra0'), (236, 896, 1, 'mantra2'), (7010, 7700, -1, 'mantra1'), (7700, 8826, -1, 'mantra0'), (7010, 7900, 1, 'mantra3'), (7900, 8826, 1, 'mantra2'), (10350, 11150, -1, 'mantra0'), (11150, 11470, -1, 'mantra2'), (11690, 11900, -1, 'mantra2'), (11900, 12716, -1, 'mantra1'), (10350, 11300, 1, 'mantra1'), (11300, 11470, 1, 'mantra0'), (11690, 12716, 1, 'mantra3'),
         (15566, 16500, -1, 'mantra2'), (16500, 17440, -1, 'mantra0'), (17760, 18552, -1, 'mantra3'), (15566, 16700, 1, 'mantra0'), (16700, 17440, 1, 'mantra1'), (17760, 18552, 1, 'mantra2'), (22946, 23552, -1, 'mantra0'), (22946, 23552, 1, 'mantra2'), (24886, 25940, -1, 'mantra3'), (24886, 25940, 1, 'mantra0'), (27966, 28990, -1, 'mantra2'), (27966, 28990, 1, 'mantra1')]
STONE = [(940, 2080, -1), (1500, 2380, 1), (3500, 4540, -1), (5000, 6300, -1), (6300, 6990, 1), (12740, 13260, 1), (14740, 15540, 1), (18580, 19900, -1), (19700, 20880, 1), (22460, 22640, -1), (22710, 22930, -1), (23580, 24260, 1)]
HEDGE = [(2400, 3300, 1), (13280, 13880, 1), (24340, 24860, 1), (2120, 2400, -1)]      # oleanders in flower
FIELDS = [(3330, 4545, 1), (4830, 6290, 1), (6310, 6980, -1)]      # vegetables, ploughed earth
VINES = [(18620, 19660, 1), (19920, 20880, -1), (22460, 22930, 1), (23580, 24870, -1)]


def apply(S, api):
    M = lap(); T = S['street']; items, every, fences = T['items'], T['every'], T['fences']; name = {1: 'right', -1: 'left'}; END = api['END']; R = api['R']
    streets = S['avenue']['streets']; free = lambda s, sd, pad=5: not any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in streets)
    import numpy as np
    apart = lambda s, lat, r: float(np.min(np.hypot(*(M.X - M.off(s, lat)).T))) > (r if r > 6 else min(abs(lat) - 1.2, r))      # (clear of every part of the ride: at the mound it bends back beside itself)
    BIG = {'lachanika': 12.2, 'lachanika1': 12.2, 'orgomeno': 12.2, 'thermokipio': 18}
    it = lambda a, s, lat, **o: apart(s, lat, BIG.get(a, 6)) and items.append({'asset': a, 'atM': round(s, 1), 'side': name[1 if lat > 0 else -1], 'lat': round(abs(lat), 2), 'r': .5, **o})
    ev = lambda a, b, sd, things, lat, step, **o: every.append({'fromM': a, 'toM': b, 'side': name[sd], 'assets': list(things), 'lat': lat, 'everyM': step, **o})
    row = lambda a, b, l, sd, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .08, **({} if not sd else {'sides': name[sd]}), **o}
    # ---- walls before the gardens, a gate every so often, pots and a car behind it
    for a, b, sd, kind in YARDS:
        gates = [s for s in range(a + 22, b - 12, 47) if free(s, sd, 6)]
        fences.append({'fromM': a, 'toM': b, 'side': name[sd], 'asset': kind, 'back': .35, 'stepM': 3.04, 'gates': gates, 'gateM': 2.3})
        for k, g in enumerate(gates):
            l = kerb(g, sd) + walk(g, sd); it('porta', g, sd * (l + .35), foot=False)
            if k % 2: it(('hatch', 'sedan', 'suv')[k % 3], g, sd * (l + 6.4), rot=180, paint=('#e9e7e0', '#8d9aa3', '#a8322c', '#23272b', '#3f6a8a')[k % 5])
            if k % 3 == 0: it('glastres', g + 2.6, sd * (l - .5))
            if k % 4 == 2: it('kados', g + 13, sd * (kerb(g, sd) + .8))
    for a, b, sd in STONE: fences.append({'fromM': a, 'toM': b, 'side': name[sd], 'asset': 'xerolithia', 'back': 3.5, 'stepM': 4.0})
    for a, b, sd in HEDGE:
        s = a
        while s < b:
            for _ in range(R.choice((1, 2, 3, 3))):
                if free(s, sd, 5): it(f'pikrodafni{R.randrange(3)}', s, sd * R.uniform(6.3, 7.4), rot=R.randrange(360), scale=round(R.uniform(1.0, 1.45), 2))
                s += R.uniform(1.6, 2.6)
            s += R.uniform(4, 13)
    for s, l in ((1180, 5.4), (6420, -5.6), (13080, -5.4), (15120, -5.6), (19240, 5.6), (23860, 5.0)): it('proskynitari', s, l)
    for s, l in ((2060, 6.0), (4960, 6.4), (5900, 6.4), (19690, 6.2), (23560, -6.2)): it('pagkos', s, l)
    it('anagyri', 22676, -13.5, foot=False, scale=1.25, up=.45); it('pinakida_oston', 22662, -6.4); it('varelia', 24306, 9.2, foot=False)
    items.append({'asset': 'anarrichitiko', 'atM': 8837, 'side': 'left', 'lat': 9.6, 'r': .1, 'face': 'along', 'rot': 180, 'foot': False}); items.append({'asset': 'anarrichitiko', 'atM': 8837, 'side': 'right', 'lat': 8.2, 'r': .1, 'face': 'along', 'rot': 180, 'foot': False})
    for a, b, sd in VINES:
        for k in range(6): fences.append({'fromM': a, 'toM': b, 'side': name[sd], 'asset': 'ampeli', 'back': 4.4 + 2.7 * k, 'stepM': 8.05})
    # ---- the plain: glasshouses and vegetables, crates by the road, hives under the trees
    for s0, sd, l0 in ((2440, -1, 24), (3340, 1, 26), (5120, 1, 24), (5560, 1, 27), (6060, 1, 25)):
        for i in range(4): it('thermokipio', s0 + i * 9.4, sd * l0, foot=False)
        it('stoiva', s0 - 6, sd * 7.4); it('stoiva', s0 + 48, sd * 7.2, rot=30)
    glass = [(s0 - 16, s0 + 44, sd) for s0, sd in ((2440, -1), (3340, 1), (5120, 1), (5560, 1), (6060, 1))]
    for a, b, sd in FIELDS:
        s, k = a, 0
        while s < b:
            kind = ('lachanika', 'orgomeno', 'lachanika1', 'lachanika', 'lachanika1', 'orgomeno')[k // 5 % 6]
            if free(s, sd, 7): [it(kind if (j + k // 5) % 4 != 3 else 'orgomeno', s, sd * (12.6 + 12.6 * j), foot=False) for j in range(3) if not any(u < s < v and d == sd and j for u, v, d in glass)]
            s += 9.5 + (3.2 if k % 5 == 4 else 0); k += 1
    # ---- two small centres on the way: a taverna's tables, a kiosk, a stop
    for a, b in ((11480, 11680), (17450, 17750)):
        for sd in (1, -1): ev(a, b, sd, ['kafe0', 'glastres', 'kafe2', 'glastra', 'kafe1', 'pagkaki'], kerb(a, sd) + 1.3, 17, spread=.2, r=1.1)
        it('periptero', a + 60, 7.4); it('stasi', b - 70, -5.0)
    for s, l in ((1760, -12), (12980, 12), (14980, 11), (20200, -13)): it('kypseles', s, l)
    # ---- Marathon's square and the mound's
    for s in range(34, 224, 19): [it('kafe%d' % ((s // 19 + (sd > 0)) % 3), s, sd * 8.0) for sd in (1, -1) if free(s, sd) and not 50 < s < 74]
    for s in range(26, 226, 24): [it('simaiostolismos', s, sd * 5.7, face='along') for sd in (1, -1)]
    it('periptero', 158, 9.4); it('laiki0', 190, -9.6); it('laiki1', 195, -9.6); it('laiki0', 200, -9.6)
    for s in (4584, 4602, 4722): it('kafe2', s, -5.8)
    it('periptero', 4640, -6.4)
    for s in range(4570, 4736, 16): it('simaiostolismos', s, -4.4, face='along')
    for s in (4664, 4736): it('pagkaki', s, 6.0)
    # ---- the sea road: a promenade on the edge, benches that look at the water, boats on it
    fences.append({'fromM': 13904, 'toM': 14696, 'side': 'left', 'asset': 'pezouli', 'back': -.25, 'stepM': 4.0})
    for s in range(13920, 14690, 44): it('pagkaki', s, -5.7, rot=180); it('fanos', s + 20, -4.5, rot=90)
    for k, (s, d) in enumerate(((13340, 560), (13560, 640), (13760, 520), (13900, 740), (14060, 560), (14230, 620), (14420, 540), (14560, 700), (14650, 590), (14200, 980), (13700, 1100))): items.append({'asset': 'varka', 'atM': s, 'side': 'left', 'lat': 9, 'r': .1, 'xz': [round(float(v), 1) for v in M.off(s, -d)], 'yaw': k * 67, 'y': .1, 'scale': 1.9, 'foot': False})
    # ---- Pikermi and Pallini: tables, kiosks, the street market
    for a, b, l in ((20950, 22400, 6.0), (25990, 27920, 6.6)):
        for sd in (1, -1): ev(a, b, sd, ['kafe0', 'glastra', 'kafe1', 'pagkaki', 'glastres', 'kafe2', 'glastra', 'kados'], l, 24, spread=.3, r=1.1)
        for k, s in enumerate(range(a + 60, b, 420)): it('periptero', s, (1, -1)[k % 2] * (l + .4)) if free(s, (1, -1)[k % 2]) else None
        for k, s in enumerate(range(a + 200, b, 510)): it('stasi', s, (1, -1)[k % 2] * (l + .1)) if free(s, (1, -1)[k % 2]) else None
    for i in range(7): it(f'laiki{i % 2}', 21560 + i * 4.6, 6.4); it(f'laiki{(i + 1) % 2}', 27090 + i * 4.6, -7.0)
    # ---- trees: olives and pines along the plain, cypresses at the mound, planes in the villages; low ones where the sea shows
    keep = [q for q in S['treeRows'] if 8000 < q['fromM'] < 9000]; O, C, PI = ('olivo0', 'olivo1'), ('cipresso0',), ('pinodom0', 'pinodom1')
    S['treeRows'] = keep + [row(40, 220, 7.6, 0, ('platane0',), 22, scale=.6), row(300, 890, 5.2, 0, ('tilleul0',), 26, scale=1), row(960, 2100, 15, -1, O, 11, rows=3, rowM=9), row(1520, 3300, 14, 1, O, 11, rows=3, rowM=9), row(2120, 3480, 13, -1, PI, 24), row(3520, 4540, 14, -1, O, 11, rows=3, rowM=9), row(3340, 4520, 8.8, 1, ('cipresso0', 'olivo0'), 26),
                             row(4820, 6980, 11.6, -1, ('pinodom0', 'olivo0'), 21), row(5020, 6300, 15, -1, O, 12, rows=2, rowM=9), row(6320, 6980, 14, 1, O, 11, rows=3, rowM=9), row(7060, 8800, 5.4, 1, ('tilleul0',), 30), row(7100, 8800, 5.4, -1, ('tilleul0',), 34), row(10380, 12700, 5.4, 1, ('olivo0',), 34, scale=.62), row(10400, 12700, 5.4, -1, ('olivo0',), 30, scale=.62),
                             row(12740, 15540, 10.5, 1, PI, 15, rows=2, rowM=9), row(12760, 13040, 12, -1, PI, 18), row(14900, 15540, 12, -1, PI, 18), row(15600, 18540, 5.4, 1, ('tilleul0',), 36), row(15600, 18540, 5.4, -1, ('tilleul0',), 32), row(18600, 19880, 14, -1, O, 11, rows=3, rowM=9), row(19720, 20860, 14, 1, O, 11, rows=3, rowM=9), row(18640, 20860, 7.4, 1, C, 58), row(18660, 20860, 10.2, -1, C, 58),
                             row(20940, 22400, 6.6, 0, ('platane0', 'platane1'), 25, scale=.55), row(22470, 22640, 14, -1, O, 11, rows=2, rowM=9), row(22706, 22920, 14, -1, O, 11, rows=2, rowM=9), row(23600, 24860, 14, 1, O, 11, rows=3, rowM=9), row(23600, 24860, 10.2, -1, C, 64), row(24900, 25930, 5.7, 0, ('platane0', 'tilleul0'), 32, scale=.6), row(25980, 27940, 7.0, 0, ('platane0', 'tilleul0'), 21, scale=.62), row(27980, 28980, 5.6, 0, ('tilleul0',), 28)]
    S['cityBlocks']['open'] += [{'fromM': a, 'toM': b, 'side': name[sd], 'outM': 62} for a, b, sd in (*STONE, *HEDGE, *VINES, *FIELDS)]      # (no block of flats among the olives and the vines: what is large stands in the villages)
    S['homes'] = {'set': 'attica', 'map': [[0, 8800], [10380, 20900], [22440, 29000]], 'seed': 643}
