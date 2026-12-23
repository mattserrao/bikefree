"""[paris treatment, 23 Dec 2026] Paris: the road part. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).

One carriageway from kerb to kerb (js/engine/one-road.js), dry by day and a little damp at dusk; where the lap rides one avenue twice the two passes meet half way, so nothing is laid twice. The streets that leave it are
read off the map (junctions.py, junctions.json). What stands on the pavements: dress() below, its things: street_kit.py."""
import json, os

# ---- the lap in stretches: [from, to, kerb right, pavement right, beyond right, kerb left, pavement left, beyond left]. Kerb left 't': shared with the other pass of the same avenue, half way across;
#      'm': a planted strip between the two. "beyond" is laid 22 m out, level: stone, gravel, or none (the ground's own)
LEPIC, TERTRE, LAMARCK = 3640, 4760, 5240
ST = [
    (0, 384, 7, 12, 'stone', 't', 0, 'none'),                    # the Champs-Élysées, up
    (384, 520, 14, 10, 'stone', 13.2, 0, 'none'),                # Étoile, the east side (on the left the setts run out to the champs builder's round island, 56 m about the Arc)
    (520, 980, 5.6, 7.4, 'stone', 't', 0, 'none'),               # avenue de Wagram, place des Ternes
    (980, 2330, 5.6, 7.4, 'stone', 'm', 0, 'none'),              # boulevard de Courcelles: a strip of box and flowers between the carriageways
    (2330, 3130, 4.8, 8.6, 'stone', 't', 0, 'none'),             # boulevard des Batignolles: the promenade on the right
    (3130, 3190, 7, 6, 'stone', 't', 0, 'none'),                 # place de Clichy
    (3190, 3420, 4.8, 8.6, 'stone', 3.5, 0, 'none'),             # boulevard de Clichy (the two passes lie on one line here)
    (3420, LEPIC, 4.8, 8.6, 'stone', 5, 2.6, 'stone'),
    (4600, 4850, 3.6, 2.2, 'stone', 3.6, 2.2, 'stone'),          # the square, the way to the basilica
    (4850, 4960, 3.6, 2.4, 'none', 3.6, 2.4, 'none'),
    (5130, 5400, 3.6, 2.6, 'none', 3.6, 2.6, 'none'),
    (6520, 6760, 4.6, 3, 'none', 4.6, 3, 'none'),                # rue Caulaincourt: the viaduct over the cemetery
    (6760, 6864, 4.8, 6, 'stone', 4.8, 4, 'stone'),
    (6864, 7080, 4.8, 7, 'stone', 3.5, 0, 'none'),               # boulevard de Clichy, back
    (7080, 7130, 6, 6, 'stone', 't', 0, 'none'),
    (7130, 7920, 3.9, 3, 'stone', 't', 0, 'none'),               # boulevard des Batignolles: the houses at the kerb
    (7920, 9280, 5.6, 7.4, 'stone', 'm', 0, 'none'),
    (9280, 9750, 5.2, 5, 'stone', 't', 0, 'none'),
    (9750, 10082, 14, 10, 'stone', 13.2, 0, 'none'),               # Étoile, all the way round
    (10082, 10500, 7, 12, 'stone', 't', 0, 'none'),              # the Champs-Élysées, down
    (10500, 10628, 7, 12, 'stone', 21, 12, 'stone'),             # (beside the finish line's own metres the lap passes once)
    (10628, 11180, 7, 12, 'stone', 't', 0, 'none'),
    (11180, 11905, 7, 6, 'gravel', 't', 0, 'none'),              # the gardens
    (11905, 11980, 9, 6, 'stone', 10, 4, 'stone'),               # Concorde: on the left setts out to 14 m, the champs builder's islands beyond
    (11980, 12270, 9, 6, 'stone', 14, 0, 'none'),
    (12270, 13120, 5.5, 6, 'none', 5, 5, 'stone'),               # the quay
    (13120, 13560, 5, 3, 'stone', 5, 3, 'stone'),                # the Louvre
    (13560, 14520, 3.7, 2.8, 'stone', 6.6, 4.4, 'gravel'),       # rue de Rivoli
    (14520, 14840, 8, 6, 'stone', 14, 0, 'none'),
    (14840, 14900, 8, 6, 'stone', 10, 4, 'stone'),
    (14900, 15620, 7, 6, 'gravel', 't', 0, 'none'),
    (15620, 16191, 7, 12, 'stone', 't', 0, 'none'),
]
CHAMPS, ETOILE = 14, 69.1
# stone from kerb to kerb: the Champs with the Étoile and Concorde, the Butte, the Louvre
STONE = [(14540, 16191), (0, 548), (LEPIC, LAMARCK), (9722, 12260), (13120, 13560)]
SKIP = {2249.1, 3195.4, 3354.5, 3597.4, 4517.1, 4593.2, 4730.4, 4813.6, 5389.0, 5390.2, 8474.7, 8502.6, 9277.1, 9378.7, 7120.0, 11583.6, 11956.5, 11997.0, 12017.6, 12191.6, 12214.7, 13014.7, 13256.3, 13592.6, 14533.0, 14646.4, 14706.6, 14756.1, 13897.3, 14063.6, 14331.7, 14410.9, 14481.9, 13997.5, 10598.5}
PROM = (2330, 3640)      # (the promenade: only the large streets cut it)


