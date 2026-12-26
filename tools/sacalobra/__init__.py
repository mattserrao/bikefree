"""Sa Calobra's own parts (26 Dec 2026): each has apply(S, api) and is called at the end of sacalobra() in tools/spain_scenes.py. line.py sets the road 24.8 m lower, land.py and ground.py shape the land (the cove, the rock gap, the knot's hillside),
rock_kit.py the great rock, kit.py the models; way.py measures the road as the app does (line.json: write it again after every change of the road); looks.py turns the rider's head."""
import importlib, os

PARTS = tuple(p for p in ('base', 'cove', 'terraces', 'gap', 'snake', 'knot', 'pass_', 'life') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), p + '.py')))


def dress(S, api):
    for p in PARTS: importlib.import_module(f'sacalobra.{p}').apply(S, api)
    return S
