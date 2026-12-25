"""[hetch hetchy treatment, 24 Dec 2026] The lap round the reservoir, part by part: each file has apply(S, api), called by tools/hetchhetchy_scenes.py, in the metres the app rides (way.py). ground.py is run by hand: the land, always from the survey."""
import importlib
from . import way

PARTS = ('base', 'dam', 'falls', 'wild', 'life', 'light')


def dress(S, api):
    api['W'] = way
    for p in PARTS: importlib.import_module(f'hetchhetchy.{p}').apply(S, api)
    return S
