#!/usr/bin/env python3
"""[central park, 19 Dec 2026] Writes New York's scene: Central Park, the whole Park Drive as one lap.

Owner, 19 Dec: "completely remade … a single route instead of a grid … about 10km along Central Park", Tokyo as the bar and its models borrowed. Answers: the old map goes,
free ride too; finish at Tavern on the Green like the marathon; peak fall, low golden sun; race day; views opened to what lies off the drive; the real skyline, Tokyo's
building system too; a car-free drive with bike and running lanes; three laps (30 km).

  python3 tools/centralpark_road.py            the road
  node tools/bake_park_landmarks.mjs           the park's landmarks as models
  python3 tools/centralpark_kit.py             lamps, benches, fences, carts
  python3 tools/fetch_osm_corridor.py centralpark && python3 tools/fetch_open_landdata.py centralpark
  python3 tools/newyork_scenes.py              this scene
  python3 tools/build_places.py centralpark && python3 tools/build_terrain_grid.py centralpark
  npm run routes:build
Distances are metres along the GPX: the line is at 60, the ride goes counter-clockwise (left is the inside of the loop, right the city)."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
from japan_scenes import spot

US, NYC = ['us'], ['v', '#1d3f66', '#f4f5f0', '#e8762d']
TREES = {'elm0': 'pelm', 'elm1': 'pelm', 'plane0': 'pplane', 'plane1': 'pplane', 'pinoak0': 'ppinoak', 'pinoak1': 'ppinoak', 'redoak0': 'predoak', 'redoak1': 'predoak', 'sugar0': 'psugar', 'sugar1': 'psugar', 'scarlet0': 'pscarlet', 'scarlet1': 'pscarlet', 'tupelo0': 'ptupelo', 'ginkgo0': 'pginkgo', 'late0': 'plate', 'late1': 'plate'}
CROWNS = {'elm': [7.6, 8], 'plane': [7, 8], 'pinoak': [5.6, 7], 'redoak': [6.6, 7.5], 'sugar': [5.8, 6.5], 'scarlet': [4.8, 5.5], 'tupelo': [4.4, 6], 'ginkgo': [4.6, 5], 'late': [6, 7]}
ROLES = {'snag': ['redoak0'], 'regrowth': ['scarlet0', 'sugar0'], 'fireweed': 'parklawn', 'log': ['schist0', 'schist0'], 'stump': 'schist0', 'moss': 'parklawn', 'branch': 'leaffall', 'stone': 'cobblestone', 'creekShrub': 'fernb', 'dryShrub': 'azaleab',
         'moistShrub': ['viburnumb', 'hydrangea'], 'krummholz': ['yew', 'azaleab'], 'chute': ['azaleab', 'viburnumb'], 'talus': ['schist0', 'schist1'], 'openPlant': ['hydrangea', 'azaleab'], 'dryPlant': 'meadowgrass', 'giants': 'elm|plane|redoak', 'broadCrowns': 'elm|plane|redoak|late'}
SWAP = {'alpineflowers': 'parklawn', 'sage': 'azaleab', 'shrub0': 'viburnumb', 'shrub1': 'witchhazel', 'rock0': 'schist0', 'rock1': 'schist1', 'fern': 'fernb', 'grass': 'parklawn', 'beargrass': 'parklawn', 'paintbrush': 'leaffall', 'glacierlily': 'leaffall', 'huckleberry': 'azaleab', 'lupine': 'parklawn'}
NY = Region('parkland', board='us', words=['GO GO GO!', 'ALLEZ!', 'DIG DEEP', 'NICE LEGS', 'YOU GOT THIS', 'LAST LAP', 'PEDAL!', 'GO LENA', 'GO MARCUS', 'RIDE ON', 'LOOKING GOOD', 'ONE MORE HILL'], shirts=['#1f5fa8', '#f4f5f0', '#e8762d', '#b3262e'], cars=(),
            trees=TREES, crowns=CROWNS, roles=ROLES, swap=SWAP, under=['parklawn', 'leaffall', 'azaleab', 'fernb'], alpine={'redoak': 1}, grasses=[['parklawn', .8], ['leaffall', 1]], cover=('parklawn', 'parklawn', 'leaffall', 'parklawn'),
            labels={'finish': 'START · FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, flags=[US] * 3 + [NYC], tint=('#7f9448', '#93a050', '#6f8a40', '#a89a4a'))
# New Yorkers on an October afternoon
LOOK = {'hairs': [0, 0, 1, 1, 2, 3, 4], 'skin': ['#f0c8a4', '#e2b088', '#c98f63', '#a86f47', '#8a5634', '#6b4128', '#f6d8b8', '#d9a377'], 'jackets': .5, 'sleeves': .85, 'skirts': .08, 'caps': .16, 'packs': .16,
        'shirts': ['#2c3b60', '#3a3f45', '#e9e6de', '#8a3a2c', '#5f6b52', '#c9a24a', '#7a2f36', '#3f5a6b', '#6b4a34', '#a9b7c6', '#1b1d21', '#4f6f8a', '#b5602c'], 'pants': ['#23262c', '#2c3446', '#34455f', '#1b1d21', '#6b6252', '#4a5060'], 'shorts': ['#23262c', '#2c3446', '#3c3f45'], 'skirtCols': ['#23262c', '#6b5a4c', '#7a3f46']}
D = json.load(open(os.path.join(ROOT, 'tools/sources/centralpark-landmarks.json')))
at = {(l.get('label') or l['name']): l['center'] for l in D['landmarks'] + D['skyline'] + D['pieces']}


def centralpark():
    S, END, FIN, R = NY.scene('centralpark', 'Central Park', 'New York, United States',
        'A race round the whole Park Drive on an October afternoon, three laps of it. From the line at Tavern on the Green down to Columbus Circle and under the towers of Midtown, up Cat Hill behind the Met, along the Reservoir, down to the Harlem Meer, over Harlem Hill, and home on the rolling West Drive under elms and oaks at the height of their colour.',
        20101, ['models/nyc/park.json', 'models/nyc/alive.json', 'models/nyc/museums.json', 'models/nyc/monuments.json'], light='golden', air='soft',
        palette={'grass': '#93ae55', 'meadow': '#9ab35a', 'rock': '#86817a', 'cliff': '#7b766f', 'cutRock': '#86817a', 'sand': '#b9ae9a', 'water': '#4a6a72', 'shallowWater': '#6d8478', 'forest': '#8a7a38', 'canopy': '#a8742e', 'farTint': '#b9b2a8', 'village': '#9a958c', 'villageAmount': .9, 'farmland': '#7c9a45', 'hay': '#7c9a45', 'turfNeutral': .25})
    FIN = 60; N = lambda la, lo: near('centralpark', la, lo)
    S['biome'] = 'forest'; S['season'] = 'fall'; S['osm'].update(corridorM=680, tileDeg=.006, buildingRelations=True); S['places'].update(buildingsM=680, footprints=['osm'], trimM=9, powerM=0, lawn=D['outline'])
    S['terrainBuild'].update(padM=3500, mapLakes=True, spotHeights=road_spots('centralpark', ((0, END),), 60)); S['farLand'] = None; S.pop('farLand'); S['water'] = {'lakeReachM': 2500}
    S['sound'] = {'note': 'the park’s birds, leaves underfoot, a band at the line, the city’s hum behind the wall', 'base': {'woods': .3, 'open': .25}}
    TOP, HOR = '#2f6cb4', '#f0d6b0'
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 22, 'az': 232}, 'windowM': 5000, 'shade': [.5, .34], 'tune': {'top': TOP, 'horizon': HOR, 'sun': '#ffd6a0', 'hemiSky': '#eeeae4', 'hemiGround': '#b39f7c', 'hemiI': 1.5, 'sunI': 1.75, 'exposure': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .08, 'warm': .12, 'lift': .015, 'sun': 1.08, 'sky': 1.0}}
    S['vista'] = {'rock': {'ribs': 0, 'ledges': 0, 'scree': 0, 'cuts': 0}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .9, 'boost': 1.2}, 'haze': {'strength': .2, 'rangeM': 9000, 'falloffM': 600, 'blue': .4}, 'ridgeInk': {'strength': .1, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 12, 'minM': 6000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 14000, 'airDensity': .00016, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Golden afternoon', 'clouds': 'High cloud', 'rain': 'October rain'}}
    S['groundMesh'] = {'fineCells': 32, 'easeM': [10, 24], 'riseM': [7.6, 12]}
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}; S['streetFurniture'] = False; S['placeGlow'] = .5; S['placeLodM'] = [260, 4000]; S['placeTrim'] = False
    # the drive: 13 m from kerb to kerb, two bike lanes on the ridden road, the runners' lane on the inside of the loop
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'tint': [1.3, 1.3, 1.25], 'zones': [{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.2, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['avenue'] = {'asphalt': '#8d867b', 'walk': '#a9a39a', 'kerb': '#a7a297', 'stone': '#958f85', 'lawn': '#66833c', 'paint': 'park', 'bankM': 4.6, 'chunkM': 600,
                   'stretches': [{'fromM': 0, 'toM': END, 'left': 7, 'right': 5.4, 'walkL': .55, 'walkR': .55, 'beyond': 'bank'}], 'crossings': [], 'junctions': []}
    # ---- the city: the map's outlines round the park, the named towers at their real places
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    BIG = {'sk_central_park_tower': 1.08, 'sk_w111': 1.08, 'sk_park432': 1.1, 'sk_one57': 1.05, 'sk_dakota': 1.1, 'sk_san_remo': 1.15, 'sk_beresford': 1.12, 'sk_eldorado': 1.15}      # (a little taller than life, so they stand clear of the trees)
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 0, 'reliefM': 330, 'shadows': False, 'chunkM': 900, 'sky': {'top': TOP, 'horizon': HOR},
                       'areas': [{'kind': 'small', 'maxM': 9, 'pts': D['outline']}],
                       'zones': [Q(0, 420, 'prewar'), Q(420, 1250, 'midtown'), Q(1250, 4900, 'fifth'), Q(4900, 6050, 'harlem'), Q(6050, END + 1, 'prewar')],
                       'skyline': {'kit': 'models/nyc/skyline.json', 'items': [{'asset': q['asset'], 'name': q['name'], 'lat': q['center'][0], 'lon': q['center'][1], 'ring': q['ring'], 'scale': [1.0, BIG.get(q['asset'], 1.0)]} for q in D['skyline']]}}
    # ---- what stands along the drive
    z = lambda a, b, **o: {'fromM': a, 'toM': b, **o}; it = lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}
    CROWDED = [(0, 330), (END - 420, END)]
    S['street'] = {'kit': 'models/nyc/park-street.json', 'escort': 60, 'signals': False, 'roofs': {'nearM': 420, 'maxH': 80, 'tank': True, 'share': .6}, 'zones': [],
        'lamps': [z(0, END, kind='parklamp', everyM=46)],
        'every': [z(340, END - 440, asset='parkbench', side='right', lat=8.1, everyM=21, r=1.1), z(350, END - 440, asset='parkbench', side='left', lat=9.5, everyM=26, r=1.1), z(360, END - 440, asset='parkbin', side='right', lat=8.0, everyM=128, r=.5), z(366, END - 440, asset='parkrecycle', side='right', lat=8.0, everyM=128, r=.5),
                  z(300, END - 300, asset='leafpile', side='right', lat=8.8, spread=3, everyM=74, r=1, turn=180), z(330, END - 300, asset='leafpile', side='left', lat=10.5, spread=3, everyM=92, r=1, turn=180)],
        'fences': [z(340, END - 430, side='left', asset='parkrail', stepM=2.4, back=3.4), z(340, END - 430, side='right', asset='parkhoop', stepM=2.4, back=3.6)],
        'items': [it('pretzels', 400, 'right', lat=8.4), it('hotdogs', 596, 'right', lat=8.6), it('icecream', 1336, 'left', lat=10), it('carriage', 742, 'right', lat=9.2, face='along'), it('horse', 747, 'right', lat=9.2, face='along'), it('pedicab', 640, 'right', lat=8.8, face='along'),
                  it('teamcar', 352, 'right', lat=8.6, face='along', paint='#1d5fa8'), it('teamcar', 360, 'right', lat=8.6, face='along', paint='#f4f4f0')]}
    S['company'] = 5
    S['streetPeople'] = {'seed': 101, 'look': LOOK, 'zones': [{'fromM': a, 'toM': b, 'per100': n, 'walk': w, **o} for a, b, n, w, o in ((330, END - 420, 2.2, [-2.6, -1.0], {'side': 'left', 'jog': 3}), (330, 1300, 3, [.9, 2.2], {'side': 'right'}), (1300, END - 420, 1.6, [.9, 2.2], {'side': 'right'}))]}
    # ---- trees: the mapped woods and lawns between them; rows along the drive, high enough to ride under
    NY.plant(S, [{'mix': {'elm': .2, 'redoak': .2, 'pinoak': .14, 'sugar': .16, 'scarlet': .12, 'plane': .08, 'late': .06, 'tupelo': .04}}], {'plane': .5, 'elm': .3, 'ginkgo': .2}, {'redoak': .3, 'sugar': .25, 'elm': .25, 'scarlet': .2}, offPaving=True, vergeDensity=.4, forestDensity=0, windows={'everyM': 420, 'lengthM': 160, 'reachM': 300, 'downhill': False, 'keep': .1, 'atLengthM': 200})
    S['suite']['treesNote'] = 'elm, plane, oak, maple, tupelo and ginkgo at peak colour'; S['suite']['vergeCards'] = {'density': .1, 'outM': 12, 'tint': ['#7f9448', '#93a050', '#6f8a40', '#b08a3a'], 'flowers': 0}
    S['treeRows'] = [row(330, 900, 11.5, 'right', ('elm0', 'sugar0', 'plane0', 'elm1'), 15, scale=.9), row(340, 1180, 12.8, 'left', ('elm1', 'scarlet0', 'plane1', 'sugar1', 'elm0'), 16, scale=.9),
                     row(1150, 2080, 11.5, 'right', ('plane0', 'elm0', 'sugar0', 'elm1', 'redoak0'), 14, scale=.92), row(1230, 2080, 12.8, 'left', ('elm0', 'elm1', 'scarlet1', 'elm0'), 14, scale=.95),
                     row(2120, END - 430, 12, 'right', ('elm0', 'pinoak0', 'sugar0', 'plane0', 'scarlet0', 'elm1'), 18, scale=.9), row(2130, END - 430, 13.4, 'left', ('redoak0', 'elm1', 'sugar1', 'late0', 'plane1'), 19, scale=.9),
                     row(10, 330, 17, 'left', ('elm0', 'elm1'), 18, scale=.95), row(END - 420, END - 10, 15, 'both', ('elm0', 'sugar0', 'elm1', 'plane0'), 15, scale=.95)]
    # ---- the views the owner asked to open: from the drive to what lies off it
    def lane(label, *ms, w=18):
        la, lo = at[label]; return [{'lat': round(P0[0] + (la - P0[0]) * t / 12, 6), 'lon': round(P0[1] + (lo - P0[1]) * t / 12, 6), 'widthM': w} for m in ms for P0 in [line('centralpark')[m // 10]] for t in range(1, 13)]
    S['viewLanes'] = [*lane('USS Maine Monument', 510, 560, w=13), *lane('Gapstow Bridge', 930, 980, 1040, w=20), *lane('Wollman Rink', 1000, w=16), *lane('Friedsam Memorial Carousel', 1150, 1200, w=13), *lane('The Dairy', 1290, w=12), *lane('Naumburg Bandshell', 1700, w=14),
                      *lane('Bethesda Terrace & Fountain', 2030, 2070, w=18), *lane('Loeb Boathouse', 2170, w=14), *lane('Alice in Wonderland', 2270, w=13), *lane("Cleopatra's Needle", 2740, w=13), *lane('The Metropolitan Museum of Art', 2800, 2880, w=20), *lane('Belvedere Castle', 8560, 8640, w=20), *lane('Bow Bridge', 9330, 9420, w=22), *lane('The Dakota', 9250, w=14), *lane('The San Remo', 9120, w=14)]
    S['petals'] = {'zones': [{'fromM': 0, 'toM': END, 'k': .35}], 'colors': ['#d98a2b', '#c4562a', '#e2b440', '#a8472a'], 'count': 220}
    # ---- race day: the marathon's finish on West Drive, then the park's own corners
    G = lambda la, lo: N(la, lo)[0]
    S['raceDay'] = NY.race(FIN, END, [(0, 170, 1.3, 3, .97, 'Finish'), (170, 330, .7, 2, .9, 'Tavern on the Green'), (500, 600, .6, 2, .88, 'Merchants’ Gate'), (1330, 1400, .45, 2, .85, 'The Mall'), (2300, 2560, .4, 2, .9, 'Cat Hill'), (3570, 3650, .6, 2, .88, 'Engineers’ Gate'), (5620, 5850, .45, 2, .92, 'Harlem Hill'), (END - 420, END - 180, .7, 2, .9, 'West Drive'), (END - 180, END, 1.3, 3, .97, 'Finish straight')],
                           ['NYC ♥', 'CAT HILL', 'HARLEM HILL', 'ONE MORE LAP', 'SPRINT'], 101, start=None)
    S['raceDay'].update(kmToGo=[], look=LOOK, flammeRouge=True, barriers=[{'fromM': 0, 'toM': 330}, {'fromM': 490, 'toM': 610}, {'fromM': 3560, 'toM': 3660}, {'fromM': END - 430, 'toM': END}], paint=[{'fromM': a, 'toM': b, 'perKm': 20, 'words': .85} for a, b in ((170, 300), (2320, 2600), (5600, 5880))])
    i = NY.info; S['boards'] = [i(100, 'Park Circuit', '3 laps · 9.8 km'), i(470, 'Columbus Circle'), i(1330, 'The Mall'), i(2290, 'Cat Hill'), i(3560, 'Engineers’ Gate'), i(5560, 'Harlem Hill'), i(9180, 'Strawberry Fields')]
    # ---- the sights, each on its own ground
    P = S['place']; pin = lambda asset, label, bearing=0, **o: P.append(pinned(asset, *at[label], bearing, clearM=o.pop('clearM', 14), **o))
    for a, l, c in (('pk_boathouse', 'Loeb Boathouse', 16), ('pk_delacorte', 'Delacorte Theater', 22), ('pk_wollman', 'Wollman Rink', 14), ('pk_carousel', 'Friedsam Memorial Carousel', 16), ('pk_imagine', 'Strawberry Fields — Imagine', 10), ('pk_bandshell', 'Naumburg Bandshell', 12), ('pk_dairy', 'The Dairy', 12), ('pk_cottage', 'Swedish Cottage', 10), ('pk_dana', 'Charles A. Dana Discovery Center', 10),
                    ('pk_blockhouse', 'Blockhouse No. 1', 12), ('pk_conservatory', 'Conservatory Garden', 60), ('pk_columbus', 'Columbus Monument', 10), ('pk_pulitzer', 'Pulitzer Fountain', 14), ('pk_cherryhill', 'Cherry Hill Fountain', 12), ('pk_statue_alice', 'Alice in Wonderland', 8), ('pk_statue_andersen', 'Hans Christian Andersen', 8), ('pk_gate', 'Vanderbilt Gate', 8), ('nyc_met', 'The Metropolitan Museum of Art', 60), ('nyc_gugg', 'Solomon R. Guggenheim Museum', 24), ('nyc_needle', "Cleopatra's Needle", 22)):
        pin(a, l, clearM=c)
    for a, l, c in (('pk_bethesda', 'Bethesda Terrace & Fountain', 40), ('pk_bowbridge', 'Bow Bridge', 12), ('pk_gapstow', 'Gapstow Bridge', 12)): pin(a, l, clearM=c, yAbs=0)
    pin('nyc_belvedere', 'Belvedere Castle', 0, clearM=26)
    def facing_road(asset, label, m, turn=0, **o):      # (a model's front, −z, turned to the drive at metre m)
        la, lo = at[label]; a, b, _ = line('centralpark')[m // 10]; pin(asset, label, math.degrees(math.atan2((b - lo) * math.cos(math.radians(la)), a - la)) + turn, **o)
    facing_road('nyc_tavern', 'Tavern on the Green', 110, clearM=30); facing_road('nyc_maine', 'USS Maine Monument', 560, clearM=12); facing_road('nyc_sherman', 'Sherman Monument', 1010, clearM=8, scale=1.4); facing_road('nyc_engineers', "Engineers' Gate", 3610, clearM=6); facing_road('nyc_lebow', 'Fred Lebow', 3600, clearM=3)
    S['paving'] = []
    S['parkGrounds'] = {'file': 'routes/scenes/centralpark-park.json', 'reachM': 420, 'path': '#8f8b83', 'bridle': '#9a8468', 'drive': '#83827e'}
    S['buildingKit'] = kit([{'preset': 'nyc-brownstone'}]); S['lookouts'] = []
    S['life'].update(eagles=1, ravens=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 36, 'brakeMps2': 2.8, 'side': 'left', 'lane': .2, 'bearingDeg': 150, 'pushM': 8, 'liftM': 6, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 820, 'camera': 'chase'}
    return S


SCENES = {'centralpark': centralpark}
if __name__ == '__main__': NY.main(SCENES)
