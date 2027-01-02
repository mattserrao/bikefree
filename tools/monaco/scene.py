"""Monaco's scene, part by part (each has apply(S, api)). All metres in here are plan.py's; api['m'] makes the ride's of them. [monaco, 27 Dec 2026]"""
import importlib
from . import land, plan, rd, way
from .plan import CHICANE, DEVOTE, END, HAIRPIN, LAST, MASSENET, MIRABEAU, POOL, PORTIER, RASCASSE, SQUARE, TABAC, TUN0, TUN1
from italy_scenes import FINISH_VIEW


def dress(S):
    E = round(way.END, 1); m = way.m
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': .01}
    S['shoreCellM'] = 5; S['groundMesh'] = {'fineCells': 48, 'easeM': [4.4, 6.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False; S['hairpinWalls'] = {'minDropM': 99}
    S['farLand'] = {'file': 'routes/scenes/monaco-far.json', 'nearM': 5200, 'holeM': 3000, 'visibilityM': 120000}; S['packs'] = ['italia']
    import json, os      # (the coast's own plants and trees, as Amalfi has them)
    A = json.load(open(os.path.join(plan.ROOT, 'routes/scenes/amalfi.json'))); S['vegetation'] = A['vegetation']; S['suite'] = A['suite']; S['vegetation'].update(forestDensity=.55, vergeDensity=0, coverBoost=0); S['vegetation']['zones'].update(bands=[{'maxM': 9000, 'mix': {'pinodom': .46, 'leccio': .26, 'cipresso': .14, 'olivo': .14}}], town={'pinodom': .6, 'cipresso': .4})
    S['lighting'] = {'baked': 'golden', 'sun': {'elev': 20, 'az': 262}, 'windowM': 5000, 'tune': {'elev': 20, 'az': 262, 'top': '#4a7fc0', 'horizon': '#f3d9b8', 'sun': '#ffe0b4', 'hemiSky': '#e8edf0', 'hemiGround': '#a8a090', 'hemiI': 1.4, 'sunI': 2.2, 'exposure': 1.08}}; S['timeOfDay'] = 'golden'
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': .7, 'damp': [[0, 0], [E, 0]], 'zones': [{'fromM': 0, 'toM': E, 'surface': 'fresh', 'tone': 1.0, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['paving'] = [{'fromM': 0, 'toM': E, 'reachM': 12, 'color': '#b3aca0', 'pattern': 'plain', 'cellM': 5, 'mesh': False}]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'mirror': {'signs': 1.1, 'shops': .6, 'lamps': .9, 'things': .7, 'view': {'k': 1}}, 'zones': [], 'areas': [], 'lightHighM': [0, 60]}
    S['vista']['rock'].update(ribs=0, ledges=0, scree=0, cuts=0) if 'vista' in S else None; S['cityBlocks']['lightSpots'] = [{'x': rd.xz(*p)[0], 'z': rd.xz(*p)[1], 'r': r, 'color': '#ffd9a4', 'p': .8} for p, r in (((138, 366), 26), ((160, 340), 22), ((176, 390), 20), ((232, 345), 20), ((250, 270), 20))] + [{'x': rd.xz(*rd.at(m))[0], 'z': rd.xz(*rd.at(m))[1], 'r': 12, 'color': '#ffd9a4', 'p': .75} for m in range(1484, 1924, 15)]
    S['rocks'] = {'kind': 'karst', 'amount': .7, 'sizeM': 9, 'veg': .15, 'crags': 0}
    S['noGantryM'] = [2330, 880]; S['noStartGantryM'] = [150]      # (the climb's first arch hid Sainte-Devote)
    S['placeLodM'] = [105, 600]
    S['keepClear'] = True; S['viewLanes'] = [{'lat': round(plan.ll(*p)[0], 7), 'lon': round(plan.ll(*p)[1], 7), 'widthM': 44} for p in ((180, 330), (160, 352), (142, 368), (190, 372), (200, 300), (215, 270), (236, 330), (165, 395))] + [{'fromM': 0, 'toM': E, 'widthM': 24}, {'fromM': 0, 'toM': 700, 'widthM': 76}, {'fromM': 2960, 'toM': E, 'widthM': 76}]
    S['sculptedRock'] = {'file': 'models/monaco/rock.bin.gz', 'nearM': 260, 'farM': 800, 'reachM': 5000, 'overLand': True, 'phone': {'_vrachos': .11}, 'phoneBeds': 1}      # the Rock (rock.py)
    S['summitLight'] = {'azDeg': 12, 'upDeg': -22, 'color': '#ffcf9c', 'softM': 30, 'assets': 'none', 'rock': 'rocher.*', 'ground': False, 'laps': True, 'keys': [[0, 0, .16], [round(3 * E + 200), 0, .16], [round(3 * E + 2000), 0, .5], [round(4 * E), 0, .75], [round(5 * E), 0, .8]]}      # floodlit from lap 4 on; by day a breath of light thrown back by the harbour, for the face looks north
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': 'a street circuit between barriers: quays, retaining walls and stands beside the road are models (tools/monaco/ways.py, city.py), looked at from the saddle and from above'} for c in ('verge-step', 'verge-wall', 'mesh-coarse', 'road-floating', 'road-in-lake')]
    S['place'] = []; S['boards'] = []; S['streetFurniture'] = False
    from region_kit import sight
    S['sights'] = [sight(n, *(round(float(v), 6) for v in plan.ll(*p)), topM=t, wideM=w) for n, p, t, w in SIGHTS]
    FIN = 112      # over the harbour, its yachts and the pool's bends, the Rock at the right
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': FIN, 'side': 'right', 'pushM': 12, 'liftM': 19, 'pitchDeg': -7, 'arcM': 6, 'arcUpM': 3, 'clearM': 60, 'swingS': 7, 'holdS': 6}; S['preview'] = {'positionM': round(m(SQUARE - 60)), 'camera': 'chase'}
    api = dict(END=E, m=m)
    for part in ('road', 'city', 'life'):
        try: q = importlib.import_module(f'monaco.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S


SIGHTS = [('The Casino', (104, 402), 78, 66), ('The Prince’s Palace', (-322, -540), 110, 232), ('Sainte-Dévote chapel', (-250, 92), 26, 14), ('The harbour', (0, -140), 14, 260)]
