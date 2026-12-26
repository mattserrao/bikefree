"""[furka treatment, 26 Dec 2026] The Furka Pass's own parts, called at the end of furka() in tools/alps_scenes.py: each file has apply(S, api). From the spruce gorge to Gletsch, where one picture shows the whole climb: the Rhone Glacier over its cliff as it hung there about 1900, the hotel at its edge, the bends stacked beside it.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs furka). plan.py: where the ice, the river, the railway and the great peak lie. ground.py: the land, shaped once in the baked files. looks.py: the camera's turns. kit.py → models/furka/. The engine's side: the "furka" block in js/engine/routes.js.
After a change of the raw land: git checkout origin/main -- the grid, the far file and the places → ground.py → kit.py → tools/alps_scenes.py furka → tools/drop_houses.py furka."""
import importlib

PARTS = ('gletsch', 'ice', 'peak', 'walls', 'belvedere', 'train', 'valley', 'crowd')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    v = importlib.import_module(f'{__name__}.valley'); v.clear(S); v.seat(S); return S
