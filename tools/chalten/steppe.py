"""Km 0–14: the dark steppe, Lago Viedma as the sun comes up (km 3–5), the old ranch at work (km 5.6–7.4), the two rivers of the plain (km 8.6–10.5), the park's gate. Sheep wire in place of white rails, trees bent by the wind, rock the ice wore smooth."""
import os, sys
from chalten import way
FLAG, SCRUB, DEAD, POLE = ('bandera0', 'bandera1'), ('nire0', 'nire1'), ('lengaoro0',), ('alamo0', 'alamo1')
GRAVEL = '#a09684'
trail = lambda m, r, w=1.9: {'fromM': m - w, 'toM': m + w, 'reachM': r, 'color': '#8f7f66', 'pattern': 'plain', 'cellM': .9, 'town': False}
yard = lambda a, b, r, c=GRAVEL: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'gravel', 'mesh': False, 'town': False}


def apply(S, api):
    put, row, things = api['put'], api['row'], api['things']; P = S['place']; W = way()
    # what was there: wire, not white rails; nobody in the way of the lake, the rivers and the valley; no camper vans; the same few models no longer every 300 m
    for p in P:
        if p['asset'] == 'pt_alambrado': p['asset'] = 'ch_alambrado'
        if p['asset'] == 'pt_tranquera': p.update(asset='ch_porton', lateralM=9.4, rot=0)
        if p['asset'] == 'pt_molino': p['asset'] = 'ch_molino'
        if p['asset'] == 'pt_animita': p['lateralM'] = 11.5
    OPEN = ((2920, 5560, 'left'), (4860, 5740, 'right'), (13500, 14250, 'left'), (8560, 9010, 'both'), (9900, 10480, 'both'), (14250, 21100, 'both')); inside = lambda m, sd, Z: any(a < m < b and s in ('both', sd) for a, b, s in Z)
    P[:] = [p for p in P if p.get('atM') is None or not (p['asset'].startswith(('pt_camper', 'pt_refugio')) and not 11200 < p['atM'] < 11400 or p['asset'] in ('pt_mirador', 'pt_tronco') or p['asset'] in ('pt_galpon', 'pt_estancia', 'ch_molino', 'ch_porton', 'pt_lenas', 'pt_mesa') and p['atM'] > 4000 and p['atM'] < 22000
        or p['asset'] in ('pt_animita',) and p['atM'] != 2750 or p['asset'] in ('ch_alambrado', 'pt_ovejas', 'pt_tronco', 'pt_gaucho', 'pt_guanacos', 'pt_piedras') and inside(p['atM'], p['side'], OPEN) or p['asset'] in ('ch_alambrado', 'pt_ovejas', 'pt_tronco', 'pt_gaucho', 'pt_guanacos') and 5600 < p['atM'] < 7450)]
    wire = {(round(p['atM'] / 12), p['side']) for p in P if p['asset'] == 'ch_alambrado'}
    for p in P:
        if p['asset'] in ('pt_guanacos', 'pt_gaucho', 'pt_lenas', 'pt_ovejas') and (round((p.get('atM') or 0) / 12), p.get('side')) in wire and p['lateralM'] < 17: p['lateralM'] = 17.5
    for b in S['boards']: b['front'] = True
    S['lookouts'] = []; S['paving'] = [yard(0, 120, 8), yard(3730, 3812, 9), yard(11250, 11352, 10), yard(12866, 12944, 9), yard(17516, 17600, 9), yard(22380, 22480, 9)]
    # flags on the skyline, ñirre in the hollows; most of the plain stays open
    S['treeRows'] = [row(1160, 1480, 46, 'right', POLE, 6), row(6560, 6905, 48, 'left', POLE, 6)] + [
        row(900, 2900, 26, 'right', FLAG, 190, latToM=120), row(1500, 1640, 15, 'right', FLAG, 12, latToM=52, gap=.12, scale=1.1), row(700, 2800, 18, 'left', SCRUB, 95, latToM=70, gap=.2), row(2500, 5500, 16, 'right', SCRUB, 80, latToM=80, gap=.2), row(4620, 4760, 15, 'right', FLAG, 12, latToM=56, gap=.12, scale=1.1),
        row(7500, 8550, 15, 'both', FLAG, 150, latToM=90, gap=.2), row(7560, 8500, 14, 'both', SCRUB, 48, latToM=60, gap=.2), row(8600, 9000, 26, 'both', SCRUB, 13, latToM=90, gap=.25), row(9100, 9900, 14, 'both', SCRUB, 60, latToM=70, gap=.2), row(9960, 10440, 34, 'both', SCRUB, 11, latToM=120, gap=.25), row(10460, 10600, 14, 'left', FLAG, 11, latToM=56, gap=.12, scale=1.1),
        row(10700, 11200, 16, 'left', FLAG, 60, latToM=70, gap=.2), row(11420, 14150, 15, 'both', FLAG, 150, latToM=100, gap=.2), row(11420, 14150, 13, 'both', SCRUB, 62, latToM=60, gap=.2), row(12860, 13000, 14, 'right', FLAG, 11, latToM=54, gap=.12, scale=1.1), row(13400, 13540, 14, 'left', FLAG, 11, latToM=54, gap=.12, scale=1.15)]
    S['treeTileM'] = 640
    # rock the ice wore smooth: by the road, and larger up the slopes; none towards the lake
    for k, m in enumerate(range(520, 14100, 410)):
        sd = ('left', 'right')[(k * 5 // 3) % 2]; m += (k * 83) % 160
        if inside(m, sd, ((2700, 5700, 'left'), (5600, 7450, 'both'), (8500, 9060, 'both'), (9880, 10500, 'both'), (11150, 11450, 'both'), (12050, 12300, 'right'))): continue
        P.append(put(('ch_rock', 'ch_rockb')[k % 2], m, sd, 15 + (k * 7) % 14 + (3 if k % 2 == 0 else 0), clearM=9, unlessBuilt=6, rot=(k * 47) % 60 - 30, scale=round(.8 + .2 * ((k * 3) % 4), 2)))
    # ---- Lago Viedma: a stone shelter out of the wind, two friends with a flask, geese that go up
    P += [put('ch_reparo', 3770, 'left', 13.5, clearM=6, y=.0), put('pt_auto', 3745, 'left', 7.4, clearM=3, facing='along')]
    P[:] = [p for p in P if not (p['asset'] in ('pt_guanacos', 'pt_gaucho', 'pt_piedras', 'pt_tronco') and any(abs((p.get('atM') or 0) - m) < 45 for m in (540, 1800, 9300, 9460, 8250, 4500, 11600, 22010)))]      # (on slopes a flat-footed model can't stand on)
    S['roadsidePeople'] = [{'atM': 3772, 'side': 'left', 'lat': [11.5, 13.2], 'alongM': 2.2, 'count': 3, 'pose': 'mixed', 'face': 'away', 'kids': 0}]
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 10, 'riseM': 60, 'span': 1.35, 'body': '#d9d2c4', 'back': '#8c7c6a', 'wing': '#3c3630'} for m, sd, l, n in ((4300, 'left', 24, 20), (9300, 'left', 22, 16), (13180, 'left', 24, 18), (20500, 'right', 26, 18))]
    # ---- guanacos keep the rider's pace along the wire-less ground right of the road
    S['herdRun'] = [{'fromM': 5000, 'toM': 5560, 'side': 'right', 'lat': 17, 'outLat': 75, 'kind': 'vicuna', 'count': 9, 'leadM': 17, 'spreadM': 9, 'scale': 1.12}, {'fromM': 13620, 'toM': 14060, 'side': 'left', 'lat': 18, 'outLat': 80, 'kind': 'vicuna', 'count': 7, 'leadM': 18, 'spreadM': 8, 'scale': 1.12}, {'fromM': 18420, 'toM': 18860, 'side': 'left', 'lat': 16, 'outLat': 80, 'kind': 'vicuna', 'count': 8, 'leadM': 17, 'spreadM': 9, 'scale': 1.12}]
    # ---- the old ranch: a gate, bowed poplars by the road, the shearing shed at work, pens full of sheep, horses at the rail, the house behind its trees
    P += [put('ch_porton', 6330, 'left', 9.4), put('ch_galpon', 6452, 'left', 27, clearM=22, unlessBuilt=9), put('ch_corrales', 6406, 'left', 23, clearM=13, unlessBuilt=9), put('ch_corrales', 6505, 'left', 25, clearM=13, unlessBuilt=9, rot=8), put('ch_palenque', 6352, 'left', 15, clearM=3), put('pt_camioneta', 6474, 'left', 15.5, clearM=4, rot=35),
          put('pt_estancia', 6800, 'left', 27, clearM=15, unlessBuilt=9), put('ch_molino', 6590, 'left', 21, clearM=5), put('pt_lenas', 6770, 'left', 17, clearM=4), put('ch_porton', 6742, 'left', 9.4), put('pt_gaucho', 6560, 'left', 15, clearM=4), put('pt_gaucho', 6290, 'right', 14, clearM=4), put('pt_gaucho', 6250, 'left', 16, clearM=4), put('pt_asado', 6440, 'left', 15, clearM=4)]
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': r, 'walk': w, 'scale': s} for m, sd, l, k, n, r, w, s in ((6400, 'left', 29, 'sheep', 26, 7, .05, 1.1), (6506, 'left', 31, 'sheep', 26, 7, .05, 1.1), (6275, 'right', 24, 'sheep', 34, 15, .5, 1.1), (6352, 'left', 17.6, ['ponyBay', 'ponyChestnut'], 3, 2.2, 0, 1.12), (7080, 'right', 26, 'sheep', 18, 13, .3, 1.1),
        (10158, 'left', 30, ['ponyBay', 'ponyChestnut'], 6, 9, .1, 1.15), (10246, 'right', 40, ['ponyChestnut', 'ponyBay'], 5, 9, .2, 1.15), (8748, 'left', 30, 'vicuna', 6, 8, .2, 1.2), (1950, 'left', 22, 'vicuna', 6, 9, .1, 1.2), (12420, 'right', 24, 'vicuna', 8, 10, .2, 1.2), (18100, 'left', 26, 'vicuna', 9, 12, .3, 1.2), (21250, 'left', 24, 'vicuna', 6, 9, .2, 1.2))]
    S['roadsidePeople'] += [{'atM': 6447, 'side': 'left', 'lat': [13, 17], 'alongM': 7, 'count': 6, 'pose': 'mixed', 'face': 'around', 'kids': 0}, {'atM': 6404, 'side': 'left', 'lat': [19, 21], 'alongM': 5, 'count': 3, 'pose': 'talk', 'face': 'away', 'kids': 0}]
    S['treeRows'] += [row(6915, 7330, 11.5, 'both', POLE, 8, gap=.06), row(5700, 6240, 15, 'right', SCRUB, 44, latToM=60, gap=.2), row(5650, 6200, 17, 'left', FLAG, 130, latToM=90)]
    lines = lambda a, b, sd, gates=(): [put('ch_alambrado', m, sd, 8.8, facing='along', rot=90, unlessBuilt=3) for m in range(a, b, 6) if not any(abs(m + 3 - g) < 7.5 for g in gates)]
    P += lines(5760, 6900, 'left', (6330, 6742)) + lines(6180, 6900, 'right'); S['paving'] += [trail(6330, 30), trail(6742, 26), trail(1330, 30)]
    # ---- the rivers: glacier water over gravel, a bridge each, horses at the ford
    from chalten.ground import lines as rivers
    L = rivers(W); S['streams'] = [{'name': n, 'path': L[k], 'widthM': w, 'minRoadM': 12, 'belowRoadM': b, 'bedM': 1.1, 'color': '#7fa3a0', 'bank': False, 'riffle': .3} for n, k, w, b in (('Río de las Vueltas', 'vueltas', 30, 3.3), ('Brazo del río', 'brazo', 13, 2.8), ('Río de las Vueltas, valle', 'valle', 34, 3.3))]
    S['bridges'] = [{'fromM': 8745, 'toM': 8827, 'name': 'Puente del brazo', 'style': 'haunch'}, {'fromM': 10128, 'toM': 10254, 'name': 'Puente Río de las Vueltas', 'style': 'haunch'}] + S['bridges']
    P += [put('pt_gaucho', 10140, 'left', 20, clearM=4), put('pt_gaucho', 10262, 'right', 28, clearM=4)]
    S['roadsidePeople'] += [{'atM': 10118, 'side': 'left', 'lat': [13, 16], 'alongM': 4, 'count': 3, 'pose': 'talk', 'face': 'around', 'kids': 0}]
    # great stones the ice carried here and left, one at a time, where nothing else stands for a kilometre
    P += [put('ch_rock', m, sd, l, clearM=9, rot=r, scale=k) for m, sd, l, r, k in ((2140, 'right', 19, 20, 1.05), (7820, 'left', 19, -20, 1.1), (9480, 'right', 20, 20, 1.1), (12700, 'left', 19, 15, 1.1), (13850, 'right', 19, -20, 1.1))]
    # ---- a lagoon of the steppe at km 13, on its own terrace: flamingos in the shallows, rushes, geese
    P[:] = [p for p in P if not (12560 < (p.get('atM') or 0) < 13330 and p['side'] == 'left')]
    P += [put('ch_flamencos', m, 'left', l, yAbs=321.0, clearM=0, scale=1.25, rot=r) for m, l, r in ((12850, 74, 0), (12930, 64, 40), (13010, 68, 200), (13075, 90, 90))] + [put('ch_juncos', m, 'left', l, yAbs=321.2, clearM=0, scale=1.15, rot=(m * 7) % 90) for m, l in ((12790, 73), (12812, 71), (12890, 59), (12975, 49), (13050, 64), (13105, 83), (13122, 83))]
    P += [put('ch_reparo', 12905, 'left', 13.5, clearM=6)]; S['roadsidePeople'].append({'atM': 12907, 'side': 'left', 'lat': [11, 13], 'alongM': 2, 'count': 2, 'pose': 'mixed', 'face': 'away', 'kids': 0})
    S['treeRows'] = [q for q in S['treeRows'] if not (q['fromM'] == 12860)]
    for q in list(S['treeRows']):
        if q['fromM'] == 11420: q['toM'] = 12500; S['treeRows'].append({**q, 'fromM': 13360, 'toM': 14150}); S['treeRows'].append({**{k: v for k, v in q.items() if k != 'sides'}, 'sides': 'right', 'fromM': 12500, 'toM': 13360})
    # ---- the park's gate: its hut, its flag; a stone shelter at km 12.2
    P += [put('pt_mesa', 11318, 'left', 12, clearM=3)]
