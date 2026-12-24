"""[patios treatment, 23 Dec 2026] Alto de Patios, part by part: each file has apply(S, api), called at the end of patios() in tools/nextregions_scenes.py.
road.py (kerbs, pavements, side streets, the banks' walls) · city.py (every house, the city on the plain) · balcony.py (the look-outs over Bogotá) · barrio.py (San Luis, a street) · woods.py (the forest and its finds) ·
top.py (the cafés, the finish) · light.py (the hour). Models: kit.py → models/patios/street.json. Side streets: python3 tools/city_lap.py patios → junctions.json"""
import importlib


def lap():
    """the route in the engine's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    from city_lap import city
    M = city('patios').Lap(); M.geo = M.ll; M.spot = lambda m, right=0: M.ll(*M.off(m, right)); return M


def dress(S, api):
    for p in ('road', 'city', 'balcony', 'barrio', 'woods', 'top', 'light'): importlib.import_module(f'patios.{p}').apply(S, api)
    return S
