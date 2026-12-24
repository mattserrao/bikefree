#!/usr/bin/env python3
"""[colombia, 13 Dec] Writes routes/scenes/picodeaguila.json: Pico de Águila (Cali → Pance → La Vorágine → Pico de Águila),
a quiet weekend ride in the Colombia region beside KM18.

Owner, 13 Dec 2026: "On the main map, treat Colombia as a region … Keep KM18, add Pico de Aguila … follow the polish steps used
for the KM18 route. Ensure GPS spikes are smoothed … Ensure the road curves are smoothed (same as was done for KM18)."
Decisions: route from Cali (~14 km, Alto Pance → Pance road → La Vorágine → the climb by El Banqueo to the hamlet under the
peak); a quiet weekend ride (no race); fog at the base that clears as you climb.

The same region as KM18 (the Valle del Cauca's west slopes, 1,000–1,700 m), so the scene starts from KM18's built scene —
its andes pack, palette, vegetation bands and planting rules, vista, sky, sound, life and every polish fix — and overrides what
differs here: the road, the places, the fog's heights, the buildings by stretch, the boards, and no race day.
Run after the road changes and before `npm run routes:build`:
  python3 tools/build_park_routes.py picodeaguila   (the road: BRouter car profile, spikes filtered, light Gaussian)
  python3 tools/picodeaguila_scene.py
"""
import copy, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'routes', 'scenes', 'picodeaguila.json')
BASE = os.path.join(ROOT, 'tools', 'sources', 'km18-base.json')      # (KM18's scene as it was when this route took it over; what KM18 has had since is its own: km18 treatment, 24 Dec 2026)
old = json.load(open(PATH)) if os.path.exists(PATH) else {}

END = 13718          # the hamlet under the peak (the route's end, routes/parks/picodeaguila.gpx)
# landmarks (metres along the route; OSM, 13 Dec 2026)
CANAVERAL = 771      # Alto Pance's shops (Calle 18)
ECOPARQUE = 5423     # Ecoparque Río Pance, beside the road
CLUB = 6854          # the Club de Departamento crossing (the climb's start in the riders' segments)
VORAGINE = 7263      # La Vorágine: the police post, Las Torres restaurant, the village
BANQUEO = 12260      # El Banqueo: the school (I.E. Pance, sede Laureano Gómez)

S = copy.deepcopy(json.load(open(BASE)))
# KM18-only parts: the race, its finish sequence, its places and walls, its far files, its hero barrio
for k in ('raceDay', 'roadWalls', 'heroFronts', 'place', 'boards', 'lookouts', 'farCity', 'farLand', 'roadStub', 'preview'):
    S.pop(k, None)

S['title'] = 'Pico de Águila'
S['region'] = 'Cali, Valle del Cauca, Colombia'
S['description'] = ('Pico de Águila: a weekend climb out of Cali — from Alto Pance along the Pance road, past the Ecoparque and the '
                    'river parks to La Vorágine, then up the narrow road by El Banqueo to the hamlet under the peak (1,662 m). '
                    'Morning fog in the valley that clears as you climb.')
S['seed'] = 2604
S['sound'] = {'note': 'a weekend morning: birdsong along the Río Pance, tienda music and motos at La Vorágine, the cloud forest above',
              'base': {'woods': 0.4, 'open': 0.25}}
# the curves eased as on KM18 (owner: "the road curves smoothed, same as KM18"): every bend to a 25 m radius, at most 6 m off
# the mapped line (test/smooth-turns.test.mjs picodeaguila)
S['roadAlign'] = {'turns': {'minRadiusM': 25, 'maxShiftM': 8}}   # (8: the hairpin at 11.28 km needs it for 25 m)

# fog at the base, clearing as you climb (owner, 13 Dec): the valley floor under a bank from 850 m; thick to ~1,100 m (about
# km 3, the Pance road), gone by 1,350 m (about km 8, above La Vorágine)
S['weather'] = {'presets': ['clear', 'clouds', 'rain'],
                'labels': {'clear': 'Morning fog, clearing', 'clouds': 'Clouds on the Farallones', 'rain': 'Afternoon rain'},
                'bankBaseM': 850, 'bankTop': 500, 'bank': 1, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 250, 'fogInM': 240, 'fogMinM': 240,
                'bankSky': True, 'bankBurnM': 500,
                'mist': {'fromM': END - 1500, 'amount': 0.4}}

