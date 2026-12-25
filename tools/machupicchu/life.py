"""Who is there: the town at the barriers, porters and walkers on the bends, llamas on the terraces, one of them in no hurry; a bear above the moss, condors below the wheels."""
from . import land, way
from .town import item


def apply(S, api):
    it = item(S); P, put = S['place'], api['put']; END, FIN, BR = api['END'], api['FIN'], api['BR']; D = S['raceDay']; crowd = lambda a, b, per, rows, name, **o: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .08, 'orange': .1, 'cheer': .85, 'name': name, **o}
    D['crowd'] = [crowd(14, 210, .7, 1, 'Aguas Calientes'), crowd(1672, 1716, .5, 1, 'Puente Ruinas'), crowd(8476, 8546, .7, 1, 'Puerta'), crowd(8784, 8872, .85, 1, 'Ciudadela')]
    D['barriers'] = [{'fromM': 14, 'toM': 210}, {'fromM': 8470, 'toM': 8548}, {'fromM': 8784, 'toM': 8876}]; D['kom'] = [{'atM': 8480, 'title': 'Machu Picchu'}]; D['paint'] = [{'fromM': 14, 'toM': 300, 'perKm': 20, 'words': .85}, {'fromM': 8250, 'toM': 8500, 'perKm': 22, 'words': .85}]; D['helicopter'] = False
    # llamas on the lawns of the terraces and one on the road's edge
    for e, n, a, r in ((62, -140, '', 200), (56, -128, 'b', 150), (-8, -58, 'c', 30), (4, -50, '', 80), (14, 118, 'b', 210), (4, 132, 'c', 160), (-6, 210, '', 190), (70, -62, 'c', 250)): S['roadKit']['items'].append({'asset': f'llama{a}', 'atM': 8800, 'side': 'left', 'lat': 0, 'll': list(land.latlon(e, n)), 'yaw': r, 'y': round(float(land.level(e, n)), 2), 'scale': 1.25})
    S['company'] = 4
