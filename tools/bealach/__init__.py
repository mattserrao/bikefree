"""[bealach treatment, 26 Dec 2026] Bealach na Bà's own parts, called at the end of bealach() in tools/nextregions_scenes.py: each file has apply(S, api). plan.py says where everything lies; the ground, the rock and the scene read the same numbers.
In this order after a change of the road or the ground:
  python3 tools/bealach/road.py write; python3 tools/build_park_routes.py bealach; python3 tools/bealach/way.py
  python3 tools/nextregions_scenes.py bealach; python3 tools/build_terrain_grid.py bealach; python3 tools/bealach/ground.py
  python3 tools/bealach/cover.py; python3 tools/drop_houses.py bealach; python3 tools/bealach/rock_kit.py; python3 tools/bealach/kit.py; python3 tools/bealach/looks.py; python3 tools/nextregions_scenes.py bealach"""
import importlib

PARTS = ('water', 'corrie', 'lane', 'places', 'woods', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'bealach.{p}').apply(S, api)
    return S
