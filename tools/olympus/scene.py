"""Olympus's scene, part by part (each has apply(S, api)), called at the end of olympus() in tools/greece_scenes.py. All metres are the ride's own (way.py)."""
import importlib, os
PARTS = ('base', 'road', 'town', 'lower', 'upper', 'palace', 'life')


def dress(S, api):
    for n in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + '.py')): importlib.import_module(f'olympus.{n}').apply(S, api)
    return S
