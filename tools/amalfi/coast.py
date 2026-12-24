"""The edge over the sea: the ledge the road is cut into, the bridge and the two tunnels, the towns on their slopes, the camera's looks at them."""
import json, os
from . import ground
HERE = os.path.dirname(os.path.abspath(__file__)); AT = json.load(open(os.path.join(HERE, 'towns-at.json')))


def apply(S, api):
    S['ledge'] = [{'fromM': a, 'toM': b, 'benchM': 5.4, 'wall': 1.9, 'wallM': 9, 'drop': 2.2, 'dropM': 60} for a, b, _ in ground.CLIFFS]
    S['bridges'] = [{'fromM': 10484, 'toM': 10552, 'name': 'Fiordo di Furore'}] + S['bridges'][1:]
    S['mountainRoad']['tunnels'] = [{'name': n, 'fromM': a, 'toM': b, 'hewn': {'lampM': 17, 'frame': '#a89d88', 'rock': '#7d7361'}, 'rock': ['#9a8c72', '#a5977d', '#8d8068'], 'turf': ['#8d8068', '#9a8c72', '#948668']} for n, (a, b) in zip(('Capo Vettica', 'Galleria di Furore'), ground.TUNNELS)]
    S['kits'] = S['kits'] + ['models/amalfi/towns.json']
    S['place'] += [api['pinned'](f'am_{n}', la, lo, 0, yAbs=0, keep=True) for n, (la, lo) in AT.items()]; S['placeReachM'] = {**S.get('placeReachM', {}), 'am_positano': 9000, 'am_amalfi': 9000, 'am_ravello': 9000}
    S['sights'] = [{'name': 'Positano', 'lat': 40.6300, 'lon': 14.4850, 'wideM': 700, 'heightM': 60}, {'name': 'The Fiordo di Furore', 'lat': api['way'].at(ground.BRIDGE)[0], 'lon': api['way'].at(ground.BRIDGE)[1], 'wideM': 110, 'heightM': 60, 'minDeg': 4},
                   {'name': 'Amalfi', 'lat': 40.6343, 'lon': 14.6027, 'wideM': 500, 'heightM': 80}, {'name': 'Ravello on its ridge', 'lat': 40.6440, 'lon': 14.6108, 'wideM': 400, 'heightM': 60}]
