"""[stelvio treatment, 25 Dec 2026] The Stelvio's own parts, called at the end of the route in tools/iconic_scenes.py (treated()): each file has apply(S, api). First light in Prato, the Ortler over Trafoi, the wall of bends at Franzenshöhe, deep snow to the pass.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs stelvio). ground.py: the land, shaped once in the baked files. looks.py: the camera's turns. kit.py → models/stelvio/. The engine's side: the "stelvio" block in js/engine/routes.js.
After a change of the raw land: tools/build_terrain_grid.py stelvio → ground.py → tools/iconic_scenes.py stelvio."""
import importlib

BENDS = (8422.2, 8497.7, 10488.2, 10575.7, 11845.2, 12051.2, 12649.3, 12768.8, 12852.9, 12930.8, 13075.5, 13181.6, 13274.9, 13361.3, 13559.4, 14046.5, 14290.1, 15325.7, 15431.7, 15894.8, 16201.6, 16588.3, 16868.0, 17115.5, 17298.0, 17655.9, 17752.9, 17907.7, 18076.8, 18617.2, 18744.4, 18861.7, 18996.0, 19538.4, 19706.3, 20453.8, 20577.3, 20913.1, 21235.3, 21735.7, 22090.6, 22569.5, 22773.2, 23014.4, 23173.8, 23448.7, 23550.5, 23796.5)      # 48 … 1: the number stones, in metres ridden
PARTS = ('sights', 'towns', 'gorge', 'bends', 'summit', 'wall', 'snow', 'crowd', 'magic')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
