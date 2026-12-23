"""[paris treatment, 23 Dec 2026] Paris: the road part. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).

One carriageway from kerb to kerb (js/engine/one-road.js), dry by day and a little damp at dusk; where the lap rides one avenue twice the two passes meet half way, so nothing is laid twice. The streets that leave it are
read off the map (junctions.py, junctions.json). What stands on the pavements: dress() below, its things: street_kit.py."""
import json, os

# ---- the lap in stretches: [from, to, kerb right, pavement right, beyond right, kerb left, pavement left, beyond left]. Kerb left 't': shared with the other pass of the same avenue, half way across;
#      'm': a planted strip between the two. "beyond" is laid 22 m out, level: stone, gravel, or none (the ground's own)
LEPIC, TERTRE, LAMARCK = 3640, 4760, 5240
from paris.junctions import Lap as _Lap
_M = _Lap(); MID = [round(_M.other(m)[1], 1) for m in (2200, 1012)]; SEAM = round(_M.other(548.5)[1], 1)      # (the planted strip's two ends and the Étoile's edge of stone, on the way back)
ST = [
    (0, 384, 7, 12, 'stone', 't', 0, 'none'),                    # the Champs-Élysées, up
    (384, 520, 14, 10, 'stone', 13.2, 0, 'none'),                # Étoile, the east side (on the left the setts run out to the champs builder's round island, 56 m about the Arc)
    (520, 1012, 5.6, 7.4, 'stone', 't', 0, 'none'),               # avenue de Wagram, place des Ternes
    (1012, 2200, 5.6, 7.4, 'stone', 'm', 0, 'none'),              # boulevard de Courcelles: a strip of box and flowers between the carriageways
    (2200, 2330, 5.6, 7.4, 'stone', 't', 0, 'none'),
    (2330, 3130, 4.8, 8.6, 'stone', 't', 0, 'none'),             # boulevard des Batignolles: the promenade on the right
    (3130, 3190, 7, 6, 'stone', 't', 0, 'none'),                 # place de Clichy
    (3190, 3392, 4.8, 8.6, 'stone', 3.5, 0, 'none'),             # boulevard de Clichy (the two passes lie on one line here)
    (3392, 3424, 4.8, 8.6, 'stone', 9, 0, 'none'),
    (3424, LEPIC, 4.8, 8.6, 'stone', 5, 2.6, 'stone'),
    (4600, 4850, 3.6, 2.2, 'stone', 3.6, 2.2, 'stone'),          # the square, the way to the basilica
    (4850, 4960, 3.6, 2.4, 'none', 3.6, 2.4, 'none'),
    (5130, 5400, 3.6, 2.6, 'none', 3.6, 2.6, 'none'),
    (5400, 6520, 3.6, 4.3, 'none', 3.6, 4.3, 'none'),            # the rue Caulaincourt between its houses: one pavement right through
    (6520, 6572, 4.6, 3, 'none', 4.6, 3, 'stone'),
    (6572, 6742, 4.6, 3, 'none', 4.6, 3, 'none'),                # rue Caulaincourt: the viaduct over the cemetery
    (6742, 6836, 4.8, 6, 'stone', 4.8, 4, 'stone'),
    (6836, 6854, 4.8, 6, 'stone', 4.8, 4, 'none'),
    (6854, 6886, 4.8, 7, 'stone', 9, 0, 'none'),                 # (where it runs into the boulevard: open road between the two passes)
    (6886, 7080, 4.8, 7, 'stone', 3.5, 0, 'none'),               # boulevard de Clichy, back
    (7080, 7130, 6, 6, 'stone', 't', 0, 'none'),
    (7130, 7564, 3.9, 3, 'stone', 't', 0, 'none'),
    (7564, 7611, 3.9, 3, 'none', 't', 0, 'none'),                # (the little station lies lower)
    (7611, 7920, 3.9, 3, 'stone', 't', 0, 'none'),               # boulevard des Batignolles: the houses at the kerb
    (7920, MID[0], 5.6, 7.4, 'stone', 't', 0, 'none'),
    (MID[0], MID[1], 5.6, 7.4, 'stone', 'm', 0, 'none'),
    (MID[1], 9280, 5.6, 7.4, 'stone', 't', 0, 'none'),
    (9280, 9750, 5.2, 5, 'stone', 't', 0, 'none'),
    (9750, 10082, 14, 10, 'stone', 13.2, 0, 'none'),               # Étoile, all the way round
    (10082, 10500, 7, 12, 'stone', 't', 0, 'none'),              # the Champs-Élysées, down
    (10500, 10628, 7, 12, 'stone', 21, 12, 'stone'),             # (beside the finish line's own metres the lap passes once)
    (10628, 11180, 7, 12, 'stone', 't', 0, 'none'),
    (11180, 11905, 7, 6, 'gravel', 't', 0, 'none'),              # the gardens
    (11905, 11980, 9, 6, 'stone', 14, 0, 'none'),               # Concorde: on the left setts out to 14 m, the champs builder's islands beyond
    (11980, 12270, 9, 6, 'stone', 14, 0, 'none'),
    (12270, 13120, 5.5, 6, 'none', 5, 5, 'stone'),               # the quay
    (13120, 13560, 5, 3, 'stone', 5, 3, 'stone'),                # the Louvre
    (13560, 14520, 3.7, 2.8, 'stone', 6.6, 4.4, 'gravel'),       # rue de Rivoli
    (14520, 14840, 8, 6, 'stone', 14, 0, 'none'),
    (14840, 14900, 8, 6, 'stone', 14, 0, 'none'),
    (14900, 15620, 7, 6, 'gravel', 't', 0, 'none'),
    (15620, 16191, 7, 12, 'stone', 't', 0, 'none'),
]
CHAMPS, ETOILE = 14, 69.1
# stone from kerb to kerb: the Champs with the Étoile and Concorde, the Butte, the Louvre
STONE = [(14540, 16191), (0, 548), (LEPIC, LAMARCK), (SEAM - .5 + 1, 12260), (13120, 13560)]
SKIP = {2249.1, 3151.1, 3195.4, 3354.5, 3597.4, 4517.1, 4593.2, 4730.4, 4813.6, 5389.0, 5390.2, 8474.7, 8502.6, 9277.1, 9378.7, 7120.0, 11583.6, 11956.5, 11997.0, 12017.6, 12191.6, 12214.7, 13014.7, 13256.3, 13592.6, 14533.0, 14646.4, 14706.6, 14756.1, 13897.3, 14063.6, 14331.7, 14410.9, 14481.9, 13997.5, 10598.5, 6561.9, 7570.3, 8456.3}
PROM = (2330, 3640)      # (the promenade: only the large streets cut it)


