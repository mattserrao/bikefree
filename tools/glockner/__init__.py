"""[glockner treatment, 24 Dec 2026] The Grossglockner road's own parts, called at the end of glockner() in tools/alps_scenes.py: each file has apply(S, api). From June meadows into a white corridor.
way.py: the road as the ride counts it (metres here are true ones; the scene's older ones fall short of it by up to 48 m near the top). kit.py → models/glockner/. The engine's side: the "glockner" lines in js/engine/routes.js.
template.json: what Transfăgărășan and Icefields still copy from this route (as it was before), read by from_template in tools/newfive_scenes.py.
After a change of the raw land: tools/build_terrain_grid.py glockner → ground.py → tools/alps_scenes.py glockner → tools/drop_houses.py glockner."""
import importlib

KEHREN = (9405, 9802, 10162, 10685, 13318, 13565, 14905, 15085, 16410, 16852, 17292, 19015, 19168, 19540)      # the 14 bends, by the map's own markers
EBENE = (1392, 1434, 1468, 1523, 1762, 1782, 1915, 1927, 2075, 2117, 2155, 2326, 2337, 2370)      # their heights: the map's (1–6), the road's (7–14)
FARMS = [('al_chalet', 1240, 'left', 20), ('al_stadel', 1180, 'left', 17), ('al_chaletb', 2140, 'left', 20), ('al_stadel', 2190, 'left', 17), ('al_chalet', 2960, 'left', 20), ('al_stadel', 3080, 'right', 17), ('al_chaletb', 3460, 'left', 19), ('al_stadel', 3530, 'right', 16), ('al_stadel', 3900, 'left', 16), ('al_stadel', 5480, 'right', 17), ('al_stadel', 6420, 'right', 17),
         ('gk_alm', 7290, 'right', 17), ('gk_alm', 8130, 'left', 15), ('gk_alm', 8900, 'left', 15), ('gk_alm', 10940, 'left', 15), ('al_stadel', 11340, 'left', 16), ('gk_alm', 12620, 'left', 15), ('gk_alm', 13880, 'left', 15)]      # farms and summer huts, each on ground made level for it (ground.py)
PARTS = ('snow', 'ferleiten', 'bends', 'country', 'summit')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
