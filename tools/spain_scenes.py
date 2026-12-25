#!/usr/bin/env python3
"""[spain, 16 Dec 2026] Writes the Spain row's four scenes: Jaizkibel, Sa Calobra, Angliru, Madrid.

Owner, 16 Dec: "Proceed in the same fashion with Spain. Ask me questions." Answers: Sa Calobra the climb only (its profile reviewed
first); the Angliru true to life, real gradients; Madrid a golden evening, four laps; crowds on all four (Jaizkibel and San
Sebastian, the Sa Calobra summit, the Angliru's steep ramps packed both sides, the Madrid circuit). Otherwise the earlier rows'
decisions: a light and season of its own for each, real place names in the menu and invented race names on the banners.

It stands on tools/italy_scenes.py's and tools/france_scenes.py's helpers.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json; Madrid: a lap loop, "raceLaps" 4)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/espana/espana.py        the kits
  python3 tools/spain_scenes.py                 these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id>
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (16 Dec 2026).
"""
import copy, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
from italy_scenes import FINISH_VIEW, ITA_CROWNS, ITA_TREES, SC, kit, med_vegetation, put, walls
from france_scenes import col, info, pinned, road_spots, town
from old_town import REGIONS, old_town

ES, NARANJA = ['h', '#b8202c', '#f0b81e', '#f0b81e', '#b8202c'], ['h', '#ff7a1a']
WORDS = ['¡VAMOS!', '¡VENGA!', '¡VENGA, VENGA!', '¡ÁNIMO!', '¡DALE!', 'A TOPE', '¡ARRIBA!', 'SIN MIEDO', 'VAMOS LOLA', 'VENGA CHEMA', 'ÁNIMO NURIA', 'PIERNAS', '¡OLÉ!', 'YA ESTÁ']
CARS = ('es_coche', 'es_cocheb', 'es_furgo')


