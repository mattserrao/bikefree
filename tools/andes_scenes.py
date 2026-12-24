#!/usr/bin/env python3
"""[peru-bolivia, 15 Dec 2026] Writes the Peru and Bolivia row's four scenes: Valle Sagrado, Machu Picchu, Death Road, Salar de Uyuni.

Owner, 15 Dec: "Begin work on Peru and Bolivia … For the last route, make this an out and back course to double the length." Answers:
the Death Road's full climb (its upper half as a second start); Uyuni "Dry out, mirror back"; crowds in the towns only, the Death
Road and Uyuni nearly empty with small finish groups. Otherwise the Italy and France rows' decisions: a light and season of its
own for each, real place names in the menu and invented race names on the banners, surfaces by look only.

It stands on tools/italy_scenes.py's helpers and on KM 18 / Pico de Águila's tropical scenery (the "andes" pack).

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/andes/andes.py          the kits (the two ruins need the map data above); writes ruins.json, read here
  python3 tools/andes_scenes.py                 these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id>
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (15 Dec 2026).
"""
import copy, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
from italy_scenes import FINISH_VIEW, SC, kit, put

AND = json.load(open(os.path.join(SC, 'picodeaguila.json')))
RUINS = json.load(open(os.path.join(I.ROOT, 'tools', 'blender', 'andes', 'ruins.json')))
PE, BO = ['v', '#c8202c', '#f4f5f0', '#c8202c'], ['h', '#d52b1e', '#f9e300', '#007934']
WIPHALA = ['h', '#d8322a', '#f08a24', '#f6d32d', '#f4f5f0', '#3f9a4a', '#2f6fc0', '#6a3a8f']
WORDS = ['¡VAMOS!', '¡DALE!', 'FUERZA', '¡ARRIBA!', 'SÍ SE PUEDE', '¡AÚPA!', 'VAMOS NINA', 'DALE ILLARI', 'FUERZA TITO', '¡CORRE!', 'RESPIRA', 'YA FALTA POCO', 'PIERNAS', 'CORAZÓN']


