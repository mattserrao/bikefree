"""Chicago's scene, part by part (each has apply(S, api)). All metres in here are plan.py's; api['m'] makes the ride's of them. [chicago, 28 Dec 2026]"""
import importlib
from . import land, plan, way
from .plan import CONGRESS, DRIVE, END, FBRIDGE, FOOT, KINZIE, LAKE, LTRACKS, MBRIDGE, MICH, MOUTH, OAK, OFF, OHIO, OVER, RAMP, STATE1, STATE2, UNDER, VANBUREN, WABASH, WACKER1, WACKER2, WBRIDGE, WELLS
from italy_scenes import FINISH_VIEW
HERO = (-930, -60)      # the invented tower, seen from the lake, down Wells Street and behind the fountain


def dress(S):
    E = round(way.END, 1); m = way.m
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': .01}
    S['shoreCellM'] = 5; S['groundMesh'] = {'fineCells': 48, 'easeM': [4.4, 6.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False; S['hairpinWalls'] = {'minDropM': 99}
    S['bridges'] = [{'fromM': m(a), 'toM': m(b), 'name': n, 'style': 'placed', 'halfM': 9 if k == 'drive' else 7} for n, k in (('The river\u2019s mouth', 'drive'), ('Wells Street Bridge', 'wells'), ('Franklin Street Bridge', 'franklin'), ('Michigan Avenue Bridge', 'michigan')) for a, b in [land.DECKS[k]]]
    S['farLand'] = {'file': 'routes/scenes/chicago-far.json', 'nearM': 5200, 'holeM': 3400, 'visibilityM': 90000}
    S['vegetation'].update(forestDensity=0, vergeDensity=0, coverBoost=0); S['vegetation'].get('zones', {}).update(bands=[], town={})
    S['lighting'] = {'baked': 'golden', 'sun': {'elev': 8, 'az': 266}, 'windowM': 5000, 'tune': {'elev': 8, 'az': 266, 'top': '#46649e', 'horizon': '#f0b688', 'sun': '#ffc892', 'hemiSky': '#dccfda', 'hemiGround': '#a88a70', 'hemiI': 1.3, 'sunI': 2.0, 'exposure': 1.06}}; S['timeOfDay'] = 'golden'
    S['road'] = {'markings': 'us', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': .82, 'damp': [[0, 0], [m(LTRACKS) - 200, 0], [m(LTRACKS) + 260, .46], [m(VANBUREN), .5], [m(WABASH), .6], [m(FOOT), .75], [m(STATE1), .7], [m(WACKER2), .55], [m(MICH), .5], [E, .5]], 'sett': [.235, .115], 'zones': [{'fromM': 0, 'toM': E, 'surface': 'fresh', 'tone': 1.0, 'warm': 0, 'edges': False, 'centre': 0}, {'fromM': round(m(OFF) + 14, 1), 'toM': round(m(WELLS) - 16, 1), 'surface': 'brick', 'tone': 1.0, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': 12, 'color': '#a9a69e', 'pattern': 'plain', 'cellM': 5, 'mesh': False} for a, b in ((m(OFF + 20), E),)]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'mirror': {'signs': 1.1, 'shops': .6, 'lamps': .8, 'things': .7, 'view': {'k': 1, 'soft': True, 'damp': True, 'samples': 2, 'keep': 'City houses|Movers|Show lights|Signs|Barrier|Street people|^rider|^Race rider|Fireworks'}}, 'zones': [], 'areas': [], 'lightHighM': [0, 40]}
    S['placeLodM'] = [105, 600]; S['keepClear'] = True; S['viewLanes'] = [{'fromM': 0, 'toM': E, 'widthM': 40}]; S['place'] = []; S['boards'] = []; S['streetFurniture'] = False; S['noGantryM'] = [2880, 15500]
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': 'a city drawn by hand: bridges, river walls, the lower road and the street above it are models (tools/chicago/), looked at from the saddle and from above'} for c in ('verge-step', 'verge-wall', 'mesh-coarse', 'road-floating')] + [{'check': 'road-buried', 'fromM': 11600, 'toM': 11760, 'why': 'Michigan Avenue lies over the lower road here; the floor is a model, looked at from the saddle'}]
    from region_kit import sight
    S['sights'] = [sight(n, *(round(float(v), 6) for v in plan.ll(*p)), topM=t, wideM=w) for n, p, t, w in (('The Meridian Tower', HERO, 300, 40), ('Buckingham Fountain', plan.FOUNTAIN, 45, 86), ('The bridge at Michigan Avenue', plan.at(MBRIDGE), 20, 60))]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 309, 'side': 'right', 'pushM': -14, 'liftM': 5, 'pitchDeg': 6, 'arcM': 5, 'arcUpM': 3, 'clearM': 50, 'swingS': 7, 'holdS': 8}; S['preview'] = {'positionM': round(m(STATE1 + 150)), 'camera': 'chase'}
    api = dict(END=E, m=m)
    for part in ('road', 'city', 'life', 'neon'):
        try: q = importlib.import_module(f'chicago.{part}')
        except ModuleNotFoundError as e:
            if f'chicago.{part}' in str(e): continue
            raise
        q.apply(S, api)
    return S
