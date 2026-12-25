"""The afternoon that ends in city lights, the turns of the head, the words. The sky itself is js/engine/routes.js "rio" (ride-light.js)."""


def apply(S, api):
    M, END = api['M'], api['END']; CB = S['cityBlocks']
    CB.update(live=True, dusk=.25, streetLight=1, nightGlow=.6, treeLight=.6, litK=1.7, lightPaving=1, roadFill={'min': .14, 'r': 14, 'color': '#dcdce6'})
    import json, os, random, math
    ll = lambda la, lo: {'lat': la, 'lon': lo}; V = END - 6
    S['sights'] = [{'name': 'Dois Irmãos', **ll(-22.9893, -43.2402), 'topM': 700, 'wideM': 900}, {'name': 'Corcovado', **ll(-22.9519, -43.2105), 'topM': 710, 'wideM': 700}, {'name': 'Sugarloaf from the top', **ll(-22.9493, -43.1546), 'topM': 760, 'wideM': 900}, {'name': 'Vista Chinesa', **ll(*M.spot(V, -17)), 'heightM': 9, 'wideM': 14}]
    # Corcovado's lookout terrace on the summit (no statue: the sculptor's work is still in copyright)
    S['place'].append({'asset': 'bz_mirante', 'lat': -22.9517, 'lon': -43.2119, 'rot': 150, 'scale': 4, 'y': 8, 'keep': True})
    # the version phones use takes its light from here: the same late gold
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 15, 'az': 260}, 'shade': [1, .66], 'windowM': 6000, 'tune': {'elev': 15, 'az': 260, 'top': '#3f78bc', 'horizon': '#ffd6a4', 'sun': '#ffce94', 'hemiSky': '#eae8ea', 'hemiGround': '#b0a184', 'hemiI': 1.6, 'sunI': 2.8, 'exposure': 1.1}}
    # the pavilion on its terrace; the slope before it kept low, so that the city lies open
    S['kits'] = ['models/nextregions/brasil.json']; S['place'].append({'asset': 'bz_vista', 'atM': round(V, 1), 'side': 'left', 'lateralM': 17, 'clearM': 14, 'keep': True})
    S['viewLanes'] = [{**ll(*M.spot(s, -l)), 'widthM': 60} for s in range(int(END) - 110, int(END) + 40, 30) for l in (20, 52)] + [{**ll(*M.spot(s, -l)), 'widthM': 46} for s in (13760, 14080, 14420, 14700) for l in (24, 60, 105)] + [{**ll(-22.973168 + d * math.cos(math.radians(b)) / 111320, -43.249669 + d * math.sin(math.radians(b)) / 102500), 'widthM': 56} for d in (45, 80) for b in (40, 62, 84, 100)] + [{**ll(*M.spot(s, l)), 'widthM': 30} for s in range(14740, 14960, 24) for l in (12, 34)] + [{**ll(*M.spot(s, -l)), 'widthM': 34} for s in (13650, 13690, 13720) for l in (17, 44, 80)] + [{**ll(*M.spot(s, l)), 'widthM': 26} for s in (12192, 12218) for l in (13, 25)]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 82, 'viewDeg': 40, 'liftM': 8, 'pitchDeg': -4, 'arcUpM': 4, 'side': 'left'}
    CB['far'] = {'file': 'routes/scenes/rio-farcity.json', 'kind': 'rj-predio', 'storeys': [5, 12], 'floorM': 2, 'maxBlocks': 3600, 'tallM': 5, 'tileM': 2600}
    for q in S['raceDay']['crowd']:
        if q['perM'] == 1.2: q['perM'] = .5      # (the finish crowd a little looser: it was the heaviest thing there)
    S['paving'] += [{'fromM': 14940, 'toM': END, 'reachM': 31, 'color': '#b9ae9a', 'pattern': 'plain', 'cellM': 4, 'mesh': False, 'town': False}]      # (nothing grows through the floor)
    # the terrace: stone flags, a white balustrade along its edge and round its end, people at it, low green below
    T = S['street']['items']; X0, Z0 = (float(v) for v in M.at(END)); u = M.dir(END); h = math.degrees(math.atan2(u[0], -u[1])); wall = lambda x, z, deg: T.append({'asset': 'rj_balaustrada', 'atM': 15000, 'side': 'left', 'lat': 30, 'r': .1, 'foot': False, 'xz': [round(x, 2), round(z, 2)], 'y': 413.3, 'yaw': round(deg, 1)})
    def line(a, b, lat, step):      # places a step apart along the terrace itself, which runs outside the road's bend and is longer than it
        out, s, gone, p = [], a, step / 2, None
        while s < b:
            q = [float(v) for v in M.off(s, lat)]
            if p: gone += math.dist(p, q)
            if gone >= step: gone -= step; v = M.dir(s); out.append((q[0], q[1], -math.degrees(math.atan2(v[1], v[0]))))
            p = q; s += .1
        return out
    for x, z, d in line(14942, END + .6, -30.4, 4): wall(x, z, d)
    for i, (x, z, d) in enumerate(line(14944, END + 1, -21.6, 7.7)): T.append({'asset': 'rj_lajes', 'atM': 15000, 'side': 'left', 'lat': 17, 'r': .1, 'foot': False, 'xz': [round(x, 2), round(z, 2)], 'y': round(413.36 + .012 * (i % 2), 3), 'yaw': round(d, 1)})
    T.append({'asset': 'rj_lequen', 'atM': 15000, 'side': 'left', 'lat': 17, 'r': .1, 'foot': False, 'xz': [round(X0, 2), round(Z0, 2)], 'y': 413.37, 'yaw': round(-h, 1)})
    for m in (10.6, 4.4): x, z = M.off(END - m, 0); v = M.dir(END - m); T.append({'asset': 'rj_lajes', 'atM': 15000, 'side': 'left', 'lat': 17, 'r': .1, 'foot': False, 'xz': [round(float(x), 2), round(float(z), 2)], 'y': 413.40, 'yaw': round(-math.degrees(math.atan2(v[1], v[0])), 1)})      # (from the road's end to the round terrace)
    n = 21
    for i in range(n): b = math.radians(h - 90 + (i + .5) * 8.0); wall(X0 + 30.4 * math.sin(b), Z0 - 30.4 * math.cos(b), -math.degrees(b))
    S['roadsidePeople'] += [{'atM': 14985, 'side': 'left', 'lat': [27.6, 29.2], 'alongM': 34, 'count': 14, 'pose': 'talk', 'face': 'away', 'roadYM': -.04, 'note': 'at the balustrade'}, {'atM': 14996, 'side': 'left', 'lat': [21, 27], 'alongM': 28, 'count': 8, 'pose': 'mixed', 'face': 'around', 'roadYM': -.03, 'note': 'on the terrace'}]
    q_ = (15, -30, 60, 100, -15, 40, 75)
    for s in (14950, 14972): T += [{'asset': 'rj_farol', 'atM': s, 'side': 'left', 'lat': 28.4, 'r': .5}, {'asset': 'rj_canteiro1', 'atM': s + 8, 'side': 'left', 'lat': 24, 'r': .5}, {'asset': 'rj_banco', 'atM': s + 14, 'side': 'left', 'lat': 26, 'r': .5, 'rot': 180}]
    put = lambda a, s, l, **o: T.append({'asset': a, 'atM': s, 'side': 'left', 'lat': l, 'r': .5, **o})
    put('rj_quiosque', 14962, 25.4); put('rj_coco', 14974, 24.6, rot=180)
    for i, (s, l) in enumerate(((14949, 18.5), (14955, 22), (14968, 20.5), (14977, 17.6), (14986, 21.5), (14993, 18), (15001, 23))): put(('rj_mesas0', 'rj_guardasol', 'rj_mesas1')[i % 3], s, l, rot=q_[i])
    for i, s in enumerate(range(14946, 15008, 9)): put(f'rj_canteiro{i % 3}', s, 15.4 if i % 2 else 27.2)
    S['roadsidePeople'] += [{'atM': s, 'side': 'left', 'lat': [a, b], 'alongM': 12, 'count': n, 'pose': p, 'face': 'around', 'roadYM': -.03, 'note': 'at the kiosk and the tables'} for s, a, b, n, p in ((14952, 17, 23, 6, 'talk'), (14963, 21, 24, 6, 'mixed'), (14975, 16, 22, 7, 'talk'), (14990, 17, 24, 7, 'mixed'))]
    q = random.Random(77)
    for s in range(14900, int(END), 6):
        for l in (34, 41, 50, 60, 70): S['treeRows'].append({'fromM': s + q.randrange(5), 'toM': s + 5.5, 'lateralM': round(l + q.uniform(-3, 3), 1), 'everyM': 9, 'species': [q.choice(['encenillo0', 'encenillo1', 'sarro0', 'encenillo0'])], 'sides': 'left', 'scale': round(q.uniform(.45, .75), 2)})
    for s in range(14470, int(END) + 1, 9):      # the hill above the finish: bush up to its top, not a bare bank
        for l, a, b in ((19, .7, 1.0), (31, .9, 1.25)): S['treeRows'].append({'fromM': s + q.randrange(5), 'toM': s + 6.5, 'lateralM': round(l + q.uniform(-2.5, 2.5), 1), 'everyM': 9, 'species': [q.choice(['encenillo0', 'encenillo1', 'sarro0', 'encenillo0', 'guayacan0'] if l > 20 else ['encenillo0', 'encenillo1', 'sarro1'])], 'sides': 'right', 'scale': round(q.uniform(a, b), 2)})
    # the lights of the city below: windows, the lamps of the two beaches and round the lagoon, coming on over the last bends
    R = random.Random(1501); J = json.load(open(os.path.join(api['ROOT'], 'tools/rio/shore.json'))); B = json.load(open(os.path.join(api['ROOT'], 'routes/scenes/rio-farcity.json')))['blocks']
    def along(P, step):
        out = []
        for (a, b), (c, d) in zip(P, P[1:]): n = max(1, round(math.hypot((c - a) * 111320, (d - b) * 102500) / step)); out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        return out
    pts = [[round(la, 5), round(lo, 5), 9] for P, e in ((J['copa'], 42), (J['ipa'], 42), (J['lagoa'], 62)) for la, lo in along(P, e)] + [[round(q[0] + R.uniform(-3e-4, 3e-4), 5), round(q[1] + R.uniform(-3e-4, 3e-4), 5), round(R.uniform(6, 40))] for q in B for _ in range(1 if R.random() < .55 else 2)]
    pts += [[round(-22.9517 + 1.1e-4 * (i // 2), 5), round(-43.2119 + 2.4e-4 * (i - 3), 5), 6 + 8 * (i % 2)] for i in range(7)]      # (Corcovado's lookout, lit)
    S['coastLights'] = {'fromM': 13650, 'fullM': 14850, 'points': pts, 'sizeM': 4.2, 'k': 2.4}
    S['weather']['mist'] = {'fromM': 12380, 'toM': 13300, 'rampM': 260, 'fadeM': 320, 'amount': .5}      # (the wet belt: cloud among the tree ferns)
    S['noGantryM'] = []; S['weather'] = {**S['weather'], 'labels': {'clear': 'Gold, then city lights', 'clouds': 'Trade-wind cloud', 'rain': 'A summer downpour'}}
    S['description'] = ('One afternoon from the sand to the balcony. Along Copacabana on its black-and-white waves, past the parasols and the footvolley, round the rocks of Arpoador and into the sun at Ipanema, where the carnival has the street and the Two Brothers stand at the end of the beach. '
                        'Through Leblon to the royal palms of the Botanical Garden, and then the wall: up through Tijuca’s wet forest, under bamboo and tree ferns, to the Chinese pavilion as the lights come on, with the lagoon, the beaches and all of Rio below.')
