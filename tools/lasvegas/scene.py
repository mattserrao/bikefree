"""Las Vegas's scene, part by part (each has apply(S, api)). All metres are the ride's own (rd.py). [lasvegas, 28 Dec 2026]"""
import importlib, json, os
from . import plan, way
from italy_scenes import FINISH_VIEW


def dress(S):
    E = round(way.END, 1)
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': .01}
    S['groundMesh'] = {'fineCells': 48, 'easeM': [6, 12]}; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False; S['hairpinWalls'] = {'minDropM': 99}
    S['farLand'] = {'file': 'routes/scenes/lasvegas-far.json', 'nearM': 5200, 'holeM': 3000, 'visibilityM': 120000}
    A = json.load(open(os.path.join(plan.ROOT, 'routes/scenes/lemmon.json'))); S['packs'] = A['packs']; S['vegetation'] = {**A['vegetation'], 'forestDensity': 0, 'vergeDensity': 0, 'coverBoost': 0}; S['vegetation']['zones'] = {k: v for k, v in S['vegetation'].get('zones', {}).items() if k != 'evergreen'}
    S['vegetation'].pop('loneTrees', None)
    if 'suite' in A: S['suite'] = A['suite']
    S['sights'] = [{'name': 'The great lantern', 'lat': round(float(plan.ll(*plan.GLOBE)[0]), 6), 'lon': round(float(plan.ll(*plan.GLOBE)[1]), 6), 'topM': 800, 'wideM': 130}]
    S['lighting'] = {'baked': 'golden', 'sun': {'elev': 9, 'az': 296}, 'windowM': 5000, 'tune': {'elev': 9, 'az': 296, 'top': '#3f5f9c', 'horizon': '#f0a070', 'sun': '#ffb47c', 'hemiSky': '#d8c8d8', 'hemiGround': '#a8866c', 'hemiI': 1.3, 'sunI': 2.0, 'exposure': 1.08}}; S['timeOfDay'] = 'golden'
    S['road'] = {'markings': 'us', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': .6, 'damp': [[0, 0], [E, 0]], 'zones': [{'fromM': 0, 'toM': E, 'surface': 'fresh', 'tone': 1.0, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['paving'] = [{'fromM': 0, 'toM': E, 'reachM': 12, 'color': '#a89c8e', 'pattern': 'plain', 'cellM': 5, 'mesh': False}]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'mirror': {'signs': 1.1, 'shops': .6, 'lamps': .55, 'things': .7, 'view': {'k': 1, 'soft': True, 'keep': 'City houses|Movers|Show lights|^rider|^Race rider|Fireworks|Sky figures|Jet wave water jets'}}, 'zones': [], 'areas': [], 'lightHighM': [631, 110], 'nightGlow': .3}      # (the lamps' light reaches from the lowest street, 631 m over the sea)
    S['viewLanes'] = [{'fromM': 0, 'toM': E, 'widthM': 80}]
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': 'a street circuit between barriers on level ground: what stands beside the road are models (tools/lasvegas/), looked at from the saddle and from above'} for c in ('verge-step', 'verge-wall', 'mesh-coarse', 'road-floating')]
    S['noGantryM'] = [1290, 4700]; S['noStartGantryM'] = [690, 3500]; S['place'] = []; S['boards'] = []; S['streetFurniture'] = False; S['placeLodM'] = [105, 600]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 331, 'side': 'left', 'pushM': -11, 'liftM': 2.4, 'pitchDeg': 1.2, 'wideDeg': -8, 'arcM': 6, 'arcUpM': 3, 'clearM': 60}; S['preview'] = {'positionM': 4200, 'camera': 'chase'}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'asphalt': '#5c5b5e', 'walk': '#b3a898', 'kerb': '#cfc6b6', 'stone': '#b3a898', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': 0, 'toM': E, 'left': 5.0, 'right': 5.0, 'walkL': 3.0, 'walkR': 3.0, 'beyond': 'none'}]}
    api = dict(END=E)
    for part in ('road', 'city', 'life'):
        try: q = importlib.import_module(f'lasvegas.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S
