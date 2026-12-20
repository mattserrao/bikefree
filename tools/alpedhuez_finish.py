#!/usr/bin/env python3
"""[france finish, 19 Dec 2026] The towns of the stage to L'Alpe d'Huez closed by their own houses, and the light of a late July afternoon.

    python3 tools/alpedhuez_finish.py      tools/sources/alpedhuez-base.json (the scene as it was) → routes/scenes/alpedhuez.json

The scene itself has no script: change its base file, then run this.
"""
import json, os
from old_town import REGIONS, old_town
from rocks import apply
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, 'tools', 'sources', 'alpedhuez-base.json'))); S.pop('rocks', None)
S.setdefault('place', []); S.setdefault('andenes', {'fromM': 0, 'toM': 10, 'widthM': 1.5, 'frontM': 22, 'reachM': 500, 'streetsM': 30, 'zones': [], 'forecourts': []})
if isinstance(S['mountainRoad'].get('guardwalls'), dict): S['mountainRoad']['guardwalls'] = [S['mountainRoad']['guardwalls']]
ST = REGIONS['station']['houses']
old_town(S, [(10290, 10700), (12230, 12680), (29820, 29900), (32430, 32540), (32800, 33060), (55010, 55480), (67740, 68120), (79620, 80470), (83980, 84330), (105120, 105390), (111240, 111420), (111900, 112050), (117290, 117440, ST), (121980, 122230, ST), (122500, 122600, ST), (125200, 125930, ST), (126000, 126130, ST)], region='dauphine', seed=19, sun=(36, 238), baked='afternoon',
         colours={'top': '#3f80c8', 'horizon': '#cddbe0', 'sun': '#ffe6bc', 'hemiSky': '#e8edf0', 'hemiGround': '#8f9a6c'}, hemiI=1.65, sunI=3.0, exposure=1.08, saturation=1.0, air=.35, lines=True, bounce=.2, strings=False, busy=[(79620, 80000), (121980, 122230), (125200, 126130)], grade={'saturation': 1.04, 'contrast': .08, 'warm': .14, 'lift': .012, 'sun': 1.12, 'sky': .98})
S['oldTown']['strings'] = [[a + 20, b - 20, 28] for a, b in ((10290, 10700), (79620, 80470), (125200, 125930))]
items = list(apply('alpedhuez', S).items())
open(os.path.join(ROOT, 'routes/scenes/alpedhuez.json'), 'w').write('{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in items) + '\n}\n'); print('wrote routes/scenes/alpedhuez.json')
