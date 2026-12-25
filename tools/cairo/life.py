"""[cairo, 25 Dec 2026] Last: everything that was set down goes into the scene, and the people."""
import json, os
from . import plan as P
from .place import ITEMS, put
from .way import scene_xz


def apply(S, api):
    m = api['m']; T = S['street']; W = json.load(open(os.path.join(P.ROOT, 'tools/cairo/pieces.json')))
    for n, p in W.items(): put(n, p, (0, 1), y=0)
    for q in ITEMS: x, z = scene_xz(*q['p']); T['items'].append({'asset': q['asset'], 'atM': m(q['m']), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [x, z], 'yaw': q['yaw'], 'y': q['y'], 'foot': bool(q.get('foot', False)), **({'paint': q['paint']} if q.get('paint') else {}), **({'scale': q['scale']} if q.get('scale') else {})})
    print('  things', len(T['items']))
