"""[lavaux treatment, 24 Dec 2026] Lavaux, part by part: each file has apply(S, api), called at the end of lavaux() in tools/alps_scenes.py.
light.py (gold to sunset) · towns.py (closed streets, pavements, quays) · vines.py (the terraces) · sights.py (Chillon, the castles, the finish) · life.py (what stands and who walks there). Models: kit.py → models/lavaux/street.json;
the houses: tools/blender/town/town_leman.py → models/town/town-lm.json. The land and the map's own houses are changed once, in their built files: ground.py, houses.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# the quays: from, to (m), how far the promenade reaches left of the road; behind it the bank is cut down to the lake, which comes right up to it
QUAYS = [(2770, 3150, 33), (3370, 4030, 14), (5080, 5480, 13), (6420, 6840, 13), (9890, 10180, 30), (10180, 10460, 14), (24420, 24760, 13), (26340, 26740, 14), (27930, 28650, 16)]
VINES = [(250, 1230), (11240, 13900), (14420, 19680), (20270, 23560)]      # right of the road
BEST = (15300, 18700)      # the steepest: raised a third


LEN = 28650.      # the ride's length as the game counts it


def way(_c={}):
    """tools/sea_slope.py's lap helper in the game's own metres: its curve comes out 65 m longer over the whole way, which had put things up to 60 m off by Ouchy"""
    if 'w' not in _c:
        from sea_slope import Way
        class W(Way):
            def __init__(s, rid): super().__init__(rid); s.k = s.total / LEN; s.total = LEN
            def i(s, m): return super().i(m * s.k)
            def near(s, lat, lon): r, m, side, road = super().near(lat, lon); return r, m / s.k, side, road
        _c['w'] = W('lavaux')
    return _c['w']
