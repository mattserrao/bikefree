"""[kigali treatment, 25 Dec 2026] Kigali, part by part: each file has apply(S, api), called at the end of kigali() in tools/nextregions_scenes.py, in the metres the app reads.
road.py (one carriageway, kerbs, side streets, the setts) · city.py (every house) · dome.py (the Convention Centre, start and finish) · streets.py (what stands in the streets, who walks there, the market) · valley.py (lake, golf course, bananas) ·
kimihurura.py (the climb) · hills.py (houses and lights on the hillsides) · light.py (blue hour, what is seen from where, the convoy, the fireworks)
Models: kit.py → models/kigali/street.json. The line: line.py (once). The land: ground.py, run once after tools/build_terrain_grid.py kigali. Side streets: python3 tools/city_lap.py kigali → junctions.json"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# where one part gives way to the next
GARDENS, MARKET, VILLAS, VALLEY, LAKE, GOLF, TOP, KABC, KN5, LEAVE, FOOT, COB, HEAD, BACK, PART = 606, (2166, 2346), 2506, 4386, 5136, 6626, 7546, 10366, 10506, 11196, 12546, 12736, 13971, 14116, 14766


# where the houses and trees step back and one looks out over a low wall: [from, to, side, what one looks at (lat, lon), how high it stands, m, the most the camera turns °]
VIEWS = [(1180, 1255, -1, (-1.9150, 30.0590), 200, 62), (3395, 3470, -1, (-1.9250, 30.0400), 260, 62), (4010, 4080, 1, (-1.8980, 30.1090), 200, 60), (9835, 9925, 1, (-1.9560, 30.0600), 200, 58), (11950, 12060, 1, (-1.9180, 30.0640), 190, 56),
         (13135, 13190, 1, (-1.9640, 30.0560), 200, 66), (13635, 13705, 1, (-1.9800, 30.0600), 200, 66), (13838, 13876, -1, (-1.9400, 30.1310), 160, 62)]
VIEWS = [(a - 14, b - 14, *q) for a, b, *q in VIEWS]      # (found before the bend at the line was rounded, which took 14 m off the lap's first stretch)
viewed = lambda s, sd, pad=0: any(a - pad < s < b + pad and q == sd for a, b, q, *_ in VIEWS)
RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137. All metres here are those ridden)


def lap(_c=[]):
    """the ride in the app's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from city_lap import city
        M = city('kigali').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.spot = lambda m, right=0: M.ll(*M.off(m, right)); _c.append(M)
    return _c[0]


def way(_c=[]):
    """the same for the land's own scripts (tools/linncove/way.py)"""
    if not _c: from linncove.way import Way; _c.append(Way('kigali'))
    return _c[0]


PARTS = ('road', 'city', 'dome', 'streets', 'valley', 'kimihurura', 'mend', 'hills', 'light')
def dress(S):
    import importlib, random
    M = lap(); api = dict(END=round(M.end, 1), ROOT=ROOT, M=M, R=random.Random(1907))
    S['street'] = {'kit': 'models/kigali/street.json', 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}
    S['treeRows'] = []; S['roadsidePeople'] = []; S['herdSpots'] = []
    for part in PARTS:
        if os.path.exists(os.path.join(ROOT, f'tools/kigali/{part}.py')): importlib.import_module(f'kigali.{part}').apply(S, api)
    return S
