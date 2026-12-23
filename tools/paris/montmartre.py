"""[paris treatment, 23 Dec 2026] Paris: Montmartre (3.4–5.4) and three sights of the boulevards. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).
Its things: tools/paris/montmartre_kit.py. Places are local metres (x east, z south, from the middle of the ride's box), as the engine has them; bearing: the way a thing's front looks."""
import json, math, os
from paris import montmartre_kit as K
from paris.junctions import Lap
BASILICA, FACES = (1738.0, -1318.0), 176      # the middle of the great dome; its south front's bearing
ROUGE, MILL = 3588, 4405


def beyond(M, ROOT):
    """The city beyond the streets that are ridden, each block once: the 1,800 seen from nearest (from the terrace first) with windows, the rest as plain blocks → paris-near-farcity.json, paris-far-farcity.json"""
    d = json.load(open(os.path.join(ROOT, 'routes/scenes/paris-farcity.json'))); w = lambda b: (lambda x, y: min(math.hypot(x - 1700, y + 1200) * .55, abs(M.find(x, y)[1])))(*M.xy(b[0], b[1])); B = sorted(d['blocks'], key=w)
    for n, q in (('near', B[:1800]), ('far', B[1800:])): json.dump({**d, 'blocks': q}, open(os.path.join(ROOT, f'routes/scenes/paris-{n}-farcity.json'), 'w'), separators=(',', ':'))


