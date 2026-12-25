"""What every part stands on: colours, the morning, what is planted, the road, the words. (The engine's own light, ground and undergrowth: js/engine/routes.js "goingtothesun".)"""
import json, os
from . import PASS, LOOP, WEST, EAST, SIYEH, JACKSON, FOOT, squeeze as Q, way as W
OLD = json.load(open(os.path.join(Q.ROOT, 'routes/presets/sources/goingtothesun.json')))      # (the scene as it was kept by hand)
near = lambda la, lo: tuple(round(float(v), 6) for v in Q.squeeze(la, lo))
top = lambda z: round(float(Q.height(z)))


def apply(S, api):
    END, FIN, zones, climbs = (api[k] for k in ('END', 'FIN', 'zones', 'climbs'))
    S['kits'] = ['models/goingtothesun/park.json', 'models/vehicles/style.json']; S['season'] = 'summer'; S['timeOfDay'] = 'morning'; S['switchbacks'] = False; S['placeTrim'] = True; S['placeLodM'] = [110, 340]; S['placeReachM'] = {}
    S['roadAlign'] = {'turns': {'minRadiusM': 14, 'maxShiftM': 4, 'marginM': 25}}; S['roadStub'] = {'lengthM': 4, 'markings': 'us'}; S['paving'] = []; S['treeRows'] = []; S['viewLanes'] = []; S['boards'] = []; S['lookouts'] = []; S['noHerds'] = True; S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}
    S['snowLineM'] = top(2230); S['treelineM'] = top(1960); S['sound'] = {k: v for k, v in OLD['sound'].items() if k != 'sources'}
    S['palette'] = {**S['palette'], 'grass': '#6f8a4c', 'meadow': '#8c9c58', 'rock': '#8b877f', 'cliff': '#857a72', 'argillite': '#7b7f74', 'cutRock': '#8a837a', 'scree': '#a29c92', 'snow': '#f4f7fa', 'water': '#1f6a78', 'shallowWater': '#4f9a98', 'forest': '#33482f', 'canopy': '#2c4029', 'farTint': '#96a9c0', 'farTintAmount': .3, 'ice': '#d2e6ee', 'sand': '#a39a86', 'turfNeutral': .3}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear July morning', 'clouds': 'Clouds on the peaks', 'rain': 'Mountain rain'}}
    S['lighting'].update(baked='morning', sun={'elev': 34, 'az': 118}, tune={**S['lighting']['tune'], 'elev': 34, 'az': 118})
    S['terrainBuild'] = {'lakes': True, 'padM': 8500, 'coarseM': 40, 'fineM': 900, 'fineCellM': 10, 'minLakeHa': 1.2, 'lat0': Q.LAT0, 'lakeNames': [[n, *near(a, b)] for n, a, b in OLD['terrainBuild']['lakeNames']]}
    S['relief'] = {'amount': .9, 'drama': .24, 'sharpen': .8, 'gullyM': 380, 'depth': .22, 'clearM': [40, 240]}
    S['places'] = {'buildingsM': 0, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.2};
    S['homes'] = {'set': 'rockies', 'map': False, 'seed': 51, 'yards': False, 'place': []}
    S['glaciers'] = [{**g, **dict(zip(('lat', 'lon'), near(g['lat'], g['lon']))), 'radiusM': round(g['radiusM'] * .62)} for g in OLD['glaciers']]
    peak = lambda n, a, b, z, w: {'name': n, 'lat': near(a, b)[0], 'lon': near(a, b)[1], 'topM': top(z), 'wideM': w}
    S['sights'] = [dict(name=n, lat=a, lon=b, topM=z, wideM=w, **({'share': .04} if 'Reynolds' in n else {})) for n, a, b, z, w in (('Clements Mountain', 48.69443, -113.73147, 2092, 700), ('Mount Reynolds', 48.68442, -113.72114, 2226, 800), ('Going-to-the-Sun Mountain', 48.69528, -113.67518, 2301, 1000), ('Little Chief Mountain', 48.67494, -113.66206, 2352, 1100))]
    # ---- the woods: cedar and hemlock at Lake McDonald, spruce and fir on the climb, lodgepole and aspen on the dry side
    V = S['vegetation']; V.update(canopyM=20, treeScale=[.85, 1.2], forestDensity=.72, vergeDensity=.85, coverBoost=1.9, cover=['meadowgrass', 'beargrass', 'aster', 'arnica', 'meadowgrass', 'lupine'], windows={'everyM': 900, 'lengthM': 200, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .08, 'atLengthM': 220, 'at': []})
    Z = V['zones']; Z.update(dryBelowM=0, bands=[{'maxM': 1030, 'mix': {'cedar': .5, 'whemlock': .3, 'aspen': .2}}, {'maxM': 1330, 'mix': {'espruce': .55, 'aspen': .2, 'subfir': .25}}, {'mix': {'subfir': .7, 'espruce': .3}}], broadleaf={'aspen': 1}, conifer={'espruce': .5, 'subfir': .3, 'lodgepole': .2}, alpine={'subfir': 1}, town={'aspen': .6, 'lodgepole': .4}, bareAboveM=top(2080))
    # ---- the road: fresh by the lakes, narrow and pale on the wall
    S['road'] = {'markings': 'us', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.08, 'warm': .03, 'pavedM': 6.6, 'centre': 1, 'edges': False, 'patches': .08}]}
    zones(S, (LOOP + 300, WEST[0], {'tone': 1.2, 'pavedM': 6.2}), (*WEST, {'surface': 'tunnel', 'tone': 1.15, 'pavedM': 6.2, 'centre': 1}), (WEST[1], EAST[0], {'tone': 1.2, 'pavedM': 6.2, 'patches': .15}), (*EAST, {'surface': 'tunnel', 'tone': 1.15, 'pavedM': 6.2, 'centre': 1}), (EAST[1], SIYEH, {'tone': 1.15, 'pavedM': 6.2, 'patches': .15}))
    S['bridgeColors'] = {'structure': '#928a7e', 'rail': '#9c9488'}; S['verge'].update(markers={'units': 'mi', 'climbs': [{'name': 'Logan Pass', 'fromM': 8600, 'toM': PASS}]}, rails=False, poles=[], posts=[], debris=[])
    S['mountainRoad'] = {'tunnels': [{'name': 'West Side Tunnel', 'fromM': WEST[0], 'toM': WEST[1], 'hewn': {'calm': True, 'lampM': 20, 'glow': .6, 'frame': '#8f887c', 'rock': '#786c62'}, 'rock': ['#80756b', '#8d8278', '#756b62'], 'valleySide': 1}, {'name': 'East Side Tunnel', 'fromM': EAST[0], 'toM': EAST[1], 'hewn': {'calm': True, 'lampM': 25, 'glow': .6, 'frame': '#8f887c', 'rock': '#786c62'}, 'rock': ['#80756b', '#8d8278', '#756b62'], 'valleySide': 1}], 'waterfalls': [], 'guardwalls': [], 'culverts': {'fromM': 8000, 'toM': 30000, 'minDepthM': 3, 'maxCount': 20}}
    S['raceDay'] = api['MT'].race(FIN, END, [(0, 62, .6, 2, .88, 'Apgar'), (PASS - 24, PASS + 30, .5, 2, .92, 'Logan Pass'), (FIN - 82, END, 1.0, 2, .97, 'St. Mary')], ['LOGAN PASS'], 1101, kom=[(PASS, 'Logan Pass')]); S['raceDay']['helicopter'] = False
    S['finishView'].update(bearingDeg=212, liftM=12, side='left')
