"""Snaefell Mountain's own parts (26 Dec 2026): each has apply(S, api) and is called at the end of snaefell() in tools/iconic_scenes.py, in metres as ridden (way.py: line.json, the road as the app draws it).
ground.py draws the island in round its road, paint.py colours the moor from above, kit.py the models, looks.py the camera's turns.
template.json: this route's old scene, which Hardknott, Bealach na Bà and Buttertubs are still made from (tools/nextregions_scenes.py)."""
import importlib

PARTS = ('light', 'base', 'moor', 'tram', 'inn', 'town', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'snaefell.{p}').apply(S, api)
    return S