def base(rid, title, region, desc, seed, kits):
    S = I.base(rid, title, region, desc, seed)
    S['kits'] = kits; S['packs'] = ['andes']; S['extraAssets'] = AND['extraAssets']; S['biome'] = 'tropical'
    S['verge']['markers'] = {'units': 'km', 'climbs': []}; S['verge']['rails'] = False
    S['vegetation'] = copy.deepcopy(AND['vegetation']); S['suite'] = copy.deepcopy(AND['suite']); S['palette'] = dict(AND['palette']); S['vista'] = copy.deepcopy(AND['vista'])
    S['vegetation']['windows'].pop('at', None); S['vegetation']['offRoad'] = True
    S['snowLineM'], S['treelineM'] = 9000, 5200
    S['bridgeColors'] = {'structure': '#9a948a', 'rail': '#b0aba2'}
    S['life'] = {**copy.deepcopy(AND['life']), 'name': region, 'moments': [], 'cows': []}; S['life'].pop('smallBirds', None); S['life'].pop('movers', None)
    S['farLand'] = {'file': f'routes/scenes/{rid}-far.json', 'nearM': 8000, 'holeM': 5000, 'visibilityM': 90000}
    S['buildingKit'] = kit([{'preset': 'andino'}])
    S['switchbacks'] = False; S.pop('hairpinWalls', None); S['places']['footprints'] = ['osm', 'ms']
    return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o)
    R['labels'] = {'finish': 'META', 'flamme': 'ÚLTIMO KM', 'km': '{n} KM A META', 'start': 'SALIDA'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#c8202c', '#f4f5f0', '#c8285a', '#e8a21f', '#2f8f6a']
    return R


def town(atM, name, *lines): return {'atM': atM, 'kind': 'town', 'style': 'co', 'title': name, **({'lines': list(lines)} if lines else {})}
def info(atM, title, *lines, side='right'): return {'atM': atM, 'kind': 'info', 'style': 'co', 'title': title, 'lines': list(lines), 'side': side}
def col(atM, title, alt): return {'atM': atM, 'kind': 'col', 'style': 'co', 'title': title, 'alt': alt, 'side': 'left'}
def bend(atM, k, side='right'): return {'atM': atM, 'kind': 'warn', 'symbol': k, 'side': side}
def pinned(asset, lat, lon, bearing, **o): return {'asset': asset, 'lat': lat, 'lon': lon, 'rot': round(-bearing, 2), 'pinned': True, 'overRoad': True, **o}
def ruin(asset, key, **o): r = RUINS[key]; return pinned(asset, r['lat'], r['lon'], 0, yAbs=r['yAbs'], **o)


def road_spots(rid, spans, step=40):
    import re
    P = [tuple(map(float, m)) for m in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', open(os.path.join(I.ROOT, 'routes', 'parks', f'{rid}.gpx')).read())]
    return [list(P[m // 10]) for a, b in spans for m in range(a, b + 1, step)]


_F = {}
def field(rid, asset, m, side, lat, cols, rows, step=24.4, tilt=2.7):
    """A block of 24 m crop tiles beside the road; none where the ground tilts more than `tilt` under one."""
    import math, re
    if rid not in _F:
        from citylib import dem
        _F[rid] = [tuple(map(float, q)) for q in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(os.path.join(I.ROOT, 'routes', 'parks', f'{rid}.gpx')).read())], dem.Sampler(14, nodata_fallback=True, kept=True)
    P, D = _F[rid]; out = []
    for c in range(cols):
        s = m + c * step; i = int(s / 10); (a, b), (e, g) = P[i - 2], P[i + 2]; k = math.cos(math.radians(a)); dx, dy = (g - b) * k, e - a; n = math.hypot(dx, dy); sg = 1 if side == 'right' else -1; rx, ry = dy / n * sg, -dx / n * sg
        for r in range(rows):
            w = lat + 12 + r * step; at_ = lambda u, v: D(P[i][0] + (ry * (w + v) + dy / n * u) / 111320, P[i][1] + (rx * (w + v) + dx / n * u) / 111320 / k)
            H = [at_(u, v) for u in (-13, 13) for v in (-13, 13)]
            if max(H) - min(H) < tilt: out.append(put(asset, round(s, 1), side, round(w, 1), facing='along', unlessBuilt=15, clearM=14))
    return out


def scatter(R, asset, a, b, every, lats, **o):
    out = []; m = a
    while m < b: out.append(put(asset, round(m, 1), R.choice(('left', 'right')), round(R.uniform(*lats), 1), **o)); m += every * R.uniform(.7, 1.3)
    return out


def river(rid, names, width, reach=520, **o):
    """The mapped river beside the road, downstream, as a stream's path."""
    import math, re
    from citylib import sources; F = sources.features(rid); W = [o_['pts'] for o_ in F['lines'] if o_['tags'].get('waterway') == 'river' and o_['tags'].get('name') in names]
    P = [tuple(map(float, q)) for q in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(os.path.join(I.ROOT, 'routes', 'parks', f'{rid}.gpx')).read())][::8]; k = math.cos(math.radians(P[0][0]))
    near = lambda p: min((p[0] - q[0]) ** 2 + ((p[1] - q[1]) * k) ** 2 for q in P) ** .5 * 111320 < reach
    joined = True
    while joined:
        joined = False
        for a in W:
            for b in W:
                if a is not b and math.dist(a[-1], b[0]) < 2e-4: W.remove(a); W.remove(b); W.append(a + b[1:]); joined = True; break
            if joined: break
    runs = []
    for w in W:
        cur = []
        for p in w:
            if near(p): cur.append([round(p[0], 5), round(p[1], 5)])
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
    return [{'name': names[0], 'widthM': width, 'path': r, **o} for r in runs if len(r) > 8]


def parked(R, kinds, spots, lat=5.8): return [put(R.choice(kinds), m, sd, lat, facing='along', rot=0 if sd == 'right' else 180, clearM=2, unlessBuilt=2) for m, sd in spots]


# ====================================================================================== Valle Sagrado
def vallesagrado():
    END = 19260; FIN = END - 40; OLLA = 18350
    R = random.Random(61)
    S = base('vallesagrado', 'Valle Sagrado', 'Urubamba, Cusco, Peru',
             'The Sacred Valley of the Incas from Urubamba to Ollantaytambo: maize fields and adobe villages beside the river, snow peaks over the ridge, and a cobbled last kilometre through an Inca street plan to the foot of the great terraces. A dry-season afternoon in June.', 6101,
             ['models/andes/valle.json', 'models/ascenso/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 10, 'maxShiftM': 4, 'marginM': 25}}
    S['osm'].update(corridorM=900); S['places'].update(buildingsM=210, trimM=5.2, none=[[-13.2561, -72.2657, 75], [-13.2567, -72.2665, 60], [-13.2563, -72.2611, 45]])
    S['sound'] = {'note': 'the Urubamba over its stones, eucalyptus in the wind, dogs and mototaxis in the villages', 'base': {'woods': .25, 'open': .35}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 36, 'az': 305}, 'windowM': 6000}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .28, 'lift': .01, 'sun': 1.14, 'sky': 1.04}}
    S['palette'].update(grass='#9c9658', meadow='#ac9f60', rock='#9a7f68', cliff='#94765e', scree='#b39a80', cutRock='#a37f60', forest='#5c7040', canopy='#4f6238', shrub='#7f8448', hay='#c4ab68', farmland='#b09a58', village='#a5835f', villageAmount=.75,
                        water='#6f8a7c', shallowWater='#93a08c', farTint='#9fb0c4', farTintAmount=.36, snow='#f4f6f8', turfNeutral=.7)
    S['snowLineM'] = 4850; S['treelineM'] = 3900
    V = S['vegetation']
    V.update(canopyM=17, edge={'mownM': 4.5, 'shrubM': 7.5}, cover=['guineaseca', 'pastocorto', 'guineaseca', 'fique', 'guineaseca', 'pastocorto'], coverScale=[.45, .9], coverBoost=1.5, vergeDensity=.6, forestDensity=.6, bareAboveM=3250, bareKeep=.1,
             windows={'everyM': 600, 'lengthM': 220, 'reachM': 340, 'downhill': True, 'downhillM': 200, 'keep': .1, 'atLengthM': 240})
    Z = V['zones']; Z['dryBelowM'] = 3400
    Z['bands'] = [{'mix': {'eucalipto': .56, 'guayabo': .2, 'guayacan': .08, 'guamo': .16}, 'wet': {'eucalipto': .5, 'guamo': .35, 'guayabo': .15}, 'sunny': {'eucalipto': .5, 'guayabo': .5}}]
    Z['town'] = {'eucalipto': .25, 'guayabo': .35, 'guamo': .25, 'gualanday': .15}; Z['broadleaf'] = {'guamo': .5, 'guayabo': .5}; Z['conifer'] = {'eucalipto': 1}
    Z['swap'].update(shrub0='guayabo', shrub1='fique', rock1='fique', fern='guineaseca', grass='guineaseca', huckleberry='guineaseca'); Z['swap'].pop('shrub0')
    Z['roles'].update(openPlant=['fique', 'guineaseca'], talus=['fique', 'guineaseca'], moistShrub=['cafeto', 'fique'], chute=['fique', 'guineaseca'], krummholz=['fique', 'fique'], creekShrub='cafeto', fireweed='botoncillo')
    Z['grasses'] = {k: [['guineaseca', .7], ['pastocorto', .9], ['fique', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}; Z['under'] = ['guineaseca', 'pastocorto', 'fique']
    S['suite'].update(treesNote='eucalyptus along the river and the lanes, small fruit trees, agave on the banks', clouds=.25, vergeCards={'density': .35, 'outM': 9, 'tint': ['#b0a864', '#a39c58', '#bfb272', '#93985a'], 'flowers': .05})
    S['vista'] = {'rock': {'ribs': .75, 'ledges': .5, 'scree': .55, 'cuts': .5}, 'snow': {'gullies': .6, 'ledges': .4}, 'meadow': {'mottle': .9}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .25, 'rangeM': 18000, 'falloffM': 2200, 'blue': .55},
                  'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 16, 'minM': 6000, 'maxM': 16000, 'spanM': 1300}}
    S['atmosphere'] = {'fogNearM': 4000, 'fogFarM': 52000, 'airDensity': .00014, 'airFalloff': .0010}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Dry-season sun', 'clouds': 'Clouds on the peaks', 'rain': 'A wet-season shower'}}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': 900, 'surface': 'worn', 'tone': 1.25, 'warm': .2, 'patches': .3}, {'fromM': 900, 'toM': 12600, 'surface': 'fresh', 'tone': 1.2, 'warm': .14}, {'fromM': 12600, 'toM': OLLA, 'surface': 'worn', 'tone': 1.3, 'warm': .2, 'patches': .25},
                 {'fromM': OLLA, 'toM': END, 'surface': 'cobble', 'tone': 1.02, 'warm': .22, 'edges': False}], 'coPassing': [[5400, 8600], [13300, 16200]]}
    S['verge']['debris'] = [{'fromM': 10200, 'toM': 12100, 'density': .4}, {'fromM': 16500, 'toM': 17300, 'density': .5}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 900, 'toM': OLLA - 200, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}], culverts={'fromM': 0, 'toM': OLLA - 200, 'minDepthM': 3, 'maxCount': 20}, chevrons={'fromM': 900, 'chevronDeg': 50})
    S['poles'] = {'side': 'left', 'spacingM': 45, 'lateralM': 6.6, 'toM': OLLA - 100}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 900, 'preset': 'andino', 'shops': .6, 'archetypes': {'village': 1, 'cottage': .6, 'block': .3, 'shed': .1, 'farmhouse': 0, 'chalet': 0, 'mazot': 0}}, {'fromM': 900, 'toM': OLLA - 200, 'preset': 'andino'},
                            {'fromM': OLLA - 200, 'preset': 'andino', 'shops': .55, 'walls': {'rubble': .55, 'rough': .35, 'render': .1}, 'plinth': 1.4, 'balconies': .4, 'stone': '#a8937f', 'archetypes': {'village': 1, 'cottage': .7, 'shed': .1, 'block': 0, 'farmhouse': 0, 'chalet': 0, 'mazot': 0}}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.3, 'frontM': 26, 'reachM': 800, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 900], [2400, 2900], [4700, 5250], [8750, 9400], [OLLA, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 300, 'reachM': 14, 'color': '#b3a087', 'pattern': 'slab'}, {'fromM': OLLA, 'toM': FIN - 60, 'reachM': 12, 'color': '#a8937c', 'pattern': 'sett'}, {'fromM': FIN - 60, 'toM': END, 'reachM': 20, 'color': '#b09b84', 'pattern': 'sett'}]
    S['streams'] = river('vallesagrado', ['Río Urubamba', 'Río Vilcanota'], 30, minRoadM=24, color='#6f9488') + river('vallesagrado', ['Río Patacancha'], 5, 260)
    S['treeRows'] = [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': sd, 'species': ['eucalipto0', 'eucalipto1'], 'gap': .08} for a, b, e, l, sd in ((1250, 1900, 9, 9, 'left'), (3250, 3750, 10, 9, 'right'), (5600, 6500, 9, 10, 'left'), (7900, 8650, 10, 9, 'both'), (9700, 10150, 9, 9, 'left'), (13350, 14250, 9, 10, 'left'), (15150, 16000, 10, 9, 'left'))]
    for r in S['treeRows']:
        if r['sides'] == 'both': r.pop('sides')
    S['raceDay'] = race(FIN, END, [(0, 260, .6, 2, .7, 'Urubamba'), (4760, 5120, .4, 1, .7, 'Tarabamba'), (8800, 9200, .5, 2, .75, 'Yanahuara'), (OLLA - 40, OLLA + 420, .7, 2, .9, 'Punku Punku'), (FIN - 560, FIN - 200, .8, 2, .9, 'Plaza de Armas'), (FIN - 200, END, 1.0, 3, .95, 'Ollantaytambo')],
                        ['VALLE SAGRADO', 'OLLANTA ♥', 'RÍO ARRIBA', 'SULPAYKI', 'KUSKA'], 61, [PE] * 4 + [['h', '#c8285a', '#e8a21f', '#2f8f6a', '#3a4fa0']])
    S['boards'] = [info(60, 'Clásica del Valle', 'Ollantaytambo', '19,3 km'), town(90, 'Urubamba', '2 871 m.s.n.m.'), town(2420, 'Moccopata'), town(4700, 'Tarabamba'), info(4950, 'Salineras de Maras', '4 km', side='left'), town(8780, 'Yanahuara'), info(12500, 'Pachar', 'Puente', side='left'), info(16960, 'Inkapintay', 'Pintura rupestre'), town(OLLA - 60, 'Ollantaytambo', '2 846 m.s.n.m.'), info(FIN - 420, 'Plaza de Armas', 'Parque Arqueológico')]
    P = S['place']
    P += [ruin('an_fortaleza', 'fortaleza', clearM=170), ruin('an_colcas', 'colcas', clearM=70)]
    P += [put('an_portada', OLLA + 60, 'right', 6.6, facing='along', clearM=6), put('an_iglesia', 250, 'left', 22, clearM=20, unlessBuilt=10), put('an_iglesia', 5060, 'right', 34, clearM=20, unlessBuilt=10), put('an_iglesia', 9060, 'right', 40, clearM=20, unlessBuilt=10), put('an_iglesia', 2620, 'left', 36, clearM=20, unlessBuilt=10)]
    for a, b, sd in ((OLLA + 110, OLLA + 420, 'right'), (OLLA + 110, OLLA + 360, 'left'), (17020, 17180, 'right'), (12350, 12500, 'right')): P += [put('an_muroinca', m, sd, 5.5 if a > OLLA else 6, facing='along', rot=90 if sd == 'right' else -90, unlessBuilt=2.5) for m in range(a, b, 6)]
    for a, m, sd, l, c, r in (('an_maiz', 950, 'right', 9, 6, 3), ('an_quinua', 1300, 'right', 9, 5, 3), ('an_barbecho', 1960, 'left', 9, 5, 3), ('an_maiz', 2150, 'right', 10, 5, 3), ('an_quinua', 2900, 'left', 9, 6, 3), ('an_maiz', 3300, 'left', 9, 6, 3), ('an_barbecho', 3780, 'right', 9, 5, 2), ('an_maiz', 4150, 'left', 9, 8, 4), ('an_quinua', 4400, 'right', 9, 5, 2),
                              ('an_maiz', 5300, 'left', 9, 7, 4), ('an_quinua', 5560, 'right', 9, 6, 3), ('an_barbecho', 6000, 'right', 9, 5, 3), ('an_maiz', 6250, 'right', 9, 8, 3), ('an_quinua', 6650, 'left', 9, 7, 3), ('an_maiz', 7100, 'left', 9, 8, 4), ('an_barbecho', 7150, 'right', 9, 5, 2), ('an_quinua', 7560, 'left', 9, 7, 3), ('an_maiz', 7950, 'right', 13, 8, 3),
                              ('an_maiz', 9420, 'right', 9, 7, 3), ('an_quinua', 9600, 'left', 13, 5, 2), ('an_maiz', 12720, 'left', 9, 7, 3), ('an_barbecho', 13000, 'right', 9, 5, 2), ('an_quinua', 13700, 'right', 9, 7, 3), ('an_maiz', 14300, 'left', 9, 8, 3), ('an_quinua', 14700, 'right', 9, 6, 3), ('an_barbecho', 15050, 'right', 9, 5, 2), ('an_maiz', 15500, 'right', 9, 7, 3),
                              ('an_maiz', 16050, 'left', 9, 8, 3), ('an_quinua', 16400, 'right', 9, 5, 2), ('an_maiz', 17300, 'right', 9, 6, 2), ('an_quinua', 17450, 'left', 9, 7, 3), ('an_maiz', 17850, 'left', 9, 8, 3)): P += field('vallesagrado', a, m, sd, l, c, r)
    P += [put('an_tren', 13260, 'left', 62, facing='along', rot=90, clearM=34, unlessBuilt=20)]
    P += [put('an_llamas', m, sd, l, clearM=5, unlessBuilt=4) for m, sd, l in ((1880, 'right', 14), (6520, 'right', 12), (10250, 'right', 11), (16280, 'right', 12), (FIN - 70, 'left', 15))] + [put('an_alpacas', m, sd, l, clearM=5, unlessBuilt=4) for m, sd, l in ((3880, 'left', 14), (8680, 'left', 13), (14080, 'right', 13), (17230, 'left', 14))]
    P += [put('an_puesto', m, sd, 7.6, clearM=4, unlessBuilt=2) for m, sd in ((330, 'left'), (340, 'left'), (5180, 'left'), (9240, 'left'), (12480, 'left'), (17215, 'right'), (FIN - 34, 'right'), (FIN - 26, 'right'), (FIN - 18, 'right'), (FIN - 10, 'right'), (FIN - 120, 'left'))]
    P += [put('an_adobes', m, sd, 9, clearM=4, unlessBuilt=3) for m, sd in ((2520, 'right'), (4880, 'left'), (9120, 'left'), (13900, 'left'))] + [put('an_chicha', m, sd, 5.8, clearM=1.5, unlessBuilt=.5) for m, sd in ((820, 'left'), (2700, 'right'), (5200, 'right'), (9330, 'right'), (OLLA + 480, 'right'))] + [put('an_apacheta', m, 'right', 7, clearM=2.5, unlessBuilt=2) for m in (10600, 11700, 16700)]
    P += parked(R, ('an_mototaxi', 'an_mototaxi', 'an_minibus', 'as_auto'), [(m, R.choice(('left', 'right'))) for m in (140, 152, 164, 420, 540, 700, 2560, 2760, 4820, 5000, 8860, 8980, 9180, 12560, OLLA - 30, OLLA + 500, OLLA + 560, OLLA + 640, FIN - 330, FIN - 318, FIN - 250)])
    S['life'].update(eagles=3, cows=[{'atM': 6900, 'radiusM': 200, 'count': 6, 'lateralM': 110}, {'atM': 14500, 'radiusM': 200, 'count': 6, 'lateralM': 110}])
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4.2, 'bearingDeg': 335, 'side': 'right', 'pushM': 58, 'liftM': 13, 'pitchDeg': 8, 'arcM': 8, 'arcUpM': 4}   # (up at the terraces)
    S['roadStub'] = {'lengthM': 3, 'markings': 'it'}
    S['buildingKit']['styles'][1]['maxFloors'] = 2
    # [colombia finish, 19 Dec 2026] Urubamba, Yanahuara and Ollantaytambo: Inca stone at the foot, adobe and limewash over it, blue balconies; the afternoon sun down the valley ahead
    S['effects'] = dict(S['effects']); TOWN = ['casainca', 'adobe_', 'posada', 'chicheria', 'celeste', 'cancha']
    I.old_town(S, [(16, 820, TOWN + ['ladrillo', 'azulejo']), (8790, 9260), (18356, 19150)], seed=31, sun=(21, 292), baked='afternoon', region='valle', colours={'top': '#2f6ab0', 'horizon': '#b4c8d6', 'sun': '#ffd09a', 'hemiSky': '#e8e2d6', 'hemiGround': '#948468'}, hemiI=1.7, sunI=3.2, exposure=1.1, saturation=.94, air=.45,
               lines=True, busy=[(0, 260), (8800, 9200), (18310, 18770)], grade={'saturation': .98, 'contrast': .08, 'warm': .12, 'lift': .01, 'sun': 1.14, 'sky': 1.02})
    S['preview'] = {'positionM': 6100, 'camera': 'chase'}
    return S