def base(rid, title, region, desc, seed, kits):
    S = I.base(rid, title, region, desc, seed)
    S['kits'] = kits; S['packs'] = ['alps', 'italia', 'france']
    S['verge']['markers'] = {'units': 'km', 'climbs': []}; S['verge']['rails'] = False
    S['snowLineM'], S['treelineM'] = 9000, 4000
    S['switchbacks'] = False; S.pop('hairpinWalls', None)
    S['places'].update(trimM=5.2, footprints=['osm']); S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['life'] = {'kit': 'wildlife', 'name': region, 'ravens': 5, 'eagles': 2, 'moments': []}
    return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o)
    R['labels'] = {'finish': 'META', 'flamme': 'ÚLTIMO KM', 'km': '{n} KM A META', 'start': 'SALIDA'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#b8202c', '#f0b81e', '#f4f5f0', '#ff7a1a', '#2f6fa8']
    return R


def parked(R, kinds, spots, lat=5.9): return [put(R.choice(kinds), m, sd, lat, facing='along', rot=0 if sd == 'right' else 180, clearM=2, unlessBuilt=2) for m, sd in spots]
def every(a, b, step): return range(a, b, step)


# ====================================================================================== Jaizkibel
def jaizkibel():
    END = 26460; FIN = END - 60; GUADA, ALTO, KANT, LEZO, MIRA, ZURR = 4110, 9790, 14430, 17700, 23530, 25700
    R = random.Random(71); side = I.uphill('jaizkibel', .6); sea = lambda m: 'right'
    S = base('jaizkibel', 'Jaizkibel', 'Gipuzkoa, Basque Country, Spain',
             'From the old gate of Hondarribia past the sanctuary of Guadalupe and up the green back of Jaizkibel, the Bay of Biscay four hundred metres below on your right. Down through the hairpins to Lezo, round the docks at Pasaia, over one last rise, and along the Zurriola beach into San Sebastián. A bright, blowy August afternoon.', 7101,
             ['models/espana/vasco.json', 'models/italia/kit.json'])
    S['sea'] = True; S['oceanSide'] = 'right'
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 4, 'marginM': 25}}
    S['osm'].update(corridorM=1100); S['places'].update(buildingsM=230, none=[[43.36183, -1.79146, 3], [43.3620, -1.79203, 12], [43.361819, -1.791339, 3]])   # (the old gate over the street)
    S['terrainBuild'].update(coastline='n', padM=8000, spotHeights=road_spots('jaizkibel', ((15700, 15940), (16000, 16160), (17690, 17960))), spotReachM=60, lakes=False, osmWater=False)
    S['sound'] = {'note': 'wind in the bracken, ewe bells, the sea a long way down; gulls and the race-day crowd in San Sebastián', 'base': {'woods': .25, 'open': .4}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 42, 'az': 244}, 'windowM': 6000, 'tune': {'top': '#4f8fd0', 'horizon': '#d6e4ea', 'sun': '#fff3de'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .07, 'warm': .16, 'lift': .015, 'sun': 1.1, 'sky': 1.0}}
    S['biome'] = 'coast'
    S['palette'] = {**S['palette'], 'grass': '#6f9644', 'meadow': '#7fa24a', 'rock': '#b3a184', 'cliff': '#b59d78', 'cutRock': '#ab9770', 'scree': '#b8a98a', 'sand': '#d9c8a0', 'water': '#1c5f86', 'shallowWater': '#4f9fa8', 'forest': '#3f6436', 'canopy': '#35562f', 'shrub': '#5f7a3a', 'hay': '#a8ad62', 'farmland': '#86a052', 'village': '#a89c88', 'villageAmount': .65, 'farTint': '#93a9b8', 'farTintAmount': .32, 'turfNeutral': .35}
    S['treelineM'] = 235; S['palette']['alpineScree'] = 0                       # (open pasture along the ridge)
    V = S['vegetation']
    V.update(canopyM=14, edge={'mownM': 4.5, 'shrubM': 7.5}, cover=['shortgrass', 'haygrass', 'shortgrass', 'marguerite', 'pratino', 'haygrass'], coverBoost=1.9, coverScale=[.45, .9], sliceScatter=True, forestDensity=.7, vergeDensity=.85, offRoad=True, bareAboveM=195, bareKeep=.06,
             windows={'everyM': 560, 'lengthM': 260, 'reachM': 420, 'downhill': True, 'downhillM': 260, 'keep': .08, 'atLengthM': 280, 'at': [5400, 7400, 9000, 11200, 12900]})
    Z = V['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'maxM': 180, 'mix': {'roverella': .34, 'castagno': .22, 'ash': .16, 'fieldmaple': .12, 'platane': .06, 'blackpine': .1}, 'wet': {'ash': .5, 'saule': .3, 'roverella': .2}}, {'mix': {'blackpine': .46, 'roverella': .26, 'beech': .14, 'castagno': .14}, 'shady': {'beech': .4, 'blackpine': .4, 'roverella': .2}}]
    Z['town'] = {'platane': .42, 'tilleul': .2, 'palmizio': .1, 'ash': .18, 'fieldmaple': .1}; Z['broadleaf'] = {'roverella': .45, 'castagno': .3, 'beech': .25}; Z['conifer'] = {'blackpine': .8, 'scots': .2}; Z['alpine'] = {'blackpine': 1}
    Z['crowns'] = {**ITA_CROWNS, 'platane': [6.6, 5.8], 'ash': [5, 4.6], 'beech': [4.2, 3], 'fieldmaple': [4.5, 4], 'tilleul': [4.6, 4], 'saule': [1.6, .9]}
    Z['roles'] = {**Z.get('roles', {}), 'openPlant': ['ginestra', 'fern'], 'dryPlant': 'ginestra', 'dryShrub': 'ginestra', 'moistShrub': ['macchia', 'hazel'], 'stone': 'tufo0'}
    Z['grasses'] = {k: [['haygrass', .4], ['shortgrass', .85], ['pratino', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], **ITA_TREES, 'platane0': 'platane', 'platane1': 'platane', 'tilleul0': 'tilleul', 'saule0': 'saule', 'saule1': 'saule'}, 'treesNote': 'oak, chestnut and ash in the valleys, pine plantations, gorse and bracken above', 'clouds': .5,
                  'vergeCards': {'density': .34, 'outM': 12, 'tint': ['#7f9f4a', '#8fae55', '#6f9442', '#9aa85a'], 'flowers': .08}}
    S['vista'] = {'rock': {'ribs': .35, 'ledges': .8, 'scree': .1, 'cuts': .4}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.5}, 'haze': {'strength': .16, 'rangeM': 24000, 'falloffM': 900, 'blue': .6}, 'ridgeInk': {'strength': .25, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 34, 'minM': 4500, 'maxM': 16000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 7000, 'fogFarM': 90000, 'airDensity': .00007, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sun and sea wind', 'clouds': 'Atlantic cloud', 'rain': 'Sirimiri'}}
    S['water'] = {'lakeReachM': 3000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.24, 'warm': .12, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 900, patches=.2), w(900, GUADA, pavedM=6.6), w(GUADA, KANT, patches=.35, pavedM=6.2, centre=.7), w(KANT, LEZO, patches=.3, pavedM=6.4, centre=.8), w(LEZO, MIRA, surface='fresh', tone=1.16), w(MIRA, END, surface='fresh', tone=1.15, warm=.08)]}
    S['bridges'] = [{'fromM': 26168, 'toM': 26336, 'name': 'Puente de la Zurriola', 'style': 'haunch'}]; S['bridgeColors'] = {'structure': '#bdb6a6', 'rail': '#7f8388'}   # ([visual review, 21 Dec] steel rails: the tall pale parapets read as glass slabs)
    S['verge']['markers']['climbs'] = [{'name': 'Jaizkibel', 'fromM': 2300, 'toM': ALTO}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 2400, 'toM': KANT, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, {'fromM': KANT, 'toM': 17900, 'dropM': 3, 'openAtBuildingsM': 14, 'stones': ['#b5a682', '#a89974', '#c2b391']}], culverts={'fromM': 1500, 'toM': 18000, 'minDepthM': 3, 'maxCount': 24}, chevrons={'fromM': 2000, 'chevronDeg': 55})
    S['groundMesh'].update(easeM=[9, 34], fineRoad=True)
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 6.4, 'toM': LEZO}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 18800, 'preset': 'vasco'}, {'fromM': 18800, 'preset': 'vasco', 'bigShops': 'block', 'minFloors': {'n': 4, 'withinM': 110}, 'blockForms': True, 'attached': True, 'shops': .6, 'blockShops': True, 'balconyStyle': 'iron', 'walls': {'ashlar': .4, 'render': .5, 'brick': .1}, 'roofs': {'canal': .5, 'slate': .25, 'flat': .25}, 'eaveM': .6, 'archetypes': {'block': 1, 'village': .7, 'cottage': .1, 'farmhouse': 0, 'shed': .05, 'chalet': 0, 'mazot': 0}}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.7, 'frontM': 28, 'reachM': 900, 'streetsM': 42, 'maxGrade': .3, 'zones': [[0, 1500], [LEZO, 19100], [19500, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 260, 'reachM': 18, 'color': '#b5a98f', 'pattern': 'sett'}, {'fromM': GUADA - 40, 'toM': GUADA + 60, 'reachM': 20, 'color': '#b0a58d', 'pattern': 'plain'}, {'fromM': 21300, 'toM': 21800, 'reachM': 16, 'color': '#aaa494'}, {'fromM': ZURR, 'toM': END, 'reachM': 20, 'color': '#c2b8a0', 'pattern': 'slab'}, {'fromM': FIN - 40, 'toM': END, 'reachM': 46, 'color': '#c2b8a0', 'pattern': 'slab'}]
    row = lambda a, b, l, sd, sp, e=11, **o: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': sd, 'species': sp, 'gap': .07, **o}
    S['treeRows'] = [row(60, 700, 7.8, 'left', ['platane0', 'platane1'], scale=.75), row(1100, 1700, 8.2, 'left', ['platane0', 'tilleul0']), row(24000, 25200, 7.8, 'left', ['platane0', 'platane1'], scale=.75), row(25250, 26100, 8.4, 'left', ['platane0', 'tilleul0'], 12, scale=.75), row(26335, FIN - 30, 8.2, 'left', ['platane0', 'platane1'], 10, scale=.8)]
    S['raceDay'] = race(FIN, END, [(0, 260, .7, 2, .75, 'Hondarribia'), (GUADA - 160, GUADA + 180, .6, 2, .85, 'Guadalupe'), (7000, 7540, .5, 2, .85, 'Rampas de Jaizkibel'), (ALTO - 620, ALTO + 140, 1.0, 3, .95, 'Alto de Jaizkibel'), (18300, 18560, .4, 2, .75, 'Lezo'), (21400, 21740, .5, 2, .75, 'Pasaia'), (MIRA - 300, MIRA + 80, .5, 2, .8, 'Miracruz'), (ZURR, ZURR + 420, .6, 2, .85, 'Zurriola'), (FIN - 420, FIN - 160, .9, 3, .9, 'Boulevard'), (FIN - 160, END, 1.2, 3, .95, 'Donostia')],
                        ['AUPA!', 'AURRERA!', 'GORA!', 'EUTSI!', 'JAIZKIBEL', 'DONOSTIA ♥', 'BENETAN'], 71, [NARANJA] * 4 + [ES, ['h', '#f4f5f0', '#2f6fa8']], kom=[(ALTO - 20, 'Alto de Jaizkibel')])
    S['boards'] = [info(60, 'Clásica del Cantábrico', 'Donostia-San Sebastián', '26,5 km'), *town(90, 'Hondarribia', 1500), info(2260, 'Jaizkibel', 'Alto 7,6 km', 'Pendiente media 5,8 %'), info(GUADA - 90, 'Guadalupe', 'Santuario', 'alt. 189 m'), col(ALTO, 'Jaizkibel', 455), info(12895, 'Torreón', 'Mirador', side='right'), *town(LEZO + 100, 'Lezo', 18950), *town(19620, 'Errenteria', 20900), *town(21040, 'Pasaia', 22700), info(MIRA - 250, 'Alto de Miracruz', '0,3 km'), *town(23660, 'Donostia-San Sebastián'), info(ZURR - 60, 'Zurriola', 'Centro', '0,9 km')]
    P = S['place']
    P += [pinned('es_guadalupe', 43.367023, -1.820997, 248, clearM=24, boxM=[20, 32]), pinned('es_iglesia', 43.36285, -1.79100, 260, clearM=34, boxM=[24, 48]), pinned('es_kursaal', 43.32462, -1.97871, 335, clearM=75, boxM=[128, 62], yAbs=5.2)]
    P += [put('es_torreon', 7458, 'right', 17, clearM=7), put('es_torreon', 12945, 'right', 30, clearM=7), put('es_torreon', 10420, 'left', 34, clearM=7), put('es_fronton', 21495, 'left', 42, clearM=18, unlessBuilt=12), put('es_fronton', 2080, 'left', 30, clearM=18, unlessBuilt=14)]
    P += [put('es_caserio', m, sd, l, clearM=14, unlessBuilt=11, rot=r) for m, sd, l, r in ((1980, 'right', 30, 0), (2860, 'left', 34, 12), (3320, 'right', 36, -10), (3760, 'left', 30, 0), (4620, 'left', 38, 14), (5040, 'left', 44, 0), (13960, 'left', 40, 0), (15240, 'left', 34, 10), (15700, 'right', 38, 0), (16260, 'left', 32, -8))]
    P += [put('es_almiar', m, sd, l, clearM=5, unlessBuilt=5) for m, sd, l in ((2980, 'left', 20), (3420, 'right', 18), (4700, 'left', 22), (5200, 'left', 19), (5900, 'left', 24), (13800, 'left', 22), (15320, 'left', 18), (16180, 'right', 18))]
    P += [put('es_ovejas', m, sd, l, clearM=7, unlessBuilt=6) for m, sd, l in ((5560, 'right', 17), (6380, 'left', 16), (8240, 'right', 18), (8900, 'left', 17), (10900, 'right', 18), (11700, 'left', 18), (13420, 'right', 17))] + [put('es_pottokas', m, sd, l, clearM=8, unlessBuilt=6) for m, sd, l in ((7860, 'left', 19), (9300, 'right', 20), (11260, 'right', 21), (12460, 'left', 20))]
    for k, m in enumerate((330, 345, 1010, 21430, 21446, 21462, 21478)): P.append(put(('es_pescador', 'es_pescadorb', 'es_pescadorc')[k % 3], m, 'left' if m < 21100 else 'right', 15, clearM=8, unlessBuilt=7))
    P += [put('es_traineras', m, sd, l, facing='along', rot=90, clearM=7, unlessBuilt=5) for m, sd, l in ((21660, 'right', 16), (21690, 'right', 16), (25800, 'right', 16))]
    P += [put('es_pintxos', m, sd, 8, clearM=5, unlessBuilt=2) for m, sd in ((140, 'left'), (420, 'left'), (GUADA + 70, 'left'), (KANT, 'left'), (21520, 'left'), (24450, 'left'), (25920, 'left'), (26330, 'left'), (FIN - 110, 'left'))]
    P += [put('es_barandilla', round(m, 1), 'right', 6.6, facing='along', rot=90, unlessBuilt=2) for m in every(ZURR - 40, 26000, 6)] + [put('es_farola', m, 'right', 5.7, unlessBuilt=1) for m in every(ZURR - 30, FIN, 34)]
    P += [put('it_panchina', m, 'right', 5.6, unlessBuilt=1) for m in every(ZURR, 26050, 42)]
    P += walls('jaizkibel', ((2500, 2900), (3500, 3900), (15000, 15500), (16000, 16400)), R, 5.5)
    P += parked(R, CARS, [(m, R.choice(('left', 'right'))) for m in (430, 620, 840, 1240, GUADA + 30, GUADA + 40, ALTO + 190, ALTO + 202, KANT + 20, 17300, 17700, 18100, 18900, 21260, 21900, 22200, 24000, 24250, 24600, 24900, 25150)])
    S['life'].update(eagles=3, sheep=[{'atM': 8600, 'radiusM': 240, 'count': 26, 'lateralM': 90}, {'atM': 11400, 'radiusM': 260, 'count': 24, 'lateralM': 100}], cows=[{'atM': 3100, 'radiusM': 200, 'count': 8, 'lateralM': 90}])
    S['finishView'] = {**FINISH_VIEW, 'coastM': 30, 'bearingDeg': 250, 'side': 'left', 'pushM': 4, 'liftM': 7, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 4}
    # [spain finish, 19 Dec 2026] Hondarribia and Lezo in painted timber, Pasaia's quay, San Sebastián's sandstone blocks; the sun of a late afternoon, ahead along the Zurriola
    CITY = REGIONS['donostia']; BC = CITY['houses']; EU_ = ['vasca', 'marinera', 'solariega', 'taberna', 'estrechaeu', 'vasca', 'marinera', 'taberna']; VIL = ['caserioa', 'vasca', 'estrechaeu', 'taberna']; dono = {'walls': CITY['walls'], 'walkM': 3.6}
    S['treeRows'] = [q for q in S['treeRows'] if not (q['fromM'] < 700 or 22800 < q['fromM'] < 25200)]
    old_town(S, [(14, 470, EU_), (18545, 18760, VIL), (20590, 21190, EU_, {'sides': ['left'], 'walkM': 3}), (22870, 23330, BC, dono), (23430, 24480, BC, dono), (25370, 26150, BC, {**dono, 'sides': ['left']}), (26342, FIN - 6, BC, dono)], region='euskadi', kit=['eu', 'bc'], seed=71, sun=(27, 246), baked='afternoon',
             colours={'top': '#3f7cc4', 'horizon': '#cbd9df', 'sun': '#ffe0b4', 'hemiSky': '#e6eaec', 'hemiGround': '#8f9468'}, hemiI=1.7, sunI=3.0, exposure=1.1, saturation=.96, air=.35, lines=True, bounce=.2, strings=False,
             busy=[(0, 260), (18545, 18600), (21060, 21200), (23230, 23620), (25690, 26150), (26342, FIN)], grade={'saturation': 1.0, 'contrast': .08, 'warm': .12, 'lift': .012, 'sun': 1.12, 'sky': 1.0})
    S['oldTown']['strings'] = [[40, 450, 26], [18570, 18740, 28]]
    S['preview'] = {'positionM': 8700, 'camera': 'chase'}
    return S


