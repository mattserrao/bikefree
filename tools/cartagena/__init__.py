"""[cartagena treatment, 23 Dec 2026] Cartagena, part by part: each file has apply(S, api), called at the end of tools/colombia_scenes.py for this route, in the metres the app reads.
road.py (one carriageway, kerbs, side streets) · city.py (every house off the map) · coast.py (beach, bay walls, boats, the sea wall road) · dress.py (what stands in the streets, people) · light.py (sunset to lamplight).
Models: kit.py → models/cartagena/street.json. The land: ground.py, run once after tools/build_terrain_grid.py cartagena. Side streets: python3 tools/city_lap.py cartagena → junctions.json"""
import math, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137: 19 m apart at the end of this lap. All metres here are those ridden)
OLD = ((494, 594), (5087, 5821), (15314, 16608))      # the old streets, which bring their own houses and pavements (scene "oldTown")


def lap(_c=[]):
    """the lap in the engine's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from city_lap import city
        M = city('cartagena').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.spot = lambda m, right=0: M.ll(*M.off(m, right)); _c.append(M)
    return _c[0]


PARTS = ('road', 'city', 'coast', 'dress', 'light')
def apply(S):
    import importlib, random
    M = lap(); api = dict(END=round(M.end, 1), ROOT=ROOT, M=M, R=random.Random(1533))
    S['street'] = {'kit': 'models/cartagena/street.json', 'signals': False, 'roofs': {'nearM': 70, 'maxH': 44}, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}
    for part in PARTS: importlib.import_module(f'cartagena.{part}').apply(S, api)
    return S
