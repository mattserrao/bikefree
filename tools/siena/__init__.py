"""Siena's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of siena() in tools/italy_scenes.py. ground.py (land cover) and kit.py (models) are run by hand (they write files); the rest only change the scene."""
import importlib
PARTS = ('light', 'country', 'edge', 'avenue', 'campo', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'siena.{p}').apply(S, api)
    return S
