"""What every part stands on: the words, the files, the woods, the light for phones and Classic, the clouds, the mountain. (The engine's own light, ground and undergrowth: js/engine/routes.js "olympus".)"""
import json, os
from olympus import plan, way as W
from olympus.plan import ll
TEXT = ('In the days of the gods, a mortal rides out at dawn. Between marble guardians and through the vineyards of Dionysus, with Poseidon rising from the bay behind you, then up through the nymphs’ wood into the storm: the forge of Hephaestus, Medusa’s stone garden, Atlas holding the cliff over the road. '
        'Where Zeus has split the rock, you break out into gold light above the clouds, and a road of white marble climbs the last three kilometres to the palace of the gods.')
WOODS = {'olives': (690, 1500), 'vines': (1500, 3300), 'holm': (3300, 4100), 'oak': (4100, 5950), 'pine': (5950, 7900), 'thorn': (7900, 9560), 'garden': (9560, 10450), 'dark': (10450, 13690), 'fir': (13690, 15500), 'meadow': (15500, 16300), 'beech': (16300, 17800), 'high': (17800, W.END)}
MIX = {'olives': {'olivo': .7, 'cipresso': .3}, 'vines': {'olivo': .6, 'cipresso': .4}, 'holm': {'leccio': 1}, 'oak': {'roverella': 1}, 'pine': {'blackpine': 1}, 'thorn': {'scots': 1}, 'garden': {'scots': 1}, 'dark': {'blackpine': .7, 'scots': .3}, 'fir': {'afir': .9, 'beech': .1}, 'meadow': {'beech': 1}, 'beech': {'beech': .9, 'afir': .1}, 'high': {'afir': 1}}