# ====================================================================================== Sa Calobra
def sacalobra():
    END = 10090; FIN = END - 40; NUS = 9550; GAP = 2240
    R = random.Random(72)
    S = base('sacalobra', 'Sa Calobra', 'Escorca, Mallorca, Spain',
             'The most beautiful dead end in cycling, climbed from the sea: ten kilometres from the cove of Sa Calobra through olive terraces and bare fluted limestone, hairpin over hairpin, to the knot where the road loops under its own bridge, and the Coll dels Reis. A still, blue May morning.', 7202,
             ['models/espana/calobra.json', 'models/italia/kit.json'])
    S['sea'] = True; S['oceanSide'] = 'left'
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}
    S['osm'].update(corridorM=1300); S['places'].update(buildingsM=300)
    S['terrainBuild'].update(coastline='n', padM=8000, spotHeights=road_spots('sacalobra', ((6650, 6850), (8300, 10080))), spotReachM=80)
    S['sound'] = {'note': 'small waves on the shingle, goat bells off the rock, swifts; applause at the pass', 'base': {'woods': .25, 'open': .25}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 34, 'az': 112}, 'windowM': 6000, 'tune': {'top': '#2f7fd2', 'horizon': '#cfe4ee', 'sun': '#fff1d8'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .09, 'warm': .3, 'lift': .01, 'sun': 1.15, 'sky': 1.04}}
    S['biome'] = 'coast'
    S['palette'] = {**S['palette'], 'grass': '#a39b68', 'meadow': '#b1a674', 'rock': '#cfc9ba', 'cliff': '#c9bda2', 'cutRock': '#c6b492', 'scree': '#d2cab8', 'sand': '#d8cdb2', 'water': '#136f92', 'shallowWater': '#3fb0b4', 'forest': '#4a6237', 'canopy': '#3f552f', 'shrub': '#66733c', 'hay': '#b5a86a', 'farmland': '#a39c60', 'village': '#b3a68a', 'villageAmount': .6, 'farTint': '#9db3c4', 'farTintAmount': .32, 'alpineScree': 2, 'turfNeutral': 1}
    S['treelineM'] = 300
    S['vegetation'] = med_vegetation([{'maxM': 120, 'mix': {'pinodom': .4, 'olivo': .3, 'leccio': .22, 'palmizio': .08}}, {'maxM': 420, 'mix': {'olivo': .34, 'leccio': .3, 'pinodom': .3, 'cipresso': .06}, 'sunny': {'olivo': .6, 'pinodom': .4}, 'shady': {'leccio': .7, 'pinodom': .3}}, {'mix': {'leccio': .7, 'pinodom': .3}}],
                                     {'pinodom': .4, 'palmizio': .25, 'olivo': .35}, {k: [['erbasecca', .62], ['adrygrass', .9], ['rosmarino', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}, ['erbasecca', 'adrygrass', 'erbasecca', 'rosmarino', 'thym', 'erbasecca'], {'leccio': .5, 'olivo': .3, 'pinodom': .2})
    V = S['vegetation']; V.update(offRoad=True, forestDensity=.5, vergeDensity=.55, coverScale=[.55, 1.05], coverBoost=1.3, bareAboveM=430, bareKeep=.16, windows={'everyM': 420, 'lengthM': 240, 'reachM': 380, 'downhill': True, 'downhillM': 260, 'keep': .1, 'atLengthM': 260, 'at': [3400, 5300, 6800, 7900, 9600]})
    S['suite'] = {'kit': 'common', 'note': 'the common suite with the Italian grown trees', 'trees': ITA_TREES, 'clouds': .12, 'vergeCards': {'density': .16, 'outM': 11, 'tint': ['#a8a05c', '#b5aa68', '#979150', '#bdb277'], 'flowers': .04}}
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .6, 'scree': .5, 'cuts': .7}, 'meadow': {'mottle': .7}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .4, 'rangeM': 9000, 'falloffM': 900, 'blue': .5}, 'ridgeInk': {'strength': .32, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 9, 'minM': 7000, 'maxM': 16000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 3000, 'fogFarM': 40000, 'airDensity': .0002, 'airFalloff': .0013}
    S['weather'] = {'presets': ['clear', 'clouds'], 'labels': {'clear': 'A still May morning', 'clouds': 'Cloud on the Tramuntana'}}
    S['water'] = {'lakeReachM': 3000}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': 420, 'surface': 'worn', 'tone': 1.3, 'warm': .2, 'pavedM': 5.4, 'centre': 0, 'edges': False}, {'fromM': 420, 'toM': END, 'surface': 'worn', 'tone': 1.32, 'warm': .2, 'pavedM': 5.8, 'centre': 0, 'patches': .15}]}
    S['groundMesh'].update(easeM=[9, 34], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .55, 'color': '#c2b494', 'skip': [[9528, 9574]]}
    S['verge']['markers']['climbs'] = [{'name': 'Coll dels Reis', 'fromM': 0, 'toM': END}]; S['verge']['debris'] = [{'fromM': 1500, 'toM': END - 200, 'density': .45}]
    STON = ['#c2b494', '#b3a584', '#cfc2a4']
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': STON} for a, b in ((500, 9380), (9600, FIN - 60))], culverts={'fromM': 400, 'toM': END, 'minDepthM': 3.5, 'maxCount': 20}, chevrons={'fromM': 700, 'chevronDeg': 70})
    S['bridges'] = [{'fromM': 9532, 'toM': 9568, 'name': 'Nus de sa Corbata', 'style': 'nus'}]; S['bridgeColors'] = {'structure': '#bfb191', 'rail': '#cabd9f'}
    S['buildingKit'] = kit([{'preset': 'mallorquin'}])
    S['paving'] = [{'fromM': 0, 'toM': 160, 'reachM': 15, 'color': '#c2b79c', 'pattern': 'slab'}, {'fromM': FIN - 110, 'toM': END, 'reachM': 15, 'color': '#bdb196', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 160, .5, 2, .65, 'Port de Sa Calobra'), (7900, 8060, .3, 1, .8, 'Sa Volta Llarga'), (NUS - 170, NUS + 130, .7, 2, .9, 'Nus de sa Corbata'), (FIN - 330, FIN - 120, .8, 2, .92, 'Últimes corbes'), (FIN - 120, END, 1.2, 3, .95, 'Coll dels Reis')],
                        ['ÀNIMS!', 'AMUNT!', 'VINGA!', 'SA CORBATA', 'VINT-I-SIS REVOLTS', 'SA CALOBRA ♥'], 72, [ES] * 3 + [['h', '#f0b81e', '#b8202c', '#f0b81e', '#b8202c', '#f0b81e', '#b8202c', '#f0b81e']] * 2, kom=[(FIN - 60, 'Coll dels Reis')])
    S['raceDay']['kmToGo'] = [5, 4, 3, 2, 1]
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 130}, {'fromM': FIN - 150, 'toM': END}]
    S['boards'] = [info(40, 'Pujada de sa Corbata', 'Coll dels Reis', '10,1 km · 7 %'), *town(250, 'Sa Calobra'), info(2100, 'Cala Tuent', '3 km', side='right'), info(7900, 'Sa Volta Llarga', 'alt. 525 m'), info(NUS - 260, 'Nus de sa Corbata', '270°'), col(FIN - 30, 'Coll dels Reis', 682)]
    side = I.uphill('sacalobra', .5); opp = {'right': 'left', 'left': 'right'}; up = lambda m: side(m) or 'right'; P = S['place']
    P += [pinned('es_nus', 39.832019, 2.815954, 44, yAbs=655.9), pinned('es_barcoll', 39.83199, 2.81628, 224, clearM=14, boxM=[16, 12]), put('es_torre', 1010, 'left', 70, clearM=8), put('es_chiringuito', 128, 'right', 11, clearM=7, unlessBuilt=3), put('es_chiringuito', 1560, 'left', 12, clearM=7, unlessBuilt=5)]
    P += [put('es_llaut', m, sd, l, rot=r, clearM=4, unlessBuilt=2) for m, sd, l, r in ((24, 'right', 8, 20), (32, 'right', 8.4, 35), (96, 'right', 12, 15), (103, 'right', 12.5, 30))]
    P += [put('es_autocar', m, sd, 7.2, facing='along', rot=0 if sd == 'right' else 180, clearM=6, unlessBuilt=3) for m, sd in ((520, 'left'), (534, 'left'), (FIN - 185, 'right'))]
    # ([shared rocks, 19 Dec 2026] the fluted rock at the road's edge: S['rocks'], tools/rocks.py; only the two needles at the gap stay)
    P += [put('es_aguja', GAP, sd, 15.5, rot=r, clearM=8, scale=1.0) for sd, r in (('left', 40), ('right', 160))]
    P += [put('es_cabras', m, up(m), l, clearM=5, unlessBuilt=4) for m, l in ((2700, 11), (4100, 12), (5700, 11), (7200, 11), (8350, 11), (9200, 12))]
    P += walls('sacalobra', ((300, 900), (1100, 1500), (2600, 3200), (3500, 4700), (4900, 5300)), R, 5.4)
    P += [put('es_mojon', m, 'right', 4.6) for m in range(1000, 10000, 1000)]
    P += parked(R, CARS, [(m, up(m)) for m in (440, 462, 474, 1580, 7985, 7997, FIN - 160, FIN - 148)])
    S['life'].update(eagles=3, ravens=6)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'brakeMps2': 4, 'bearingDeg': 330, 'side': 'left', 'pushM': 20, 'liftM': 22, 'pitchDeg': -10, 'arcM': 10, 'arcUpM': 8}   # (back down over the hairpins to the sea)
    S['preview'] = {'positionM': 8900, 'camera': 'chase'}
    return S


