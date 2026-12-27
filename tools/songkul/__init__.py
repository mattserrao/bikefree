"""[songkul treatment, 26 Dec 2026] Song-Kul's own parts, called at the end of songkul() in tools/wave2a_scenes.py: each file has apply(S, api). A July day: spruce valley, a wall of stacked bends on pale walls, the pass, a pasture full of horses, horsemen at the gallop, the lake beside the road and a storm over its far shore.
way.py: the road as the ride counts it (road.json: tools/road_rows.mjs songkul). plan.py: every place and measure. ground.py: the land, shaped each time from main's own files (the bay brought up to the road). looks.py: the camera's turns. kit.py → models/songkul/street.json. The engine's side: the "songkul" block in js/engine/routes.js, js/engine/far-storm.js."""
import importlib

BENDS = (7280, 8050, 8520, 9480, 10170, 11160, 12210, 13740, 14640, 14770, 16620, 16720, 16810)
PARTS = ('bends', 'steppe', 'shore', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
