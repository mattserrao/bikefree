"""[kigali treatment, 25 Dec 2026] Kigali, part by part: each file has apply(S, api), called at the end of kigali() in tools/nextregions_scenes.py, in the metres the app reads.
road.py (one carriageway, kerbs, side streets, the setts) · city.py (every house) · dome.py (the Convention Centre, start and finish) · streets.py (what stands in the streets, who walks there, the market) · valley.py (lake, golf course, bananas) ·
kimihurura.py (the climb) · hills.py (houses and lights on the hillsides) · light.py (blue hour, what is seen from where, the convoy, the fireworks)
Models: kit.py → models/kigali/street.json. The line: line.py (once). The land: ground.py, run once after tools/build_terrain_grid.py kigali. Side streets: python3 tools/city_lap.py kigali → junctions.json"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# where one part gives way to the next
GARDENS, MARKET, VILLAS, VALLEY, LAKE, GOLF, TOP, KABC, KN5, LEAVE, FOOT, COB, HEAD, BACK, PART = 620, (2180, 2360), 2520, 4400, 5150, 6640, 7560, 10380, 10520, 11210, 12560, 12750, 13985, 14130, 14780


def lap(_c=[]):
    """the lap in the app's metres (tools/linncove/way.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from linncove.way import Way
        W = Way('kigali'); W.spot = lambda m, right=0.: list(W.at(m, right)); _c.append(W)
    return _c[0]


PARTS = ('road', 'city', 'dome', 'streets', 'valley', 'kimihurura', 'hills', 'light')
def dress(S):
    import importlib, random
    M = lap(); api = dict(END=round(M.END, 1), ROOT=ROOT, M=M, R=random.Random(1907))
    S['street'] = {'kit': 'models/kigali/street.json', 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}
    S['treeRows'] = []; S['roadsidePeople'] = []; S['herdSpots'] = []
    for part in PARTS:
        if os.path.exists(os.path.join(ROOT, f'tools/kigali/{part}.py')): importlib.import_module(f'kigali.{part}').apply(S, api)
    return S
