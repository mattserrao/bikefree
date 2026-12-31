"""Philadelphia's scene, part by part (each has apply(S, api)). All metres in here are the ride's own (rd.py). [philadelphia, 30 Dec 2026]"""
import importlib
from . import land, plan, rd, way
from .rd import LASTSTEP, PK0, PK1, AMERICAN, BOATS, BREWERY, BROAD1, BROAD2, CHESTNUT, COLLEGE, CREST, DELAWARE, ELIN, ELOUT, FAIRMOUNT, FITZWATER, FRANKFORD, FRONT1, GIRARD, HALLIN, HALLOUT, KELLY, LOGANIN, MORRIS, OVAL, PARKWAY, RAMP0, SEDGLEY, was
from italy_scenes import FINISH_VIEW
# how thick the snow falls: heavy at the start, light from the old city on, over when the sun comes up on Fairmount Avenue
SNOW = [(0, 1), (180, .9), (MORRIS, .62), (MORRIS + 330, .50), (FITZWATER, .36), (was(2600), .25), (was(3400), .18), (was(4200), .13), (was(6100), .09), (was(8700), .06), (was(11000), .035), (was(13100), .02), (was(14600), .012), (was(15700), 0)]


def dress(S):
    E = round(way.END, 1)
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': .01}
    S['shoreCellM'] = 5; S['groundMesh'] = {'fineCells': 48, 'easeM': [4.4, 6.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False; S['hairpinWalls'] = {'minDropM': 99}
    S['farLand'] = {'file': 'routes/scenes/philadelphia-far.json', 'nearM': 5200, 'holeM': 3400, 'visibilityM': 90000}
    S['vegetation'].update(forestDensity=0, vergeDensity=0, coverBoost=0); S['vegetation'].get('zones', {}).update(bands=[], town={})
    N = {'elev': 3, 'az': 97, 'top': '#0f1a44', 'horizon': '#2c3a74', 'sun': '#8ea0d8', 'sunI': .35, 'hemiSky': '#7288c8', 'hemiGround': '#4a5068', 'hemiI': 1.35, 'exposure': 1.12}
    S['lighting'] = {'sun': {'elev': 3, 'az': 97}, 'windowM': 5000, 'tune': N}; S['timeOfDay'] = 'golden'; S['season'] = 'winter'
    # the same morning for phones: night, first grey over the river, pink under the railway, the sun on Fairmount Avenue
    S['rideLight'] = [{'fromM': a, 'toM': b, 'to': to} for a, b, to in (
        (was(2600), was(5000), {'top': '#1a2a5c', 'horizon': '#6a6094', 'hemiSky': '#8a98cc', 'hemiI': 1.5}),
        (was(5800), was(8700), {'top': '#2f4680', 'horizon': '#c08a9c', 'sun': '#c8a8c0', 'sunI': .5, 'hemiSky': '#a8b0d4', 'hemiGround': '#6a6a78', 'hemiI': 1.7}),
        (was(9200), was(13100), {'elev': 3, 'top': '#4a6ea8', 'horizon': '#eab09c', 'sun': '#f0c0a8', 'sunI': .9, 'hemiSky': '#c8cce0', 'hemiGround': '#8a8078', 'hemiI': 1.75, 'exposure': 1.08}),
        (was(14900), was(16100), {'elev': 4, 'az': 97, 'top': '#4f78b4', 'horizon': '#ffc88e', 'sun': '#ffbc78', 'sunI': 2.0, 'hemiSky': '#e0d4d8', 'hemiGround': '#a88a70', 'hemiI': 1.35, 'exposure': 1.04}),
        (was(17000), was(19500), {'elev': 8, 'az': 105, 'top': '#4a80c4', 'horizon': '#ffd8a4', 'sun': '#ffd094', 'sunI': 2.4, 'hemiSky': '#e8dede', 'hemiI': 1.3}))]
    S['road'] = {'markings': 'us', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': .86, 'sett': [.20, .105], 'damp': [[0, .6], [MORRIS - 60, .6], [MORRIS + 40, .92], [FITZWATER, .85], [FITZWATER + 200, .6], [GIRARD, .5], [BREWERY, .3], [FAIRMOUNT, .12], [CREST, 0], [E, 0]], 'zones': [{'fromM': a, 'toM': E if b is None else b, 'surface': k, 'tone': t, 'warm': w, 'edges': False, 'centre': 0} for a, b, k, t, w in ((0, MORRIS, 'fresh', 1, 0), (MORRIS, FITZWATER, 'cobble', .50, -.12), (FITZWATER, FRONT1 - 6, 'fresh', 1, 0), (FRONT1 - 6, DELAWARE + 14, 'cobble', .62, -.08), (DELAWARE + 14, ELOUT + 12, 'fresh', 1, 0), (ELOUT + 12, GIRARD - 8, 'cobble', .66, -.06), (GIRARD - 8, RAMP0 - 14, 'fresh', 1, 0), (RAMP0 - 14, None, 'fresh', 2.1, .10))]}
    S['road']['floorM'] = [RAMP0 - 13, E + 40]; S.setdefault('vista', {})['clouds'] = {'count': 1, 'minM': 14000, 'maxM': 15000, 'spanM': 300}      # (the ramp's own slabs are ridden on; phones: no white clouds in the night)
    S['road']['inlay'] = {'spans': [{'fromM': MORRIS * 0, 'toM': MORRIS, 'covers': True}, {'fromM': FITZWATER, 'toM': FRONT1 - 6, 'slabM': 6.0, 'covers': True, 'tint': [.96, .98, 1.02]}, {'fromM': DELAWARE + 20, 'toM': FRANKFORD - 6, 'rails': 3.0, 'covers': True}, {'fromM': FRANKFORD + 6, 'toM': ELOUT, 'covers': True, 'dapple': 0}, {'fromM': GIRARD + 12, 'toM': COLLEGE - 40, 'rails': 3.25, 'both': True}, {'fromM': COLLEGE - 40, 'toM': BREWERY - 60, 'slabM': 6.5, 'covers': True}, {'fromM': BROAD2 + 14, 'toM': HALLIN - 40, 'slabM': 7.0, 'covers': True, 'tint': [1.10, 1.07, 1.03]}]}
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': 12, 'color': '#8f8a84', 'pattern': 'plain', 'cellM': 5, 'mesh': False} for a, b in ((0, BREWERY - 40), (FAIRMOUNT + 20, HALLIN - 80), (HALLOUT + 90, E))] + [{'fromM': HALLIN - 80, 'toM': HALLOUT + 90, 'reachM': 48, 'color': '#a39c90', 'pattern': 'plain', 'cellM': 5, 'mesh': False}]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'mirror': {'signs': 1.1, 'shops': .6, 'lamps': .8, 'things': .7, 'view': {'k': 1, 'soft': True, 'size': .5, 'every': 1, 'samples': 2, 'keep': 'City houses|Movers|Signs|^rider|^Race rider'}}, 'zones': [], 'areas': [], 'lightHighM': [0, 48], 'kitLight': .55, 'peopleLight': 1.5}
    S['placeLodM'] = [105, 600]; S['keepClear'] = True; S['viewLanes'] = [{'fromM': 0, 'toM': E, 'widthM': 40}]; S['place'] = []; S['boards'] = []; S['streetFurniture'] = False; S['noGantryM'] = [0, E]
    S['people'] = {'tempC': -4}
    S['narrows'] = [{'fromM': MORRIS + 150, 'toM': MORRIS + 338, 'leftM': -.45, 'rightM': 2.35}, {'fromM': MORRIS + 338, 'toM': MORRIS + 390, 'leftM': -1.7, 'rightM': 2.7}, {'fromM': MORRIS + 390, 'toM': MORRIS + 520, 'leftM': -.5, 'rightM': 2.35}, {'fromM': MORRIS + 520, 'toM': FITZWATER, 'leftM': -1.7, 'rightM': 2.7}]
    S['petals'] = {'snow': 'lit', 'count': 17000, 'sizeK': 1.45, 'colors': ['#ffffff', '#eef3fb'], 'zones': [q for i, ((a, k), (b, _)) in enumerate(zip(SNOW, SNOW[1:])) for q in ([{'fromM': 0 if i == 0 else a - 40, 'toM': b + 40, 'k': k}] if not a < PK0 < b else [{'fromM': a - 40, 'toM': PK0 - 6, 'k': k}, {'fromM': PK1 + 6, 'toM': b + 40, 'k': k}])]}
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': 'a city drawn by hand: the ramp, the railway, quays and walls are models (tools/philadelphia/), looked at from the saddle and from above'} for c in ('verge-step', 'verge-wall', 'mesh-coarse', 'road-floating')]
    from region_kit import sight
    S['sights'] = [sight(n, *(round(float(v), 6) for v in plan.ll(*p)), topM=t, wideM=w) for n, p, t, w in (('City Hall', plan.TOWER, 179, 40), ('The museum', plan.MUSEUM, 59, 250), ('Independence Hall', plan.e(1300, -125)[:2], 60, 34), ('The great bridge', plan.e(2350, 330)[:2], 60, 300))]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 133.6, 'side': 'left', 'pushM': -12.5, 'wideDeg': -30, 'swingS': 5, 'liftM': .75, 'pitchDeg': .4, 'arcM': .5, 'arcUpM': .3, 'clearM': 60, 'holdS': 11, 'turnDeg': 4, 'emote': 'champion'}
    S['sunkLanes'] = [{'fromM': a, 'toM': b, 'side': s, 'startM': 3.0, 'outM': 14, 'pitM': 3.0} for s in ('left', 'right') for a, b in ((RAMP0 - 6, RAMP0 + 40), (RAMP0 + 34, RAMP0 + 74), (RAMP0 + 68, LASTSTEP + 3))] + [{'fromM': LASTSTEP + 1, 'toM': round(plan.END) + 6, 'side': s, 'startM': 0, 'outM': 20, 'pitM': 1.6} for s in ('left', 'right')]      # (the snow kept under the terrace's floor)
    S['raceDay'] = {'crowd': [], 'noCrowd': [], 'barriers': [], 'kom': [], 'startM': None, 'kmToGo': [], 'flammeRouge': False, 'finishM': E - 12, 'helicopter': False, 'ownArch': 'all'}; S['preview'] = {'positionM': OVAL - 500, 'camera': 'chase'}
    api = dict(END=E, S=S)
    for part in ('road', 'city', 'life'):
        try: q = importlib.import_module(f'philadelphia.{part}')
        except ModuleNotFoundError as e:
            if f'philadelphia.{part}' in str(e): continue
            raise
        q.apply(S, api)
    return S