# ====================================================================================== Angliru
def angliru():
    END = 13110; FIN = END - 60; VIAP, CABA, LLAG, PICO, COBA, CABR, AVIR, PIED = 5520, 6950, 8360, 9600, 10150, 10550, 11000, 11900
    R = random.Random(73)
    S = base('angliru', 'Angliru', 'Riosa, Asturias, Spain',
             'El Infierno. Six ordinary kilometres out of La Vega past granaries and orchards to the picnic meadows of Viapará, then six that average over thirteen per cent: Les Cabanes, Los Picones, Cobayos, and the Cueña les Cabres at 23.5 %, up out of the valley mist into the sun. The real gradients, every one. A September morning.', 7303,
             ['models/espana/angliru.json', 'models/italia/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}
    S['osm'].update(corridorM=1300); S['places'].update(buildingsM=260)
    S['terrainBuild'].update(padM=9000, spotHeights=road_spots('angliru', ((2300, 2500), (10300, 10640), (11380, 11460))), spotReachM=60)
    S['sound'] = {'note': 'cowbells, a stream, a cider press in the village; then shouting, a great deal of it', 'base': {'woods': .4, 'open': .35}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 31, 'az': 122}, 'windowM': 6000, 'tune': {'top': '#5a98d8', 'horizon': '#e0e6e8', 'sun': '#fff0da'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .08, 'warm': .16, 'lift': .015, 'sun': 1.14, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#6f9440', 'meadow': '#7d9f48', 'rock': '#b5b1a6', 'cliff': '#b9b4a6', 'cutRock': '#a9a08c', 'scree': '#c4c0b4', 'forest': '#3f6234', 'canopy': '#34542d', 'shrub': '#5f7c3a', 'water': '#5f8a8c', 'shallowWater': '#84a6a0', 'hay': '#a2a85c', 'farmland': '#83a04e', 'village': '#a59a86', 'villageAmount': .6, 'farTint': '#9ab0bf', 'farTintAmount': .34, 'alpineScree': .7, 'turfNeutral': .3}
    S['treelineM'] = 1080
    V = S['vegetation']
    V.update(canopyM=14, edge={'mownM': 4, 'shrubM': 7}, cover=['shortgrass', 'haygrass', 'shortgrass', 'marguerite', 'haygrass', 'pratino'], coverBoost=1.9, coverScale=[.45, .9], sliceScatter=True, forestDensity=.75, vergeDensity=.9, offRoad=True, bareAboveM=1000, bareKeep=.05,
             windows={'everyM': 520, 'lengthM': 240, 'reachM': 380, 'downhill': True, 'downhillM': 260, 'keep': .08, 'atLengthM': 260, 'at': [5600, 7100, 8400, 9700, 10700, 11800]})
    Z = V['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'maxM': 620, 'mix': {'castagno': .42, 'roverella': .24, 'ash': .16, 'fieldmaple': .1, 'beech': .08}, 'wet': {'ash': .6, 'saule': .4}}, {'mix': {'beech': .5, 'castagno': .2, 'ash': .14, 'roverella': .16}}]
    Z['town'] = {'castagno': .3, 'fieldmaple': .3, 'ash': .2, 'tilleul': .2}; Z['broadleaf'] = {'castagno': .45, 'beech': .35, 'roverella': .2}; Z['conifer'] = {'blackpine': .5, 'beech': .5}; Z['alpine'] = {'beech': 1}
    Z['crowns'] = {**ITA_CROWNS, 'ash': [5, 4.6], 'beech': [4.2, 3], 'fieldmaple': [4.5, 4], 'tilleul': [4.6, 4], 'saule': [1.6, .9]}
    Z['roles'] = {**Z.get('roles', {}), 'openPlant': ['ginestra', 'fern'], 'dryShrub': 'ginestra', 'krummholz': ['ginestra', 'ajuniper'], 'moistShrub': ['hazel', 'macchia']}
    Z['grasses'] = {k: [['shortgrass', .5], ['haygrass', .85], ['pratino', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], **ITA_TREES, 'tilleul0': 'tilleul', 'saule0': 'saule', 'saule1': 'saule'}, 'treesNote': 'chestnut and oak below, beech to the treeline, then turf, gorse and limestone', 'clouds': .3,
                  'vergeCards': {'density': .34, 'outM': 11, 'tint': ['#7f9f46', '#8dac52', '#6d923e', '#98a656'], 'flowers': .07}}
    S['vista'] = {'rock': {'ribs': .8, 'ledges': .5, 'scree': .5, 'cuts': .5}, 'snow': {'gullies': 0, 'ledges': 0}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.5}, 'haze': {'strength': .24, 'rangeM': 14000, 'falloffM': 1400, 'blue': .55}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 22, 'minM': 4000, 'maxM': 15000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 3800, 'fogFarM': 52000, 'airDensity': .00013, 'airFalloff': .0012}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Morning mist, clearing', 'clouds': 'In the cloud', 'rain': 'Orbayu'}, 'bankBaseM': 640, 'bankTop': 250, 'bank': .9, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 200, 'fogInM': 620, 'fogMinM': 620, 'bankSky': True, 'bankBurnM': 2600}
    S['farLand'] = {'file': 'routes/scenes/angliru-far.json', 'nearM': 8000, 'holeM': 5000, 'visibilityM': 80000}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': VIAP, 'surface': 'worn', 'tone': 1.24, 'warm': .12, 'patches': .3, 'pavedM': 6, 'centre': .6}, {'fromM': VIAP, 'toM': END, 'surface': 'alpine', 'tone': 1.3, 'warm': .1, 'pavedM': 5.0, 'centre': 0, 'edges': False, 'gravel': .15}]}
    S['groundMesh'].update(easeM=[9, 34], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#a9a498'}
    S['verge']['markers']['climbs'] = [{'name': 'L’Angliru', 'fromM': 0, 'toM': END}]; S['verge']['debris'] = [{'fromM': 8000, 'toM': END - 300, 'density': .4}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 600, 'toM': VIAP, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, {'fromM': CABA - 100, 'toM': PIED, 'dropM': 5, 'openAtBuildingsM': 14, 'stones': ['#a9a498', '#9c978b', '#b5b0a4']}], culverts={'fromM': 300, 'toM': END, 'minDepthM': 3, 'maxCount': 28}, chevrons={'fromM': 500, 'chevronDeg': 65})
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 6.2, 'toM': VIAP - 200}
    S['buildingKit'] = kit([{'preset': 'asturiano'}], reachM=4500)
    S['andenes'] = {'fromM': 0, 'toM': 500, 'widthM': 1.4, 'frontM': 26, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 420]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 300, 'reachM': 15, 'color': '#aaa494', 'pattern': 'slab'}, {'fromM': FIN - 90, 'toM': END, 'reachM': 18, 'color': '#a39d90', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 260, .6, 2, .7, 'La Vega'), (VIAP - 120, VIAP + 160, .5, 2, .8, 'Viapará'), (CABA - 140, CABA + 320, 1.0, 3, .95, 'Les Cabanes'), (LLAG - 100, LLAG + 220, .7, 2, .92, 'Llagos'), (PICO - 160, PICO + 160, .9, 2, .95, 'Los Picones'), (COBA - 160, COBA + 60, 1.1, 3, .97, 'Cobayos'), (COBA + 60, CABR + 120, 1.6, 4, 1.0, 'Cueña les Cabres'), (AVIR - 120, AVIR + 260, 1.0, 3, .97, 'El Aviru'), (PIED - 160, PIED + 140, .8, 2, .95, 'Les Piedrusines'), (FIN - 240, END, 1.1, 3, .95, 'L’Angliru')],
                        ['EL INFIERNU', 'PUXA!', 'ALLÁ!', 'CUEÑA LES CABRES', '23,5 %', 'NUN PARES', 'LES CABRES ♥', 'RESPIRA'], 73, [['v', '#1f66b0', '#f2c418', '#1f66b0']] * 3 + [ES, ES, NARANJA], kom=[(12290, 'Alto de L’Angliru')])
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 240}, {'fromM': FIN - 200, 'toM': END}]
    ramp = lambda m, n, g: info(m, n, f'Rampa máxima {g} %')
    S['boards'] = [info(50, 'Subida al Infierno', 'L’Angliru', '13,1 km · 10,1 %'), *town(70, 'La Vega', 520), info(1500, 'L’Angliru', '11,6 km', 'Altitud 1 573 m'), info(VIAP - 60, 'Viapará', 'Área recreativa', 'alt. 690 m'), info(VIAP + 330, 'L’Angliru', 'Últimos 6 km: 13,1 %', 'Solo buenos desarrollos'), ramp(CABA - 60, 'Les Cabanes', 22), ramp(LLAG - 60, 'Llagos', '14,5'), ramp(PICO - 60, 'Los Picones', 20), ramp(COBA - 60, 'Cobayos', '21,5'), ramp(COBA + 90, 'Cueña les Cabres', '23,5'), ramp(AVIR - 70, 'El Aviru', '21,5'), ramp(PIED - 60, 'Les Piedrusines', 20), col(12290, 'L’Angliru', 1570)]
    side = I.uphill('angliru', .5); opp = {'right': 'left', 'left': 'right'}; up = lambda m: side(m) or 'right'; P = S['place']
    P += [put('es_horreo', m, sd, l, clearM=8, unlessBuilt=7, rot=r) for m, sd, l, r in ((330, 'left', 15, 0), (760, 'right', 17, 15), (1320, 'left', 18, 0), (1840, 'right', 16, -12), (2440, 'left', 17, 0), (3080, 'right', 17, 10), (3700, 'left', 16, 0), (4480, 'right', 18, 0), (5180, 'left', 17, 20), (VIAP + 70, 'left', 22, 0))]
    P += [put('es_caseria', m, sd, l, clearM=13, unlessBuilt=11, rot=r) for m, sd, l, r in ((1080, 'left', 28, 0), (2060, 'left', 26, 8), (2900, 'right', 30, 0), (3940, 'right', 28, -8), (4760, 'left', 28, 0))]
    P += [pinned('es_capilla', 43.23031, -5.88143, 184, clearM=12, boxM=[12, 16]), put('es_sidreria', 190, 'right', 9, clearM=6, unlessBuilt=2), put('es_sidreria', VIAP - 30, 'left', 13, clearM=7, unlessBuilt=4), put('es_sidreria', VIAP + 30, 'right', 13, clearM=7, unlessBuilt=4), put('es_fuente', 1700, 'right', 7.5, clearM=4, unlessBuilt=3), put('es_fuente', VIAP + 110, 'right', 10, clearM=4), put('es_fuente', 12180, up(12180), 9, clearM=4)]
    P += [put('es_salto', COBA + 70, 'left', 0, facing='along', overRoad=True)]
    P += [put('es_cabana', m, sd, l, clearM=8, unlessBuilt=7, rot=r) for m, sd, l, r in ((6260, 'left', 24, 0), (7700, 'right', 22, 20), (8640, 'left', 26, 0), (9180, 'right', 24, -15), (11460, up(11460), 22, 0), (12480, 'left', 30, 10), (12660, 'right', 34, 0))]
    P += [put('es_vacas', m, sd, l, clearM=8, unlessBuilt=6) for m, sd, l in ((VIAP + 200, 'left', 18), (6500, 'right', 16), (8100, 'left', 17), (9000, 'right', 17), (11700, 'left', 17), (12420, 'right', 18), (12800, 'left', 20))]
    P += walls('angliru', ((500, 900), (1400, 1800), (2200, 2700), (3300, 3800), (4200, 4700)), R, 5.2)
    P += parked(R, CARS, [(m, R.choice(('left', 'right'))) for m in (300, 420, 560, 900, 2500, VIAP - 80, VIAP - 68, VIAP + 10, VIAP + 22, VIAP + 130, VIAP + 142, FIN - 130, FIN - 118)])
    S['life'].update(eagles=4, ravens=7, cows=[{'atM': 5800, 'radiusM': 200, 'count': 10, 'lateralM': 80}, {'atM': 12500, 'radiusM': 240, 'count': 14, 'lateralM': 80}], sheep=[{'atM': 8900, 'radiusM': 220, 'count': 18, 'lateralM': 90}])
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'brakeMps2': 4, 'bearingDeg': 12, 'side': 'left', 'pushM': 10, 'liftM': 16, 'pitchDeg': -4, 'arcM': 10, 'arcUpM': 8}
    S['preview'] = {'positionM': 10420, 'camera': 'chase'}
    # [spain finish, 19 Dec 2026] La Vega's street: stone, galleries, a granary; the low sun of early morning
    old_town(S, [(30, 470)], region='asturias', seed=73, sun=(26, 122), baked='morning', colours={'top': '#4a8ad0', 'horizon': '#d3dde0', 'sun': '#ffe2b8', 'hemiSky': '#e6ebee', 'hemiGround': '#8a9468'}, hemiI=1.6, sunI=3.0, exposure=1.08, saturation=1.0, air=.4, lines=True, bounce=.2,
             busy=[(30, 260)], grade={'saturation': 1.02, 'contrast': .08, 'warm': .1, 'lift': .012, 'sun': 1.14, 'sky': 1.0})
    S['trees'] = {'look': 'fine', **S['trees']}; S['suite']['trees'].update({'blackpine0': 'pino', 'blackpine1': 'pino'})      # [tree pilot, 20 Dec 2026] this route only, until the owner says so
    return S


