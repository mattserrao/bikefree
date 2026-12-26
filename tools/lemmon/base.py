"""What every part stands on: which files the scene reads, colours, what is planted, the road, the morning, the words. (The engine's own light, ground and undergrowth: js/engine/routes.js "lemmon".)"""
from lemmon import plan, way as W
from lemmon.surface import BOX

# one kind of wood beside each stretch of road: from, to, how much of what is planted there, the pack's names (which trees they are: js/engine/routes.js)
STANDS = [(700, 3700, .97, {'saguaro': .58, 'paloverde': .30, 'ocotillo': .12}), (3700, 5700, .97, {'saguaro': .40, 'paloverde': .34, 'ocotillo': .10, 'olivo': .16}), (5700, 9050, .97, {'roverella': .56, 'leccio': .30, 'olivo': .14}), (9050, 12600, .97, {'cipresso': .56, 'leccio': .30, 'olivo': .14}),
          (12600, 17000, .97, {'olivo': .52, 'cipresso': .22, 'scots': .26}), (17000, 20050, .97, {'scots': .72, 'arolle': .28}), (20050, 22350, .97, {'aspruce': .62, 'afir': .38}), (22350, 23550, .97, {'ash': .74, 'afir': .26}), (23550, 27000, .97, {'aspruce': .5, 'afir': .5})]


