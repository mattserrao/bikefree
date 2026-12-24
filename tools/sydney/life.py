"""What stands along Sydney's streets and moves on its harbour. Things: tools/sydney/street_kit.py → models/sydney/street.json; people: scene streetPeople."""
import math
import numpy as np
from . import C, END, M
from .ground import at, kerb, shared, shut, walk
from .sights import CATH, QUAY, QUAY_Z, rot
FIG, STREET = ('fig0', 'fig1'), ('redgum1', 'fig1', 'redgum0')


def apply(S, api):
    it, R, FIN = api['it'], api['R'], api['FIN']; T, A, CB = S['street'], S['avenue'], S['cityBlocks']; items, movers = T['items'], T['movers']; rows = S['treeRows'] = []; X = A['crossings']; busy = {1: [], -1: []}
    mouth = lambda s, sd, pad=5: any(q['side'] == sd and q['s'] - q['hw'] - pad < s < q['s'] + q['hw'] + pad for q in A['streets']); cross = lambda s, pad=5: any(abs(c - s) < pad for c in X)
    free = lambda s, sd, r: not shut(s, sd) and not mouth(s, sd, 3.5 + r) and not cross(s, 3 + r) and not any(abs(a - s) < r + b for a, b in busy[sd])
    def apart(s, sd, lat):      # clear of every pass at this height, not only of its own
        p = M.off(s, sd * lat); d = np.hypot(*(M.X - p).T); d[np.abs(M.ele - M.y(s)) > 8] = 1e9; return float(d.min()) > min(5.4, lat - .4)
    def stand(asset, s, sd, lat, r=.6, **o):
        if not 0 < s < END or not apart(s, sd, lat): return
        p = M.off(s, sd * lat); d = np.hypot(*(M.X - p).T); lift = np.abs(M.ele - M.y(s)) > 8
        if d[lift].size and d[lift].min() < 40 and 'y' not in o: o['y'] = round(float(M.y(s)) + .16, 2)      # (under the bridge: or it is set on the deck above)
        busy[sd].append((s, r)); items.append(it(asset, round(float(s), 1), 'right' if sd > 0 else 'left', lat=round(float(lat), 2), r=.5, **o))
    def raw(asset, s, sd, lat, **o): items.append(it(asset, round(float(s), 1), 'right' if sd > 0 else 'left', lat=round(float(lat), 2), r=.1, **o))
    def along_kerb(asset, a, b, step, sides, off, r=.6, **o):
        n = max(1, round((b - a) / step))
        for i in range(n):
            for sd in sides:
                for d in (0, 4, -4, 7, -7):
                    s = a + (i + .5) * (b - a) / n + d
                    if free(s, sd, r): stand(asset, s, sd, kerb(s, sd) + off, r, **o); break
    def tree(s, sd, lat, sp='fig0', k=.7):
        if apart(s, sd, lat - 1) and not mouth(s, sd, 4): rows.append({'fromM': round(float(s), 1), 'toM': round(float(s) + .5, 1), 'lateralM': round(float(lat), 1), 'everyM': 5, 'species': [sp], 'sides': 'right' if sd > 0 else 'left', 'scale': round(k * (.88 + .24 * R.random()), 2)})
    def line(asset, a, b, sd, off, L_, skip=(), **o):      # a wall or a rail in one piece, L_ m a length
        n = max(1, round((b - a) / L_)); w = (b - a) / n
        for i in range(n):
            s = a + w * (i + .5)
            if any(x < s < y for x, y in skip) or mouth(s, sd, L_ / 2 - 1): continue
            raw(asset, s, sd, kerb(s, sd) + walk(s, sd) + off, y=round(M.y(s) + .14, 2), **o)
    # ---- walls and rails: the gardens along Macquarie Street, the bridge's approaches, the water's edge
    line('sy_wall', 226, 598, -1, .4, 12); line('sy_parab', 8206, 8332, 1, .25, 3.1); [raw('sy_gatepost', s, -1, 11.2, y=round(M.y(s) + .14, 2)) for s in (306, 323)]
    for a, b in ((6172, 6724), (7734, 8206), (8332, 8788), (9796, 10348)): line('sy_para', a, b, 1, .25, 8)
    line('sy_rail', 12200, 12636, -1, -.3, 6); line('sy_rail', 11612, 11742, -1, .1, 6); line('sy_rail', 2500, 2620, 1, .1, 6)
    # ---- lamps
    for a, b, sides, step, asset in ((8, 150, (1,), 26, 'sy_lamp'), (218, 596, (1, -1), 28, 'sy_lamp'), (606, 1108, (1, -1), 30, 'sy_lamp'), (1200, 2496, (1,), 38, 'sy_lantern'), (2626, 3900, (1,), 38, 'sy_lantern'), (3966, 4636, (1, -1), 28, 'sy_lamp'), (4644, 5900, (1, -1), 27, 'sy_lamp'), (5910, 6156, (1,), 28, 'sy_lamp'), (6166, 6720, (1,), 32, 'sy_lamp'), (9800, 10346, (1,), 32, 'sy_lamp'), (10356, 10568, (1,), 28, 'sy_lamp'),
                                     (10576, 10850, (1, -1), 28, 'sy_lamp'), (10856, 11745, (1, -1), 24, 'sy_lantern'), (11756, 12190, (1, -1), 26, 'sy_lamp'), (12200, 12636, (1, -1), 28, 'sy_lantern'), (12644, 13376, (1, -1), 22, 'sy_lantern'), (13386, 13800, (1, -1), 25, 'sy_lamp'), (13808, 13870, (1, -1), 14, 'sy_lamp'), (13872, 14020, (1,), 24, 'sy_lamp'), (14030, END - 6, (1, -1), 22, 'sy_lamp')): along_kerb(asset, a, b, step, sides, .7, .5, rot=90 if asset == 'sy_lamp' else 0)
    for s in [*range(7740, 8226, 34), *range(8340, 8780, 34)]: stand('sy_lamp', s, 1, kerb(s, 1) + .7, .5, rot=90)
    # ---- trees: the gardens' and the Domain's great figs, Hyde Park's avenue, pines on the points, street gums
    for i, s in enumerate(range(222, 600, 17)): tree(s, -1, 17.5 + 3 * (i % 2), FIG[i % 2], .74); tree(s + 8, -1, 33 + 5 * (i % 3), ('fig1', 'norfolk0', 'fig0')[i % 3], .8)
    for i, s in enumerate(range(708, 1110, 21)): tree(s, -1, 13.8 + 2.4 * (i % 2), FIG[i % 2], .70); tree(s + 9, -1, 29 + 6 * (i % 3), FIG[(i + 1) % 2], .8)
    view = lambda s: 2280 < s < 2760      # (the postcard: nothing between the road and the water)
    clear = lambda s: 1425 < s < 1520 or 1940 < s < 2042 or 3112 < s < 3148 or 3276 < s < 3304 or 2790 < s < 3105 or 1786 < s < 2140      # (the gallery, the tents, the bandstand, the palms)
    for i, s in enumerate(range(2796, 3104, 18)): tree(s, 1, 10.6, 'palmacera%d' % (i % 2), .5); tree(s + 9, 1, 19, 'palmacera%d' % ((i + 1) % 2), .56)
    for i, s in enumerate(range(1800, 2140, 34)): tree(s, 1, 13 + 5 * (i % 2), 'norfolk%d' % (i % 2), .5) if not 1940 < s < 2042 else None      # (the bay between slim pines)
    lilac = lambda s: 1228 < s < 1402 or 1536 < s < 1664 or 3438 < s < 3866      # (the road of jacarandas, both ways)
    for a, b in ((1232, 1400), (1540, 1662), (3442, 3864)):
        for i, s in enumerate(range(a, b, 12)): tree(s, 1, 9.4 + .8 * (i % 2), 'mulga%d' % (i % 2), .66); tree(s + 6, 1, 18.5 + 3 * (i % 2), 'mulga%d' % ((i + 1) % 2), .74) if i % 2 else None; raw('sy_petals', s, 1, kerb(s, 1) + 1.8, y=round(M.y(s) + .28, 2), rot=0) if at(s)[3] > 2 else None
    for i, s in enumerate(range(1204, 3900, 23)):
        if (s > 2620 or s > 2480) and view(s) or clear(s) or clear(s + 11): continue
        k = (.74, .84, .68, .8)[i % 4]
        if lilac(s): tree(s, 1, 31 + 4 * (i % 3), FIG[i % 2], k); continue
        tree(s, 1, (13.2, 15.5, 12.6)[i % 3], ('fig0', 'fig1', 'fig0', 'norfolk1', 'fig1', 'redgum0')[i % 6], k); tree(s + 11, 1, 28 + 7 * (i % 3), ('fig1', 'redgum1', 'norfolk0', 'fig0')[i % 4], k + .08)
        if i % 2: tree(s + 5, 1, 47 + 9 * R.random(), FIG[i % 2], .85)
    for i, s in enumerate((2648, 2676, 2704, 2738, 2766)): tree(s, 1, 13 + 9 * (i % 2), ('norfolk0', 'norfolk1')[i % 2], .5)      # (slim pines: the sails and the bridge between them)
    for i, s in enumerate(range(1116, 1196, 13)): tree(s, 1, 13.5, FIG[i % 2], .55); tree(s + 5, -1, 13.5, FIG[(i + 1) % 2], .55)
    for i, s in enumerate(range(13812, 13870, 14)): tree(s, 1, 17 + 3 * (i % 2), 'palmacera%d' % (i % 2), .5)
    for i, s in enumerate(range(13880, 14010, 16)): tree(s, 1, 24 + 6 * (i % 3), FIG[i % 2], .62)
    for i, (s, l) in enumerate(((10628, 13), (10650, 15), (10672, 13), (10690, 16), (10712, 14), (10734, 13))): tree(s, 1, l, FIG[i % 2], .5)
    for i, s in enumerate(range(3968, 4400, 16)): tree(s, 1, 13.4 if i % 2 else 16.2, FIG[i % 2], .68) if abs(s - 4262) > 19 else None; tree(s + 7, 1, 34 + 6 * (i % 3), FIG[(i + 1) % 2], .8) if abs(s + 7 - 4262) > 30 else None
    for i, s in enumerate(range(4398, 4640, 15)): [tree(s + 4 * (sd > 0), sd, 13.2, FIG[(i + (sd > 0)) % 2], .66) for sd in (1, -1)]; [tree(s + 7, sd, 28 + 5 * (i % 3), FIG[i % 2], .8) for sd in (1, -1)]
    for i, s in enumerate(range(4312, 4388, 12)): tree(s, -1, 15 + 5 * (i % 2), FIG[i % 2], .55); tree(s + 6, -1, 32 + 6 * (i % 3), FIG[(i + 1) % 2], .7)
    line('sy_wall', 13878, 14006, 1, 3.2, 12); line('sy_wall', 13812, 13874, 1, 1.0, 12, skip=((13834, 13853),)); tree(8278, -1, 14, 'mulga0', .8); [raw('sy_bed', s, -1, 9.5, y=round(M.y(s) + .24, 2)) for s in (8262, 8280, 8298)]
    for i, s in enumerate(range(10636, 10850, 14)): tree(s, 1, 19 + 6 * (i % 3), FIG[i % 2], .6)
    for i, s in enumerate([*range(6190, 6700, 24), *range(10000, 10330, 24)]): tree(s, 1, 14 + 3 * (i % 2), ('fig1', 'norfolk1', 'redgum0', 'fig0')[i % 4], .62)
    for i, s in enumerate(range(12330, 12636, 19)): tree(s, 1, 14 + 4 * (i % 3), ('fig0', 'norfolk0', 'fig1')[i % 3], .62) if s > 12470 else None
    for i, s in enumerate(range(11450, 11750, 15)): tree(s + 7, 1, 29 + 5 * (i % 3), FIG[i % 2], .72)
    for i, s in enumerate(range(3880, 3960, 13)): tree(s, -1, 24 + 9 * (i % 2), FIG[i % 2], .66)
    for a, b, sides, step, off, k in ((20, 60, (1,), 22, 3.0, .46), (612, 700, (1,), 20, 3.4, .5), (10590, 10840, (1, -1), 26, 2.2, .42), (13880, 14015, (1,), 22, 3.4, .46)):
        for i, s in enumerate(range(a, b, step)): [tree(s, sd, kerb(s, sd) + off, STREET[i % 3], k) for sd in sides if free(s, sd, 1.2)]
    for i, z in enumerate(range(-6, 200, 17)): p = np.array([73.0, z]); s = float(M.find(*p)[0]); lat = float((p - M.at(s)) @ M.right(s)); tree(s, 1 if lat > 0 else -1, abs(lat), 'palmacera%d' % (i % 2), .5) if s < 220 else None      # (palms along the new quay)
    # ---- jacarandas in flower, one here and there where the eye rests; blue flowers under hedges
    def bloom(L, k=.62): [tree(s, sd, lat, ('mulga0', 'mulga1')[i % 2], k) for i, (s, sd, lat) in enumerate(L)]
    bloom([(s, 1, 9.0) for s in range(246, 590, 43)], .5); bloom([(s, -1, 13.4) for s in range(3985, 4150, 23)], .68); bloom([(s, sd, 21) for s in range(4410, 4640, 38) for sd in (1, -1)], .72); bloom([(s, 1, 17) for s in (1720, 2220, 3170, 3230, 3400)], .8)
    bloom([(10862, -1, 7.6), (11200, 1, 7.4), (11060, -1, 9)], .5); bloom([(s, -1, 17.5) for s in range(13418, 13790, 34)], .62); bloom([(12655, 1, 10), (12700, -1, 10), (12750, 1, 10), (12822, -1, 10)], .55); bloom([(13386, 1, 17), (13392, 1, 23), (13400, 1, 18), (13816, 1, 13.5), (13842, 1, 13.5), (13890, 1, 14.5), (13930, 1, 14.5), (13970, 1, 14.5)], .62)
    for a, b, sides, step, off in ((1230, 2470, (1,), 31, 3.9), (2650, 3890, (1,), 31, 3.9), (3970, 4146, (-1,), 13, 5.4), (3970, 4630, (1,), 19, 6.0), (4400, 4632, (-1,), 19, 5.9), (13410, 13795, (-1,), 15, 7.4)):
        for s in np.arange(a, b, step): [stand('sy_bed', s + 3 * (sd > 0), sd, kerb(s, sd) + off, .1, y=round(M.y(s) + .24, 2)) for sd in sides if not mouth(s, sd, 5) and not cross(s, 5)]
    # ---- the Quay's wide floor: a tram that waits, more tables, people further out
    raw('sy_tram', 13545, -1, 24, y=round(M.y(13545) + .22, 2), rot=0, face='along'); [raw('sy_table', s, -1, lat, y=round(M.y(s) + .24, 2), rot=R.randint(0, 90)) for s, lat in ((13430, 26), (13442, 30), (13455, 26), (13604, 27), (13618, 31), (13630, 27), (13700, 24), (13714, 28))]; [raw('sy_lamp', s, -1, 33, y=round(M.y(s) + .2, 2)) for s in range(13420, 13720, 32)]
    # ---- the end of the road, past the line: beds and posts across it, a rail on the water's edge beyond
    o, u, n = M.at(END), M.dir(END - 4), M.right(END - 4); a = math.degrees(math.atan2(-u[0], -u[1])); [items.append({'asset': q, 'atM': END, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(v), 2) for v in o + u * (5.5 + d) + n * l], 'yaw': round(a, 1), 'y': round(M.y(END) + .24, 2)}) for q, d, l in (*(('sy_bed', 0, k * 6.4) for k in (-2, -1, 0, 1, 2)), *(('sy_bollard', -1.6, k * 2.1) for k in range(-6, 7)))]
    # ---- the forecourt, the park
    s, l = CATH['s'], CATH['lat']; [raw('sy_flag', s + d, -1, 15.5, y=round(M.y(s) + .28, 2)) for d in (-72, -60, -48)]; [raw('bench', 4262 + math.cos(a) * 19, 1, 36 + math.sin(a) * 19, rot=math.degrees(a) + 90) for a in (.6, 1.4, 2.2, 3.9, 4.7, 5.5)]
    # ---- parked: cars where people live and work, buses and trams that wait
    for a, b, sd, step in ((612, 700, 1, 9), (720, 1100, 1, 13), (4672, 4910, -1, 11), (5200, 5890, -1, 12), (5210, 5890, 1, 17), (10590, 10840, 1, 11), (10880, 11425, 1, 9.5), (10880, 11425, -1, 12), (11780, 12180, 1, 13)):
        s = a
        while s < b:
            if free(s, sd, 2.6) and R.random() < .8 and not (10640 < s < 10680 or 10820 < s < 10845) and not any(c['fromM'] - 12 < s < c['toM'] + 12 for c in S['raceDay']['crowd']): stand(('hatch', 'sedan', 'suv')[R.randrange(3)], s, sd, kerb(s, sd) - 1.02, 2.5, face='along', rot=180 if sd > 0 else 0, paint=R.choice(('#c9cdd0', '#3a4650', '#7a2e2a', '#e9e6de', '#25303c', '#5f6f7a', '#a9b4b0')))
            s += step
    for s, sd in ((470, 1), (4700, 1), (5330, 1)): stand('sy_bus', s, sd, kerb(s, sd) - 1.0, 6.4, face='along', rot=180 if sd > 0 else 0)
    # ---- small things: something every few metres
    SET = {'state': ('bench', 'sy_tub', 'borne', 'sy_tub'), 'city': ('bikes', 'sy_tub', 'bench', 'sy_table', 'sy_tub', 'bikes', 'sy_table'), 'rocks': ('sy_table', 'sy_tub', 'sy_bollard', 'sy_table', 'bench', 'sy_bollard'), 'home': ('sy_tub', 'bikes', 'sy_bollard', 'bench'), 'quay': ('bench', 'sy_table', 'sy_tub', 'sy_table', 'sy_bollard'), 'park': ('bench', 'bench')}
    WIDE = {'bench': (1.1, 1.1), 'borne': (.4, .6), 'bikes': (2.1, 1.3), 'sy_table': (2.5, 2.4), 'sy_tub': (.7, .9), 'sy_bollard': (.3, .5)}
    for a, b, set_, gap, sides in ((230, 590, 'state', 15, (1, -1)), (720, 1100, 'state', 21, (1,)), (1220, 2490, 'park', 74, (1,)), (2640, 3890, 'park', 74, (1,)), (3970, 4640, 'state', 22, (1, -1)), (4650, 4920, 'city', 11, (1, -1)), (4930, 5045, 'state', 11, (1, -1)), (5060, 5890, 'city', 12, (1, -1)), (10580, 10622, 'city', 14, (1, -1)), (10626, 10845, 'park', 24, (1,)), (10626, 10845, 'city', 14, (-1,)), (10860, 11430, 'home', 14, (1, -1)), (11760, 12188, 'quay', 13, (1, -1)), (12210, 12630, 'park', 30, (-1,)), (12650, 13376, 'rocks', 9, (1, -1)), (13400, 13800, 'quay', 11, (1, -1))):
        for sd in sides:
            s, k = a, 0
            while s < b:
                q = SET[set_][k % len(SET[set_])]; r, d = WIDE[q]
                if not free(s, sd, r): s += 1; continue
                if q == 'bikes' and 10560 < s < 10600: q = 'sy_bollard'      # (the way out passes close behind)
                stand(q, s, sd, kerb(s, sd) + d, r, rot=180 if q in ('bikes', 'bench') else 0); s += gap * (.75 + .5 * R.random()); k += 1
    # ---- the last straight's flags, and those at the Point
    for a, b, sides in ((14034, END - 8, (1, -1)), (13430, 13790, (-1,))):
        for i, s in enumerate(range(a, int(b), 22)): [stand('sy_flag', s + 9, sd, kerb(s, sd) + 1.1, .4, rot=0) for sd in sides]
    for s in (2530, 2560, 2590): stand('sy_flag', s, 1, 8.8, .4)
    # ---- the guns on Dawes Point, ibises on the lawns, cockatoos along a wall
    for s in (12236, 12262, 12288): raw('sy_cannon', s, 1, 14.5, y=round(M.y(s) + .2, 2), rot=180)
    for m, sd, l in ((1482, 1, 9.6), (1485, 1, 11), (1488.5, 1, 10.2), (1494, 1, 12.6), (3486, 1, 9.8), (3489, 1, 11.4), (3493, 1, 10.4), (4482, -1, 12.2), (4485, -1, 13.6), (4489, -1, 12.6), (13472, -1, 11.4), (13475, -1, 12.0)): raw('sy_ibis', m, sd, l, rot=R.randint(0, 359), scale=1.5)
    for i, d in enumerate((0, .5, 1.0, 1.7, 2.5, 3.1, 4.6, 5.0)): raw('sy_cockatoo', 402 + d * 1.6, -1, 11.2, y=round(M.y(402) + .14 + 2.12, 2), rot=R.choice((-40, 0, 30, 180, 90)), scale=1.6)
    # ---- on the harbour: ferries between the Quay and the bridge, yachts, the liner at its quay
    ll = lambda P: [[*M.ll(*p)[:2]] for p in P]
    out = [(-104, 120), (-100, 20), (-70, -120), (-60, -300), (-110, -470), (-230, -700), (-420, -900), (-700, -1080), (-980, -1180)]; east = [(-12, 120), (0, 20), (20, -150), (90, -420), (330, -600), (640, -640), (980, -560), (1300, -420)]; point = [(60, -760), (300, -560), (560, -330), (760, -180), (1000, -150)]
    for path, v, o, rev in ((out, 6.5, 80, 0), (out, 6.5, 900, 1), (east, 6.5, 300, 0), (east, 6.5, 1250, 1), (point, 5, 200, 0)): movers.append({'kind': 'line', 'cars': ['sy_ferry'], 'gapM': 40, 'path': ll(path[::-1] if rev else path), 'y': .35, 'speed': v, 'offsetM': o, 'restM': 120})
    yp = [[(250, -720), (520, -560), (800, -330), (960, -40)], [(1050, 60), (820, -240), (520, -700), (240, -980)], [(-1000, -620), (-700, -780), (-420, -860), (-260, -1000)], [(620, -900), (820, -640), (1080, -420)], [(-1100, -900), (-760, -700), (-560, -900)]]
    for i, p in enumerate(yp): movers.append({'kind': 'line', 'cars': ['sy_yacht'], 'gapM': 20, 'path': ll(p), 'y': .2, 'speed': 2.2 + .3 * i, 'offsetM': 160 * i, 'restM': 60})
    items.append({'asset': 'sy_liner', 'atM': 13300, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [-138, -20], 'yaw': rot(.12, -.99), 'y': .3, 'scale': 1.0})
    for i, x in enumerate(QUAY[:4]): items.append({'asset': 'sy_ferry', 'atM': 13450 + 40 * i, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [x + 14.5, QUAY_Z - 38 - 6 * (i % 2)], 'yaw': 0, 'y': .3}) if i != 1 else None
    # ---- people
    P = S['streetPeople'] = {'seed': 12, 'zones': []}
    for a, b, sides, n, w in ((220, 590, 'LR', 7, (1.6, 4.4)), (1210, 3890, 'R', 2.2, (.8, 3.0)), (3970, 4640, 'LR', 9, (1.6, 4.4)), (4650, 5050, 'LR', 16, (1.4, 4.0)), (5060, 5890, 'LR', 12, (1.4, 4.0)), (10580, 10845, 'LR', 7, (1.4, 3.6)), (10860, 11430, 'LR', 5, (1.4, 3.6)), (11760, 12190, 'LR', 8, (1.4, 3.6)), (12200, 12630, 'L', 7, (1.0, 4.4)), (12650, 12850, 'LR', 8, (1.2, 3.2)), (13384, 13412, 'R', 40, (1.6, 12)), (13000, 13370, 'LR', 9, (1.4, 3.2)), (13400, 13790, 'LR', 14, (1.6, 5.4)), (13410, 13700, 'L', 12, (9, 24)), (1940, 2050, 'R', 16, (4, 9)), (3110, 3320, 'R', 9, (4, 9)), (1430, 1510, 'R', 14, (4, 13)), (10, 190, 'R', 9, (7, 22)), (4160, 4390, 'L', 8, (7, 22))):
        for sd in sides: P['zones'].append({'fromM': a, 'toM': b, 'side': 'left' if sd == 'L' else 'right', 'per100': n, 'walk': list(w)})
