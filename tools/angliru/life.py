"""Race day only where the road has room for it, vultures, boards that face the rider, what the route's text says."""
import json, os
from . import plan as P, way as W
from .base import kit


def apply(S, api):
    R = S['raceDay']; base = {'cheer': .9}; add = lambda a, b, per, rows, name, **o: R['crowd'].append({**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'name': name, 'barrier': False, **({'lat': [3.6, 3.6]} if a > 5500 else {}), **o})
    add(4, 190, .6, 2, 'La Vega', barrier=True); add(6990, 7070, .8, 2, 'Les Cabanes'); add(8340, 8400, .5, 1, 'Llagos'); add(9590, 9750, .8, 2, 'Los Picones', sides='left'); add(10070, 10180, .9, 2, 'Cobayos'); add(11070, 11200, .9, 2, 'El Aviru'); add(11850, 11930, .8, 2, 'Les Piedrusines')
    R['barriers'].append({'fromM': 0, 'toM': 190}); R['kom'] = [{'atM': 12290, 'name': 'Alto de L’Angliru'}] if not R.get('kom') else R['kom']; R['flammeRouge'] = False; R['flags'] = [['v', '#1f66b0', '#f2c418', '#1f66b0'], ['h', '#1f66b0', '#f2c418']]
    for m, r, u, k in ((10470, -95, -12, 1.4), (10560, -150, 10, 1.1), (9300, 120, 6, 1.2), (11320, -110, 0, 1.3)): kit(S).append({'asset': 'sv_geier', 'atM': m, 'side': 'left' if r < 0 else 'right', 'lat': abs(r), 'y': round(W.ele(m) + u, 2), 'foot': False, 'spin': {'rpm': k, 'axis': 'y'}})
    S['life'].update(cows=[], sheep=[], moments=[]); S['noHerds'] = True; S['people'] = {'tempC': 16}
    S['boards'] = [{**b, 'front': True} for b in S['boards'] if b['atM'] < 6000 or b['atM'] == 12290]
    S['mountainRoad']['guardwalls'] = [{'fromM': 1320, 'toM': 5300, 'style': 'wbeam', 'dropM': 6, 'openAtBuildingsM': 14, 'tidy': True, 'minRunM': 40}]; S['mountainRoad']['chevrons'] = {'fromM': 1e6, 'chevronDeg': 65}
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 7.2, 'fromM': 480, 'toM': 3100}; S['verge']['debris'] = []; S['cables'] = {**S.get('cables', {}), 'power': False}
    S['places']['none'] = json.load(open(os.path.join(os.path.dirname(__file__), 'none.json'))); S['places']['lanes'] = False
    S['description'] = 'El Infierno. Out of La Vega on its market morning, past granaries, chestnuts and an orchard in fruit to the meadow of Viapará. Then the cloud closes over a beech wood, and at km 8.6 you ride out of it into the sun. Above you hangs the Cueña les Cabres, 23.5 % on a single lane between the people; behind it limestone towers, a gate of rock, and a finish over a white sea. The real gradients, every one.'
