"""The afternoon that ends in city lights, the turns of the head, the words. The sky itself is js/engine/routes.js "rio" (ride-light.js)."""


def apply(S, api):
    M, END = api['M'], api['END']; CB = S['cityBlocks']
    CB.update(live=True, dusk=.25, streetLight=1, nightGlow=.6, treeLight=.6, litK=1.7, lightPaving=1, roadFill={'min': .14, 'r': 14, 'color': '#dcdce6'})
    import json, os, random, math
    ll = lambda la, lo: {'lat': la, 'lon': lo}; V = END - 6
    S['sights'] = [{'name': 'Dois Irmãos', **ll(-22.9893, -43.2402), 'topM': 700, 'wideM': 900}, {'name': 'Corcovado', **ll(-22.9519, -43.2105), 'topM': 710, 'wideM': 700}, {'name': 'Sugarloaf from the top', **ll(-22.9493, -43.1546), 'topM': 760, 'wideM': 900}, {'name': 'Vista Chinesa', **ll(*M.spot(V, -17)), 'heightM': 9, 'wideM': 14}]
    # the pavilion on its terrace; the slope before it kept low, so that the city lies open
    S['kits'] = ['models/nextregions/brasil.json']; S['place'].append({'asset': 'bz_vista', 'atM': round(V, 1), 'side': 'left', 'lateralM': 17, 'clearM': 14, 'keep': True})
    S['viewLanes'] = [{**ll(*M.spot(s, -l)), 'widthM': 60} for s in range(int(END) - 110, int(END) + 40, 30) for l in (20, 52)] + [{**ll(*M.spot(s, -l)), 'widthM': 46} for s in (13760, 14080, 14420, 14700) for l in (24, 60, 105)] + [{**ll(-22.973168 + d * math.cos(math.radians(b)) / 111320, -43.249669 + d * math.sin(math.radians(b)) / 102500), 'widthM': 56} for d in (45, 80) for b in (40, 62, 84, 100)] + [{**ll(*M.spot(s, l)), 'widthM': 30} for s in range(14740, 14960, 24) for l in (12, 34)] + [{**ll(*M.spot(s, -l)), 'widthM': 34} for s in (13650, 13690, 13720) for l in (17, 44, 80)] + [{**ll(*M.spot(s, l)), 'widthM': 26} for s in (12192, 12218) for l in (13, 25)]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 82, 'viewDeg': 40, 'liftM': 8, 'pitchDeg': -4, 'arcUpM': 4, 'side': 'left'}
    CB['far'] = {'file': 'routes/scenes/rio-farcity.json', 'kind': 'rj-predio', 'storeys': [5, 12], 'floorM': 2, 'maxBlocks': 3600, 'tallM': 5, 'tileM': 2600}
    for q in S['raceDay']['crowd']:
        if q['perM'] == 1.2: q['perM'] = .6      # (the finish crowd a little looser: it was the heaviest thing there)
    S['paving'] += [{'fromM': 14940, 'toM': END, 'reachM': 31, 'color': '#b9ae9a', 'pattern': 'plain', 'cellM': 4, 'mesh': False, 'town': False}]      # (nothing grows through the floor)
    # the terrace: stone flags, a white balustrade along its edge and round its end, people at it, low green below
    T = S['street']['items']; X0, Z0 = (float(v) for v in M.at(END)); u = M.dir(END); h = math.degrees(math.atan2(u[0], -u[1])); wall = lambda x, z, deg: T.append({'asset': 'rj_balaustrada', 'atM': 15000, 'side': 'left', 'lat': 30, 'r': .1, 'foot': False, 'xz': [round(x, 2), round(z, 2)], 'y': 413.3, 'yaw': round(deg, 1)})
    for s in range(14944, int(END), 4): x, z = M.off(s, -30.4); v = M.dir(s); wall(float(x), float(z), -math.degrees(math.atan2(v[1], v[0])))
    for s in range(14944, int(END) - 2, 8): x, z = M.off(s + 4, -21.6); v = M.dir(s + 4); T.append({'asset': 'rj_lajes', 'atM': 15000, 'side': 'left', 'lat': 17, 'r': .1, 'foot': False, 'xz': [round(float(x), 2), round(float(z), 2)], 'y': 413.36, 'yaw': round(-math.degrees(math.atan2(v[1], v[0])), 1)})
    T.append({'asset': 'rj_lequen', 'atM': 15000, 'side': 'left', 'lat': 17, 'r': .1, 'foot': False, 'xz': [round(X0, 2), round(Z0, 2)], 'y': 413.37, 'yaw': round(-h, 1)})
    n = 12
    for i in range(n): b = math.radians(h - 90 + (i + .5) * 8.0); wall(X0 + 30.4 * math.sin(b), Z0 - 30.4 * math.cos(b), -math.degrees(b))
    S['roadsidePeople'] += [{'atM': 14985, 'side': 'left', 'lat': [27.6, 29.2], 'alongM': 34, 'count': 14, 'pose': 'talk', 'face': 'away', 'roadYM': -.04, 'note': 'at the balustrade'}, {'atM': 14996, 'side': 'left', 'lat': [21, 27], 'alongM': 28, 'count': 8, 'pose': 'mixed', 'face': 'around', 'roadYM': -.03, 'note': 'on the terrace'}]
    for s in (14950, 14972): T += [{'asset': 'rj_farol', 'atM': s, 'side': 'left', 'lat': 28.4, 'r': .5}, {'asset': 'rj_canteiro1', 'atM': s + 8, 'side': 'left', 'lat': 24, 'r': .5}, {'asset': 'rj_banco', 'atM': s + 14, 'side': 'left', 'lat': 26, 'r': .5, 'rot': 180}]
    q = random.Random(77)
    for s in range(14900, int(END), 6):
        for l in (34, 41, 50, 60, 70): S['treeRows'].append({'fromM': s + q.randrange(5), 'toM': s + 5.5, 'lateralM': round(l + q.uniform(-3, 3), 1), 'everyM': 9, 'species': [q.choice(['encenillo0', 'encenillo1', 'sarro0', 'encenillo0'])], 'sides': 'left', 'scale': round(q.uniform(.45, .75), 2)})
    # the lights of the city below: windows, the lamps of the two beaches and round the lagoon, coming on over the last bends
    R = random.Random(1501); J = json.load(open(os.path.join(api['ROOT'], 'tools/rio/shore.json'))); B = json.load(open(os.path.join(api['ROOT'], 'routes/scenes/rio-farcity.json')))['blocks']
    def along(P, step):
        out = []
        for (a, b), (c, d) in zip(P, P[1:]): n = max(1, round(math.hypot((c - a) * 111320, (d - b) * 102500) / step)); out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        return out
    pts = [[round(la, 5), round(lo, 5), 9] for P, e in ((J['copa'], 42), (J['ipa'], 42), (J['lagoa'], 62)) for la, lo in along(P, e)] + [[round(q[0] + R.uniform(-3e-4, 3e-4), 5), round(q[1] + R.uniform(-3e-4, 3e-4), 5), round(R.uniform(6, 40))] for q in B for _ in range(1 if R.random() < .55 else 2)]
    S['coastLights'] = {'fromM': 13650, 'fullM': 14850, 'points': pts, 'sizeM': 4.2, 'k': 2.4}
    S['weather']['mist'] = {'fromM': 12380, 'toM': 13300, 'rampM': 260, 'fadeM': 320, 'amount': .5}      # (the wet belt: cloud among the tree ferns)
    S['noGantryM'] = []; S['weather'] = {**S['weather'], 'labels': {'clear': 'Gold, then city lights', 'clouds': 'Trade-wind cloud', 'rain': 'A summer downpour'}}
    S['description'] = ('One afternoon from the sand to the balcony. Along Copacabana on its black-and-white waves, past the parasols and the footvolley, round the rocks of Arpoador and into the sun at Ipanema, where the carnival has the street and the Two Brothers stand at the end of the beach. '
                        'Through Leblon to the royal palms of the Botanical Garden, and then the wall: up through Tijuca’s wet forest, under bamboo and tree ferns, to the Chinese pavilion as the lights come on, with the lagoon, the beaches and all of Rio below.')
