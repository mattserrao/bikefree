"""The edge over the sea: the ledge the road is cut into and one wall along it, the bridge and the two tunnels, the towns on their slopes, the watchtowers, the Fiordo di Furore and its contest."""
import json, math, os
from . import ground, way as W
HERE = os.path.dirname(os.path.abspath(__file__)); AT = json.load(open(os.path.join(HERE, 'towns-at.json'))); LAND = json.load(open(os.path.join(HERE, 'land.json')))      # (land.json: what ground.py found beside the road)
B = ground.BRIDGE; VILLE = ('am_villa', 'am_villa_rosa', 'am_villa_blu', 'am_villa_terra')


def put_villas(S, api, spans, sides, keepOff=()):
    """Houses let into the bank along the climb, on whichever side it rises."""
    from .villages import ground_at; put = api['put']; bend = lambda m, d=13: abs((W.head(m + d) - W.head(m - d) + 180) % 360 - 180); n = 1
    for a, b, gap in spans:
        last = a - gap
        for m in range(a, b, 10):
            if m - last < gap or bend(m) > 9 or bend(m, 24) > 26 or any(a - 22 < m < a + 12 * k + 10 for a, k, _ in keepOff): continue
            for sd in ('left', 'right'):
                if min(ground_at(q, sd, 9) for q in (m - 10, m, m + 10)) > 2 and all(W.near(*W.at(q, (l if sd == 'right' else -l)))[0][0] > l - 1.5 for q in (m - 12, m, m + 12) for l in (9, 15, 20)):
                    S['place'].append(put(VILLE[(n * 3 + 1) % 4], m, sd, 7.6, roadYM=0, keep=True, overRoad=True)); n += 1; last = m; break


