"""Monza's scene, part by part (each has apply(S, api)). All metres are the ride's own (rd.py). [monza, 28 Dec 2026]"""
import importlib, json, os
from . import plan, way
from italy_scenes import FINISH_VIEW
m = way.m


def banked():
    """the two bankings (js/world/toolbox/roadside/banked-track.js); the north one goes over the road by a bridge"""
    Z = [{'fromM': m(a), 'toM': m(b), 'easeM': e, 'high': 'left', 'lowM': plan.LOW, 'wideM': plan.WIDE, 'slope': plan.SLOPE, 'curve': plan.CURVE} for a, b, e in plan.BANKS]
    [z.update(walkM=1.4) for z in Z]; Z[0].update(leanK=.72, openings=[{'atM': m(plan.OVER), 'halfM': 6.6, 'headM': 1.2}]); return Z


def woods():
    """each chapter its own kind of wood (js/engine/lombardy-trees.js; the names here are the pack's, routes.js says what each one is)"""
    st = lambda a, b, mix, reach=190, share=.94: {'fromM': m(a), 'toM': m(b), 'reachM': reach, 'share': share, 'mix': mix}
    return {'bands': [{'mix': {'plane0': .12, 'redoak0': .24, 'redoak1': .18, 'pinoak0': .16, 'elm0': .14, 'sugar0': .10, 'ginkgo0': .06}}],
            'stands': [st(0, 860, {'plane0': .6, 'plane1': .4}), st(860, 1470, {'plane0': .55, 'plane1': .45}), st(1470, 2110, {'redoak0': .5, 'redoak1': .3, 'pinoak0': .2}), st(2110, 2620, {'sugar0': 1}), st(2620, 3170, {'ginkgo0': .85, 'redoak1': .15}), st(3300, 3800, {'elm0': .8, 'redoak1': .2}), st(3800, 4760, {'redoak1': .5, 'elm0': .5}), st(4760, 5320, {'redoak0': .5, 'plane1': .5}),
                       st(6010, 6560, {'redoak1': .4, 'pinoak0': .4, 'tupelo0': .2}), st(6560, 7240, {'sugar0': .5, 'pinoak0': .5}), st(7240, 7760, {'plane0': .5, 'plane1': .5}), st(7760, 8240, {'ginkgo0': .6, 'pinoak0': .4}), st(8240, 8800, {'redoak0': .6, 'redoak1': .4}), st(8800, 9360, {'elm0': .5, 'redoak0': .5})]}


def dress(S):
    E = round(way.END, 1)
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite', 'homes', 'oldTown'): S.pop(k, None)
    A = json.load(open(os.path.join(plan.ROOT, 'routes/scenes/centralpark.json')))
    S['terrain'] = 'real-mountain'; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': .01}
    S['groundMesh'] = {'fineCells': 40, 'easeM': [6, 12]}; S['roadAlign'] = {'turns': {'minRadiusM': 20, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False; S['hairpinWalls'] = {'minDropM': 99}
    S['farLand'] = {'file': 'routes/scenes/monza-far.json', 'nearM': 5200, 'holeM': 2900, 'visibilityM': 180000}
    for k in ('packs', 'vegetation', 'trees', 'suite', 'season', 'treelineM', 'treeTileM'): S[k] = A[k]
    S['vegetation'].update(forestDensity=1.0, vergeDensity=.3, windows=None); S['vegetation'].pop('windows'); S['bankedTrack'] = banked(); S['vegetation']['zones'] = {**S['vegetation']['zones'], **woods()}
    S['sights'] = [{'name': 'The north banking', 'lat': plan.ll(*plan.off(6600, -12))[0], 'lon': plan.ll(*plan.off(6600, -12))[1], 'topM': 9, 'wideM': 400}]
    S['lighting'] = {**A['lighting'], 'baked': 'golden', 'sun': {'elev': 9, 'az': 243}}; S['timeOfDay'] = 'golden'
    S['road'] = {'markings': 'it', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': E, 'surface': 'worn', 'tone': 1.05, 'warm': .2, 'edges': False, 'centre': 0}]}
    S['paving'] = []; S['bridges'] = []
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': 'a banked track carried by models over a level bed (js/world/toolbox/roadside/banked-track.js, tools/monza/ground.py): looked at from the saddle and from above'} for c in ('verge-step', 'verge-wall', 'mesh-coarse', 'road-floating')]
    S['place'] = []; S['boards'] = []; S['streetFurniture'] = False; S['placeLodM'] = [105, 600]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 12, 'side': 'left', 'pushM': -20, 'liftM': 8}; S['preview'] = {'positionM': round(m(6600)), 'camera': 'chase'}
    S['company'] = 4
    N, U = S['bankedTrack']; S['lanternWalk'] = {'groups': [{'crest': 0, 'fromM': N['fromM'] + 70, 'toM': N['toM'] - 70, 'everyM': 2.3, 'wakeM': round(E + N['fromM'] - 260), 'aheadM': 190, 'early': .10, 'earlyM': round(E + 2400)}, {'crest': 1, 'fromM': U['fromM'] + 70, 'toM': U['toM'] - 70, 'everyM': 2.3, 'wakeM': round(E + 7450), 'aheadM': 1900, 'early': .16, 'earlyM': round(E + 3900)}]}
    api = dict(END=E)
    for part in ('road', 'wood', 'city', 'life'):
        try: q = importlib.import_module(f'monza.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S