# the road: Cali's Calle 18 and the Pance road (tertiary, asphalt) to La Vorágine; then the corridor the city rehabilitated
# (cali.gov.co, "La Vorágine – Pico de Águila"): narrow, patched, concrete and asphalt by turns, no lines on the climb
S['road'] = {'surface': 'worn', 'markings': 'co', 'zones': [
    {'fromM': 0, 'toM': 4000, 'surface': 'fresh', 'tone': 1.12, 'warm': 0.08},
    {'fromM': 4000, 'toM': VORAGINE + 120, 'surface': 'patched', 'tone': 1.22, 'warm': 0.12, 'centre': 0.6},
    {'fromM': VORAGINE + 120, 'toM': END, 'surface': 'worn', 'patches': 0.6, 'tone': 1.32, 'warm': 0.2, 'centre': 0, 'edges': False, 'pavedM': 5.0},
], 'coPassing': [[1200, 3800]]}
S['verge']['markers'] = {'units': 'km', 'climbs': [{'name': 'Pico de Águila', 'fromM': CLUB, 'toM': END}]}
S['verge']['debris'] = [{'fromM': VORAGINE, 'toM': END, 'density': 0.35}]

S['mountainRoad']['guardwalls'] = [
    {'fromM': VORAGINE, 'toM': END, 'where': 'cut', 'style': 'concrete', 'riseM': 2.4},
    {'fromM': VORAGINE + 400, 'toM': END - 200, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14, 'gaps': [{'fromM': BANQUEO - 150, 'toM': BANQUEO + 150}]},
]
S['mountainRoad']['chevrons'] = {'fromM': VORAGINE, 'chevronDeg': 40}
S['mountainRoad']['culverts'] = {'fromM': 0, 'toM': END, 'minDepthM': 3.5, 'maxCount': 24}

S['terrainBuild'] = old.get('terrainBuild', S.get('terrainBuild', {}))
S['terrainGridFile'] = 'routes/scenes/picodeaguila-terrain.grid.bin.gz'
S['placesFile'] = 'routes/scenes/picodeaguila-places.bin.gz'

# buildings by stretch: Alto Pance's gated condominiums and walled villas (cali-norte), the Pance road's restaurants, river
# parks and fincas (valle-vereda), the climb's fincas and El Banqueo (valle-finca)
S['buildingKit']['styles'] = [
    {'fromM': 0, 'toM': 2600, 'preset': 'cali-norte', 'frontFloors': {'withinM': 22, 'max': 2}},
    {'fromM': 2600, 'toM': VORAGINE - 250, 'preset': 'valle-vereda', 'shops': 0.35},
    {'fromM': VORAGINE - 250, 'toM': VORAGINE + 250, 'preset': 'valle-vereda', 'shops': 0.8, 'frontFloors': {'withinM': 22, 'max': 2},
     'archetypes': {'village': 1, 'cottage': .2, 'shed': .1, 'farmhouse': 0, 'block': 0, 'chalet': 0, 'mazot': 0}, 'endShops': True,
     'awningColors': ['#a7372f', '#2f5d7a', '#3f6b3a', '#b8862f']},
    {'fromM': VORAGINE + 250, 'preset': 'valle-finca'},
]
S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.4, 'frontM': 30, 'reachM': 1400, 'streetsM': 45,
                'zones': [[0, 2600]],   # Alto Pance's walks
                'forecourts': [[2600, END]]}   # gravel fronts at the restaurants, La Vorágine and the fincas