def stretches(M):
    """Each row by 20 m where the other pass's distance matters, one entry while nothing changes."""
    out = []
    for a, b, r, wr, br, l, wl, bl in ST:
        if l not in ('t', 'm'): out.append(dict(fromM=a, toM=b, left=l, right=r, walkL=wl, walkR=wr, beyondL=bl, beyondR=br)); continue
        n = max(1, round((b - a) / 20)); last = None
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; g = [q[0] for q in (M.other(min(M.end - 8, max(8, m))) for m in (u + 1, (u + v) / 2, v - 1)) if q]; h = max(g) / 2 + .03 if g else last['h'] if last else 5.03
            h = round(max(3.5, h), 2); left, walk = (h, 0) if l == 't' or h < 4.7 else (3.7, round(h - 3.7, 2))
            if last and abs(last['h'] - h) < .07: last['q']['toM'] = round(v, 1); continue
            q = dict(fromM=round(u, 1), toM=round(v, 1), left=left, right=r, walkL=walk, walkR=wr, beyondL='none', beyondR=br); out.append(q); last = {'h': h, 'q': q}
    return out


def apply(S, api):
    from paris.junctions import Lap
    M = Lap(); A, R, END = S['avenue'], S['road'], api['END']
    stone = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'cobble', 'tone': 1, 'warm': 0, 'edges': False, 'centre': 0, **o}
    ends = sorted(STONE); tar = [(b, a) for (_, b), (a, _) in zip(ends, ends[1:])]
    R.update(one=1, summer=1, sett=[.2, .14], arch=.17, wear=1.22, damp=[[0, .12], [4400, .10], [6000, .22], [7600, .5], [9700, .72], [END, .72]], surface='fresh', zones=[stone(a, min(b, END)) for a, b in ends] + [{'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.22, 'warm': 0, 'edges': False, 'centre': 0} for a, b in tar])
    R['zones'].sort(key=lambda q: q['fromM'])
    A.update(one=1, summer=1, smooth=1, chunkM=400, asphalt='#7b7772', walk='#a9a297', kerb='#c3bcae', stone='#b2a997', gravel='#cdbb97', stretches=stretches(M), junctions=[], crossings=[], sills=[548.5, LEPIC - .5, 9721.5, 12260.5, 13119.5, 13560.5, 14539.5], noPaint=[[0, 700], [3120, 3430], [LEPIC - 20, 5260], [6856, 7140], [9280, 12270], [13110, 13570], [14530, END]])
    # ---- the streets that leave
    J = json.load(open(os.path.join(api['ROOT'], 'tools/paris/junctions.json'))); A['streets'] = []
    kind = lambda s: next((q for q in ST if q[0] <= s < q[1]), None)
    for q in J:
        s, k = q['s'], kind(q['s'])
        if s in SKIP or not k or 4600 < s < 5400 or q['side'] < 0 and (k[5] in ('t', 'm') or k[5] == 3.5): continue
        if PROM[0] < s < PROM[1] and q['side'] > 0 and q['kind'] in ('residential', 'unclassified'): continue
        shut = s < 560 or 9700 < s; A['streets'].append({'s': s, 'side': q['side'], 'name': q['name'], 'hw': q['hw'], 'L': q['L'], 'way': q['way'], **({'one': 1} if q['one'] else {}), **({'cars': 0} if shut else {})})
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
