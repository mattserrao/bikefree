"""[roubaix treatment, 25 Dec 2026] Roubaix's scene, part by part. All metres in the parts are plan.py's; api['m'] makes the ride's of them.
Rebuild, from the repo:  python3 tools/roubaix/plan.py write; python3 tools/build_park_routes.py roubaix      the road, when plan.py changed
                         (cd tools; python3 -m roubaix.ground)                                                 the land and its paint, likewise
                         python3 tools/roubaix/kits.py                                                         the models
                         python3 tools/france_scenes.py roubaix                                                the scene"""
import importlib, json, os
from . import plan, way
from .plan import CH, SECT, C


def dress(S):
    m = way.m; END = round(way.END, 1); FIN = m(plan.FIN)
    for k in ('osm', 'cables', 'buildings', 'mountainRoad', 'scrub', 'hairpinWalls', 'terrainBuild'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['terrainBuild'] = {'lakes': False}; S['kits'] = []; S['places'] = {'buildingsM': 100, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': 5}
    S['farLand'] = {'file': 'routes/scenes/roubaix-far.json', 'nearM': 4200, 'holeM': 3000, 'visibilityM': 90000}; S['groundMesh'] = {'fineCells': 32}; S['switchbacks'] = False; S['reflectorPosts'] = False; S['coastRocks'] = False; S['noHerds'] = True
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 3, 'marginM': 25}}; S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'culverts': None, 'guardwalls': []}; S['mountainRoad'].pop('culverts')
    S['snowLineM'] = 9000; S['treelineM'] = 4000; S['biome'] = 'forest'; S['packs'] = ['lowland', 'alps', 'france', 'italia']; S['sound'] = {'note': 'silent', 'base': {}}
    S['landPaint'] = {'file': 'textures/land/roubaix.webp', 'box': json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paint_box.json'))), 'dry': True, 'nearM': 3.6}
    S['description'] = 'The hardest day in cycling, in one ride. Out of the pit town under its winding tower in a grey dawn, over black cobbles between the slag heaps, dead straight through the Trouée d’Arenberg between walls of people; a storm along the horizon of Mons-en-Pévèle, smoke and frites at the Carrefour de l’Arbre, dust and low gold at Hem. Then the mills, the boulevard, a gate, and a whole lap of the old velodrome with everyone on their feet.'
    S['raceDay'] = {}; S['place'] = []; S['boards'] = []; S['treeRows'] = []; S['paving'] = []; S['bridges'] = []; S['preview'] = {'positionM': m(plan.IN + 40), 'camera': 'chase'}
    S['noGantryM'] = [{'start': m(SECT['arenberg'][0])}, {'start': m(plan.FIN - 500)}]; api = dict(END=END, FIN=FIN, m=m)
    for part in ('light', 'road', 'velodrome', 'town', 'country', 'wayside', 'crowd'):
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), part + '.py')): importlib.import_module(f'roubaix.{part}').apply(S, api)
    K = S['roadKit']; K['shadow'] = {'none': []}; K['items'] += [{k: v for k, v in q.items() if k not in ('m_', 'p_')} for q in api['yard'].items]; K['kits'] = [f'models/roubaix/{n}.json' for n in ('town', 'land') if os.path.exists(os.path.join(plan.ROOT, f'models/roubaix/{n}.json'))]; have = set().union(*[json.load(open(os.path.join(plan.ROOT, f)))['assets'] for f in (K['kit'], *K['kits'])]); lost = {q['asset'] for q in K['items']} - have; assert not lost, lost
    return S
