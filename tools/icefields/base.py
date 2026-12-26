"""What every part stands on: which files the scene reads, colours, what is planted, the road, the morning, the words. (The engine's own light, ground and undergrowth: js/engine/routes.js "icefields".)"""
from icefields import land, plan, way as W
from icefields.squeeze import ll
from icefields.surface import BOX

BURN = (2850, 5250)      # the burned forest, by the ride's metres


def braids():
    R = land.road_line(); out = []; look = {'Bow River': dict(channels=6, seed=7, flow=1.), 'Mosquito Creek': dict(channels=1, seed=5, flow=1.)}
    for n, P in (('Bow River', land.river(R)), ('Mosquito Creek', land.creek(R))): out.append({'name': n, 'path': [[round(float(ll(x, y)[0]), 6), round(float(ll(x, y)[1]), 6), round(float(h) * .95, 1), round(float(h) * .95, 1)] for x, y, h, _ in P[::3]], **look[n]})
    out[0]['colors'] = {'gravel': '#a39f95', 'silt': '#8c887e', 'water': '#7fa9a8', 'deep': '#46818a', 'bank': '#7d7858', 'soft': .42}; return out


def apply(S, api):
    END, FIN, zones, climbs = (api[k] for k in ('END', 'FIN', 'zones', 'climbs'))
    S['kits'] = ['models/newfive/canada.json']; S['season'] = 'fall'; S['timeOfDay'] = 'morning'; S['switchbacks'] = False; S['placeTrim'] = True; S['placeLodM'] = [110, 340]; S['placeReachM'] = {}
    for k in ('paving', 'treeRows', 'viewLanes', 'boards', 'lookouts', 'place', 'roadsidePeople'): S[k] = []
    S['noHerds'] = True; S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}; S.pop('osm', None); S.pop('relief', None); S['coastRocks'] = False; S['snowLineM'] = 2480; S['treelineM'] = 2130
    S['roadStub'] = {'lengthM': 4, 'markings': 'us'}; S['terrainBuild'] = {'note': 'built by tools/icefields/land.py'}; S['places'] = {'buildingsM': 0, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.2}
    S['palette'] = {**S['palette'], 'grass': '#7d7a42', 'meadow': '#9a8a50', 'rock': '#85837e', 'cliff': '#7f7c77', 'argillite': '#8a857b', 'cutRock': '#8e8b84', 'scree': '#9a968d', 'snow': '#f4f7fa', 'water': '#138a9a', 'shallowWater': '#5cc4bf', 'forest': '#33442d', 'canopy': '#2d3e2a', 'farTint': '#96a9c0', 'farTintAmount': .3, 'ice': '#d2e6ee', 'sand': '#a8a294', 'shrub': '#8f5a30', 'fireweed': '#a83a3a'}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear September morning', 'clouds': 'Clouds on the peaks', 'rain': 'Mountain rain'}}
    S['lighting'].update(baked='morning', sun={'elev': 26, 'az': 134}, tune={**S['lighting']['tune'], 'elev': 26, 'az': 134})
    S['sound'] = {'note': 'wind in the larches, the Bow river over gravel, a bull elk far off, ravens, ice cracking', 'base': {'woods': .4, 'open': .4}}
    S['homes'] = {'set': 'canadianrockies', 'map': False, 'seed': 77, 'yards': False, 'place': []}
    S['landPaint'] = {'file': 'textures/land/icefields.webp', 'box': BOX, 'nearM': 4.4}; S['braids'] = braids(); S['keepClear'] = True
    # ---- the woods: pine and aspen by Lake Louise, spruce up the valley, fir and golden larch on the high ground
    V = S['vegetation']; V.update(canopyM=19, treeScale=[.8, 1.2], forestDensity=.78, vergeDensity=.8, coverBoost=1.5, cover=['meadowgrass', 'bunchgrass', 'drygrass', 'meadowgrass', 'aster', 'bunchgrass'], windows={'everyM': 900, 'lengthM': 200, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .08, 'atLengthM': 220, 'at': []})
    Z = V['zones']; Z.update(dryBelowM=0, bands=[{'maxM': 1770, 'mix': {'lodgepole': .52, 'espruce': .26, 'aspen': .22}}, {'maxM': 1885, 'mix': {'espruce': .62, 'lodgepole': .16, 'subfir': .16, 'aspen': .06}}, {'maxM': 1985, 'mix': {'espruce': .50, 'subfir': .32, 'larch': .18}}, {'mix': {'larch': .46, 'subfir': .38, 'espruce': .16}}],
                             broadleaf={'aspen': .5, 'larch': .5}, conifer={'espruce': .6, 'subfir': .4}, alpine={'larch': .55, 'subfir': .45}, town={'aspen': .5, 'lodgepole': .5}, bareAboveM=2200)
    Z['roles'].update(snag=['cedar0', 'cedar1'], moistShrub=['serviceberry', 'willow'], regrowth=['lodgepole0', 'lodgepole1'], fireweed='fireweed'); a, b = BURN; m = (a + b) / 2; la, lo = W.at(m, 20)
    S['scrub'] = {**S['scrub'], 'kinds': {'tussock': 3}, 'edge': {'tussock': 2}, 'high': {'fromM': 2050, 'kinds': {'tussock': 2}}}
    S['burns'] = [{'name': 'The old burn', 'lat': la, 'lon': lo, 'lengthM': b - a + 250, 'widthM': 900, 'angle': round(W.head(m) - 90, 1)}]
    # ---- the road: a park highway, worn, with a yellow middle line
    S['road'] = {'markings': 'us', 'surface': 'worn', 'zones': [{'fromM': f, 'toM': t, 'surface': u, 'tone': o, 'warm': w, 'pavedM': 7.0, 'centre': .95, 'edges': False, 'patches': q} for f, t, u, o, w, q in ((0, 2620, 'worn', 1.10, .02, .12), (2620, 9064, 'worn', 1.24, .03, .34), (9064, 15040, 'worn', 1.10, .02, .14), (15040, 19420, 'worn', .90, 0, 0), (19420, END, 'worn', 1.18, .03, .24))]}
    S['bridgeColors'] = {'structure': '#928d84', 'rail': '#9c978c'}; q = plan.MOSQUITO; S['bridges'] = [{'fromM': q['at'] - q['half'] - 3, 'toM': q['at'] + q['half'] + 3, 'name': 'Mosquito Creek'}]
    S['verge'].update(markers={'units': 'km', 'climbs': []}, rails=False, poles=[], posts=[], debris=[]); climbs(S, ('Out of Lake Louise', 2150, 4300), ('Bow Summit', 18900, END - 20)); S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'guardwalls': []}
    S['raceDay'] = api['CA'].race(FIN, END, [(0, 74, .7, 2, .85, 'Lake Louise'), (18760, 18864, .6, 2, .9, 'Bow Lake'), (FIN - 170, END - 8, 1.0, 3, .95, 'Bow Summit')], ['BOW SUMMIT', 'PEYTO', 'ICEFIELDS'], 30005, kom=[(END - 20, 'Bow Summit')]); S['raceDay']['barriers'][-1]['fromM'] = 23905; S['raceDay'].update(helicopter=False, flags=[['ca'], ['ca'], ['h', '#1f4f9a', '#f2efe6', '#e8c33a']])
    S['boards'] = api['boards'](api['CA'], ('info', 96, 'Icefields Parkway', (f'Bow Summit {END / 1000:.0f} km', 'Jasper 230 km')), ('info', 6420, 'Hector Lake', ('Viewpoint',)), ('info', 13900, 'Crowfoot Glacier', ('Viewpoint',)), ('info', 15480, 'Bow Lake', ()), ('info', 19420, 'Bow Summit', ('Peyto Lake 5 km',)), ('info', END - 40, 'Bow Summit', ('2112 m',)))
    for b in S['boards']: b['front'] = True
    S['finishView'] = {'coastM': 14, 'brakeMps2': 3.6, 'side': 'left', 'bearingDeg': 306, 'pushM': 16, 'liftM': 9, 'pitchDeg': -7, 'arcM': 6, 'arcUpM': 4, 'clearM': 260}; S['preview'] = {'positionM': 17250, 'camera': 'chase'}; S['sights'] = []
