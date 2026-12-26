"""Masca's own parts (25 Dec 2026): each has apply(S, api) and is called at the end of masca() in tools/nextregions_scenes.py. line.py draws the road's last 1.7 km down to the sea, land.py and ground.py shape the land (the knife-edge under the village, the shore), kit.py the models,
none.py says which of the map's houses go; way.py measures the road as the app does (line.json: write it again after every change of the road); looks.py turns the rider's head. The palms, white houses, cactus and boats are Lanzarote's kit (tools/timanfaya/kit.py)."""
import importlib

PARTS = ('base', 'village', 'ravines', 'wood', 'towns', 'shore', 'life')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'masca.{p}').apply(S, api)
    return S
