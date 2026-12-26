"""Teide's own parts [teide treatment, 26 Dec 2026]: each has apply(S, api) and is called at the end of teide() in tools/nextregions_scenes.py. line.py draws the road's last 200 m, way.py measures the road as the app does (line.json: write it again after every change of the road),
land.py and ground.py shape the land, paint.py its colours, kit.py and rock_kit.py the models, none.py says which of the map's houses go; looks.py turns the rider's head. Palms, white houses, cactus and lava are Lanzarote's (tools/timanfaya/)."""
import importlib

PARTS = ('base', 'village', 'forest', 'crater', 'roques', 'finish', 'life')


def dress(S, api):
    for p in PARTS:
        try: m = importlib.import_module(f'teide.{p}')
        except ModuleNotFoundError as e:
            if e.name != f'teide.{p}': raise
            continue
        m.apply(S, api)
    return S
