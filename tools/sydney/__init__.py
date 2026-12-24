"""[sydney treatment, 23 Dec 2026] Sydney's own parts, each with apply(S, api), called at the end of sydney() in tools/australia_scenes.py. All metres here are the ridden lap's own (tools/city_lap.py), after that script has moved them."""
from city_lap import city

C = city('sydney'); M = C.Lap(); END = round(float(M.end), 1)


def dress(S):
    import random
    from . import ground, life, light, sights
    api = dict(END=END, FIN=END - 60, R=random.Random(1932), z=lambda a, b, **o: {'fromM': a, 'toM': b, **o}, it=lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o})
    S['street'] = {'kit': 'models/sydney/street.json', 'kits': [], 'signals': False, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'items': [], 'movers': []}
    for part in (ground, sights, life, light): part.apply(S, api)
    return S
