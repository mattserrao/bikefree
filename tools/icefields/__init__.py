"""Icefields Parkway's own parts [icefields treatment, 26 Dec 2026]. The map: squeeze.py (the valley drawn together), plan.py (road, lakes, river, glaciers by hand), road.py → the GPX, way.py (the ride's metres), land.py → the ground, surface.py → what lies and grows on it. In that order, each only when the plan changes.
The scene, called at the end of icefields() in tools/newfive_scenes.py: base, then the parts, each with apply(S, api). template.json: this route's old scene, which Going-to-the-Sun is still made from."""
TEXT = ('A clear September morning on the road between the icefields, its sights drawn together into one ride. From Lake Louise past the mirror of Herbert Lake, up through a burned forest to the bench over Hector Lake, down to the Bow river in its many arms and a meadow where elk are calling. '
        'Then the Crowfoot Glacier hangs over the road, Bow Lake opens turquoise under its own ice, and past the red roof of the lodge the road climbs through golden larches to Bow Summit, where Peyto Lake lies far below the last metre.')


def dress(S, api):
    from importlib import import_module
    from icefields import way as W; api = {**api, 'END': W.END, 'FIN': W.END - 60}      # (the ride's own metres)
    for n in PARTS: import_module(f'icefields.{n}').apply(S, api)
    return S


PARTS = ['base', 'ice', 'places', 'life']
