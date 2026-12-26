"""Ollantaytambo: the street that points at the terraces, water running in stone channels beside it, and its open end: the last eighty metres lie bare before the hill, a low wall, llamas and stalls behind the crowd in place of the map's houses."""
import math, random
from . import land, layout, way
from .valley import CLOTHES, item


def apply(S, api):
    it = item(S); R = random.Random(29); END, FIN, OLLA = api['END'], api['FIN'], api['OLLA']; N = S['places']['none']; N += [[*way.at(m, l), 24] for m in range(19130, 19251, 20) for l in (-34, -14, 14, 34)] + [[*land.latlon(u, v), 34] for u, v in ((10, -45), (10, 45), (30, 0), (-20, 60), (-20, -60))]
    crowd = lambda a, b, per, rows, name, cheer=.8: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .08, 'orange': .10, 'cheer': cheer, 'name': name}; D = S['raceDay']
    D['crowd'] = [crowd(14, 262, .6, 2, 'Urubamba'), crowd(8804, 8998, .45, 1, 'Yanahuara'), crowd(18370, 18498, .5, 1, 'Punku Punku'), crowd(18660, 18842, .6, 1, 'Plaza de Armas'), crowd(19030, 19158, .7, 1, 'Ollantaytambo'), crowd(19164, 19246, 1.3, 3, 'Terrazas', .95)]
    D['barriers'] = [{'fromM': 14, 'toM': 262}, {'fromM': 19030, 'toM': 19246}]; D['paint'] = [{'fromM': 14, 'toM': 262, 'perKm': 22, 'words': .85}, {'fromM': 18500, 'toM': 19150, 'perKm': 14, 'words': .85}]; D['helicopter'] = False; D['tentSide'] = 'left'
    S['streetPeople'] = {'zones': [{'fromM': 470, 'toM': 810, 'side': 'left', 'per100': 24, 'walk': [.6, 1.7]}, {'fromM': 470, 'toM': 810, 'side': 'right', 'per100': 24, 'walk': [.6, 1.7]}, {'fromM': 9010, 'toM': 9250, 'side': 'left', 'per100': 22, 'walk': [.6, 1.7]}, {'fromM': 9010, 'toM': 9250, 'side': 'right', 'per100': 22, 'walk': [.6, 1.7]}, {'fromM': 18500, 'toM': 19020, 'side': 'left', 'per100': 26, 'walk': [.6, 1.7]}, {'fromM': 18500, 'toM': 19020, 'side': 'right', 'per100': 26, 'walk': [.6, 1.7]}], 'look': CLOTHES, 'oldTown': True}
    # the way in: fitted Inca walls on both sides, trees that hide the backs of the first houses, a farm's front at the bend
    S['andenes']['zones'] = [[0, 10]]      # (no paved apron out in the grass at the edges of the towns)
    it('portada', 18353, 'left', 0, ll=list(way.at(18353, 0)), yaw=round(math.degrees(math.atan2(way.FX[way.idx(18353)], way.FZ[way.idx(18353)])), 1))
    it('umbral', 18350, 'left', 0, y=round(way.ele(18350) + .02, 2), ll=list(way.at(18350, 0)), yaw=round(math.degrees(math.atan2(way.FX[way.idx(18350)], way.FZ[way.idx(18350)])), 1))
    for i, m in enumerate(range(18482, 18612, 8)): it('huerta' if i % 2 else 'huertab', m, 'left', 17.2, rot=180)      # (orchards in front of the blind backs of the upper street, as seen from the way in)
    for m in range(18192, 18346, 6):
        for sd in ('left', 'right'): it('muro', m + 3, sd, 7.2)
    S['treeRows'] = S['treeRows'] + [{'fromM': 18190, 'toM': 18345, 'everyM': 8, 'lateralM': 10.5, 'species': ['guayabo0', 'guamo0'], 'gap': .1}, *({'fromM': a, 'toM': 18346, 'everyM': e, 'lateralM': l, 'sides': 'left', 'species': ['eucalipto0', 'eucalipto1'], 'gap': 0} for a, e, l in ((18262, 6, 15), (18272, 7, 22), (18280, 7, 30)))]; N += [[*way.at(m, l), 17] for m in range(18190, 18350, 16) for l in (-14, 14)]
    for m, a, l in ((12236, 'llama', 8.2), (12241, 'llamab', 9.6), (12250, 'comadres', 8.4), (6262, 'llamac', 8.4), (6268, 'llama', 9.8), (6282, 'comadres', 8)): it(a, m, 'right', l, rot=(m * 37) % 360)
    for m in (18560, 18612, 18904, 18962, 19012): it(('comadres', 'flores', 'llama')[m % 3], m, 'right' if m % 2 else 'left', 6.4 if m % 3 else 6.2)
    # behind the last crowd: a mud wall, stalls, women talking, llamas
    for sd in ('left', 'right'):
        for m in range(19166, 19236, 6): it('tapia', m + 3, sd, 21.5)
        for i, m in enumerate((19164, 19170, 19176, 19182, 19188, 19194, 19200, 19206, 19212, 19218, 19224)): it(('mantas', 'choclos', 'flores', 'papas', 'ollas')[(i + (sd == 'left') * 2) % 5], m, sd, 14.2)
    for u, v, a, r in ((22, -22, 'llama', 60), (27, -26, 'llamab', 140), (24, 21, 'llamac', 300), (29, 26, 'llama', 200), (34, -17, 'comadres', 20), (33, 16, 'comadres', 120), (38, -52, 'comadres', 220), (38, 50, 'comadres', 80), (90, -26, 'llamac', 80), (92, 30, 'llamab', 110)): it(a, 19240, 'left', 0, ll=list(land.latlon(u, v)), yaw=r)
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 19150] + [{'fromM': 19150, 'toM': END, 'reachM': 20, 'color': '#b09b84', 'pattern': 'sett'}]
    face = 100; S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': 19240, 'side': 'right', 'at': list(land.latlon(u, v)), 'yM': land.BASE, 'faceDeg': face, 'lat': [9, 15], 'alongM': 11, 'count': 16, 'pose': 'mixed', 'look': CLOTHES} for u, v in ((44, -46), (44, 44), (84, -52), (84, 56))]
    # the first sight of Ollantaytambo, from km 14.3 on down the straight: no trees, poles or wires on the side where it stands
    S['poles']['gaps'] = [q for q in S['poles']['gaps'] if q[0] != 15300] + [[14300, 16350]]; S['cables'] = {**S['cables'], 'power': False}
    for q in S['treeRows']:
        if q['fromM'] == 15150: q.update(toM=15700, sides='right')
    S['viewLanes'] += [{'lat': la, 'lon': lo, 'widthM': 30} for m in range(14400, 16300, 90) for d in (45, 100, 160) for la, lo in [way.at(m + d, -d * .19)]]
    # the whole valley is on its way to the festival: a family every kilometre or so along the country road, llamas with them here and there
    for i, m in enumerate(layout.WALKERS):
        sd = 'left' if i % 3 == 1 else 'right'; S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': [6.6, 8.2], 'alongM': 5, 'count': 3 + i % 3, 'pose': 'mixed', 'face': 'road', 'look': CLOTHES}]; i % 4 == 2 and it(('llama', 'llamab', 'llamac')[i % 3], m + 5, sd, 7.6, rot=90)