# the kit's pieces where they fit (models/ascenso/kit.json: the same region)
S['place'] = [
    # La Vorágine: the restaurants and stands of a weekend morning, motos parked out front
    {'asset': 'as_kiosko', 'atM': VORAGINE - 30, 'side': 'right', 'lateralM': 7.5, 'clearM': 3},
    {'asset': 'as_mesas', 'atM': VORAGINE - 18, 'side': 'right', 'lateralM': 8.5, 'clearM': 3},
    {'asset': 'as_frutas', 'atM': VORAGINE + 40, 'side': 'left', 'lateralM': 6.6, 'clearM': 3},
    {'asset': 'as_moto', 'atM': VORAGINE - 24, 'side': 'right', 'lateralM': 6.2, 'facing': 'along'},
    {'asset': 'as_moto', 'atM': VORAGINE - 21, 'side': 'right', 'lateralM': 6.4, 'facing': 'along', 'rot': 12},
    {'asset': 'as_auto', 'atM': VORAGINE + 60, 'side': 'left', 'lateralM': 7.0, 'facing': 'along'},
    # the Ecoparque's gate: a fruit stand
    {'asset': 'as_frutas', 'atM': ECOPARQUE, 'side': 'right', 'lateralM': 6.6, 'clearM': 3},
    # Virgins' grottoes at bends on the climb
    {'asset': 'as_gruta', 'atM': 8180, 'side': 'left', 'lateralM': 6.2, 'clearM': 2},
    {'asset': 'as_gruta', 'atM': 11720, 'side': 'right', 'lateralM': 6.2, 'clearM': 2},
    # the caserío under the peak: food points (komoot tip: "points for food and private farms"), a shed, tables
    {'asset': 'as_galpon', 'atM': END - 60, 'side': 'right', 'lateralM': 11.5, 'clearM': 9},
    {'asset': 'as_kiosko', 'atM': END - 25, 'side': 'left', 'lateralM': 7.2, 'clearM': 3},
    {'asset': 'as_mesas', 'atM': END - 35, 'side': 'left', 'lateralM': 9.0, 'clearM': 3},
    {'asset': 'as_moto', 'atM': END - 45, 'side': 'right', 'lateralM': 6.4, 'facing': 'along'},
    {'asset': 'as_banca', 'atM': END - 15, 'side': 'left', 'lateralM': 6.0, 'rot': 180},
]
# living-post fences along the climb's pastures (6 m bays, a gap now and then)
import random as _r
_rf = _r.Random(26)
for (a, b, side) in ((8600, 9400, 'right'), (9600, 10500, 'left'), (10700, 11300, 'right')):
    m = a
    while m < b:
        if _rf.random() > .06:
            S['place'].append({'asset': 'as_cerca', 'atM': m, 'side': side, 'lateralM': 8.6 + _rf.random() * .4, 'facing': 'along', 'rot': 90, 'unlessBuilt': 3})
        m += 6.05

S['boards'] = [
    {'atM': 60, 'kind': 'info', 'style': 'co', 'title': 'Vía a Pance', 'lines': ['La Vorágine 7 km', 'Pico de Águila 14 km'], 'side': 'right'},
    {'atM': 3000, 'kind': 'town', 'style': 'co', 'title': 'Pance', 'lines': ['Corregimiento']},
    {'atM': ECOPARQUE - 150, 'kind': 'info', 'style': 'co', 'title': 'Ecoparque Río Pance', 'lines': ['200 m'], 'side': 'right'},
    {'atM': VORAGINE - 200, 'kind': 'town', 'style': 'co', 'title': 'La Vorágine'},
    {'atM': BANQUEO - 150, 'kind': 'town', 'style': 'co', 'title': 'El Banqueo'},
    {'atM': END - 300, 'kind': 'town', 'style': 'co', 'title': 'Pico de Águila'},
    {'atM': END - 40, 'kind': 'col', 'style': 'co', 'title': 'Pico de Águila', 'alt': 1662, 'side': 'left'},
    {'atM': BANQUEO - 60, 'kind': 'limit', 'number': 30, 'side': 'right'},
]
S['lookouts'] = []
# the two spans the terrain bake found with the ground well under the road (build_terrain_grid.py): the Río Pance by the
# Ecoparque (11 m) and a quebrada on the climb (12 m); plain concrete slabs (the KM18 bridges' colours)
S['bridges'] = [
    {'fromM': 5612, 'toM': 5680, 'name': 'Puente Río Pance', 'creek': {'name': 'Río Pance', 'widthM': 12}},
    {'fromM': 10523, 'toM': 10611, 'name': 'Puente de la quebrada', 'creek': {'name': 'Quebrada', 'widthM': 4}},
]
# Pance's condominiums and villas are detached houses: no splitting into row lots (KM18's barrio rule)
S['places'] = {k: v for k, v in S['places'].items() if k != 'splitLots'}
S['preview'] = {'positionM': VORAGINE + 900, 'camera': 'chase'}
# [pico finish, 14 Dec] (owner: the same finish as KM18; a view worth pivoting to) KM18's roll-out — coast 60 m past the line,
# brake, ease left, the camera arcs round the rider — then out and up like a drone. Measured on the scene's ground from the
# end (road heading 146°): left of the road everything from 90° to 120° lies under the eye out to the far land, the ground
# falling ~650 m to the Cauca valley; the peak and the ridge close the right side, a knoll the near left. But the col is a
# broad shoulder: from eye height a bench 150–200 m out hides the drop (stills: only haze over it). So the camera rises:
# 112° left (a bearing of ~34°, toward Cali), 60 m out and ~30 m over the slope, 12° down — the climb's last bends winding
# below, the fincas on the slope, the valley falling away into the morning haze (which the finish thins as the view comes up)
S['finishView'] = {**S['finishView'], 'viewDeg': 112, 'pushM': 60, 'liftM': 24, 'pitchDeg': -12,
                   'clear': {**S['finishView']['clear'], 'fromDeg': 85, 'toDeg': 140, 'nearDeg': [65, 160]}}
