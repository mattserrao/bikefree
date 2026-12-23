"""[paris treatment, 23 Dec 2026] Paris: the Seine, the Louvre and the Tuileries (12.3-14.5 km). apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).
What stands here is a street kit, tools/paris/seine_kit.py → models/paris/seine.json. The river's own outline is written to tools/paris/seine_water.json; after changing it, or the levelled grounds below: python3 tools/build_terrain_grid.py paris"""
import json, math, os, re
R_ = 6371000 * math.pi / 180
LEVEL, QUAY = 28.0, 33.0      # the water, the streets beside it
# the quays' upper walls, in metres from the route's middle (x east, z south): the right bank by the road, the left bank over the water
WEST = [(-1120, 1195), (-608, 1150), (-316, 1165), (-141, 1162), (-51, 1162), (36, 1203), (72, 1221)]; EAST = [(1000, 1659), (1047, 1673), (1290, 1748), (1650, 1890)]
FAR = [(-1120, 1319), (-608, 1274), (-316, 1291), (-141, 1300), (-14, 1352), (365, 1513), (742, 1690), (972, 1788), (1300, 1905), (1590, 2020)]
WALL = 13.0      # the parapet, metres right of the road's middle


class Ground:
    """The road's line as the world has it: at(s, lat) → x, z; ele(s); ll(x, z) → lat, lon."""
    def __init__(g, root):
        g.p = p = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(os.path.join(root, 'routes/parks/paris.gpx')).read())]
        g.la0, g.lo0 = [(min(q[i] for q in p) + max(q[i] for q in p)) / 2 for i in (0, 1)]; g.kx = R_ * math.cos(math.radians(g.la0)); g.q = [g.xz(a, b) for a, b, _ in p]; g.d = [0]
        for a, b in zip(g.q, g.q[1:]): g.d.append(g.d[-1] + math.dist(a, b))
    def xz(g, la, lo): return ((lo - g.lo0) * g.kx, -(la - g.la0) * R_)
    def ll(g, x, z): return [round(g.la0 - z / R_, 7), round(g.lo0 + x / g.kx, 7)]
    def _i(g, s):
        i = min(len(g.d) - 2, max(0, int(s / g.d[-1] * (len(g.d) - 1))))
        while i > 0 and g.d[i] > s: i -= 1
        while i < len(g.d) - 2 and g.d[i + 1] < s: i += 1
        return i, (s - g.d[i]) / (g.d[i + 1] - g.d[i] or 1)
    def ele(g, s): i, t = g._i(s); return g.p[i][2] + (g.p[i + 1][2] - g.p[i][2]) * t
    def at(g, s, lat=0):
        i, t = g._i(s); a, b = g.q[i], g.q[i + 1]; u, v = g.q[max(0, i - 1)], g.q[min(len(g.q) - 1, i + 2)]; L = math.dist(u, v); fx, fz = (v[0] - u[0]) / L, (v[1] - u[1]) / L
        return a[0] + (b[0] - a[0]) * t - fz * lat, a[1] + (b[1] - a[1]) * t + fx * lat


