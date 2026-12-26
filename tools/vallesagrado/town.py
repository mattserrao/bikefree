"""Ollantaytambo: the street that points at the terraces, water running in stone channels beside it, and its open end: the last eighty metres lie bare before the hill, a low wall, llamas and stalls behind the crowd in place of the map's houses."""
import random
from . import land, way
from .valley import CLOTHES, item


def apply(S, api):
    it = item(S); R = random.Random(29); END, FIN, OLLA = api['END'], api['FIN'], api['OLLA']; N = S['places']['none']; N += [[*way.at(m, l), 24] for m in range(19130, 19251, 20) for l in (-34, -14, 14, 34)] + [[*land.latlon(u, v), 34] for u, v in ((10, -45), (10, 45), (30, 0), (-20, 60), (-20, -60))]
    crowd = lambda a, b, per, rows, name, cheer=.8: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .08, 'orange': .10, 'cheer': cheer, 'name': name}; D = S['raceDay']
    D['crowd'] = [crowd(14, 262, .6, 2, 'Urubamba'), crowd(8804, 8998, .45, 1, 'Yanahuara'), crowd(18370, 18498, .5, 1, 'Punku Punku'), crowd(18660, 18842, .6, 1, 'Plaza de Armas'), crowd(19030, 19158, .7, 1, 'Ollantaytambo'), crowd(19164, 19246, 1.3, 3, 'Terrazas', .95)]
    D['barriers'] = [{'fromM': 14, 'toM': 262}, {'fromM': 19030, 'toM': 19246}]; D['paint'] = [{'fromM': 14, 'toM': 262, 'perKm': 22, 'words': .85}, {'fromM': 18500, 'toM': 19150, 'perKm': 14, 'words': .85}]; D['helicopter'] = False; D['tentSide'] = 'left'
    S['streetPeople'] = {'zones': [{'fromM': 470, 'toM': 810, 'side': 'left', 'per100': 7}, {'fromM': 470, 'toM': 810, 'side': 'right', 'per100': 7}, {'fromM': 9010, 'toM': 9250, 'side': 'left', 'per100': 6}, {'fromM': 9010, 'toM': 9250, 'side': 'right', 'per100': 6}, {'fromM': 18500, 'toM': 19020, 'side': 'left', 'per100': 8}, {'fromM': 18500, 'toM': 19020, 'side': 'right', 'per100': 8}], 'look': CLOTHES, 'oldTown': True}
    # behind the last crowd: a mud wall, stalls, women talking, llamas
    for sd in ('left', 'right'):
        for m in range(19166, 19236, 6): it('tapia', m + 3, sd, 21.5)
        for i, m in enumerate((19164, 19170, 19176, 19182, 19188, 19194, 19200, 19206, 19212, 19218, 19224)): it(('mantas', 'choclos', 'flores', 'papas', 'ollas')[(i + (sd == 'left') * 2) % 5], m, sd, 14.2)
    for u, v, a, r in ((22, -22, 'llama', 60), (27, -26, 'llamab', 140), (24, 21, 'llamac', 300), (29, 26, 'llama', 200), (34, -17, 'comadres', 20), (33, 16, 'comadres', 120), (38, -52, 'comadres', 220), (38, 50, 'comadres', 80), (90, -26, 'llamac', 80), (92, 30, 'llamab', 110)): it(a, 19240, 'left', 0, ll=list(land.latlon(u, v)), yaw=r)
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 19150] + [{'fromM': 19150, 'toM': END, 'reachM': 20, 'color': '#b09b84', 'pattern': 'sett'}]
    face = 100; S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': 19240, 'side': 'right', 'at': list(land.latlon(u, v)), 'yM': land.BASE, 'faceDeg': face, 'lat': [9, 15], 'alongM': 11, 'count': 16, 'pose': 'mixed', 'look': CLOTHES} for u, v in ((44, -46), (44, 44), (84, -52), (84, 56))]
