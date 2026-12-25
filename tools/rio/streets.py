"""What stands in Rio's streets and who walks there."""
from . import FORT, SEA, BEND, GAVEA, WALL, WALL_END, HORTO
from .coast import KIOSK
from .road import edge, kerb, walk

TAXI = '#f4c51c'


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']; items = T['items']; name = {1: 'right', -1: 'left'}
    streets, X = S['avenue']['streets'], S['avenue']['crossings']; mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in streets) or any(abs(c - s) < pad + 1.5 for c in X)
    crowds = [(q['fromM'] - 3, q['toM'] + 3) for q in S['raceDay']['crowd']]; crowded = lambda s: any(a < s < b for a, b in crowds)
    used = {1: [], -1: []}; free = lambda s, sd, r: not 8676 < s < 8806 and not mouth(s, sd, r + 1) and not any(abs(a - s) < r + b for a, b in used[sd])
    def it(a, s, sd, lat, r=.6, hold=True, **o):
        if hold: used[sd].append((s, r))
        items.append({'asset': a, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    def near(a, s, sd, lat, r, **o):      # there, or a few metres on
        d = next((d for d in (0, 3, -3, 6, -6, 9, 12) if free(s + d, sd, r)), None)
        if d is not None: it(a, s + d, sd, lat, r, **o)
    api.update(it=it, near=near, free=free, crowded=crowded)
    def lamps(a, b, kind, step, sides, off=.6):
        s, k = a + step * .4, 0
        while s < b: near(kind, s, sides[k % len(sides)], kerb(s, sides[k % len(sides)]) + off, .4); s += step; k += 1
    for a, b, kind, step, sides in ((14, 1845, 'rj_farol', 34, (1,)), (1856, 2545, 'rj_farol', 20, (1, -1)), (2570, 5478, 'rj_farol', 34, (1,)), (5545, 8735, 'rj_farol', 21, (1, -1)), (8745, 10950, 'rj_farol', 27, (1, -1))): lamps(a, b, kind, step, sides)
    for s, sd in ((620, 1), (1640, 1), (3080, 1), (4350, 1), (5380, 1)): near('rj_onibus', s, sd, kerb(s, sd) - 1.3, 7, face='along', rot=0 if sd < 0 else 180); near('rj_ponto', s + 10, sd, kerb(s, sd) + 1.7, 2.4)
    CARS = [('sedan', TAXI, 2.6), ('hatch', '#c9ccce', 2), ('hatch', '#e9ebea', 2), ('suv', '#2b2e33', 1.3), ('sedan', '#8fa4b0', 1), ('hatch', '#a8322c', 1), ('suv', '#f1f2f0', 1.4)]
    for a, b, sd, gap in ((210, 1840, 1, 13), (2590, 3740, 1, 13), (4080, 5470, 1, 13), (5560, 6980, 1, 14), (7710, 8350, 1, 14), (8370, 8730, 1, 14)):
        s = a + 4
        while s < b:
            if free(s, sd, 2.7) and not crowded(s): c, paint, _ = R.choices(CARS, [q[2] for q in CARS])[0]; it(c, s, sd, kerb(s, sd) - 1.1, 2.5, face='along', rot=(0 if sd < 0 else 180) + R.uniform(-1.5, 1.5), paint=paint); s += 5.2 + gap * R.random() ** 1.3
            else: s += 2
    def ev(a, b, things, sd, off, step, r=1.1, turn=12):      # one after another, clear of side streets, crossings, crowds and each other
        s, k = a + step * .4, R.randrange(len(things))
        while s < b:
            if free(s, sd, r) and not crowded(s): it(things[k % len(things)], s, sd, kerb(s, sd) + off, r * .9, rot=round(turn * (R.random() - .5), 1)); k += 1; s += step * (.85 + .3 * R.random())
            else: s += 1.5
    shop = ['rj_mesas0', 'rj_canteiro0', 'rj_banca', 'rj_mesas1', 'rj_orelhao', 'rj_canteiro1', 'rj_guardasol', 'rj_canteiro2', 'scooter']
    for a, b, sd in ((20, 1840, 1), (2570, 5470, 1)): ev(a, b, shop, sd, 2.7, 13)
    for sd in (1, -1): ev(1862, 2540, shop, sd, 2.2, 13); ev(5550, 6980, shop, sd, 2.2, 14); ev(8370, 8730, shop, sd, 2.2, 15); ev(8750, 10940, ['rj_canteiro0', 'scooter', 'rj_canteiro2', 'bikes'], sd, 1.35, 44)
    T['fences'].append({'fromM': 7116, 'toM': 7694, 'side': 'right', 'asset': 'rj_raia', 'back': .4, 'stepM': 4})
    ev(7120, 7690, shop, -1, 2.2, 14); ev(7705, 8350, shop, 1, 2.2, 14)
    # wide corners where one chapter turns into the next: beds, tables and a news stand further back
    for a, b, sd in ((1852, 1888, 1), (1852, 1888, -1), (5484, 5538, 1), (5496, 5538, -1), (6994, 7108, -1)):
        for off, st in ((6.2, 7), (9.6, 9)): ev(a, b, ['rj_canteiro1', 'rj_mesas0', 'rj_guardasol', 'rj_canteiro0', 'rj_banca', 'rj_mesas1'], sd, off, st, r=1.4)
    # every gap in the rows of houses: a corner, a side street's apron, an empty plot. Found by measuring, then planted and furnished
    import numpy as np
    from city_lap import city
    C = city('rio'); H = C.houses(M); HX = np.array([[q[0], q[1], q[3]] for q in H]); none = S['places'].get('none', [])
    real = np.array([[*w, q['hw']] for q in streets for w in q['way']])
    fill = [(q['fromM'], q['fromM'] + q['widths'][0], 1 if q['side'] == 'right' else -1) for q in S['cityBlocks']['infill']]
    def clear(p, r):
        if len(real) and (np.hypot(real[:, 0] - p[0], real[:, 1] - p[1]) < real[:, 2] + r + 1.2).any(): return False
        for i in np.nonzero((np.abs(HX[:, 0] - p[0]) < HX[:, 2] + r) & (np.abs(HX[:, 1] - p[1]) < HX[:, 2] + r))[0]:
            if any(C.inside(p[0] + a * r, p[1] + b * r, H[i][2]) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))): return False
        return True
    def stood(u, v, q): e = edge(u, q); return all(clear(M.off(u + (v - u) * k, q * (e + l)), .6) for k in (.08, .5, .92) for l in (2, 7, 12))      # (an infill house gives way to a map house in its plot, and the plot stays open)
    fill = [f for f in fill if stood(*f)]
    n_, taken = 0, []
    for a, b in ((60, 1846), (1856, 2546), (2570, 5476), (5484, 8660), (8806, 10948)):
        for sd in (1, -1):
            if sd < 0 and (a < 1850 or a == 2570): continue
            s = a + 4
            while s < b:
                s += 5.5
                if 7116 < s < 7694 and sd > 0 or 7700 < s < 8360 and sd < 0 or any(u - 1 < s < v + 1 and q == sd for u, v, q in fill): continue
                e = edge(s, sd); open_ = [l for l in (e + 2.6, e + 7.5, e + 12.5) if clear(M.off(s, sd * l), 1.6) and abs(M.find(*(float(v) for v in M.off(s, sd * l)))[1]) > 6.5]
                for j, l in enumerate(open_):
                    p = M.off(s, sd * l)
                    if any(abs(p[0] - x) + abs(p[1] - z) < 5.2 for x, z in taken): continue
                    taken.append((p[0], p[1])); k = n_; n_ += 1
                    if k % 4 == 0 and l > e + 2: S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 1), 'everyM': 5, 'species': [('mango0', 'guayacan0', 'guamo0', 'cocotero0')[(k // 4) % 4]], 'sides': name[sd], 'scale': round(R.uniform(.55, .75), 2)})
                    else: items.append({'asset': ('rj_canteiro0', 'rj_mesas0', 'rj_canteiro1', 'rj_guardasol', 'rj_banco', 'rj_canteiro2', 'rj_mesas1', 'rj_orelhao' if l < e + 4 else 'rj_canteiro0')[k % 8], 'atM': round(s, 1), 'side': name[sd], 'lat': round(l, 2), 'r': .5, 'rot': round(R.uniform(-20, 20), 1)})
                if s > 8800 and len(open_) and n_ % 3 == 0 and clear(M.off(s, sd * (e + 1.2)), 2.4) and not mouth(s, sd, 5): items.append({'asset': f'rj_mural{(n_ // 3) % 3}', 'atM': round(s, 1), 'side': name[sd], 'lat': round(e + .8, 2), 'r': .5, 'scale': .58})
    print('rio: gaps furnished', n_)
    # street trees
    def row(a, b, sd, off, e, sp, k=.8):
        s, i = a + 5, 0
        while s < b:
            if not mouth(s, sd, 3.5): S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(kerb(s, sd) + off, 2), 'everyM': 5, 'species': [sp[i % len(sp)]], 'sides': name[sd], 'scale': round(k * R.uniform(.88, 1.1), 2)})
            s += e * R.uniform(.9, 1.12); i += 1
    row(20, 1840, 1, 1.0, 38, ('almendro0', 'cocotero0'), .72); row(2580, 5470, 1, 1.0, 36, ('almendro1', 'cocotero1'), .75)
    for s, l, sp in ((8694, 10, 'mango0'), (8702, 16, 'guamo0'), (8712, 10.5, 'guayacan0'), (8720, 17, 'mango0'), (8730, 10, 'guamo0'), (8740, 15, 'guayacan0'), (8752, 10.5, 'mango0')): S['treeRows'].append({'fromM': s, 'toM': s + .5, 'lateralM': l, 'everyM': 5, 'species': [sp], 'sides': 'left', 'scale': .66})      # (the square at the corner)
    for sd in (1, -1): row(1870, 2540, sd, .9, 30, ('mango0',), .55); row(5550, 6980, sd, .9, 24, ('mango0', 'guamo0'), .62); row(8370, 8730, sd, .9, 28, ('guamo0',), .62)
    row(7120, 7690, -1, .9, 26, ('mango0',), .62); row(7120, 7690, 1, 1.4, 34, ('guamo0', 'cocotero0', 'guamo0', 'guayacan0'), .55); row(7705, 8350, 1, .9, 46, ('almendro0',), .6)
    # ---- people
    look = {'hairs': [0, 0, 1, 1, 2], 'skin': ['#6b442e', '#8a5a3c', '#a9714a', '#c98f5e', '#dcab7c'], 'jackets': 0, 'sleeves': .06, 'shorts': .66, 'skirts': .22, 'caps': .2, 'packs': .04, 'hoodies': 0, 'shirts': ['#f7f3e8', '#e2433a', '#f7cf2c', '#24a7ae', '#e8559a', '#f0802a', '#1f9a4c', '#ffffff', '#1f55b0']}
    Zn = lambda a, b, n, w, sd, **o: {'fromM': a, 'toM': b, 'per100': n, 'walk': list(w), 'side': name[sd], **o}; Z = []
    from old_town import cut
    for a, b in ((6, FORT - 8), (SEA + 6, BEND - 12)): Z += [Zn(a, b, 17, (1.0, 6.4), -1, jog=1), Zn(a, b, 7, (7.4, 9.0), -1, jog=6), Zn(a, b, 26, (12.5, 46), -1)]
    for a, b, n, w, sides in ((6, FORT - 8, 10, (1.2, 4.0), (1,)), (SEA + 6, BEND - 12, 10, (1.2, 4.0), (1,)), (1858, 2545, 14, (.9, 3.1), (1, -1)), (5548, 6985, 11, (.9, 3.1), (1, -1)), (6995, 7690, 8, (.9, 3.1), (1, -1)), (7705, 8355, 8, (1, 4.6), (-1,)), (7705, 8355, 9, (.9, 3.1), (1,)), (8368, 8735, 10, (.9, 3.1), (1, -1)), (8748, 10950, 5, (.6, 1.8), (1, -1))):
        for sd in sides: Z += [Zn(round(u, 1), round(v, 1), n, w, sd) for u, v in cut(a, b, sorted((q['s'] - q['hw'] - 1.5, q['s'] + q['hw'] + 1.5) for q in streets if q['side'] == sd)) if v - u > 9]
    S['streetPeople'] = {'seed': 65, 'smooth': 1, 'look': look, 'zones': Z}
    S['company'] = 5; S['life'] = {'kit': 'wildlife', 'name': 'Rio de Janeiro', 'birds': {'low': 'gallinazo', 'high': 'gallinazo'}, 'ravens': 0, 'eagles': 0, 'gulls': 14, 'moments': []}
    for b in S['boards']: b['front'] = True
