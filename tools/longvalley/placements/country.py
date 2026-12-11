"""Long Valley — the countryside's signature features and scatter (10 Dec 2026, Project doc
claude/long-valley-variety-plan.md; user: "variety and interest" — the rides' long empty stretches: the Corniche plateau,
the alpine climbs, Combe de Fer and the Forêt Creuse, the Lande, the Route des Vignes, the lake, the headland, the desert).

Built by js/world/toolbox/landmarks/longvalley/country.js (lv_country) from the Blender kits models/longvalley/country.json
and countryprops.json (tools/blender/longvalley/country.py, countryprops.py).

Each item is anchored to a road: a fraction along it, an offset from its centre line. Two candidate spots are written —
the given side and the mirror across the road — with the road point it faces; the builder takes the first that is dry,
off every way and not too steep, and sets the piece on the lowest ground under its footprint (heights at run time).
  reach:  'hero'  a horizon landmark (drawn to ~6 km, its lowest LOD far off)
          'bldg'  a building (to ~2.5 km)
          'prop'  a small piece (to ~700 m)
"""
import math, os, sys


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def placements(road, ll, offset_line, LY):
    LY_ = LY
    items, roads = [], {}

    def at(name, t):
        if name not in roads:
            _, _, _, P, _, s = road(name); roads[name] = (P, s)
        P, s = roads[name]
        d = max(0.0, min(1.0, t)) * s[-1]
        i = max(1, min(len(P) - 2, next((k for k, v in enumerate(s) if v >= d), len(s) - 1)))
        x, y = P[i][0], P[i][1]
        dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; L = math.hypot(dx, dy) or 1
        return x, y, dx / L, dy / L

    def put(asset, name, t, off, side=1, reach='bldg', scale=1.0, r=6.0, shift=0.0, tag=None, face=True):
        """`off` m from the road's centre (side 1: right of travel), `shift` m along it; faces the road unless face=False."""
        x, y, tx, ty = at(name, t)
        nx, ny = ty, -tx   # (right of travel)
        x += tx * shift; y += ty * shift
        cands = [ll(x + nx * off * side, y + ny * off * side), ll(x - nx * off * side, y - ny * off * side)]
        items.append({'a': asset, 'p': cands, 'f': ll(x, y) if face else None, 'reach': reach, 's': round(scale, 3), 'r': r,
                      'yaw': None if face else round(_h(len(items) * 3.7) * 6.283, 3), **({'tag': tag} if tag else {})})

    # ---- the Corniche plateau (Chemin du Moulin, the Corniche: 7.7 km with nothing near): a windmill on the ridge, a hamlet
    put('lv_cwindmill', 'Chemin du Moulin', .55, 95, 1, 'hero', r=8, tag='windmill', scale=1.25)
    put('lv_clongere', 'Chemin du Moulin', .35, 32, -1, r=10)
    put('lv_cfarmbarn', 'Chemin du Moulin', .35, 52, -1, r=9, shift=22)
    put('lv_coven', 'Chemin du Moulin', .35, 26, -1, 'prop', r=3, shift=-14)
    put('lv_clavoir', 'Chemin du Moulin', .33, 20, 1, 'prop', r=5)
    put('lv_ccalvaire', 'Chemin du Moulin', .34, 7.5, 1, 'prop', r=2)
    put('lv_cfieldbarn', 'Chemin du Moulin', .68, 55, 1, r=6)
    put('lv_cruin', 'Chemin du Moulin', .82, 38, -1, r=7)
    put('lv_ccalvaire', 'Chemin du Moulin', .92, 7.5, -1, 'prop', r=2)
    put('lv_cchapel_gable', 'Corniche', .38, 70, 1, 'hero', r=10)
    put('lv_cfieldbarn', 'Corniche', .62, 45, -1, r=6)
    put('lv_cruin', 'Corniche', .18, 30, 1, r=7)
    put('lv_ccalvaire', 'Corniche', .05, 7.5, 1, 'prop', r=2)
    # ---- the abbey on its hill above the valley, seen from the main loop (Route de la Brume)
    put('lv_cabbey', 'Route de la Brume', .5, 130, 1, 'hero', r=22, scale=1.3)
    put('lv_cfieldbarn', 'Route de la Brume', .22, 40, -1, r=6)
    put('lv_ccalvaire', 'Route de la Brume', .78, 7.5, 1, 'prop', r=2)
    # ---- Pavé des Moulins (the Kerbrume circuit's back straight, ridden 5–6 times): a calvaire and a field barn
    put('lv_ccalvaire', 'Pavé des Moulins', .5, 7, 1, 'prop', r=2)
    put('lv_cfieldbarn', 'Pavé des Moulins', .3, 34, -1, r=6)
    # ---- the alpine climbs: a ruined keep on a spur (horizon), field barns, a wayside cross
    put('lv_ckeep', 'Route des Granges', .72, 85, 1, 'hero', r=12, scale=1.15)
    put('lv_cfieldbarn', 'Montée du Haut-Col', .28, 32, -1, r=6)
    put('lv_cruin', 'Montée du Haut-Col', .78, 30, 1, r=7)
    put('lv_cfieldbarn', 'Route des Granges', .45, 30, 1, r=6)
    put('lv_ccalvaire', 'Montée du Pic', .4, 7.5, 1, 'prop', r=2)
    put('lv_cruin', 'Montée du Pic', .2, 28, -1, r=7)
    put('lv_ccalvaire', 'Corniche des Neiges', .5, 7.5, -1, 'prop', r=2)
    # ---- Combe de Fer and the Forêt Creuse: a clearing with a dolmen and menhirs, boulder chaos, a forest chapel, logs
    put('lv_cdolmen', 'Combe de Fer', .45, 24, 1, 'prop', r=4, tag='clearing')
    for k, (a, off, sh) in enumerate([('lv_cmenhir3', 34, -10), ('lv_cmenhir2', 18, 12), ('lv_cmenhir1', 30, 18)]):
        put(a, 'Combe de Fer', .45, off, 1, 'prop', r=2, shift=sh, face=False)
    for k in range(6):
        put(f'lv_cboulder{1 + k % 3}', 'Combe de Fer', .7, 12 + 9 * _h(k * 2.1), 1 if k % 2 else -1, 'prop', r=4, shift=(k - 2.5) * 11, face=False, scale=.8 + .5 * _h(k * 5.3))
    put('lv_clogs', 'Combe de Fer', .2, 8.5, 1, 'prop', r=3)
    put('lv_clogs', 'Combe de Fer', .6, 8.5, -1, 'prop', r=3)
    put('lv_ccalvaire', 'Combe de Fer', .9, 7.5, 1, 'prop', r=2)
    put('lv_cchapel_gable', 'Route de la Forêt', .3, 30, -1, 'bldg', r=10, tag='clearing')
    put('lv_clavoir', 'Route de la Forêt', .3, 22, -1, 'prop', r=5, shift=16)
    for k in range(5):
        put(f'lv_cboulder{1 + k % 3}', 'Route de la Forêt', .55, 11 + 8 * _h(k * 3.3), 1 if k % 2 else -1, 'prop', r=4, shift=(k - 2) * 13, face=False, scale=.9 + .4 * _h(k * 1.9))
    put('lv_cmenhir3', 'Route de la Forêt', .8, 14, 1, 'prop', r=2, face=False)
    put('lv_clogs', 'Route de la Forêt', .7, 8.5, -1, 'prop', r=3)
    # ---- the Lande: a standing-stone alignment (horizon), a field chapel with its spire
    for k in range(13):
        put(f'lv_cmenhir{1 + (k * 7) % 3}', 'Boucle de la Lande (ouest)', .5, 42 + 3 * _h(k * 4.1), 1, 'prop', r=2, shift=(k - 6) * 9, face=False, scale=.85 + .45 * _h(k * 2.7), tag='alignment')
    put('lv_cmenhir3', 'Boucle de la Lande (ouest)', .5, 62, 1, 'hero', r=2, scale=1.35, face=False)
    put('lv_cchapel_spire', 'Boucle de la Lande (nord)', .5, 70, 1, 'hero', r=12)
    put('lv_cdolmen', 'Boucle de la Lande (est)', .5, 28, -1, 'prop', r=4)
    put('lv_ccalvaire', 'Chemin de la Lande', .5, 7.5, 1, 'prop', r=2)
    # ---- the Route des Vignes' descent: terraces of vines up the slope, the small château by the road
    # (high.py's vineyard plots run x 5900–9650 on the upper descent: these terraces are on the lower slopes, near the Corniche)
    for row in range(3):
        for k in range(5):
            put('lv_cvines', 'Route des Vignes', .905 + k * .0019, 15 + row * 8, 1, 'bldg', r=11)
    put('lv_cchateau', 'Route des Vignes', .875, 46, -1, 'hero', r=14)
    put('lv_cstall', 'Route des Vignes', .875, 8, -1, 'prop', r=2, shift=-24)
    put('lv_ccalvaire', 'Route des Vignes', .66, 7.5, 1, 'prop', r=2)
    put('lv_cfieldbarn', 'Route des Vignes', .96, 36, -1, r=6)
    # ---- the lake road (Route des Gorges by the Lac des Brumes): a fishing pontoon at the shore, a lavoir, a cross
    put('lv_cpontoon', 'Route des Gorges', .1, 40, 1, 'prop', r=6, tag='shore')
    put('lv_clavoir', 'Route des Gorges', .16, 16, -1, 'prop', r=5)
    put('lv_ccalvaire', 'Route des Gorges', .22, 7.5, -1, 'prop', r=2)
    put('lv_cfieldbarn', 'Route des Gorges', .45, 40, -1, r=6)
    put('lv_cruin', 'Route des Gorges', .62, 34, 1, r=7)
    # ---- the headland: pink granite chaos with the customs-officers' hut, the sailors' chapel on the point, cabins, huts
    put('lv_ccustoms_hut', 'Rue du Port', .45, 30, 1, 'bldg', r=7, tag='seaward')
    for k in range(7):
        put(f'lv_cboulder{1 + k % 3}', 'Rue du Port', .45 + (k - 3) * .012, 22 + 14 * _h(k * 1.7), 1, 'prop', r=4, face=False, scale=.8 + .7 * _h(k * 6.1), tag='seaward')
    put('lv_csailors_chapel', 'Lighthouse Road', .7, 34, 1, 'hero', r=8, tag='seaward')
    put('lv_ccabins', 'Lighthouse Road', .3, 24, 1, 'bldg', r=8, tag='seaward')
    put('lv_cfishhut', 'Rue du Port', .15, 22, 1, 'bldg', r=4, tag='seaward')
    put('lv_cfishhut', 'Lighthouse Road', .55, 22, 1, 'bldg', r=4, tag='seaward')
    put('lv_ccabins', 'Quai des Lanternes', .7, 16, -1, 'bldg', r=8, tag='seaward')
    # ---- the desert: a caravanserai ruin, a well, wind-carved arches
    put('lv_ccaravanserai', "Circuit de l'Oasis (nord)", .5, 62, 1, 'hero', r=22)
    put('lv_cwell', 'Voie des Colonnes', .3, 14, 1, 'prop', r=3)
    put('lv_carch', 'Montée des Sables', .4, 55, 1, 'hero', r=10, face=False)
    put('lv_carch', 'Route des Dunes', .75, 70, -1, 'hero', r=10, face=False)
    put('lv_cwell', 'Piste des Caravanes', .5, 16, -1, 'prop', r=3)
    # ---- (re-measured gaps, 11 Dec) the Lande's loop and the desert's long pistes: something every ~700 m
    LANDE = ['lv_cmenhir2', 'lv_ccalvaire', 'lv_cmenhir1', 'lv_cruin', 'lv_cmenhir3', 'lv_cdolmen', 'lv_cfieldbarn']
    k = 0
    for nm in ('Boucle de la Lande (ouest)', 'Boucle de la Lande (nord)', 'Boucle de la Lande (est)', 'Chemin de la Lande'):
        for t in (.15, .35, .62, .85):
            a = LANDE[k % len(LANDE)]; k += 1
            reach = 'bldg' if a in ('lv_cruin', 'lv_cfieldbarn') else 'prop'
            put(a, nm, t, 14 + 30 * _h(k * 2.3), 1 if k % 2 else -1, reach, r=6 if reach == 'bldg' else 3, face=reach == 'bldg' or a == 'lv_ccalvaire', scale=1 + .3 * _h(k * 4.7) if 'menhir' in a else 1)
    k = 0
    for nm in ('Route des Dunes', "Circuit de l'Oasis (nord)", 'Voie des Colonnes', 'Piste des Caravanes', 'Montée des Sables'):
        for t in (.2, .45, .7, .92):
            k += 1
            a = 'lv_carch' if k % 3 == 0 else 'lv_cwell'
            put(a, nm, t, (60 + 50 * _h(k)) if a == 'lv_carch' else 14, 1 if k % 2 else -1, 'hero' if a == 'lv_carch' else 'prop', r=10 if a == 'lv_carch' else 3, face=a != 'lv_carch', scale=.8 + .5 * _h(k * 3.1) if a == 'lv_carch' else 1)
    # ---- Pommeraye: the orchard farm's cider press and the roadside stall
    put('lv_cciderpress', 'Route des Vergers', .4, 26, 1, 'bldg', r=6)
    put('lv_cstall', 'Route des Vergers', .4, 7.5, 1, 'prop', r=2, shift=6)
    put('lv_cchapel_spire', 'Route des Vergers', .85, 60, -1, 'hero', r=12)

    # ---- the climbs (user: "climb km signs with gradient, numbered hairpins, road graffiti"): a borne at every km from the
    # foot (the summit's name, its height, the km to the top, the next km's mean gradient), numbered bends (from the top
    # down, as the Alpine climbs number them) where a climb turns hard, the fans' words on the road. (Le Mur's 21 hairpins
    # are numbered by high.js; the Pic's race climb has its own paint in pic.js — no paint here on those roads.)
    signs, paint, BENDS = [], [], {}
    CLIMBS = {'Route de la Forêt': 'CÔTE DE LA FORÊT', 'Le Mur': 'LE MUR', 'Route des Vignes': 'CÔTE DES VIGNES',
              'Route de la Brume': 'CÔTE DE LA BRUME', 'Combe de Fer': 'COMBE DE FER', 'Montée du Haut-Col': 'COL DU HAUT-COL',
              'Montée du Pic': 'PIC DES BRUMES', 'Montée du Cratère': 'CRATÈRE DE BRAISE', 'Chemin du Moulin': 'CÔTE DU MOULIN'}
    PAINTED = ('Route de la Forêt', 'Le Mur', 'Route des Vignes', 'Chemin du Moulin', 'Montée du Cratère')
    for nm, title in CLIMBS.items():
        try: _, _, _, P, _, s = road(nm)
        except IndexError: continue
        if P[0][2] > P[-1][2]: P = P[::-1]; s = [s[-1] - v for v in s[::-1]]
        L, top = s[-1], max(p[2] for p in P)
        idx = lambda d: max(0, min(len(P) - 1, next((k for k, v in enumerate(s) if v >= d), len(s) - 1)))
        def side_pt(i, off):
            a, b = P[max(0, i - 2)], P[min(len(P) - 1, i + 2)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
            return P[i][0] + dy / l * off, P[i][1] - dx / l * off, dx / l, dy / l
        for k in range(int(L // 1000) + 1):
            d = k * 1000 + 60
            if L - d < 400: break
            i, j = idx(d), idx(min(L, d + 1000))
            g = 100 * (P[j][2] - P[i][2]) / max(1, s[j] - s[i])
            if g < 1.5 and k: continue
            x, y, tx, ty = side_pt(i, 6.5)
            signs.append({'kind': 'borne', 'p': ll(x, y), 'f': ll(P[i][0] - tx * 30, P[i][1] - ty * 30), 'side': ll(*side_pt(i, -6.5)[:2]), 'c': ll(P[i][0], P[i][1]),
                          'lines': [title, f'ALT. {round(top)} M', f'SOMMET {round((L - d) / 1000)} KM', f'PENTE {max(0.0, g):.1f} %']})
        # bends: the heading turns more than ~95° within ±100 m
        bends, last, W = [], -99, 20
        for i in range(W, len(P) - W):
            a = math.atan2(P[i][1] - P[i - W][1], P[i][0] - P[i - W][0]); b = math.atan2(P[i + W][1] - P[i][1], P[i + W][0] - P[i][0])
            t = (b - a + math.pi) % (2 * math.pi) - math.pi
            if abs(t) > 1.65 and i - last > 2 * W: bends.append((i, t)); last = i
        if nm != 'Le Mur': BENDS[nm] = bends
        if nm != 'Le Mur':
            for n, (i, t) in enumerate(reversed(bends)):
                j = max(0, i - 9)   # (the board ~45 m before the bend, on the outside of the turn)
                x, y, tx, ty = side_pt(j, 6.5 if t > 0 else -6.5)
                signs.append({'kind': 'virage', 'p': ll(x, y), 'f': ll(P[j][0] - tx * 30, P[j][1] - ty * 30), 'side': ll(*side_pt(j, -6.5 if t > 0 else 6.5)[:2]), 'c': ll(P[j][0], P[j][1]),
                              'lines': ['VIRAGE', str(n + 1)]})
        if nm in PAINTED:
            for k, i in enumerate(range(30, len(P) - 30, 26)):
                if _h(k * 1.3 + len(nm)) > .45: continue
                a, b = P[i - 2], P[i + 2]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
                paint.append({'p': ll(P[i][0], P[i][1]), 'd': ll(P[i][0] + dx / l * 10, P[i][1] + dy / l * 10), 'o': round((_h(k * 7.1) - .5) * 2.4, 2)})

    # ---- the villages' entry signs (the name on white in a red border; the back, leaving, the name struck through): where
    # each road comes into a village — the houses world.py builds (the same code, so the signs follow the houses)
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import world as W
        from scipy.spatial import cKDTree
        BA = W.buildings(W.road_samples()[0])
        B = [b for b in BA if b['tags']['building'] in ('house', 'farmhouse', 'church', 'retail')]
        C = [(sum(q[0] for q in b['ring']) / len(b['ring']), sum(q[1] for q in b['ring']) / len(b['ring'])) for b in B]
    except Exception as err:   # (no scipy, no PIL: the build's python has both; a placement-only run has no village signs)
        print('country.py: village signs skipped:', err); C = []; BA = []
    if C:
        par = list(range(len(C)))
        def root(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for i, j in cKDTree(C).query_pairs(45): par[root(i)] = root(j)
        groups = {}
        for i in range(len(C)): groups.setdefault(root(i), []).append(C[i])
        NAMES = [('SAINT-AUBIN', 4036, 4868), ('VIGNES-HAUTES', 5648, -3090), ('VALBRUME', 4475, 6592), ('LES GRANGES', 6686, 8057),
                 ('POMMERAYE', 8052, 3693), ('PORT-BRAISE', -960, -1480)]
        for g in groups.values():
            if len(g) < 5: continue
            gx, gy = sum(q[0] for q in g) / len(g), sum(q[1] for q in g) / len(g)
            nm = min(NAMES, key=lambda n: math.hypot(n[1] - gx, n[2] - gy))
            if math.hypot(nm[1] - gx, nm[2] - gy) > 900: continue
            T = cKDTree(g)
            for r_ in LY.ROADS:
                if r_[1] in ('path', 'track', 'footway', 'service'): continue
                P = LY.sample_road(r_)[3]
                d, _ = T.query([(q[0], q[1]) for q in P])
                near = [i for i, v in enumerate(d) if v < 40]
                if len(near) < 6: continue
                runs, a = [], near[0]
                for u, v in zip(near, near[1:] + [None]):
                    if v is None or v - u > 10: runs.append((a, u)); a = v
                for a, b in runs:
                    if b - a < 6: continue
                    for end, step in ((a, -1), (b, 1)):
                        i = end + step * 5
                        if i < 2 or i > len(P) - 3: continue   # (the road starts in the village: no sign)
                        j = max(0, min(len(P) - 1, i + step * 6))
                        dx, dy = P[i][0] - P[i - step][0], P[i][1] - P[i - step][1]; l = math.hypot(dx, dy) or 1
                        # (riders coming in travel against `step`: the sign on their right, facing them)
                        tx, ty = -step * dx / l, -step * dy / l
                        rx, ry = ty, -tx
                        signs.append({'kind': 'village', 'p': ll(P[i][0] + rx * 6.5, P[i][1] + ry * 6.5), 'side': ll(P[i][0] - rx * 6.5, P[i][1] - ry * 6.5),
                                      'c': ll(P[i][0], P[i][1]), 'f': ll(P[j][0], P[j][1]), 'lines': [nm[0]]})
        # the lone cottages' and farms' letterboxes at the road; the war memorials on Vignes-Hautes' and Pommeraye's squares
        RS = [(q[0], q[1]) for r_ in LY.ROADS if r_[1] not in ('path', 'track', 'footway') for q in LY.sample_road(r_)[3]]
        RT = cKDTree(RS)
        for g in groups.values():
            if len(g) >= 5: continue
            for (x, y) in g:
                d, i = RT.query((x, y))
                if d > 60: continue
                rx, ry = RS[i]; ux, uy = (x - rx) / (d or 1), (y - ry) / (d or 1)
                items.append({'a': 'lv_cletterbox', 'p': [ll(rx + ux * 5.5, ry + uy * 5.5), ll(rx + ux * 7.5, ry + uy * 7.5)], 'f': ll(rx, ry), 'reach': 'prop', 's': 1, 'r': 1, 'yaw': None})
        # ([11 Dec, phase 1] a square's piece on the road's edge in front of the houses, never in one: the village's houses
        #  are world.py's, known here — the game only meets them as its sectors stream in, after the pieces are placed)
        BR = [b['ring'] for b in BA]; BC = cKDTree([(sum(q[0] for q in r_) / len(r_), sum(q[1] for q in r_) / len(r_)) for r_ in BR]) if BR else None
        def seg_d(px, py, a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy or 1)))
            return math.hypot(a[0] + dx * t - px, a[1] + dy * t - py)
        def house_clear(px, py, r):
            if BC is None: return True
            for k in BC.query_ball_point((px, py), r + 40):
                ring = BR[k]; inside = False
                for m in range(len(ring)):
                    a, b = ring[m], ring[m - 1]
                    if (a[1] > py) != (b[1] > py) and px < (b[0] - a[0]) * (py - a[1]) / (b[1] - a[1]) + a[0]: inside = not inside
                    if seg_d(px, py, a, b) < r: return False
                if inside: return False
            return True
        def front_spot(x, y, w, prefer=1, skip=None):   # (w: half its length along the road, half its depth)
            d, i = RT.query((x, y)); rx, ry = RS[i]
            j = i + 1 if i + 1 < len(RS) and math.hypot(RS[i + 1][0] - rx, RS[i + 1][1] - ry) < 12 else i - 1
            tx, ty = RS[j][0] - rx, RS[j][1] - ry; l = math.hypot(tx, ty) or 1; tx, ty = tx / l, ty / l
            nx, ny = -ty, tx
            for along in (0, 8, -8, 16, -16, 24, -24, 34, -34, 46, -46, 60, -60, 75, -75, 90, -90, 110, -110):
                for side in (prefer, -prefer):
                    for off in (4.5 + w[1], 5.5 + w[1], 6.5 + w[1], 8 + w[1], 10 + w[1]):
                        px, py = rx + tx * along + nx * off * side, ry + ty * along + ny * off * side
                        # (the piece is wide along the road and shallow across it: its ends and its middle clear of the houses)
                        if RT.query((px, py))[0] < 4.5 + w[1] or not all(house_clear(px + tx * a_ * w[0] + nx * side * b_ * w[1], py + ty * a_ * w[0] + ny * side * b_ * w[1], .8) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)): continue
                        if skip and math.hypot(px - skip[0], py - skip[1]) < skip[2]: continue
                        fx, fy = RS[RT.query((px, py))[1]]
                        return (px, py), (fx, fy)
            return None, None
        for (x, y) in [(5648, -3090), (8052, 3693)]:
            pm, fm = front_spot(x, y, (1.8, 1.5))
            if not pm: print(f'country.py: no front spot for the memorial near {x},{y}')
            if pm: items.append({'a': 'lv_cmemorial', 'p': [ll(*pm)], 'f': ll(*fm), 'reach': 'prop', 's': 1, 'r': 2.5, 'yaw': None, 'front': True})
            # ([11 Dec]) the square round it: a café's terrace across the road, plane trees
            pc, fc = front_spot(x, y, (3.2, 1.4), -1, (pm[0], pm[1], 12) if pm else None)
            if not pc: print(f'country.py: no front spot for the café near {x},{y}')
            if pc: items.append({'a': 'lv_lcafe', 'p': [ll(*pc)], 'f': ll(*fc), 'reach': 'prop', 's': 1, 'r': 3, 'yaw': None, 'front': True})
            d, i = RT.query((x, y)); rx, ry = RS[i]; ux, uy = (x - rx) / (d or 1), (y - ry) / (d or 1); tx_, ty_ = -uy, ux
            for k, (a_, b_) in enumerate([(13, -12), (13, 12), (-13, -26), (-13, 28)]):
                items.append({'a': 'lv_lplanetree', 'p': [ll(rx + ux * a_ + tx_ * b_, ry + uy * a_ + ty_ * b_)], 'f': None, 'reach': 'bldg', 's': .9 + .25 * _h(k * 3.3 + x), 'r': 2, 'yaw': round(_h(k * 7.7 + y) * 6.28, 3)})

    # ---- ([11 Dec] user: "ground-level detail on the climbs") snow poles above ~900 m, a stone parapet with its striped
    # ends on the outside of each numbered bend, a spring's trough half-way up each climb (life.py's pieces)
    for nm in CLIMBS:
        try: _, _, _, P, _, s2 = road(nm)
        except IndexError: continue
        for i in range(0, len(P) - 1, 9):   # (every ~45 m, the sides alternating)
            if P[i][2] < 900: continue
            a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
            sd = 1 if (i // 9) % 2 else -1
            items.append({'a': 'lv_lsnowpole', 'p': [ll(P[i][0] + dy / l * 5.2 * sd, P[i][1] - dx / l * 5.2 * sd)], 'f': ll(P[i][0], P[i][1]), 'reach': 'prop', 's': 1, 'r': .3, 'yaw': 0.0, 'edge': .6})
        im = len(P) // 2
        a, b = P[im - 1], P[im + 1]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        items.append({'a': 'lv_ltrough', 'p': [ll(P[im][0] + dy / l * 7.5, P[im][1] - dx / l * 7.5), ll(P[im][0] - dy / l * 7.5, P[im][1] + dx / l * 7.5)], 'f': ll(P[im][0], P[im][1]), 'reach': 'prop', 's': 1, 'r': 1.6, 'yaw': None})
    for nm, bends in BENDS.items():
        _, _, _, P, _, _ = road(nm)
        for i, t in bends:
            out = -1 if t > 0 else 1   # (the outside of the turn: away from its centre)
            for k in range(-3, 4):
                j = max(1, min(len(P) - 2, i + k))
                a, b = P[j - 1], P[j + 1]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
                nx, ny = dy / l * out, -dx / l * out
                items.append({'a': 'lv_lparapet_end' if abs(k) == 3 else 'lv_lparapet', 'p': [ll(P[j][0] + nx * 4.6, P[j][1] + ny * 4.6)], 'f': ll(P[j][0], P[j][1]),
                              'reach': 'prop', 's': 1 if abs(k) == 3 else 1.25, 'r': .5, 'yaw': round(math.atan2(dy / l, dx / l), 4), 'edge': .35})   # (yaw: the kit's +X along the road — the scene's z is −y)

    # ---- ([11 Dec] open items: "direction signs at junctions") a white French signpost at each road junction out in the
    # country: on the approach of its first road, the places the other arms lead toward (the nearest town or village
    # roughly that way, ×1.25 the straight distance, rounded to the km), each with its arrow
    import math as _m
    LAT0 = LY.ORIGIN[0]; KXd = 111320.0 * _m.cos(_m.radians(LAT0))
    PLACES = [('KERBRUME', 1197, 2704), ('PORT LANTERN', 500, 2000), ('POMMERAYE', 8300, 3780), ('VIGNES-HAUTES', 5520, -3121),
              ('VALBRUME', 4500, 6550), ('LES GRANGES', 6800, 8050), ('SAINT-AUBIN', 4036, 4868), ('PORT-BRAISE', -929, -1503),
              ('PHARE DES BRUMES', -780, 0), ('LAC DES BRUMES', 11550, 3329), ('PIC DES BRUMES', 11188, 8172)]   # (from the map labels)
    lines = []
    for r_ in LY.ROADS:
        if r_[1] in ('path', 'track', 'footway', 'service', 'cycleway'): continue
        P = [(q[0], q[1]) for q in LY.sample_road(r_)[3]]
        if len(P) > 4: lines.append((r_[0], P))
    from scipy.spatial import cKDTree as _T
    ends = [(i, end) for i, (_, P) in enumerate(lines) for end in (0, -1)]
    allp = [(i, j) for i, (_, P) in enumerate(lines) for j in range(len(P))]
    T = _T([lines[i][1][j] for i, j in allp])
    done = []
    for i, end in ends:
        nm, P = lines[i]; q = P[end]
        if any(_m.hypot(q[0] - d[0], q[1] - d[1]) < 120 for d in done): continue
        # the arms here: this road's, and each other road passing within 10 m (both ways along a through road)
        arms = {}
        for k in T.query_ball_point(q, 10):
            a, j = allp[k]
            if a == i or a in arms: continue
            arms[a] = j
        if not arms: continue
        def heading(a, j, sgn):
            P2 = lines[a][1]; k2 = max(0, min(len(P2) - 1, j + sgn * 8))
            return _m.atan2(P2[k2][1] - P2[j][1], P2[k2][0] - P2[j][0])
        out = [heading(i, 0 if end == 0 else len(P) - 1, 1 if end == 0 else -1)]   # (arriving from this road: its arm leaves this way)
        for a, j in arms.items():
            for sgn in (1, -1):
                if 0 <= j + sgn * 8 < len(lines[a][1]): out.append(heading(a, j, sgn))
        approach = out[0] + _m.pi   # (the rider arrives along this road, heading away from its arm)
        rows = []
        for h in out[1:]:
            best = None
            for pn, px, py in PLACES:
                dx, dy = px - q[0], py - q[1]; dist = _m.hypot(dx, dy)
                if dist < 600 or dist > 16000: continue
                da = abs((_m.atan2(dy, dx) - h + _m.pi) % (2 * _m.pi) - _m.pi)
                if da < .9 and (not best or dist < best[1]): best = (pn, dist)
            if not best: continue
            turn = (h - approach + _m.pi) % (2 * _m.pi) - _m.pi
            arrow = '↑' if abs(turn) < .5 else ('←' if turn > 0 else '→')
            row = (arrow, best[0], max(1, round(best[1] * 1.25 / 1000)))
            if all(r[1] != row[1] for r in rows): rows.append(row)
        if len(rows) < 2: continue
        done.append(q)
        a = out[0]; back = (q[0] + _m.cos(a) * 30, q[1] + _m.sin(a) * 30)
        nx, ny = -_m.sin(a), _m.cos(a)
        side = (q[0] + _m.cos(a) * 12 - nx * 6.5, q[1] + _m.sin(a) * 12 - ny * 6.5)
        alt = (q[0] + _m.cos(a) * 12 + nx * 6.5, q[1] + _m.sin(a) * 12 + ny * 6.5)
        signs.append({'kind': 'direction', 'p': ll(*side), 'side': ll(*alt), 'c': ll(q[0] + _m.cos(a) * 12, q[1] + _m.sin(a) * 12), 'f': ll(*back),
                      'lines': [f'{r[0]} {r[1]} {r[2]}' for r in rows[:3]]})
    return [{'label': 'Long Valley countryside', 'model': 'lv_country', 'items': items, 'signs': signs, 'paint': paint}]
