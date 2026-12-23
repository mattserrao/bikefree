"""[pittsburgh showcase, 22 Dec 2026] What only the Oakland part of the lap has: the University of Pittsburgh round the Cathedral of Learning, the Carnegie Museum, Carnegie Mellon's campus, Schenley Plaza.
apply(S, api): S the scene so far, api: at, B, GLASS, END, Z, z, it, N, ROOT, road, district (tools/pittsburgh_oakland_scenes.py).

The great buildings are put together here from the pieces of tools/pghoakland/oakland_kit.py: BUILD says where each stands (its middle, the way its long side runs, east of north turned left), and its masses in
bays; ring() sets a bay on every free wall and a pier on every free corner. The first piece is the building's roof; the rest go with it ("parts", js/world/toolbox/city/tokyo-street.js planStreet)."""
import json, math, os, re
C, V, B, SEG = 4.4, 5.0, 4.6, 11.7      # the bays of the three kits (oakland_kit.py)

# name: (lat, lon, turn, kit, masses [(x, z, bays along, bays deep)] in metres and bays from the middle, doors {(mass, side): [bays]}, the map's buildings it replaces)
BUILD = {
    'baker': (40.441482, -79.944957, -15.7, 'cm', [(-8.8, 3, 28, 5), (50.5, 0, 5, 11), (22, 0, 4, 11), (-15, 0, 4, 11), (-52, 0, 5, 11)], {(1, 0): [2], (1, 1): [4, 5, 6], (2, 0): [1, 2], (3, 0): [1, 2], (4, 0): [2]}, ['Baker Hall']),
    'porter': (40.441751, -79.946254, -15.7, 'cm', [(0, 0, 18, 9)], {(0, 0): [8, 9]}, ['Porter Hall', 'ANSYS Hall']),
    'doherty': (40.442467, -79.944475, -15.1, 'cm', [(0, -6, 23, 11), (39, 6, 5, 9)], {(0, 2): [8, 9], (1, 1): [3, 4, 5], (1, 2): [2]}, ['Doherty Hall']),
    'hamerschlag': (40.442363, -79.946670, -15.3, 'cm', [(0, 0, 8, 13)], {}, ['Hamerschlag Hall', 'Scott Hall', 'Roberts Engineering Ha']),
    'finearts': (40.441567, -79.942911, -15.2, 'cm', [(0, 0, 9, 18)], {(0, 3): [6, 7, 8, 9, 10, 11]}, ['College of Fine Arts']),
    'cohon': (40.443551, -79.941908, -16.1, 'cm', [(-20, 0, 14, 33), (22, -10, 10, 20)], {(0, 3): [8, 9, 22, 23, 24], (0, 0): [6, 7]}, ['Cohon University Cente']),
    'purnell': (40.443539, -79.943530, -15.5, 'cm', [(-14.5, 0, 8, 21)], {(0, 1): [4, 10, 11, 16]}, ['Purnell Center for the']),
    'morrison': (40.442234, -79.941402, -15.9, 'cm', [(0, 0, 13, 17)], {(0, 3): [7, 8, 9]}, ['Margaret Morrison Carn']),
    'hamburg': (40.444175, -79.945549, 2.1, 'cm', [(0, -18, 23, 6), (-40, 0, 5, 14), (40, 0, 5, 14)], {(0, 0): [10, 11, 12], (1, 0): [2], (2, 0): [2]}, ['Hamburg Hall', 'Smith Hall']),
    'posner': (40.441267, -79.942148, -16, 'cm', [(0, 0, 6, 17)], {}, ['Posner Hall']),
    'museum': (40.443000, -79.950000, 17.3, 'cv', [(-55, -21.5, 15, 28), (10, -9.5, 11, 35), (85, -52, 19, 15)], {(0, 0): [5, 6, 7, 8, 9], (1, 0): [3, 4, 5, 6, 7], (2, 0): [8, 9, 10], (0, 2): [6, 7, 8]}, ['Carnegie Museum of N', 'Carnegie Museum of A', 'Carnegie Music Hall', 'Carnegie Library of Pittsburgh - Main']),
    'mellon': (40.446100, -79.951060, 19.6, 'cv', [(5, 3, 16, 15)], {(0, 3): [6, 7, 8, 9, 10], (0, 2): [7, 8, 9]}, ['Mellon Institute']),
    'foster': (40.443807, -79.952809, 17.6, 'cl', [(0, 0, 13, 15)], {}, ['Stephen Foster']),
    'soldiers': (40.445049, -79.956438, 43.3, 'cv', [(0, 0, 14, 13)], {(0, 2): [4, 5, 6, 7, 8, 9]}, ['Soldiers and Sailors']),
}
ROOFS = {f'cm_r{a}x{b}': (a, b) for v in BUILD.values() if v[3] == 'cm' for _, _, a, b in v[4]}
R_ = 6371000 * math.pi / 180


