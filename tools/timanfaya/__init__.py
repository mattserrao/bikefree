"""Lanzarote's own parts [timanfaya treatment, 25 Dec 2026]. The map: plan.py (road, craters, coast, rivers of lava by hand), road.py → the GPX, land.py → the ground, surface.py → what lies on it, way.py (the ride's metres). In that order, each only when the plan changes.
The scene, called at the end of timanfaya() in tools/nextregions_scenes.py: base, fire, places, life, each with apply(S, api). Models: kit.py → models/timanfaya/. Turns of the camera: glances.py."""


class stretches:
    """where each part of the ride begins, by the ride's own metres"""
    GERIA, BODEGA, LAVA, CRATERS, HOLLOW, TUBE, TUBE_END, LAKE, VIEW, GOLFO, VILLAGE, UP, ASH, FIRE = 1700, 3330, 4950, 7300, 8560, 10390, 11090, 10800, 11300, 12900, 13920, 14650, 15100, 17000


def sights(sight):
    from timanfaya import plan
    S = lambda n, x, y, h, w, foot: {**sight(n, *[round(float(v), 5) for v in plan.ll(x, y)], heightM=h, wideM=w), 'footM': foot}; C = {c[0]: c for c in plan.cones()}
    return [S('Montañas del Fuego', C['Caldera del Fuego'][1], C['Caldera del Fuego'][2], 390, 1500, 264), S('Caldera Roja', *C['Caldera Roja'][1:3], 124, 520, 250), S('El Golfo', *plan.LAGOON['c'], 6, 200, 1)]


def dress(S, api):
    import importlib
    for p in ('base', 'fire', 'places', 'life'):
        try: m = importlib.import_module(f'timanfaya.{p}')
        except ModuleNotFoundError as e:
            if e.name != f'timanfaya.{p}': raise
            continue
        m.apply(S, api)
    return S
