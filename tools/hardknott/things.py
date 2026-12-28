"""[hardknott, second round, 28 Dec 2026] What the second round stands along the ride (models: kit2.py): a waterfall, a slate quarry and a charcoal burner's camp in the woods, the packhorse bridge over its beck, three old cars that toil up the hairpins ahead of the
rider, the Roman fort as it once was with a cohort marching out of it, and Boot: its station, its village, a small steam train that keeps the rider company down Eskdale and draws in as he arrives."""
import json, math, os, random
from britain import walls
from . import ground, steep, way

FALL = 6690                          # the waterfall in the oakwood: metre of the road, right
RAIL, RAIL_LAT, HALT = (22770, 24172), 30., 24098      # the railway beside the road: from, to; how far right of it; where the station stands
QUARRY, CAMP = 5395, 4720


def road(asset, m, sd, l, turn=0, **o): return {'asset': asset, 'atM': m, 'side': sd, 'lateralM': l, 'facing': 'road', 'turn': turn, 'clearM': 0, 'pinned': True, 'overRoad': True, **o}
def pin(asset, x, z, bearing, y, **o): la, lo = way.latlon(x, z); return {'asset': asset, 'lat': la, 'lon': lo, 'rot': round(-bearing, 2), 'pinned': True, 'overRoad': True, 'yAbs': round(y, 2), **o}


def land():
    from citylib.grid_edit import Grid
    L = steep.Land(Grid(steep.PATH)); return lambda x, z: float(L.at(x, z))


