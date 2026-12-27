"""Cairo's scene, part by part (each has apply(S, api)). All metres in here are plan.py's; api['m'] makes the ride's of them."""
import importlib, os
from . import plan as P, way
from italy_scenes import FINISH_VIEW


def dress(S):
    END = round(way.END, 1); m = way.m
    for k in ('osm', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'suite'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': 5}
    S['shoreCellM'] = 5; S['groundMesh'] = {'fineCells': 32, 'easeM': [3.0, 4.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 3, 'marginM': 25}}; S['switchbacks'] = False; S['noHerds'] = True; S['reflectorPosts'] = False
    S['farLand'] = {'file': 'routes/scenes/cairo-far.json', 'nearM': 5200, 'holeM': 3600, 'visibilityM': 160000}
    # (plants of the dry south, few of them: only Light draws any of these; its trees and grass elsewhere are the engine's and the tree rows')
    import json; D = json.load(open(os.path.join(P.ROOT, 'tools/merzouga/template.json'))); S['vegetation'] = json.loads(json.dumps(D['vegetation'])); S['vegetation'].update(forestDensity=0, vergeDensity=0, coverBoost=0); S['vegetation']['windows'].pop('at', None); S['vegetation']['zones'].update(bands=[], town={}); S['packs'] = D['packs']; S['biome'] = 'desert'
    S['palette'].update(grass='#d8b684', meadow='#cfae7a', rock='#b9764f', cliff='#a9623f', sand='#e0bf8c', shrub='#d4ab88', forest='#c0a07c', canopy='#9a8656', hay='#e0b884', farmland='#7d9a42', village='#c79a6c', farTint='#cfa98a', scree='#c08a5c', cutRock='#b8603f', argillite='#9a4f36', turfNeutral=1, alpineScree=0, villageAmount=.8, desert=1)
    S['lighting'] = {'tune': {'elev': 9, 'az': 264, 'top': '#5a7fb0', 'horizon': '#ffc98a', 'sun': '#ffc27a', 'hemiSky': '#e6d6cc', 'hemiGround': '#b08a62', 'hemiI': 1.35, 'sunI': 2.3, 'exposure': 1.05}}; S['timeOfDay'] = 'afternoon'
    L = lambda a, b, **o: {'fromM': m(a), 'toM': m(b), 'to': o}      # (the same evening for phones and Light, where the engine's own sky does not run)
    S['rideLight'] = [L(P.BR0, P.EDGE + 600, elev=7, az=262, top='#5a78b0', horizon='#ffbe78', sun='#ffb866', sunI=2.2), L(P.VIEW, P.MOUTH - 700, elev=4, az=256, top='#5c6aa8', horizon='#ff9a5a', sun='#ff9a50', sunI=2.0, hemiSky='#e8c8c0', hemiGround='#a87850', hemiI=1.25), L(P.MOUTH - 500, P.PASS - 300, elev=3, az=262, top='#4a5698', horizon='#e88a80', sun='#ff9a70', sunI=1.2, hemiSky='#b8b0d0', hemiGround='#8a6050', hemiI=1.25, exposure=1.0),
                      L(P.PASS + 100, P.TEMPLE0 - 100, elev=2, az=266, top='#26346e', horizon='#8a78a8', sun='#c8a8c0', sunI=.55, hemiSky='#7a86c0', hemiGround='#6a5a58', hemiI=1.6, exposure=1.12), L(P.TEMPLE0, P.SPHINXM - 500, top='#141c44', horizon='#3e4680', sun='#a0a8d8', sunI=.5, hemiSky='#7482c4', hemiGround='#8a6a50', hemiI=1.9, exposure=1.25)]
    S['weather'] = {'presets': ['clear'], 'labels': {}}
    fresh = lambda a, b, **o: {'fromM': m(a) if a else 0, 'toM': m(b) if b < P.END else END, 'surface': 'fresh', 'edges': False, **o}; cob = lambda a, b, tone=1.0: {**fresh(a, b), 'surface': 'cobble', 'tone': tone, 'warm': .4, 'centre': 0}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [cob(0, P.QUAY - 40, 1.25), fresh(P.QUAY - 40, P.BR0, tone=1.1, warm=.2, centre=0), fresh(P.BR0, P.TEMPLE0 - 120, tone=1.15, warm=.3, centre=1), cob(P.TEMPLE0 - 120, P.END, 1.3)]}
    S['shoreRocks'] = {'share': 0, 'color': '#b09a70'}; S['roadStub'] = {'lengthM': 1}; S['streetFurniture'] = False
    S['description'] = 'Out of old Cairo’s lantern-lit lanes, over the Nile and into the desert at sunset, up a red canyon and through an ancient temple to the foot of the pyramids by night.'
    from region_kit import sight
    S['sights'] = [sight(n, *(round(float(v), 6) for v in P.ll(*p)), topM=t, wideM=w) for n, p, t, w in (('The Great Pyramid', P.PYR['Khufu'][:2], 253, 322), ('The Pyramid of Khafre', P.PYR['Khafre'][:2], 256, 300), ('The Pyramid of Menkaure', P.PYR['Menkaure'][:2], 168, 190), ('The Step Pyramid', P.STEP[:2], 130, 170), ('The Great Sphinx', P.SPHINX[:2], 70, 30), ('The Citadel', P.CITADEL[:2], 132, 120))]
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 1, 'side': 'left', 'pushM': -14, 'liftM': 2, 'pitchDeg': 6, 'arcM': 4, 'arcUpM': 3, 'clearM': 60}; S['preview'] = {'positionM': 10900, 'camera': 'chase'}
    S['qcAccept'] = []
    api = dict(END=END, FIN=END - 60, m=m)
    for part in ('road', 'city', 'country', 'desert', 'canyon', 'giza', 'life'):
        if os.path.exists(os.path.join(os.path.dirname(__file__), part + '.py')): importlib.import_module(f'cairo.{part}').apply(S, api)
    return S
