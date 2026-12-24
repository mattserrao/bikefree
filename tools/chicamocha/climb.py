"""The road from the bridge to the plateau, one event after another: the gorge, the stacked bends among red pillars, the hermitage on its rock, the rock gate, the rim with its look-outs, the paragliders' launch over the great canyon."""
import json, math, os
from chicamocha import way
from chicamocha.ground import course

HOUSES = [(1250, 'left', 'co_tapia'), (4040, 'left', 'co_tapiab'), (5830, 'right', 'co_tapiab'), (7020, 'left', 'co_tapia'), (11090, 'right', 'co_tapiab'), (3520, 'left', 'co_tapia'), (14180, 'right', 'co_tapia'), (16810, 'right', 'co_tapiab'), (18560, 'right', 'co_tapia')]
GATE = 11640
LETTERS = -32      # (turned to meet the rider)
LOOK, EDGE = 15190, 17255      # the look-out with the canyon's name, the bare one over the great canyon


def apply(S, api):
    put, pinned, row, up = api['put'], api['pinned'], api['row'], api['up']; P = S['place']; MIR, PIC, PAN = api['MIR'], api['PIC'], api['PAN']
    T = lambda name, spots, **o: P.extend(put(name, m, sd, l, **{'clearM': 3, 'keep': True, **o}) for m, sd, l in spots)
    # the clay houses stood in the slope or hung over the drop: now each has a level yard of its own (tools/chicamocha/ground.py PADS), as have the inn and the look-out's kitchen
    P[:] = [p for p in P if not (p['asset'] in ('co_tapia', 'co_tapiab', 'co_parador') and p.get('atM', 0) < 19000) and p['asset'] != 'co_pena' and not (p['asset'] in ('co_fruta', 'co_toro') and p.get('atM') in (MIR + 40, MIR - 40)) and not (p['asset'] == 'co_renault' and abs(p.get('atM', 0) - MIR) < 60)]
    for k, (m, sd, a) in enumerate(HOUSES):
        P.append(put(a, m, sd, 18, clearM=8, keep=True)); q = 1 if k % 2 else -1
        T('ch_fique', ((m + 5 * q, sd, 12.2),), clearM=1); k % 2 or T('co_cabras', ((m - 8 * q, sd, 13),), clearM=0, rot=70 * k); T('as_moto', ((m + 9 * q, sd, 10.5),), clearM=1, rot=40)
    T('co_parador', ((9700, 'right', 17), (LOOK, 'right', 18.5)), clearM=10)
    # the goats in flocks of one model each (one by one they were 150 draws)
    G = {}
    for p in [p for p in P if p['asset'] == 'co_cabra']: G.setdefault((round(p['atM'] / 60), p['side']), []).append(p)
    P[:] = [p for p in P if p['asset'] != 'co_cabra'] + [put('co_cabras', round(sum(q['atM'] for q in g) / len(g), 1), sd, round(sum(q['lateralM'] for q in g) / len(g), 1), rot=k * 53 % 360, clearM=0, keep=True) for k, ((_, sd), g) in enumerate(sorted(G.items()))]
    # km 7.3–9: pillars of red earth between the bends
    for k, (m, sd, l, a, sc) in enumerate(((7330, 'right', 15, 0, 1.1), (7345, 'right', 22, 2, 1), (7760, 'left', 14, 1, 1.2), (8130, 'right', 14, 2, .95), (8142, 'right', 20, 0, 1), (8118, 'right', 24, 1, 1.1), (8470, 'left', 15, 0, 1.25), (8700, 'left', 15, 2, 1.0), (8714, 'left', 21, 1, 1.2), (8905, 'right', 15, 0, 1.1), (6330, 'right', 16, 1, 1.1), (6345, 'right', 21, 0, 1.1), (10460, 'right', 15, 2, 1), (10476, 'right', 21, 1, 1.2), (12330, 'right', 16, 0, 1.2), (12346, 'right', 22, 2, .95), (3210, 'left', 16, 1, 1.2), (3224, 'left', 22, 2, .9), (16060, 'right', 17, 0, 1.15), (16076, 'right', 23, 2, .95), (19330, 'right', 17, 1, 1.2))): P.append(put(f'ch_hoodoo{a}', m, sd, l, rot=k * 47 % 360, scale=sc, clearM=4, keep=True))
    P.append({**next(p for p in P if p['asset'] == 'ch_hoodoo0' and p['atM'] == 7330), 'asset': 'ch_chivo'})      # (one goat got to the top)
    # km 2.64: a tile works in the gorge; on the plateau three farms on terraces, each with its beasts, its harvest and its people
    P += [put('co_tejar', 2640, 'left', 19, clearM=9, keep=True)]; T('ch_fique', ((2629, 'left', 11), (2631, 'left', 12.4)), clearM=1); T('co_camioneta', ((2654, 'left', 11.5),), rot=75, clearM=2)
    for m, sd, a in ((21330, 'left', 'co_tapiac'), (22150, 'left', 'co_tapiab'), (23200, 'right', 'co_tapiac')):
        P += [put(a, m + 30, sd, 24, clearM=12, keep=True), put('co_vacas', m - 34, sd, 24, clearM=4, keep=True)]; T('ch_toldo0', ((m + 9, sd, 12),)); T('ch_fique', ((m + 4, sd, 11.5), (m + 5.4, sd, 12.6), (m + 13.6, sd, 11.7)), clearM=1); T('co_camioneta', ((m - 3, sd, 12.5),), rot=70, clearM=2)
    # km 9.98: the hermitage, white on a prow of rock, seen from three kilometres of road
    P += [put('ch_ermita', 9985, 'left', 25, clearM=9, keep=True)]; T('as_moto', ((9973, 'left', 9.5), (9975.5, 'left', 9.8)), clearM=1, rot=60); T('ch_murete', tuple((9985 + u, 'left', 34.5) for u in (-9, -3, 3, 9)), clearM=0)
    # km 11.64: the gate, two walls of rock with the road between them
    P += [put('ch_hoodoo3', GATE, 'left', 12.6, clearM=6, keep=True), put('ch_hoodoo4', GATE + 5, 'right', 12.8, clearM=6, keep=True), put('ch_hoodoo4', GATE + 22, 'left', 15.5, scale=.7, clearM=5, keep=True)]
    # km 11.3: a small stand on the outside of the bend, its bus
    T('ch_toldo0', ((11296, 'left', 12),)); T('ch_toldo2', ((11302, 'left', 12),)); P.append(put('co_chiva', 11284, 'left', 10.2, facing='along', clearM=4, keep=True))
    # km 15.2: the look-out, the canyon's name, tables, stands
    P += [put('ch_letras', LOOK + 2, 'left', 16, rot=LETTERS, scale=1.25, clearM=8, keep=True)]; T('ch_murete', tuple((LOOK + u, 'left', 17.6) for u in (-21, -15, -9, 9, 15, 21)), clearM=0); T('ch_toldo1', ((LOOK + 25, 'right', 11.5),)); T('ch_toldo2', ((LOOK + 30.5, 'right', 11.5),)); T('ch_toldo0', ((LOOK - 25, 'right', 11.5),)); T('co_renault', ((LOOK - 14, 'right', 9.2), (LOOK - 18, 'right', 9.2)), rot=8); T('co_bandera', ((LOOK + 24, 'left', 11),), clearM=1)
    # km 17.3: a bare wall at the edge, nothing else
    T('ch_murete', tuple((EDGE + u, 'left', 15.4) for u in (-15, -9, -3, 3, 9, 15)), clearM=0)
    # km 18.76: where the paragliders start
    P += [put('ch_vela0', 18750, 'left', 25, rot=180, clearM=5, keep=True), put('ch_vela1', 18768, 'left', 23, rot=168, clearM=5, keep=True)]; T('ch_manga', ((18782, 'left', 27),), clearM=1); T('ch_toldo1', ((18738, 'left', 12),)); T('co_camioneta', ((18776, 'left', 10.5),), rot=80, clearM=2)
    M = S['life'].setdefault('movers', []); over = lambda m, l: [round(v, 6) for v in way.at(m, l)]
    for m, l, h, n, r in ((17260, -150, 1530, 4, (34, 62)), (18470, -140, 1610, 4, (34, 62))): M.append({'kind': 'gliders', 'kit': 'mv_paraglider', 'label': 'paragliders over the great canyon', 'center': over(m, l), 'altAbs': h, 'count': n, 'alt': [-22, 34], 'r': list(r), 'spread': 34, 'speed': 9, 'bob': 12, 'bank': .3, 'scale': 1.5, 'when': 'day'})
    for m, l, h, n in ((9600, -74, 1093, 3), (14720, -80, 1374, 3), (17080, -78, 1520, 4), (17950, -76, 1572, 3), (18560, -78, 1608, 3)): M.append({'kind': 'gliders', 'kit': 'mv_condor', 'label': 'condors level with the road', 'center': over(m, l), 'altAbs': h, 'count': n, 'alt': [-3, 12], 'r': [18, 32], 'spread': 14, 'speed': 9, 'bob': 3, 'bank': .3, 'scale': 1.9, 'when': 'day'})
    # far below, for scale: the river's trees, hamlets on its banks
    C, lev, at = course(); near = lambda m: min(range(2, len(C) - 2), key=lambda k: math.dist(C[k], way.xy(m)))
    def bank(k, off, a, **o): dx, dy = C[k + 1][0] - C[k - 1][0], C[k + 1][1] - C[k - 1][1]; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n; P.append(pinned(a, *way.geo(C[k][0] + dy * off, C[k][1] - dx * off), math.degrees(math.atan2(dx, dy)) + 90, clearM=0, **o))
    seen = {}
    for m, a, b in ((1000, -14, 16), (4550, -24, 22), (9600, -22, 22), (14650, -42, 44), (17150, -46, 46)):
        for j, k in enumerate(range(near(m) + a, near(m) + b, 9)):
            if any(abs(k - q) < 7 for q in seen) or min(math.dist(C[k], xy) for xy in way.XY) < 130: continue
            seen[k] = 1
            for sd in ((1,), (-1,), (1, -1))[j % 3]: bank(k, sd * (62 + 9 * (j % 2)), 'ch_alameda')
    for m, dk, off in ((1000, 13, 120), (4550, 5, 150), (9600, -6, -130), (14650, 9, 130), (14650, -22, 150), (17150, 3, -140), (17150, 24, 140), (17150, -26, -150)): bank(near(m) + dk, off, 'ch_caserio', scale=1.25)
    # dry washes on the canyon's floor, down to the river
    S['dryCreeks'] = [{'atM': m, 'widthM': w, 'reachM': b, 'bends': [[26, 74, m % 6], [8, 23, 1]], 'color': '#d2a37c', 'edge': '#9a5a3e', 'roadM': a, 'turn': t, 'sides': [sd], 'stepM': 8, 'liftM': .5} for m, w, a, b, t, sd in ((4560, 15, 215, 372, 14, 1), (3560, 14, 260, 560, -12, 1), (14650, 22, 930, 1190, 9, -1), (17120, 24, 1010, 1310, -10, -1))]
    # the plateau's walls and hedges only where the ground lets them stand, fields on the level pieces, two farms
    G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'level.json'))); on = lambda p, r=3: any(a + r <= p['atM'] <= b - r for a, b in G['level'][p['side']])
    P[:] = [p for p in P if p['asset'] not in ('co_muropiedra', 'co_cercaviva') or (on(p) and (p['side'] == 'right' or p['atM'] > 21000))]
    S.setdefault('homes', {'set': 'santander', 'map': True, 'seed': 1024})['fields'] = [{'fromM': a + 8, 'toM': b - 8, 'side': sd, 'offM': [12, 40]} for sd in ('left', 'right') for a, b in G['flat'][sd]]
    # the wires on the hill's side of the road, the rows of cactus only there too, wide lanes for the views
    S['poles']['side'] = 'right'; S['poles']['gaps'] = [[way.ridden(v) for v in g] for g in ([880, 1130], [2250, 2680], [4300, 4760], [5250, 5760], [9280, 9780], [14380, 14980], [15060, 15260], [16600, 17420], [18380, 18900])]; S['treeTileM'] = 1400; S['treeRows'] = [q for q in S['treeRows'] if q['fromM'] not in (900, 8950, 13930)] + [{**row(a, b, 8.6, 'both', k, e, scale=c), 'latToM': t} for a, b, k, e, t, c in ((1120, 3150, ('cardon0', 'cardon1'), 11, 46, 1.15), (3200, 5150, ('trupillo0', 'trupillo1'), 24, 52, 1.1), (5450, 7250, ('guayacan0', 'cardon0'), 30, 48, .8), (7300, 8950, ('cardon0', 'trupillo0'), 19, 44, 1))] + [{**row(a, b, 8.8, 'right', ('cardon0', 'trupillo0'), e), 'latToM': 40} for a, b, e in ((9050, 12900, 26), (13930, 19400, 34))]
    S['viewLanes'] = [{'fromM': 1500, 'toM': 20400, 'widthM': 34}, {'fromM': 16500, 'toM': 18900, 'widthM': 60}, {'fromM': 19560, 'toM': 20200, 'widthM': 240}]      # (km 19.6: the trees on the steep hill hung there without a foot)
    # people: at the houses, the hermitage, the stands, the look-outs, the launch
    Q = S.setdefault('roadsidePeople', []); q = lambda m, sd, lat, n, pose='talk', face='around', along=3, **o: Q.append({'atM': m, 'side': sd, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, **o})
    for k, (m, sd, _) in enumerate(HOUSES): q(m - 3, sd, [10.5, 12.5], 2 + k % 2, 'mixed', 'road')
    q(9985, 'left', [10, 15], 7, 'mixed', 'around', 6); q(9700, 'right', [9.5, 11.5], 6, 'mixed', 'road', 8); q(11299, 'left', [8, 9.6], 5, 'mixed', 'around', 5); q(LOOK, 'left', [9.5, 12.4], 9, 'cheer', 'away', 11); q(LOOK + 27, 'right', [8.2, 9.6], 5, 'talk'); q(LOOK - 25, 'right', [8.2, 9.6], 3, 'talk'); q(EDGE, 'left', [10.8, 13.6], 7, 'mixed', 'away', 11); q(18758, 'left', [14, 20], 8, 'mixed', 'around', 10); q(18740, 'left', [8.6, 9.8], 3, 'talk')
    q(2636, 'left', [10, 13], 4, 'mixed', 'around', 5)
    for m, sd in ((21330, 'left'), (22150, 'left'), (23200, 'right')): q(m + 8, sd, [8.6, 10], 4, 'mixed', 'around', 4); q(m + 26, sd, [14, 17], 3, 'talk')
    for m, sd in ((760, 'left'), (3000, up(3000)), (6580, up(6580))): q(m, sd, [7, 8], 3, 'talk')
