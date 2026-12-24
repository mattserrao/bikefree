"""[lavaux treatment, 24 Dec 2026] Lavaux, part by part: each file has apply(S, api), called at the end of lavaux() in tools/alps_scenes.py.
light.py (gold to sunset) · towns.py (closed streets, pavements, quays) · vines.py (the terraces) · sights.py (Chillon, the castles, the finish) · life.py (what stands and who walks there). Models: kit.py → models/lavaux/street.json;
the houses: tools/blender/town/town_leman.py → models/town/town-lm.json. The land and the map's own houses are changed once, in their built files: ground.py, houses.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# the quays: from, to (m), how far the promenade reaches left of the road; behind it the bank is cut down to the lake, which comes right up to it
QUAYS = [(2770, 3150, 33), (3370, 4030, 14), (5080, 5480, 13), (9890, 10180, 30), (10180, 10460, 14), (27930, 28700, 16)]
VINES = [(11330, 13900), (14420, 19620), (20330, 23560)]      # right of the road
BEST = (15300, 18700)      # the steepest: raised a third


def way(_c={}):
    from sea_slope import Way
    return _c.setdefault('w', Way('lavaux'))