def stretches(M):
    """Each row by 20 m where the other pass's distance matters, one entry while nothing changes."""
    out = []
    for a, b, r, wr, br, l, wl, bl in ST:
        if l not in ('t', 'm'): out.append(dict(fromM=a, toM=b, left=l, right=r, walkL=wl, walkR=wr, beyondL=bl, beyondR=br)); continue
        n = max(1, round((b - a) / 20)); last = None
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; g = [q[0] for q in (M.other(min(M.end - 8, max(8, m))) for m in (u + 1, (u + v) / 2, v - 1)) if q]; h = max(g) / 2 + .03 if g else last['h'] if last else 5.03
            if g and l == 't': o = M.other(min(M.end - 8, max(8, (u + v) / 2))); h += .10 if o and o[1] > u else 0      # (one of the two reaches a little under the other)
            h = round(max(3.5, h), 2); left, walk = (h, 0) if l == 't' or h < 4.7 else (3.7, round(h - 3.7, 2))
            if last and abs(last['h'] - h) < .07: last['q']['toM'] = round(v, 1); continue
            q = dict(fromM=round(u, 1), toM=round(v, 1), left=left, right=r, walkL=walk, walkR=wr, beyondL='none', beyondR=br); out.append(q); last = {'h': h, 'q': q}
    return out


