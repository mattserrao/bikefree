"""[madrid treatment, 24 Dec 2026] Madrid, part by part: each file has apply(S, api), called at the end of madrid() in tools/spain_scenes.py.
road.py (one surface, kerbs, the garden between the two ways, side streets) · city.py (the rows of houses, what goes off the map) · sights.py (Cibeles, its palace, Neptuno, Colón, Callao, Atocha, the museum) ·
life.py (lamps, trees, terraces, stalls, people, small finds) · light.py (gold to lit evening, the signs, the fountains). Models: kit.py → models/madrid/street.json, sights_kit.py → models/madrid/sights.json, then tools/pack_kit.py;
houses: tools/blender/town/town_madrid.py → models/town/town-md.json. Side streets: python3 tools/city_lap.py madrid → junctions.json"""
import importlib, os

RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137: 7 m apart at the end of this lap. All metres here are those ridden)
PARTS = ('road', 'city', 'sights', 'life', 'light')
_M = None


def lap():
    """the lap in the engine's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    global _M
    if _M is None: from city_lap import city; _M = city('madrid').Lap(); _M.D = _M.D * RODE; _M.end = float(_M.D[-1]); _M.spot = lambda m, right=0: list(_M.ll(*_M.off(m, right)))[:2]
    return _M


def dress(S, api):
    S['street'] = {'kit': 'models/madrid/street.json', 'kits': [], 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}; S['streetPeople'] = {'seed': 74, 'zones': []}
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(__file__), f'{p}.py')): importlib.import_module(f'madrid.{p}').apply(S, api)
    return S
