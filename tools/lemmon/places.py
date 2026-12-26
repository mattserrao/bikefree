"""What stands beside the road, from Tucson's adobe houses to Summerhaven's street, and what of it is meant to be found."""
import math, random
from lemmon import plan, way as W

VIEW = 16315      # the lookout at Windy Point


def apply(S, api):
    END = W.END; rg = random.Random(1950); I = []; S['roadKit'] = {'kit': 'models/lemmon/street.json', 'lie': {'guard': 5, 'boardwalk': 6, 'railfence': 6}, 'shadow': {'none': ['boardwalk']}, 'items': I}
    add = lambda a, m, s, l, **o: I.append({'asset': a, 'atM': round(m, 1), 'side': s, 'lat': round(l, 2), **o}); both = ('left', 'right'); far = lambda a: {'foot': False, **a}
    # Tucson: adobe houses under the last streetlight, a motel sign, the white mission a little way off
    for m, s, l, a, r in ((190, 'left', 27, 'adobea', 4), (212, 'right', 26, 'adobec', -5), (262, 'left', 29, 'adobeb', -6), (300, 'right', 28, 'adobea', 6), (352, 'left', 26, 'adobec', 5), (392, 'right', 27, 'adobeb', -4), (440, 'left', 28, 'adobea', -7), (560, 'left', 29, 'adobeb', 6), (590, 'right', 28, 'adobec', 4), (655, 'left', 27, 'adobea', 3), (42, 'left', 33, 'adobeb', 0), (92, 'left', 34, 'adobea', 4), (56, 'right', 33, 'adobea', -3), (112, 'right', 34, 'adobeb', 5)): add(a, m, s, l, rot=r, foot=False)
    add('motel', 236, 'right', 14, foot=False, face='along', rot=180); add('mission', 505, 'right', 50, foot=False, rot=-14)
    # cacti by the hundred, close to the road, thinning out up to the oaks
    m = 170
    while m < 5600:
        s = rg.choice(both); l = rg.uniform(7.6, 13) if rg.random() < .6 else rg.uniform(13, 26); a = rg.choices(('pear', 'barrel', 'cholla'), (.5, .2, .3))[0]
        if W.bend(m) < 40 and abs(m - plan.CREEK) > 45 and not any(p - 30 < m < q + 30 and (s == 'left') == (sg < 0) for p, q, sg, _ in plan.CUTS) and (m > 700 or l < 14): add(a, m, s, l, rot=rg.randrange(360), scale=round(rg.uniform(.8, 1.5), 2))
        m += rg.uniform(5, 13) * (1 + max(0, m - 3600) / 900)
    # fences of rails: the ranch among the oaks, the meadows up in the woods
    def fence(a, b, s, l):
        k = a
        while k < b: add('railfence', k, s, l, face='along', rot=90); k += 6.02 * (1 + (l if s == 'left' else -l) * 0)
    fence(6780, 7180, 'right', 9); fence(7300, 7480, 'left', 9); fence(19040, 19260, 'left', 9); fence(21260, 21640, 'left', 9)
    # Windy Point: the old wall where the edge is open, the lookout
    for a, b in ((15275, 15395), (15490, 15560), (15690, 15780), (15850, 15950), (16030, 16440)):
        k = a
        while k < b: add('guard', k, 'left', 6.4, face='along', rot=90, foot=False); k += 5.0
    for d in (-52, -20, 14, 48): add('scope', VIEW + d, 'left', 8.2 + 0, face='away')
    add('sign', VIEW - 82, 'left', 9, rot=20); add('sign', plan.CREEK - 60, 'right', 10, rot=-15); add('sign', 18372, 'right', 10)
    # Summerhaven
    a, b = plan.VILLAGE; add('arch', 26000, 'right', .01, face='along', foot=False)
    x = 26062
    for n, w in (('maps', 8), ('store', 12.5), ('cafe', 9), ('cookies', 10.5), ('fudge', 7.6), ('books', 7.8), ('bikes', 8.4)): add(n, x + w / 2, 'right', 17.2, foot=False); x += w + 1.5
    k = 26056
    while k < x + 3: add('boardwalk', k, 'right', 10.8, face='along', rot=90, foot=False); k += 6.0
    add('lodge', 26160, 'left', 25, foot=False); add('firehouse', 26074, 'left', 20, foot=False); add('chapel', 26262, 'left', 25, foot=False, rot=6)
    for m, s, l, n, r in ((26168, 'right', 22, 'cabina', 0), (26196, 'right', 24, 'aframe', -5), (26226, 'right', 21, 'cabine', 4), (26258, 'right', 24, 'cabinc', -6), (26290, 'right', 21, 'cabind', 3), (26324, 'right', 25, 'cabinb', -4), (26358, 'right', 22, 'aframe', 6), (26392, 'right', 24, 'cabina', -3), (26428, 'right', 22, 'cabine', 5), (26466, 'right', 25, 'cabinc', 0), (26506, 'right', 23, 'cabind', -5),
                          (26302, 'left', 21, 'cabinb', 3), (26334, 'left', 24, 'cabine', -5), (26368, 'left', 21, 'cabinc', 5), (26402, 'left', 24, 'aframe', -4), (26438, 'left', 21, 'cabina', 4), (26474, 'left', 24, 'cabind', -3), (26512, 'left', 22, 'cabinb', 5), (26556, 'left', 27, 'cabine', 4), (26560, 'right', 28, 'cabinb', -4), (26606, 'left', 28, 'cabina', -5), (26612, 'right', 28, 'aframe', 4), (26660, 'left', 29, 'cabinc', 6), (26666, 'right', 29, 'cabine', -5),
                          (26190, 'left', 58, 'cabinb', 8), (26250, 'right', 54, 'cabina', 6), (26330, 'left', 55, 'cabind', -8), (26400, 'right', 56, 'cabinb', 9), (26470, 'left', 56, 'aframe', 7), (26530, 'right', 57, 'cabinc', -8),
                          (25780, 'left', 26, 'cabinb', 10), (25850, 'right', 25, 'cabina', -8), (25920, 'left', 24, 'aframe', 6), (19120, 'left', 26, 'cabinc', 0), (21440, 'left', 30, 'cabina', 4), (7080, 'right', 34, 'adobec', 0)): add(n, m, s, l, rot=r, foot=False)
    k = 26032
    while k < 26540: add('lamp', k, both[int(k / 34) % 2], 8.0 if int(k / 34) % 2 == 0 else 9.0); k += 17
    for m, s, l, n, r in ((26210, 'right', 14, 'woodpile', 90), (26276, 'right', 13, 'picnic', 10), (26350, 'left', 13, 'woodpile', 80), (26420, 'left', 13, 'picnic', -12), (26490, 'right', 14, 'woodpile', 95), (26186, 'left', 13, 'picnic', 0), (19150, 'left', 15, 'woodpile', 90), (21470, 'left', 18, 'picnic', 8), (17700, 'right', 11, 'picnic', 12), (18420, 'right', 12, 'picnic', -8), (24010, 'left', 11, 'chairs', 180), (23930, 'left', 12, 'chairs', 180), (23960, 'left', 13, 'picnic', 5)): add(n, m, s, l, rot=r)
    fence(26560, 26760, 'left', 12.5); fence(26560, 26760, 'right', 12.5); fence(25700, 25940, 'left', 9)
    # the fire lookout over the pines
    # groves close to the road, meadow or rock between them
    row = lambda a, b, l, e, sp, sd, gap=.3: {'fromM': round(a), 'toM': round(b), 'lateralM': l, 'everyM': e, 'species': sp, 'gap': gap, 'sides': sd}; gv = random.Random(77); T = S['treeRows']
    G = [(740, 3600, ['saguaro0', 'saguaro1', 'saguaro0'], (9.5, 14, 19), 12, 60), (3600, 4560, ['saguaro0', 'paloverde0'], (9.5, 14.5), 13, 70), (5720, 9000, ['roverella0', 'leccio0', 'roverella1'], (10.5, 16, 23), 14, 75), (9060, 12500, ['cipresso0', 'cipresso1', 'leccio0'], (10.5, 15, 21), 11, 80), (12850, 14450, ['olivo0', 'cipresso0'], (11, 17), 15, 110), (17450, 20000, ['scots0', 'arolle0', 'scots1'], (9.5, 14.5, 20), 13, 60), (20050, 22300, ['aspruce0', 'afir0', 'aspruce1'], (10, 15, 21), 11, 60), (22380, 23520, ['ash0', 'ash1'], (8.5, 12, 16, 21), 8, 40), (23540, 25900, ['aspruce0', 'afir0'], (10.5, 16, 22), 12, 80)]
    for a, b, sp, lats, e, rest in G:
        for sd in both:
            m = a + gv.uniform(0, 60)
            while m + 40 < b:
                n = gv.uniform(50, 110); z = min(b, m + n); clear = not any(p - 20 < z and m < q + 20 and (sd == 'left') == (sg < 0) for p, q, sg, _ in plan.CUTS) and not any(p < z and m < q and sd in s for p, q, s in OPEN)
                if clear: T += [row(m, z, l, e * gv.uniform(.9, 1.15), sp, sd) for l in lats]
                m += n + gv.uniform(.6, 1.5) * rest
    T += [row(plan.CREEK - 75, plan.CREEK - 14, l, 13, ['castagno0', 'castagno1'], s, .1) for s in both for l in (12, 20)] + [row(plan.CREEK + 14, plan.CREEK + 70, l, 13, ['castagno0'], 'left', .1) for l in (12, 20)]
    T += [row(a, b, l, 15, ['afir0', 'aspruce0'], s, .35) for a, b in ((26030, 26540),) for s in both for l in (40, 46)]
    S['noGantryM'] = [16380, 23900, {'start': 3500}]
    S['bridges'] = [{'fromM': plan.CREEK - 11, 'toM': plan.CREEK + 11, 'name': 'Molino Creek'}]; S['bridgeColors'] = {'structure': '#a98e68', 'rail': '#c0a67c'}
    c = [(x, y) for x, y in ((-150, 0), (-110, 3), (-75, -4), (-45, 3), (-20, 0), (0, 0), (20, 1), (50, -4), (90, 4), (140, 0))]; S['streams'] = [{'name': 'Molino Creek', 'path': [list(W.at(plan.CREEK + d, r)) for r, d in c], 'widthM': 5.5, 'minRoadM': 0, 'roadKeepM': 0, 'belowRoadM': 3.2, 'bedM': .4, 'color': '#5a6a52', 'bank': False, 'beck': .5}]
    w = lambda n, m, right, h, wide: {'name': n, 'lat': W.at(m, right)[0], 'lon': W.at(m, right)[1], 'heightM': h, 'wideM': wide}
    S['sights'] = [w('The gate of hoodoos', 15232, 18, 26, 26), w('The towers of Windy Point', 16130, 24, 31, 40), w('The tower on the bend', 14020, 24, 31, 26), w('The street of Summerhaven', 26150, 0, 9, 60)]


OPEN = [(6700, 7520, ('left', 'right')), (18340, 18460, ('right',)), (19020, 19280, ('left',)), (21240, 21660, ('left',)), (22960, 23420, ('left',)), (23860, 24080, ('left',)), (24540, 24760, ('left',)), (11050, 11180, ('right',))]
