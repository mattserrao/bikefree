"""Venice's scene, part by part (each has apply(S, api)). All metres in here are plan.py's; api['m'] makes the ride's of them."""
from . import plan, way
from italy_scenes import FINISH_VIEW


def dress(S):
    END = round(way.END, 1); FIN = END - 60; m = way.m
    for k in ('osm', 'places', 'placesFile', 'farLand', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = {}; S['terrainBuild'] = {'own': 'tools/venice/ground.py'}; S['kits'] = []
    S['groundMesh'] = {'fineCells': 32, 'easeM': [4.5, 8]}; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['reflectorPosts'] = False
    S['bridges'] = [{'fromM': m(b['m'] - plan.reach(b) + 2), 'toM': m(b['m'] + plan.reach(b) - 2), 'name': b['name'], 'creek': 'canal', 'style': 'placed', 'halfM': 5} for b in plan.BR]
    S['lighting'] = {'baked': 'morning', 'sun': {'elev': 16, 'az': 72}, 'windowM': 5000, 'tune': {'elev': 16, 'az': 72, 'top': '#4a7fc0', 'horizon': '#f3d9b8', 'sun': '#ffe0b4', 'hemiSky': '#e8edf0', 'hemiGround': '#a8a090', 'hemiI': 1.4, 'sunI': 2.2, 'exposure': 1.08}}; S['timeOfDay'] = 'morning'
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': .9, 'zones': [{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.1, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'asphalt': '#8a8680', 'walk': '#b9b0a0', 'kerb': '#d8d0c0', 'stone': '#b9b0a0', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': 0, 'toM': END, 'left': 3.6, 'right': 3.6, 'walkL': 4.4, 'walkR': 4.4, 'beyond': 'none'}]}
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'zones': [], 'areas': []}; S['streetFurniture'] = False
    S['finishView'] = {**FINISH_VIEW}; S['preview'] = {'positionM': 3600, 'camera': 'chase'}
    api = dict(END=END, FIN=FIN, m=m)
    import importlib
    for part in ('road', 'city', 'life', 'light'):
        try: q = importlib.import_module(f'venice.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S
