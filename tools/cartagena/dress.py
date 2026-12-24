"""[cartagena treatment, 23 Dec 2026] Cartagena: what stands in the streets, and who walks there. A chapter each its own things (kit.py)."""
from cartagena import OLD
from cartagena.road import at, kerb, walk
from old_town import cut

KEEP = ('co_reloj', 'co_castillo', 'co_claver', 'co_catedral', 'co_trinidad', 'co_bovedas', 'co_muralla', 'co_garita', 'co_canon')


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']; items, every, fences = T['items'], T['every'], T['fences']; name = {1: 'right', -1: 'left'}
    streets, X = S['avenue']['streets'], S['avenue']['crossings']; mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in streets) or any(abs(c - s) < pad + 1 for c in X)
    S['place'][:] = [q for q in S['place'] if q['asset'] in KEEP and (q['asset'] not in ('co_garita', 'co_canon', 'co_muralla') or abs(M.find(*(float(v) for v in M.xy(q['lat'], q['lon'])))[1]) < {'co_muralla': 105}.get(q['asset'], 48))]; S['kits'] = [k for k in S['kits'] if 'cartagena' in (k if isinstance(k, str) else k.get('file', ''))]
    used = {1: [], -1: []}; free = lambda s, sd, r: not mouth(s, sd, r + 2) and not any(abs(a - s) < r + b for a, b in used[sd]) and abs(M.find(*M.off(s, sd * (kerb(s, sd) + 1.2)))[1]) > 4
    def it(a, s, sd, lat, r=.6, hold=True, **o):
        if abs(M.find(*M.off(s, sd * lat))[1]) < 4.0: return
        if hold: used[sd].append((s, r))
        items.append({'asset': a, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    def near(a, s, sd, lat, r, **o):      # there, or a few metres on
        d = next((d for d in (0, 3, -3, 6, -6, 9, 12) if free(s + d, sd, r)), None)
        if d is not None: it(a, s + d, sd, lat, r, **o)
    edge = lambda s, sd: kerb(s, sd) + walk(s, sd)
    # ---- sights and finds
    from city_lap import city
    C = city('cartagena'); H = C.houses(M); built = lambda p: any(abs(q[0] - p[0]) < q[3] and abs(q[1] - p[1]) < q[3] and C.inside(p[0], p[1], q[2]) for q in H); k = 0
    for a in (7225, 7850, 8400, 8960, 10560):      # hotel porches, where the houses stand back far enough
        s = next((s for d in range(0, 200, 5) for s in (a + d, a - d) if free(s, -1, 8) and not any(built(M.off(s + i, -(edge(s, -1) + o))) for i in range(-8, 9, 2) for o in (.2, 1.5, 3, 4.5, 5.6))), None)
        if s: it(f'ct_hotel{k % 3}', s, -1, edge(s, -1) + 2.9, 8); k += 1
    near('ct_zapatos', 1262, -1, 16, 6, scale=1.5); near('ct_letras', 7475, 1, 13.5, 8, rot=0)
    for s, sd, l in ((250, -1, 5.4), (262, -1, 5.4), (274, -1, 5.4), (6120, -1, 6.6), (6131, -1, 6.6), (12320, 1, 8.8)): it('ct_coche', s, sd, l if s > 5000 else 5.35, 3.4, face='along', rot=0)
    for s, sd in ((7780, -1), (9840, 1), (11900, -1)): near('ct_chiva', s, sd, kerb(s, sd) - 1.3, 5, face='along', rot=0 if sd < 0 else 180)
    for s, sd in ((8390, -1), (10920, -1), (11560, 1)): near('ct_bus', s, sd, kerb(s, sd) - 1.35, 7, face='along', rot=0 if sd < 0 else 180); near('ct_parada', s + 9, sd, kerb(s, sd) + 1.6, 2.4)
    for s in (156, 1010, 5905, 6150, 7330, 8240, 12230, 13120, 14150, 15250): sd = 1 if s in (156, 7330, 8240) else -1; near('ct_palenquera', s, sd, kerb(s, sd) + 1.9, 1)
    # ---- lamps: white masts on the sea front, green iron elsewhere, one side and then the other
    def lamps(a, b, kind, step, sides, off=.6):
        s, k = a + step * .4, 0
        while s < b: near(kind, s, sides[k % len(sides)], kerb(s, sides[k % len(sides)]) + off, .4); s += step; k += 1
    for a, b, kind, step, sides in ((14, 490, 'ct_farol', 16, (1, -1)), (600, 5080, 'ct_farol', 17, (1, -1)), (5826, 5955, 'ct_farol', 14, (1, -1)), (6060, 6686, 'ct_farol', 17, (1, -1)), (6722, 12564, 'ct_poste', 19, (1, -1)), (12600, 14595, 'ct_poste', 19, (-1, 1)), (14605, 15305, 'ct_farol', 16, (1, -1)), (16612, 16676, 'ct_farol', 12, (1, -1))): lamps(a, b, kind, step, sides)
    # ---- parked cars where there is room for them: taxis yellow, the rest pale
    CARS = [('hatch', YELLOW, 1.8), ('sedan', '#e9ebea', 2), ('hatch', '#c9ccce', 2), ('suv', '#f1f2f0', 1.6), ('sedan', '#9fb4c0', 1), ('hatch', '#b8463c', 1), ('suv', '#2b2e33', 1), ('sedan', YELLOW, 1)]
    for a, b, sd, gap in ((110, 235, -1, 9), (7075, 9225, -1, 8), (9500, 10195, 1, 5), (10215, 11205, -1, 8), (11225, 12265, 1, 7), (11225, 12265, -1, 7)):
        s = a + 4
        while s < b:
            if free(s, sd, 2.7): c, paint, _ = R.choices(CARS, [q[2] for q in CARS])[0]; it(c, s, sd, kerb(s, sd) - 1.08, 2.5, face='along', rot=(0 if sd < 0 else 180) + R.uniform(-1.5, 1.5), paint=paint); s += 5.2 + gap * R.random() ** 1.8
            else: s += 2
    # ---- Manga: garden walls wherever a house leaves the street open, gates in them, trees behind
    k = 0
    for a, b, sd in ((2296, 3722, 1), (2296, 3722, -1), (3730, 4730, 1), (4568, 4730, -1)):      # each garden its own wall, its gate in the middle
        s = a
        while s < b - 8:
            e = min(b, s + R.choice((28, 36, 44))); g = s + 4 * round((e - s) / 8); l = edge(g, sd) + .22; ok = not mouth(g, sd, 4) and not any(built(M.off(g + d, sd * (l + o))) for d in (-2.2, 0, 2.2) for o in (0, .6))
            fences.append({'fromM': s - 2, 'toM': e, 'side': name[sd], 'asset': f'ct_verja{(k * 2 + k // 3) % 3}', 'back': .22, 'stepM': 4, **({'gates': [g], 'gateM': 2.1} if ok else {})})
            if ok: it('ct_porton', g, sd, l, 2.4)
            s = e; k += 1
    fences += [{'fromM': 1505, 'toM': 2285, 'side': 'left', 'asset': 'ct_verja2', 'back': .3, 'stepM': 4}, {'fromM': 902, 'toM': 990, 'side': 'right', 'asset': 'ct_verja2', 'back': .3, 'stepM': 4}]
    fences += [{'fromM': a, 'toM': b, 'side': sd, 'asset': 'ct_baranda', 'back': .15, 'stepM': 4} for a, b, sd in ((702, 898, 'left'), (702, 898, 'right'), (4738, 5084, 'left'), (4738, 5084, 'right'), (1700, 2285, 'right'), (6300, 6640, 'left'))]
    # ---- small things by chapter
    crowds = [(q['fromM'] - 3, q['toM'] + 3) for q in S['raceDay']['crowd'] if q['perM'] >= .2]
    def ev(a, b, things, sd, lat, step, r=1.1, turn=0, spread=0):      # one after another, out of side streets, crossings, houses, crowds and each other's way
        s, k, off = a + step * .4, R.randrange(len(things)), lat - kerb(a, sd)
        while s < b:
            l = kerb(s, sd) + off + spread * R.random()
            if free(s, sd, r) and not any(u < s < v for u, v in crowds) and not any(built(M.off(s + i * r, sd * (l + j))) for i in (-1, 0, 1) for j in (-.6, 0, .8)): it(things[k % len(things)], s, sd, l, r * .9, hold=off < 4, rot=round(turn * (R.random() - .5), 1)); k += 1; s += step * (.85 + .3 * R.random())
            else: s += 1.5
    for a, b, sides, things, step in ((210, 480, (1, -1), ['ct_carrito0', 'ct_materas', 'ct_banca', 'ct_carrito1', 'scooter'], 15), (600, 695, (1, -1), ['ct_materas', 'ct_carrito1'], 16), (2300, 3700, (1, -1), ['ct_materas', 'bikes', 'ct_materas', 'scooter'], 34), (5826, 5955, (1, -1), ['ct_mesas', 'ct_materas', 'ct_carrito0'], 11), (7080, 9225, (-1,), ['ct_materas', 'ct_mesas', 'ct_carrito2', 'ct_materas', 'bikes', 'ct_mesas'], 14), (6780, 9225, (1,), ['ct_carrito1', 'ct_banca', 'ct_banca', 'ct_carrito0', 'bikes', 'ct_carrito2'], 27),
                                      (9245, 9480, (1, -1), ['ct_mesas', 'ct_materas', 'ct_carrito1'], 13), (9500, 10195, (1, -1), ['ct_mesas', 'ct_materas', 'ct_carrito2', 'scooter', 'ct_materas'], 13), (10215, 11205, (-1,), ['ct_materas', 'ct_mesas', 'bikes', 'ct_materas'], 18), (11225, 12265, (1, -1), ['ct_materas', 'ct_mesas', 'ct_carrito0', 'bikes', 'ct_materas', 'scooter'], 13), (12690, 14590, (-1,), ['ct_banca', 'ct_banca', 'ct_carrito1'], 46), (14610, 15305, (1, -1), ['ct_materas', 'ct_carrito0', 'ct_banca'], 26)):
        for sd in sides: q = kerb(a, sd) + min(2.3, walk(a, sd) * .62); ev(a, b, things, sd, q, step, r=1.1, turn=12)
    ev(5880, 5952, ['ct_mesas', 'ct_materas', 'ct_carrito1', 'ct_banca'], 1, 10.5, 8, r=1.5); ev(5884, 5952, ['ct_materas', 'ct_mesas', 'ct_banca'], 1, 15, 9, r=1.5); ev(6056, 6176, ['ct_materas', 'ct_banca', 'ct_carrito2', 'ct_mesas'], 1, 13, 14, r=1.5)
    for a, b, sd, l in ((6600, 6655, 1, 27), (6735, 6765, 1, 27), (6560, 6650, -1, 27), (12440, 12540, 1, 27)): ev(a, b, ['ct_arbusto0', 'ct_arbusto1', 'ct_arbusto2'], sd, l, 9, r=1.6, spread=1.5)
    beds = ['ct_arbusto0', 'ct_arbusto1', 'ct_arbusto2']
    for a, b, sd, l, e in ((12700, 14585, 1, 9.6, 13), (14610, 15300, 1, 9.6, 12), (14610, 15300, -1, 9.6, 12), (6190, 6640, 1, 10, 13), (910, 1230, -1, 10.6, 11), (1300, 1490, -1, 10.6, 11), (12280, 12530, 1, 9.4, 12)): ev(a, b, beds, sd, l, e, r=1.6, spread=.8)
    for s in (980, 1000, 1020, 1100, 1120, 1140): it('ct_canon', s, -1, 14.5, 1.5)
    for s in range(13360, 14560, 90): near('ct_canon', s, 1, 12.6, 1.5)
    it('ct_mural3', 15315.2, 1, 9.4, 1, hold=False, face='along', rot=180, foot=False); it('ct_mural1', 15315.2, -1, 9.0, 1, hold=False, face='along', rot=180, foot=False)
    for a, b, l, e in ((7080, 9225, 13.2, 12), (10215, 11205, 13, 11), (7080, 9225, 17.5, 16), (10215, 11205, 17.5, 14)): ev(a, b, ['ct_mesas', 'ct_arbusto0', 'ct_materas', 'ct_arbusto2', 'ct_banca'], -1, l, e, r=2.2)      # (the forecourts between the hotels)
    it('ct_mural0', 5087.6, -1, 9.2, 1, hold=False, face='along', rot=180, foot=False)
    # the square before the clock, on the way back: palms in rows, stalls and tables between them
    for i, s in enumerate(range(5972, 6176, 17)): it(('ct_carrito0', 'ct_mesas', 'ct_materas', 'ct_carrito1', 'ct_mesas', 'ct_carrito2')[i % 6], s, -1, 15 + 3 * (i % 2), 1.5); it(('ct_mesas', 'ct_banca', 'ct_materas')[i % 3], s + 8, -1, 23, 1.5)
    # ---- Getsemaní: flags and umbrellas over the lanes, tables at the walls, its gate
    over = lambda a, s: items.append({'asset': a, 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False, 'up': .1})
    for k, s in enumerate(range(5112, 5815, 13)):
        if 5340 < s < 5384 or 5636 < s < 5668: continue
        over('ct_paraguas' if 5530 < s < 5636 else f'ct_banderin{k % 3}', s)
    for k, s in enumerate(range(15345, 16590, 38)): over(f'ct_banderin{k % 3}', s) if not any(abs(s - q) < 26 for q in (16418, 16497)) else None
    over('ct_arco', 5092)
    lane = lambda s: round(M.y(s) + .25, 2)      # (the old streets' pavement stands on the road's own height)
    for a, b in ((5100, 5290), (5492, 5815), (15640, 16400)):
        for sd in (1, -1):
            s, k = a + (4 if sd > 0 else 12), 0
            while s < b: it(('ct_mesas', 'ct_materas', 'ct_materas', 'ct_carrito0')[k % 4] if a < 15000 else ('ct_materas', 'ct_mesas', 'ct_materas')[k % 3], s, sd, 5.0, 1, y=lane(s)); s += 14 + 8 * R.random(); k += 1
    for s, sd in ((5128, 1), (5240, -1), (5555, 1), (5700, -1), (5786, 1), (15680, 1), (15930, -1), (16240, 1)): it('ct_palenquera', s, sd, 4.95, 1, y=lane(s))
    # ---- trees
    row = lambda a, b, l, sd, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({} if sd == 'both' else {'sides': sd}), **o}
    palm, shade = ('cocotero0', 'cocotero1'), ('almendro0', 'mango0')
    S['treeRows'] = [row(100, 335, 13, 'left', shade, 12), row(110, 330, 21, 'left', ('almendro0', 'cocotero1'), 14), row(1130, 1225, 11.5, 'left', palm, 16), row(1300, 1495, 11.5, 'left', palm, 15), row(905, 1190, 12, 'right', palm, 17), row(1310, 1495, 12, 'right', shade, 18), row(1505, 2285, 12.5, 'left', shade, 15), row(1505, 2285, 11, 'right', palm, 13), row(2300, 3715, 9.5, 'both', shade, 26), row(3740, 4555, 8.1, 'left', palm, 17), row(3740, 4555, 9, 'right', shade, 30), row(4570, 4730, 10, 'both', palm, 14), row(5966, 6178, 12.4, 'left', palm, 13), row(5970, 6178, 20, 'left', palm, 15), row(5966, 6178, 28, 'left', shade, 17), row(6190, 6640, 11.5, 'left', palm, 14), row(6190, 6640, 10.5, 'right', shade, 18),
                     row(6780, 9225, 12.4, 'right', palm, 14, gap=.14), row(6800, 9200, 19, 'right', palm, 46, gap=.3), row(6785, 7055, 13, 'left', palm, 11), row(6600, 6686, 13, 'right', palm, 15), row(6722, 6770, 12, 'right', palm, 14), row(12604, 12690, 13, 'both', palm, 15), row(7075, 9225, 9.3, 'left', palm, 23), row(9500, 10195, 8.9, 'right', shade, 27), row(10225, 11195, 8.1, 'right', palm, 15), row(10225, 11195, 9.2, 'left', shade, 27), row(11225, 12265, 9.4, 'both', palm, 20), row(12285, 12530, 10, 'both', palm, 12), row(12690, 14580, 10.4, 'right', palm, 16), row(12690, 14580, 17, 'right', ('almendro0', 'cocotero1'), 24), row(12700, 14560, 8.3, 'left', palm, 30), row(14620, 15300, 10, 'both', shade, 17), row(14540, 14800, 21, 'right', shade, 21), row(14550, 14800, 33, 'right', shade, 19), row(14620, 15290, 20, 'left', shade, 26), row(2300, 3715, 18, 'both', ('mango0', 'cocotero1', 'almendro0'), 31, gap=.2), row(10225, 11195, 15, 'left', palm, 24)]
    single = []      # (one by one: none in the mouth of a side street)
    for q in S['treeRows']:
        for sd in ((1, -1) if 'sides' not in q else (1,) if q['sides'] == 'right' else (-1,)):
            s, k = q['fromM'], 0
            while s <= q['toM']:
                if not any(t['side'] == sd and abs(t['s'] - s) < t['hw'] + 4 + q['lateralM'] * .25 for t in streets) and R.random() > q.get('gap', .06): single.append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(q['lateralM'] + R.uniform(-.25, .25), 2), 'everyM': 5, 'species': [q['species'][k % len(q['species'])]], 'sides': name[sd], 'scale': round(R.uniform(.86, 1.08), 2)})
                s += q['everyM'] * R.uniform(.9, 1.1); k += 1
    S['treeRows'] = single
    S['treeTileM'] = 1400; Z = S['vegetation']['zones']; two = {'cocotero': .55, 'almendro': .45}; Z['bands'] = [{'mix': two}]; Z['town'] = two; Z['broadleaf'] = Z['conifer'] = Z['alpine'] = two      # (two kinds of wild tree: each more is drawn apart all along the view)
    # ---- people
    look = {'hairs': [0, 0, 1, 1, 2], 'skin': ['#8a5a3c', '#a9714a', '#c98f5e', '#6b442e', '#dcab7c'], 'jackets': 0, 'sleeves': .1, 'shorts': .5, 'skirts': .34, 'caps': .2, 'packs': .06, 'hoodies': 0, 'shirts': ['#f7f3e8', '#e2433a', '#f2c21a', '#2f9fb4', '#e0609c', '#f08a2c', '#7fc4c9', '#ffffff', '#2f9f76']}
    Zn = lambda a, b, n, w, **o: {'fromM': a, 'toM': b, 'per100': n, 'walk': list(w), **o}
    S['streetPeople'] = {'seed': 57, 'smooth': 1, 'oldTown': 1, 'look': look, 'zones': [Zn(205, 335, 12, (1.4, 3.4)), Zn(345, 490, 10, (1.2, 2.8)), Zn(600, 900, 4, (1, 2.6)), Zn(905, 1495, 5, (1.2, 3.4)), Zn(1505, 2285, 2.5, (1.1, 2.6)), Zn(2300, 3720, 4.5, (.7, 1.7)), Zn(3735, 4560, 11, (1.1, 3.6), side='left', jog=1), Zn(3735, 4560, 3, (.7, 1.7), side='right'), Zn(4570, 5080, 3, (.7, 1.8)), Zn(5100, 5290, 15, (.5, 1.6)), Zn(5492, 5815, 15, (.5, 1.6)), Zn(5826, 5955, 13, (.8, 2.3)), Zn(6060, 6640, 7, (1.2, 3.6)),
                             Zn(6780, 9225, 9, (1.2, 4.2), side='right', jog=1.5), Zn(6780, 9225, 17, (9, 43), side='right'), Zn(8014, 8048, 24, (22, 32), side='right', jog=20), Zn(7080, 9225, 9, (1.0, 2.9), side='left'), Zn(9245, 9480, 12, (1, 2.8)), Zn(12280, 12560, 7, (.8, 2.2)), Zn(12604, 12680, 8, (.8, 2.2)), Zn(6640, 6684, 8, (.8, 2.2)), Zn(9500, 10195, 12, (.9, 2.5)), Zn(10215, 11205, 9, (1, 3.4), side='right', jog=1), Zn(10215, 11205, 6, (.9, 2.6), side='left'), Zn(11225, 12265, 11, (1, 2.9)), Zn(12685, 14590, 6, (1.1, 3.4), side='left', jog=1), Zn(14610, 15300, 6, (.9, 2.4)), Zn(15640, 16400, 13, (.5, 1.6)), Zn(16612, 16676, 14, (1.5, 4.5)), Zn(16620, 16676, 60, (10, 34), side='right')]}
    P = S['streetPeople']; P['zones'] = [{**z, 'fromM': round(u, 1), 'toM': round(v, 1), 'side': name[sd]} for z in P['zones'] for sd in ((1, -1) if 'side' not in z else (1,) if z['side'] == 'right' else (-1,)) for u, v in cut(z['fromM'], z['toM'], sorted((q['s'] - q['hw'] - 1.5, q['s'] + q['hw'] + 1.5) for q in streets if q['side'] == sd)) if v - u > 9]      # (nobody walks out over a side street)
    S['company'] = 5; S['life'] = {'kit': 'wildlife', 'name': 'Cartagena', 'birds': {'low': 'gallinazo', 'high': 'gallinazo'}, 'ravens': 0, 'eagles': 0, 'gulls': 14, 'moments': []}      # (no herd grazes in the city)
    # ---- the square behind the clock: tables, a fare waiting, flowers round its edge
    for a, s, l, t in (('ct_coche', 16668, -15, 60), ('ct_coche', 16676, -17, 75), ('ct_mesas', 16664, 13, 0), ('ct_mesas', 16672, 15, 20), ('ct_mesas', 16660, 18, -15), ('ct_mesas', 16656, -14, 10), ('ct_palenquera', 16676, 11.5, 20), ('ct_carrito2', 16670, 21, 0), ('ct_carrito0', 16650, -17, 0), ('ct_farol', 16676, 19, 0), ('ct_farol', 16674, 32, 0), ('ct_farol', 16658, 27, 0), ('ct_materas', 16678, 26, 0), ('ct_materas', 16664, 28, 0), ('ct_materas', 16677, 36, 0), ('ct_banca', 16668, 34, 0)): it(a, s, 1 if l > 0 else -1, abs(l), 1, rot=t, y=lane(s))
    for b in S['boards']: b['front'] = True


YELLOW = '#f2c21a'
