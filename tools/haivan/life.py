"""Crowds, birds, boards, the finish over the beach."""
from . import way
from .ground import GATE


def apply(S, api):
    END = way.END; F = round(END - 12); D = S['raceDay']; crowd = lambda a, b, n, per=.4, rows=2, cheer=.88: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .1, 'orange': .08, 'cheer': cheer, 'name': n}
    D.update(finishM=F, crowd=[crowd(0, 200, 'Lăng Cô', .6, 2, .85), crowd(GATE - 62, GATE - 24, 'Hải Vân', .5), crowd(GATE - 6, GATE + 26, 'Hải Vân', .6), crowd(F - 200, F + 8, 'Nam Ô', 1.1, 2, .96)], barriers=[{'fromM': 0, 'toM': 210}, {'fromM': F - 240, 'toM': F + 10}], kom=[], kmToGo=[10, 5, 3, 2], ownLook=True)
    D['paint'] = [{'fromM': a, 'toM': b, 'perKm': 28, 'words': .85} for a, b in ((0, 200), (GATE - 190, GATE - 60), (F - 200, F))]; D['paintWords'] = [w for w in D['paintWords'] if w != 'ALLEZ!']
    D['floors'] = [[0, 640, -1, .10], [0, 244, 1, .10], [24560, round(END), -1, .10], [24440, round(END), 1, .10]]
    S['noGantryM'] = [GATE, GATE + 110]; S['company'] = 4
    S['boards'] = [q for q in S['boards'] if q['atM'] < 200] + [{'atM': 12300, 'kind': 'town', 'style': None, 'title': 'Đèo Hải Vân 496 m', 'lines': []}, {'atM': 22990, 'kind': 'town', 'style': None, 'title': 'Nam Ô', 'lines': []}]
    for q in S['boards']: q['front'] = True
    # egrets by the water, gulls over both bays; nothing from the Andes
    S['life'].update(birds={'low': 'gull', 'high': 'gull'}, ravens=0, eagles=0, cows=[], gulls=S['life'].get('gulls', 8)); S['life'].pop('smallBirds', None)
    white = dict(span=1.6, body='#f6f4ec', back='#ffffff', wing='#f2f0e8'); swift = dict(span=.5, body='#2a2d36', back='#23262e', wing='#30343c')
    S['groundFlocks'] = [{'atM': m, 'side': s, 'lat': l, 'count': n, 'spreadM': w, 'riseM': up, **k} for m, s, l, n, w, up, k in ((1410, 'right', 17, 18, 9, 60, white), (2350, 'left', 14, 16, 8, 50, white), (3300, 'left', 14, 12, 7, 60, white), (13330, 'right', 12, 40, 14, 70, swift), (22420, 'left', 15, 20, 10, 60, white), (24570, 'left', 26, 16, 9, 60, white))]
    S['paving'] = [{'fromM': GATE - 11, 'toM': GATE + 30, 'reachM': 27, 'color': '#8f8a7e', 'pattern': 'plain', 'town': False, 'mesh': False}]      # (under the court's flags, which are pieces of the kit: places.py)
    # an avenue of flame trees and crape myrtles in full flower, their petals on the wind (km 19.9)
    S['petals'] = {'zones': [{'fromM': 19850, 'toM': 20330, 'k': 1}], 'colors': ['#d8321e', '#e8512c', '#c02a1c', '#9a5fc0'], 'count': 420, 'storm': {'fromM': 19900, 'toM': 20290, 'count': 6500, 'wind': 5, 'from': 'left', 'base': .45, 'size': 1.15, 'calm': .5, 'nearM': 2.0}}
    # (the finish looks back along the beach, over the boats, to the mountains he has crossed, cloud on them: tools/finish.py)
    S['preview'] = {'positionM': GATE - 120, 'camera': 'chase'}
    S['sights'] = [{'name': 'Hải Vân Gate', 'lat': way.at(GATE - 14)[0], 'lon': way.at(GATE - 14)[1], 'heightM': 20, 'wideM': 27}, {'name': 'Lăng Cô’s lagoon', 'lat': 16.2263, 'lon': 108.0735, 'heightM': 12, 'wideM': 2500}]
