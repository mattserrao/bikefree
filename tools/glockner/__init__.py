"""[glockner treatment, 24 Dec 2026] The Grossglockner road's own parts, called at the end of glockner() in tools/alps_scenes.py: each file has apply(S, api). From June meadows into a white corridor.
way.py: the road as the ride counts it (metres here are true ones; the scene's older ones fall short of it by up to 48 m near the top). kit.py → models/glockner/. The engine's side: the "glockner" lines in js/engine/routes.js.
template.json: what Transfăgărășan and Icefields still copy from this route (as it was before), read by from_template in tools/newfive_scenes.py.
After a change of the raw land: tools/build_terrain_grid.py glockner → ground.py → tools/alps_scenes.py glockner."""
import importlib

KEHREN = (9405, 9802, 10162, 10685, 13318, 13565, 14905, 15085, 16410, 16852, 17292, 19015, 19168, 19540)      # the 14 bends, by the map's own markers
EBENE = (1392, 1434, 1468, 1523, 1762, 1782, 1915, 1927, 2075, 2117, 2155, 2326, 2337, 2370)      # their heights: the map's (1–6), the road's (7–14)
PARTS = ('snow', 'ferleiten', 'bends', 'country', 'summit')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