# ====================================================================================== Machu Picchu
def machupicchu():
    END = 8550; FIN = END - 40; BR = 1772
    R = random.Random(62)
    S = base('machupicchu', 'Machu Picchu', 'Aguas Calientes, Cusco, Peru',
             'Out of Aguas Calientes beside the Urubamba, over the steel bridge at Puente Ruinas and up the fourteen hairpins of the Hiram Bingham road to the gate of the Inca citadel. First light, with the cloud lifting out of the gorge.', 6202,
             ['models/andes/machu.json', 'models/ascenso/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}
    S['terrainBuild'].update(spotHeights=road_spots('machupicchu', ((0, 2300),)), spotReachM=110)   # (the gorge's floor brought to its road)
    S['osm'].update(corridorM=1200); S['places'].update(buildingsM=260, trimM=5.2, none=[[-13.16365, -72.5450, 125], [-13.1625, -72.5455, 150], [-13.1646, -72.5447, 95], [-13.16495, -72.5438, 60], [-13.1619, -72.5465, 160]])
    S['sound'] = {'note': 'the Urubamba loud in the gorge, then birds in the cloud forest; a bus changing down', 'base': {'woods': .5, 'open': .25}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 27, 'az': 72}, 'windowM': 6000, 'tune': {'top': '#7ea9d6', 'horizon': '#e3e4e0', 'sun': '#fff0da'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .07, 'warm': .1, 'lift': .02, 'sun': 1.1, 'sky': .98}}
    S['palette'].update(grass='#6f8a42', meadow='#7c9248', rock='#626b54', cliff='#4f5f3e', cutRock='#80735e', scree='#8f8c78', forest='#2c5230', canopy='#25472c', shrub='#3f6f36', water='#7f8f80', shallowWater='#a5ad9c', village='#a08a70')
    V = S['vegetation']
    V.update(canopyM=15, windows={'everyM': 520, 'lengthM': 200, 'reachM': 330, 'downhill': True, 'downhillM': 240, 'keep': .1, 'atLengthM': 240, 'at': [3900, 5100, 6300, 7400]}); Z = V['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'maxM': 2150, 'mix': {'guamo': .24, 'yarumo': .22, 'encenillo': .2, 'roble': .12, 'sarro': .12, 'platano': .04, 'guadua': .06}, 'wet': {'guadua': .3, 'sarro': .3, 'yarumo': .4}}, {'mix': {'encenillo': .4, 'roble': .22, 'yarumo': .14, 'sarro': .24}, 'wet': {'sarro': .5, 'encenillo': .5}}]
    Z['town'] = {'platano': .2, 'guamo': .3, 'sarro': .2, 'gualanday': .15, 'yarumo': .15}
    S['vista'].update(rock={'ribs': .5, 'ledges': .45, 'scree': 0, 'cuts': .35}, haze={'strength': .6, 'rangeM': 5200, 'falloffM': 900, 'blue': .3}, clouds={'count': 34, 'minM': 2600, 'maxM': 13000, 'spanM': 1300})
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 22000, 'airDensity': .00036, 'airFalloff': .0012}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Dawn cloud, lifting', 'clouds': 'In and out of cloud', 'rain': 'Cloud-forest rain'}, 'bankBaseM': 1940, 'bankTop': 230, 'bank': .85, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 260, 'fogInM': 620, 'fogMinM': 620, 'bankSky': True, 'bankBurnM': 420}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': 420, 'surface': 'worn', 'tone': 1.25, 'warm': .12, 'patches': .4, 'centre': 0}, {'fromM': 420, 'toM': BR + 40, 'surface': 'worn', 'tone': 1.25, 'warm': .15, 'patches': .5, 'centre': 0, 'edges': False}, {'fromM': BR + 40, 'toM': END, 'surface': 'tierra', 'wear': .12, 'pavedM': 5.8}]}
    S['mountainRoad'].update(chevrons={'fromM': BR + 100, 'chevronDeg': 55}, culverts={'fromM': 0, 'toM': END - 150, 'minDepthM': 3, 'maxCount': 26},
                             guardwalls=[{'fromM': BR + 80, 'toM': FIN - 120, 'dropM': 4, 'openAtBuildingsM': 12, 'stones': ['#a8a397', '#979286', '#b8b3a6']}],
                             waterfalls=[{'name': 'Cascada', 'veil': True, 'atM': 1186, 'widthM': 6, 'heightM': 14}])
    S['groundMesh'].update(easeM=[9, 34], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .6, 'color': '#a8a397'}
    S['verge']['debris'] = [{'fromM': BR + 200, 'toM': FIN - 200, 'density': .25}]
    S['verge']['markers']['climbs'] = [{'name': 'Machu Picchu', 'fromM': BR + 30, 'toM': END}]
    S['poles'] = {'side': 'left', 'spacingM': 45, 'lateralM': 6.4, 'toM': 900}
    S['bridges'] = [{'fromM': BR - 42, 'toM': BR + 2, 'name': 'Puente Ruinas'}]
    S['streams'] = river('machupicchu', ['Río Urubamba'], 24, color='#7f9a8c', belowRoadM=5)
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 1200, 'preset': 'aguascalientes'}, {'fromM': 1200, 'preset': 'andino', 'shops': .1}])
    S['andenes'] = {'fromM': 0, 'toM': 420, 'widthM': 1.4, 'frontM': 26, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 420]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 380, 'reachM': 14, 'color': '#a8a093', 'pattern': 'slab'}, {'fromM': FIN - 60, 'toM': END, 'reachM': 17, 'color': '#b5ad9c', 'pattern': 'slab'}]
    S['raceDay'] = race(FIN, END, [(0, 340, .9, 2, .85, 'Aguas Calientes'), (BR - 130, BR - 50, .5, 2, .8, 'Puente Ruinas'), (FIN - 260, END, .9, 2, .95, 'Puerta de Machu Picchu')], ['MACHU PICCHU ♥', 'CATORCE CURVAS', 'INTI', 'SULPAYKI', 'HASTA LA PUERTA'], 62, [PE] * 4 + [['h', '#c8285a', '#e8a21f', '#2f8f6a', '#3a4fa0']], kom=[(FIN - 60, 'Machu Picchu')])
    S['boards'] = [info(50, 'Subida Hiram Bingham', 'Machu Picchu', '8,5 km'), town(70, 'Machupicchu Pueblo', '2 040 m.s.n.m.'), info(BR - 130, 'Puente Ruinas', 'Santuario Histórico'), info(BR + 60, 'Machu Picchu', '14 curvas · 6,7 km'), bend(2560, 'curveL'), {'atM': BR + 90, 'kind': 'limit', 'number': 30, 'side': 'right'}, col(FIN - 70, 'Machu Picchu', 2430)]
    P = S['place']
    P += [ruin(a, 'ciudadela', clearM=c) for a, c in (('an_ciudadela', 150), ('an_ciudadelab', 120), ('an_ciudadelac', 170))]
    P += [pinned('an_puente', -13.161700, -72.536797, 204.5, yAbs=1994.1)]
    P += [pinned('an_ingreso', -13.165760, -72.543060, 119, clearM=15, boxM=[30, 6])]
    P += [put('an_bus', m, sd, 6.6, facing='along', rot=0 if sd == 'right' else 180, clearM=5, unlessBuilt=2) for m, sd in ((120, 'right'), (131, 'right'), (142, 'right'), (FIN - 100, 'left'), (FIN - 89, 'left'), (FIN - 130, 'left'), (3330, 'left'), (5600, 'left'))]
    P += [put('an_puesto', m, sd, 7.2, clearM=3, unlessBuilt=2) for m, sd in ((210, 'left'), (218, 'left'), (290, 'right'), (FIN - 160, 'right'))] + [put('an_llamas', m, sd, l, clearM=4, unlessBuilt=3) for m, sd, l in ((FIN - 190, 'left', 9), (7900, 'left', 9))]
    for a, b, sd in ((BR + 120, BR + 260, 'right'), (FIN - 260, FIN - 175, 'right')): P += [put('an_muroinca', m, sd, 5.8, facing='along', rot=90 if sd == 'right' else -90, unlessBuilt=2.5) for m in range(a, b, 6)]
    S['life'].update(smallBirds={'fromM': BR, 'toM': END, 'flocks': 3, 'perFlock': 5, 'hummers': 4, 'scale': 1.6}, eagles=2)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 28, 'brakeMps2': 4, 'bearingDeg': 334, 'side': 'left', 'pushM': 110, 'liftM': 62, 'pitchDeg': -14, 'arcM': 10, 'arcUpM': 8}   # (up over the gate: the citadel under Huayna Picchu)
    S['roadStub'] = {'lengthM': 2, 'markings': 'it'}
    S['preview'] = {'positionM': 6300, 'camera': 'chase'}
    return S


