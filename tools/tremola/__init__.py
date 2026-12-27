"""[tremola treatment, 26 Dec 2026] The Tremola's own parts, called at the end of tremola() in tools/alps_scenes.py: each file has apply(S, api). A granite village after rain, a dark wood, then the valley opens and one picture shows the whole climb, wall above wall; above it a bare pass, two lakes, the hospice and Pizzo Lucendro.
line.py: the road, its twenty-four bends drawn together. way.py: the road as the ride counts it (road.json: tools/road_rows.mjs tremola). plan.py: where things lie. ground.py: the land. looks.py: the camera's turns. street_kit.py → models/tremola/street.json, kit.py → models/tremola/tremola.json. The engine's side: the "tremola" block in js/engine/routes.js.
In this order after a change of the line: line.py write → tools/build_park_routes.py tremola → tools/road_rows.mjs tremola > tools/tremola/road.json → ground.py → cover.py → kit.py → looks.py → tools/alps_scenes.py tremola → tools/drop_houses.py tremola → tools/alps_scenes.py tremola."""
import importlib

PARTS = ('clean', 'airolo', 'walls', 'wood', 'bends', 'summit', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    importlib.import_module(f'{__name__}.wood').clear(S); return S