def apply(S, api):
    END, FIN, zones, climbs, US = (api[k] for k in ('END', 'FIN', 'zones', 'climbs', 'US'))
    S['timeOfDay'] = 'morning'; S['switchbacks'] = False; S['placeTrim'] = True; S['placeLodM'] = [110, 340]; S['placeReachM'] = {}; S['keepClear'] = True; S['noHerds'] = True; S['coastRocks'] = False
    for k in ('paving', 'treeRows', 'viewLanes', 'boards', 'lookouts', 'place', 'roadsidePeople'): S[k] = []
    S.pop('osm', None); S['places'] = {'buildingsM': 0, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.2}; S['terrainBuild'] = {'note': 'built by tools/lemmon/land.py'}; S['roadStub'] = {'lengthM': 4, 'markings': 'us'}; S['roadAlign'] = {'turns': {'minRadiusM': 10, 'maxShiftM': 4, 'marginM': 25}}
    S['homes'] = {'set': 'summerhaven', 'map': False, 'seed': 77, 'yards': False, 'place': []}; S['rocks'] = {'kind': 'granite', 'amount': 0, 'crags': 0, 'veg': 0, 'sizeM': 9}; S['scrub'] = {**S['scrub'], 'perHa': 60}
    S['palette'] = {**S['palette'], 'grass': '#8c8450', 'meadow': '#b09a5e', 'rock': '#b8915f', 'cliff': '#a98253', 'cutRock': '#c09a66', 'scree': '#c0a071', 'sand': '#c79c6c', 'forest': '#3f5230', 'canopy': '#384a2b', 'farTint': '#a3a6bb', 'farTintAmount': .3, 'shrub': '#6f7240'}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A morning after rain', 'clouds': 'Thunderheads building', 'rain': 'Monsoon rain'}}
    S['lighting'] = {'baked': 'morning', 'windowM': 6000, 'sun': {'elev': 30, 'az': 124}, 'tune': {**S['lighting']['tune'], 'elev': 30, 'az': 124, 'top': '#2468bc', 'horizon': '#e9dccb', 'sun': '#ffe6c0', 'hemiGround': '#a8957a'}}
    S['landPaint'] = {'file': 'textures/land/lemmon.webp', 'box': BOX, 'nearM': 4.6, 'dry': True}
    S['sound'] = {'note': 'cactus wrens and a far coyote, water running off the rock, then wind in the hoodoos and at the top the firs', 'base': {'woods': .3, 'open': .3}}
    # ---- five belts of trees
    V = S['vegetation']; V.update(canopyM=17, treeScale=[.8, 1.2], forestDensity=.62, vergeDensity=.6, coverBoost=1.3, coverScale=[.6, 1.1], windows={'everyM': 900, 'lengthM': 200, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .1, 'atLengthM': 220, 'at': []}, loneTrees=.03)
    Z = V['zones']; mix = {'desert': {'saguaro': .50, 'paloverde': .36, 'ocotillo': .14}, 'oak': {'roverella': .55, 'leccio': .30, 'olivo': .15}, 'gold': {'olivo': .4, 'cipresso': .3, 'scots': .3}, 'pine': {'scots': .72, 'arolle': .28}, 'fir': {'aspruce': .55, 'afir': .45}}
    Z.update(dryBelowM=0, bands=[{'maxM': 1125, 'mix': mix['desert']}, {'maxM': 1300, 'mix': mix['oak']}, {'maxM': 1680, 'mix': mix['gold']}, {'maxM': 1800, 'mix': mix['pine']}, {'mix': mix['fir']}], broadleaf=mix['oak'], conifer=mix['pine'], alpine=mix['fir'], evergreen=mix['oak'], town={'paloverde': .7, 'saguaro': .3}, broadleafMaxM=0)
    Z['roles'].update(snag=['scots0', 'arolle0'], regrowth=['olivo0', 'olivo1'], giants='saguaro|scots|aspruce'); Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 190, 'share': k, 'mix': q} for a, b, k, q in STANDS]
    S['kits'] = ['models/nextregions/lemmon.json']; S['place'].append(api['put']('lm_torre', 18400, 'right', 24, clearM=10, keep=True))      # (an empty list of placed models would hide the rock, people and animals too)
    S['packs'] = ['sonora', 'italia', 'alps', 'kaap']
    # ---- the road: a mountain highway, dark and patched low down, a yellow middle line and no line at its edges
    S['road'] = {'markings': 'us', 'surface': 'worn', 'zones': [{'fromM': a, 'toM': b, 'surface': 'worn', 'tone': t, 'warm': w, 'pavedM': 7., 'centre': 1, 'edges': False, 'patches': q} for a, b, t, w, q in ((0, 5700, 1.10, .06, .12), (5700, 12600, 1.18, .05, .30), (12600, 17000, 1.24, .08, .14), (17000, 25900, 1.02, .02, .22), (25900, END, .96, .02, .05))]}
    S['verge'].update(markers={'units': 'km', 'climbs': []}, rails=False, poles=[], posts=[], debris=[]); climbs(S, ('To Windy Point', 3500, 16380), ('Mount Lemmon', 3500, 23900)); S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'guardwalls': []}
    S['raceDay'] = US.race(FIN, END, [(0, 150, .7, 2, .85, 'Tucson'), (14612, 14678, .6, 2, .9, 'Windy Point'), (26150, 26256, .6, 2, .9, 'Summerhaven'), (FIN - 170, END - 8, 1.0, 3, .95, 'Summerhaven')], ['TUCSON', 'LEMMON', 'COOKIES!'], 32020, kom=[(16380, 'Windy Point'), (23900, 'Mount Lemmon')]); S['raceDay'].update(helicopter=False)
    S['boards'] = api['boards'](US, ('info', 96, 'Catalina Highway', (f'Summerhaven {END / 1000:.0f} km',)), ('info', 4620, 'Molino Canyon', ()), ('info', 9080, 'Bear Canyon', ()), ('info', 15960, 'Windy Point', ('Viewpoint',)), ('info', 23860, 'Mount Lemmon', ('Highest point',)), ('town', 25960, 'Summerhaven', ()))
    for b in S['boards']: b['front'] = True
    S['farLand']['desert'] = True
    S['finishView'] = {'coastM': 14, 'brakeMps2': 3.6, 'side': 'left', 'bearingDeg': 325, 'pushM': 24, 'liftM': 11, 'pitchDeg': -7, 'arcM': 6, 'arcUpM': 4, 'clearM': 260}; S['preview'] = {'positionM': 15950, 'camera': 'chase'}
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': 40} for a, b in ((6720, 7540), (14500, 16950), (17060, 17600), (21200, 21700), (22300, 23000), (23850, 24250), (25950, END))]; S['sights'] = []; q = plan.LAKE; la, lo = W.at(sum(q['at']) / 2, -80); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 16960, 'toM': 17600, 'easeM': 70, 'ripple': .6, 'strong': .75, 'whole': True}; S['sunBeams'] = {'zones': [[17650, 20000, .45], [20050, 21150, .45], [24250, 25650, .4]], 'everyM': 7, 'acrossM': 28, 'highM': 32, 'wideM': [.4, 1.4], 'k': 1}; S['water'] = {'lakeReachM': 2500}
