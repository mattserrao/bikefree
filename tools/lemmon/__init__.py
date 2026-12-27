"""Mount Lemmon's own parts [lemmon treatment, 26 Dec 2026]. The map: squeeze.py (the mountain drawn together), plan.py (the road and where things are), road.py → the GPX, way.py (the ride's metres), land.py → the ground, surface.py → what lies and grows on it. In that order, each only when the plan changes. Rock: rock_kit.py, models: kit.py, camera: glances.py.
The scene, called at the end of lemmon() in tools/nextregions_scenes.py (the retired Windy Point keeps the rest of that function): base, then the parts, each with apply(S, api)."""
TEXT = ('From Mexico to Canada in one morning, after a night of rain. The Catalina Highway leaves the last houses of Tucson among saguaros and palo verde, swings up through Molino Canyon and the oaks into a gorge of golden granite, and climbs between giant hoodoos to Windy Point, with the whole desert below and balloons over it. '
        'Then come the pines, then the firs, and on the far side of the mountain the cabins and cookies of Summerhaven.')
PARTS = ['base', 'rock', 'places', 'life']


def dress(S, api):
    from importlib import import_module
    from lemmon import way as W; api = {**api, 'END': W.END, 'FIN': W.END - 60}      # (the ride's own metres)
    for n in PARTS: import_module(f'lemmon.{n}').apply(S, api)
    return S