# ====================================================================================== Death Road
def deathroad():
    END = 27310; FIN = END - 60
    R = random.Random(63)
    S = base('deathroad', 'Death Road', 'Yolosa, La Paz, Bolivia',
             'The old Yungas road climbed from the bottom: twenty-seven kilometres of one-lane dirt ledge cut into the cliffs between Yolosa and Chuspipata, under waterfalls, out of hot banana country and up into the cloud. Eighteen hundred metres of climbing, hardly a house, and keep to the left.', 6303,
             ['models/andes/yungas.json', 'models/ascenso/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}
    S['osm'].update(corridorM=900); S['terrainBuild'].update(despikeM=420)
    S['sound'] = {'note': 'insects and parrots in the heat, water falling somewhere all the way up, then only dripping and wind', 'base': {'woods': .55, 'open': .25}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 50, 'az': 60}, 'windowM': 6000}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .08, 'warm': .28, 'lift': .01, 'sun': 1.1, 'sky': .98}}
    S['palette'].update(grass='#64803a', meadow='#748a40', rock='#565a44', cliff='#46503a', cutRock='#434a2e', scree='#5f5c44', forest='#264e2c', canopy='#1f4428', shrub='#3a6a32', water='#8a9a88', shallowWater='#a8ae9c', village='#9a8468')
    V = S['vegetation']
    V.update(canopyM=18, edge={'mownM': 3.6, 'shrubM': 6}, vergeDensity=1.0, coverBoost=1.8, windows={'everyM': 480, 'lengthM': 260, 'reachM': 360, 'downhill': True, 'downhillM': 260, 'keep': .08, 'atLengthM': 260, 'at': [6200, 9050, 11950, 12530, 14000, 17260, 19120, 21060, 22450, 24750]}); Z = V['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'maxM': 1500, 'mix': {'platano': .2, 'guamo': .24, 'yarumo': .22, 'palma': .1, 'guadua': .16, 'saman': .08}, 'wet': {'guadua': .4, 'platano': .35, 'yarumo': .25}}, {'maxM': 2100, 'mix': {'yarumo': .26, 'guamo': .24, 'sarro': .18, 'encenillo': .16, 'guadua': .1, 'platano': .06}, 'wet': {'sarro': .5, 'guadua': .2, 'yarumo': .3}},
                  {'mix': {'encenillo': .42, 'sarro': .26, 'roble': .2, 'yarumo': .12}, 'wet': {'sarro': .55, 'encenillo': .45}}]
    S['vista'].update(rock={'ribs': 1.0, 'ledges': .2, 'scree': .1, 'cuts': .5}, haze={'strength': .66, 'rangeM': 4600, 'falloffM': 900, 'blue': .3}, clouds={'count': 34, 'minM': 2600, 'maxM': 14000, 'spanM': 1500})   # ([route QC, 21 Dec] the cliffs read as even contour bands: fewer ledges, more ribs and gullies)
    S['atmosphere'] = {'fogNearM': 1600, 'fogFarM': 24000, 'airDensity': .00034, 'airFalloff': .0012}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Hot below, cloud above', 'clouds': 'Low cloud', 'rain': 'Yungas rain'}, 'mist': {'fromM': 12500, 'rampM': 11500, 'amount': .95, 'closeM': 34, 'grey': .95}}
    T = lambda a, b, wet, w: {'fromM': a, 'toM': b, 'surface': 'tierra', 'wear': wet, 'pavedM': w}
    S['road'] = {'markings': 'co', 'surface': 'tierra', 'zones': [{'fromM': 0, 'toM': 260, 'surface': 'worn', 'tone': 1.2, 'warm': .25, 'patches': .6, 'centre': 0, 'edges': False}, T(260, 5000, .05, 5), T(5000, 9000, .15, 4.6), T(9000, 14000, .3, 4.2), T(14000, 19000, .5, 4.2), T(19000, 23500, .72, 4.4), T(23500, END, .9, 4.6)]}
    S['groundMesh'].update(fineCells=48)
    S['ledge'] = [{'fromM': 2100, 'toM': END - 420, 'benchM': 5.8, 'wall': 2.1, 'wallM': 12, 'drop': 1.7, 'dropM': 20}]
    S['verge']['debris'] = [{'fromM': 3000, 'toM': END - 200, 'density': .55}]; S['verge']['markers']['climbs'] = [{'name': 'Camino de la Muerte', 'fromM': 0, 'toM': END}]
    falls = ((4196, 26, 1), (6760, 30, 0), (9530, 40, 0), (11380, 34, 1), (13160, 46, 0), (15420, 38, 1), (16660, 44, 0), (18676, 54, 1), (19012, 46, 1), (20030, 42, 0), (21820, 40, 1), (22790, 50, 0), (24210, 40, 0), (25540, 34, 1))
    S['mountainRoad'].update(chevrons=None, culverts={'fromM': 0, 'toM': END - 100, 'minDepthM': 3, 'maxCount': 60}, guardwalls=[], waterfalls=[{'name': 'Cascada', 'veil': True, 'atM': m, 'widthM': 5 + h / 12, 'heightM': h / 2.6, **({'over': True} if o else {})} for m, h, o in falls])
    S['mountainRoad'].pop('chevrons')
    S['bridges'] = [{'fromM': 22770, 'toM': 22830, 'name': 'Puente Río Carmen', 'creek': {'name': 'Río Carmen', 'widthM': 8}}]
    MIR = (6215, 9050, 11950, 14020, 17265, 21060, 22470, 26130)
    S['paving'] = [{'fromM': m - 7, 'toM': m + 7, 'reachM': 9.5, 'color': '#7a5a3c', 'mesh': False} for m in MIR]   # (bare earth round the lookouts' decks)
    S['buildingKit'] = kit([{'fromM': 0, 'preset': 'valle-vereda', 'shops': .12, 'maxFloors': 2}]); S['andenes'] = {'fromM': 0, 'toM': 10, 'widthM': 1, 'frontM': 20, 'reachM': 200, 'streetsM': 30, 'zones': [], 'forecourts': []}
    S['raceDay'] = race(FIN, END, [(10, 90, .3, 1, .6, 'Yolosa'), (FIN - 70, END, .35, 1, .85, 'Chuspipata')], [], 63, [BO, BO, WIPHALA], kom=[(FIN - 100, 'Chuspipata')], heli=False)
    S['raceDay'].update(barriers=[], paint=[], kmToGo=[20, 15, 10, 5, 3, 1])
    S['boards'] = [info(40, 'Subida de los Yungas', 'Chuspipata 27,3 km', '1 800 m de desnivel'), town(60, 'Yolosa', '1 205 m.s.n.m.'), town(560, 'Santo Domingo'), town(2700, 'Cedro Mayo'), town(6340, 'Chicalulo'), info(9060, 'Mirador', 'Desvío 1 km', side='left'), info(14010, 'Sacramento', '1 960 m.s.n.m.', side='left'), info(17250, 'San Juan', '2 240 m.s.n.m.', side='left'), info(26110, 'Mirador Balconcillo', '2 910 m.s.n.m.', side='left'), col(FIN - 90, 'Chuspipata', 2997)]
    S['boards'] += [bend(m, k) for m, k in ((3300, 'curveL'), (7750, 'curveR'), (12300, 'curveL'), (18400, 'curveR'), (21300, 'curveL'))]
    side = I.uphill('deathroad', .5); opp = {'right': 'left', 'left': 'right'}; P = S['place']
    out = lambda m: opp[side(m) or 'right']; up = lambda m: side(m) or 'right'
    P += [put('an_mirador', m, out(m), 4.4, rot=180, clearM=6, unlessBuilt=4) for m in MIR]
    P += [put('an_izquierda', m, up(m), 4.9, facing='along', rot=180, clearM=2) for m in (330, 5200, 10400, 15600, 20800, 25000)]
    P += [put('an_choza', m, up(m), 8.2, clearM=5, unlessBuilt=3) for m in (420, 640, 2850, 6320, 6410, 8840, 13990, 27130, 27190)] + [put('an_tranca', 290, 'left', 5.4, clearM=4), put('an_tranca', FIN - 180, 'right', 5.4, clearM=4)]
    P += [put('an_camion', m, up(m), 6.4, facing='along', rot=r, clearM=4, unlessBuilt=3) for m, r in ((510, 0), (6360, 180), (14060, 0), (FIN - 120, 180))] + [put('an_minibus', m, up(m), 6.2, facing='along', rot=r, clearM=3, unlessBuilt=3) for m, r in ((150, 0), (162, 0), (9100, 180), (17310, 0), (FIN - 30, 0), (FIN - 22, 0), (FIN + 20, 0))]
    P += [put('an_apacheta', m, out(m), 4.6, clearM=1.5) for m in (3900, 8300, 10900, 12900, 16200, 18100, 19900, 21600, 23500, 25200, 26500)] + [put('an_piedras', m, up(m), 5.6, facing='along', clearM=2) for m in (4700, 7300, 9900, 11500, 13500, 15050, 16850, 18900, 20500, 22100, 23900, 25700)]
    P += [put('as_frutas', m, up(m), 6.2, clearM=3, unlessBuilt=2) for m in (560, 2800)]
    for m in range(2180, END - 460, 13):   # the cut's ferns and hanging plants, thicker where it is wetter
        if R.random() < .35 + .4 * m / END and all(abs(m - f[0]) > 9 for f in falls): P.append(put(R.choice(('an_helechos', 'an_bejucos')), m, up(m), round(R.choice((5.5, 6.0, 6.8)), 1), y=.7))
    S['life'].update(smallBirds={'fromM': 300, 'toM': 18000, 'flocks': 4, 'perFlock': 6, 'hummers': 5, 'scale': 1.7}, eagles=2)
    S['finishView'] = {**FINISH_VIEW, 'side': 'left', 'liftM': 14, 'pitchDeg': -6, 'arcUpM': 8}
    S['roadStub'] = {'lengthM': 6, 'markings': 'it'}
    S['qcAccept'] = [{'check': c, 'fromM': 2000, 'toM': END, 'why': 'the ledge: a cut wall straight up from the road’s inner edge and a drop straight off its outer one are what this road is (scene "ledge"); no ground comes through the road (road-buried: none)'} for c in ('verge-wall', 'verge-step', 'mesh-coarse')]
    S['preview'] = {'positionM': 12500, 'camera': 'chase'}
    return S


