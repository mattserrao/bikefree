"""Aoraki's own parts [aoraki treatment, 26 Dec 2026]. The map: plan.py (the last kilometres, the mountain's place, river, tarn, lakes by hand), road.py → the GPX, way.py (the ride's metres), mountain.py (Aoraki's shape), land.py → the ground, then mountain.py again → its skin, surface.py → what lies and grows on the land. In that order, each only when the plan changes.
The scene, called at the end of aoraki() in tools/newzealand_scenes.py: each part has apply(S, api). template.json: this route's old scene, which Hunza is still made from."""
PARTS = ['base', 'water', 'places', 'life']


def dress(S, api):
    from importlib import import_module
    from aoraki import way as W; api = {**api, 'END': W.END, 'FIN': W.END - 60, 'W': W}
    for n in PARTS: import_module(f'aoraki.{n}').apply(S, api)
    return S
