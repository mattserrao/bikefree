"""[transfagarasan treatment, 26 Dec 2026] The Transfăgărășan's own parts, called at the end of transfagarasan() in tools/newfive_scenes.py: each file has apply(S, api). Early autumn, valley mist to a clear afternoon: a Saxon street, the river, four woods, the Bâlea fall under its chalet, the whole ladder of bends, the lake.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs transfagarasan). plan.py: every place and measure. ground.py: the land, shaped once from main's own files. looks.py: the camera's turns. kit.py → models/transfagarasan/street.json. The engine's side: the "transfagarasan" block in js/engine/routes.js."""
import importlib

BENDS = (7610, 8890, 9140, 9440, 9570, 9880, 10090, 10320, 11060, 11970, 12770, 13540, 17570, 19660, 24100, 24220, 24440, 24600, 25120, 25300, 25750, 25880, 26130, 26530, 26790, 27100, 27560, 27980, 28100, 28900, 29030, 29690, 30240, 30410, 30470)
PARTS = ('village', 'river', 'woods', 'cascade', 'ladder', 'lake', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
