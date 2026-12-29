"""Guanajuato's scene, part by part (each has apply(S, api)). All metres in here are the ride's own (rd.py). [guanajuato, 28 Dec 2026, after tools/monaco/scene.py]"""
import importlib, json, os
from . import land, plan, rd, way
from .rd import K, CANDLE0, CANDLE1, DAM, GARDENS, LOOKOUT, MARKET, MID0, MID1, PASEO, RAVINE, RIDGE, THEATRE, UNDER0, UNDER1
from italy_scenes import FINISH_VIEW


def dress(S):
    E = round(way.END, 1); LL = lambda p: dict(zip(('lat', 'lon'), (round(v, 7) for v in plan.ll(*p))))
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': .01}
    S['groundMesh'] = {'fineCells': 48, 'easeM': [4.4, 6.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False; S['hairpinWalls'] = {'minDropM': 99}
    S['farLand'] = {'file': 'routes/scenes/guanajuato-far.json', 'nearM': 5200, 'holeM': 3000, 'visibilityM': 90000}
    A = json.load(open(os.path.join(plan.ROOT, 'routes/scenes/lemmon.json'))); S['packs'] = A['packs']; S['vegetation'] = A['vegetation']; S['suite'] = A['suite']; V = S['vegetation']; V.pop('loneTrees', None); V.update(forestDensity=.22, vergeDensity=0, coverBoost=.6, canopyM=7)
    mix = {'olivo': .55, 'leccio': .3, 'paloverde': .15}; V['zones'].update(bands=[{'mix': mix}], town={'olivo': .6, 'leccio': .4}, broadleaf={'leccio': .6, 'olivo': .4}, conifer={'leccio': 1}, alpine={'leccio': 1})
    S['lighting'] = {'sun': {'elev': 16, 'az': 286}, 'tune': {'elev': 16, 'az': 286, 'top': '#4f7fb8', 'horizon': '#f6d3a4', 'sun': '#ffd8a0', 'hemiSky': '#e6e4e0', 'hemiGround': '#b09a80', 'hemiI': 1.4, 'sunI': 2.1, 'exposure': 1.08}}; S['timeOfDay'] = 'golden'
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'one': 1, 'summer': 1, 'sett': [.24, .16], 'arch': 0, 'wear': .9, 'settRough': -.85, 'damp': [[0, 0], [E, 0]], 'zones': [{'fromM': a, 'toM': E if b is None else b, 'surface': k, 'tone': n, 'warm': .12, 'edges': False, 'centre': 0} for a, b, k, n in ((0, LOOKOUT - 330, 'cobble', 1.02), (LOOKOUT - 330, K(7010), 'fresh', 1.05), (K(7010), None, 'cobble', 1.02))]}
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': 15 if a == LOOKOUT - 345 else 12, 'color': '#a89c8c', 'pattern': 'plain', 'cellM': 5, 'mesh': False} for a, b in ((0, K(2325)), (LOOKOUT - 345, LOOKOUT + 96), (K(5420), E))]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'mirror': {'signs': 1.1, 'shops': .6, 'lamps': .8, 'things': .7, 'view': {'k': 1, 'soft': True, 'size': .62, 'every': 3, 'keep': 'City houses|Movers|Street people|, far( off)?$|Paper lanterns|Trail of petals|^rider|^Race rider|Fireworks|Lamp rise|Flood'}}, 'zones': [], 'areas': [], 'lightHighM': [2000, 2110]}
    if 'vista' in S: S['vista']['rock'].update(ribs=0, ledges=0, scree=0, cuts=0)
    S['rocks'] = {'kind': 'granite', 'amount': .3, 'sizeM': 5, 'veg': .3, 'crags': 0}
    S['noGantryM'] = []; S['placeLodM'] = [105, 600]; S['keepClear'] = True; S['viewLanes'] = [{'fromM': 0, 'toM': E, 'widthM': 24}, {'fromM': LOOKOUT - 460, 'toM': LOOKOUT + 120, 'widthM': 90}]
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': 'a town in a ravine: sunk streets, retaining walls and terraces beside the road are models (tools/guanajuato/ways.py, city.py), looked at from the saddle and from above'} for c in ('verge-step', 'verge-wall', 'mesh-coarse', 'road-floating', 'road-in-lake')]
    S['people'] = {'tempC': 22}; S['place'] = []; S['boards'] = []; S['streetFurniture'] = False
    from region_kit import sight
    S['sights'] = [sight(n, *(round(float(v), 6) for v in plan.ll(*p)), topM=t, wideM=w) for n, p, t, w in SIGHTS]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 119, 'side': 'left', 'pushM': 44, 'pushDeg': 104, 'swingS': 8, 'liftM': 5, 'pitchDeg': 5, 'arcM': 5, 'arcUpM': 2, 'clearM': 60, 'lap': {'bearingDeg': 119, 'pushM': 19, 'pushDeg': 50, 'swingS': 6}}; S['preview'] = {'positionM': LOOKOUT - 60, 'camera': 'chase'}
    api = dict(END=E)
    for part in ('road', 'city', 'life'):
        try: q = importlib.import_module(f'guanajuato.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S


SIGHTS = [('The basilica', land.BASILICA[0], 2070, 30), ('Teatro Ju\u00e1rez', land.THEATRE_[0], 2038, 34), ('The market hall', land.MARKETHALL[0], 2026, 60), ('Presa de la Olla', (960, -1486), 2094, 160)]
