"""The canyon: its river, the bridge of Pescadero over it, the camera's looks into it. (its ground: tools/chicamocha/ground.py)"""
import json, os
from chicamocha import way
from chicamocha.ground import BRIDGE, WIDE, course


def apply(S, api):
    S['kits'].append('models/chicamocha/canyon.json'); S['places']['none'] += json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'houses.json')))      # (tools/chicamocha/houses.py)
    P, lev, at = course(); near = [k for k in range(0, len(P), 4) if min(abs(P[k][0] - x) + abs(P[k][1] - y) for x, y in way.XY[::20]) < 6200]
    path = [[round(v, 6) for v in way.geo(*P[k])] for k in range(near[0], near[-1] + 1, 4)]
    S['gorgeRiver'] = [{'path': path, 'widthM': WIDE, 'color': '#3d5749', 'shallow': '#77775a', 'bar': '#c9a67c', 'foam': .6, 'rafts': [{'at': [round(v, 6) for v in way.geo(*P[at + 6])], 'runM': 460, 'scale': 1.7}, {'at': [round(v, 6) for v in way.geo(*P[at + 13])], 'runM': 420, 'mps': 1.9, 'color': '#d9b32c', 'scale': 1.7}]}]
    S['bridges'] = [{'fromM': BRIDGE[0], 'toM': BRIDGE[1], 'name': 'Puente de Pescadero'}]; S['cables']['cabinK'] = 3; S['bridgeColors'] = {'structure': '#b9aa94', 'rail': '#d8cbb4'}
