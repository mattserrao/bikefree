"""[rio treatment, 24 Dec 2026] Rio de Janeiro, part by part: each file has apply(S, api), called at the end of rio() in tools/nextregions_scenes.py, in the metres the app reads.
road.py (one carriageway, kerbs, side streets) · city.py (every house off the map) · coast.py (Copacabana, Arpoador, Ipanema, Leblon) · streets.py (what stands in the streets, who walks there) · garden.py (the Botanical Garden's wall, gate and palms) · climb.py (Horto and the forest of Tijuca) · party.py (the carnival, the gliders, the fireworks) · light.py (gold to city lights, what is seen from where)
Models: kit.py → models/rio/street.json; trees: js/engine/rio-trees.js; houses: js/world/toolbox/city/kinds-rio.js. The land: ground.py, run once after tools/build_terrain_grid.py rio. Side streets: python3 tools/city_lap.py rio → junctions.json"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137: 17 m apart at the finish. All metres here are those ridden)

# where one part gives way to the next
FORT, SEA, BEND, GAVEA, WALL, GATE, WALL_END, HORTO, WOODS, BAMBOO, SPRING, FERNS, OPEN, VISTA = 1850, 2570, 5490, 6990, 7700, 7960, 8360, 8740, 10960, (11300, 11520), 12080, (12500, 13300), 13700, 14900


def lap(_c=[]):
    """the ride in the app's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from city_lap import city
        M = city('rio').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.spot = lambda m, right=0: M.ll(*M.off(m, right)); _c.append(M)
    return _c[0]


PARTS = ('road', 'city', 'coast', 'streets', 'garden', 'climb', 'party', 'light')
def dress(S):
    import importlib, random
    M = lap(); api = dict(END=round(M.end, 1), ROOT=ROOT, M=M, R=random.Random(1565))
    S['street'] = {'kit': 'models/rio/street.json', 'signals': False, 'roofs': {'nearM': 70, 'maxH': 46}, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}
    S['treeRows'] = []; S['roadsidePeople'] = []; S['herdSpots'] = []
    for part in PARTS: importlib.import_module(f'rio.{part}').apply(S, api)
    return S
