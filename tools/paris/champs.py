"""[paris treatment, 23 Dec 2026] Paris: the Champs-Élysées, the Étoile and the Concorde. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).
Its things: tools/paris/champs_kit.py. Places are local metres (x east, z south, from the middle of the ride's box), as the engine has them."""
import math, os, re
from paris import champs_kit as K
ARC = K.ETOILE
MOUTHS = (23, 56, 86, 116, 146, 176, 206, 236, 266, 296, 326, 356)      # the twelve avenues, bearings from the Arc
EIFFEL = (-1816.3, 1838.6)


def apply(S, api):
    END, z, it, ROOT = api['END'], api['z'], api['it'], api['ROOT']; F, CB = S['street'], S['cityBlocks']; items, every = F['items'], F['every']; L = K.Land()
    pts = [tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(os.path.join(ROOT, 'routes/parks/paris.gpx')).read())]; la0, lo0 = [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1)]; k = 6371000 * math.pi / 180; kx = k * math.cos(math.radians(la0))
    ll = lambda x, y: [round(la0 - y / k, 6), round(lo0 + x / kx, 6)]
    F['kits'].append('models/paris/champs.json')
    put = lambda asset, x, y, bearing=0, h=None, at=9900, **o: items.append({'asset': asset, 'atM': at, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(x, 2), round(y, 2)], 'yaw': round(-bearing % 360, 1), **({'y': round(h, 2)} if h is not None else {}), **o})      # (bearing: the way its front looks)
    ring = lambda b, r, c=ARC: (c[0] + math.sin(math.radians(b)) * r, c[1] - math.cos(math.radians(b)) * r)
    mine = lambda m, pad=0: m < 430 or 9780 <= m < 12262 or m > 14530
    # ---- what stood here before
    old = ('fr_arc', 'fr_eiffel', 'fr_obelisque', 'fr_fontaine', 'fr_grandpalais'); S['place'] = [q for q in S['place'] if q['asset'] not in old and not (q['asset'] == 'fr_terrasse' and mine(q.get('atM', 5000)))]
    gp = (-500.0, 985.0); f = lambda c, b, w, d0, d1: [ll(c[0] + math.cos(math.radians(b)) * u + math.sin(math.radians(b)) * v, c[1] + math.sin(math.radians(b)) * u - math.cos(math.radians(b)) * v) for u, v in ((-w, d0), (w, d0), (w, d1), (-w, d1))]      # a plot: w either side of c, from d0 to d1 ahead of it, looking along b
    CB.setdefault('areas', [])[:0] = [{'pts': [ll(*ring(b, 95)) for b in range(0, 360, 15)], 'drop': True}, {'pts': f(K.OB, K.AXIS, 95, -118, 118), 'drop': True}, {'pts': f(gp, 93, 125, -62, 62), 'drop': True}] + [{'pts': f(c, 205.7, 49, -46, 6), 'drop': True} for c in K.HOTELS]
    CB['areas'].insert(0, {'pts': [ll(*q) for q in ((-60, 905), (40, 905), (40, 960), (-60, 960))], 'drop': True})      # (a kiosk's long roof before the tower)
    CB.setdefault('sights', []).extend([{'atM': 9895, 'lat': 48.85837, 'lon': 2.29448, 'halfDeg': 3, 'underDeg': 5.5}, {'atM': 14790, 'lat': 48.85837, 'lon': 2.29448, 'halfDeg': 3, 'underDeg': 4}])

    # ---- the ground: level before the palaces and at the corner by them, lower under the island at the square's mouth and the place of the gilded rider (after changing these: python3 tools/build_terrain_grid.py paris, then the kit)
    LV = S['terrainBuild'].setdefault('levels', []); up = lambda x, y, b, ln, hw, lv: LV.append([*ll(x, y), b, ln, hw, lv])
    up(14, 826, 115.7, 48, 47, 36.0); up(57, 847, 115.7, 62, 47, 35.6); up(112, 836, 115.7, 262, 29, 36.6); up(-38, 958, 116, 78, 13, 32.4)
    for q in S['avenue']['stretches']:      # (the setts run up to that island from both ways: no pavement of the road's own there)
        if q['fromM'] in (11905, 14840): q.update(left=10.6, walkL=0, beyondL='none')
    for q in S['raceDay']['crowd']:
        if q['fromM'] == 9800: q['lat'] = [11.7, 14.6]      # (round the Étoile they stand at the kerbs: the island's on the left, on the pavement on the right)
    # ---- trees: one row on the outer pavement of the avenue, narrow crowns, so that the Arc stands clear at its end the whole way up; three in the gardens, a window to the Grand Palais; round the Étoile between the mouths
    S['treeRows'] = [q for q in S['treeRows'] if not any(a <= q['fromM'] < b for a, b in ((0, 430), (9780, 12262), (14870, END)))]
    row = lambda a, b, lat, sp=('platane0', 'platane1'), e=10, **o: {'fromM': a, 'toM': b, 'lateralM': lat, 'everyM': e, 'species': list(sp), 'sides': 'right', **o}; G = ('marronnier0', 'platane0')
    mouths = [[ll(*ring(b - 11, 80)), ll(*ring(b + 11, 80)), ll(*ring(b + 8, 175)), ll(*ring(b - 8, 175))] for b in MOUTHS]
    mouths.append([ll(-1862, 105), ll(-1816, 105), ll(-1780, 420), ll(-1860, 420)])      # (and the way to the Eiffel Tower)
    window = [ll(-540, 700), ll(-330, 800), ll(-400, 1000), ll(-600, 1000)]
    S['treeRows'] += [row(0, 400, 19.5, scale=.68), row(10125, 11130, 19.5, scale=.68), row(11180, 11960, 19, G, rows=3, rowM=8, scale=.78, clear=[window]), row(14880, 15470, 19, G, rows=3, rowM=8, scale=.78), row(15480, END, 19.5, scale=.68),
                      row(9790, 10090, 31, scale=.72, clear=mouths, e=8), row(425, 500, 31, scale=.72, clear=mouths, e=8), {'fromM': 14760, 'toM': 14860, 'ring': [ll(*q) for q in ((72, 868), (52, 884), (20, 897), (-60, 900), (-60, 850), (60, 846))], 'spacingM': 13, 'species': list(G), 'scale': .85}, row(12010, 12110, 26, G, rows=3, rowM=9, scale=.85)]

    # ---- the Étoile
    line = K.Ride().g.q; g = 58.2; put('ch_star', *ARC, 0, g); put('ch_arc', *ARC, 116.2, g + .30, scale=1.8)
    up = lambda x: g + K.TILT(x - ARC[0], 0) + .02
    for b in MOUTHS:
        p = ring(b, 52.4); put('ch_flag', *p, b + 60, up(p[0])); p = ring(b + 15, 50.6); put('ch_bed', *p, b + 15, up(p[0]))
        for d in (6.5, 23.5): p = ring(b + d, 52.6); put('ch_lamp', *p, b + d, up(p[0]))
        for d in (9.5, 20.5):
            p = ring(b + d, 86)
            if min(math.dist(p, q) for q in line) > 16: put('ch_lamp', *p, b + d)      # (none where the ride comes in or leaves: they stood on the setts)
    # ---- the tower, and the Grand Palais behind the gardens
    put('ch_eiffel', *EIFFEL, 44, 33, scale=1.6); put('ch_palais', *gp, 93, L(*gp) + .4, 11400, scale=1.18)

    # ---- the Concorde: obelisk, fountains, a city of France at each corner, column lamps, the palaces, the wheel at the gardens' gate
    c = 14700; O, A = K.OB, K.AX; V = (-A[1], A[0]); P = lambda t, s: (O[0] + A[0] * t + V[0] * s, O[1] + A[1] * t + V[1] * s); h = lambda p: L(*p) + K.RISE
    put('ch_isles', *O, 0, 0, c); put('ch_wedge', *O, 0, 0, 11950); put('ch_lines', *O, 0, 0, c); put('ch_obelisk', *O, K.AXIS, h(O), c, scale=1.25)
    for s in (-1, 1):
        p = P(s * K.SHIFT, 0); put('ch_fountain', *p, K.AXIS, h(p) - .05, c, scale=1.5)
        for t in (14, 34, 48, 82): [put('ch_rostral', *P(t * s, q * 17.6), K.AXIS + 90, h(P(t * s, q * 17.6)), c) for q in (-1, 1)]
        for q in (-1, 1): p = P(s * 27, q * 11); put('ch_bed', *p, K.AXIS + 90, h(p), c)
    for a, b in K.RUNS:
        n = math.dist(a, b); u = [(b[i] - a[i]) / n for i in (0, 1)]; mid = [(a[i] + b[i]) / 2 for i in (0, 1)]; out = math.degrees(math.atan2(mid[0] - O[0], -(mid[1] - O[1]))) + (180 if (a, b) in K.RUNS[-2:] else 0)
        for p in (a, b): put('ch_city', *p, out, h(p), c, scale=1.1)
        w = int((n - 9) / 2.6)
        for i in range(w): p = [a[j] + u[j] * (4.5 + (n - 9) * (i + .5) / w) for j in (0, 1)]; put('ch_rail', *p, math.degrees(math.atan2(u[0], -u[1])) + 90, h(p), c)
        m = max(1, round((n - 10) / 14))
        for i in range(m): p = [a[j] + u[j] * (5 + (n - 10) * (i + .5) / m) for j in (0, 1)]; put('ch_rostral', *p, out, h(p), c)
    ride = K.Ride(); h2 = lambda q: max(L(*q), ride.level(*q) - .1) + K.RISE; q = K.RIVER; y = h2(q); put('ch_fountain', *q, 45, y - .05, 12120, scale=1.15)
    for b in range(0, 360, 45): p = ring(b + 20, 12.4, q); put('ch_flag' if b % 90 else 'ch_lamp', *p, b + 60 if b % 90 else b, h2(p) + .02, 12120, **({'scale': .75} if b % 90 else {}))
    for p in ((-10, 1156), (17, 1177), (-27, 1124), (41, 1190)): put('ch_lamp', *p, 0, None, 12120)
    for p in K.REFUGE: put('ch_lamp', *p, 0, h(p), c)
    for p, y in zip(K.HOTELS, (37.3, 37.3)): put('ch_hotel', *p, 205.7, y, c)
    p = (O[0] + .9011 * 124, O[1] + .4337 * 124); put('ch_wheel', *p, 295.7, L(*p) + .2, c)

    # ---- the corner where the ride swings to the tower: two planted islands on the wide pavement, lamps, flags, people
    for a, b in K.GREENS:
        n = math.dist(a, b); u = [(b[i] - a[i]) / n for i in (0, 1)]; d = math.degrees(math.atan2(u[0], -u[1])); e = lambda t, s=0: (a[0] + u[0] * t * n - u[1] * s, a[1] + u[1] * t * n + u[0] * s)
        for t, s, q in ((.12, 2.6, 'ch_bed'), (.5, 2.6, 'ch_bed'), (.88, 2.6, 'ch_bed'), (.31, 1, 'ch_lamp'), (.69, 1, 'ch_lamp'), (0, -1, 'ch_flag'), (.5, -2.6, 'ch_flag'), (1, -1, 'ch_flag')): p = e(t, -s); put(q, *p, d - 90 if q != 'ch_flag' else 250, h2(p), c)
    for i, m in enumerate((14766, 14777, 14826, 14837)): items.append(it('ch_terrace', m, 'right', lat=14.4, r=4.6, scale=1.18, paint=('#a8202c', '#27407e')[i // 2]))
    raceday = S['raceDay']; raceday['startM'] = None      # (the start's arch stood over the Arc for the last kilometre: the finish arch, sixty metres before the line, serves both)
    # the square's mouth: lamps and flags along the island between the two ways, two winged horses at its ends
    n = len(K.WEDGE) - 1; w = lambda i, t: (lambda e: ((e[0], e[2]), e[1]))(K.wedge_at(ride, i, t))
    for i in range(1, n, 3): p, y = w(i, .5); put('ch_lamp', *p, 0, y, 11950)
    for i in (2, 5, 8):
        for t in (.06, .94): p, y = w(i, t); put('ch_flag', *p, 200, y, 11950, scale=.7)
    for i, b in ((n - 1, 116), (3, 116)): p, y = w(i, .5); put('sn_stat2', *p, b, y, 11950, scale=1.9)
    # 12,050 right: the pavement before the gardens, no longer bare
    for i, m in enumerate((12012, 12023, 12062, 12073)): items.append(it('ch_terrace', m, 'right', lat=19, r=4.6, scale=1.18, paint=('#1f5a44', '#a8202c')[i // 2]))
    for m in (12030, 12055, 12088): items += [it('ch_lamp', m, 'right', lat=24, r=.6), it('ch_bed', m + 6, 'right', lat=25, r=2)]
    # 13,560-13,640 right: the small square after the palace's arch, a gilded rider in it, lamps, flowers, a café
    items.append(it('ch_rider', 13576, 'right', lat=17, r=3, face='along', rot=180, scale=1.15)); items += [it('ch_bed', m, 'right', lat=l, r=2, rot=t) for m, l, t in ((13568, 13.4, 0), (13584, 13.4, 0), (13566, 21.5, 0), (13588, 23, 0))]
    items += [it('ch_lamp', m, 'right', lat=l, r=.6) for m, l in ((13562, 11), (13576, 10.5), (13592, 11), (13570, 26), (13586, 28))] + [it('ch_flag', m, 'right', lat=9.6, r=.4, scale=.7) for m in (13569, 13584)]
    S['streetPeople']['zones'] += [z(13562, 13632, side='right', per100=40, walk=[1, 14]), z(430, 520, side='right', per100=34, walk=[1, 9])]
    # ---- the avenue: cafés under their canopies, flags, people out for the evening
    for a, b in ((60, 378), (10160, 11110), (15500, END - 30)):
        k_ = 0
        for m in range(a, b, 11):      # (two side by side, then a gap to walk through)
            if any(abs(m - x) < 9 for x in (220, 10300, 10700, 11100, 15700, 15900)): continue
            k_ += 1
            if k_ % 3 == 0: continue
            items.append(it('ch_terrace', m, 'right', lat=13.8, r=4.6, scale=1.18, paint=('#a8202c', '#1f5a44', '#b8862e', '#27407e')[k_ // 3 % 4], face='road'))
        every.append(z(a, b, asset='ch_flag', side='right', lat=9.4, everyM=31, scales=[.6, .6], face='along', turn=20, r=.4, inCrowd=True))
        S['streetPeople']['zones'].append(z(a, b, side='right', per100=26, walk=[2, 11]))
    S['streetPeople']['zones'] += [z(12020, 12262, side='right', per100=12, walk=[1, 6]), z(12085, 12200, side='right', per100=34, walk=[4, 15]), z(14740, 14860, side='right', per100=26, walk=[4, 12]), z(14540, 14850, side='right', per100=20, walk=[1, 5.5])]
    # the corner by the river, before the bridge: flower beds, lamps and benches with the Assembly across the water
    items += [it('ch_bed', m, 'right', lat=17, r=3) for m in (12172, 12228)] + [it('ch_lamp', m, 'right', lat=21, r=.6) for m in (12150, 12200, 12250)] + [it('oranger', m, 'right', lat=l, r=.7) for m in (12186, 12214) for l in (14.5, 19.5)] + [it('bench', m, 'right', lat=19.5, r=1, face='road') for m in (12194, 12206)]