# ====================================================================================== Madrid
def madrid():
    END = 6090; FIN = 60; CIB, COL, RECO, ALCW, GVIA, CALL, GVIE, ALCE, PRAS, ATO, PRAN = 130, 890, 1000, 1640, 1950, 2710, 3440, 3800, 3830, 4990, 5110
    R = random.Random(74)
    S = base('madrid', 'Madrid', 'Madrid, Spain',
             'The last stage: four laps of the finishing circuit. Up the Paseo del Prado round Cibeles, out along Recoletos to the great flag at Colón, back and up the Gran Vía to the lights of Callao, down again past the Metrópolis dome and the Prado to Atocha. A gold September evening, the whole city on the barriers.', 7404,
             ['models/espana/madrid.json'])
    S['biome'] = 'forest'; S['packs'] = ['alps', 'france', 'italia']
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 4, 'marginM': 25}}
    S['osm'].update(corridorM=480, tileDeg=.008); S['places'].update(buildingsM=190, trimM=7.4, powerM=0, none=[[40.4202, -3.70083, 7]], extra=[{'ring': [[40.420108, -3.700625], [40.420153, -3.701026], [40.420485, -3.700849], [40.420359, -3.700507], [40.420108, -3.700625]], 'levels': 8}])   # (one front on the Gran Vía)
    cat = next(r for r in json.load(open(os.path.join(I.ROOT, 'routes', 'catalog.json'))) if r['id'] == 'madrid')['routing']
    S['terrainBuild'].update(padM=5000, bareEarthM=cat['bareEarthM'], spotHeights=cat['spotHeights'] + [[40.41998, -3.68873, 651], [40.4237, -3.6895, 653], [40.4075, -3.6916, 626]], lakes=False)
    S['sound'] = {'note': 'the city closed to cars: swifts, fountains, the loudspeaker echoing up the Gran Vía, the crowd every lap', 'base': {'woods': .1, 'open': .18}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 17, 'az': 268}, 'windowM': 5000, 'tune': {'top': '#4f86cf', 'horizon': '#efd9c0', 'sun': '#ffd9a3'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.08, 'contrast': .07, 'warm': .12, 'lift': .02, 'sun': 1.2, 'sky': 1.06}}
    S['palette'] = {**S['palette'], 'turfNeutral': .6, 'grass': '#7f9350', 'meadow': '#8f9a5c', 'rock': '#b8ab94', 'cliff': '#b8ab94', 'water': '#5c7a80', 'shallowWater': '#7f9a98', 'forest': '#56703c', 'canopy': '#4a6234', 'farTint': '#b8a894', 'farTintAmount': .36, 'village': '#b0a592', 'villageAmount': .85, 'farmland': '#a39a68', 'hay': '#a39a68'}
    V = S['vegetation']
    V.update(canopyM=14, edge={'mownM': 6, 'shrubM': 9}, cover=['shortgrass', 'shortgrass', 'marguerite'], coverBoost=1.2, sliceScatter=True, forestDensity=.5, offRoad=True, offPaving=True, vergeDensity=.15, windows={'everyM': 500, 'lengthM': 200, 'reachM': 260, 'downhill': False, 'downhillM': 150, 'keep': .15, 'atLengthM': 170})
    Z = V['zones']; Z['dryBelowM'] = 0; Z['bands'] = [{'mix': {'platane': .5, 'marronnier': .3, 'pinodom': .2}}]; Z['town'] = {'platane': .55, 'marronnier': .2, 'tilleul': .15, 'pinodom': .1}; Z['broadleaf'] = {'platane': .6, 'marronnier': .4}; Z['conifer'] = {'pinodom': .6, 'cipresso': .4}; Z['roles'] = {**Z.get('roles', {}), 'openPlant': ['hazel', 'hazel'], 'krummholz': ['hazel', 'hazel'], 'dryShrub': 'hazel', 'dryPlant': 'hazel'}
    Z['grasses'] = {k: [['shortgrass', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}; Z['crowns'] = {**ITA_CROWNS, 'platane': [6.6, 5.8], 'marronnier': [5.6, 3.6], 'tilleul': [4.6, 4]}
    S['suite'] = {**S['suite'], 'trees': {**ITA_TREES, 'platane0': 'platane', 'platane1': 'platane', 'marronnier0': 'marronnier', 'tilleul0': 'tilleul', 'hazel': 'hazel'}, 'treesNote': 'the avenues’ planes and horse chestnuts, cedars and cypress in the gardens', 'clouds': .3, 'vergeCards': {'density': .1, 'outM': 8, 'tint': ['#86a052', '#95aa5c'], 'flowers': .02}}
    S['vista'] = {'rock': {'ribs': 0, 'ledges': 0, 'scree': 0, 'cuts': 0}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .8, 'boost': 1.2}, 'haze': {'strength': .6, 'rangeM': 5200, 'falloffM': 500, 'blue': .2}, 'ridgeInk': {'strength': .15, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 16, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 15000, 'airDensity': .0005, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold evening', 'clouds': 'Clouds over the roofs', 'rain': 'Wet asphalt'}}
    Zn = lambda a, b, s='fresh', **o: {'fromM': a, 'toM': b, 'surface': s, 'tone': 1.15, 'warm': .08, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [Zn(0, 1640), Zn(1640, 3830, tone=1.1), Zn(3830, END)]}
    S['verge'] = {'markers': {'units': 'km', 'style': 'fr', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': ALCW, 'preset': 'madrileno'}, {'fromM': ALCW, 'toM': ALCE, 'preset': 'madrileno', 'minFloors': {'n': 7, 'withinM': 90}, 'maxFloors': 10, 'shops': .98, 'walls': {'ashlar': .62, 'render': .3, 'brick': .08}}, {'fromM': ALCE, 'preset': 'madrileno'}], reachM=2500, detailReachM=320, lowKeepM=120)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.4, 'frontM': 30, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[ALCW, ALCE]], 'forecourts': []}
    pv = lambda a, b, r, c='#b5ab99', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, 'cellM': 5, **o}
    tar = lambda a, b, r: pv(a, b, r, '#77767a', 'plain')                  # the open squares: tarmac from kerb to kerb
    S['paving'] = [tar(70, 250, 74), tar(1480, 1740, 74), tar(3790, 3960, 74), tar(790, 1010, 48), tar(4870, 5125, 56), pv(0, 70, 26), pv(250, 790, 24), pv(1010, 1480, 24), pv(1740, 1960, 18), pv(1960, 2640, 14, '#b0a696'), pv(2640, 2780, 36), pv(2780, 3440, 14, '#b0a696'), pv(3440, 3790, 18), pv(3960, 4870, 24), pv(5125, END, 24)]
    row = lambda a, b, l, sd='both', sp=('platane0', 'platane1'), e=11, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .05, **({} if sd == 'both' else {'sides': sd}), **o}
    S['treeRows'] = [row(0, 80, 8.4), row(240, 790, 8.2, scale=.9), row(1010, 1540, 8.2, 'right', scale=.9), row(1760, 1920, 8.2, 'right', scale=.6), row(3930, 4150, 8.4, scale=.95), row(4260, 4860, 8.4, scale=.95), row(5140, 5700, 8.4, scale=.95), row(5800, END, 8.4, scale=.95), row(5300, 5650, 17, 'right', ('marronnier0', 'platane0'))]
    S['treeRows'] += [{'fromM': 4880, 'toM': 5120, 'lateralM': 34, 'everyM': 11, 'species': ['platane0', 'platane1'], 'rows': 2, 'rowM': 9}]   # ([visual review, 21 Dec] the Paseo's planes round the Emperador Carlos V)
    S['raceDay'] = race(FIN, END, [(0, 100, 1.3, 3, .97, 'Meta'), (110, 230, 1.0, 3, .92, 'Cibeles'), (240, 560, .6, 2, .85, 'Recoletos'), (COL - 110, COL + 110, .9, 2, .92, 'Colón'), (1250, 1500, .5, 2, .85, 'Recoletos'), (GVIA - 60, GVIA + 420, .9, 2, .95, 'Gran Vía'), (CALL - 130, CALL + 130, 1.2, 3, .97, 'Callao'), (GVIE - 320, GVIE, .8, 2, .92, 'Metrópolis'), (4100, 4400, .6, 2, .88, 'Neptuno'), (ATO - 110, ATO + 110, .8, 2, .9, 'Atocha'), (5400, 5700, .6, 2, .88, 'Museo del Prado'), (5760, END, 1.1, 3, .95, 'Paseo del Prado')],
                        ['MADRID ♥', 'ÚLTIMA VUELTA', 'GRAN VÍA', 'SPRINT', 'AL CIELO', 'CUATRO VIENTOS'], 74, [ES] * 4 + [['h', '#c8102e'], NARANJA], start=None)
    S['raceDay'].update(kmToGo=[], barriers=[{'fromM': 0, 'toM': 600}, {'fromM': COL - 130, 'toM': COL + 130}, {'fromM': GVIA - 80, 'toM': GVIE + 40}, {'fromM': ATO - 120, 'toM': ATO + 120}, {'fromM': 5350, 'toM': END}], flammeRouge=True)
    S['raceDay']['labels'].update(finish='SALIDA · META')
    S['raceDay']['paint'] = [{'fromM': a, 'toM': b, 'perKm': 22, 'words': .85} for a, b in ((240, 520), (GVIA, GVIA + 400), (GVIE - 300, GVIE), (4120, 4400), (5780, END))]
    S['boards'] = [info(80, 'Critérium de los Vientos', 'Circuito de Madrid', '4 vueltas · 6,1 km'), info(COL - 150, 'Plaza de Colón', 'Giro'), info(GVIA - 30, 'Gran Vía', 'Callao 0,8 km'), info(CALL - 160, 'Callao', 'Giro'), info(ATO - 160, 'Atocha', 'Giro'), info(5480, 'Museo del Prado', 'Meta 0,7 km')]
    P = S['place']
    P += [pinned('es_cibeles', 40.41933, -3.69309, 253, clearM=20), pinned('es_palacio', 40.41893, -3.69205, 305, clearM=92, boxM=[124, 52]), pinned('es_neptuno', 40.41526, -3.69415, 290, clearM=18), pinned('es_puerta', 40.41998, -3.68873, 260, clearM=40), pinned('es_metropolis', 40.41886, -3.69731, 75, clearM=30, boxM=[34, 60]), pinned('es_telefonica', 40.42046, -3.70188, 184, clearM=38, boxM=[44, 44]),
          pinned('es_capitol', 40.42040, -3.70645, 97, clearM=40, boxM=[30, 70]), pinned('es_prado', 40.41390, -3.69218, 261, clearM=112, boxM=[212, 46]), pinned('es_atocha', 40.40775, -3.69171, 330, clearM=70, boxM=[70, 144]), pinned('es_colon', 40.42520, -3.69047, 180, clearM=11), pinned('es_bandera', 40.42538, -3.68955, 200, clearM=5), pinned('es_biblioteca', 40.42374, -3.69014, 290, clearM=74, boxM=[114, 92])]
    for a, b in ((20, 80), (240, 790), (1010, 1540), (3930, 4170), (4270, 4850), (5140, 5730), (5790, END - 10)): P += [put('es_farolam', m, 'right', 5.9, unlessBuilt=.5) for m in every(a, b, 36)]
    P += [put('es_farolam', m, 'right', 5.3, unlessBuilt=.4) for m in (*every(1760, 2640, 32), *every(2790, 3780, 32))]
    for k, m in enumerate([300, 460, 620, 1080, 1220, 1380, 1860, 2080, 2260, 2480, 2900, 3080, 3260, 3560, 3990, 4320, 4480, 4640, 5200, 5340, 5900]): P.append(put(('es_quiosco', 'es_terraza', 'es_metro', 'es_terraza')[k % 4], m, 'right', (9.8, 9.6, 10.4, 9.6)[k % 4] if not 1700 < m < 3800 else 8.2, unlessBuilt=1, clearM=2.5))
    P += [put('es_taxi', m, 'right', 9.2, facing='along', clearM=2, unlessBuilt=1.5) for m in (700, 706.5, 713, 1480, 1486.5, 4560, 4566.5, 4573, 5230, 5236.5)]
    S['farCity'] = {'box': [-3.722, 40.398, -3.672, 40.436], 'cellM': 84, 'clearM': 198, 'file': 'routes/scenes/madrid-farcity.json', 'storeys': [4, 8], 'mansard': False, 'floorM': 600, 'maxBlocks': 5200, 'tiers': ['balanced', 'high'], 'lowBlocks': 1400,
                    'walls': ['#e0cfae', '#d9b59c', '#e6dac2', '#c9906f', '#dfc7a2'], 'keepOut': [[40.4138, -3.6835, 620], [40.4170, -3.6835, 520], [40.4113, -3.6905, 230], [40.4075, -3.6905, 210], [40.4189, -3.6919, 110], [40.4235, -3.6897, 130], [40.4253, -3.6893, 110], [40.4200, -3.6887, 110], [40.4139, -3.6918, 160], [40.4209, -3.6945, 110]]}
    S['life'] = {'kit': 'wildlife', 'name': 'Madrid', 'ravens': 5, 'eagles': 0, 'moments': []}
    # [spain finish, 19 Dec 2026] the real city from the map (cityBlocks, as Tokyo's), the boulevards' real lanes (avenue), the Gran Vía's own fronts where you ride past them (old_town)
    S.pop('buildingKit'); S['andenes']['zones'] = []; S['streetFurniture'] = False
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'dusk': .3, 'streetLight': 0, 'reliefM': 70, 'chunkM': 300, 'sky': {'top': '#4a80c4', 'horizon': '#e6d2b8'},
                       'zones': [Q(0, ALCW, 'salamanca'), Q(ALCW, ALCE, 'granvia'), Q(ALCE, 4900, 'salamanca'), Q(4900, 5160, 'castizo', minM=18, maxM=24), Q(5160, END + 1, 'salamanca')], 'far': {'file': 'routes/scenes/madrid-farcity.json', 'kind': 'castizo', 'storeys': [4, 8], 'floorM': 600, 'maxBlocks': 5200, 'tallM': 30}}
    av = lambda a, b, l, r, wl=3.6, wr=3.6, bl='stone', br='stone': {'fromM': a, 'toM': b, 'left': l, 'right': r, 'walkL': wl, 'walkR': wr, 'beyondL': bl, 'beyondR': br}
    OUT, BACK = (1975, 2635), (2790, 3475)
    S['avenue'] = {'asphalt': '#837f7c', 'walk': '#aaa193', 'kerb': '#b5ada0', 'stone': '#b0a694', 'stretches': [av(0, 70, 7, 4.2), av(250, 790, 7, 4.2, 3, 4), av(1010, 1480, 7, 4.2, 3, 4), av(1740, OUT[0], 8, 4.2, 4, 3.4), av(*OUT, 8, 3.5, 0, 0, 'none', 'none'), av(OUT[1], BACK[0], 8, 6, 0, 4, 'none'), av(*BACK, 8, 3.5, 0, 0, 'none', 'none'), av(BACK[1], 3790, 8, 4.2, 4, 3.4), av(3960, 4870, 7, 4.2, 3, 4), av(5125, END, 7, 4.2, 3, 4)],
                   'junctions': [], 'crossings': [300, 520, 760, 1060, 1300, 1460, 1800, 2010, 2200, 2420, 2610, 2830, 3010, 3240, 3440, 4000, 4280, 4560, 4840, 5200, 5480, 5800, 6030]}
    MA = REGIONS['madrid']['houses']; S['vista']['haze'].update(strength=.22, rangeM=9000); S['atmosphere']['airDensity'] = .00016; S['road']['tint'] = [1.12, 1.06, .96]
    old_town(S, [(*OUT, MA, {'sides': ['right'], 'walkM': 3.8}), (*BACK, MA, {'sides': ['right'], 'walkM': 3.8})], region='madrid', seed=74, sun=(17, 268), baked='golden', colours={'top': '#4a80c4', 'horizon': '#e6d2b8', 'sun': '#ffcf94', 'hemiSky': '#e9e2d8', 'hemiGround': '#a8927a'}, hemiI=1.45, sunI=3.1, exposure=1.02, saturation=.98, air=.35, lines=True, bounce=.24, strings=False,
             busy=[(1975, 2320), (2580, 2635), (2790, 2840), (3120, 3475)], grade={'saturation': .98, 'contrast': .08, 'warm': .08, 'lift': .016, 'sun': 1.12, 'sky': 1.0})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 40, 'bearingDeg': 8, 'side': 'left', 'pushM': 8, 'liftM': 7, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 4}
    S.pop('roadStub')
    S['preview'] = {'positionM': 2000, 'camera': 'chase'}
    # [madrid treatment, 24 Dec 2026] each part of the ride has a file of its own (tools/madrid/<part>.py: apply(S, api)), the light last
    import madrid as MD
    return MD.dress(S, dict(END=END, FIN=FIN, ROOT=I.ROOT, put=put, pinned=pinned, R=random.Random(740)))


SCENES = {'jaizkibel': jaizkibel, 'sacalobra': sacalobra, 'angliru': angliru, 'madrid': madrid}


def main():
    I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