# ====================================================================================== Salar de Uyuni
def uyuni():
    TURN = 11840; END = 2 * TURN; FIN = END - 40; SALT = 4800; DRY, WET = TURN - 250, TURN + 3200
    R = random.Random(64)
    S = base('uyuni', 'Salar de Uyuni', 'Colchani, Potosí, Bolivia',
             'Out from the salt-makers’ village of Colchani onto the largest salt flat on Earth, dead flat at 3,657 m, round the salt monument and back. White hexagons to the horizon on the way out; on the way home the light goes gold and a skin of water turns the whole plain into a mirror.', 6404,
             ['models/andes/uyuni.json', 'models/andes/salar.json', 'models/ascenso/kit.json'])
    S['packs'] = ['cordillera', 'andes']
    S['roadAlign'] = {'turns': {'minRadiusM': 10, 'maxShiftM': 4, 'marginM': 25}}
    S['osm'].update(corridorM=900); S['places'].update(buildingsM=420)
    S['terrainBuild'].update(padM=9000, lakes=False, osmWater=False, inland=True, flatten={'fromM': 3661, 'toM': 3668, 'level': 3656.6})
    S['sound'] = {'note': 'wind over the flat, tyres crackling on salt; towards the end, water', 'base': {'woods': 0, 'open': .45}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'tune': {'elev': 44, 'az': 20, 'top': '#2f74cf', 'horizon': '#d3e2ee', 'sun': '#fff6e6', 'hemiSky': '#fbf8f2', 'hemiGround': '#e6e0d4', 'sunI': 1.42, 'hemiI': .92}}
    S['rideLight'] = [{'fromM': TURN - 1500, 'toM': TURN + 2600, 'to': {'elev': 15, 'az': 285, 'top': '#5f7fc0', 'horizon': '#f2c795', 'sun': '#ffd09a', 'sunI': 1.15, 'hemiSky': '#f0dcd0', 'hemiGround': '#b5a08e', 'hemiI': .95}},
                      {'fromM': TURN + 2600, 'toM': END - 1800, 'to': {'elev': 7, 'az': 272, 'top': '#5d6aa8', 'horizon': '#f6b488', 'sun': '#ffc392', 'sunI': 1.45, 'hemiSky': '#f4dccc', 'hemiGround': '#d8b89c', 'hemiI': 1.6, 'exposure': 1.12}}]
    S['effects'] = {'saltFlat': {'levelM': 3657.16, 'trackFromM': SALT - 300, 'wet': [DRY, WET], 'reachM': 40000, 'color': '#e6dccb'}, 'grade': {'saturation': 1.06, 'contrast': .06, 'warm': .12, 'lift': .01, 'sun': 1.06, 'sky': 1.0}}
    S['palette'].update(grass='#fcc490', meadow='#ffce9e', rock='#b08e70', cliff='#a88468', cutRock='#b08e70', scree='#c9ae8c', sand='#d6c4a2', forest='#f8c08c', canopy='#e0b684', shrub='#a89a62', hay='#f6d2a0', farmland='#eec294', village='#eec69a', villageAmount=.7, water='#b9c4c4', shallowWater='#d0d2ca', turfNeutral=.9, farTint='#b0b4c4', farTintAmount=.3, snow='#f4f6f8')
    S['snowLineM'] = 5250; S['treelineM'] = 3000
    V = S['vegetation']
    # (the Altiplano's own plants, off the cordillera pack: ichu in straw-coloured tussocks; no shrubs, no flowers, no reeds)
    TUFT = ['secano', 'secano']
    V.update(canopyM=6, forestDensity=.0, bareBelowM=3658.2, cover=['secano'], coverBoost=.9, coverScale=[.9, 1.6], vergeDensity=1.1, edge={'mownM': 5, 'shrubM': 8}); Z = V['zones']; Z['dryBelowM'] = 6000; Z['pack'] = 'cordillera'
    Z['bands'] = [{'mix': {'trupillo': 1}}]; Z['town'] = {'trupillo': 1}; Z['broadleaf'] = {'trupillo': 1}; Z['conifer'] = {'trupillo': 1}; Z['under'] = ['secano'] * 4; Z['grasses'] = {k: [['secano', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
    Z['flowers'] = {k: ['secano'] for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    Z['swap'] = {k: TUFT[n % 2] for n, k in enumerate(Z['swap'])}; Z['roles'].update(openPlant=TUFT, talus=TUFT, moistShrub=TUFT, chute=TUFT, krummholz=TUFT, creekShrub='secano', fireweed='secano', dryShrub='secano', dryPlant='secano', stone='secano')
    # (bare trodden earth between the houses, grass again in the bend, a stretch white with salt where the ponds come up to the road, and on the salt nothing grows)
    S['paving'] = [{'fromM': 0, 'toM': 318, 'reachM': 18, 'color': '#f8c49c', 'mesh': False}, {'fromM': 430, 'toM': 700, 'reachM': 18, 'color': '#f8c49c', 'mesh': False}, *[{'fromM': a, 'toM': b, 'reachM': w, 'color': '#ffdcbc', 'mesh': False} for a, b, w in ((890, 960, 15), (1250, 1320, 20), (1690, 1750, 14), (2420, 2600, 26), (3480, 3560, 18))], {'fromM': 4320, 'toM': TURN, 'reachM': 45, 'color': '#e6dccb', 'mesh': False}]
    S['frontRow'] = {'skip': [[0, 720], [3700, 4100]]}
    S['suite'].update(treesNote='ichu grass; no trees', clouds=.35, vergeCards={'density': 0, 'outM': 9, 'tint': ['#e2a468', '#d89a5c', '#ecb47c'], 'flowers': 0})
    S['vista'] = {'rock': {'ribs': .5, 'ledges': .2, 'scree': .6, 'cuts': .2}, 'snow': {'gullies': .5, 'ledges': .3}, 'meadow': {'mottle': .6}, 'forest': {'crowns': 0, 'boost': 1}, 'haze': {'strength': .5, 'rangeM': 16000, 'falloffM': 2500, 'blue': .4}, 'ridgeInk': {'strength': .2, 'thresh': .22, 'startM': 900}, 'clouds': {'count': 18, 'minM': 7000, 'maxM': 18000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 4000, 'fogFarM': 42000, 'airDensity': .00005, 'airFalloff': .0012}   # (thin air at 3,660 m: what stands far off stays sharp)
    S['weather'] = {'presets': ['clear', 'clouds'], 'labels': {'clear': 'Dry out, mirror back', 'clouds': 'High cloud'}}
    S['farLand'].update(nearM=8500, holeM=8000, visibilityM=420000)
    S['road'] = {'markings': 'co', 'surface': 'sterrato', 'soil': '#c9ab84', 'zones': [{'fromM': 0, 'toM': SALT, 'surface': 'sterrato', 'pavedM': 8}, {'fromM': SALT, 'toM': END - SALT, 'surface': 'sterrato', 'tone': .95, 'warm': 0}, {'fromM': END - SALT, 'toM': END, 'surface': 'sterrato', 'pavedM': 8}]}
    S['poles'] = {'side': 'left', 'spacingM': 50, 'lateralM': 8, 'toM': 4200}; S['cables']['power'] = False
    S['mountainRoad'].update(culverts={'fromM': 0, 'toM': 10, 'minDepthM': 9, 'maxCount': 0}); S['coastRocks'] = False
    S['buildingKit'] = kit([{'preset': 'altiplano', 'maxFloors': 1, 'maxBlockFloors': 2, 'walls': {'rough': .56, 'brick': .14, 'render': .3}, 'schemes': [   # (Colchani: one storey, bare adobe, salt-white and a few painted fronts)
        {'wall': '#b5967a', 'trim': '#3f6a86', 'frame': '#8a7a66', 'accent': '#d8c3a0'}, {'wall': '#a58468', 'trim': '#5c422b', 'frame': '#8a7a66', 'accent': '#c9a47a'}, {'wall': '#e8e2d4', 'trim': '#2f6f9a', 'frame': '#8a7a66', 'accent': '#b5967a'}, {'wall': '#c8ab8c', 'trim': '#2f7a5a', 'frame': '#8a7a66', 'accent': '#e6dcc6'},
        {'wall': '#a9705c', 'trim': '#e9e2d0', 'frame': '#c9c2b2', 'accent': '#d8c3a0'}, {'wall': '#9fbcb8', 'trim': '#f1ead8', 'frame': '#8a7a66', 'accent': '#e6dcc6'}, {'wall': '#dcc08a', 'trim': '#7a3a2a', 'frame': '#8a7a66', 'accent': '#efe6d2'}]}]); S['andenes'] = {'fromM': 0, 'toM': 10, 'widthM': 1, 'frontM': 20, 'reachM': 200, 'streetsM': 30, 'zones': [], 'forecourts': []}
    S['raceDay'] = race(44, 44, [(8, 128, .45, 1, .85, 'Colchani')], [], 64, [BO, BO, WIPHALA], heli=False)   # (out and back: the line is where the ride began)
    S['raceDay'].update(barriers=[], paint=[], kmToGo=[], flammeRouge=False, startM=None); S['raceDay']['labels']['finish'] = 'SALIDA · META'
    S['boards'] = [info(50, 'Vuelta al Salar', 'Colchani – Monumento – Colchani', '23,7 km'), town(120, 'Colchani', '3 665 m.s.n.m.'), info(SALT - 500, 'Salar de Uyuni', '3 656 m.s.n.m.')]
    P = S['place']; ON = {'y': .58}   # (what stands on the salt: the ground under it lies half a metre below the crust)
    # Colchani: single-storey adobe and salt block, mills with their heaps, the craft market, the llama of salt before its museum (OSM: market km .08, workshops .13 and .34, llama .37, museum .40)
    P += [put('an_iglesia', 30, 'right', 26, clearM=22), put('an_casasal', 84, 'right', 11.5, clearM=10), put('an_tienda', 112, 'right', 11, clearM=10), put('an_mercado', 152, 'right', 10.5, clearM=13), put('an_patio', 190, 'right', 9, clearM=12), put('an_casamural', 216, 'right', 11, clearM=10), put('an_taller', 252, 'right', 13, clearM=13), put('an_bloques', 284, 'right', 9.5, clearM=3), put('an_casamural', 316, 'right', 13, clearM=15),
          put('an_casamural', 66, 'left', 11, clearM=10), put('an_patio', 88, 'left', 8.5, clearM=12), put('an_tienda', 111, 'left', 11, clearM=10), put('an_casasal', 136, 'left', 11, clearM=9), put('an_patio', 160, 'left', 8.5, clearM=12), put('an_casamural', 183, 'left', 11, clearM=10), put('an_tapial', 200, 'left', 8, clearM=6), put('an_tienda', 222, 'left', 11, clearM=10), put('an_casasal', 246, 'left', 11, clearM=9), put('an_patio', 270, 'left', 8.5, clearM=12), put('an_casamural', 297, 'left', 12, clearM=10),
          put('an_llamota', 368, 'left', 13, rot=-25, clearM=7), put('an_hotelsal', 402, 'left', 27, clearM=17), put('an_casamural', 373, 'right', 12, clearM=9), put('an_tapial', 390, 'right', 8.5, clearM=5), put('an_patio', 337, 'left', 9, clearM=12), put('an_montones', 352, 'left', 25, facing='along', scale=.9, clearM=8), put('an_llamas', 386, 'right', 22), put('an_tienda', 408, 'right', 12.5, clearM=10), put('an_bloques', 360, 'right', 9, clearM=3), put('an_camioneta', 338, 'right', 8.6, facing='along', clearM=3), put('an_camioneta', 424, 'left', 10, facing='along', rot=180, clearM=3), put('an_vagon', 20, 'left', 64, facing='along', rot=80, clearM=10, unlessBuilt=8)]
    P += [put('an_patio', 450, 'right', 9, clearM=12), put('an_tapial', 468, 'right', 8.5, clearM=6), put('an_casasal', 484.5, 'right', 11.5, clearM=9), put('an_casamural', 505, 'right', 11, clearM=10), put('an_casamural', 466, 'left', 11, clearM=14), put('an_patio', 490, 'left', 8.5, clearM=12), put('an_taller', 556, 'left', 12, clearM=13), put('an_tapial', 580, 'left', 8.5, clearM=6), put('an_bloques', 530, 'left', 9.5, clearM=3), put('an_patio', 604, 'left', 8.5, clearM=12), put('an_acopio', 648, 'right', 24, clearM=20), put('an_camionsal', 628, 'right', 9, facing='along', clearM=5)]
    # the causeway over the pampa: something of its own every half kilometre or so
    P += [put('an_calvario', 1040, 'left', 12.5, clearM=6), put('an_corral', 1420, 'right', 34, clearM=14), put('an_chatarra', 1930, 'left', 9.8, facing='along', rot=8), put('an_llamas', 1985, 'right', 9.5)] + [put('an_llamas', m, sd, 9.2, rot=k, unlessBuilt=4) for m, sd, k in ((1180, 'right', 30), (1196, 'right', 160), (1345, 'left', 60), (1610, 'left', 200), (1625, 'left', 20), (1760, 'right', 90), (2120, 'left', 140), (2300, 'right', 40), (2316, 'right', 210), (2680, 'left', 80), (3180, 'right', 120), (3300, 'left', 60))]
    P += [put('an_flamencos', 2440, 'right', 32, **ON), put('an_flamencos', 2470, 'left', 34, **ON), put('an_flamencos', 2520, 'right', 38, **ON),
          put('an_acopio', 2960, 'right', 29, **ON), put('an_camionsal', 2925, 'right', 8.6, facing='along'), put('an_corral', 3420, 'left', 35, rot=20)]
    # the salt hotels where they stand (OSM km 3.82-3.97)
    P += [put('an_palacio', 3850, 'left', 38, clearM=40, **ON), put('an_palacio', 3974, 'right', 44, scale=.8, clearM=30), put('an_jeeps', 4560, 'right', 12, facing='along', rot=5)]
    # out on the salt: the word at the shore (OSM has an artwork at km 5.03), the raking, the cutting, the springs
    P += [put('an_letras', 5025, 'left', 16, rot=-58, scale=1.25, **ON)] + [put('an_montones', m, sd, 21, facing='along', rot=4 if sd == 'left' else -4, scale=1.8, **ON) for m, sd in ((5082, 'left'), (5096, 'right'), (5108, 'left'), (5122, 'right'), (5134, 'left'), (5148, 'right'), (5160, 'left'), (5300, 'left'), (5326, 'left'), (5340, 'right'), (5352, 'left'), (5366, 'right'), (5392, 'right'), (5470, 'right'), (5496, 'right'), (5510, 'left'), (5536, 'left'))]
    P += [put('an_salineros', 5268, 'right', 9.5, scale=1.25, **ON), put('an_camionsal', 5212, 'right', 8, facing='along', rot=6, **ON), put('an_salineros', 5432, 'left', 9.5, rot=-10, scale=1.25, **ON), put('an_cantera', 5640, 'right', 8.5, scale=1.35, **ON), put('an_camionsal', 5676, 'right', 9, facing='along', rot=184, **ON), put('an_montones', 5700, 'left', 21, facing='along', scale=1.7, **ON),
          put('an_ojos', 6190, 'left', 14, y=.86), put('an_flamencos', 6200, 'left', 12, y=.8), put('an_flamencos', 6260, 'right', 14, **ON), put('an_fotos', 6768, 'right', 11, **ON), put('an_jeeps', 7400, 'left', 8.5, facing='along', rot=-4, **ON), put('an_picnic', 7985, 'right', 9, **ON)]
    # the island, the goal of the way out: Incahuasi lies 60 km further on; here it is passed at its foot, its cacti running ahead of it
    P += [put('an_cardones', 8330, 'left', 13, rot=130, **ON), put('an_cardones', 8480, 'right', 13, scale=1.2, **ON), put('an_cardones', 8650, 'left', 16, rot=60, scale=1.3, **ON), put('an_isla', 8900, 'right', 63, scale=1.5, **ON), put('an_jeeps', 8806, 'right', 9, facing='along', rot=176, **ON), put('an_picnic', 8905, 'left', 10, **ON), put('an_cardones', 9030, 'left', 15, rot=200, scale=1.2, **ON),
          put('an_campamento', 9640, 'right', 8.5, scale=1.1, **ON), put('an_cardones', 10060, 'right', 14, rot=90, scale=.9, **ON), put('an_flamencos', 10120, 'left', 12, **ON), put('an_isla', 10520, 'left', 62, rot=0, scale=1.05, **ON), put('an_cardones', 10390, 'left', 13, rot=30, **ON), put('an_jeeps', 10960, 'right', 8.5, facing='along', rot=3, **ON), put('an_montones', 11330, 'right', 21, facing='along', scale=1.7, **ON), put('an_montones', 11356, 'right', 21, facing='along', scale=1.7, **ON), put('an_salineros', 11390, 'left', 9.5, scale=1.2, **ON)]
    # the turn: the monument, the flags, the old salt hotel; and the volcano over the north shore, 8 km off in place of 80
    P += [put('an_monumento', TURN - 20, 'right', 15, rot=35, scale=1.6, clearM=8, **ON), put('an_banderas', TURN - 50, 'left', 15, scale=1.25, clearM=9, **ON), pinned('an_hotelsal', -20.33062, -67.04705, 80, yAbs=3657.15, clearM=16), put('an_picnic', TURN - 82, 'left', 9.5, **ON), put('an_fotos', TURN - 150, 'left', 11, **ON), put('an_jeeps', TURN - 84, 'right', 9, facing='along', rot=14, **ON),
          pinned('an_tunupa', -20.3171, -67.1216, 0, yAbs=3650, scale=10)]
    for q in P:   # (the line itself is pressed a little deeper into the ground: close to it the crust lies higher over it)
        if q.get('y') == .58 and q['lateralM'] < 14 and q['atM'] > 4800: q['y'] = .74
    S['life'].update(ravens=0, eagles=1, cows=[], birds={'low': 'gallinazo', 'high': 'gallinazo'})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 262, 'side': 'left', 'pushM': -8, 'liftM': 24, 'pitchDeg': -4, 'arcUpM': 8}   # (back over the roofs: the last light on the salt)
    S['roadStub'] = {'lengthM': 3, 'markings': 'it'}
    S['qcAccept'] = [{'check': 'heading-jitter', 'fromM': 0, 'toM': 60, 'why': 'the village street’s corner at the start, as mapped (ridden at walking pace)'}]
    S['preview'] = {'positionM': 15600, 'camera': 'chase'}
    return S


SCENES = {'vallesagrado': vallesagrado, 'machupicchu': machupicchu, 'deathroad': deathroad, 'uyuni': uyuni}


def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
