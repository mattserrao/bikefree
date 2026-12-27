"""[crownrange treatment, 26 Dec 2026] The Crown Range's own parts, called at the end of crownrange() in tools/newzealand_scenes.py: each file has apply(S, api). plan.py says where everything lies; the ground, the rock and the scene read the same numbers.
After a change of the ground or the rock:  bash tools/crownrange/build.sh   (after a change of the road first  python3 tools/crownrange/way.py)"""
import importlib

PARTS = ('town', 'zigzag', 'terrace', 'tussock', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'crownrange.{p}').apply(S, api)
    return S
