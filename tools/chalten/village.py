"""Km 22.4–23.1: over the river into El Chaltén as it wakes up. Painted fronts close to the street, lit bakery and gear shop, benches, packs and ropes, climbers setting out; the crowd only at the finish, under Fitz Roy."""
import json, os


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
    S['paving'] += [{'fromM': 22872, 'toM': END, 'reachM': 15, 'color': '#9c8a66', 'pattern': 'plain', 'mesh': False, 'town': False}]      # (trodden ground before the doors, no hay)
    S['places']['none'] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'onpath.json')))      # (map houses where the new fronts stand and before the last view; then python3 tools/drop_houses.py chalten)
    # what the last view goes over: the camp under the wall, horses, bent ñirre, walkers on their way
    S['treeRows'] += [row(23085, 23119, 26, 'left', ('nire0', 'nire1'), 7, latToM=150, gap=.1), row(23085, 23119, 34, 'left', ('bandera0', 'bandera1'), 15, latToM=170, gap=.1)]
    P += [put('ch_carpas', 23112, 'left', 40, clearM=0), put('ch_rock', 23106, 'left', 62, clearM=0, scale=.9, rot=30), put('pt_gaucho', 23116, 'left', 30, clearM=0)]
    S['herdSpots'] += [{'atM': 23112, 'side': 'left', 'lat': 64, 'kind': ['ponyBay', 'ponyChestnut'], 'count': 6, 'spreadM': 10, 'walk': .1, 'scale': 1.15}]; S['roadsidePeople'] += [{'atM': 23112, 'side': 'left', 'lat': [30, 36], 'alongM': 5, 'count': 6, 'pose': 'mixed', 'face': 'away', 'kids': 0}]
    S['finishView'].update(bearingDeg=301, side='right', liftM=9, pitchDeg=9, pushM=6)