def apply(S, api):
    z, it = api['z'], api['it']; F, CB, A, D, T = S['street'], S['cityBlocks'], S['avenue'], S['raceDay'], S['oldTown']; items = F['items']; M = Lap(); k = 6371000 * math.pi / 180
    ll = lambda x, y: [round(float(M.la0 - y / k), 6), round(float(M.lo0 + x / M.kx), 6)]; F['kits'].append('models/paris/montmartre.json')
    put = lambda asset, x, y, bearing=0, h=None, at=4850, **o: items.append({'asset': asset, 'atM': at, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(y), 2)], 'yaw': round(-bearing % 360, 1), **({'y': round(float(h), 2)} if h is not None else {}), **o})
    def beside(m, lat): u = M.dir(m); return M.at(m) + [-u[1] * lat, u[0] * lat]      # lat metres to the right of the lap
    look = lambda m, sd=-1: math.degrees(math.atan2(*(lambda u: (-u[1] * -sd, -u[0] * -sd))(M.dir(m))))      # the bearing of who stands on that side and looks at the road
    box = lambda x0, x1, z0, z1, **o: {'pts': [ll(x0, z0), ll(x1, z0), ll(x1, z1), ll(x0, z1)], **o}
    gone = lambda q, a, b, sd, l0=0, l1=99: q.get('atM') is not None and a < q['atM'] < b and q.get('side') == sd and l0 <= q.get('lat', 0) <= l1

    # ---- what stood here before
    S['place'] = [q for q in S['place'] if q['asset'] not in ('fr_sacrecoeur', 'fr_moulin', 'fr_moulinrouge') and not (q['asset'] == 'fr_balustrade' and 5000 < q.get('atM', 0) < 5400) and not (q['asset'] == 'fr_terrasse' and 4560 < q.get('atM', 0) < 5400)]
    CB.setdefault('areas', [])[:0] = [box(1700, 1768, -1385, -1230, drop=True), box(1640, 1700, -1326, -1240, drop=True), box(1240, 1335, -1416, -1379, drop=True), box(925, 990, -1064, -1016, drop=True),      # the basilica's plot, the church's and the square's, the mill's garden, the cabaret's corner
        box(1600, 1706, -1206, -1172, drop=True), box(1500, 1980, -1240, -1040, maxM=9), box(1600, 1672, -1348, -1322, maxM=7.5)]      # the roofs below the terrace stay under the eye; the cafés before the church are low, so that the domes rise over them
    CB.setdefault('sights', []).extend([{'atM': a, 'lat': ll(*BASILICA)[0], 'lon': ll(*BASILICA)[1], 'halfDeg': 1.3, 'underDeg': u} for a, u in ((1290, 2.3), (2980, 3.5))])      # the white domes at the end of the boulevards
    CB['sights'] += [{'atM': 4935, 'lat': 48.85837, 'lon': 2.29448, 'halfDeg': 7, 'underDeg': 2, 'farDeg': .5}]      # the tower against the sunset, from the lane under the square
    beyond(M, api['ROOT']); CB['far']['file'] = 'routes/scenes/paris-near-farcity.json'; S['farCity']['file'] = 'routes/scenes/paris-far-farcity.json'
    for q in S['farCity']['keepOut']:
        if q[2] == 130 and abs(q[0] - 48.88671) < 1e-4: q[2] = 150
    # the old street's houses: none on the open side, none before the mill's garden; the lane under the square has them on its outer side only
    out = []
    for q in T['stretches']:
        if q['fromM'] == 4960: out.append({**q, 'fromM': 4984, 'toM': 5040, 'sides': ['right']})
        else: out.append({**q, **({'gaps': [[4366, 4422, 'left']]} if q['fromM'] < 4400 < q['toM'] else {})})
    T.update(stretches=out, reachM=450, open=[[*ll(1737, -1318), 30]], strings=[[a, b, e] for a, b, e in T['strings'] if a != 4990])
    st = lambda a, b, l, r: {'fromM': a, 'toM': b, 'left': 3.6, 'right': 3.6, 'walkL': l, 'walkR': r, 'beyondL': 'none', 'beyondR': 'none'}
    A['stretches'] += [st(4960, 4984, 2.4, 2.4), st(4984, 5040, 2.4, 0), st(5040, 5130, 2.4, 2.4)]; A['stretches'].sort(key=lambda q: q['fromM'])
    S['mountainRoad']['guardwalls'] = [{**q, 'fromM': 5240} for q in S['mountainRoad']['guardwalls'] if q['toM'] > 5240]
    S['treeRows'] = [q for q in S['treeRows'] if not (q['lateralM'] == 6.6 and (2950 < q['fromM'] < 3120 or 3200 < q['fromM'] < 3310))]      # (the row that stands before them)
    S['treeRows'] += [{'fromM': m, 'toM': m + .5, 'lateralM': l, 'everyM': 5, 'species': ['platane0'], 'sides': 'right', 'scale': c} for m, l, c in ((4972, 9.4, .62), (4978, 13.5, .72), (4826, 12.5, .5), (4818, 10.5, .46))]      # (before the first house's bare side; two in the yard north of the church)
    # ---- the race: the summit's gate before the domes, people where they hide nothing
    S['noGantryM'] = [4790]; D['kom'] = [{**q, 'atM': 4698} for q in D['kom']]; crowd = []
    for q in D['crowd']:
        if q['fromM'] == 4480: crowd += [{**q, 'toM': 4800, 'rows': 2}, {**q, 'fromM': 4800, 'toM': 4862, 'rows': 2, 'sides': 'right', 'perM': .7}, {**q, 'fromM': 4800, 'toM': 4905, 'rows': 2, 'sides': 'left', 'perM': .7}, {**q, 'fromM': 4892, 'toM': 5044, 'rows': 1, 'sides': 'right', 'perM': .6}, {**q, 'fromM': 5010, 'toM': 5300, 'rows': 2, 'sides': 'left', 'perM': .6}]
        else: crowd.append({**q, 'perM': .7} if q['fromM'] == 3640 else q)
    D['crowd'] = crowd; D['barriers'] = [r for q in D['barriers'] for r in ([{**q, 'toM': 4905}, {'fromM': 4905, 'toM': 5042, 'sides': 'right'}, {'fromM': 5000, 'toM': 5238, 'sides': 'left'}, {'fromM': 5238, 'toM': q['toM']}] if q['fromM'] < 4900 < q['toM'] else [q])]
    S['boards'] = [q for q in S['boards'] if q.get('title') != 'Sacré-Cœur']

    # ---- the basilica, its terrace and stairs, people on them, lamps
    put('cm_basilique', *BASILICA, FACES, 124.35, 4850, parts=K.DOMES); X, Z = K.PARVIS; put('cm_parvis', X, Z, 0, 110, 5140)
    for a, b, n in ((-4.2, 5.8, 1), (3.0, 12.4, 2), (-2.5, 17.0, 1), (3.6, 19.8, 2)):      # on the stairs, looking south
        i = min(41, max(0, round((b - (0 if b < 5.6 else 2.2 if b < 13.4 else 4.4)) / .4))); put(f'cm_assis{n}', X + .5 + a, Z + b, 180, 121.35 - 7.75 / 42 * i, 5140)
    put('cm_accordeon', X - 8.8, -1227.2, 176, None, 5140); put('cm_groupe2', X + 8.6, -1227.6, 200, None, 5150)
    for x in (-24, -10.5, 11.5, 25): put('lamp_single', X + x, Z - 2.2, 0, 121.37, 5140)
    for x, b in ((-17, 170), (17, 190)): put('cm_groupe1', X + x, Z - 4, b, 121.36, 5140)

    put('cm_jardin', *K.JARDIN, 0, 110, 5190); put('cm_collines', 0, 0, 0, 30, 4900)      # (the lawns up to the terrace; the city's far rim)
    for m, l in ((5162, 13), (5186, 13), (5210, 13), (5174, 20), (5200, 20)): items.append(it('lamp_single', m, 'left', lat=l, r=.4, up=2.2))
    # ---- the square: the old church, planes, painters, tables under parasols and bulbs, a few stalls
    q = K.SQ; h = q['y']; X, Z = K.PLACE; put('cm_place', X, Z, 0, 120, 4875); put('cm_eglise', 1669, -1312, 90, 123.7, 4845)
    for i, (x, y) in enumerate(K.TREES): s, l = M.find(x, y); S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 2), 'everyM': 5, 'species': ['platane0', 'platane1'][i % 2:i % 2 + 1], 'sides': 'right', 'scale': (.62, .7, .58, .66, .6, .64)[i]})
    cafe = [(x, y) for y in (-6.4, -2.6, 1.6) for x in (-25, -20.6, -16.2, -11.6)]
    cafe += [(-4, -14.6), (.6, -15), (5.2, -14.8), (-7.6, -9.6), (3.4, 8.2), (8, 8.6)]
    for i, (x, y) in enumerate(cafe): put('cafe', X + x, Z + y, 8 * (i % 3) - 8, h + .02, 4880); put(('cm_parasol1', 'cm_parasol1', 'cm_parasol2')[i % 3], X + x, Z + y, 0, h, 4880)
    for i, (x, y, b) in enumerate(((13.4, -12.6, 268), (14.2, -8.0, 262), (13.8, -3.4, 275), (14.4, 1.4, 266), (13.6, 6.0, 280), (8.4, -14, 300))): put(f'cm_peintre{i % 3 + 1}', X + x, Z + y, b, h, 4870)
    for x, y, b in ((-22, 11.5, 0), (-17.6, 11.8, 0), (-6.5, 12.6, 0), (3.2, 12.4, 0)): put(f'cm_etal{1 + int(x) % 2}', X + x, Z + y, b, h, 4900)
    for i, (x, y, b) in enumerate(((-20, 8.6, 180), (-5.5, 9.6, 190), (2, 8.8, 160), (10.6, -9.6, 90), (10.8, -1.4, 80), (-3, -5, 40), (3.4, 2.2, 250), (-8, 3.4, 300))): put(f'cm_groupe{i % 2 + 1}', X + x, Z + y, b, h, 4880)
    for x, y, b in ((-18.5, -4.5, 0), (-18.5, 0, 0), (-18.5, 4.4, 0), (1.5, -5, 90), (-1.5, 2.5, 0), (7.5, 1.5, 90)): put('cm_guinguette', X + x, Z + y, b, h, 4880)
    for x, y in ((16.6, -18.6), (16.6, 14.6), (-5, -17.8), (-30, 14)): put('lamp_single', X + x, Z + y, 90, h, 4880)
    for x, y in ((-23, 17.4), (-8, 17.4), (6, 17.4)): put('parkbench', X + x, Z + y, 180, h, 4900)

    for x, y in ((1690.5, -1329), (1690.8, -1324.6), (1686.4, -1327)): put('buis_rouge', x, y, 90, None, 4825)

    # ---- the balustrade over the roofs, lamps on the pavement before it
    def along(a, b, lat, step, f):
        m, i = a, 0
        while m < b: f(m, i); p = beside(m, lat); i += 1; m = next((m + d * .1 for d in range(200) if math.dist(p, beside(m + d * .1, lat)) >= step), b)
    old = [q for q in items if q['asset'] == 'lamp_single' and 4900 < q['atM'] < 5236]; items[:] = [q for q in items if not any(q is o for o in old) or q.get('xz')]
    G = K.Land(); walk = lambda m: round(G(*beside(m, 2)) + .27, 2)      # (the pavement's own height: past its edge the ground lies lower)
    along(4909, 4992, -6.45, 4.0, lambda m, i: items.append(it('cm_balus', round(m, 2), 'left', lat=6.45, r=.1, rot=180, y=walk(m))))
    along(5046, 5237, 6.45, 4.0, lambda m, i: items.append(it('cm_balus', round(m, 2), 'right', lat=6.45, r=.1, rot=180, y=walk(m))))
    for m in (4922, 4950, 4978): items.append(it('lamp_single', m, 'left', lat=5.6, r=.4))
    for m in (5060, 5088, 5116, 5144, 5172, 5200, 5228): items.append(it('lamp_single', m, 'right', lat=5.6, r=.4))
    for m in (5024, 5074, 5102, 5130, 5186, 5214): items.append(it('lamp_single', m, 'left', lat=6.3, r=.4))
    for m, n in ((5096, 1), (5136, 2), (5180, 1), (4936, 2)): items.append(it(f'cm_groupe{n}', m, 'right' if m > 5000 else 'left', lat=5.1, r=.4, rot=180))
    for m in range(5050, 5128, 4): items.append(it('cm_rempart', m, 'left', lat=8.7, r=.1)); [items.append(it('cm_vigne', m, 'left', lat=l, r=.1)) for l in (11.4, 13.6, 15.8)]
    for m in range(5154, 5236, 4): items.append(it('cm_muret', m, 'left', lat=8.7, r=.1))
    S.setdefault('viewLanes', []).extend({'lat': ll(x, y)[0], 'lon': ll(x, y)[1], 'widthM': 30} for x in range(1580, 1880, 40) for y in (-1180, -1140, -1100, -1060)); S['viewLanes'] += [{'lat': ll(x, y)[0], 'lon': ll(x, y)[1], 'widthM': 26} for x in (1660, 1695, 1730, 1765) for y in (-1228, -1258, -1290)]

    # ---- under the balustrade the roofs of Paris, row behind row, down to the plain; hedges and vines on the bank before them
    CB['areas'][:0] = [{'pts': [ll(*p) for p in ((1540, -1212), (1600, -1212), (1625, -1200), (1730, -1204), (1730, -1132), (1850, -1140), (1850, -1052), (1540, -1052))], 'drop': True}, box(1784, 1808, -1277, -1250, drop=True)]; r_ = api['R'].__class__(77); rows = ((-1184, 1551, 1716), (-1163, 1546, 1724), (-1141, 1552, 1738), (-1119, 1548, 1846), (-1096, 1556, 1850), (-1072, 1548, 1846)); last = -1
    for j, (y, x0, x1) in enumerate(rows):
        x = x0 + 4 * (j % 2)
        while x < x1:
            i = r_.choice([q for q in range(4) if q != last]); last = i; w = (15, 21, 27, 18)[i]
            if x + w > x1 + 6: break
            cx, cy = x + w / 2, y + r_.uniform(-1.5, 1.5); ridge = min(115.3 - (cy + 1184) * .085 + r_.uniform(-1.1, .5) + (1.6 if cx < 1612 else 0), G(cx, cy) + 15.5); put(f'cm_toit{i}', cx, cy, 180 * r_.randrange(2) + r_.uniform(-5, 5) + (14 if cx < 1612 else 0), ridge, 5080); x += w + (r_.choice((.1, .1, 5.5)))
    for m in range(5048, 5236, 4): items.append(it('buis_rouge', m, 'right', lat=8.2, r=.1)); [items.append(it('cm_vigne', m, 'right', lat=l, r=.1, up=-.62)) for l in (10.6,)]
    for a, b, side, ls in ((4906, 4964, 'right', (8.6, 11, 13.4)), (5238, 5312, 'left', (9.6, 12.2, 14.8, 17.4, 20))):      # the banks beside the basilica: vines in rows where bare ground had shown
        for m in range(a, b, 4): [items.append(it('cm_vigne', m, side, lat=l, r=.1)) for l in ls]
    # ---- the old street's bare end walls
    # (each house as the engine stands it: middle of its front, its turn, half its breadth, which way its bare end looks along the lap; read off a running ride: terrain.oldTown.plan.houses)
    for n, (m, x, y, h, turn, half, way) in enumerate(((3654, 998.44, -1027.65, 69.07, -2.157, 5.38, -1), (3654, 1008.18, -1020.27, 69.05, .985, 4.62, -1), (4422, 1335.84, -1374.01, 106.76, 2.685, 3.83, -1), (4984, 1632.36, -1255.90, 118.27, 2.995, 4.30, -1), (5400, 1834.38, -1417.64, 109.16, -1.266, 3.39, -1), (5400, 1848.29, -1423.37, 109.07, 1.875, 5.15, -1), (5040, 1626.94, -1213.24, 116.73, -.476, 3.17, 1))):
        c, q_ = math.cos(turn), math.sin(turn); u = M.dir(m + 1.5); k_ = 1 if (c * u[0] - q_ * u[1]) * way > 0 else -1; e = (c * k_, -q_ * k_); d = half + .16; put(f'cm_pignon{n}', x + e[0] * d + q_ * 5.3, y + e[1] * d + c * 5.3, math.degrees(math.atan2(e[0], -e[1])), h, m)
    for m, l in ((5238, 10.5), (5247, 13.5), (5256, 10.5)): S['treeRows'].append({'fromM': m, 'toM': m + .5, 'lateralM': l, 'everyM': 5, 'species': ['marronnier0'], 'sides': 'left', 'scale': .58})
    T['thinShadow'] = True

    # ---- the red cabaret on the corner, its sails turning
    p = beside(ROUGE, -9.2); b = look(ROUGE); y = M.y(ROUGE) - .1; put('cm_rouge', *p, b, y, ROUGE)
    def spin(asset, p, b, y, zc, r, hy, rpm, x0=0):      # its hub: r before the mill's own middle, which stands zc behind the front; both mills are turned towards who comes
        t, a = math.radians(K.TURN), math.radians(-b); lx, lz = x0 + math.sin(t) * r, zc - math.cos(t) * r; q = (p[0] + lx * math.cos(a) + lz * math.sin(a), p[1] + lz * math.cos(a) - lx * math.sin(a)); F['movers'].append({'kind': 'spin', 'asset': asset, 'at': ll(*q), 'y': round(float(y + hy), 2), 'yaw': round((-b - K.TURN) % 360, 1), 'rpm': rpm})
    spin('cm_ailes', p, b, y, 1.5, 5.8, 21.6, 3.2, K.MILLX)
    items[:] = [q for q in items if not (gone(q, 3566, 3612, 'left') and q['asset'].startswith('lamp'))]
    for m in (3569, 3609): items.append(it('lamp_double', m, 'left', lat=5.6, r=.5, rot=90))
    for m, n in ((3578, 2), (3584, 1), (3592, 2), (3600, 1)): items.append(it(f'cm_groupe{n}', m, 'left', lat=8.2, r=.4, rot=(0, 160, 200, 90)[m % 4]))
    # ---- the wooden mill of the Rue Lepic over its little vineyard
    p = beside(MILL, -9.6); b = look(MILL); y = M.y(MILL) - .1; put('cm_moulin', *p, b, y, MILL); spin('cm_voiles', p, b, y, 4.25, 5.65, 15.6, 2.2)
    for m in range(4368, 4395, 4): items.append(it('cm_muret', m, 'left', lat=6.6, r=.1)); [items.append(it('cm_vigne', m, 'left', lat=l, r=.1)) for l in (9.6, 12.2, 14.8, 17.4, 20)]
    items.append(it('lamp_single', 4396, 'left', lat=5.4, r=.4)); items.append(it('cm_chat', 4380.6, 'left', lat=6.55, r=.1, rot=16, up=1.17))

    # ---- the boulevards: the park's round pavilion and gilded fence, the covered market on the promenade, a theatre
    items.append(it('cm_rotonde', 1782, 'right', lat=21.6, r=7)); CB['areas'].insert(0, {'pts': [ll(*beside(1782 + a, l)) for a, l in ((-14, 4), (14, 4), (14, 36), (-14, 36))], 'drop': True})
    for m in (1767.6, 1796.4): items.append(it('cm_portail', m, 'right', lat=14.2, r=.1))
    for a, b in ((1622, 1759), (1804.6, 1972)):
        for i in range(int((b - a) / 5)): m = a + 2.5 + i * (b - a) / int((b - a) / 5); items.append(it('cm_grille', round(m, 1), 'right', lat=14.2, r=.1))
    items[:] = [q for q in items if not (gone(q, 2845, 2879, 'right', 5, 14) and not q['asset'].startswith('cm_'))]; S['treeRows'] = [q for q in S['treeRows'] if not (2843 < q['fromM'] < 2881)]
    items.append(it('cm_halle', 2862, 'right', lat=9.3, r=.1, parts=K.HALLE)); [items.append(it(f'cm_groupe{n}', m, 'right', lat=l, r=.4, rot=r)) for m, l, n, r in ((2847, 8.4, 1, 60), (2856, 5.6, 2, 180), (2868, 5.5, 1, 170), (2878, 10, 2, 250))]
    items[:] = [q for q in items if not (gone(q, 7679, 7701, 'right') and (q['asset'].startswith('sh_') or q['asset'] == 'porte')) and not (gone(q, 7680, 7699, 'right', 0, 5.4))]
    put('cm_theatre', 2.85, -801.63, 162.75, None, 7689.7)
    for d in (-9.4, 9.4): put('porte', 2.85 + d * math.cos(math.radians(162.75)), -801.63 + d * math.sin(math.radians(162.75)), 162.75, None, 7690)
    for m, n in ((7683, 1), (7689, 2), (7695, 1)): items.append(it(f'cm_groupe{n}', m, 'right', lat=4.8, r=.4, rot=(170, 200, 90)[m % 3]))
