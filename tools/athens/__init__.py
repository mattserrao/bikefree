"""[athens treatment, 24 Dec 2026] Marathon to Athens, part by part: each file has apply(S, api), called at the end of athens() in tools/greece_scenes.py.
road.py (surface, kerbs, the avenue's two carriageways, side streets) · city.py (every house) · sights.py (the Acropolis, Lycabettus, what the avenue passes) · country.py (km 0-29: olives, the tomb, the sea road, vines) ·
life.py (lamps, standing traffic, people, small finds, torches) · light.py (gold to blue hour). Models: kit.py → models/athens/street.json, sights_kit.py → models/athens/sights.json; then tools/pack_kit.py. Side streets: python3 tools/city_lap.py athens → junctions.json"""
import importlib

RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137: 47 m apart at the end of this ride. All metres here are those ridden)
PARTS = ('road', 'city', 'sights', 'country', 'life', 'light')


def lap():
    """the ride in the engine's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    from city_lap import city
    M = city('athens').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.geo = M.ll; M.spot = lambda m, right=0: M.ll(*M.off(m, right)); return M


def dress(S, api):
    import os
    S['street'] = {'kit': 'models/athens/street.json', 'kits': [], 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}; S['streetPeople'] = {'seed': 42, 'zones': []}
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(__file__), f'{p}.py')): importlib.import_module(f'athens.{p}').apply(S, api)
    return S
