"""Venice's scene, part by part (each has apply(S, api)). All metres in here are plan.py's; api['m'] makes the ride's of them."""
from . import plan, way
from italy_scenes import FINISH_VIEW


def dress(S):
    END = round(way.END, 1); FIN = END - 60; m = way.m
    for k in ('osm', 'farLand', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': 5}
    S['shoreCellM'] = 5; S['groundMesh'] = {'fineCells': 32, 'easeM': [3.0, 4.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False
    S['bridges'] = [{'fromM': m(b['m'] - plan.reach(b) + 2), 'toM': m(b['m'] + plan.reach(b) - 2), 'name': b['name'], 'style': 'placed', 'halfM': 5} for b in plan.BR]
    S['farLand'] = {'file': 'routes/scenes/venice-far.json', 'nearM': 5200, 'holeM': 3600, 'visibilityM': 160000}
    S['vegetation'].update(forestDensity=0, vergeDensity=0, coverBoost=0); S['vegetation'].get('zones', {}).update(bands=[], town={}); S.pop('suite', None)
    S['lighting'] = {'baked': 'morning', 'sun': {'elev': 16, 'az': 72}, 'windowM': 5000, 'tune': {'elev': 16, 'az': 72, 'top': '#4a7fc0', 'horizon': '#f3d9b8', 'sun': '#ffe0b4', 'hemiSky': '#e8edf0', 'hemiGround': '#a8a090', 'hemiI': 1.4, 'sunI': 2.2, 'exposure': 1.08}}; S['timeOfDay'] = 'morning'
    from . import land
    stone = lambda a, b, tone=1.0: {'fromM': round(a, 1), 'toM': round(b, 1), 'surface': 'cobble', 'tone': tone, 'warm': 0, 'edges': False, 'centre': 0}; L = [(0, m(land.LEAVE)), (m(land.G0), m(land.G1)), (m(land.GI + 60), m(land.H_GI - 60)), (m(land.H1), m(land.H0)), (m(land.BACK), END)]
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': 1.25, 'sett': [.62, .40], 'damp': [[0, .8], [3000, .66], [5400, .4], [8300, .12], [END, .04]], 'zones': [{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.7, 'warm': 0, 'edges': False, 'centre': 0}] + [stone(a, b, 1.35) for a, b in L]}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'asphalt': '#8a8680', 'walk': '#b9b0a0', 'kerb': '#d8d0c0', 'stone': '#b9b0a0', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': 0, 'toM': END, 'left': 3.6, 'right': 3.6, 'walkL': 4.4, 'walkR': 4.4, 'beyond': 'none'}]}
    from . import land as L_
    S['treeRows'] = [{'fromM': m(a), 'toM': m(b), 'everyM': e, 'lateralM': l, 'sides': 'right', 'species': sp, 'gap': .06, **o} for a, b in ((L_.GI + 6, 8288), (10704, L_.H_GI - 6)) for e, l, sp, o in ((13, 12.6, ['cipresso0', 'cipresso1'], {}), (34, 26, ['pinodom0', 'pinodom1'], {'latToM': 64}))]
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': 30, 'color': '#b3a892', 'pattern': 'plain', 'cellM': 5, 'mesh': False} for a, b in ((0, m(L_.GI - 30)), (m(8290), m(10702)), (m(L_.H_GI + 30), END))]      # (not on the garden island: grass)
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'zones': [], 'areas': []}; S['streetFurniture'] = False
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': END, 'why': w} for c, w in (('road-in-lake', 'an invented city in a lagoon: every metre of road lies on a quay, a causeway or a bridge 1.7 m or more over the water, their walls placed as models (tools/venice/ways.py; looked at from above and from the saddle)'), ('road-floating', 'the same: the quays and ramps under the road’s edge are models, not ground'), ('mesh-coarse', 'the ground beside the quays is under their paving'))]
    S['description'] = 'Along the lamplit Grand Canal, over the Rialto and past St Mark’s, out across the lagoon at sunrise to Burano’s painted houses, and home to a carnival finish.'
    from region_kit import sight; from .plan import ll, off
    S['sights'] = [sight(n, *(round(float(v), 6) for v in ll(*p)), topM=t, wideM=w) for n, p, t, w in (('Rialto Bridge', plan.at(land.RIALTO), 16, 50), ('Santa Maria della Salute', (-400, -385), 76, 96), ('The bell tower of St Mark’s', (0, 2), 98, 14), ('St Mark’s Basilica', (62, 62), 40, 60), ('The Doge’s Palace', (106, -114), 28, 74), ('Burano’s leaning tower', (3346, 2790), 48, 9))]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 98, 'side': 'left', 'pushM': -15, 'liftM': 3, 'pitchDeg': 7, 'arcM': 4, 'arcUpM': 3, 'clearM': 60}; S['preview'] = {'positionM': 3600, 'camera': 'chase'}
    api = dict(END=END, FIN=FIN, m=m)
    import importlib
    for part in ('road', 'city', 'life'):
        try: q = importlib.import_module(f'venice.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S
