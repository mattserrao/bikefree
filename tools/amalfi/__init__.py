"""The Amalfi Coast's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of amalfi() in tools/newfive_scenes.py. line.py and ground.py are run by hand (they write files); the rest only change the scene."""
import importlib
PARTS = ('coast',)


def dress(S, api):
    for p in PARTS: importlib.import_module(f'amalfi.{p}').apply(S, api)
    return S
