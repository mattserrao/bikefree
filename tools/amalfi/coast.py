"""The edge over the sea: the ledge the road is cut into and one wall along it, the bridge and the two tunnels, the towns on their slopes, the watchtowers, the Fiordo di Furore and its contest."""
import json, math, os
from . import ground, way as W
HERE = os.path.dirname(os.path.abspath(__file__)); AT = json.load(open(os.path.join(HERE, 'towns-at.json'))); LAND = json.load(open(os.path.join(HERE, 'land.json')))      # (land.json: what ground.py found beside the road)
B = ground.BRIDGE


def apply(S, api):
    put, pinned = api['put'], api['pinned']; P = S['place']
    S['ledge'] = [{'fromM': a, 'toM': b, 'benchM': 5.4, 'wall': 1.9, 'wallM': 9, 'drop': 2.2, 'dropM': 60} for a, b, _ in ground.CLIFFS]
    S['bridges'] = [{'fromM': 10484, 'toM': 10552, 'name': 'Fiordo di Furore'}] + S['bridges'][1:]
    S['mountainRoad']['tunnels'] = [{'name': n, 'fromM': a, 'toM': b, 'hewn': {'lampM': 17, 'frame': '#a89d88', 'rock': '#7d7361'}, 'rock': ['#9a8c72', '#a5977d', '#8d8068'], 'turf': ['#8d8068', '#9a8c72', '#948668']} for n, (a, b) in zip(('Capo Vettica', 'Galleria di Furore'), ground.TUNNELS)]
    # one stone wall along every drop, unbroken
    gaps = [{'fromM': 0, 'toM': W.END, 'side': -1}]; at = 0
    for a, b in LAND['drop']: gaps.append({'fromM': at, 'toM': a, 'side': 1}); at = b
    gaps.append({'fromM': at, 'toM': W.END, 'side': 1}); old = S['mountainRoad']['guardwalls']
    S['mountainRoad']['guardwalls'] = [{'fromM': 0, 'toM': W.END, 'dropM': -99, 'segmentM': 2.6, 'openingM': .015, 'gaps': gaps}, {**old[-1], 'openAtBuildingsM': 9}]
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
                           {'atM': B - 14, 'side': 'left', 'lat': [4.5, 5.0], 'alongM': 10, 'count': 9, 'pose': 'cheer', 'face': 'away', 'roadYM': .12}, {'atM': B + 14, 'side': 'left', 'lat': [4.5, 5.0], 'alongM': 8, 'count': 7, 'pose': 'cheer', 'face': 'away', 'roadYM': .12},
                           {'atM': B, 'side': 'right', 'lat': [4.5, 5.0], 'alongM': 24, 'count': 16, 'pose': 'cheer', 'face': 'road', 'roadYM': .12}]
    boat = lambda a, la, lo, hd, k=1., **o: {'asset': a, 'kind': 'boat', 'lat': round(la, 6), 'lon': round(lo, 6), 'headDeg': round(hd) % 360, 'heaveM': .14, 'pitchDeg': 1.6, 'rollDeg': 3, 'everyS': 4.8, 'phase': round((la * 9973 + lo * 7919) % 1, 2), 'scale': k, **o}
    S['afloat'] = [boat('it_gozzo', *spot(t, o), hd, 1.15) for t, o, hd in ((34, -5, 200), (36, 5, 160), (-14, -9, 20), (-34, 12, 320), (-52, -10, 60), (-66, 16, 10))] + [boat('it_gozzo', *W.at(m, r), hd, 1.25) for m, r, hd in ((640, 210, 90), (700, 240, 40), (760, 205, 300), (820, 250, 10), (880, 215, 200), (960, 190, 80), (1500, 120, 60), (2160, 150, 200), (8520, 100, 30), (8600, 130, 300), (11820, 110, 80))]
    # the regatta of the old republics off Amalfi: four gigs in a line, rowing east with the rider
    S['afloat'] += [boat('am_gig_boat', *W.at(16160 + 26 * i, 118 + 15 * i), 62, 1.5, goM=34, phase=.08 * i) for i in range(4)]
