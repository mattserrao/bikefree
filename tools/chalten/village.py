"""Km 22.4–23.1: over the river into El Chaltén as it wakes up. Painted fronts close to the street, lit bakery and gear shop, benches, packs and ropes, climbers setting out; the crowd only at the finish, under Fitz Roy."""
import json, os
from chalten import way


def apply(S, api):
    put, row, END, FIN = api['put'], api['row'], api['END'], api['FIN']; P = S['place']; TOW = 22880
    gone = ('pt_casa', 'pt_casab', 'pt_casac', 'pt_hostel', 'pt_cerveceria', 'pt_capilla', 'pt_portal', 'pt_mesa', 'pt_asado', 'pt_auto', 'pt_camioneta', 'pt_camper')
    P[:] = [p for p in P if not (p['asset'] in gone and (p.get('atM') or 0) > 22300)]
    P += [put(a, m, sd, l, clearM=9, unlessBuilt=0, keep=True) for a, m, sd, l in (
        ('ch_cartel', 22866, 'right', 11), ('ch_casac', 22890, 'left', 13), ('ch_guias', 22912, 'left', 12), ('ch_casab', 22905, 'right', 14), ('ch_almacen', 22932, 'left', 13), ('ch_albergue', 22928, 'right', 12.5), ('ch_casa', 22951, 'left', 12.5), ('ch_panaderia', 22949, 'right', 13), ('ch_equipo', 22970, 'left', 12), ('ch_casac', 22966, 'right', 12.5),
        ('ch_hosteria', 22992, 'left', 13), ('ch_equipo', 22986, 'right', 13), ('ch_panaderia', 23014, 'left', 13.5), ('ch_casab', 23006, 'right', 13), ('ch_guias', 23034, 'left', 13), ('ch_hosteria', 23026, 'right', 13.5), ('ch_casa', 23052, 'left', 13), ('ch_almacen', 23049, 'right', 14), ('ch_casac', 23070, 'right', 13), ('ch_albergue', 23086, 'right', 13.5), ('ch_casab', 23072, 'left', 13.5))]
    P += [put('ch_mochilas', m, sd, l, clearM=2, keep=True) for m, sd, l in ((22978, 'left', 8.6), (22919, 'left', 8.8), (22992, 'right', 9))] + [put('ch_carpas', 22610, 'left', 17, clearM=9), put('ch_carpas', 22712, 'right', 18, clearM=9, rot=20), put('pt_visitantes', 22440, 'left', 34, clearM=20)][:2]
    P += [put('pt_camioneta', 22945, 'right', 6.6, clearM=3, facing='along'), put('pt_auto', 22900, 'left', 6.6, clearM=3, facing='along')]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'alongM': al, 'count': n, 'pose': pose, 'face': f, 'kids': k} for m, sd, l, al, n, pose, f, k in ((22616, 'left', [11, 14], 7, 6, 'mixed', 'around', 0), (22914, 'left', [7.6, 9.4], 4, 4, 'mixed', 'around', 0), (22932, 'left', [7.4, 9.6], 4, 5, 'talk', 'around', .1), (22949, 'right', [7.4, 9.2], 4, 6, 'mixed', 'around', .15), (22972, 'left', [7.2, 9], 4, 5, 'mixed', 'around', 0), (22926, 'right', [7.6, 9.2], 4, 4, 'talk', 'around', 0))]
    C = S['raceDay']; C['crowd'] = [q for q in C['crowd'] if q['name'] != 'El Chaltén' and q['name'] != 'Finish'] + [{**next(q for q in C['crowd'] if q['name'] == 'Finish'), 'fromM': 23002, 'toM': END, 'perM': 1.1}]; C['barriers'] = [{'fromM': 0, 'toM': 140}, {'fromM': 22992, 'toM': END}]
    S.pop('andenes', None)      # (no town pavements: grass to the road's edge, trodden ground before the doors)
    # a street: a gravel walk along the road, garden fences behind it, a path to every door; the way in between rows of poplars, paddocks and the first cabins
    doors = [(p['atM'], p['side']) for p in P if p['asset'] in ('ch_casa', 'ch_casab', 'ch_casac', 'ch_guias', 'ch_almacen', 'ch_albergue', 'ch_panaderia', 'ch_equipo', 'ch_hosteria')]
    P += [put('ch_cerco', m, sd, 8.3, facing='along', rot=90, clearM=0) for sd in ('left', 'right') for m in range(22884, 22986, 6) if not any(s == sd and abs(d - m) < 4.6 for d, s in doors) and not (sd == 'right' and (m < 22896 or 22936 < m < 22956)) and not (sd == 'left' and (22892 < m < 22926 or 22970 < m))]
    S['treeRows'] += [row(22500, 22770, 17, 'both', ('alamo0', 'alamo1'), 8, gap=.12), row(22876, 23060, 22, 'both', ('nire0', 'nire1'), 11, latToM=30, gap=.2), row(22880, 23070, 27, 'both', ('alamo0', 'alamo1'), 23, gap=.2)]
    P += [put('ch_casab', 22545, 'right', 29, clearM=9), put('ch_casa', 22582, 'right', 28, clearM=9), put('ch_casac', 22668, 'left', 29, clearM=9), put('ch_casa', 22736, 'left', 28, clearM=9), put('ch_palenque', 22690, 'left', 13, clearM=3), put('ch_corrales', 22640, 'right', 28, clearM=12)]
    P += [put('ch_alambrado', m, sd, 9.2, facing='along', rot=90, unlessBuilt=3) for sd in ('left', 'right') for m in range(22490, 22774, 6) if not (sd == 'left' and 22596 < m < 22630)]; S['herdSpots'].append({'atM': 22640, 'side': 'right', 'lat': 33, 'kind': ['ponyBay', 'ponyChestnut'], 'count': 7, 'spreadM': 7, 'walk': .1, 'scale': 1.12})
    S['roadStub'] = {'lengthM': 4, 'markings': 'none'}; S['places']['lanes'] = False      # (the map's side lanes were grey strips over the grass)
    S['paving'] += [{'fromM': 22872, 'toM': END, 'reachM': 7.6, 'color': '#a89a80', 'pattern': 'gravel', 'mesh': False, 'town': False}, {'fromM': 22872, 'toM': END, 'reachM': 15, 'color': '#9c8a66', 'pattern': 'gravel', 'mesh': False, 'town': False}]      # (trodden ground before the doors, no hay)
    S['places']['none'] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'onpath.json')))      # (map houses where the new fronts stand and before the last view; then python3 tools/drop_houses.py chalten)
    # what the last view goes over, straight ahead past the road's end: the climbers' camp under the wall, horses, great stones
    import math; la, lo = way().at(23118); ahead = lambda deg, d: (la + d * math.cos(math.radians(deg)) / 111320, lo + d * math.sin(math.radians(deg)) / (111320 * math.cos(math.radians(la))))
    P += [api['pinned'](a, *(round(q, 6) for q in ahead(deg, d)), 301 + 180 + t, scale=1.05, clearM=0) for a, deg, d, t in (('ch_casab', 311, 84, -25), ('ch_casa', 289, 126, 8), ('ch_albergue', 297, 138, -4), ('ch_casac', 305, 128, -12))]
    for a, deg, d, r, k in (('ch_carpas', 290, 52, 200, 1.1), ('ch_carpas', 297, 74, 160, 1.1), ('ch_rockb', 283, 60, 20, .8), ('ch_rock', 303, 92, 60, .8), ('pt_gaucho', 299, 48, 40, 1.1), ('pt_gaucho', 302, 55, 300, 1.1), ('ch_palenque', 294, 41, 20, 1.1), ('pt_guanacos', 288, 88, 30, 1)): P.append(api['pinned'](a, *(round(q, 6) for q in ahead(deg, d)), r, scale=k, clearM=0))
    S['finishView'].update(bearingDeg=301, side='right', liftM=9, pitchDeg=9, pushM=6)