def ring(masses, bay, face, corner):
    """[(asset, x, z, rot)]: a bay on each wall of each mass that no other mass covers, a pier on each free corner. Sides: 0 looks along −z, 1 +x, 2 +z, 3 −x."""
    out = []; cover = lambda x, z, i: any(k != i and abs(x - cx) < n * bay / 2 - .05 and abs(z - cz) < d * bay / 2 - .05 for k, (cx, cz, n, d) in enumerate(masses))
    for i, (cx, cz, n, d) in enumerate(masses):
        for s in range(4):
            a = math.radians((0, -90, 180, 90)[s]); c, q = math.cos(a), math.sin(a); L, D = (n, d) if s % 2 == 0 else (d, n); T = lambda x, z: (cx + x * c + z * q, cz + z * c - x * q)
            for k in range(L):
                x = (k - (L - 1) / 2) * bay
                if not cover(*T(x, -D * bay / 2 - .6), i): p = T(x, -D * bay / 2); out.append((face(i, s, k, L), p[0], p[1], (0, -90, 180, 90)[s]))
            p = T(L * bay / 2, -D * bay / 2); e = T(L * bay / 2 + .6, -D * bay / 2 - .6)
            if not cover(*e, i): out.append((corner, p[0], p[1], 0))
    return out


def tower():
    """The Cathedral of Learning, stage by stage (oakland_kit.py MASS)."""
    from pghoakland.oakland_kit import MASS, stage
    out = []; last = max(m[5] for m in MASS)
    for j in range(last + 1):
        here = [m for m in MASS if m[4] <= j <= m[5]]; M4 = [(m[0], m[1], m[2], m[3]) for m in here]; y = stage(j)
        def kind(i): a, b = here[i][4:]; return ('xt' if a == last else 't') if j == b and j else 'b' if j == 0 else 'f' if j == a else 'm'
        def face(i, s, k, L): q = kind(i); return ({'xt': 'cl_xt', 't': 'cl_t', 'b': 'cl_d' if k in (L // 2 - 1, L // 2) else 'cl_b'}.get(q) or f'cl_{q}{(k * 5 + j * 7 + s * 3 + (k * j) % 4) % 3}', q[-1] == 't' and j == here[i][4])
        for (a, foot), x, z, r in ring(M4, B, face, (None, 0)):
            if a: out.append((a, x, y, z, r)); foot and out.append(('cl_p', x, y, z, r))
        for i, m in enumerate(here):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    x, z = m[0] + sx * m[2] * B / 2, m[1] + sz * m[3] * B / 2
                    if any(k != i and abs(x + sx * .6 - o[0]) < o[2] * B / 2 and abs(z + sz * .6 - o[1]) < o[3] * B / 2 for k, o in enumerate(here)): continue
                    q = kind(i); out.append(('cl_c' + {'b': 'base'}.get(q, q), x, y, z, 0))
    return out


def apply(S, api):
    at, z, it, ROOT, BR = api['at'], api['z'], api['it'], api['ROOT'], api['B']; F, big = S['street'], []
    pts = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(os.path.join(ROOT, 'routes/parks/pghoakland.gpx')).read())]; la0, lo0 = [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1)]; kx = R_ * math.cos(math.radians(la0))
    XZ = lambda la, lo: [round((lo - lo0) * kx, 2), round(-(la - la0) * R_, 2)]
    F.setdefault('kits', []).append('models/pittsburgh/oakland.json')
    def put(asset, la, lo, yaw, parts=(), up=0, **o): big.append({'asset': asset, 'atM': 8000, 'side': 'right', 'lat': 0, 'r': .1, 'xz': XZ(la, lo), 'yaw': yaw, 'up': up, 'parts': [[a, *(round(q, 2) for q in p), r] for a, *p, r in parts], **o})
    put('cl_core', 40.444287, -79.953230, 43, tower(), UP['cathedral'])
    put('hc_chapel', 40.445285, -79.951891, 45, up=UP['chapel'])
    for n, (la, lo, turn, k, masses, doors, gone) in BUILD.items():
        if k == 'cm':
            P = [(a, x, 0, zz, r) for a, x, zz, r in ring(masses, C, lambda i, s, j, L: 'cm_d' if j in doors.get((i, s), ()) else f'cm_b{(j * 3 + s + i + (j * j) % 5) % 4}', 'cm_k')] + under(n, masses, C, 'cm_g'); x0, z0, a0, b0 = masses[0]
            if n == 'hamerschlag': P += [('cm_tower', 6, 0, 0, 0), ('cm_portico', 4 * C, 0, 0, -90)]
            P = [(a, x - x0, y, zz - z0, r) for a, x, y, zz, r in P] + [(f'cm_r{a}x{b}', x - x0, 0, zz - z0, 0) for x, zz, a, b in masses[1:]]; t = math.radians(turn); e, nn = x0 * math.cos(t) + z0 * math.sin(t), x0 * math.sin(t) - z0 * math.cos(t); put(f'cm_r{a0}x{b0}', la + nn / R_, lo + e / kx, turn, P, UP[n])
        elif k == 'cl':      # the Foster memorial: two stages of the tower's own bays, at three fifths
            P = []
            for y, face, pier in ((0, lambda i, s, j, L: 'cl_d' if j == L // 2 else 'cl_b', 'cl_cbase'), (16, lambda i, s, j, L: 'cl_t', 'cl_ct')): P += [(a, x, y, zz, r) for a, x, zz, r in ring(masses, B, face, pier)]
            put(f'cl_r_{n}', la, lo, turn, P, UP[n], scale=.6)
        else:
            col = lambda i, s, j, L: 'cv_d' if j in doors.get((i, s), ()) else f'cv_c{(j * 2 + i + s) % 3}' if n != 'museum' or s == 0 and i < 2 else 'cv_w0' if (j * 5 + s) % 7 == 3 else 'cv_w1'
            P = [(a, x, 0, zz, r) for a, x, zz, r in ring(masses, V, col, 'cv_k')]; P += [('cv_a', x, 16.75, zz, r) for a, x, _, zz, r in P if a != 'cv_k'] + under(n, masses, V, 'cv_g')
            if n == 'soldiers': P.append(('ss_crown', 0, 17.3, 0, 0))
            put(f'cv_r_{n}', la, lo, turn, P, UP[n])
    # the map's own buildings there go, and the older models (pghoakland-campus.json: the outlines of BUILD's named buildings, the tower and the chapel, each drawn round, from tools/.cache/osm-pghoakland/features.json)
    osm = json.load(open(os.path.join(ROOT, 'tools/sources/pghoakland-campus.json'))); CB = S['cityBlocks']; CB.setdefault('areas', []); CB['areas'] += [{'pts': q, 'drop': True} for q in osm]
    # the tower stands beside Fifth, far over the frame's top: the camera turns to it slowly, coming up Bigelow, along Fifth, and with Heinz Chapel down Bellefield
    S['glances'] = [{'fromM': a, 'toM': b, 'lat': 40.44430, 'lon': -79.95320, 'maxDeg': d, 'upM': u, 'easeM': e} for a, b, d, u, e in ((7540, 7735, 26, 2.8, 60), (7830, 8030, 38, 3.2, 60), (8225, 8395, 36, 2.8, 55))]
    CB['baked']['skip'] += ['cathedral-of-learning', 'heinz-memorial-chapel', 'carnegie-museum-and-library', 'soldiers-and-sailors-memorial-hall', 'mellon-institute', 'hamerschlag-hall', 'stephen-foster-memorial']
    for q in F['every']:      # (the borrowed hydrant sign is lettered in Japanese)
        if 'shokasen' in q.get('assets', ()) and (6290 < q['fromM'] < 10250 or api['GLASS'][1] <= q['fromM'] < at('Bates Street') + 50): q['assets'] = [a for a in q['assets'] if a != 'shokasen']

    CB.setdefault('special', []); CB['special'] += [{'lat': la, 'lon': lo, 'h': h, 'type': ty, 'wall': w, **({'style': st} if st else {})} for la, lo, h, ty, w, st in (
        (40.442560, -79.954094, 21, 4, '#cfc5b0', None), (40.445395, -79.950899, 17, 2, '#b98a6c', None), (40.441111, -79.943740, 15, 1, '#c9ccc8', None), (40.440900, -79.942250, 13, 8, '#cdbd98', None), (40.444177, -79.943391, 22, 4, '#cfc5b0', None), (40.444298, -79.943991, 11, 1, '#cdbd98', None), (40.445854, -79.946373, 14, 8, '#8f5a44', None))]
    dress(S, api, put); F['items'] += big


def dress(S, api, put):
    """The ground between the road and the walls: lit trees in rows, lamps with their pools of light, low walls and hedges, benches, bicycles, students."""
    at, z, it, BR = api['at'], api['z'], api['it'], api['B']; F = S['street']; ev, items, fences = F['every'], F['items'], F['fences']; TREE, FIR = ['baretree1', 'baretree3', 'baretree2'], ['spruce2', 'spruce1', 'spruce2']
    big, fifth, bell, forbes, cut, mall, frew, tech, sch = at('Bigelow Boulevard'), at('Fifth Avenue'), at('South Bellefield Avenue'), at('Forbes Avenue', 1), at('The Cut'), at('The Mall'), at('Frew Street'), at('Tech Street'), at('Schenley Drive'); sch2, bates = at('Schenley Drive', 1), at('Bates Street')
    row = lambda a, b, sd, lat, every, assets, scales=(.8, 1), spread=0, **o: ev.append(z(a, b, assets=assets, side=sd, lat=lat, everyM=every, r=o.pop('r', 1), turn=o.pop('turn', 360), scales=list(scales), spread=spread, **o))
    lamps = lambda a, b, sd, lat, every=21: ev.append(z(a, b, asset='cm_lamp', side=sd, lat=lat, everyM=every, r=.5))
    wall = lambda a, b, sd, back=.45, gates=(), asset='ok_wall': fences.append(z(a, b, side=sd, asset=asset, back=back, gates=list(gates), gateM=5, stepM=4 if asset == 'ok_wall' else 3.9))
    folk = lambda a, b, sd, n, lo=5, hi=15: S['streetPeople']['zones'].append(z(a, b, side=sd, per100=n, walk=[lo, hi]))
    # ---- the way into Oakland: a snowy cutting, then the first shops
    for sd in ('left', 'right'): lamps(6312, 6480, sd, 12, 19); wall(6306, 6470, sd, .5, [6390]); row(6310, 6480, sd, 14.5, 13, FIR + TREE, (.85, 1.2), 3); row(6316, 6480, sd, 22, 15, TREE + FIR, (1, 1.3), 5)
    # ---- the two bridges: lamps down both sides
    F['lamps'] += [z(a - 6, b + 6, kind='pghlamp', everyM=25) for a, b in (BR['forbes'], BR['schenley'])]
    # ---- Pitt: the lawns round the Cathedral of Learning and Heinz Chapel
    for a, b, sd in ((big + 24, fifth - 14, 'right'), (fifth + 16, bell - 20, 'right'), (bell + 22, forbes - 18, 'right'), (big + 24, fifth - 14, 'left')):
        wall(a, b, sd, .5, [a + (b - a) * k for k in (.3, .7)]); row(a, b, sd, 15.5, 15, TREE, (.95, 1.2), 1.5); row(a + 7, b, sd, 24, 19, TREE + FIR, (1, 1.25), 3); lamps(a, b, sd, 13.2, 17); row(a + 9, b, sd, 12.4, 38, ['parkbench'], (1, 1), turn=0); folk(a, b, sd, 9)
    items += [it('ok_bikes', m, 'right', lat=12.6, r=2) for m in (fifth + 60, fifth + 150, bell + 90, forbes + 110)] + [it('reindeer', fifth + 132 + k * 3.2, 'right', lat=19 + k % 2 * 2, r=1, rot=20 * k) for k in range(5)] + [it('snowman', big + 60, 'right', lat=14, r=1), it('firepit', bell + 60, 'right', lat=14, r=1)]
    # ---- the museum's forecourt, and Forbes up to the bridge
    a, b = forbes + 20, BR['forbes'][0] - 90; row(a, b, 'right', 15, 15, TREE, (.9, 1.1), 1); lamps(a, b, 'right', 12.6, 15); wall(a, b, 'right', .5, [a + 40, a + 80]); folk(a, b, 'right', 12, 5, 13)
    a, b = BR['forbes'][1] + 14, cut - 16
    for sd in ('left', 'right'): wall(a, b, sd, .5, [a + 60, a + 150]); row(a, b, sd, 14.5, 17, TREE + FIR, (.8, 1.05), 2); lamps(a + 4, b, sd, 12, 20); folk(a, b, sd, 6, 5, 12)
    row(a + 6, a + 118, 'right', 15.6, 5.2, ['spruce1', 'spruce3', 'spruce1'], (.7, 1), .8, r=.5); row(bell + 20, bell + 92, 'left', 10.8, 5.2, ['spruce3', 'spruce1', 'spruce3'], (.7, 1), .5, r=.5)
    # ---- Carnegie Mellon: the Cut, its fence, two rows of lit trees down each side; the Mall to Hamerschlag Hall
    for sd in ('left', 'right'): row(cut + 12, frew - 14, sd, 7.6, 13, TREE, (.72, .85)); lamps(cut + 18, frew - 10, sd, 6.6, 15); row(cut + 16, frew - 12, sd, 6.9, 34, ['parkbench'], (1, 1), turn=0)
    row(cut + 18, mall + 20, 'left', 15.5, 13, TREE, (.8, .95), 1); row(cut + 24, mall + 20, 'left', 24, 17, TREE + FIR, (.9, 1.1), 3); lamps(cut + 20, mall, 'left', 14, 19)
    lamps(mall, frew - 14, 'left', 14, 16); lamps(mall - 40, frew - 14, 'left', 23, 17); row(mall + 14, frew - 14, 'left', 18.5, 12, TREE, (.85, 1), 1); row(mall - 10, frew - 14, 'left', 30, 13, TREE + FIR, (.95, 1.15), 3)
    folk(cut + 8, frew - 10, 'left', 16, 1.4, 14); folk(cut + 8, frew - 10, 'right', 12, 1.4, 9); row(cut + 40, frew - 30, 'right', 10.5, 46, ['ok_bikes'], (1, 1), turn=0, r=2)
    items += [it('cm_fence', cut + 52, 'left', lat=8.6, r=5.6), it('firepit', cut + 63, 'left', lat=8.6, r=1), it('snowman', cut + 95, 'left', lat=10, r=1), it('greattree', cut + 128, 'left', lat=21, r=4, scale=.62), it('gifts', cut + 124, 'left', lat=15.5, r=1.5)]
    t = math.radians(-15.3); K = 111195; kX = K * math.cos(math.radians(40.443)); U = lambda u, v: (40.443 + (u * math.sin(t) + v * math.cos(t)) / K, -79.95 + (u * math.cos(t) - v * math.sin(t)) / kX)      # (the Mall's own frame: u along it towards the road, v across)
    for k, u in enumerate(range(338, 512, 13)):
        for v, n in ((21, 'baretree1'), (-9, 'baretree3')): put(n, *U(u, v), k * 77 % 360, scale=.8 + .1 * (k % 3))
        for v in (15.5, -3.5): put('cm_lamp', *U(u + 6, v), 0)
        if k % 3 == 1: put('parkbench', *U(u + 3, 14.6), 195); put('parkbench', *U(u + 3, -2.6), 15)
    put('greattree', *U(352, 6), 0, scale=.8)
    # ---- Frew and Tech Streets: Flagstaff Hill, and everyone in Oakland who owns a sledge
    for a, b, sd in ((frew + 20, tech - 10, 'right'), (frew + 20, tech - 10, 'left'), (tech + 20, sch - 10, 'left'), (tech + 20, sch - 10, 'right')): lamps(a, b, sd, 8.6, 24); wall(a, b, sd, .5, [a + (b - a) / 2]) if sd == 'left' else row(a, b, sd, 12.5, 15, FIR + TREE, (.8, 1.2), 5)
    row(frew + 20, tech - 12, 'left', 11, 14, TREE, (.8, 1), 1); row(tech + 20, sch - 6, 'left', 11, 13, FIR + TREE, (.9, 1.3), 7); folk(frew + 10, sch, 'right', 7, 3, 16); folk(frew + 10, sch, 'left', 4, 2, 6)
    lamps(9842, 10056, 'right', 21, 19); lamps(9836, 10050, 'right', 36, 23)      # (the run is lit to the top)
    F['movers'] += [{'kind': 'sled', 'asset': f'sled{k % 2 + 1}', 'atM': m, 'side': 'right', 'from': 52, 'to': 11, 'speed': 5.2 + k % 3 * .5, 'count': 2, 'phase': k * .23} for k, m in enumerate((9850, 9866, 9905, 9921, 9960, 9990, 10030))]
    items += [it('firepit', 9890, 'right', lat=9.4, r=1), it('snowman', 9940, 'right', lat=9, r=1), it('chalet2', 9880, 'right', lat=10, r=2.4), it('snowman', 10050, 'left', lat=8.6, r=1)]
    # ---- after Phipps: Schenley Drive, the bridge, the plaza with its carousel under the library's windows
    a, b = sch2 + 12, BR['schenley'][0] - 12
    for sd in ('left', 'right'): wall(a, b, sd, .5, [a + 90], 'ok_hedge'); lamps(a, b, sd, 11.5, 20); row(a, b, sd, 14, 14, TREE + FIR, (.85, 1.15), 4); folk(a, b, sd, 6, 5, 11)
    a, b = BR['schenley'][1] + 12, bates - 190
    for sd in ('left', 'right'): wall(a, b, sd, .5, [a + (b - a) * k for k in (.2, .45, .7)], 'ok_hedge'); lamps(a, b, sd, 12.2, 17); row(a, b, sd, 15, 14, TREE, (.9, 1.15), 2); row(a + 6, b, sd, 23, 18, TREE + FIR, (.95, 1.2), 4); folk(a, b, sd, 9, 5, 14); row(a + 11, b, sd, 11.4, 40, ['parkbench'], (1, 1), turn=0)
    p = BR['schenley'][1] + 190; items += [it('ok_carousel', p + 60, 'right', lat=25, r=8), it('ok_tent', p + 14, 'right', lat=30, r=10), it('greattree', p + 36, 'right', lat=40, r=4, scale=.8), it('gifts', p + 44, 'right', lat=16.5, r=1.4), it('firepit', p + 34, 'right', lat=16, r=1)] + [it(f'chalet{k % 3 + 1}', p - 8 + k * 9, 'right', lat=15.6, r=2.4) for k in (0, 1, 3, 9, 10)]
    folk(p - 20, p + 90, 'right', 26, 5, 20)


# how far each stands over the ground at its middle: so that the snow comes to its plinth and no window is cut
UP = {'cathedral': .9, 'chapel': -1.1, 'baker': .9, 'porter': .9, 'doherty': 6.6, 'hamerschlag': .2, 'finearts': .3, 'cohon': .3, 'purnell': 1.9, 'morrison': 6.9, 'hamburg': .8, 'posner': .9, 'museum': 1.8, 'mellon': .4, 'foster': .6, 'soldiers': .1}
# where the ground falls away along a wall, {(mass, side): (over the middle at its first bay, at its last)}: a storey more under the plinth there
FALLS = {
    'baker': {(0, 0): (-4.1, 0.6), (0, 2): (1.4, -4.6), (0, 3): (-4.9, -4.5), (2, 0): (-0.3, -0.1), (3, 0): (-1.5, -1.1), (3, 2): (-0.8, -1.2), (4, 0): (-3.5, -2.9), (4, 1): (-2.6, -2.0), (4, 2): (-2.3, -3.6), (4, 3): (-4.0, -3.6)},
    'porter': {(0, 0): (-6.0, 1.8), (0, 2): (1.7, -3.5), (0, 3): (-3.9, -6.0)},
    'doherty': {(0, 0): (-14.8, -0.3), (0, 1): (1.9, 7.5), (0, 2): (6.3, 1.9), (0, 3): (0.2, -14.9), (1, 1): (4.1, 7.6)},
    'hamerschlag': {(0, 0): (-4.5, 0.3), (0, 2): (-0.3, -1.3), (0, 3): (-1.8, -4.5)},
    'finearts': {(0, 0): (-2.7, -4.1), (0, 1): (-3.7, -0.2), (0, 3): (0.1, -1.9)},
    'purnell': {(0, 2): (-0.8, -9.7), (0, 3): (-9.9, 2.4)},
    'morrison': {(0, 1): (7.1, 6.0), (0, 3): (7.2, 5.6)},
    'posner': {(0, 0): (-1.9, -3.4), (0, 1): (-3.4, -0.5)},
    'museum': {(1, 1): (2.2, -3.3), (1, 2): (-3.1, 0.8), (0, 2): (-0.7, 0.2), (2, 1): (3.1, -1.6), (2, 2): (-1.7, -1.2)},
}


def under(name, masses, bay, piece):
    """Arched windows in the tall foot of a wall that stands on a slope, as many rows as it has room for."""
    P = []
    for q, x, z, r in ring(masses, bay, lambda i, s, j, L: (i, s, j, L), None):
        if q and q[:2] in FALLS.get(name, {}):
            a, b = FALLS[name][q[:2]]; h = UP[name] - (a + (b - a) * q[2] / max(1, q[3] - 1)); P += [(piece, x, -4.9 * k, z, r) for k in range(3) if h > 4.2 + 4.9 * k]
    return P