def apply(S, api):
    put, pinned = api['put'], api['pinned']; P = S['place']
    S['ledge'] = [{'fromM': a, 'toM': b, 'benchM': 5.8, 'wall': 0 if a < 600 else 1.5, 'wallM': 0 if a < 600 else 9, 'drop': 2.2, 'dropM': 60} for a, b, _ in ground.CLIFFS]
    S['bridges'] = [{'fromM': 10484, 'toM': 10552, 'name': 'Fiordo di Furore'}] + S['bridges'][1:]
    S['mountainRoad']['tunnels'] = [{'name': n, 'fromM': a, 'toM': b, 'hewn': {'lampM': 17, 'glow': .6, 'frame': '#a89d88', 'rock': '#7d7361'}, 'rock': ['#9a8c72', '#a5977d', '#8d8068'], 'turf': ['#8d8068', '#9a8c72', '#948668']} for n, (a, b) in zip(('Capo Vettica', 'Galleria di Furore'), ground.TUNNELS)]
    why = 'a road cut into a sea cliff: rock straight up from its inner edge, or a house let into it, and a drop off its outer one are what this road is (scene "ledge"); no ground comes through the road (road-buried: none)'
    S['qcAccept'] = S['qcAccept'] + [{'check': c, 'fromM': a, 'toM': b, 'why': why} for a, b in ((580, 6100), (6560, 16150), (17900, 22700)) for c in ('verge-wall', 'verge-step', 'mesh-coarse')]
    # one stone wall along every drop, unbroken
    gaps = [{'fromM': 0, 'toM': W.END, 'side': -1}]; at = 0
    for a, b in [*(q for q in LAND['drop'] if q[0] < 16870), [16880, 17492]]: gaps.append({'fromM': at, 'toM': a, 'side': 1}); at = b
    gaps.append({'fromM': at, 'toM': W.END, 'side': 1}); old = S['mountainRoad']['guardwalls']
    S['mountainRoad']['guardwalls'] = [{'fromM': 0, 'toM': W.END, 'dropM': -99, 'segmentM': 2.6, 'openingM': .015, 'gaps': gaps}, {**old[-1], 'openAtBuildingsM': 9, 'segmentM': 2.6, 'openingM': .015, 'hairpins': False, 'minRunM': 16}]; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#c0b193', 'courses': True, 'skip': [[0, 17880]]}
    S['kits'] = S['kits'] + ['models/amalfi/towns.json', 'models/amalfi/costiera.json']
    P += [pinned(f'am_{n}', la, lo, 0, yAbs=0, keep=True) for n, (la, lo) in AT.items()]; S['placeReachM'] = {**S.get('placeReachM', {}), 'am_positano': 9000, 'am_amalfi': 9000, 'am_ravello': 9000, 'am_torre': 3500, 'am_monazzeni_boathouse': 900, 'am_trampolino_pier': 900}
    P += [pinned('am_torre', *W.at(m, r), W.head(m) + 20, yAbs=round(W.ele(m) + up, 1), keep=True) for m, r, up, _ in ground.KNOBS]
    S['sights'] = [{'name': 'Positano', 'lat': 40.6300, 'lon': 14.4850, 'wideM': 700, 'heightM': 60}, {'name': 'The Fiordo di Furore', 'lat': W.at(B)[0], 'lon': W.at(B)[1], 'wideM': 110, 'heightM': 60, 'minDeg': 4},
                   {'name': 'Amalfi', 'lat': 40.6343, 'lon': 14.6027, 'wideM': 500, 'heightM': 80}, {'name': 'Ravello on its ridge', 'lat': 40.6440, 'lon': 14.6108, 'wideM': 400, 'heightM': 60}]
    S['viewLanes'] = [{'fromM': 420, 'toM': 720, 'widthM': 70}, {'fromM': 3640, 'toM': 3840, 'widthM': 90}, {'fromM': 5600, 'toM': 5880, 'widthM': 110}, {'fromM': 6700, 'toM': 7260, 'widthM': 60}, {'fromM': 8140, 'toM': 8480, 'widthM': 60}, {'fromM': 10380, 'toM': 10570, 'widthM': 60}, {'fromM': 12640, 'toM': 13760, 'widthM': 60}, {'fromM': 15200, 'toM': 16560, 'widthM': 40}]

    # ---- the fjord: the contest's platform on the bridge, the divers, the beach and the fishermen's houses
    g = ground.gorge()
    def spot(t, o=0.):      # t metres inland of the bridge along the fjord, o metres to its right
        i = min(range(len(g) - 1), key=lambda i: abs(g[i][2] - t)); dx, dy = (g[i + 1][:2] - g[i][:2]) / 4; return round(40.63 + (g[i][1] - dx * o) / W.R, 7), round(14.55 + (g[i][0] + dy * o) / W.KX, 7)
    S['viewLanes'] += [{'lat': spot(t)[0], 'lon': spot(t)[1], 'widthM': 34} for t in (20, 60, 90)]
    inland = (W.head(B) - 90) % 360
    P.append(put('am_trampolino_pier', B, 'left', 5.8, rot=180, roadYM=.1, overRoad=True, keep=True))
    S['cliffDivers'] = [{'atM': B, 'right': -8.2, 'upM': 3.3, 'headDeg': round(inland, 1), 'waterY': 0, 'everyS': 10.5, 'phase': round(i / 3, 2), 'outM': 6.5 + i, 'scale': 1.3} for i in range(3)]
    P.append(pinned('am_monazzeni_boathouse', *spot(86), (inland + 180) % 360, yAbs=3.0, keep=True))
    S['roadsidePeople'] = [{'atM': B, 'side': 'left', 'lat': [46, 58], 'alongM': 10, 'count': 34, 'pose': 'cheer', 'face': 'road', 'look': {'shorts': .9}, 'note': 'the beach of the fjord'}, {'atM': B, 'side': 'left', 'lat': [59, 70], 'alongM': 9, 'count': 16, 'pose': 'sit', 'face': 'road', 'note': 'behind them'},
                           {'atM': B - 14, 'side': 'left', 'lat': [4.05, 4.3], 'alongM': 10, 'count': 9, 'pose': 'cheer', 'face': 'away', 'roadYM': .12}, {'atM': B + 14, 'side': 'left', 'lat': [4.05, 4.3], 'alongM': 8, 'count': 7, 'pose': 'cheer', 'face': 'away', 'roadYM': .12},
                           {'atM': B, 'side': 'right', 'lat': [4.05, 4.3], 'alongM': 24, 'count': 16, 'pose': 'cheer', 'face': 'road', 'roadYM': .12}]
    S['roadsidePeople'] += [{'atM': m, 'side': 'left', 'lat': [4.7, 5.2], 'alongM': 11, 'count': 8, 'pose': 'cheer', 'face': 'road', 'roadYM': .06, 'note': 'they announce it round the last bend'} for m in (10388, 10412, 10436, 10460)]
    P += [put('am_bandiere', m, 'left', 5.5, roadYM=0, keep=True, overRoad=True) for m in range(10372, 10476, 13)] + [put('am_bandiere', m, 'right', 5.6, roadYM=0, keep=True, overRoad=True) for m in range(10378, 10476, 13)]
    boat = lambda a, la, lo, hd, k=1., **o: {'asset': a, 'kind': 'boat', 'lat': round(la, 6), 'lon': round(lo, 6), 'headDeg': round(hd) % 360, 'heaveM': .14, 'pitchDeg': 1.6, 'rollDeg': 3, 'everyS': 4.8, 'phase': round((la * 9973 + lo * 7919) % 1, 2), 'scale': k, **o}
    S['afloat'] = [boat('it_gozzo', *spot(t, o), hd, 1.15) for t, o, hd in ((34, -5, 200), (36, 5, 160), (-14, -9, 20), (-34, 12, 320), (-52, -10, 60), (-66, 16, 10))] + [boat('it_gozzo', *W.at(m, r), hd, 1.25) for m, r, hd in ((640, 210, 90), (700, 240, 40), (760, 205, 300), (820, 250, 10), (880, 215, 200), (960, 190, 80), (1500, 120, 60), (2160, 150, 200), (8520, 100, 30), (8600, 130, 300), (11820, 110, 80))]
    # the regatta of the old republics off Amalfi: four gigs in a line, rowing east with the rider
    S['afloat'] += [boat('am_gig_boat', *W.at(16160 + 26 * i, 118 + 15 * i), 62, 1.5, goM=34, phase=.08 * i) for i in range(4)]
    # ---- between the towns: houses let into the cliff, pines that lean over the wall, flowers down the bank
    bend = lambda m, d=13: abs((W.head(m + d) - W.head(m - d) + 180) % 360 - 180); from .villages import ground_at
    free = lambda m: not any(a - 60 < m < b + 60 for a, b in [*ground.TUNNELS, (10380, 10680), (5640, 5880), (3690, 3830)]); n = 0; last = 0; villas = []
    for m in range(1180, 16020, 10):
        want = 760 if 6600 < m < 9000 else 560
        if m - last < want or 5980 < m < 6700 or 7000 < m < 7990 or not free(m) or bend(m) > 9 or bend(m, 24) > 26 or min(ground_at(q, 'left', 9) for q in (m - 10, m, m + 10)) < 1.5 or not all(W.near(*W.at(q, -l))[0][0] > l - 1.5 for q in (m - 12, m, m + 12) for l in (9, 15, 21)): continue
        P.append(put(VILLE[n % 4], m, 'left', 7.4, roadYM=0, keep=True, overRoad=True)); villas.append(m); n += 1; last = m
    n = 0; last = 0
    for m in range(1130, 16020, 10):      # (the pines stand where the road bends out over the sea: seen against it)
        if m - last < (520 if 6600 < m < 9000 else 300) or 5980 < m < 6700 or 7000 < m < 7990 or not free(m) or ground_at(m, 'right', 9) > -2 or 12640 < m < 13080 or 13380 < m < 13760 or 8180 < m < 8480: continue
        P.append(put('am_pino_tree', m, 'right', 8.6, roadYM=round(max(-4.5, ground_at(m, 'right', 9) * .6), 1), rot=(m * 7) % 360, scale=round(.85 + (m % 70) / 200, 2), keep=True, overRoad=True)); last = m
    last = 0
    for m in range(1100, 15980, 6):
        if m - last < (230 if m < 9000 else 170) or 5980 < m < 6620 or 7000 < m < 7990 or not free(m) or bend(m, 4) > 7 or any(abs(m - v) < 22 for v in villas) or ground_at(m, 'left', 9) < 2.5: continue
        P += [put('am_bouganville', m + 6 * k, 'left', 5.7, roadYM=0, keep=True, overRoad=True) for k in range(2 + (m // 6) % 2)]; last = m
    # what one rides to next, every six hundred metres or so: little bars let into the rock at the bends, shrines, people come out to cheer
    taken = lambda m, r: any(abs(m - v) < r for v in villas); flat = lambda m: bend(m) < 12 and bend(m, 20) < 24 and ground_at(m, 'left', 9) > 1.5 and free(m) and all(W.near(*W.at(q, -l))[0][0] > l - 1.5 for q in (m - 7, m, m + 7) for l in (8, 13)); bars = []
    for want in (1500, 2650, 4450, 5250, 8250, 9400, 11330, 12420, 13560, 14900): m = next((want + d * s for d in range(0, 260, 10) for s in (1, -1) if flat(want + d * s) and not taken(want + d * s, 24)), None); m and bars.append(m)
    P += [put('am_bar', m, 'left', 6.2, roadYM=0, keep=True, overRoad=True) for m in bars]; villas += bars; P += [put(a, m + d, 'left', 5.3, facing='along', rot=r, roadYM=0, keep=True, overRoad=True) for m in bars for a, d, r in (('it_vespa', -7.5, 20), ('it_vespa', -9.2, 14))]
    P += [q for m in (2050, 4800, 8800, 11900, 13050, 15450) for v in [next((m + d * s for d in range(0, 200, 10) for s in (1, -1) if ground_at(m + d * s, 'left', 9) > 2 and free(m + d * s) and not taken(m + d * s, 20)), None)] if v for q in [put('am_edicola', v, 'left', 5.5, roadYM=0, keep=True, overRoad=True)]]
    S['roadsidePeople'] += [{'atM': m, 'side': 'left', 'lat': [4.5, 5.1], 'alongM': 9, 'count': 9, 'pose': 'cheer', 'face': 'road', 'look': {'shorts': .6}, 'roadYM': .05, 'note': 'come out to see the race'} for b in bars for m in (b + 9,)] + [{'atM': m, 'side': 'left', 'lat': [4.5, 5.1], 'alongM': 14, 'count': 11, 'pose': 'cheer', 'face': 'road', 'roadYM': .05, 'note': 'at a bend'} for m in (3240, 5560, 11640, 12960, 13900, 14640, 15760)]
    S['company'] = 5; S['afloat'] += [boat('it_gozzo', *W.at(m + 14 * i, 96 + 23 * ((i * 3) % 4)), 40 + 67 * i, 1.35) for m in (4500, 11400, 13000, 14100, 15300) for i in range(4)]
    S['bars'] = bars
    # the hairpins below Praiano: olives and pines on the open slope
    S['treeRows'] = (S.get('treeRows') or []) + [{'fromM': 7200, 'toM': 7760, 'everyM': 15, 'lateralM': l, 'sides': [sd], 'species': ['olivo0', 'olivo1'], 'scale': 1.05, 'gap': .3} for l, sd in ((10, 'right'), (13, 'left'), (21, 'left'))]
    P += [put('am_pino_tree', m, sd, 9, rot=m % 360, keep=True, overRoad=True) for m, sd in ((7120, 'right'), (7300, 'left'), (7430, 'right'), (7640, 'left')) if abs(ground_at(m, sd, 9)) < 3]
    S['placeReachM'] = {**S['placeReachM'], **{k: 1600 for k in VILLE}, 'am_pino_tree': 1500, 'am_bouganville': 420, 'am_fascia': 460, 'am_muro': 420, 'am_ringhiera': 460, 'am_edicola': 420, 'am_tavoli': 160, 'am_bar': 900, 'am_pergola': 460}