def terrain(S, g):
    """The river to the foot of its walls, the road's bench cut straight, the garden and the court level (the elevation model had both 3 to 8 m under the streets round them)."""
    T = S['terrainBuild']; near = WEST + [g.at(s, WALL) for s in range(12360, 13201, 40)] + EAST
    off = lambda L, k: [(x, z) if i in (0, len(L) - 1) else (x + (L[i + 1][1] - L[i - 1][1]) / math.dist(L[i + 1], L[i - 1]) * k, z - (L[i + 1][0] - L[i - 1][0]) / math.dist(L[i + 1], L[i - 1]) * k) for i, (x, z) in enumerate(L)]
    ring = off(near, 5) + off(FAR, 4)[::-1]
    path = 'tools/paris/seine_water.json'; json.dump({'level': LEVEL, 'rings': [[g.ll(*p) for p in ring]]}, open(os.path.join(S['_root'], path), 'w'))
    T['waterFile'] = path; T['walledRiver'] = {**T['walledRiver'], 'halfM': 48}; T.setdefault('lakeLevels', []).append({'lat': g.ll(520, 1510)[0], 'lon': g.ll(520, 1510)[1], 'level': LEVEL})
    brg = 116.4; T.setdefault('levels', []).extend([[*g.ll(268, 1100), brg, 776, 152, 33.2], [*g.ll(955, 1441), brg, 425, 118, 32.7], [*g.ll(868, 1530), brg, 480, 26, 32.6], [*g.ll(-20, 1172), 118, 190, 17, 31.75]])
    S['ledge'] = S.get('ledge', []) + [{'fromM': 12290, 'toM': 13190, 'benchM': 13.6, 'wall': 0, 'wallM': 0, 'drop': 3, 'dropM': 9}]


OFF = (-1.5, .5)      # (the world's middle lies this far from the line's own: the lap closes over a few metres of road)
rot = lambda nx, nz: math.degrees(math.atan2(-nx, -nz))      # a front that looks towards (nx, nz)
along = lambda dx, dz: math.degrees(math.atan2(-dz, dx))      # a thing whose length lies along (dx, dz)


class Line:
    """A polyline by its length: at(t, out) → x, z and the way it runs."""
    def __init__(s, pts): s.p = pts; s.d = [0]; [s.d.append(s.d[-1] + math.dist(a, b)) for a, b in zip(pts, pts[1:])]; s.L = s.d[-1]
    def at(s, t, out=0): i = next((i for i in range(1, len(s.d)) if s.d[i] >= t), len(s.d) - 1); a, b = s.p[i - 1], s.p[i]; L = s.d[i] - s.d[i - 1]; q = (t - s.d[i - 1]) / L; f = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return a[0] + (b[0] - a[0]) * q - f[1] * out, a[1] + (b[1] - a[1]) * q + f[0] * out, f
    def hit(s, x, z, dx, dz):      # where a ray from (x, z) meets it → its length there, the ray's
        for i, (a, b) in enumerate(zip(s.p, s.p[1:])):
            ex, ez = b[0] - a[0], b[1] - a[1]; D = dx * ez - dz * ex
            if abs(D) < 1e-9: continue
            r, q = ((a[0] - x) * ez - (a[1] - z) * ex) / D, ((a[0] - x) * dz - (a[1] - z) * dx) / D
            if r > 0 and 0 <= q <= 1: return s.d[i] + q * (s.d[i + 1] - s.d[i]), r


def bridges(g):
    """The four crossings: [name, bay or whole, near x, z, dx, dz, length, metre of the route]. Their real places and headings; from our parapet to the wall over the water."""
    far, out = Line(FAR), []
    for name, asset, a, b, s in (('concorde', 'sn_archA', (54, 1212), (-14, 1352), 12216), ('foot', 'sn_foot', None, (-60, 127), 12627), ('royal', 'sn_royal', None, (-50, 102), 13047), ('carrousel', 'sn_archC', (1019, 1665), (972, 1788), 13267)):
        a = a or g.at(s, WALL); d = b if b[0] < 0 and b[1] < 500 else (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L); t, r = far.hit(*a, *d); out.append((name, asset, a[0], a[1], d[0], d[1], r, s))
    return out


# the arcades of the Rue de Rivoli: from–to along the route, the streets between them left open
ARCADE = [(13641, 13692), (13706, 13826), (13846, 14220), (14237, 14485)]; FRONT = 7.3


