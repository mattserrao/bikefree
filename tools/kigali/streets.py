"""What stands in Kigali's streets and who walks there: tall lamps, clean hedges and beds, garden walls, moto-taxis, buses, stalls, the market square, and what fills the gap between two houses."""
import math
import numpy as np
from . import VIEWS, viewed, GARDENS, MARKET, VILLAS, VALLEY, GOLF, TOP, KABC, KN5, LEAVE, FOOT, COB, HEAD, BACK, PART
from .city import DOME
from .road import CROSS, at, edge, kerb, shared, shut, walk


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']; items = T['items']; name = {1: 'right', -1: 'left'}
    streets = S['avenue']['streets']; mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in streets) or any(abs(c - s) < pad + 1.5 for c in CROSS)
    crowds = [(q['fromM'] - 3, q['toM'] + 3) for q in S['raceDay']['crowd']]; crowded = lambda s: any(a < s < b for a, b in crowds)
    off = lambda s, sd: sd < 0 and shared(s) or shut(s, sd)      # (no pavement there: the other pass)
    used = {1: [], -1: []}; free = lambda s, sd, r: not off(s, sd) and not mouth(s, sd, r + 1) and not any(abs(a - s) < r + b for a, b in used[sd])
    def it(a, s, sd, lat, r=.6, hold=True, **o):
        if hold: used[sd].append((s, r))
        items.append({'asset': a, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    def near(a, s, sd, lat, r, **o):      # there, or a few metres on
        d = next((d for d in (0, 3, -3, 6, -6, 9, 12) if free(s + d, sd, r)), None)
        if d is not None: it(a, s + d, sd, lat, r, **o)
        return d is not None
    api.update(it=it, near=near, free=free, crowded=crowded, mouth=mouth)
    # ---- lamps
    def lamps(a, b, kind, step, sides, off_=.6, ban=0):
        s, k = a + step * .4, 0
        while s < b:
            sd = sides[k % len(sides)]
            if near(kind, s, sd, kerb(s, sd) + off_, .4) and ban and k % ban == 0: items.append({'asset': 'kg_banner', 'atM': items[-1]['atM'], 'side': name[sd], 'lat': items[-1]['lat'], 'r': .1, 'foot': False})
            s += step; k += 1
    lamps(6, GARDENS, 'kg_lamp', 27, (1, -1), ban=2); lamps(GARDENS, VILLAS, 'kg_lamp', 31, (1, -1), ban=3); lamps(VILLAS, VALLEY, 'kg_lamp', 34, (1, -1)); lamps(VALLEY, GOLF, 'kg_lamp', 42, (1,)); lamps(6270, GOLF, 'kg_lampk', 40, (-1,)); lamps(GOLF, 7440, 'kg_lamp', 34, (1, -1)); lamps(7490, TOP, 'kg_lamp', 34, (1, -1)); lamps(TOP, KN5, 'kg_lamp', 29, (1, -1), ban=2)
    lamps(KN5, LEAVE, 'kg_lamp', 30, (1,), ban=2); lamps(LEAVE, COB, 'kg_lamp', 38, (1, -1)); lamps(COB, HEAD, 'kg_lampk', 19, (1, -1), 1.45); lamps(HEAD, BACK, 'kg_lamp', 26, (1, -1)); lamps(BACK, PART, 'kg_lamp', 30, (1,), ban=2); lamps(PART, END - 6, 'kg_lamp', 27, (1, -1), ban=2)
    # KN 5's strip between its two ways, from the way out
    from . import way
    W = way(); strip = api['strip'] = lambda s, o: {'asset': 'kg_strip', 'atM': round(s, 1), 'side': 'left', 'lat': round(o[0] / 2, 2), 'r': .1, 'foot': False, 'rot': 0, 'keep': True, 'xz': [round(float(v), 2) for v in M.off(s, -o[0] / 2)], 'y': round(max(float(W.ele(s)), float(W.ele(o[1]))) + .32, 2), 'yaw': round(90 - math.degrees(math.atan2(M.dir(s)[1], M.dir(s)[0])) + 90, 1)}      # (it lies on the higher of the two ways)
    for s in range(KN5 + 34, LEAVE - 34, 6):
        o = M.other(s, 16)
        if o and 9.2 < o[0] < 12.6: items.append(strip(s, o))
    for s in range(KN5 + 52, LEAVE - 40, 30):
        o = M.other(s, 16)
        if o and 9.2 < o[0] < 12.6: S['treeRows'].append({'fromM': s, 'toM': s + .5, 'lateralM': round(o[0] / 2, 2), 'everyM': 5, 'species': ['palma0'], 'sides': 'left', 'scale': .62, 'gap': 0})
    # ---- what drives and waits
    for s, sd in ((520, 1), (1180, -1), (2120, 1), (3340, 1), (3940, -1), (7830, 1), (8720, 1), (9560, 1), (10300, 1), (11420, 1)): near('kg_stasi', s, sd, kerb(s, sd) + walk(s, sd) - .9 if walk(s, sd) > 3 else kerb(s, sd) + 1.7, 2.8)
    for s, sd in ((230, 1), (700, 1), (1010, -1), (1640, 1), (2160, -1), (2420, 1), (2990, 1), (3700, -1), (4290, 1), (7590, 1), (7990, 1), (8290, 1), (8470, 1), (9240, 1), (9900, 1), (10360, 1), (10760, 1), (11240, 1), (12230, 1), (14020, 1), (14240, 1), (14620, 1)): near('kg_motos', s, sd, kerb(s, sd) + 1.3, 2.2)
    def ev(a, b, things, sd, off_, step, r=1.1, turn=12, back=False):      # one after another, clear of side streets, crossings, crowds and each other
        s, k = a + step * .4, R.randrange(len(things))
        while s < b:
            if free(s, sd, r) and not crowded(s): it(things[k % len(things)], s, sd, (edge(s, sd) if back else kerb(s, sd)) + off_, r * .9, rot=round(turn * (R.random() - .5), 1)); k += 1; s += step * (.85 + .3 * R.random())
            else: s += 1.5
    # ---- pavements: the avenues' beds and hedges, the shops' tables and stalls
    for sd in (1, -1):
        ev(186, GARDENS - 6, ['kg_bed', 'kg_cones', 'kg_bench', 'kg_table0', 'kg_bin'], sd, 2.9, 17)
        ev(GARDENS + 8, MARKET[0] - 8, ['kg_bench', 'kg_cones', 'kg_bin', 'kg_cones'], sd, 2.5, 34)
        ev(TOP + 8, KABC - 6, ['kg_table0', 'kg_bed', 'kg_salon', 'kg_table1', 'kg_ikawa', 'kg_bin', 'kg_soko0', 'kg_bench', 'kg_amata', 'kg_soko2'], sd, 2.4, 26, 2.0)
        ev(KABC + 4, KN5 - 6, ['kg_table1', 'kg_bed', 'kg_bin'], sd, 2.4, 16)
    ev(MARKET[0] - 60, VILLAS, ['kg_table0', 'kg_tailleur', 'kg_soko1', 'kg_bin', 'kg_ikawa'], 1, 2.6, 14, 1.9)
    for a, b in ((KN5 + 10, LEAVE - 8), (BACK + 10, PART - 8)): ev(a, b, ['kg_table0', 'kg_bin', 'kg_bed', 'kg_table1', 'kg_bench'], 1, 2.5, 19)
    ev(HEAD + 6, BACK - 6, ['kg_brochette', 'kg_table1', 'kg_ikawa'], 1, 2.0, 24, 1.8)
    ev(FOOT + 12, COB - 14, ['kg_soko1', 'kg_table0', 'kg_brochette', 'kg_soko0', 'kg_bin'], -1, 2.0, 15, 1.9)
    # ---- the little square at the bottom of KN 5: a great fig with a bench round it, stalls, motos, flower beds on what was bare paving
    for s, l, q, r in ((FOOT + 24, 13, 'kg_soko0', 0), (FOOT + 34, 14.5, 'kg_brochette', 12), (FOOT + 46, 12.6, 'kg_table0', 0), (FOOT + 58, 14, 'kg_soko2', -8), (FOOT + 72, 13, 'kg_ikawa', 5), (FOOT + 88, 13.2, 'kg_table1', 0), (FOOT + 104, 13.5, 'kg_soko1', 6), (FOOT + 120, 12.6, 'kg_motos', 0), (FOOT + 136, 14, 'kg_tailleur', -6), (FOOT + 152, 13, 'kg_salon', 0),
                       (FOOT + 20, 21, 'kg_bed', 20), (FOOT + 40, 23, 'kg_bed', -10), (FOOT + 66, 21, 'kg_bed', 5), (FOOT + 94, 22, 'kg_bed', -20), (FOOT + 128, 21.5, 'kg_bed', 10), (FOOT + 30, 28, 'kg_cones', 0), (FOOT + 80, 27, 'kg_cones', 30), (FOOT + 112, 28, 'kg_table0', 60), (FOOT + 54, 29, 'kg_table1', 100)): items.append({'asset': q, 'atM': s, 'side': 'right', 'lat': l, 'r': .5, 'rot': r})
    for s, l, sp, k in ((FOOT + 50, 19, 'guamo0', .9), (FOOT + 110, 19.5, 'guamo0', .85), (FOOT + 20, 31, 'gualanday0', .8), (FOOT + 78, 33, 'gualanday0', .85), (FOOT + 135, 30, 'gualanday0', .8)): S['treeRows'].append({'fromM': s, 'toM': s + .5, 'lateralM': l, 'everyM': 5, 'species': [sp], 'sides': 'right', 'gap': 0, 'scale': k})
    for s in range(FOOT + 26, COB - 20, 24): items.append({'asset': 'kg_bulbs', 'atM': s, 'side': 'right', 'lat': 16.8, 'r': .1, 'foot': False, 'face': 'along', 'rot': 90})
    # ---- garden walls behind the pavement, a kind for each stretch, gates in them; nothing where a house or a side street is
    FE = T['fences']
    def wall(a, b, sd, asset, step=4.0, back=.45):      # (none where one looks out: a low one there)
        for u, v, q, *_ in VIEWS:
            if q == sd and u < b and v > a:
                if u - a > 6: wall(a, u, sd, asset, step, back)
                if b - v > 6: wall(v, b, sd, asset, step, back)
                return
        FE.append({'fromM': a, 'toM': b, 'side': name[sd], 'asset': asset, 'stepM': step, 'back': back, 'tight': 1, 'clearM': 2.0})
    for a, b, sd, *_ in VIEWS:
        FE.append({'fromM': a, 'toM': b, 'side': name[sd], 'asset': 'kg_parapet', 'stepM': 4.0, 'back': .25, 'clearM': .6})
        if a < COB: [items.append({'asset': 'kg_bench', 'atM': s, 'side': name[sd], 'lat': round(edge(s, sd) - .5, 2), 'r': .5, 'rot': 180}) for s in range(a + 14, b - 8, 24)]
    for sd in (1, -1):
        kinds = ('kg_hedge', 'kg_wall1', 'kg_wall0', 'kg_hedge', 'kg_wall3', 'kg_wall2'); s, k = GARDENS + 4, sd > 0
        while s < MARKET[0] - 6: e = min(s + 52, MARKET[0] - 6); wall(s, e, sd, kinds[k % 6]); s = e; k += 1
        kinds = ('kg_wall2', 'kg_hedge', 'kg_wall1', 'kg_parapet', 'kg_wall3', 'kg_hedge', 'kg_wall0', 'kg_wall2'); s, k = VILLAS + 4, 3 * (sd > 0)
        while s < VALLEY - 6: e = min(s + 44, VALLEY - 6); wall(s, e, sd, kinds[k % 8]); s = e; k += 1
        s, k = GOLF + 40, sd > 0
        while s < TOP - 6: e = min(s + 44, TOP - 6); wall(s, e, sd, ('kg_wall2', 'kg_hedge', 'kg_wall0', 'kg_wall3')[k % 4]); s = e; k += 1
        wall(TOP + 4, KN5 - 4, sd, 'kg_hedge', back=1.3)
    wall(LEAVE + 10, FOOT - 6, -1, 'kg_wall2')
    # ---- the market square, left of km 2.2: rows of stalls under strings of bulbs, a crowd among them
    a, b = MARKET; k = 0
    for j, l in enumerate((13.5, 21.5, 31.0, 39.0, 48.5, 56.5)):
        for s in np.arange(a + 14, b - 10, 6.4):
            k += 1
            if (j + int(s)) % 11 == 0: continue
            items.append({'asset': ('kg_soko0', 'kg_soko1', 'kg_soko2', 'kg_soko1', 'kg_soko3', 'kg_soko0', 'kg_tailleur')[(k * 3 + j) % 7], 'atM': round(float(s) + (j % 2) * 1.5, 1), 'side': 'left', 'lat': l, 'r': .5, 'rot': (180 if j % 2 == 0 else 0) + round(R.uniform(-5, 5), 1)})
    for l in (17.5, 26.3, 35, 43.8, 52.5): [items.append({'asset': 'kg_bulbs', 'atM': round(float(s), 1), 'side': 'left', 'lat': l, 'r': .1, 'foot': False, 'face': 'along', 'rot': 90}) for s in np.arange(a + 14, b - 8, 12.2)]
    for q, s, l in (('kg_ngoma', a + 8, 12.4), ('kg_brochette', b - 5, 13.0), ('kg_ikawa', b - 4, 21), ('kg_salon', a + 5, 24), ('kg_amata', a + 4, 33), ('kg_brochette', b - 4, 34)): items.append({'asset': q, 'atM': s, 'side': 'left', 'lat': l, 'r': .5, 'keep': True})
    for s, l, r in ((a - 9, 12, 8), (a - 9, 18.4, -5), (b + 8, 13, 172), (b + 9, 20, 186)): items.append({'asset': 'kg_matatu', 'atM': s, 'side': 'left', 'lat': l, 'r': .5, 'keep': True, 'rot': r})      # (minibuses waiting by the market)
    # ---- every gap in the rows of houses: planted and furnished. Found by measuring
    from city_lap import city
    C = city('kigali'); H = C.houses(M); HX = np.array([[q[0], q[1], q[3]] for q in H]); real = np.array([[*w, q['hw']] for q in streets for w in q['way']]); DX, DZ = M.xy(*DOME)
    fill = [(q['fromM'], q['fromM'] + q['widths'][0], 1 if q['side'] == 'right' else -1) for q in S['cityBlocks']['infill']]
    def clear(p, r):
        if len(real) and (np.hypot(real[:, 0] - p[0], real[:, 1] - p[1]) < real[:, 2] + r + 1.2).any(): return False
        if abs(M.find(*(float(v) for v in p))[1]) < 8.2 or np.hypot(p[0] - DX, p[1] - DZ) < 104: return False
        for i in np.nonzero((np.abs(HX[:, 0] - p[0]) < HX[:, 2] + r) & (np.abs(HX[:, 1] - p[1]) < HX[:, 2] + r))[0]:
            if any(C.inside(p[0] + a * r, p[1] + b * r, H[i][2]) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))): return False
        return True
    api['clear'] = clear; n_, taken = 0, []; view = lambda s: 8640 < s < 10070 or 14230 < s < 15000      # (where the dome is looked at: low things only)
    for a, b, tree, low in ((GARDENS + 6, MARKET[0] - 6, ('gualanday0', 'guamo0', 'palma0'), ('kg_bed', 'kg_cones')), (VILLAS + 6, VALLEY - 6, ('guamo0', 'gualanday0', 'platano0', 'mango0'), ('kg_bed',)), (GOLF, TOP - 4, ('eucalipto0', 'platano0', 'guamo0'), ('kg_cones',)), (TOP + 6, KN5 - 6, ('gualanday0', 'palma0', 'guamo0'), ('kg_bed', 'kg_cones', 'kg_table0')), (KN5 + 6, LEAVE - 6, ('palma0', 'gualanday0'), ('kg_bed', 'kg_table1')),
                            (LEAVE + 6, FOOT - 4, ('platano0', 'platano1', 'guamo0', 'eucalipto0', 'platano0'), ('kg_cones', 'kg_bed', 'kg_porch', 'kg_hedge', 'kg_bed')), (HEAD + 4, PART - 4, ('palma0', 'gualanday0'), ('kg_bed', 'kg_table0')), (PART + 60, 14990, ('palma0',), ('kg_bed', 'kg_cones'))):
        for sd in (1, -1):
            s = a + 4
            while s < b:
                s += 6.5
                if off(s, sd) or viewed(s, sd, 5) or any(u - 1 < s < v + 1 and q == sd for u, v, q in fill): continue
                e = edge(s, sd) + (2.2 if tree[0] != 'palma0' else 0)
                for j, l in enumerate((e + 2.8, e + 8.5, e + 15.5, e + 24)):
                    p = M.off(s, sd * l)
                    if not clear(p, 1.7) or any(abs(p[0] - x) + abs(p[1] - z) < (6.4 if j < 2 else 9) for x, z in taken): continue
                    taken.append((p[0], p[1])); k = n_; n_ += 1
                    if view(s):
                        if k % 5 not in (1, 3): items.append({'asset': ('kg_bed', 'kg_cones', 'kg_bench', 'kg_bed', 'kg_table0', 'kg_hedge', 'kg_bed', 'kg_table1', 'kg_cones', 'kg_ikawa', 'kg_bed', 'kg_hedge')[(k * 5 + j) % 12], 'atM': round(s, 1), 'side': name[sd], 'lat': round(l, 2), 'r': .5, 'rot': round(R.uniform(-40, 40), 1)})
                    elif j == 0 and k % 3 == 0: items.append({'asset': low[k % len(low)], 'atM': round(s, 1), 'side': name[sd], 'lat': round(l, 2), 'r': .5, 'rot': round(R.uniform(-14, 14), 1)})
                    elif k % 2 == 0: S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 1), 'everyM': 5, 'species': [tree[(k // 2) % len(tree)]], 'sides': name[sd], 'gap': 0, 'scale': round(R.uniform(.55, .85), 2)})
    print('kigali: gaps planted', n_)
    # ---- street trees: jacarandas on the clean avenues, broad shade in Nyarutarama, palms on Kacyiru
    def row(a, b, sd, off_, e, sp, k=.8, edge_=False):
        s, i = a + 5, 0
        while s < b:
            if not mouth(s, sd, 3.5) and not off(s, sd) and not viewed(s, sd, 4): S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round((edge(s, sd) if edge_ else kerb(s, sd)) + off_, 2), 'everyM': 5, 'species': [sp[i % len(sp)]], 'sides': name[sd], 'gap': 0, 'scale': round(k * R.uniform(.88, 1.1), 2)})
            s += e * R.uniform(.9, 1.12); i += 1
    for sd in (1, -1):
        row(190, GARDENS, sd, 5.8, 21, ('palma0', 'palma1'), .8); row(GARDENS + 4, MARKET[0] - 8, sd, 4.9, 19, ('gualanday0', 'gualanday0', 'roble0'), .95); row(VILLAS + 6, 3390, sd, 4.6, 27, ('guamo0', 'guamo1', 'mango0'), .85); row(3480, VALLEY - 6, sd, 4.6, 24, ('palma0', 'mango0', 'palma1'), .75)
        row(TOP + 6, 8600, sd, 5.2, 24, ('gualanday0', 'roble0'), .8); row(10080, KN5 - 4, sd, 5.0, 20, ('gualanday0',), .8)
    # ---- people
    look = {'hairs': [0, 0, 0, 1], 'skin': ['#4a2f20', '#5d3b28', '#6f4a33', '#3e271b', '#7a5238'], 'jackets': .1, 'sleeves': .3, 'shorts': .16, 'skirts': .36, 'caps': .12, 'packs': .12, 'hoodies': .04, 'shirts': ['#f7f3e8', '#e2433a', '#f7cf2c', '#0a8fd0', '#e8559a', '#f0802a', '#1f9a4c', '#ffffff', '#1f55b0', '#7a3a8a']}
    Zn = lambda a, b, n, w, sd, **o: {'fromM': a, 'toM': b, 'per100': n, 'walk': list(w), 'side': name[sd], **o}; Z = []
    from old_town import cut
    for a, b, n, w, sides in ((184, GARDENS, 8, (1.0, 3.6), (1, -1)), (GARDENS, MARKET[0] - 60, 5, (.9, 2.7), (1, -1)), (MARKET[0] - 60, VILLAS, 15, (.9, 2.8), (1,)), (MARKET[0] + 4, MARKET[1] - 4, 22, (1.0, 3.8), (-1,)), (MARKET[0] + 8, MARKET[1] - 8, 60, (11, 52), (-1,)), (VILLAS, VALLEY, 4, (.7, 2.0), (1, -1)), (VALLEY, GOLF, 3, (.5, 1.5), (1, -1)), (TOP, 8460, 11, (.9, 2.9), (1, -1)), (8460, 9300, 7, (.9, 2.9), (1, -1)), (9300, KN5, 11, (.9, 2.9), (1, -1)),
                              (KN5, LEAVE, 9, (.9, 2.9), (1,)), (LEAVE, FOOT, 4, (.7, 2.4), (1, -1)), (FOOT, COB - 10, 12, (.7, 2.5), (-1,)), (HEAD + 4, BACK, 12, (.7, 2.2), (1,)), (BACK, PART, 9, (.9, 2.9), (1,)), (PART, 14980, 8, (.9, 3.0), (1, -1)), (15040, 15300, 34, (11, 62), (1,)), (15300, 15440, 26, (11, 44), (1,)), (FOOT + 10, COB - 14, 26, (9, 27), (1,))):
        for sd in sides: Z += [Zn(round(u, 1), round(v, 1), n, w, sd) for u, v in cut(a, b, sorted((q['s'] - q['hw'] - 1.5, q['s'] + q['hw'] + 1.5) for q in streets if q['side'] == sd)) if v - u > 9 and (w[0] > 8 or not crowded((u + v) / 2))]
    S['streetPeople'] = {'seed': 65, 'smooth': 1, 'look': look, 'zones': Z}; api['look'] = look
    S['company'] = 5; S['life'] = {'kit': 'wildlife', 'name': 'Kigali', 'birds': {'low': 'gallinazo', 'high': 'gallinazo'}, 'ravens': 0, 'eagles': 0, 'moments': []}
    for b in S['boards']: b['front'] = True
