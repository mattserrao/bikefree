"""[sydney treatment, 23 Dec 2026] Sydney's own parts, each with apply(S, api), called at the end of sydney() in tools/australia_scenes.py. All metres here are the ridden lap's own (tools/city_lap.py), after that script has moved them."""
from city_lap import city

C = city('sydney'); M = C.Lap()
# The game counts a ride's metres on an earth of 6,371,008.8 m (js/gpx.js) and lays its map out on one of 6,378,137 m (js/world/toolbox/core/geo.js): on this lap 16 m apart at the end. M's metres are the ride's here, its places the map's; what tools/city_lap.py found (junctions.json) comes in map metres: * RIDE
RIDE = 6371008.8 / 6378137; M.D = M.D * RIDE; M.end = float(M.D[-1]); END = round(M.end, 1)


def dress(S):
    import random
    from . import ground, life, light, sights
    api = dict(END=END, FIN=END - 60, R=random.Random(1932), z=lambda a, b, **o: {'fromM': a, 'toM': b, **o}, it=lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o})
    S['street'] = {'kit': 'models/sydney/street.json', 'kits': [], 'signals': False, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'items': [], 'movers': []}
    for part in (ground, sights, life, light): part.apply(S, api)
    return S
