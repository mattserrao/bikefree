"""The scene itself: what fuji() in tools/japan_scenes.py was, on the new line, then the parts."""
import json, os, random
from importlib import import_module
from . import GAL, GATE, G1, G2, G3, G4, JUK, K1, OKU, ONI, PARTS, WOODS as W, way


def build(H):
    """H: the names of tools/japan_scenes.py (its helpers, shared by the row)"""
    I, base, spring, suite, race, info, town, alt, FV, kit, JP, HANA, HOSHI, CROWNS, ROLES, SWAP, TREES = (H[k] for k in ('I', 'base', 'spring', 'suite', 'race', 'info', 'town', 'alt', 'FINISH_VIEW', 'kit', 'JP', 'HANA', 'HOSHI', 'CROWNS', 'ROLES', 'SWAP', 'TREES')); END = int(way.END); FIN = END - 60
    S = base('fuji', 'Mount Fuji', 'Fujiyoshida, Yamanashi, Japan',
             'The sacred mountain at first light. A shopping street with its lamps still on, dead straight at the cone; cherries, red pines on old lava, then up into the cloud. Above it the sun comes up, the mountain lays its shadow on a white sea, and the road runs out over black cinder to the Fifth Station and ends riding straight at the snow.', 8303, ['models/nippon/fuji.json'])
    S['osm'].update(corridorM=1000); S['places'].update(buildingsM=260, none=[[*(round(v, 5) for v in way.at(m)), 130] for m in range(0, 1300, 130)] + [[*(round(v, 5) for v in way.at(m)), 420] for m in range(1450, END, 500)] + [[35.394276, 138.73261, 500]], lanes=False); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'a street waking up, bush warblers; higher up only wind; drums and shouting at the Fifth Station', 'base': {'woods': .4, 'open': .25}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 14, 'az': 92}, 'windowM': 6500, 'tune': {'exposure': 1.06, 'top': '#4b7fc4', 'horizon': '#e6d5cb', 'sun': '#ffe2bd', 'hemiSky': '#f3eff2', 'hemiGround': '#b9a896', 'hemiI': 1.6}}
    S['effects'] = {'canopyShade': {'strength': .75}, 'grade': {'saturation': 1.08, 'contrast': .08, 'warm': .05, 'lift': .015, 'sun': 1.12, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#7e8c50', 'meadow': '#8b9558', 'rock': '#4e4541', 'cliff': '#4a403c', 'cutRock': '#463c38', 'scree': '#54453e', 'forest': '#5c6b46', 'canopy': '#3c5032', 'shrub': '#66703f', 'water': '#4f7f94', 'shallowWater': '#7fa5a8', 'hay': '#b3a870', 'farmland': '#7e8c50', 'village': '#8b8a84', 'villageAmount': 0, 'snow': '#f4f8ff', 'farTint': '#a3b2c6', 'farTintAmount': .34, 'alpineScree': .95}
    S['snowLineM'] = 2560; S['treelineM'] = 2300; S['packs'] = ['japan', 'alps', 'norge']
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 110000, 'airDensity': .00004, 'airFalloff': .0011}
    S['vista'] = {'rock': {'ribs': .55, 'ledges': .1, 'scree': .8, 'cuts': .4}, 'snow': {'gullies': .9, 'ledges': .3, 'blanket': 1}, 'meadow': {'mottle': .5}, 'forest': {'crowns': 1.0, 'boost': 1.5}, 'haze': {'strength': .1, 'rangeM': 30000, 'falloffM': 1500, 'blue': .5}, 'ridgeInk': {'strength': .26, 'thresh': .22, 'startM': 600}, 'clouds': {'count': 6, 'minM': 9000, 'maxM': 18000, 'spanM': 500}}
    S['farLand'] = {'file': 'routes/scenes/fuji-far.json', 'nearM': 13000, 'holeM': 5000, 'visibilityM': 170000}
    S['groundMesh'].update(easeM=[9, 32], fineRoad=True); S['buildingKit'] = kit([{'fromM': 0, 'preset': 'shima', 'roofs': {'tile': 1}}], reachM=4200); S['homes'] = {'set': 'japan', 'map': [], 'seed': 430}
    S['andenes'] = {'fromM': 0, 'toM': 10, 'widthM': 1.5, 'frontM': 22, 'reachM': 500, 'streetsM': 30, 'zones': [], 'forecourts': []}
    Z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.15, 'warm': .04, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [Z(0, 1200, pavedM=6.8, centre=0), Z(1200, GATE, pavedM=6.8), Z(GATE, 13460, surface='worn', tone=1.18, pavedM=6.8), Z(13460, END, surface='worn', tone=1.2, pavedM=6.8, patches=.15)]}
    S['verge']['markers']['climbs'] = [{'name': 'Fuji Subaru Line', 'fromM': 0, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 14400, 'toM': END - 420, 'density': .4}]
    S['roadStub'] = {'lengthM': .6, 'markings': 'none'}      # (the square begins at the line)
    S['mountainRoad'].update(guardwalls=[{'fromM': 5400, 'toM': 26200, 'style': 'wbeam', 'dropM': 3.5, 'openAtBuildingsM': 14, 'minRunM': 60, 'tidy': True}], culverts={'fromM': 2720, 'toM': 25300, 'minDepthM': 3, 'maxCount': 30}, chevrons={'fromM': 3400, 'toM': 25300, 'chevronDeg': 60})
    pad = lambda m, side, w, n: {'atM': m, 'side': 'right' if side == 'right' else 'inland', 'widthM': w, 'lengthM': n, 'style': 'asphalt'}
    S['lookouts'] = [pad(JUK, 'right', 13, 64), pad(G4, 'left', 17, 92), pad(OKU, 'left', 13, 72)]      # (three draw calls each, all along the route: only where there is a view)
    S['paving'] = []; S['sites'] = []; S['treeRows'] = []; S['viewLanes'] = []; S['place'] = []; S['keepClear'] = True
    alp = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'alpedhuez', 'template.json')))['suite']['trees']
    S['suite'] = suite(.12, 'red pine and cherry at the foot, oak and larch, then fir and white birch, wind-bent larch on the cinder', .24, ('#8fa25a', '#a0ac66', '#7f9450', '#b3b274'), .04); S['suite']['trees'] = {**{k: v for k, v in alp.items() if k.startswith(('aspruce', 'afir', 'alarch', 'pinmugo'))}, **TREES, 'bjork0': 'bjork', 'bjork1': 'bjork', 'arolle0': 'krummholz', 'arolle1': 'krummholz', 'rogn0': 'bjork'}
    S['raceDay'] = race(FIN, END, [(40, 160, .5, 2, .8, 'Fujiyoshida'), (23320, 23480, .4, 2, .9, 'Okuniwa'), (HOME_ - 30, HOME_ + 110, .7, 2, .94, 'Gogōme'), (FIN - 160, FIN + 50, 1.1, 3, .98, 'Fuji Gogōme')], ['富士山', 'FUJI ♥', '五合目', 'あと少し!', '日本一'], 83, [JP] * 5 + [HANA, HOSHI], kom=[(FIN - 10, '富士山五合目')])
    S['raceDay'].update(kmToGo=[20, 15, 10, 5, 4, 3, 2], paint=[{'fromM': a, 'toM': b, 'perKm': 22, 'words': .85} for a, b in ((23300, 23520), (HOME_, FIN - 120))]); S['raceDay']['barriers'] = [{'fromM': FIN - 200, 'toM': END}]
    S['boards'] = [info(GATE - 110, '富士スバルライン|Fuji Subaru Line', '料金所'), info(K1 - 60, '一合目下|Below the 1st Station', '1,291 m', side='left'), alt(G1, '一合目|1st Station', 1440), alt(G2 - 20, '二合目|2nd Station', 1596), info(JUK - 60, '樹海台|Jukaidai', '1,663 m'), alt(G3, '三合目|3rd Station', 1786),
                   alt(G4 - 75, '四合目 大沢|Ōsawa', 2020), info(OKU - 60, '奥庭|Okuniwa', '2,230 m', side='left'), info(ONI - 40, '御庭|Oniwa', '2,242 m', side='left')]
    S['life'].update(eagles=3, ravens=6); S['placeTrim'] = True; S['placeLodM'] = [80, 280]
    S['finishView'] = {**FV, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': round(way.head(END - 30)), 'side': 'right', 'turnDeg': 0, 'pushM': -8, 'liftM': 1.0, 'pitchDeg': 13, 'arcM': 2, 'arcUpM': 1}
    S['noGantryM'] = [{'start': 13260}, 19910, END]      # (the cone stands behind the one, the other comes just past the station)
    S['preview'] = {'positionM': 26480, 'camera': 'chase'}
    api = {'H': H, 'R': random.Random(83), 'END': END, 'FIN': FIN, 'W': W}
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(__file__), f'{p}.py')): import_module(f'fuji.{p}').apply(S, api)
    return S


from . import HOME as HOME_
