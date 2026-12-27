"""What stands beside the road, from Tucson's adobe houses to Summerhaven's street, and what of it is meant to be found."""
import math, random
import numpy as np
from lemmon import plan, way as W

VIEW = 16315      # the lookout at Windy Point


def apply(S, api):
    END = W.END; rg = random.Random(1950); I = []; S['roadKit'] = {'kit': 'models/lemmon/street.json', 'lie': {'railfence': 6}, 'shadow': {'none': ['boardwalk']}, 'items': I}
    add = lambda a, m, s, l, **o: I.append({'asset': a, 'atM': round(m, 1), 'side': s, 'lat': round(l, 2), **o}); both = ('left', 'right'); far = lambda a: {'foot': False, **a}
    def strip(name, a, b, right, long, y=-.3):
        """a wall or a walk of pieces, each on the chord between its own two ends, in height too"""
        def at(m): i = int(m // 2) * 2; k = (m - i) / 2; return np.array(W.xy(*W.at(i, right))) * (1 - k) + np.array(W.xy(*W.at(i + 2, right))) * k, W.ele(i) * (1 - k) + W.ele(i + 2) * k      # (W knows the road every two metres)
        m = a; p, z = at(m)
        while m < b:
            n = m
            while n < m + 3 * long and math.hypot(*(at(n)[0] - p)) < long: n += .02
            q, e = at(n); t = (q - p) / math.hypot(*(q - p)); c = (p + q) / 2; f = np.array([t[1], -t[0]]) * (1 if right < 0 else -1); la, lo = W.ll7(*c)      # (its front to the road)
            I.append({'asset': name, 'atM': round((m + n) / 2, 1), 'll': [la, lo], 'yaw': round(math.degrees(math.atan2(-f[0], f[1])), 1), 'y': round((z + e) / 2 + y, 2), 'lean': round((e - z) / long * (-1 if right < 0 else 1), 4), 'foot': False}); m, p, z = n, q, e
    def seat(name, m, s, lat, reach=5, **o): m, lat = W.level(m, s, lat, reach, 39, 12); add(name, m, s, lat, foot=False, **o)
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
    fence(6780, 7180, 'right', 9); fence(7300, 7480, 'left', 9); fence(19040, 19260, 'left', 9); fence(21660, 21720, 'left', 9)
    # Windy Point: the old wall where the edge is open, the lookout
    for a, b in ((15275, 15395), (15490, 15560), (15690, 15780), (15850, 15950), (16030, VIEW - 19), (VIEW + 19, 16440)):
        strip('guard', a, b, -6.4, 5.0)
    I.append({'asset': 'terrace', 'atM': VIEW, 'side': 'left', 'lat': 15.5, 'y': round(W.ele(VIEW) - .35, 2), 'foot': False}); add('scope', VIEW - 66, 'left', 8.2, face='away')
    add('sign', VIEW - 82, 'left', 9, rot=20); add('sign', plan.CREEK - 60, 'right', 10, rot=-15); add('sign', 18372, 'right', 10)
    # Summerhaven
    a, b = plan.VILLAGE; add('arch', 26000, 'right', .01, face='along', foot=False)
    x = 26062
    for n, w in (('maps', 8), ('store', 12.5), ('cafe', 9), ('cookies', 10.5), ('fudge', 7.6), ('books', 7.8), ('bikes', 8.4)): add(n, x + w / 2, 'right', 17.2, foot=False); x += w + 1.5
    strip('boardwalk', 26054, x + 3, 10.8, 6.0, -.42)
    y = 26089
    for n, w in (('post', 9.6), ('bakery', 9.2), ('icecream', 8), ('camp', 10)): add(n, y + w / 2, 'left', 17.2, foot=False); y += w + 1.5
    strip('boardwalk', 26084, y + 2, -10.8, 6.0, -.42)
    for m in range(26058, 26250, 24): add('lights', m, 'right', .01, face='along', foot=False)
    add('lodge', 26160, 'left', 25, foot=False); add('firehouse', 26074, 'left', 20, foot=False); add('chapel', 26262, 'left', 25, foot=False, rot=6)
    for m, s, l, n, r in ((26168, 'right', 18, 'cabina', 0), (26196, 'right', 20, 'aframe', -5), (26226, 'right', 17, 'cabine', 4), (26258, 'right', 20, 'cabinc', -6), (26290, 'right', 17, 'cabind', 3), (26324, 'right', 21, 'cabinb', -4), (26358, 'right', 18, 'aframe', 6), (26392, 'right', 20, 'cabina', -3), (26428, 'right', 18, 'cabine', 5), (26466, 'right', 21, 'cabinc', 0), (26506, 'right', 19, 'cabind', -5),
                          (26302, 'left', 17, 'cabinb', 3), (26334, 'left', 20, 'cabine', -5), (26368, 'left', 17, 'cabinc', 5), (26402, 'left', 20, 'aframe', -4), (26438, 'left', 17, 'cabina', 4), (26474, 'left', 20, 'cabind', -3), (26512, 'left', 18, 'cabinb', 5), (26556, 'left', 27, 'cabine', 4), (26560, 'right', 28, 'cabinb', -4), (26606, 'left', 28, 'cabina', -5), (26612, 'right', 28, 'aframe', 4), (26660, 'left', 29, 'cabinc', 6), (26666, 'right', 29, 'cabine', -5),
                          (26190, 'left', 42, 'cabinb', 8), (26250, 'right', 38, 'cabina', 6), (26330, 'left', 39, 'cabind', -8), (26400, 'right', 40, 'cabinb', 9), (26470, 'left', 40, 'aframe', 7), (26530, 'right', 57, 'cabinc', -8),
                          (26210, 'left', 40, 'cabinc', 4), (26290, 'left', 41, 'cabina', -6), (26365, 'left', 40, 'cabinb', 5), (26435, 'left', 42, 'cabind', -4), (26210, 'right', 40, 'aframe', -5), (26290, 'right', 42, 'cabinb', 6), (26365, 'right', 40, 'cabine', -4), (26435, 'right', 41, 'cabind', 5),
                          (25780, 'left', 26, 'cabinb', 10), (25850, 'right', 25, 'cabina', -8), (25920, 'left', 24, 'aframe', 6), ): add(n, m, s, l, rot=r, foot=False); 26160 < m < 26520 and l < 30 and add('garden', m, s, 10.3, foot=False)
    k = 26032
    while k < 26540: add('lamp', k, both[int(k / 34) % 2], 8.0 if int(k / 34) % 2 == 0 else 9.0); k += 17
    for m, s, l, n, r in ((26210, 'right', 14, 'woodpile', 90), (26276, 'right', 13, 'picnic', 10), (26350, 'left', 13, 'woodpile', 80), (26420, 'left', 13, 'picnic', -12), (26490, 'right', 14, 'woodpile', 95), (26186, 'left', 13, 'picnic', 0), (19150, 'left', 15, 'woodpile', 90), (21470, 'left', 13, 'picnic', 8), (18420, 'right', 12, 'picnic', -8), (24010, 'left', 11, 'chairs', 180), (23930, 'left', 12, 'chairs', 180), (23960, 'left', 13, 'picnic', 5)): add(n, m, s, l, rot=r)
    # the end of the road: a last lookout over the other desert, in the north
    e = np.array(W.xy(*W.at(END, 0))); d = np.array([math.sin(math.radians(335)), math.cos(math.radians(335))]); la, lo = W.ll7(*(e + d * 44)); I.append({'asset': 'terrace', 'atM': END, 'll': [la, lo], 'yaw': round(math.degrees(math.atan2(d[0], -d[1])), 1), 'y': round(W.ground(la, lo) + .7, 2), 'foot': False})
    fence(26560, 26760, 'left', 12.5); fence(26560, 26760, 'right', 12.5); fence(25440, 25640, 'left', 9); fence(25700, 25940, 'left', 9); seat('cabine', 25540, 'left', 25, 14); add('woodpile', 25566, 'left', 14, rot=80); add('hay', 25490, 'left', 15, rot=30)
    # the ranch among the oaks: a red barn, a windmill that turns, hay
    m, l = W.level(7170, 'right', 34, 8, 60, 16); add('barn', m, 'right', l, foot=False, rot=8); m2, l2 = W.level(7110, 'right', 21, 2, 26, 8); add('pumptower', m2, 'right', l2); add('pumpwheel', m2, 'right', l2, spin={'rpm': 9, 'up': 11.5}); add('hay', 7225, 'right', 18, rot=20); add('hay', 6930, 'right', 16, rot=-30); seat('adobec', 7270, 'right', 30); add('hay', 7420, 'left', 16, rot=60)
    # Rose Canyon Lake: a jetty with anglers, tents under the pines, canoes
    lv = plan.LAKE['level']; mid = sum(plan.LAKE['at']) / 2; s0 = next(q for q in np.arange(14, 60, .5) if W.ground(*W.at(mid, -q)) < lv - .3); add('dock', mid, 'left', s0 - 2.5, face='road', y=round(lv, 2), foot=False)
    for d, off, r in ((-70, 26, 30), (60, 20, -40), (105, 34, 80)): add('canoe', mid + d, 'left', s0 + off, rot=r, y=round(lv, 2), foot=False)
    for m, s, l, n, r in ((17130, 'right', 12, 'tenta', 20), (17164, 'right', 15, 'tentb', -30), (17205, 'right', 12, 'tentc', 10), (17262, 'right', 14, 'picnic', 20), (17420, 'right', 13, 'tentb', -15), (17452, 'right', 16, 'tenta', 35), (17560, 'left', 12, 'tentc', -20), (18960, 'left', 13, 'tentb', 15), (19004, 'left', 16, 'tenta', -25)): add(n, m, s, l, rot=r)
    # the old chairlift over the high meadow, straight from post to post; the observatory on the summit
    a, b = plan.LIFT; p, q = np.array(W.xy(*W.at(a, -24))), np.array(W.xy(*W.at(b, -30))); n = int(math.hypot(*(q - p)) // 45); t = (q - p) / math.hypot(*(q - p)); g = lambda c: W.ground(*W.ll7(*c)); yaw = round(math.degrees(math.atan2(-t[0], t[1])), 1); top = [g(p + t * 45 * k) for k in range(n + 1)]
    for k in range(n + 1): la, lo = W.ll7(*(p + t * 45 * k)); I.append({'asset': 'lifttower', 'atM': round(a + k * (b - a) / n), 'll': [la, lo], 'yaw': yaw, 'y': round(top[k], 2)})
    for k in range(n): la, lo = W.ll7(*(p + t * 45 * (k + .5))); I.append({'asset': 'liftspan', 'atM': round(a + (k + .5) * (b - a) / n), 'll': [la, lo], 'yaw': round(yaw + 90, 1), 'y': round((top[k] + top[k + 1]) / 2, 2), 'lean': round((top[k + 1] - top[k]) / 45, 4), 'foot': False})
    seat('cabina', 21420, 'right', 24, rot=4); seat('cabinc', 19140, 'left', 26); seat('firetower', 24690, 'left', 30, 10); seat('domes', 23800, 'right', 27, 9, rot=10)
    # groves close to the road, meadow or rock between them
    row = lambda a, b, l, e, sp, sd, gap=.3: {'fromM': round(a), 'toM': round(b), 'lateralM': l, 'everyM': e, 'species': sp, 'gap': gap, 'sides': sd}; gv = random.Random(77); T = S['treeRows']
    G = [(740, 3600, ['saguaro0', 'saguaro1', 'saguaro0'], (9.5, 14, 19), 12, 60), (3600, 4560, ['saguaro0', 'paloverde0'], (9.5, 14.5), 13, 70), (5720, 9000, ['roverella0', 'leccio0', 'roverella1'], (10.5, 16, 23), 14, 75), (9060, 12500, ['cipresso0', 'cipresso1', 'leccio0'], (10.5, 15, 21), 11, 80), (12850, 14450, ['olivo0', 'cipresso0'], (11, 17), 15, 110), (17450, 20000, ['scots0', 'arolle0', 'scots1'], (9.5, 14.5, 20), 13, 60), (20050, 22300, ['aspruce0', 'afir0', 'aspruce1'], (10, 15, 21), 11, 60), (22380, 23520, ['ash0', 'ash1'], (8.5, 12, 16, 21), 8, 40), (23540, 24780, ['aspruce0', 'afir0'], (10.5, 16, 22), 12, 80), (24790, 25330, ['ash0', 'ash1'], (8.5, 12, 16, 21), 8, 40), (25350, 25900, ['aspruce0', 'afir0'], (10.5, 16, 22), 12, 80)]
    for a, b, sp, lats, e, rest in G:
        for sd in both:
            m = a + gv.uniform(0, 60)
            while m + 40 < b:
                n = gv.uniform(50, 110); z = min(b, m + n); clear = not any(p - 20 < z and m < q + 20 and (sd == 'left') == (sg < 0) for p, q, sg, _ in plan.CUTS) and not any(p < z and m < q and sd in s for p, q, s in OPEN)
                if clear: T += [row(m, z, l, e * gv.uniform(.9, 1.15), sp, sd) for l in lats]
                m += n + gv.uniform(.6, 1.5) * rest
    T += [row(plan.CREEK - 75, plan.CREEK - 14, l, 13, ['castagno0', 'castagno1'], s, .1) for s in both for l in (12, 20)] + [row(plan.CREEK + 14, plan.CREEK + 70, l, 13, ['castagno0'], 'left', .1) for l in (12, 20)]
    T += [row(a, b, l, 15, ['afir0', 'aspruce0'], s, .35) for a, b in ((26030, 26540),) for s in both for l in (29, 51, 58)]
    S['noGantryM'] = [16380, 23900, {'start': 3500}]
    S['bridges'] = [{'fromM': plan.CREEK - 11, 'toM': plan.CREEK + 11, 'name': 'Molino Creek'}]; S['bridgeColors'] = {'structure': '#a98e68', 'rail': '#c0a67c'}
    c = [(x, y) for x, y in ((-68, -3), (-45, 3), (-20, 0), (0, 0), (20, 1), (50, -4), (90, 4), (140, 0))]; S['streams'] = [{'name': 'Molino Creek', 'path': [list(W.at(plan.CREEK + d, r)) for r, d in c], 'widthM': 8.5, 'minRoadM': 0, 'roadKeepM': 0, 'belowRoadM': 2.5, 'bedM': .5, 'color': '#6f8f8a', 'bank': False, 'beck': .5}]
    z = W.ele(plan.FALL['at']); S['streams'] += [{'name': 'Rain pool', 'path': [list(W.at(plan.FALL['at'] + d, 21.5 + .02 * d * d)) for d in (-15, -8, 0, 8, 15)], 'widthM': 9, 'minRoadM': 11, 'roadKeepM': 0, 'levelM': round(z - .75, 2), 'bedM': .5, 'color': '#6f918c', 'bank': False}]
    w = lambda n, m, right, h, wide: {'name': n, 'lat': W.at(m, right)[0], 'lon': W.at(m, right)[1], 'heightM': h, 'wideM': wide}
    S['sights'] = [w('The gate of hoodoos', 15232, 18, 26, 26), w('The towers of Windy Point', 16130, 24, 31, 40), w('The tower on the bend', 14020, 24, 31, 26), w('The street of Summerhaven', 26150, 0, 9, 60)]


OPEN = [(20720, 20810, ('right',)), (23740, 23880, ('right',)), (25430, 25660, ('left', 'right')), (6700, 7560, ('left', 'right')), (17040, 17620, ('left',)), (18340, 18460, ('right',)), (19020, 19280, ('left',)), (21240, 21660, ('left',)), (22960, 23420, ('left',)), (23860, 24080, ('left',)), (24540, 24760, ('left',)), (21070, 21190, ('right',)), (24350, 24410, ('right',)), (11050, 11180, ('right',))]
