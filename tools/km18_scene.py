#!/usr/bin/env python3
"""[km18, 12 Dec] Writes routes/scenes/km18.json: KM 18 (Cali → Kilómetro 18, Vía al Mar) on race day.

Kept as a script, not hand-edited JSON, because the distances hang together (zones, crowds, boards, paint, segments
all come off the same landmark list below). The places, terrain and road are the built files; run this after the road
changes and before `npm run routes:build`.

  python3 tools/km18_scene.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'routes', 'scenes', 'km18.json')
old = json.load(open(PATH))

END = 16830          # the stage's end (the route's turn, routes/parks/km18.gpx)
FINISH = 16770       # the line, at the top ([km18 realism] 55 m before the ride stops under the footbridge: the roll-out)
BRIDGE = END + 3.5   # the KM 18 footbridge (owner's photo; the satellite puts it at the route's end): the ride stops 2.5 m short of its barriers
# landmarks (metres along the route; GPX and OSM, 12 Dec 2026)
CHURCH = 3357        # Iglesia San Ignacio de Loyola (the hairpin below it at 2929)
HAIRPIN = 2929
SALADITO = 10371     # Estación de Bomberos X9, El Saladito
MAMMA_MIA = 15464    # the restaurants below the top

S = {}
S['format'] = 'bikefree-scene-1'
S['style'] = 'stylized'
S['title'] = 'KM18'   # [km18 realism, 13 Dec] (owner: "Rename back to KM18"; the race keeps its name on the banners)
S['region'] = 'Cali, Valle del Cauca, Colombia'
S['description'] = ('KM18: the Clásica Farallones\' queen stage on Cali\'s own climb, KM 18: from Santa Rita up the Vía al Mar through the hillside barrios of Terrón Colorado and '
                    'Vista Hermosa, over the dry west hills with the city below, through El Saladito and the cloud forest of La Elvira to '
                    'the top at Kilómetro 18 (1,989 m). A morning fog that clears as you climb. Real ground, real houses '
                    '(Microsoft footprints), drawn in the gentle cartoon look.')
S['seed'] = 1818
S['sound'] = {'note': 'race-day crowd and the finish loudspeaker; birdsong in the cloud forest (auto from the blocks)', 'base': {'woods': 0.35, 'open': 0.25}}
S['trees'] = {'nearM': 50}
S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': 0.07, 'warm': 0.2, 'lift': 0.02, 'sun': 1.05, 'sky': 0.95}}
S['terrain'] = 'real-mountain'
# [ascenso polish, 12 Dec] (owner: "some curves in the road are too sharp") the 10 m samples turned the rider in
# snaps (10 °/m per m without easing); every bend eased to a 25 m radius at most 6 m off the mapped line
# (rider ≤ 2.5 °/m, change ≤ 0.4 °/m per m: test/smooth-turns.test.mjs km18)
S['roadAlign'] = {'turns': {'minRadiusM': 25, 'maxShiftM': 6}}
S['realHorizon'] = False
S['assets'] = 'models/scenery/coastal.json'
S['extraAssets'] = ['models/scenery/regional.json']
S['biome'] = 'tropical'
# [ascenso polish, 12 Dec] no 'argillite' (it turned on Glacier's red-and-green cliff formations: the flat orange cut
# banks); the road cuts in red-brown laterite, grassed over toward their foot (vista rock.cuts)
# [ascenso polish, 12 Dec] the dry west hills in December: straw and olive pasture, not a lawn green
S['palette'] = {
    # [km18 feel, 13 Dec] (Street View, Sep) the hills at 4.5 and 6.8 km are green, not straw (meadow #9a9258 → #83894c); steep
    # ground and cut banks overgrown, a mossy olive (cliff #7a6656 → #636b48)
    'grass': '#6c7c44', 'meadow': '#83894c', 'rock': '#7d786e', 'cliff': '#636b48', 'snow': '#f1f4f5',
    'water': '#3d7f86', 'shallowWater': '#7f9a86', 'forest': '#284a2c', 'canopy': '#21412a', 'sand': '#b48a62',
    'farTint': '#8aa0ae', 'farTintAmount': 0.34, 'ice': '#dfe9ef', 'scree': '#a8907a', 'cutRock': '#80604c', 'burn': '#a6a196',
    'fireweed': '#c4669c', 'shrub': '#3f6a35', 'hay': '#aaa566', 'farmland': '#959b5f', 'village': '#9a8e7e', 'villageAmount': 0.75,
}
S['snowLineM'] = 9000
S['treelineM'] = 4200
S['vegetation'] = {
    'layout': 'forest-edge', 'canopyM': 22, 'edge': {'mownM': 5.0, 'shrubM': 7.5}, 'treeScale': [0.85, 1.15],   # [km18 feel, 13 Dec] edge 6.5/10 → 5/7.5: green to the road's edge (Street View 13.4, 15.8 km), not parkland
   
    'cover': ['pastocorto', 'guinea', 'helecho', 'pastocorto', 'guineaseca', 'guinea'], 'coverScale': [0.6, 1.1],
    'vergeDensity': 0.85, 'forestDensity': 1.0, 'rich': True, 'coverBoost': 1.7,   # [km18 perf, 13 Dec] 2.2 → 1.7: ground cover was ~375k triangles at the hairpin
    'sliceScatter': True, 'tierKeep': [1, 0.66, 0.5],
    # the view of Cali: the trees on the valley side open up now and then above the barrios
    'windows': {'everyM': 700, 'lengthM': 190, 'reachM': 280, 'downhill': True, 'downhillM': 160, 'keep': 0.12, 'atLengthM': 220,
                'at': [6400, 7600, 8900, 9600, 12300]},
    'zones': {
        'pack': 'andes', 'dryBelowM': 1500,
        'bands': [
            # the dry west hills above the barrios: guamo and samán, guadua and plantain in the gullies, blossom here and there
            {'maxM': 1350, 'mix': {'guamo': 0.3, 'saman': 0.14, 'guadua': 0.16, 'palma': 0.08, 'platano': 0.12, 'yarumo': 0.2},
             'sunny': {'guamo': 0.4, 'yarumo': 0.3, 'saman': 0.3},
             'wet': {'guadua': 0.55, 'platano': 0.2, 'yarumo': 0.25}},
            # the transition (Patio Bonito to El Saladito)
            {'maxM': 1700, 'mix': {'guamo': 0.2, 'yarumo': 0.16, 'encenillo': 0.16, 'roble': 0.12, 'guadua': 0.12, 'eucalipto': 0.1, 'palma': 0.04, 'platano': 0.06, 'sarro': 0.04},
             'wet': {'guadua': 0.45, 'sarro': 0.2, 'yarumo': 0.35}, 'shady': {'encenillo': 0.35, 'roble': 0.3, 'sarro': 0.15, 'yarumo': 0.2}},
            # the cloud forest of La Elvira: roble andino and encenillo, tree ferns in the damp, plantation pine and eucalyptus by KM 18
            {'maxM': 9000, 'mix': {'roble': 0.34, 'encenillo': 0.27, 'yarumo': 0.13, 'sarro': 0.16, 'eucalipto': 0.1},   # [km18 realism] no pines (owner)
             'wet': {'sarro': 0.45, 'yarumo': 0.2, 'encenillo': 0.35}, 'shady': {'roble': 0.4, 'sarro': 0.3, 'encenillo': 0.3}},
        ],
        # [ascenso polish, 12 Dec] (owner: "Purple trees?" → keep a few) the flowering guayacán and gualanday only in the
        # barrios and veredas (built-up land cover), a few among the yards' guamos, palms and plantains
        # [ascenso polish, 12 Dec] crown radius and crown base (m, the grown models' at scale 1): no branches over the road
        # below 5.5 m — upstate-trees.js ANDES_SPECIES, andes-forms.js
        'crowns': {'saman': [12, 4.5], 'guamo': [5.5, 3.3], 'roble': [6.5, 9.6], 'encenillo': [5, 4.9], 'eucalipto': [4, 15.4],
                   'guayacan': [6, 4.2], 'gualanday': [6.5, 4.5], 'palma': [4.5, 13], 'sarro': [3.6, 3.5], 'guadua': [6, 2],
                   'platano': [2.8, 1.2], 'mango': [5.5, 2.2], 'guayabo': [3.5, 1.4], 'yarumo': [5, 9], 'pino': [3, 3]},
        # [km18 feel, 13 Dec] (owner: "Los Pinos: add some back in here") the Pinus patula plantations the place is named for, from
        # the Los Pinos segment's start (3.2 km below the bridge) to past the tall conifers of Street View's 15.8 km frame; a third
        # of the trees within 60 m of the road (vegetation/forest.js stands)
        'stands': [{'fromM': 13300, 'toM': 16200, 'reachM': 60, 'share': 0.33, 'mix': {'pino': 1}}],
        'town': {'mango': .24, 'guayabo': .14, 'platano': .2, 'palma': .14, 'guamo': .12, 'yarumo': .06, 'guayacan': .06, 'gualanday': .04},
        # [ascenso polish, 12 Dec] no Rockies leftovers from the generic mountain scatter
        'swap': {'alpineflowers': 'botoncillo', 'sage': 'fique', 'shrub0': 'bore', 'shrub1': 'cafeto', 'rock0': 'fique', 'rock1': 'helecho',
                 'fern': 'helecho', 'grass': 'guinea', 'beargrass': 'fique', 'paintbrush': 'lirio', 'glacierlily': 'margarita', 'huckleberry': 'cafeto', 'lupine': 'besito'},
        'roles': {'snag': ['eucalipto0', 'eucalipto0'], 'regrowth': ['guamo0', 'guamo1'], 'fireweed': 'heliconia', 'log': ['tronco0', 'tronco1'],   # [ascenso polish] logs, stumps, branches; no grey boulders in the pastures
                  'stump': 'tocon', 'moss': 'musgo', 'branch': 'rama', 'stone': 'fique', 'creekShrub': 'heliconia', 'dryShrub': 'fique',
                  'moistShrub': ['bore', 'cafeto'], 'krummholz': ['cafeto', 'cafeto'], 'chute': ['bore', 'heliconia'], 'talus': ['bromelia', 'helecho'],
                  'openPlant': ['helecho', 'heliconia'], 'dryPlant': 'fique', 'giants': 'roble|saman|eucalipto', 'broadCrowns': 'saman|guamo'},
        'grasses': {'east': [['guineaseca', 0.5], ['guinea', 0.8], ['pastocorto', 1]], 'alpine': [['pastocorto', 0.55], ['helecho', 0.85], ['bromelia', 1]],
                    'subalpine': [['pastocorto', 0.5], ['helecho', 0.75], ['guinea', 1]], 'valley': [['guinea', 0.55], ['pastocorto', 0.85], ['guineaseca', 1]]},
        'under': ['helecho', 'bromelia', 'pastocorto', 'musgo'],   # [km18 realism] the cloud forest floor: fern, bromeliads, moss
    },
}
S['vista'] = {
    'rock': {'ribs': 0.4, 'ledges': 0.35, 'scree': 0.2, 'cuts': 0.3},   # [km18 feel, 13 Dec] cuts 0.65 → 0.3: overgrown (Street View), bare laterite in patches
    'meadow': {'mottle': 0.8}, 'forest': {'crowns': 0.9, 'boost': 1.7},
    'haze': {'strength': 0.66, 'rangeM': 5200, 'falloffM': 900, 'blue': 0.32},
    'ridgeInk': {'strength': 0.3, 'thresh': 0.22, 'startM': 450},
    'clouds': {'count': 28, 'minM': 5000, 'maxM': 15000, 'spanM': 1300},
}
S['atmosphere'] = {'fogNearM': 1700, 'fogFarM': 24000, 'airDensity': 0.00034, 'airFalloff': 0.0012}
# the morning fog over Cali (user, 12 Dec: "morning with fog that clears as you ascend so views expand and become clear"): a
# bank from 900 m to 1,450 m; the road starts inside it at 1,045 m and climbs out over the last 300 m of its depth
# (fully thick below 1,150 m, gone by 1,450 m, about km 7), with the city under a thinning sea of cloud behind
S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Morning fog, clearing', 'clouds': 'Clouds on the Farallones', 'rain': 'Afternoon rain'},
                'bankBaseM': 900, 'bankTop': 550, 'bank': 1, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 300, 'fogInM': 300,
    # [km18 feel, 13 Dec] (owner: "foggier at the base, clear as you climb") thick to ~1,200 m (about km 3), not 1,150 m,
    # the far edge in to 240 m there (it stopped at 450 m), still gone by 1,450 m (about km 7)
    'bankFadeM': 250, 'fogInM': 240, 'fogMinM': 240,
    # [ascenso polish, 12 Dec] a visible morning: the sky greys inside the bank; above it the bank burns off over 500 m
    'bankSky': True, 'bankBurnM': 500,
    # [km18 realism] the cloud forest's thin mist over the last 2 km (owner: clear top, light mist)
    'mist': {'fromM': END - 2000, 'amount': 0.5}}
S['water'] = {'lakeReachM': 4000}
S['packs'] = ['andes']
S['post'] = True
S['bridgeColors'] = {'structure': '#9a948a', 'rail': '#b0aba2'}
# [ascenso polish, 12 Dec] (owner: "The road paint in the center and the edges: is this accurate to the road in Colombia?")
# markings "co" (road-surface.js): yellow centre line — double continuous where overtaking is barred (bends you can't
# see through), segmented elsewhere — and continuous white edge lines, 12 cm (Manual de Señalización Vial 2015, ch. 3);
# in the barrios the paint is faded and broken (centre 0.55)
S['road'] = {'surface': 'worn', 'markings': 'co', 'zones': [
    # the 6.2 km repaved in Oct 2026 (Portada al Mar to the San Ignacio church): fresh black
    {'fromM': 0, 'toM': CHURCH + 150, 'surface': 'fresh', 'tone': 1.12, 'warm': 0.08},
    {'fromM': CHURCH + 150, 'toM': 6600, 'surface': 'patched', 'tone': 1.25, 'warm': 0.15, 'centre': 0.55},
    {'fromM': 6600, 'toM': 12000, 'surface': 'worn', 'patches': 0.5, 'tone': 1.3, 'warm': 0.2},
    {'fromM': 12000, 'toM': END, 'surface': 'worn', 'patches': 0.35, 'tone': 1.22, 'warm': 0.12},
], # [km18 feel, 13 Dec] double continuous yellow is the rule (Street View, 10 spots: 7 of 8 with paint visible); the one
   # stretch that read as a single segmented line, below the La Cabaña straight (~15.8 km)
   'coPassing': [[15000, 15600]]}
S['verge'] = {
    'markers': {'units': 'km', 'climbs': [{'name': 'KM 18', 'fromM': 0, 'toM': FINISH}]},
    'poles': [],   # [ascenso polish] (those were snow poles)
    'posts': [],
    'debris': [{'fromM': 6600, 'toM': 10300, 'density': 0.4}],
    'reachM': 1300,
}
S['terrainBuild'] = old.get('terrainBuild', {})
S['look'] = 'gentle'
S['timeOfDay'] = 'morning'
S['lighting'] = {'baked': 'morning', 'windowM': 6000}
# [ascenso polish, 12 Dec] concrete kerb walls along the cut banks (the drops get W-beam guardrail: settlement.js, the
# andes pack's guardrail0); utility poles of grey concrete with the street lights (the andes pack's pole0)
S['poles'] = {'side': 'left', 'spacingM': 40, 'lateralM': 6.4}
S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'chevrons': {'fromM': 600, 'chevronDeg': 40},   # [km18 realism] yellow-black curve chevrons on the sharp bends
    'guardwalls': [{'fromM': 600, 'toM': END, 'where': 'cut', 'style': 'concrete', 'riseM': 2.2},
    # [ascenso polish] galvanised W-beam on the drop past the barrios; open at El Saladito and the restaurants at the top
    # [km18 feel, 13 Dec] (Street View) the drop side changes by stretch: nothing on the open hills (6.8 km), a low cast
    # concrete wall (9.3, 16.7 km), W-beam (10.4, 15.8 km) — not one rail from the barrios to the top
    {'fromM': 8800, 'toM': 9800, 'style': 'concrete', 'dropM': 3, 'openAtBuildingsM': 14},
    {'fromM': 9800, 'toM': 12000, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14, 'gaps': [{'fromM': SALADITO - 150, 'toM': SALADITO + 150}]},
    {'fromM': 12000, 'toM': 14500, 'style': 'concrete', 'dropM': 3, 'openAtBuildingsM': 14},
    {'fromM': 14500, 'toM': 16300, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14}], 'culverts': {'fromM': 0, 'toM': END, 'minDepthM': 3.5, 'maxCount': 30}}
S['bridges'] = []
S['signs'] = []
S['lookouts'] = [{'atM': 8240, 'side': 'left', 'widthM': 5, 'lengthM': 26, 'style': 'concrete'}]
S['preview'] = {'positionM': 2400, 'camera': 'chase'}
S['terrainGridFile'] = 'routes/scenes/km18-terrain.grid.bin.gz'
S['osm'] = {'corridorM': 1500, 'tileDeg': 0.02}
S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 300, 'landcoverCellM': 20, 'footprints': ['osm', 'ms'], 'landcover': 'worldcover',
               'splitLots': {'minAreaM2': 120, 'lotM': [5, 8]}, 'streets': True}   # [ascenso polish] the merged terraces cut into house lots
S['placesFile'] = 'routes/scenes/km18-places.bin.gz'
S['buildings'] = {'reachM': 6000, 'chunkM': 1500}
# [ascenso polish] chunkM 400: each stretch's near detail is a smaller last step (it was a 16 ms frame per km)
# [km18 perf, 13 Dec] reachM 9000 (the default) → 5000: from El Saladito the whole barrio 3–6 km below was drawn at full cost
# (348k triangles in 24 calls) as specks in the haze; detailReachM 650 → 400: canopies, steps and gutters past 400 m are
# under a pixel
S['buildingKit'] = {'detailM': 120, 'dressingM': 70, 'chunkM': 400, 'detailBudgetMs': 2, 'lowKeepM': 220, 'reachM': 5000, 'detailReachM': 400, 'styles': [
    # [km18 feel, 13 Dec] (Street View, 1.5 km) one and two storeys on the road, the taller houses behind (frontFloors)
    {'fromM': 0, 'toM': 620, 'preset': 'cali-norte', 'frontFloors': {'withinM': 22, 'max': 2}},
    {'fromM': 620, 'toM': 6600, 'preset': 'cali-ladera', 'frontFloors': {'withinM': 22, 'max': 2}},
    {'fromM': 6600, 'toM': SALADITO - 300, 'preset': 'valle-vereda'},
    # [km18 feel, 13 Dec] (Street View, 10.4 km) El Saladito: a row of open-fronted shops under red awnings
    {'fromM': SALADITO - 300, 'toM': SALADITO + 300, 'preset': 'valle-vereda', 'shops': 0.85, 'frontFloors': {'withinM': 22, 'max': 2},
     # (a shop is a 'village' house's: the row's houses mostly that type, shops on the gable ends too)
     'archetypes': {'village': 1, 'cottage': .15, 'shed': .1, 'farmhouse': 0, 'block': 0, 'chalet': 0, 'mazot': 0}, 'endShops': True,
     'awningColors': ['#a7372f', '#b3392e', '#c0412f', '#8f2f2a', '#a7372f', '#2f5d7a']},
    {'fromM': SALADITO + 300, 'toM': 11700, 'preset': 'valle-vereda'},
    {'fromM': 11700, 'toM': 16200, 'preset': 'valle-finca'},
    # the top: the weekend restaurants and arepa stands, their awnings and tables out front
    {'fromM': 16200, 'preset': 'valle-finca', 'shops': 0.75, 'frontPorch': 0.7},
]}
# [ascenso polish, 12 Dec] sidewalks, aprons, retaining walls and side streets where houses front the road
S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.2, 'frontM': 30, 'reachM': 1400, 'streetsM': 45,
               # [km18 feel, 13 Dec] (Street View) a narrow kerb walk on the house side through Santa Rita and Terrón Colorado,
               # and the summit's (the owner's photo); none from Vista Hermosa up: dirt verges, and gravel forecourts in front
               # of the houses, El Saladito's shops and the forest restaurants
               'zones': [[0, 3500], [END - 350, END]],
               'forecourts': [[3500, 6600], [SALADITO - 300, SALADITO + 300], [12000, END - 350]]}
# [km18 feel, 13 Dec] (Street View, 2.95 km) La curva de San Ignacio: a long concrete retaining wall on the rider's left,
# painted end to end — invented pieces and tags, no words (roadside/road-walls.js); behind the walk, the crowd in front of it
S['roadWalls'] = [{'fromM': 2875, 'toM': 3005, 'side': -1, 'offM': 1.5, 'heightM': 2.8, 'graffiti': 0.75, 'seed': 18}]   # (~6.6k triangles: Balanced's 2 M budget at the hairpin)
# [ascenso polish, 12 Dec] (owner: "Building detail is poor, needs more blender work") the route's Blender kit
# (tools/blender/ascenso/ascenso.py → models/ascenso/kit.json): the barrio houses that front the road drawn as whole hero
# houses (roadside/route-place.js heroFronts), the landmarks at their real places, the stands up at KM 18, the race kit
S['kits'] = ['models/ascenso/kit.json']
# [km18 perf, 13 Dec] the placed models' LOD distances (default 180 / 600 m): the 561 leafy fence bays and the hero houses
# take their simpler levels sooner (the fences cost 60k triangles at El Saladito)
S['placeLodM'] = [140, 420]
S['heroFronts'] = {'fromM': 620, 'toM': 6600, 'maxOffM': 14, 'maxAreaM2': 150, 'share': 0.9,
                   'assets': {'as_casa0': [5.6, 9.0], 'as_casa1': [6.2, 8.5], 'as_casa2': [6.8, 10.0], 'as_casa3': [5.8, 8.0],
                              'as_casa4': [7.2, 9.5], 'as_casa5': [6.0, 9.0], 'as_casa6': [6.6, 10.5], 'as_casa7': [5.4, 8.5]}}
S['place'] = [
    # the landmarks (OSM positions; turned to the road, set back clear of it)
    {'asset': 'as_iglesia', 'lat': 3.453498, 'lon': -76.570371, 'faceRoad': True, 'frontM': 18, 'clearM': 22},
    {'asset': 'as_escuela', 'lat': 3.464854, 'lon': -76.588042, 'faceRoad': True, 'frontM': 11, 'clearM': 22},
    {'asset': 'as_bomberos', 'lat': 3.489615, 'lon': -76.603197, 'faceRoad': True, 'frontM': 6.5, 'clearM': 12},
    {'asset': 'as_bomba', 'lat': 3.457936, 'lon': -76.582632, 'faceRoad': True, 'frontM': 9.5, 'clearM': 14},
    {'asset': 'as_bomba', 'atM': 140, 'side': 'right', 'lateralM': 16, 'clearM': 14},
    # [km18 feel, 13 Dec] (Street View, 4.5 km) Vista Hermosa: a high-tension tower on the hill, painted-tyre planters on the verge
    {'asset': 'as_torre_at', 'atM': 4560, 'side': 'right', 'lateralM': 75, 'rot': 20},
    {'asset': 'as_llantas', 'atM': 4420, 'side': 'right', 'lateralM': 4.7, 'facing': 'along', 'rot': 90, 'unlessBuilt': 3},
    {'asset': 'as_llantas', 'atM': 4475, 'side': 'right', 'lateralM': 4.7, 'facing': 'along', 'rot': 90, 'unlessBuilt': 3},
    {'asset': 'as_llantas', 'atM': 4530, 'side': 'right', 'lateralM': 4.7, 'facing': 'along', 'rot': 90, 'unlessBuilt': 3},
    {'asset': 'as_llantas', 'atM': 4610, 'side': 'right', 'lateralM': 4.7, 'facing': 'along', 'rot': 90, 'unlessBuilt': 3},
    # the Mirador's bench
    {'asset': 'as_banca', 'atM': 8238, 'side': 'right', 'lateralM': 6.2, 'rot': 180},
    {'asset': 'as_banca', 'atM': 8250, 'side': 'right', 'lateralM': 6.2, 'rot': 180},
    # El Saladito and La Elvira: a fruit stand, a kiosk, motos
    {'asset': 'as_frutas', 'atM': SALADITO + 120, 'side': 'right', 'lateralM': 6.4, 'clearM': 3},
    {'asset': 'as_moto', 'atM': SALADITO + 128, 'side': 'right', 'lateralM': 6.2, 'facing': 'along'},
    {'asset': 'as_frutas', 'atM': 13460, 'side': 'left', 'lateralM': 6.4, 'clearM': 3},
    # the top (16.2–16.8 km): restaurants, arepa stands, tables, motos (Mamma Mia II's spot: an invented restaurant)
    {'asset': 'as_restaurante', 'lat': 3.507221, 'lon': -76.620117, 'faceRoad': True, 'frontM': 8, 'clearM': 14},
    {'asset': 'as_restaurante', 'atM': 16420, 'side': 'left', 'lateralM': 17, 'clearM': 14},

    {'asset': 'as_kiosko', 'atM': 16330, 'side': 'right', 'lateralM': 6.8, 'clearM': 3},
    {'asset': 'as_kiosko', 'atM': 16520, 'side': 'left', 'lateralM': 6.8, 'clearM': 3},
    {'asset': 'as_mesas', 'atM': 16535, 'side': 'left', 'lateralM': 10, 'clearM': 4},
    {'asset': 'as_frutas', 'atM': 16270, 'side': 'left', 'lateralM': 6.6, 'clearM': 3},
    {'asset': 'as_moto', 'atM': 16340, 'side': 'right', 'lateralM': 9.5, 'facing': 'along'},
    {'asset': 'as_moto', 'atM': 16344, 'side': 'right', 'lateralM': 9.8, 'facing': 'along', 'rot': 15},
    {'asset': 'as_moto', 'atM': 16515, 'side': 'left', 'lateralM': 9.4, 'facing': 'along', 'rot': -10},
    # [km18 realism, 13 Dec] the summit as in the owner's photo and the satellite view: the yellow footbridge over the road,
    # the finish barriers set across the road under it (the backstop), restaurant sheds with zinc roofs hard against the road
    # on both sides, cars and motos on the shoulders, the postres tent by the stairs, a merengón stall, the yellow hump
    {'asset': 'as_puente', 'atM': BRIDGE, 'side': 'right', 'lateralM': 0, 'facing': 'along', 'clearM': 11, 'overRoad': True},
    *[{'asset': 'as_valla', 'atM': BRIDGE + .2, 'side': sd, 'lateralM': l, 'facing': 'along', 'overRoad': True} for sd in ('left', 'right') for l in (1.25, 3.75)],
    # [km18 feel, 13 Dec] (Street View, 13.4 km) the forest road's weekend restaurants: a zinc-roofed shed back from a gravel
    # pull-off, motos parked out front
    {'asset': 'as_galpon', 'atM': 13230, 'side': 'left', 'lateralM': 12, 'clearM': 9},
    {'asset': 'as_moto', 'atM': 13222, 'side': 'left', 'lateralM': 6.4, 'facing': 'along', 'rot': 12},
    {'asset': 'as_moto', 'atM': 13226, 'side': 'left', 'lateralM': 6.6, 'facing': 'along', 'rot': -8},
    {'asset': 'as_galpon', 'atM': 14380, 'side': 'right', 'lateralM': 12, 'clearM': 9},
    {'asset': 'as_moto', 'atM': 14372, 'side': 'right', 'lateralM': 6.5, 'facing': 'along'},
    {'asset': 'as_galpon', 'atM': 15520, 'side': 'left', 'lateralM': 12, 'clearM': 9},
    {'asset': 'as_auto', 'atM': 15530, 'side': 'left', 'lateralM': 7.2, 'facing': 'along'},
    {'asset': 'as_galpon', 'atM': END - 125, 'side': 'right', 'lateralM': 11.5, 'clearM': 9},
    {'asset': 'as_galpon', 'atM': END - 72, 'side': 'right', 'lateralM': 11.5, 'clearM': 9},
    {'asset': 'as_galpon', 'atM': END - 140, 'side': 'left', 'lateralM': 11.5, 'clearM': 9},
    {'asset': 'as_galpon', 'atM': END - 88, 'side': 'left', 'lateralM': 11.5, 'clearM': 9},
    {'asset': 'as_galpon', 'atM': END - 30, 'side': 'left', 'lateralM': 12, 'clearM': 9},
    {'asset': 'as_toldo', 'atM': END - 5, 'side': 'right', 'lateralM': 7.9},
    {'asset': 'as_kiosko', 'atM': END - 42, 'side': 'right', 'lateralM': 6.8, 'clearM': 3},
    {'asset': 'as_resalto', 'atM': END - 26, 'side': 'right', 'lateralM': 1.75, 'facing': 'along', 'overRoad': True},
    {'asset': 'as_moto', 'atM': END - 13, 'side': 'right', 'lateralM': 6.1, 'facing': 'along', 'rot': 20},
    {'asset': 'as_moto', 'atM': END - 15, 'side': 'right', 'lateralM': 6.3, 'facing': 'along', 'rot': 25},
    {'asset': 'as_moto', 'atM': END - 58, 'side': 'left', 'lateralM': 6.2, 'facing': 'along', 'rot': -15},
    {'asset': 'as_auto', 'atM': END - 112, 'side': 'left', 'lateralM': 5.6, 'facing': 'along'},
    {'asset': 'as_auto', 'atM': END - 104, 'side': 'right', 'lateralM': 5.6, 'facing': 'along'},
    {'asset': 'as_auto', 'atM': END - 160, 'side': 'left', 'lateralM': 5.7, 'facing': 'along'},
    # the race: the podium, the TV scaffold at the line, the team cars past it
    {'asset': 'as_podio', 'atM': FINISH - 14, 'side': 'right', 'lateralM': 8.8, 'clearM': 5},
    {'asset': 'as_andamio', 'atM': FINISH - 6, 'side': 'left', 'lateralM': 8.6, 'clearM': 4},
    {'asset': 'as_carro', 'atM': FINISH - 30, 'side': 'right', 'lateralM': 5.8, 'facing': 'along', 'clearM': 4},
    {'asset': 'as_carro', 'atM': FINISH - 38, 'side': 'right', 'lateralM': 5.8, 'facing': 'along', 'clearM': 4},
    # the start: María Mulata (1997, black steel, 5 m) on the Portada al Mar roundabout behind the start line (the city's
    # survey point 76001014 on the roundabout, the monument 10 m off it)
    # [km18 open items, 13 Dec] (owner's photo from the top) a restaurant terrace's balustrade in the view's foreground,
    # 54 m out at the view's bearing (just past the camera's glide) (117° left of the heading); the terrace on the camera's side
    {'asset': 'as_mirador', 'atM': END, 'alongM': -21.8, 'side': 'left', 'lateralM': 60.1, 'facing': 'along', 'rot': -63, 'roadYM': 2.4},   # (alongM: in the end's own frame: the road bends before it)
    # two red-and-white telecom masts on the slope across, half a kilometre out in the view
    {'asset': 'as_torre', 'atM': END, 'alongM': -250, 'side': 'left', 'lateralM': 490, 'facing': 'along'},
    {'asset': 'as_torre', 'atM': END, 'alongM': -400, 'side': 'left', 'lateralM': 575, 'facing': 'along', 'rot': 30},
    {'asset': 'as_mulata', 'lat': 3.453760, 'lon': -76.549976, 'rot': 70},
    # Virgins' grottoes at the bends (the barrios' and the veredas')
    {'asset': 'as_gruta', 'atM': HAIRPIN + 40, 'side': 'left', 'lateralM': 6.2, 'clearM': 2},
    {'asset': 'as_gruta', 'atM': 7848, 'side': 'right', 'lateralM': 6.4, 'clearM': 2},
    {'asset': 'as_gruta', 'atM': 12470, 'side': 'left', 'lateralM': 6.3, 'clearM': 2},
]
# fences on living posts along the dry hills' pastures (6 m bays, a gap now and then for a gate)
import random as _r
_rf = _r.Random(18)
for (a, b, side) in ((6700, 7720, 'right'), (8420, 9820, 'left'), (8900, 9600, 'right'), (12900, 13380, 'right')):
    m = a
    while m < b:
        if _rf.random() > .06:
            S['place'].append({'asset': 'as_cerca', 'atM': m, 'side': side, 'lateralM': 8.6 + _rf.random() * .4, 'facing': 'along', 'rot': 90, 'unlessBuilt': 3})
        m += 6.05
S['cables'] = {'lifts': False, 'power': True, 'reachM': 4000}
S['groundMesh'] = {'fineCells': 32}
S['hairpinWalls'] = {'minDropM': 1, 'parapetM': 0.6, 'color': '#b9b3a6'}
S['switchbacks'] = True
S['reflectorPosts'] = False
S['farCity'] = {   # [ascenso polish, 12 Dec] owner: build the far view of Cali (tools/build_far_city.py, toolbox landmarks/far-city.js)
    'box': [-76.575, 3.33, -76.46, 3.50], 'cellM': 135, 'clearM': 1500, 'file': 'routes/scenes/km18-farcity.json',
    'cores': [[3.4516, -76.5320, 2500], [3.4720, -76.5300, 1800], [3.3750, -76.5350, 2500]],
    'maxBlocks': 6000, 'tiers': ['balanced', 'high'], 'lowBlocks': 1500,
    # the hills' landmarks, from the city's geodetic sheets: Cristo Rey (26 m, Cerro de los Cristales), Las Tres Cruces
    # (26 m and 22 m crosses, 1938)
    'landmarks': [{'kind': 'cristo', 'lat': 3.4363944, 'lon': -76.5651167, 'heightM': 26},
                  {'kind': 'cruces', 'lat': 3.467405, 'lon': -76.544266, 'heightM': 26}],
}
S['finishView'] = {   # [km18 realism, 13 Dec] the roll-out past the line: across to the left, turned toward the view, stopped at the
    # barriers under the footbridge; the camera swings to the most open bearing on the left (world.js _finishView)
    # [km18 finish, 13 Dec] (owner: smooth; coast and brake; arc round the rider; valley only; ~10 s) from the line (60 m) the
    # bike rolls on at its crossing speed and brakes at 2.6 m/s² to stop at the end; as it brakes the camera curves out round
    # the rider's side (9 m out, rising) over 6 s, holds the view 4 s, then the summary (summaryDelayS: the longest wait)
    'coastM': 60, 'brakeMps2': 2.6, 'lane': -0.28, 'turnDeg': 70, 'side': 'left', 'swingS': 6, 'holdS': 4, 'arcM': 9, 'arcUpM': 10,
    'liftM': 2.2, 'summaryDelayS': 30,
    # [km18 open items, 13 Dec] the summit is a shelf: the drop only shows from its lip, ~80 m out — the camera ends 60 m
    # out from the rider toward the view, beside a restaurant's mirador (eye 1.6 m over its floor), looking 6° down
    'pushM': 60, 'pitchDeg': -6,
    # [km18 open items, 13 Dec] (owner: keep the turn left, toward the coast side) the camera settles 112° off the end's heading,
    # behind the bridge's bank, where the ground falls 100–200 m within 600 m; what would stand in that view is cleared
    'viewDeg': 112, 'clear': {'fromDeg': 92, 'toDeg': 142, 'rM': 320, 'dipDeg': 4,
              # (owner: "I'd like to be able to see the valley below"; photo: pasture falling away, clumps and hedges) the
              # slope below open pasture out to 750 m, one cell in seven left to its trees
              'pastureM': 750, 'keep': 0.14,
              # (round the camera's glide out to the mirador, nothing built in its frame within 95 m)
              'buildM': 95, 'nearDeg': [70, 165]}}
# [km18 open items, 13 Dec] the cordillera across the valley (owner's photo: the blue ridge 10–30 km off): AWS Terrain Tiles
# out to 45 km (tools/far_terrain_route.py km18), sunk under the scene's own ground inside 8 km
S['farLand'] = {'file': 'routes/scenes/km18-far.json', 'nearM': 8000, 'holeM': 5000, 'visibilityM': 120000}
S['roadStub'] = {'lengthM': 90}   # [km18 realism] the road on past the footbridge toward Dagua
S['coastRocks'] = False   # [ascenso polish] no shoreline rocks: Cali is 100 km from the sea

# ---- boards: Colombia's green INVÍAS signs
S['boards'] = [
    {'atM': 70, 'kind': 'info', 'style': 'co', 'title': 'Clásica Farallones', 'lines': ['Etapa reina · Subida al KM 18', '16,8 km · 945 m de desnivel'], 'side': 'right'},
    {'atM': 880, 'kind': 'town', 'style': 'co', 'title': 'Terrón Colorado'},
    {'atM': 3700, 'kind': 'town', 'style': 'co', 'title': 'Vista Hermosa'},
    {'atM': 5150, 'kind': 'town', 'style': 'co', 'title': 'Patio Bonito'},
    {'atM': 8150, 'kind': 'info', 'style': 'co', 'title': 'Mirador de Cali', 'lines': ['500 m'], 'side': 'right'},
    {'atM': 10150, 'kind': 'town', 'style': 'co', 'title': 'El Saladito', 'lines': ['Corregimiento'], 'side': 'right'},
    {'atM': 12700, 'kind': 'town', 'style': 'co', 'title': 'La Elvira', 'lines': ['Corregimiento']},
    {'atM': 16420, 'kind': 'town', 'style': 'co', 'title': 'Kilómetro 18'},
    {'atM': FINISH - 25, 'kind': 'col', 'style': 'co', 'title': 'Alto de KM 18', 'alt': 1989, 'side': 'left'},
    # [km18 realism] the summit's signs in the owner's photo, the national road's shields, curve warnings before the sharp bends
    {'atM': END - 40, 'kind': 'warn', 'symbol': 'descent', 'side': 'right'},
    {'atM': END - 16, 'kind': 'limit', 'number': 20, 'side': 'right', 'lateralM': 5.2},
    *[{'atM': m, 'kind': 'ruta', 'number': 19, 'side': 'right'} for m in (600, 6400, 12100)],
    *[{'atM': b - 90, 'kind': 'warn', 'symbol': 'curveR' if d > 0 else 'curveL', 'side': 'right'} for b, d in
      ((2372, -50), (2922, 79), (3370, -55), (6332, 65), (6612, 47), (7582, -67), (7802, -61), (8172, -56), (8582, 52), (9041, -48), (10231, -47))],
]

# ---- race day: the invented Clásica Farallones (user, 12 Dec: an invented Colombian race, Vuelta and Clásico RCN style)
S['raceDay'] = {
    # [ascenso polish, 12 Dec] (owner: "crowds are too large in non-important parts of the race. Should only feature at
    # key locations, beginning end etc") the start, La curva de San Ignacio, El Saladito's fire station, the last 2 km
    # and the line; nothing on the open hills or along the barrios; (owner: "no camper vans") no camps
    'crowd': [
        {'fromM': 0, 'toM': 400, 'perM': 0.6, 'rows': 2, 'flags': 0.09, 'orange': 0.2, 'name': 'La salida, Santa Rita'},
        {'fromM': HAIRPIN - 260, 'toM': CHURCH + 140, 'perM': 0.9, 'rows': 3, 'flags': 0.12, 'orange': 0.2, 'cheer': 0.9, 'name': 'La curva de San Ignacio'},
        {'fromM': SALADITO - 150, 'toM': SALADITO + 150, 'perM': 0.55, 'rows': 2, 'flags': 0.09, 'orange': 0.2, 'cheer': 0.75, 'name': 'El Saladito'},
        {'fromM': FINISH - 2000, 'toM': FINISH - 400, 'perM': 0.55, 'rows': 2, 'flags': 0.08, 'orange': 0.2, 'cheer': 0.85, 'name': 'Los últimos 2 km'},
        {'fromM': FINISH - 400, 'toM': END, 'perM': 1.1, 'rows': 3, 'flags': 0.12, 'orange': 0.2, 'cheer': 0.9, 'name': 'La meta, KM 18'},
    ],
    'noCrowd': [],
    # [km18 open items, 13 Dec] (owner: "fans on the deck and stairs") along the footbridge's near rail either side of the
    # banner, a few at the far rail, on both stair flights and the top landing, two on the bank; [lat, along, up] in m from
    # the bridge's foot (puente(): deck 5.1 m, rails at ±1 m, the stair tower at lat 7.5–10.7)
    'perches': [
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[-8.8, -0.55, 5.14], [-3.0, -0.55, 5.14]], 'n': 5},
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[2.2, -0.55, 5.14], [6.8, -0.55, 5.14]], 'n': 4},
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[-6.0, 0.45, 5.14], [4.0, 0.45, 5.14]], 'n': 3},
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[8.3, 1.0, 0.6], [8.3, -1.0, 2.0]], 'n': 2, 'face': 'road'},
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[9.85, -1.0, 3.1], [9.85, 1.0, 4.5]], 'n': 2, 'face': 'road'},
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[8.2, -1.2, 5.1], [10.2, -1.2, 5.1]], 'n': 2},
        {'atM': BRIDGE, 'asset': 'as_puente', 'line': [[-12.6, -1.6, 4.68], [-10.6, -1.6, 4.68]], 'n': 2},
    ],
    'barriers': [{'fromM': 0, 'toM': 420}, {'fromM': FINISH - 900, 'toM': END}],
    # [ascenso polish] the gran premio de montaña's banner just before the line; the SALIDA gantry at the start
    'kom': [{'atM': FINISH - 150, 'title': 'Gran Premio de Montaña'}], 'startM': 30,
    'kmToGo': [10, 5, 4, 3, 2],
    'flammeRouge': True,
    'finishM': FINISH,
    'helicopter': True,
    'labels': {'finish': 'META', 'flamme': 'ÚLTIMO KM', 'km': 'FALTAN {n} KM', 'start': 'SALIDA'},
    # the Colombian tricolour (yellow, blue, red), Cali's football greens and reds, plain fan colours
    # [ascenso polish, 12 Dec] Colombia's tricolour (2:1:1) most of all, Santiago de Cali's five stripes, a plain yellow
    # (the national team's shirt colour); no plain rectangles in other colours
    'flags': [['co', '#fcd116', '#003893', '#ce1126']] * 4 + [['cali', '#1b2a7a', '#c8102e', '#ffffff', '#0a7a3c']] * 2 + [['valle', '#6cb4e4', '#ffffff']] + [['h', '#fcd116']],
    'spray': True, 'paintSeed': 18,
    # [ascenso polish, 12 Dec] legible from the saddle: white and yellow cans (one red), heavy letters, little overspray, the
    # symbols that read (hearts, a star, a bike, dots — no arrows or chevrons, which read as blobs)
    'paintInks': ['#f4f2ea', '#f4f2ea', '#f2c418', '#f4f2ea', '#f2c418'],   # ([km18 realism] no red: it smeared into blobs at a rider's angle) 'paintLogos': ['heart', 'star', 'bike', 'hearts'], 'paintClean': True,
    # the 'orange' share: the national team's yellow shirts and a club kit or two
    'fanShirts': ['#f6c800', '#ffd21a', '#e9b800', '#1d3f9a'],
    # written by the fans (user, 12 Dec: Spanish, invented names and slang only — no real riders)
    'paintWords': ['¡DALE!', '¡VAMOS!', '¡HÁGALE!', 'ESCARABAJOS', 'CALI ES CALI', '¡FUERZA!', '¡VAMOS MIJO!', 'KM 18', 'SÍ SE PUEDE', '¡DALE PUES!',
                   'VAMOS JUANCHO', 'FUERZA VALEN', 'DALE MAFE', 'VAMOS PIPE', '¡ÁNIMO!', '¡BERRACO!', 'COLOMBIA ♥', '¡A FONDO!', 'OÍS, ¡DALE!', 'SUBE, SUBE'],
    'paint': [{'fromM': 0, 'toM': 400, 'perKm': 30, 'words': .9}, {'fromM': HAIRPIN - 260, 'toM': CHURCH + 140, 'perKm': 34, 'words': .85},
              {'fromM': SALADITO - 150, 'toM': SALADITO + 150, 'perKm': 26, 'words': .85}, {'fromM': FINISH - 3000, 'toM': FINISH - 2000, 'perKm': 8, 'words': .9},
              {'fromM': FINISH - 2000, 'toM': FINISH - 30, 'perKm': 30, 'words': .85}],
}
S['life'] = {
    'kit': 'wildlife', 'name': 'Valle del Cauca',
    'birds': {'low': 'gallinazo', 'high': 'gallinazo'},
    # [13 Dec] golden tanagers crossing between the treetops and green hummingbirds at the verge flowers, in the cloud forest
    'smallBirds': {'fromM': 9000, 'toM': 16300, 'flocks': 3, 'perFlock': 5, 'hummers': 4, 'scale': 1.8}, 'ravens': 5, 'eagles': 3,
    'moments': [{'kind': 'cow', 'atM': 7400, 'count': 3, 'where': 'valley', 'lateralM': [14, 30], 'spacingM': 12},
                {'kind': 'cow', 'atM': 9300, 'count': 2, 'where': 'uphill', 'lateralM': [12, 22], 'spacingM': 10}],
    'cows': [{'atM': 8000, 'radiusM': 300, 'count': 8, 'lateralM': 120}, {'atM': 12900, 'radiusM': 250, 'count': 5, 'lateralM': 110}],
}
S['suite'] = {
    'kit': 'common', 'note': 'km18, 12 Dec: the common scenery suite, the Valle del Cauca\'s grown trees and forms (upstate-trees.js andes)',
    'trees': {'saman0': 'saman', 'guamo0': 'guamo', 'guamo1': 'guamo', 'mango0': 'mango', 'guayabo0': 'guayabo', 'roble0': 'roble', 'roble1': 'roble', 'encenillo0': 'encenillo', 'encenillo1': 'encenillo',
              'eucalipto0': 'eucalipto', 'guayacan0': 'guayacan', 'gualanday0': 'gualanday', 'palma0': 'palm', 'palma1': 'palm', 'sarro0': 'treefern', 'sarro1': 'treefern',
              'guadua0': 'guadua', 'guadua1': 'guadua', 'platano0': 'platano', 'platano1': 'platano', 'yarumo0': 'yarumo', 'yarumo1': 'yarumo'},
    'clouds': 0.4,
    'vergeCards': {'density': 0.75, 'outM': 8, 'tint': ['#6f9a42', '#7ea64a', '#5f8a3a', '#93a85a'], 'flowers': 0.06},
}

# [colombia finish, 19 Dec 2026] the barrio's streets closed on both sides: hollow block, bare concrete, painted fronts, roller doors, iron stairs (models/town/town-ba.json)
import sys; sys.path.insert(0, os.path.join(ROOT, 'tools'))
from old_town import old_town
old_town(S, [(1380, 1850), (4290, 4480), (5490, 5870), (10236, 10352)], seed=18, sun=(24, 100), baked='morning', region='barrio', colours={'top': '#4a80b8', 'horizon': '#c2cdd0', 'sun': '#ffd8a6', 'hemiSky': '#ece6d8', 'hemiGround': '#8a8464'}, hemiI=1.7, sunI=3.0, exposure=1.1, saturation=.94, air=.5,
           lines=True, strings=False, bounce=.24,
           grade={'saturation': 1.0, 'contrast': .08, 'warm': .14, 'lift': .018, 'sun': 1.06, 'sky': .98})

import rocks; S = rocks.apply('km18', S)      # [shared rocks]
import finish; [S.pop(k, None) for k in ('scrub', 'relief')]; S = finish.apply('km18', S)      # [scenery run 1]
from km18 import dress; S = dress(S)      # [km18 treatment, 24 Dec 2026] its own parts: tools/km18/
import settle; S = settle.apply('km18', S)      # (the kept moves: python3 tools/km18/settle_km18.py)
# one top-level key per line (the house style of the scene files)
lines = ['{']
items = list(S.items())
for i, (k, v) in enumerate(items):
    lines.append(f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' + (',' if i < len(items) - 1 else ''))
lines.append('}')
open(PATH, 'w').write('\n'.join(lines) + '\n')
print(f'wrote {os.path.relpath(PATH, ROOT)} ({len(S)} keys)')