def rail():
    """the line, a place every six metres: [lat, lon, height], its heights the land's, evened out over sixty metres"""
    h = land(); M = [m for m in range(RAIL[0], 24133, 6)]; P = [way.plan(m, RAIL_LAT) for m in M]; a, b = P[-6], P[-1]; P += [(b[0] + (b[0] - a[0]) / 5 * k, b[1] + (b[1] - a[1]) / 5 * k) for k in range(1, 8)]
    for _ in range(6): P = [P[0]] + [tuple((a[i] + 2 * b[i] + c[i]) / 4 for i in (0, 1)) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
    Y = [h(*p) for p in P]; n = 10; Y = [sum(Y[max(0, i - n):i + n + 1]) / len(Y[max(0, i - n):i + n + 1]) + .7 for i in range(len(Y))]; s = [0.]
    for a, b in zip(P, P[1:]): s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return P, Y, s


HOUSES = [('lk_church', 23800, 74), ('lk_inn', 24010, 62), ('lk_slate', 23972, 66), ('lk_white', 23940, 70), ('lk_cottage', 23905, 64), ('lk_terrace', 24044, 70), ('lk_slate', 24080, 84), ('lk_white', 24050, 104), ('lk_cottage', 23990, 98), ('lk_farm', 23890, 108), ('lk_bankbarn', 23860, 98), ('lk_shop', 24118, 66)]      # Boot beyond the railway: metre, metres right of the road to its front


def lanes():
    "the ways of the village: ([places on the plan], how wide)"
    G = lambda *q: [way.plan(m, l) for m, l in q]; return [(G((24128, 8), (24126, 24), (24122, 40), (24112, 55), (24080, 56), (24040, 55), (23990, 55), (23940, 57), (23880, 58), (23800, 66)), 4.2), (G((24098, 56), (24100, 80), (24086, 97), (24040, 99), (23990, 92), (23930, 96), (23880, 90)), 3.4)]


def gardens():
    "a low wall round each house's own ground, open towards the lane"
    out = []
    for a, m, l in HOUSES:
        if a in ('lk_bankbarn', 'lk_farm', 'lk_inn', 'lk_terrace'): continue
        w = 15 if a == 'lk_church' else 10.5; out += [[way.plan(m - 1.6, l - 4.5), way.plan(m - w, l - 4.5), way.plan(m - w, l + 15), way.plan(m + w, l + 15), way.plan(m + w, l - 4.5), way.plan(m + 1.6, l - 4.5)]]
    return out


def meadows():
    """the walls between the fields of Boot, as lines on the plan: a fan of long walls that run away from the finish and cross walls between them"""
    X, Z = way.plan(way.END); G = lambda deg, d: (X + d * math.sin(math.radians(deg)), Z - d * math.cos(math.radians(deg)))
    long_ = [(22, 60, 430), (38, 88, 520), (50, 175, 560), (61, 190, 600)]; W = [[G(b + 1.6 * math.sin(d / 70 + b), d) for d in range(a, e, 24)] for b, a, e in long_]
    return W + [[G(b, d + 14 * math.sin(b / 5 + d)) for b in range(p, q + 1, 4)] for p, q, d in ((22, 50, 172), (38, 66, 285), (22, 38, 300), (38, 61, 420), (18, 40, 88))] + gardens()


def apply(S, api):
    T = walls.kit(S); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); P = S['place']; S['kits'].append('models/hardknott/second.json'); S['kits'] = ['models/hardknott/blocks.json' if k == 'models/britain/rocks.json' else k for k in S['kits']]; R = random.Random(28); reach = S['placeReachM']; people = S['roadsidePeople']
    who = lambda m, sd, l0, l1, n, pose, face, **o: people.append({'atM': m, 'side': sd, 'lat': [l0, l1], 'alongM': o.pop('along', 6), 'count': n, 'pose': pose, 'face': face, 'kids': .1, 'look': {'shorts': .1, 'packs': .5, 'caps': .4, 'kids': .1}, **o})
    # ---- the oakwoods: a burner and his smoking mound, a slate quarry with its tips, a fall down the bank dead ahead where the lane turns
    P += [road('hk_burner', CAMP, 'left', 12.5, clearM=8), road('hk_quarry', QUARRY, 'left', 15.5, turn=-26, clearM=16), road('hk_heap', QUARRY - 34, 'left', 30, clearM=16), road('hk_heap', QUARRY + 40, 'left', 34, scale=1.25, clearM=18)]; P += [road('br_rockb', FALL + d, 'right', l, 40 * i, scale=s, clearM=c) for i, (d, l, s, c) in enumerate(((-9, 15, 1.0, 13), (8, 14, 1.3, 13), (-13, 24, .8, 14), (13, 24, 1.1, 14), (-2, 40, .7, 16)))]; reach.update(hk_burner=260, hk_quarry=420, hk_heap=700)
    h = land(); m0 = FALL; K = steep.FORCE; e0 = way.ele(m0); lip = K['lip'] + 1; low = e0 + K['low']; top = e0 + K['high'] + .8; n = 9
    L = [[-9, round(top + 1.0, 2), 1.8], [-1, round(top + .1, 2), 2.4]] + [[round((lip - K['foot']) * ((i + .8 * (i % 2)) / n), 2), round(top + (low - top) * (i + (1 - (i % 2)) * .15) / n, 2), round(2.6 + .32 * i, 2)] for i in range(n + 1)]
    at = list(way.at(m0, lip)); b = round((way.head(m0) - 90) % 360, 1); S['veilWall'] = [{'at': at, 'bearing': b, 'line': L, 'beds': 11, 'bankM': 40, 'jointM': 6, 'deepM': 2.6, 'color': '#2c3233', 'color2': '#596060', 'fine': 4, 'full': .72, 'seed': 21, 'phone': .3}]
    S['stepFalls'] = [{'name': 'Colwith Force', 'at': at, 'bearing': b, 'rock': False, 'line': [[19, round(low + .5, 2), 4.6, 6, 6, 0], [22, round(low + .35, 2), 4.6, 6, 6, 0], [24.5, round(low + .15, 2), 3.6, 5, 5, 0], [28, round(low - .3, 2), 1.8, 3, 3, 0]], 'pool': '#2f4038', 'foam': 1, 'foamM': 12, 'seed': 3, 'tuck': True, 'spray': [{'along': 20, 'y': round(low + 1, 1), 'n': 12, 'wide': 9, 'size': 3.4, 'rise': 4.6, 'thick': .13, 'drift': [4, 1], 'rate': .1, 'across': 0}]}]
    who(m0 - 24, 'right', 4.6, 6.5, 4, 'photo', 'away')
    # ---- Cockley Beck: the fold and the bridge, close enough to see the stones
    P.append(pin('hk_fold', *way.plan(16080, 19), way.head(16080) - 90, h(*way.plan(16080, 19)) - .1, clearM=9)); reach['hk_fold'] = 600
    # ---- three old cars: they wait at the foot of the hairpins, set off as he comes, toil up two bends above him, and stand by the road with their bonnets open at the top
    tyre = [['hk_autowheel', z_, .40, x_] for z_ in (-1.28, 1.28) for x_ in (-.68, .68)]; lat = [[17590, -1.75], [17636, -6.6]]
    S['mailCoach'] = [{'asset': a, 'wheels': tyre, 'fromM': 16080, 'toM': 17600, 'climbs': True, 'gloss': 1, 'lat': [[q - g + 0, l] for q, l in lat] if g else lat, 'scale': 1.3, 'keys': [[15000, 16610 - g], [16400, 16612 - g], [16600, 16705 - g], [17440, 17545 - g], [17570, 17660 - g]]} for a, g in (('hk_carred', 0), ('hk_carcream', 17), ('hk_caroscuro', 33))]
    for m in (17622, 17644, 17664): who(m, 'left', 9, 11.5, 3, 'talk', 'around', along=5)
    # ---- the fort, and the cohort that comes out of its gate and down the meadow towards the rider
    P[:] = [q for q in P if q['asset'] != 'hk_fort_arches']; reach.pop('hk_fort_arches', None); F = ground.FORT; i = way.idx(F['m']); P.append(pin('hk_castra', *way.plan(F['m'], F['right'] - 6), way.head(F['m']) + 270, float(way.Y[i]) + F['up'] - .45, clearM=60)); reach['hk_castra'] = 3200
    S['marchingColumn'] = [{'path': [[19360, 58], [19360, 34], [19354, 20], [19340, 12.5], [19300, 10.5], [19200, 10], [19040, 10]], 'count': 54, 'files': 3, 'gapM': 1.55, 'wideM': 1.0, 'atM': 100, 'fromM': 330, 'mps': 1.6, 'gear': 'hk_gear', 'crest': 'hk_crest', 'standard': 'hk_eagle', 'tunic': '#a8321f'}]
    S['roadKit'].setdefault('bare', []).extend([[round(19362 - q * .6 if q < 24 else 19348 - (q - 24) * 1.0, 1), round(50 - q * 1.6 if q < 24 else 10.6, 1), 2.6] for q in range(0, 330, 4)])      # (where they have marched since)
    # ---- Eskdale: the little railway, its engine shed, the station at Boot
    Q, Y, s = rail(); on = lambda m: s[min(len(s) - 1, max(0, round((m - RAIL[0]) / 6)))]; stop = on(HALT + 12); J = lambda m: min(len(Q) - 1, max(0, round((m - RAIL[0]) / 6)))
    S['linesideTrain'] = {'fromM': RAIL[0], 'toM': RAIL[1], 'side': 'right', 'lat': RAIL_LAT, 'path': [[*way.latlon(x, z), round(y, 2)] for (x, z), y in zip(Q, Y)], 'keep': [[22560, 96], [22780, 104], [22980, on(23060)], [23300, on(23372)], [23700, on(23750)], [23980, on(24010)], [24080, on(24074)], [24190, stop], [24400, stop]], 'setOutM': 22760, 'standM': 22600, 'leaveM': 24900, 'leadM': 0, 'maxMps': 15,
                          'cars': [['hk_loco', 9.6], ['hk_tender', 4.9], ['hk_coach', 11.4], ['hk_coach', 11.4], ['hk_coach', 11.4]], 'chimney': [0, 4.35, -3.55], 'rods': ['hk_rods', .24, .54], 'gaugeM': 1.1, 'smoke': '#f1f1ee', 'slope': '#4a5226', 'bed': '#85827a', 'sleeper': '#54422f', 'rail': '#a8a49c'}
    (x0, z0), (x1, z1) = Q[-3], Q[-1]; P.append(pin('hk_buffer', x1, z1, math.degrees(math.atan2(x1 - x0, -(z1 - z0))) + 180, Y[-1] + .1)); reach['hk_buffer'] = 500
    j = J(HALT); (x0, z0), (x1, z1) = Q[j - 2], Q[j + 2]; b = math.degrees(math.atan2(x1 - x0, -(z1 - z0))); n = (-(z1 - z0), x1 - x0); d = math.hypot(*n); P.append(pin('hk_station', Q[j][0] + n[0] / d * 4.7, Q[j][1] + n[1] / d * 4.7, b - 90, Y[j] + .30, clearM=22)); reach['hk_station'] = 1500
    # nothing stands on the line or before the view: barns, church and sheep of the first round make room
    H = S['homes']; H['place'] = [q for q in H['place'] if not (q['side'] == 'right' and RAIL[0] - 40 < q['atM'] < 24200)]; T[:] = [q for q in T if not (q.get('atM') and RAIL[0] - 10 < q['atM'] < 24200 and q['side'] == 'right' and q['lat'] > 9)]
    hs = lambda a, m, sd, o, **k: {'asset': a, 'atM': m, 'side': sd, 'offM': o, **k}; H['place'] += [hs(a, m, 'right', o) for a, m, o in HOUSES]
    # the view from the finish: Boot's meadows and walls, the station below, the Scafells on the left, on the right the Hardknott with its road
    X, Z = way.plan(way.END); P.append({**pin('hk_meadow', X, Z, 0, 60, clearM=0), 'rot': 0}); reach['hk_meadow'] = 1400; b = math.radians(79); P.append(pin('hk_vista', X + 2350 * math.sin(b), Z - 2350 * math.cos(b), 79 + 180, 128, scale=4, clearM=0, rideM=[23840, 24300])); reach['hk_vista'] = 9000

    for d, g in ((46, 52), (58, 44), (64, 57), (78, 49), (84, 40), (98, 55), (112, 47), (126, 58), (150, 55), (150, 42), (205, 54), (222, 46), (240, 57)): g = math.radians(g + R.uniform(-1, 1)); x, z = X + d * math.sin(g), Z - d * math.cos(g); P.append(pin('hk_hay', x, z, R.randrange(360), h(x, z) - .1, scale=round(R.uniform(.9, 1.15), 2)))
    # Eskdale's show, the last Saturday of September: tents, sheep in pens, a flag, everybody there; hay still out beside it
    for m, l, tn, sc in ((21530, 21, -8, 1), (21566, 26, 4, 1), (21628, 21, 10, 1.1)): P.append(road('hk_marquee', m, 'left', l, tn, scale=sc, clearM=11))
    reach['hk_marquee'] = 900
    for i in range(7):
        x0 = 21580 + i * 4.9
        for k in range(2): it('br_hurdle', x0 + 1.2 + 2.4 * k, 'left', 8.6, foot=False); it('br_hurdle', x0 + 1.2 + 2.4 * k, 'left', 13.4, foot=False)
        for k in range(2): it('br_hurdle', x0, 'left', 9.8 + 2.4 * k, face='along', foot=False)
        for k in range(4): it(('br_ewea', 'br_eweb', 'br_ewed', 'br_lamba')[(k + i) % 4], round(x0 + R.uniform(1., 3.9), 1), 'left', round(R.uniform(9.4, 12.6), 1), rot=R.randrange(360), scale=1.08)
    for m, l0, l1, n, ps, al in ((21530, 11, 15, 9, 'talk', 16), (21562, 13, 18, 8, 'talk', 14), (21598, 15, 17.5, 10, 'talk', 30), (21628, 11, 15, 9, 'talk', 14), (21606, 5.4, 7.4, 8, 'cheer', 26)): who(m, 'left', l0, l1, n, ps, 'road' if ps == 'cheer' else 'around', along=al)
    for m, l in ((21420, -17), (21452, -24), (21482, -15), (21690, -17), (21720, -26), (21752, -15), (21790, -22), (21836, -14)): P.append(road('hk_hay', m, 'left', -l, R.randrange(360), scale=round(R.uniform(.9, 1.15), 2)))
    reach['hk_hay'] = 700
    for k in range(44): d, g = R.uniform(60, 330), math.radians(R.uniform(26, 62)); la, lo = way.latlon(X + d * math.sin(g), Z - d * math.cos(g)); T.append({'asset': ('br_ewea', 'br_eweb', 'br_ewed', 'br_lamba')[k % 4], 'll': [round(float(la), 7), round(float(lo), 7)], 'yaw': R.randrange(360), 'scale': 1.25})
    for q in P: q['asset'] = q['asset'].replace('br_crag', 'hk_crag').replace('br_rock', 'hk_rock')      # (the same stones without their holes: blocks.py)