def apply(S, api):
    END, FIN = api['END'], api['FIN']; S['description'] = TEXT; S['people'] = {'region': 'ancient', 'tempC': 24}
    for k in ('osm', 'relief', 'frontRow', 'buildings', 'buildingKit', 'poles', 'homes', 'oldTown', 'andenes', 'sites', 'boards', 'signs', 'cables', 'scrub', 'hairpinWalls'): S.pop(k, None)
    S.update(place=[api['put']('gr_lithoi', 3650, 'left', 46, clearM=5, unlessBuilt=0)], treeRows=[], paving=[], boards=[], signs=[], lookouts=[], switchbacks=False, reflectorPosts=False, noHerds=True, coastRocks=False, streetFurniture=False, placeTrim=True, keepClear=True, mapHomes=False)
    S['terrainBuild'] = {'note': 'built by tools/olympus/land.py'}; S['places'] = {'buildingsM': 0, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.4}; S['homes'] = {'set': 'greekvillage', 'map': False, 'seed': 793, 'yards': False, 'place': []}
    S['streams'] = json.load(open(os.path.join(plan.ROOT, 'tools/olympus/streams.json'), encoding='utf8')); S['bridges'] = [{'fromM': 572, 'toM': 624, 'name': 'Γέφυρα Ενιπέα'}]; S['bridgeColors'] = {'structure': '#c4b496', 'rail': '#d6c8aa'}
    S['snowLineM'], S['treelineM'] = 2100, 1420; S['groundMesh'].update(easeM=[7, 20], fineRoad=True); S['rocks'] = {'kind': 'bedded', 'amount': .5, 'sizeM': 9, 'veg': .6, 'crags': .3}; S['relief'] = {'hold': []}; S['farLand'] = {'file': 'routes/scenes/olympus-far.json', 'nearM': 8000, 'holeM': 5000, 'visibilityM': 130000}
    Z = S['vegetation']['zones']; Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 70, 'share': 1, 'mix': MIX[k]} for k, (a, b) in WOODS.items()]; S['vegetation']['windows'].update(everyM=520, lengthM=260, reachM=460, downhillM=320, keep=.06, atLengthM=300, at=[1500, 2300, 3050, 5230, 6020, 6880, 9590, 11326, 12500, 13900, 14300, 15800, 17181])
    S['sea'] = True; S['oceanSide'] = 'left'
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((1180, 1640, 40), (2960, 3060, 60), (5160, 5290, 50), (6800, 6980, 40), (8200, 8480, 60), (9540, 10440, 44), (11230, 11640, 60), (12470, 12720, 50), (13440, 13790, 60), (14060, 14640, 30), (15700, 15860, 90), (17820, 21020, 26))]
    # the light of the game's older renderer (phones, Classic); the new engine's is in routes.js
    S['timeOfDay'] = 'morning'; S['lighting'] = {'windowM': 6000, 'sun': {'elev': 9, 'az': 108}, 'tune': {'elev': 9, 'az': 108, 'top': '#5a78b8', 'horizon': '#ffc9ae', 'sun': '#ffd0a4', 'hemiSky': '#e8dce4', 'hemiGround': '#a08e74', 'hemiI': 1.4, 'sunI': 2.3, 'exposure': 1.08}}
    L = lambda a, b, **o: {'fromM': a, 'toM': b, 'to': o}
    S['rideLight'] = [L(3000, 5200, elev=16, az=112, top='#4f7fc0', horizon='#ffdcb4', sun='#ffdca8', sunI=2.6, hemiSky='#e8e4e4', hemiI=1.4), L(7000, 8300, elev=22, az=118, top='#39424e', horizon='#7f8890', sun='#aab4c4', sunI=.7, hemiSky='#a8b2c0', hemiGround='#6a6860', hemiI=1.5, exposure=1.0),
                      L(plan.CLEFT - 20, plan.CLEFT + 70, elev=17, az=112, top='#4a82cc', horizon='#ffd694', sun='#ffcf82', sunI=3.0, hemiSky='#f2e6d8', hemiGround='#b09a70', hemiI=1.5, exposure=1.1), L(17800, 20400, elev=12, az=108, top='#5078bc', horizon='#ffc87a', sun='#ffc06a', sunI=3.1, hemiSky='#f4e2cc')]
    S['weather'] = {'presets': ['clear'], 'labels': {'clear': 'Dawn, storm and gold'}}; S['sound'] = {'note': 'silent ride', 'base': {'woods': .3, 'open': .3}}; S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.08, 'contrast': .08, 'warm': .12, 'lift': .015, 'sun': 1.1, 'sky': 1.0}, 'sky': {'clouds': .18, 'glow': .5, 'burst': 1}}
    S['grade'] = {'contact': 0, 'bloom': .16, 'temperature': .02, 'saturation': 1.0, 'highlights': [.53, .51, .48]}; S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 120000, 'airDensity': 3.0e-5, 'airFalloff': .0014}; S['suite']['clouds'] = .16
    S['vista'] = {'rock': {'ribs': .4, 'ledges': 0, 'scree': .5, 'cuts': .3}, 'snow': {'gullies': 1, 'ledges': .45, 'blanket': .5}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': 1.0, 'boost': 1.5}, 'haze': {'strength': .18, 'rangeM': 24000, 'falloffM': 1600, 'blue': .2}, 'ridgeInk': {'strength': .2, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 14, 'minM': 9000, 'maxM': 20000, 'spanM': 900}}
    # the mountain; the sea of cloud that gathers as one comes out over it, and climbs behind the rider to the palace's foot
    S['landPaint'] = {'file': 'textures/land/olympus.webp', 'box': json.load(open(os.path.join(plan.ROOT, 'tools/olympus/box.json'))), 'nearM': 4.6}
    S['sculptedRock'] = {'file': 'models/olympus/rock.bin.gz', 'nearM': 9000, 'farM': 17000, 'reachM': 60000, 'overLand': True, 'phone': {'_peak': .5, '_palace': .8}}
    la, lo = ll(*plan.PEAK[:2]); S['sights'] = [{'name': 'The palace of the gods', 'lat': round(float(la), 5), 'lon': round(float(lo), 5), 'topM': 3500, 'wideM': 2600}]
    S['noGantryM'] = [710, 7820, 13250, 13300, 16220, 17830]
    S['summitLight'] = {'azDeg': 92, 'upDeg': 14, 'color': '#ffab66', 'softM': 420, 'assets': 'none', 'rock': 'olympus_(palace|peak)', 'keys': [[0, 2200, 1.5], [3000, 2350, 1.1], [7600, 2700, .7], [8900, 2860, 1.0], [plan.CLEFT - 30, 2860, 1.1], [plan.CLEFT + 80, 2300, .9], [W.END, 2400, .8]]}
    S['cloudSea'] = {'topM': 905, 'reliefM': 80, 'cover': .97, 'windMps': 3, 'windDeg': 70, 'lit': '#fff1da', 'shade': '#b7b3c6', 'rim': '#ffd9a0', 'visibilityM': 60000, 'reachM': 34000, 'aboveM': [900, 940], 'rideM': [plan.CLEFT, plan.CLEFT + 60], 'riseM': [1090, 1310, 1130], 'puff': 1, 'cool': .4}
    S['finishView'] = {**{k: v for k, v in api['FINISH_VIEW'].items() if k != 'viewDeg'}, 'coastM': 24, 'brakeMps2': 3, 'side': 'left', 'bearingDeg': 228, 'pushM': -10, 'liftM': 3, 'pitchDeg': 17, 'arcM': 6, 'arcUpM': 3, 'clearM': 300}; S['preview'] = {'positionM': 20350, 'camera': 'chase'}