def apply(S, api):
    ROOT, z, it = api['ROOT'], api['z'], api['it']; g = Ground(ROOT); S['_root'] = ROOT; terrain(S, g); S.pop('_root')
    F, CB = S['street'], S['cityBlocks']; items, every, movers = F['items'], F['every'], F['movers']; F['kits'].append('models/paris/seine.json')
    put = lambda asset, x, zz, r, y=None, s=13000, **o: items.append({'asset': asset, 'atM': s, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(x + OFF[0], 2), round(zz + OFF[1], 2)], 'yaw': round(r, 2), **({} if y is None else {'y': round(y, 2)}), **o})
    by = lambda asset, s, lat, up=None, **o: items.append(it(asset, round(s, 1), 'left' if lat < 0 else 'right', lat=round(abs(lat), 2), r=o.pop('r', .1), **({} if up is None else {'y': round(g.ele(s) + up, 2)}), **o))
    ll = lambda x, zz: g.ll(x, zz); box = lambda x, zz, dx, dz, w, d: [ll(x + dx * u - dz * v, zz + dz * u + dx * v) for u, v in ((-w, 0), (w, 0), (w, d), (-w, d))]
    span = lambda a, b, step: [a + (b - a) * (i + .5) / max(1, round((b - a) / step)) for i in range(max(1, round((b - a) / step)))]
    near, far, BR = Line(WEST + [g.at(s, WALL) for s in range(12290, 13221, 10)] + EAST), Line(FAR), bridges(g); lights = []

    # ---- what stood here before
    OLD = ('fr_louvre', 'fr_pavillon', 'fr_guichet', 'fr_pyramide', 'fr_carrousel'); S['place'] = [q for q in S['place'] if not (q['asset'] in OLD or q['asset'] == 'fr_balustrade' and 12300 < q.get('atM', 0) < 13200)]
    drop = [[ll(x, zz) for x, zz in P] for P in (near_ring(near, far),)]      # nothing of the map stands in the river (two houseboats had been built up as houses) nor on its lower quays
    u, v = (.9011, .4337), (-.4337, .9011); C = (1097, 1497); court = lambda a, b: (C[0] + u[0] * a + v[0] * b, C[1] + u[1] * a + v[1] * b)      # the palace's own axes: a towards the pyramid, b towards the river; the road crosses at a = 0
    drop.append([ll(*court(a, b)) for a, b in ((-275, -128), (440, -128), (440, 128), (-275, 128))]); drop += [[ll(*g.at(s, l)) for s, l in [(a - 8 + (b - a + 16) * i / 12, 1) for i in range(13)] + [(a - 8 + (b - a + 16) * i / 12, 64) for i in range(12, -1, -1)]] for a, b in ARCADE]
    CB['areas'] = CB.get('areas', []) + [{'pts': p, 'drop': True} for p in drop]
    f = os.path.join(ROOT, S['farCity']['file']); D = json.load(open(f)); n0 = len(D['blocks'])      # (and no plain block of the far city between the water and the fronts built below)
    def clear(b): x, zz = g.xz(b[0], b[1]); t = min((math.dist((x, zz), far.at(k)[:2]), k) for k in range(0, int(far.L), 20)); return t[0] > 135 or zz < 1100
    D['blocks'] = [b for b in D['blocks'] if clear(b)]
    if len(D['blocks']) < n0: json.dump(D, open(f, 'w'), separators=(',', ':'))

    # ---- the right bank: flags, walls and the lower quay; the parapet, open at the bridges
    open_ = [(x + dx * 0, zz, 10 if a == 'sn_royal' else 18 if n == 'concorde' else 16 if n == 'carrousel' else 5) for n, a, x, zz, dx, dz, L, s in BR]
    for t in span(WL := near.d[3], near.L, 6):
        x, zz, q = near.at(t); sm = 12216 if x < 200 else 13250 if x > 990 else None
        if sm is None: continue
        put('sn_quay', x, zz, rot(q[1], -q[0]), 32.15 if x < 200 else 32.7, sm)
        if all(math.dist((x, zz), (a, b)) > w for a, b, w in open_): put('sn_para', x, zz, rot(q[1], -q[0]), 32.2 if x < 200 else 32.75, sm)
    for s in span(12262, 13204, 6):
        by('sn_quay', s, WALL, .17, scale=1.01); x, zz = g.at(s, WALL)
        if all(math.dist((x, zz), (a, b)) > w for a, b, w in open_): by('sn_para', s, WALL, .2)
    for n, a, x, zz, dx, dz, L, s in BR:
        w = {'sn_archA': 17.4, 'sn_royal': 9.4, 'sn_archC': 15.6, 'sn_foot': 4.7}[a]; y = {'concorde': 32.4, 'foot': 33.15, 'royal': 33.2, 'carrousel': 32.85}[n]; r = along(dx, dz)
        if n == 'foot': put(a, x + dx * L / 2, zz + dz * L / 2, r, y, s, scale=round(L / 132, 4)); lights.append((x + dx * L / 2, zz + dz * L / 2, dx, dz, L / 2, 6, 3, (1, .8, .52), .5))
        elif n == 'royal':
            put(a, x + dx * L / 2, zz + dz * L / 2, r, y, s, scale=round(L / 126.73, 4)); lights.append((x + dx * L / 2, zz + dz * L / 2, dx, dz, L / 2, w * .8, 8, (1, .78, .5), .75))
            for i in range(6): t = L * i / 5; [put('sn_blamp', x + dx * t - dz * q * (w - .6), zz + dz * t + dx * q * (w - .6), r, y + 2.5 * (1 - (2 * t / L - 1) ** 2), s) for q in (-1, 1)]
        else:
            k = L / 5
            for i in range(5): put(a, x + dx * k * (i + .5), zz + dz * k * (i + .5), r, y, s, scale=round(k / {'sn_archA': 156 / 5, 'sn_archC': 131.67 / 5}[a], 4))
            for i in range(6):
                for q in (-1, 1): h = w - .6; put('sn_blamp', x + dx * k * i - dz * q * h, zz + dz * k * i + dx * q * h, r, y, s)
            lights.append((x + dx * L / 2, zz + dz * L / 2 , dx, dz, L / 2, w * .8, 7, (1, .78, .5), .75))
        for q in (-1, 1): put('sn_pylon', x - dz * q * (w + 1), zz + dz * 0 + dx * q * (w + 1), r + 90, y - .1, s)
    k = 0
    for a, b in ((12318, 12452),):
        for s in span(a, b, 2.25):
            k += 1
            if k % 5: by('sn_books', s, WALL - .06, .22)
    for s in span(12300, 13190, 26): by('sn_qlamp', s, WALL + 6.6, -2.9)
    for i, s in enumerate((12390, 12470, 12700, 12742, 12880, 12975, 13120)): by(f'sn_peniche{i % 3}', s, WALL + 11.2, None, face='along', rot=180 * (i % 2)); items[-1]['y'] = LEVEL
    S['streetPeople']['zones'] += [z(12300, 13110, side='right', per100=9, walk=[1, 5.5])]

    # ---- the left bank: walls and lamps, trees, houses, the station with its clocks, the assembly at the bridge's end, the academy's dome down the river
    at_ = lambda t, out: far.at(t, out); ends = {n: far.hit(x, zz, dx, dz)[0] for n, a, x, zz, dx, dz, L, s in BR}; t0, t1 = far.d[2], far.d[9]; tx = lambda X: next(t for t in range(0, int(far.L)) if far.at(t)[0] >= X)
    for t in span(t0, t1, 20): x, zz, q = at_(t, -9); put('sn_farquay', x, zz, rot(q[1], -q[0]), QUAY, 12300 if x < 300 else 12800 if x < 800 else 13100); lights.append((*at_(t, -1)[:2], *q, 3, 6, 5.5, (1, .80, .5), 1))
    x, zz, q = at_(ends['concorde'], 40); d = BR[0][4:6]; put('sn_temple', x, zz, rot(-d[0], -d[1]), QUAY - .2, 12216); lights.append((x, zz, *q, 18, 14, 22, (1, .8, .52), .95)); busy = [(ends['concorde'] - 34, ends['concorde'] + 34)]
    o0 = tx(478); w = 21 * 1.06; b = 12.6 * 1.06; t = o0 + w / 2      # the station, a little larger than life
    for i in range(11): t_ = o0 + w / 2 if i == 0 else o0 + w + 9 * b + w / 2 if i == 10 else o0 + w + (i - .5) * b; x, zz, q = at_(t_, 27); put('sn_clock' if i in (0, 10) else 'sn_orsay', x, zz, rot(q[1], -q[0]), QUAY, 12850, scale=1.06); lights.append((x, zz, *q, 11 if i in (0, 10) else 6.5, 12, 34 if i in (0, 10) else 26, (1, .80, .5), 1))
    busy.append((o0 - 9, o0 + 2 * w + 9 * b + 9)); dm = tx(1238); x, zz, q = at_(dm, 40); put('sn_dome', x, zz, rot(*(lambda a, b: (a / math.hypot(a, b), b / math.hypot(a, b)))(900 - x, 1600 - zz)), QUAY, 13150, scale=1.45); lights.append((x, zz, *q, 14, 20, 66, (1, .82, .55), 1)); busy.append((dm - 74, dm + 74)); busy += [(ends[n] - w_, ends[n] + w_) for n, w_ in (('royal', 13), ('carrousel', 19))]
    W = (16.0, 12.6, 19.2, 16.0, 12.6); t, i = t0 + 4, 0
    while t < t1 - 20:
        k = (i * 7 + i // 5) % 5; w = W[k]; hit = next((e for a, e in busy if a < t + w and t < e), None)
        if hit: t = hit; continue
        x, zz, q = at_(t + w / 2, 25 + (i % 3 == 0) * .6); put(f'sn_house{k}', x, zz, rot(q[1], -q[0]), QUAY - .1 + (i * 5 % 4) * .55, 12300 if x < 300 else 12800 if x < 800 else 13100); lights.append((x, zz, *q, w / 2, 12, 24, ((1, .74, .44), (1, .82, .58), (1, .70, .40))[i % 3], (.55, .8, .4, .7)[i % 4])); t += w + .05; i += 1
        if i % 6 == 0: t += 11

    # ---- on the water: glass boats going down and coming back, each under its own arch; cars along the far quay
    mid = [(x + dx * L * .5, zz + dz * L * .5, dx, dz) for n, a, x, zz, dx, dz, L, s in BR]; mid = [(-560, 1212, 0, 1), (-180, 1229, 0, 1), *mid, (1290, 1828, -.35, .94), (1560, 1950, -.4, .9)]
    for off, back, starts in ((-25, False, (0, 460, 930, 1500, 2150)), (.5, True, (380, 1150, 1900))):
        P_ = [ll(x + dx * off + OFF[0], zz + dz * off + OFF[1]) for x, zz, dx, dz in mid]
        for a in starts: movers.append({'kind': 'line', 'cars': ['sn_boat'], 'path': P_[::-1] if back else P_, 'y': LEVEL, 'speed': 3.6, 'offsetM': a, 'restM': 120})
    P_ = [ll(*at_(t, 15)[:2]) for t in range(int(t0), int(t1), 60)]
    for back, a in ((False, 0), (True, 90)): movers.append({'kind': 'line', 'cars': ['sedan', 'hatch', 'sedan', 'suv', 'hatch', 'bus', 'sedan', 'hatch'], 'gapM': 74, 'path': P_[::-1] if back else P_, 'y': QUAY + .1, 'trackM': 3, 'speed': 9, 'offsetM': a, 'paints': ['#c9ccce', '#7f9fb4', '#1d2024', '#a33a36', '#f1f2f0']})
    CB['riverLights'] = {'box': [*ll(-1150, 1000), *ll(1720, 2120)], 'cellM': 6, 'level': LEVEL, 'sky': ['#16295a', '#56587f'], 'k': 1, 'soft': True, 'banks': [{'pts': box(x, zz, dx, dz, w, d), 'H': round(h + 5, 1), 'color': list(c), 'k': k} for x, zz, dx, dz, w, d, h, c, k in lights]}

    S['palette'].update(water='#2a4247', shallowWater='#34505a')

    # ---- planes: along the garden's terrace on the left and in front of the houses over the water; none on the right, where the river is
    T = S['treeRows'] = [q for q in S['treeRows'] if not (12262 <= q['fromM'] < 14520)]
    row = lambda a, b, lat, side, e=10, sp=('platane0', 'platane1'), **o: T.append({'fromM': a, 'toM': b, 'lateralM': round(lat, 1), 'everyM': e, 'species': list(sp), 'sides': side, **o})
    row(12300, 13160, 17.5, 'left', 11, ('marronnier0', 'platane0'), rows=2, rowM=9, scale=.86)
    for s in range(12300, 13200, 50):
        x, zz = g.at(s + 25); a, b = g.at(s + 20), g.at(s + 30); L = math.dist(a, b); h = far.hit(x, zz, -(b[1] - a[1]) / L, (b[0] - a[0]) / L)
        if h and not o0 - 12 < h[0] < o0 + 175: row(s, s + 49, h[1] + 7.5, 'right', 12, scale=.72)

    for q in S['paving']:      # (the court has its own flags beyond the road's stone)
        if q['fromM'] == 13120: q['reachM'] = 26
        if q['fromM'] == 12260: q['reachM'] = 48      # (stone to the river's wall and under the terrace: no grass is planted there)
    # ---- the terrace of the garden over the river road
    for s in span(12296, 13188, 6): by('sn_terr', s, -11.4, .2)
    for s in span(12302, 13180, 30): by('sn_urn', s, -11.9, 3.75)

    # ---- the palace: two long wings, the ride through an arch in each, a third closing the court; pavilions where they turn
    N, S_ = (1141, 1406), (1043, 1614)
    def both(asset, x, zz, nx, nz, half, y, scale=1): [put(asset, x + nx * q * half * scale, zz + nz * q * half * scale, rot(nx * q, nz * q), y, 13430, **({} if scale == 1 else {'scale': scale})) for q in (1, -1)]      # a front, and the same again for the back
    def wing(c, face, base, runs, pavs):
        n = (v[0] * face, v[1] * face)
        for a, b in runs:
            for i, d in enumerate(span(a, b, 6)):
                for q in (1, -1): x, zz = c[0] + u[0] * d + n[0] * 8 * q, c[1] + u[1] * d + n[1] * 8 * q; put('sn_lv%d' % ((0, 2, 0, 1)[i % 4] if q > 0 else (1, 0)[i % 2]), x, zz, rot(n[0] * q, n[1] * q), base, 13430)
        for d in pavs: both('sn_lvpav', c[0] + u[0] * d, c[1] + u[1] * d, *n, 9.2, base)
    wing(N, 1, 34.4, [(-222.6, -36.6), (36.6, 114.6), (136.2, 214.2)], (-233.4, -25.8, 25.8, 125.4, 223)); wing(S_, -1, 32.6, [(-174.6, -36.6), (36.6, 114.6), (136.2, 214.2)], (-185.4, -25.8, 25.8, 125.4, 223))
    for c, face, y in ((N, 1, 35.0), (S_, -1, 32.2)): both('sn_lvgate', *c, v[0], v[1], 8, y + .1)
    e = court(222, 0)
    for q in (-1, 1):
        for i, d in enumerate(span(10.8, 106.8, 6)): put('sn_lv%d' % (0, 2, 0, 1)[i % 4], e[0] + v[0] * d * q - u[0] * 8, e[1] + v[1] * d * q - u[1] * 8, rot(-u[0], -u[1]), 32.8, 13430)
    both('sn_lvpav', *e, *u, 9.2, 32.8, 1.12)
    # the court: the pyramid, its little ones, pools with jets, lamps, a star of two stones each side of the road, bands across the flags
    G0 = 32.92; pyr = 82; r = rot(-u[0], -u[1]); put('sn_pyr', *court(pyr, 0), r, G0, 13430)
    for a, b in ((pyr + 4, -45), (pyr + 4, 45), (pyr + 42, 0)): put('sn_pyr2', *court(a, b), r, G0, 13430)
    for b in (-1, 1): put('sn_basin', *court(pyr - 2, b * 27.5), rot(-v[0] * b, -v[1] * b), G0, 13430); put('sn_basin', *court(pyr - 28, b * 16), rot(u[0], u[1]), G0, 13430, scale=.92)
    LAMPS = [(36, -48), (36, 48), (36, -96), (36, 96), (60, -48), (60, 48), (84, -72), (84, 72), (132, -48), (132, 48), (156, 0), (-36, -24), (-36, 24), (-36, -72), (-36, 72), (-84, -48), (-84, 48)]
    for a in (36, 60, 84, 108, 132, 156, 180, 204, -36, -60, -84):
        for b in range(-96, 97, 24): put(f'sn_floor{1 if (a, b) in LAMPS else 2 if a > 0 and math.dist((a, b), (pyr, 0)) < 52 else 0}', *court(a, b), r, G0 - (0 if abs(b) < 90 else .02), 13430)
    for a, b in LAMPS: put('sn_clamp', *court(a, b), 0, G0, 13430)
    for a in (13.5, -13.5): [put('sn_clamp', *court(a, b), 0, None, 13430) for b in (-78, -44, 44, 78)]      # (and one row close behind the crowd: its light falls on the road's own stone)
    put('sn_star', *court(36, 0), r, G0 + .02, 13430, scale=1.35); put('sn_star', *court(-36, 0), r, G0 + .02, 13430, scale=1.35)
    S['streetPeople']['zones'] += [z(13350, 13520, side='right', per100=26, walk=[9, 40]), z(13350, 13520, side='left', per100=16, walk=[9, 34])]
    # the small arch with its horses, on the axis, forty paces from the road; the garden behind it
    both('sn_carr', *court(-66, 0), *u, 4.6, G0 - .05, 1.3); put('sn_quad', *court(-66, 0), rot(u[0], u[1]), G0 - 8.0, 13430, scale=1.82)
    for b in (-1, 1): [put(f'sn_stat{i % 2}', *court(-50 - i * 6, b * (26 + i * 13)), rot(u[0], u[1]), G0, 13430, scale=1.15) for i in range(4)]
    for b in (-1, 1):
        for i in range(7): [put('sn_clip0', *court(-92 - j * 8, b * (24 + i * 7.6)), r, G0 - .1, 13430) for j in range(2)]
    row(13350, 13412, 112, 'left', 11, ('marronnier0', 'platane0'), rows=2, rowM=11); row(13452, 13520, 112, 'left', 11, ('marronnier0', 'platane0'), rows=2, rowM=11)

    # ---- the Rue de Rivoli: one arcade the length of the street, every arch alight
    for a, b in ARCADE:
        for i, s in enumerate(span(a, b, 8)): by(f'sn_riv{(i * 3 + i // 4) % 4}', s, FRONT)
        for s, q in ((a, 1), (b, -1)): x, zz = g.at(s, FRONT + 7); x2, z2 = g.at(s + 1, FRONT + 7); d = (x2 - x, z2 - zz); [put('sn_rivend', x + d[0] * q * o, zz + d[1] * q * o, rot(-d[0] * q * e, -d[1] * q * e), g.ele(s) + .22, s) for o, e in ((9, 1), (8.7, -1))]      # (its inner side too: from under the arches it had been seen through)
    for s, side in ((13692, -1), (13706, 1), (13826, -1), (13846, 1), (14220, -1), (14237, 1), (14485, -1)):      # the streets that leave it: houses down each side
        (x, zz), (x2, z2) = g.at(s, 0), g.at(s, 10); d = ((x2 - x) / 10, (z2 - zz) / 10); f = g.at(s + 5); g0 = g.at(s - 5); e = ((f[0] - g0[0]) / 10, (f[1] - g0[1]) / 10); l = FRONT + 14.3
        for i in range(5): k_ = (i * 2 + s) % 5; w = W[k_]; put(f'sn_house{k_}', x + d[0] * (l + w / 2) + e[0] * 1.6 * side, zz + d[1] * (l + w / 2) + e[1] * 1.6 * side, rot(-e[0] * side, -e[1] * side), None, s); l += w + .04
    S['streetPeople']['zones'] += [z(a + 3, b - 3, side='right', per100=22, walk=[1, 6]) for a, b in ARCADE] + [z(13660, 14500, side='left', per100=9, walk=[.6, 3.4])]
    # and the garden over the way: a railing tipped with gold, gates, clipped limes, statues, a round pond where toy boats sail
    GATES = (13836, 14110, 14330); POND = 14110; clear_ = lambda s, w: all(abs(s - q) > w for q in GATES)
    for s in span(13650, 14506, 6):
        if clear_(s, 8.6): by('sn_rail', s, -11.7, .2)
    for q in GATES: by('sn_gate', q, -11.7, .2)
    for q in GATES:      # (the railing's last short pieces, up to the piers)
        for d in (-1, 1): by('sn_rail', q + d * 8.4, -11.75, .2, scale=.94)
    for lat in (-16.2, -23.4):
        for s in span(13656, 14500, 7.8):
            if clear_(s, 7) and abs(s - POND) > (15 if lat > -20 else 23): by('sn_clip0', s, lat, None, rot=90 * (int(s * 7) % 4), scale=round(.96 + .08 * (int(s * 3) % 5) / 4, 2))
    for i, s in enumerate(span(13662, 14496, 39)):
        if clear_(s, 9): by(f'sn_stat{(0, 2, 1)[i % 3]}', s + 3.9, -13.6, None, scale=1.12)
    row(13660, 14500, 33, 'left', 10, ('tilleul0', 'marronnier0'), rows=3, rowM=9, scale=.9); T[-1]['toM'] = POND - 26; row(POND + 26, 14500, 33, 'left', 10, ('tilleul0', 'marronnier0'), rows=3, rowM=9, scale=.9); row(POND - 26, POND + 26, 60, 'left', 9, ('marronnier0', 'platane0'), rows=2, rowM=9)
    px, pz = g.at(POND, -34); py = 33.28; put('sn_pond', px, pz, 0, py, POND)
    for i in range(18): a = i * .349 + .1; [put('sn_chair', px + math.cos(a) * 14.6, pz + math.sin(a) * 14.6, rot(-math.cos(a), -math.sin(a)) + (i * 47 % 40) - 20, py, POND)] if i % 4 else None
    for i, (a, d) in enumerate(((.4, 6), (1.7, 8.5), (2.9, 5), (4.1, 9), (5.3, 7))): put(f'sn_toy{i % 4}', px + math.cos(a) * d, pz + math.sin(a) * d, i * 77, py + .26, POND)
    for k, a in ((0, .9), (2, 2.4), (3, 4.7)): movers.append({'kind': 'shuttle', 'asset': f'sn_toy{k}', 'path': [ll(px + math.cos(a + d) * 9.6 + OFF[0], pz + math.sin(a + d) * 9.6 + OFF[1]) for d in (0, 2.4)], 'y': py + .27, 'speed': .7, 'waitS': 5, 'phase': k * .29})
    for i in range(6): a = i * 1.047; put('sn_clamp', px + math.cos(a) * 18.5, pz + math.sin(a) * 18.5, 0, py, POND, scale=.62)


def near_ring(near, far):      # the river with its lower quays, wall to wall
    return [near.at(t, 1)[:2] for t in range(0, int(near.L), 40)] + [far.at(t, 2)[:2] for t in range(0, int(far.L), 40)][::-1]
