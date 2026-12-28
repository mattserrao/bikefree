"""Hardknott's own parts (25 Dec 2026): each has apply(S, api) and is called at the end of hardknott() in tools/nextregions_scenes.py. plan.py draws the road (two stacks of hairpins), ground.py the land, kit.py the models; steep.py, rock_kit.py, paint.py, rocks.py (second round, 28 Dec 2026) the steep and rocky fells;
way.py measures the road as the app does (line.json: write it again after every change of the road)."""
import importlib

PARTS = ('water', 'road', 'sights', 'lane', 'places', 'fells', 'woods', 'life', 'rocks', 'things')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'hardknott.{p}').apply(S, api)
    return S