S['roadStub'] = {'lengthM': 60}   # the road goes on past the hamlet as a track
# the far view of Cali to the north-east, and the far land, built for this route
S['farCity'] = {**json.load(open(BASE))['farCity'], 'file': 'routes/scenes/picodeaguila-farcity.json'}
S['farLand'] = {'file': 'routes/scenes/picodeaguila-far.json', 'nearM': 8000, 'holeM': 5000, 'visibilityM': 120000}
# a quiet weekend: no race (life keeps KM18's vultures, tanagers and hummingbirds, the cows at fixed spots moved here)
S['life']['smallBirds'] = {**S['life']['smallBirds'], 'fromM': VORAGINE + 500, 'toM': END - 100}
S['life']['moments'] = [{'kind': 'cow', 'atM': 9800, 'count': 3, 'where': 'valley', 'lateralM': [14, 30], 'spacingM': 12}]
S['life']['cows'] = [{'atM': 10400, 'radiusM': 250, 'count': 6, 'lateralM': 110}]
# the planted stands are KM18's Los Pinos only
S['vegetation']['zones'].pop('stands', None)

# [pico de águila treatment, 23 Dec 2026] the places, the river, the climb, the summit and who is there: tools/picodeaguila/ (its ground: ground.py, once after the terrain bake; its models: kit.py)
import sys; sys.path.insert(0, os.path.join(ROOT, 'tools'))
import picodeaguila as pa
from sea_slope import Way
api = {'END': END, 'R': _r.Random(1662), 'Way': Way('picodeaguila'), 'W': Way('picodeaguila').at, 'put': lambda a, m, sd, lat, **o: {'asset': a, 'atM': m, 'side': sd, 'lateralM': lat, **o}}
pa.before(S, api); S['kits'] = [*S['kits'], 'models/picodeaguila/domingo.json', 'models/life/air.json']; S['roadsidePeople'] = []

# [colombia finish, 19 Dec 2026] the barrio's streets closed on both sides: hollow block, bare concrete, painted fronts, roller doors, iron stairs (models/town/town-ba.json)
from old_town import old_town
old_town(S, [(*pa.PANCE, ['casabaja', 'tienda', 'balconada', 'cafe', 'corredor', 'casabaja', 'ventanales']), (7075, 7232, ['humilde', 'granero', 'casabaja', 'tienda', 'corredor', 'humilde', 'cafe'], {'gaps': [[7180, 7232, 'left']]}), (12120, 12250, ['humilde', 'granero', 'casabaja', 'tienda', 'humilde', 'corredor'])], kit=['ba', 'co'], seed=27, sun=(24, 104), baked='morning', region='barrio', colours={'top': '#4a80b8', 'horizon': '#c2cdd0', 'sun': '#ffd8a6', 'hemiSky': '#ece6d8', 'hemiGround': '#8a8464'}, hemiI=1.7, sunI=3.0, exposure=1.1, saturation=.94, air=.5,
           lines=True, strings=False, bounce=.24,
           grade={'saturation': 1.0, 'contrast': .08, 'warm': .14, 'lift': .018, 'sun': 1.06, 'sky': .98})

import finish; [S.pop(k, None) for k in ('scrub', 'relief')]; S = pa.after(finish.apply('picodeaguila', S), api)      # [scenery run 1]
items = list(S.items())
lines = ['{'] + [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' + (',' if i < len(items) - 1 else '') for i, (k, v) in enumerate(items)] + ['}']
open(PATH, 'w').write('\n'.join(lines) + '\n')
print(f'wrote {os.path.relpath(PATH, ROOT)} ({len(S)} keys)')