def apply(S, api):
    from paris.junctions import Lap
    M = Lap(); A, R, END = S['avenue'], S['road'], api['END']
    stone = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'cobble', 'tone': 1, 'warm': 0, 'edges': False, 'centre': 0, **o}
    ends = sorted(STONE); tar = [(b, a) for (_, b), (a, _) in zip(ends, ends[1:])]
    R.update(one=1, summer=1, sett=[.17, .12], arch=.17, wear=1.22, damp=[[0, .12], [4400, .10], [6000, .22], [7600, .5], [9700, .72], [END, .72]], surface='fresh', zones=[stone(a, min(b, END)) for a, b in ends] + [{'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.22, 'warm': 0, 'edges': False, 'centre': 0} for a, b in tar])
    R['zones'].sort(key=lambda q: q['fromM'])
    A.update(one=1, summer=1, smooth=1, chunkM=640, asphalt='#7b7772', walk='#a9a297', kerb='#c3bcae', stone='#b2a997', gravel='#cdbb97', stretches=stretches(M), junctions=[], crossings=[], stops=[1012, 2200, *MID, 6854, 3424], sills=[548.5, LEPIC - .5, SEAM, 12260.5, 13119.5, 13560.5, 14539.5], noPaint=[[0, 700], [3120, 3430], [LEPIC - 20, 5260], [6856, 7140], [9280, 12270], [13110, 13570], [14530, END]])
    # ---- the streets that leave
    J = json.load(open(os.path.join(api['ROOT'], 'tools/paris/junctions.json'))); A['streets'] = []
    kind = lambda s: next((q for q in ST if q[0] <= s < q[1]), None)
    for q in J:
        s, k = q['s'], kind(q['s'])
        if s in SKIP or not k or 4600 < s < 6520 or q['side'] < 0 and (k[5] in ('t', 'm') or k[5] == 3.5): continue
        if PROM[0] < s < PROM[1] and q['side'] > 0 and q['kind'] in ('residential', 'unclassified'): continue
        shut = s < 560 or 9700 < s; A['streets'].append({'s': s, 'side': q['side'], 'name': q['name'], 'hw': q['hw'], 'L': q['L'], 'way': [[round(v * EARTH, 1) for v in p] for p in q['way']], **({'one': 1} if q['one'] else {}), **({'cars': 0} if shut else {})})
    # ---- crossings by the large streets of the boulevards, right across both passes
    X = []
    for s in (906, 1312, 1745, 2026, 2322, 2652, 3108, 3448, 6548, 7330, 9610):
        X.append(s); o = M.other(s)
        if o and all(abs(o[1] - q) > 30 for q in X): X.append(round(o[1], 1))
    A['crossings'] = sorted(X)
    # ---- lines: dashes down the middle of the pair, a line of short ones along the parked cars
    L = A['lines'] = []
    for a, b in ((700, 975), (2345, 3118)): L.append({'fromM': a, 'toM': b, 'lat': -5, 'on': 3, 'every': 13, 'w': .13})
    for a, b, l in ((700, 2325, 3.45), (7930, 9270, 3.45)): L.append({'fromM': a, 'toM': b, 'lat': l, 'on': 1.2, 'every': 3.2, 'w': .1})
    for a, b in ((5262, 6850), (3432, LEPIC - 24), (12275, 13105)): L.append({'fromM': a, 'toM': b, 'lat': 0, 'on': 3, 'every': 13, 'w': .13})
    L.append({'fromM': 13575, 'toM': 14525, 'lat': -3.3, 'on': 3, 'every': 13, 'w': .13})
    # ---- the Butte's own houses all the way down the rue Caulaincourt (no kit from Barcelona for three houses); none of them drawn from the far side of the city; larger tiles of trees
    O = S['oldTown']; O['kit'] = [k for k in O['kit'] if 'town-bc' not in k]; O['reachM'] = 700; S['treeTileM'] = 384
    for q in O['stretches']:
        if q['fromM'] == 5400: q['houses'] = ['rapport', 'immeuble', 'bistrot', 'rapport', 'etroite', 'immeuble', 'rapport', 'bistrot']
        if q['fromM'] == 5400: q['pave'] = False
    dress(S, api, M)
    evening(S, api, M)


# ---------------------------------------------------------------------------------------------------------------- what stands on the pavements
OURS = ((560, 9740),)      # (the boulevards and the hill's far side: all of their furniture is here; elsewhere only the lamps)
CHAPTERS = [      # from, to, the shops there in turn
    (505, 980, ('cafe_front', 'mode', 'chocolat', 'porte', 'horloger', 'papeterie', 'brasserie', 'the', 'salon')), (980, 2330, ('boulangerie', 'librairie', 'porte', 'pharmacie', 'tissus', 'epicerie', 'porte', 'fleuriste', 'bistrot', 'jouets', 'vins', 'porte', 'mode', 'fromagerie', 'horloger', 'resto')),
    (3420, LEPIC, ('brasserie', 'disques', 'bistrot', 'velos', 'glacier')), (6864, 7130, ('brasserie', 'glacier', 'cafe_front', 'disques', 'resto')), (7130, 7920, ('velos', 'fromagerie', 'croissant', 'epicerie', 'papeterie', 'porte', 'poisson', 'tissus', 'vins', 'pharmacie', 'porte', 'disques', 'the', 'fleuriste', 'horloger', 'jouets')),
    (7920, 9280, ('resto', 'mode', 'porte', 'poisson', 'librairie', 'croissant', 'salon', 'porte', 'cafe_front', 'glacier', 'papeterie', 'vins', 'porte', 'chocolat', 'jouets', 'bistrot', 'tissus', 'the')), (9280, 9760, ('brasserie', 'salon', 'porte', 'horloger', 'cafe_front', 'chocolat', 'poisson')),
]


def shopfronts(M, streets):
    """Wooden fronts against the houses' own walls on the right-hand side: [(asset, s, how far right, x, z, yaw)], and the middles of the houses that got them (their own painted ground floors stay plain)."""
    from paris.junctions import houses
    import math; out, plain, count = [], [], {}
    mouth = lambda s: any(abs(q['s'] - s) < q['hw'] + 4 for q in streets if q['side'] > 0)
    from paris.junctions import inside
    H = houses(M); within = lambda q: next((h for h in H if abs(h[0] - q[0]) < h[3] and abs(h[1] - q[1]) < h[3] and inside(q[0], q[1], h[2])), None)
    for x, z, p, r in H:
        s0, l0 = M.find(x, z); ch = next((c for c in CHAPTERS if c[0] <= s0 < c[1]), None)
        if not ch or l0 < 4: continue
        got = 0
        for a, b in zip(p, np.roll(p, -1, 0)):
            (s1, l1), (s2, l2) = M.find(*a), M.find(*b); left = ch[0] == 3420
            if min(l1, l2) < 1 or max(l1, l2) > (17 if s0 > 562 else 30) or not 5 < abs(s2 - s1) < 90 or abs(l1 - l2) > (.28 if s0 > 562 else 1.2) * abs(s2 - s1): continue
            c = (a + b) / 2; sc, lc = M.find(*c)
            if lc > l0: continue      # (the side away from the road)
            if s1 > s2: s1, s2, l1, l2, a, b = s2, s1, l2, l1, b, a
            L = float(np.hypot(*(b - a))); u = (b - a) / L; n = np.array([u[1], -u[0]])      # (towards the road: left of the way it runs)
            t = .35
            while t < L - 2.6:
                k = count.get(ch[0], 0); name = ch[2][k % len(ch[2])]; w = 2.8 if name == 'porte' else 5.7
                if t + w > L - .2:
                    if name != 'porte' and t + 2.8 < L - .2: name, w = 'porte', 2.8
                    else: break
                m = t + w / 2; q = a + u * m; s, l = s1 + (s2 - s1) * m / L, l1 + (l2 - l1) * m / L; t += w + .12
                if mouth(s) or any(abs(o[3] - q[0]) + abs(o[4] - q[1]) < 4 for o in out): continue
                if l < 6.2: q = q + (-n) * (6.2 - l) * 1; l = 6.2      # (houses that reach nearer are cut back to 6.2 m)
                # (another house's wall may stand before this one: out to the last of them)
                o = 0; hit = None
                for v in np.arange(.1, 4.2, .15):
                    h = within(q + n * v)
                    if h: o, hit = v + .15, h
                if o > 3 or any(within(q + n * (o + .3) + u * e) for e in (-w * .4, w * .4)) or l - o < 5.9 and o: continue
                if hit: plain.append((hit[0], hit[1])); l -= o
                q = q + n * (o + .04); count[ch[0]] = k + 1; got += 1; out.append((name, round(s, 1), round(l, 2), round(float(q[0]) * EARTH, 2), round(float(q[1]) * EARTH, 2), round(math.degrees(math.atan2(-n[0], -n[1])), 1)))
        if got: plain.append((x, z))
    return out, plain


def dress(S, api, M):
    A, T, R = S['avenue'], S['street'], api['R']; it, z = api['it'], api['z']; items, every = T['items'], T['every']; ST_, X = A['streets'], A['crossings']
    old = ('fr_reverbere', 'fr_colonne', 'fr_kiosque', 'fr_wallace', 'fr_metro', 'fr_voiture', 'fr_fourgon'); hill = [(q['atM'], q['side'], q['lateralM']) for q in S['place'] if q.get('asset') == 'fr_reverbere' and LEPIC < q['atM'] < 6520]
    S['place'][:] = [q for q in S['place'] if q.get('asset') not in old and not (q.get('asset') == 'fr_terrasse' and not LEPIC < q['atM'] < 6520)]
    P = lambda s: next(q for q in A['stretches'] if q['fromM'] <= s < q['toM']); prof = lambda s: next((q for q in A['stretches'] if q['fromM'] <= s < q['toM']), None)
    mouth = lambda s, sd, pad=5: any(q['s'] - q['hw'] - pad < s < q['s'] + q['hw'] + pad for q in ST_ if q['side'] == sd); cross = lambda s, pad=5: any(abs(c - s) < pad for c in X)
    busy = {1: [], -1: []}; free = lambda s, sd, r: not mouth(s, sd, 3.5 + r) and not cross(s, 3 + r) and not any(abs(a - s) < r + b for a, b in busy[sd])
    def stand(asset, s, sd, lat, r, **o): busy[sd].append((s, r)); items.append(it(asset, round(s, 1), 'right' if sd > 0 else 'left', lat=round(lat, 2), r=.5, **o))
    # ---- lamps: two lanterns on the avenues, one on the smaller streets; the hill keeps its places
    def lamps(a, b, kind, step, sides=(1,), off=.62):
        n = max(1, round((b - a) / step))
        for i in range(n):
            for sd in sides:
                for d in (0, 4, -4, 7, -7):
                    s = a + (i + .5) * (b - a) / n + d; q = prof(s)
                    if not q or not free(s, sd, .4): continue
                    stand(kind, s, sd, (q['right'] if sd > 0 else q['left']) + off, .5, rot=90 if kind == 'lamp_double' else 0); break
    for a, b, kind, step, sides in ((8, 380, 'lamp_double', 30, (1,)), (548, 980, 'lamp_double', 28, (1,)), (980, 2330, 'lamp_single', 34, (1,)), (2330, 3130, 'lamp_double', 30, (1,)), (3130, 3420, 'lamp_double', 28, (1,)), (3420, 3632, 'lamp_double', 30, (1, -1)), (4850, 4955, 'lamp_single', 26, (1, -1)), (5135, 5395, 'lamp_single', 28, (1, -1)),
                                    (6524, 6864, 'lamp_double', 30, (1, -1)), (6864, 7130, 'lamp_double', 28, (1,)), (7130, 7920, 'lamp_single', 26, (1,)), (7920, 9280, 'lamp_single', 32, (1,)), (9280, 9715, 'lamp_double', 28, (1,)), (10096, 11180, 'lamp_double', 30, (1,)), (11180, 11976, 'lamp_double', 30, (1,)), (11990, 12262, 'lamp_double', 30, (1,)),
                                    (12275, 13115, 'lamp_double', 32, (1, -1)), (13566, 14516, 'lamp_double', 32, (-1,)), (14524, 14896, 'lamp_double', 30, (1,)), (14900, 16185, 'lamp_double', 30, (1,))): lamps(a, b, kind, step, sides)
    for m, sd, lat in hill: items.append(it('lamp_single', m, sd, lat=4.3 if m > 5400 else lat, r=.5, up=0 if m > 5400 else .12))
    # ---- the strip of the boulevard de Courcelles: box and flowers in turn, a two-lantern lamp every 36 m
    s, k = 1016, 0
    while s < 2197:
        q = P(s)
        if q['walkL'] and not cross(s, 5.2):
            lat = q['left'] + q['walkL']; j = k % 9
            if j == 8: items.append(it('lamp_double', round(s, 1), 'left', lat=round(lat, 2), r=.5, rot=90)); s += 1.4; k += 1; continue
            items.append(it(('buis', 'buis_rouge', 'buis_rouge', 'buis_rouge', 'buis')[j % 5] if (k // 9) % 2 else ('buis', 'buis_or', 'buis_or', 'buis_or', 'buis')[j % 5], round(s, 1), 'left', lat=round(lat, 2), r=1)); s += 4.15 if (k + 1) % 9 else 3.0
        else: s += 2
        k += 1
    # ---- street trees by chapter, a grate at the foot of each beside the kerb; none in the mouth of a street, before a sight or where nothing should hide it
    rows = S['treeRows'] = [q for q in S['treeRows'] if not (q['fromM'] in (680, 3240, 5870, 7120))]; SIGHTS = ((930, 972), (1580, 1980), (2300, 2350), (3120, 3200), (3500, LEPIC), (6555, 6765), (7060, 7135), (8230, 8290), (8440, 8520), (9275, 9345), (9700, 9750))
    def trees(a, b, lat, step, sp, scale, grate=True, sights=True):
        n = int((b - a) / step)
        for i in range(n + 1):
            s = a + i * step
            if mouth(s, 1, 4.5) or cross(s, 6) or sights and any(u < s < v for u, v in SIGHTS): continue
            if grate and not free(s, 1, .9): s += 2.4
            rows.append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': lat, 'everyM': 5, 'species': [sp[i % len(sp)]], 'sides': 'right', 'scale': round(scale * (.90 + .2 * R.random()), 2)})
            if grate: busy[1].append((s, 1.1)); items.append(it('grille', round(s, 1), 'right', lat=lat, r=.1))
    trees(700, 975, 7.1, 15, ('platane0', 'platane1'), .66); trees(990, 2325, 7.1, 16, ('marronnier0', 'marronnier0', 'tilleul0'), .62); trees(2352, 3115, 6.6, 11, ('tilleul0',), .74); trees(2358, 3115, 11.6, 11, ('tilleul0',), .74, False); trees(3205, 3500, 6.6, 15, ('platane1', 'tilleul0'), .62)
    trees(6770, 6860, 6.6, 13, ('platane0',), .6); trees(6880, 7055, 7.0, 17, ('platane1',), .56); trees(7940, 9270, 7.1, 19, ('tilleul0', 'marronnier0', 'platane1'), .60); trees(9350, 9690, 6.8, 17, ('platane0', 'platane1'), .62)
    # ---- the shops, a terrace before each café
    F, plain = shopfronts(M, ST_); CB = S['cityBlocks']; CB['fine'] = True; inv = lambda x, y: (round(M.la0 - y / R_, 6), round(M.lo0 + x / M.kx, 6)); CB.setdefault('special', []).extend({'lat': la, 'lon': lo, 'shop': 0} for la, lo in (inv(*q) for q in plain))
    for name, s, l, x, y, yaw in F:
        items.append(it('porte' if name == 'porte' else f'sh_{name}', s, 'right', lat=l, r=.1, xz=[x, y], yaw=yaw))
        if name in ('cafe_front', 'bistrot', 'brasserie', 'resto', 'glacier') and l > 10:
            for q in (-1.55, 1.55): items.append(it('cafe', round(s + q, 1), 'right', lat=round(l - 3.1, 2), r=1))
            for q in (-3.6, 3.6): items.append(it('oranger', round(s + q, 1), 'right', lat=round(l - 2.6, 2), r=.4))
    # ---- what stands along the kerb: something else every few metres, in its own order in each chapter
    SETS = {'wagram': ('colonne', 'bikes', 'fleurs', 'bench', 'kiosque', 'scooter', 'wallace', 'bench'), 'courcelles': ('bench', 'kiosque', 'scooter', 'colonne', 'bench', 'wallace', 'bikes'), 'prom': ('bench', 'bench', 'wallace', 'bikes', 'bench', 'kiosque', 'bench', 'colonne', 'fleurs'), 'clichy': ('colonne', 'scooter', 'colonne', 'kiosque', 'bikes', 'bench'), 'soir': ('kiosque', 'bench', 'scooter', 'fleurs', 'colonne', 'bikes', 'bench', 'wallace')}
    WIDE = {'colonne': (1.0, 1.35), 'kiosque': (2.0, 2.3), 'bikes': (2.1, 1.15), 'fleurs': (1.8, 1.5), 'bench': (1.1, .75), 'scooter': (.7, 1.1), 'wallace': (.7, .9)}
    for a, b, set_, gap in ((566, 975, 'wagram', 17), (985, 2325, 'courcelles', 26), (2345, 3120, 'prom', 15), (3205, 3625, 'clichy', 20), (6875, 7055, 'clichy', 17), (7925, 9275, 'soir', 24), (9345, 9700, 'wagram', 20)):
        s, k = a, 0
        while s < b:
            q = SETS[set_][k % len(SETS[set_])]; r, d = WIDE[q]
            if not free(s, 1, r): s += 1; continue
            stand(q, s, 1, P(s)['right'] + d, r, rot=180 if q in ('bikes', 'scooter', 'bench') else 0, **({'paint': R.choice(('#c23b2e', '#2f5c4a', '#e9e2cc', '#2b3a55'))} if q == 'scooter' else {})); s += gap * (.75 + .5 * R.random()); k += 1
    # the flower market on the place des Ternes, the trains' stairs, bollards at the crossings, traffic lights
    for s in (928, 934, 940, 946, 9290, 9296, 9302): items.append(it('fleurs', s, 'right', lat=10.4 if s < 5000 else 8.4, r=1.6, rot=0))
    for s, l in ((56, 11), (952, 9.4), (2300, 9.4), (2622, 9.6), (3136, 10.2), (3586, 9.8), (7090, 9.6), (7965, 9.2), (9320, 8.8), (9716, 8.2), (10440, 11.5), (11096, 11.5)): items.append(it('metro', s, 'right', lat=l, r=2, face='along'))
    for c in X:
        q = prof(c - 3); sd = 1
        if not q: continue
        items.append(it('sig_fr', round(c - 3.2, 1), 'right', lat=q['right'] + .5, r=.3, face='along', rot=180)); items += [it('borne', round(c + d, 1), 'right', lat=q['right'] + .45, r=.2) for d in (-2.6, 2.6, 3.9)]
    # ---- the second carriageway beyond the promenade, with its parked cars and what drives there
    big = [q for q in ST_ if 2330 < q['s'] < LEPIC and q['side'] > 0]; A['asides'] = []
    for a, b in ((2360, 3118), (3212, 3480)):
        cut = [a] + [v for q in sorted(big, key=lambda q: q['s']) if a < q['s'] < b for v in (q['s'] - q['hw'] - 6, q['s'] + q['hw'] + 6)] + [b]
        for u, v in zip(cut[::2], cut[1::2]):
            if v - u > 15: A['asides'].append({'fromM': round(u), 'toM': round(v), 'side': 'right', 'lat': [15.4, 22.6]})
    PAINT = ('#23262c', '#c9ccce', '#e9ebea', '#2c3b60', '#8f1f28', '#5f6b52', '#d8c9a4', '#7f9fb4')
    def cars(a, b, lat, keep, face=0, side='right'):
        s = a
        while s < b:
            if R.random() < keep and not mouth(s, 1, 5) and not cross(s, 8): items.append(it(R.choice(('hatch', 'hatch', 'sedan', 'suv')), round(s, 1), side, lat=lat, r=1, face='along', rot=face, paint=R.choice(PAINT)))
            s += 5.6 + (9 * R.random() if R.random() < .3 else 0)
    for q in A['asides']: cars(q['fromM'] + 4, q['toM'] - 3, 21.5, .5)
    for a, b, k in ((704, 905, .5), (1000, 2300, .42), (7940, 9270, .42)): cars(a, b, 4.5, k)
    T['movers'] += [{'kind': 'line', 'cars': [c], 'fromM': a, 'toM': b, 'side': 'right', 'lat': 18.4, 'upM': .31, 'speed': v, 'offsetM': o, 'restM': 60, 'reverse': True, 'paints': [p]} for c, a, b, v, o, p in (('bus', 2362, 3116, 7.5, 80, '#e6efe6'), ('sedan', 2362, 3116, 9, 420, '#23262c'), ('hatch', 2362, 3116, 8.5, 640, '#c9ccce'), ('sedan', 3214, 3478, 8, 90, '#23262c'))]
    # ---- the viaduct over the cemetery: iron sides; paper lanterns across the boulevard de Clichy
    for s in range(6525, 6741, 4):
        for sd in ('left', 'right') if s > 6574 else ('right',): items.append(it('viarail', s, sd, lat=7.45, r=.1, up=-.02))
    for s in (3216, 3233, 3250, 3267, 3284, 3301, 3318, 3341, 3375, 3392, 3409): items.append(it('guirlande', s, 'right', lat=0, face='along', r=.1))
    # ---- people out for the evening
    S['streetPeople'].update(smooth=1, look={'shorts': .35, 'skirts': .3, 'jackets': .08, 'packs': .12, 'caps': .06, 'hoodies': .02, 'shirts': ['#f4f1e8', '#2b4a78', '#c23b2e', '#e9c04c', '#5b8f7a', '#7fa6c9', '#23262d', '#e79aa6']})
    S['streetPeople']['zones'] += [z(a, b, side=sd, per100=n, walk=[lo, hi]) for a, b, sd, n, lo, hi in ((560, 980, 'right', 20, 2.6, 5), (980, 2330, 'right', 13, 2.6, 5), (2340, 3130, 'right', 20, 2.4, 8), (3130, 3640, 'right', 24, 2.4, 7.5), (6520, 6860, 'right', 9, 1, 2.4), (6520, 6860, 'left', 9, 1, 2.4), (6864, 7130, 'right', 30, 2.4, 5), (7130, 7920, 'right', 12, .9, 1.6), (7920, 9280, 'right', 15, 2.6, 5), (9280, 9700, 'right', 22, 2, 4.4), (12280, 13110, 'right', 8, 1.6, 4.8), (13570, 14510, 'left', 12, 1.2, 3.8), (13570, 14510, 'right', 14, .8, 2))]


def evening(S, api, M):
    """What happens on the way back, as the lamps come on: a train in the little station by the rue de Rome, a merry-go-round on the place, the firemen's ball. Things: evening_kit.py."""
    A, T, it, z = S['avenue'], S['street'], api['it'], api['z']; items = T['items']; T['kits'].append('models/paris/evening.json'); ll = lambda p: [round(float(M.la0 - p[1] / R_), 7), round(float(M.lo0 + p[0] / M.kx), 7)]
    def at(s, lat, along=0): u = M.dir(s); return M.at(s) + np.array([-u[1], u[0]]) * lat + u * along
    out = lambda s: math.degrees(math.atan2(*(lambda u: (-u[1], u[0]))(M.dir(s))))      # (the yaw of a thing on the right that looks at the road: its front is −z)
    def yaw(s): u = M.dir(s); n = (u[1], -u[0]); return round(math.degrees(math.atan2(-n[0], -n[1])), 1)
    put = lambda asset, s, lat, along=0, y=None, turn=0, **o: items.append({'asset': asset, 'atM': s, 'side': 'right', 'lat': lat, 'r': .1, 'xz': [round(float(v) * EARTH, 2) for v in at(s, lat, along)], 'yaw': round(yaw(s) + turn, 1), **({'y': round(float(y), 2)} if y is not None else {}), **o})
    clear = lambda a, b, l0, l1, keep=(): items.__setitem__(slice(None), [q for q in items if not (a < q.get('atM', 0) < b and q.get('side') == 'right' and l0 <= q.get('lat', 0) <= l1 and q['asset'] not in keep)])
    # ---- the sheds and stairs the map draws as brown boxes on the pavement
    from paris.junctions import houses
    k = .00004
    for x, y, p, r in houses(M):
        s, l = M.find(x, y); a = abs(float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)))) / 2
        if a < 60 and 0 < l < 18 and (560 < s < LEPIC or 6530 < s < 9750) or a < 140 and -20 < l < 0 and (6690 < s < 6870 or 3400 < s < LEPIC): la, lo = ll((x, y)); S['cityBlocks'].setdefault('areas', []).append({'pts': [[round(la + i * k, 6), round(lo + j * k, 6)] for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))], 'drop': True})
    # ---- the station: tracks end at the boulevard, a lit train comes and goes
    s0 = 7588; y = M.y(s0) - .84; put('gare', s0, 7.5, y=y)
    for m in range(7566, 7611, 4): put('viarail', m, 6.98, y=M.y(m) + .27)
    path = [ll(at(s0, v, 4.5)) for v in (7.5 + 19, 7.5 + 104)]; T['movers'].append({'kind': 'shuttle', 'asset': 'rame', 'path': path, 'y': round(float(y + .1), 2), 'speed': 7, 'waitS': 9, 'turns': False, 'phase': .1})
    # ---- the merry-go-round
    s1 = 8466; clear(s1 - 11, s1 + 11, 6.6, 40, ('lamp_single',)); put('manege', s1, 16); h = M.y(s1) + .29; T['movers'].append({'kind': 'spin', 'axis': 'y', 'asset': 'manege_tour', 'at': ll(at(s1, 16)), 'y': round(float(h), 2), 'rpm': 3.2, 'yaw': 0})
    for d, l, q in ((-9, 11, 'glace'), (9.5, 12, 'fleurs'), (-10.5, 19, 'bench'), (10.5, 19, 'bench'), (-7, 24, 'oranger'), (7, 24, 'oranger'), (-3.5, 25, 'oranger'), (3.5, 25, 'oranger')): put(q, s1, l, d)
    for d, l in ((-11.5, 14), (11.5, 15.5), (-8.5, 26), (8.5, 26)): put('lamp_double', s1, l, d, turn=90)
    for d in (-13, 13): S['treeRows'].append({'fromM': s1 + d, 'toM': s1 + d + .5, 'lateralM': 22, 'everyM': 5, 'species': ['tilleul0'], 'sides': 'right', 'scale': .66})
    # ---- the firemen's ball
    s2 = 8906; clear(s2 - 21, s2 + 21, 5.9, 40, ('lamp_single',)); S['treeRows'][:] = [q for q in S['treeRows'] if not (s2 - 21 < q['fromM'] < s2 + 21 and q.get('sides') == 'right' and q['lateralM'] < 12)]
    put('piste', s2, 12.6); put('lampions', s2, 12.6); put('estrade', s2, 18.8); put('pompier', s2, 12.5, -15.5, turn=62)
    for d, l in ((9.5, 9.5), (12, 13), (9.8, 16.4), (15, 10)): put('cafe', s2, l, d)
    for d in (8, 13.5, 17): put('buis_or', s2, 7.6, d)
    S['streetPeople']['zones'] += [z(a, b, side='right', per100=n, walk=[lo, hi]) for a, b, n, lo, hi in ((7566, 7608, 26, .8, 2.2), (8452, 8482, 40, 2, 6), (8884, 8930, 46, 1.2, 4))]
    items[:] = [q for q in items if not (q['asset'] in ('hatch', 'sedan', 'suv') and q.get('side') == 'right' and any(u < q['atM'] < v for u, v in ((8434, 8496), (8866, 8934))))]      # (nothing parked before either)
    # ---- the garden's upper side below the basilica: a stone wall with roses and ivy, trees over it
    for i, m in enumerate(range(5242, 5398, 4)): items.append(it(('mur', 'mur_lierre', 'mur', 'mur_rose', 'mur_lierre')[i % 5] if i != 21 else 'mur_porte', m, 'left', lat=6.55, r=.1, y=round(M.y(m) + .2, 2)))
    for l in (8.4,): items.append(it('mur', 5239.8, 'left', lat=l, r=.1, y=round(M.y(5240) + .2, 2), face='along'))
    for i, m in enumerate(range(5246, 5398, 8)): S['treeRows'].append({'fromM': m, 'toM': m + .5, 'lateralM': (9.4, 12.5, 10.4)[i % 3], 'everyM': 5, 'species': [('tilleul0', 'marronnier0', 'hazel')[i % 3]], 'sides': 'left', 'scale': (.5, .62, .8)[i % 3]})
    S['mountainRoad']['guardwalls'] = []
    # ---- the ends of the planted strip; ground laid where the map leaves a hole beside the pavement; two painted walls on bare house sides
    for m, r in ((1012, 180), (2200, 0)): q = next(v for v in A['stretches'] if v['fromM'] <= m + (5 if r else -5) < v['toM']); items.append(it('nez', m + (1.2 if r else -1.2), 'left', lat=round(q['left'] + q['walkL'], 2), r=.1, face='along', rot=0 if not r else 180, y=round(M.y(m), 2)))
    A['asides'] += [{'fromM': a, 'toM': b, 'side': sd, 'lat': [l, h], 'kind': 'stone'} for a, b, sd, l, h in ((3640, 3692, 'left', 6.2, 36), (3640, 3680, 'right', 6.2, 34), (4850, 4896, 'left', 5.9, 10.5), (4850, 4892, 'right', 5.9, 9.5), (4850, 4866, 'right', 9.5, 17), (5352, 5400, 'right', 6.1, 17), (5386, 5400, 'left', 6.1, 6.4))] + [{'fromM': 13552, 'toM': 13640, 'side': 'left', 'lat': [10.9, 35], 'kind': 'stone', 'up': .09}] + [{'fromM': a, 'toM': b, 'side': 'left', 'lat': [l, h], 'kind': 'road'} for a, b, l, h in ((11880, 11984, 6, 32), (14836, 14910, 6, 26), (10436, 10652, 4, 25), (6850, 6886, 4.6, 24), (3390, 3412, 4.6, 14))]
    items += [it('fresque1', 3652.9, 'left', lat=12.6, r=.1, y=round(M.y(3653) + 3.0, 2), face='along', rot=180), it('fresque2', 5399.0, 'right', lat=13.0, r=.1, y=round(M.y(5399) + 1.6, 2), face='along', rot=180)]
    for m, l in ((5133, 9), (5137, 12.5), (5142, 9.5), (5147, 13), (5151, 10), (5140, 16)): S['treeRows'].append({'fromM': m, 'toM': m + .5, 'lateralM': l, 'everyM': 5, 'species': [('hazel', 'tilleul0')[int(l) % 2]], 'sides': 'left', 'scale': .5 if int(l) % 2 else .8})
    for m, l in ((512, 21), (528, 23), (544, 20), (560, 12), (578, 12)): S['treeRows'].append({'fromM': m, 'toM': m + .5, 'lateralM': l, 'everyM': 5, 'species': ['marronnier0'], 'sides': 'right', 'scale': .6})
    items += [it('bench', m, 'right', lat=l, r=.4, rot=180) for m, l in ((520, 19), (536, 19.5), (552, 14))] + [it('kiosque', 528, 'right', lat=17.5, r=2)]
    for m in range(5048, 5236, 5): S['treeRows'].append({'fromM': m, 'toM': m + .5, 'lateralM': 9 + (m // 5 % 3) * 2.2, 'everyM': 5, 'species': ['hazel'], 'sides': 'right', 'scale': .42 + .06 * (m % 3)})      # (the bank below the terrace)
    for m in range(5131, 5153, 5): items += [it('buis_rouge', m, 'left', lat=7.4, r=.1), it('buis', m + 1, 'left', lat=10.6, r=.1, scale=1.25)]
    S['paving'] = [r for q in S['paving'] for r in ([{**q, 'toM': 6574}, {**q, 'fromM': 6742}] if q['fromM'] < 6600 < q['toM'] else [q])]      # (under the viaduct there is grass, not paving)
    # ---- where one paving meets another on the Butte: a granite sill across the pavement
    for m, l, n in ((3654, 5, 3), (4600, 4.9, 2.4), (4984, 4.9, 2.4), (5040, 4.9, 2.4)):
        for sd in ('left', 'right'): items.append(it('seuil', m, sd, lat=l, r=.1, y=round(M.y(m) + .27, 2)))


import math
import numpy as np
R_ = 6371000 * math.pi / 180; EARTH = 6378137 / 6371000      # (the engine's metres on the map: a larger earth than junctions.py's)
