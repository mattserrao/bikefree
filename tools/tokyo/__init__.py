"""[tokyo treatment, 24 Dec 2026] Tokyo's own parts, each with apply(S, api), called at the end of tokyo() in tools/japan_scenes.py.
road.py (one wet carriageway, kerbs, the streets that leave it, no cars in the crowds) · light.py (what the wet road mirrors) · sights.py · squares.py (the junctions) · life.py (the gust, the bullet train, small finds). Models: kit.py → models/tokyo/street.json. Side streets: python3 tools/fetch_osm_corridor.py tokyo; python3 tools/city_lap.py tokyo → junctions.json"""
from city_lap import city

C = city('tokyo'); M = C.Lap()
# (a ride's metres are counted on an earth of 6,371,008.8 m, the map is laid out on one of 6,378,137 m: M's metres are the ride's, its places the map's; as tools/sydney/__init__.py)
RIDE = 6371008.8 / 6378137; M.D = M.D * RIDE; M.end = float(M.D[-1])


def spot(m, right=0, along=0): return M.ll(*M.off(m, right, along))


def dress(S):
    from . import after, garden, life, light, oldtown, road, sights, squares
    api = dict(END=7470, z=lambda a, b, **o: {'fromM': a, 'toM': b, **o}, it=lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o})
    oldtown.lay(S)
    for part in (road, light, sights, squares, life, oldtown, after, garden): part.apply(S, api)
    light.weight(S, api)
    if '-v' in __import__('sys').argv: print(api.get('squares'), api.get('old'))
    return S
