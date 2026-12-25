"""[stelvio treatment, 25 Dec 2026] The Stelvio's own parts, called at the end of the route in tools/iconic_scenes.py (treated()): each file has apply(S, api). First light in Prato, the Ortler over Trafoi, the wall of bends at Franzenshöhe, deep snow to the pass.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs stelvio). ground.py: the land, shaped once in the baked files. looks.py: the camera's turns. kit.py → models/stelvio/. The engine's side: the "stelvio" block in js/engine/routes.js.
After a change of the raw land: tools/build_terrain_grid.py stelvio → ground.py → tools/iconic_scenes.py stelvio."""
import importlib

PARTS = ('sights', 'wall', 'snow')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
