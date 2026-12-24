"""[shimanami treatment, 24 Dec 2026] Shimanami Kaidō, part by part: each file has apply(S, api), called at the end of shimanami() in tools/japan_scenes.py.
road.py (surface, kerbs, side streets) · town.py (Imabari's houses) · castle.py (keep, walls, moat, finish) · islands.py (Hakata to the bridges: fields, villages, harbours) · strait.py (the bridges, the tide race) · life.py (people, small things) · light.py (the morning).
Models: kit.py → models/shimanami/street.json. The ground: python3 tools/shimanami/ground.py, once, after tools/build_terrain_grid.py shimanami."""
import functools, importlib, math, os
import numpy as np

RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137. All metres here are those ridden)
PARTS = ('road', 'town', 'castle', 'islands', 'strait', 'life', 'light')
TOWN = (25230, 27660)           # Imabari's streets
QUAY = (25985, 26205)           # its harbour basin, left of the road
CASTLE = dict(at=28300, front=80, back=260, a=28120, b=28450, moat=46, bank=26, top=7.6)      # the castle's island beside the road: metres along (a, b) and out to the right (front, back) of a straight line laid through the last street; the moat round it; from the road to the water


@functools.lru_cache(None)
def lap():
    """the ride in the engine's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    from city_lap import city
    M = city('shimanami').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.geo = M.ll; M.spot = lambda m, right=0: M.ll(*M.off(m, right)); return M


@functools.lru_cache(None)
def frame():
    """the castle's own straight frame: P(along, right) → (x, z), and the way it runs (degrees, a model whose front is −z looks along it)"""
    M = lap(); o = M.at(CASTLE['at']); d = M.at(28380) - M.at(28060); d = d / np.hypot(*d); r = np.array([-d[1], d[0]])
    return lambda a, v: o + d * (a - CASTLE['at']) + r * v, d, r


def yaw(n): return round(math.degrees(math.atan2(-n[0], -n[1])), 2)      # a front that looks along n


def dress(S, api):
    S['street'] = {'kit': 'models/shimanami/street.json', 'kits': [], 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}; S['streetPeople'] = {'seed': 81, 'zones': []}
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(__file__), f'{p}.py')): importlib.import_module(f'shimanami.{p}').apply(S, api)
    return S
