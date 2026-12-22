#!/usr/bin/env python3
"""[new regions, 22 Dec 2026] The scenes of the next regions (Project doc claude/new-regions-plan-2026-12-22.md), one function a route, built for the new engine
and still good in Classic. House sets, landmarks, trees and land were made first: tools/sources/new-regions/README.md.

  patios   Alto de Patios   Bogotá, Colombia   from letras (the Cordillera's plants, light and road)
  teide, masca, timanfaya   Tenerife and Lanzarote, Canary Islands   from haleakala, with the islands' own plants (packs/canaria.js)

  python3 tools/build_park_routes.py <id>; BIKEFREE_RECORD=1 python3 tools/nextregions_scenes.py <id>; python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; python3 tools/new_region.py build <id>
Names of races are invented. Far land snow: patios 9000,9000; teide 9000,9000; masca 9000,9000; timanfaya 9000,9000"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones

CO = region('co', ['¡VAMOS!', 'DALE DALE', 'ESCARABAJOS', 'ROLO ♥', 'YA CASI', 'BOGOTÁ'], ['#f6c800', '#ffd21a', '#1d3f9a', '#ce1126', '#f4f2ec'], [['h', '#fcd116', '#fcd116', '#003893', '#ce1126'], ['h', '#fcd116', '#ce1126']],
            {'finish': 'META', 'flamme': 'ÚLTIMO KM', 'km': 'A {n} KM', 'start': 'SALIDA'}, ('co_renault', 'co_renaultb', 'co_camioneta'), 'cordillera')


# ====================================================================================== Alto de Patios
def patios():
    C85, C91, CR2, BAR, C103, MOR, LUI, CAF, TOLL = 860, 1590, 2140, 4430, 4930, 6310, 6900, 7110, 7490
    S, END, FIN, R = from_template('patios', 'letras', 'Alto de Patios', 'Bogotá, Colombia',
        'Bogotá’s own climb, ridden by hundreds before work and by thousands on a Sunday. Off Carrera Séptima among the brick towers of Rosales and Chicó, then up the eastern hills in eucalyptus and pine, '
        'the whole city spreading out below in the morning haze. Past the houses of San Luis to the cafés and juice stalls at the top, where everyone stops, just before the toll at 3,012 metres.', 32001,
        [sight('Bogotá below, from the look-out', 4.6720, -74.0560, heightM=70, wideM=900), sight('The toll at Patios', 4.66342, -74.01058, heightM=8, wideM=30)], stone='#a86a50', preview=5200)
    S['kits'] = ['models/nextregions/patios.json', 'models/colombia/letras.json', 'models/ascenso/kit.json']
    S['sound'] = {'note': 'buses changing down on the Séptima, freewheels and voices, mirlas in the eucalyptus, a blender and vallenato at the juice stalls', 'base': {'woods': .3, 'open': .3}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunday, early', 'clouds': 'Grey over the hills', 'rain': 'Bogotá rain'}}
    S['snowLineM'] = 9000; S['treelineM'] = 3600; S['atmosphere'].update(fogNearM=2600, fogFarM=42000, haze=.34); S['vista']['haze'] = {'strength': .3, 'rangeM': 15000, 'falloffM': 900, 'blue': .3}
    S['places'].update(buildingsM=1150, trimM=5.6); S['homes'] = {'set': 'bogota', 'map': True, 'seed': 41}; S['frontRow'] = {'sets': []}; S['poles'] = {'side': 'left', 'spacingM': 44, 'lateralM': 6.6}; S.pop('mapLakes', None)
    S['buildingKit']['styles'] = [{'fromM': 0, 'toM': 2600, 'preset': 'bogota-chico'}, {'fromM': 2600, 'toM': 5600, 'preset': 'bogota-cerros'}, {'fromM': 5600, 'preset': 'valle-vereda', 'shops': .5}]
    Z = S['vegetation']['zones']; Z.pop('high', None)
    Z['bands'] = [{'maxM': 2700, 'mix': {'eucalipto': .42, 'guamo': .22, 'encenillo': .2, 'gualanday': .16}}, {'maxM': 2900, 'mix': {'eucalipto': .46, 'pino': .26, 'encenillo': .28}, 'wet': {'encenillo': .6, 'yarumo': .15, 'eucalipto': .25}},
                  {'mix': {'encenillo': .42, 'pino': .26, 'eucalipto': .22, 'roble': .1}, 'wet': {'encenillo': .8, 'sarro': .2}}]
    Z['town'] = {'gualanday': .3, 'guayacan': .2, 'guamo': .3, 'eucalipto': .2}; Z['broadleaf'] = {'encenillo': .5, 'eucalipto': .5}; Z['conifer'] = {'eucalipto': .6, 'pino': .4}; Z['alpine'] = {'encenillo': 1}
    S['suite']['treesNote'] = 'eucalyptus and pine planted on the eastern hills, encenillo coming back under them; jacarandas on the avenue'
    S['treeRows'] = [row(30, 720, 7.6, 'both', ('gualanday0', 'guamo1'), 24), row(880, 1560, 7.4, 'both', ('guamo0', 'gualanday0'), 22)]
    S['rocks'] = {**S['rocks'], 'kind': 'bedded', 'amount': .35}; S['scrub'] = {**S['scrub'], 'kinds': {'bush': 3, 'bracken': 3, 'tussock': 1}}
    S['road']['markings'] = 'co'; S['life']['name'] = 'Bogotá'; S['life'].pop('cows', None)
    zones(S, (0, 760, {'surface': 'fresh', 'tone': 1.05, 'pavedM': 10, 'edges': True}), (760, CR2, {'surface': 'patched', 'tone': 1.1, 'pavedM': 7.4}), (CR2, LUI, {'surface': 'worn', 'tone': 1.16, 'pavedM': 7, 'edges': True, 'centre': 1, 'patches': .35}), (LUI, END, {'surface': 'worn', 'tone': 1.12, 'pavedM': 8, 'edges': True}))
    climbs(S, ('Alto de Patios', C85, FIN))
    S['mountainRoad'].update(guardwalls=[{'fromM': CR2 + 100, 'toM': LUI - 60, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12}], waterfalls=[]); S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .45, 'color': '#a0705a', 'courses': True}
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.4, 'frontM': 26, 'reachM': 900, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 2060], [LUI - 20, END - 60]], 'forecourts': []}
    S['raceDay'] = CO.race(FIN, END, [crowd(0, 200, .6, 2, .85, 'La Séptima'), crowd(C85 - 60, C85 + 60, .4, 2, .85, 'Calle 85'), crowd(3270, 3390, .4, 2, .88, 'El mirador'), crowd(LUI - 60, LUI + 120, .5, 2, .9, 'San Luis'), crowd(FIN - 320, FIN - 110, .9, 2, .95, 'Los cafés'), crowd(FIN - 110, END, 1.4, 3, .98, 'La meta')],
                           ['PATIOS ♥', 'SAN LUIS', 'AGUAPANELA!', 'DOMINGO'], 32001, kom=[(FIN - 20, 'Alto de Patios')])
    S['boards'] = boards(CO, ('info', 60, 'Clásica de los Cerros', (f'Alto de Patios {FIN / 1000:.1f} km',)), ('info', C85 - 60, 'La Calera', ('Alto de Patios 6,6 km',)), ('info', 3180, 'Mirador', ('Bogotá',)), ('town', LUI - 120, 'San Luis', ()), ('info', TOLL - 330, 'Peaje Patios', ('300 m',)), ('col', FIN - 30, 'Alto de Patios', 3012))
    P = S['place']
    P += [put('pk_peaje', END, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=12)]      # (the road ends under its roof: where every rider turns round)
    # the brick towers, near and far (the map's own houses stand between)
    P += [put(f'pk_torre{1 + k % 4}', m, sd, l, clearM=16, unlessBuilt=9, rot=R.choice((0, 8, -12))) for k, (m, sd, l) in enumerate(((120, 'right', 44), (260, 'left', 52), (430, 'right', 48), (600, 'left', 46), (900, 'right', 40), (1080, 'left', 60), (1300, 'right', 38), (1720, 'left', 52), (1980, 'right', 44), (2380, 'left', 70), (2820, 'left', 80)))]
    # the look-outs over the city
    for m, sd in ((2700, 'left'), (3310, 'left')): P += [put('pk_baranda', m + d, sd, 6.4, clearM=1) for d in (-6, 0, 6)] + [put('co_fruta', m + 16, sd, 7.5, clearM=3)]
    # the city below, as far as the plain goes: squares of 800 m by lat and lon, clear of the mapped streets and of the hills
    L = line('patios'); kx = 110950; gap = lambda a, b: min(math.hypot((p[0] - a) * 111320, (p[1] - b) * kx) for p in L[::20])
    for i in range(-8, 9):
        for j in range(0, 10):
            a, b = 4.668 + i * 800 / 111320, -74.0600 - j * 800 / kx
            if i > 1: b += .0215 if i > 3 else .0145      # (north of the climb the hills stand further east)
            if gap(a, b) > 960 and b < -74.034 - (4.712 - a) * .55: P.append({'asset': f'pk_ciudad{1 if (i * 3 + j) % 4 else 2}' if j < 5 else 'pk_ciudad3', 'lat': round(a, 5), 'lon': round(b, 5), 'rot': 90 * ((i + 2 * j) % 4), 'pinned': True, 'overRoad': True, 'clearM': 0, 'scale': 1})
    # San Luis and the top: where the ride really ends
    P += things('pk_arepas', [(LUI + 60, 'right', 7), (CAF + 60, 'left', 7.5), (FIN - 180, 'right', 7.5)], 3) + things('pk_jugos', [(CAF + 10, 'right', 7.5), (FIN - 230, 'left', 7.5), (FIN - 90, 'right', 8)], 3) + things('pk_bicis', [(CAF + 28, 'right', 7), (FIN - 205, 'left', 7), (FIN - 150, 'right', 7), (FIN - 60, 'left', 7.5)], 2)
    P += things('as_kiosko', [(FIN - 250, 'right', 9)], 4) + things('co_paradorb', [(CAF - 60, 'left', 13), (FIN - 130, 'left', 14)], 8) + things('as_mesas', [(CAF + 40, 'right', 10), (FIN - 170, 'left', 9)], 3) + things('as_iglesia', [(LUI + 20, 'left', 22)], 10)
    P += [put('co_mojon', m, 'right', 5.2, unlessBuilt=.5) for m in every(1000, 7001, 1000)]
    P += CO.parked(R, [(1180, 'right'), (1420, 'left'), (2600, 'right'), (3320, 'left'), (LUI + 90, 'left'), (CAF - 30, 'right'), (FIN - 290, 'left')]) + things('as_moto', [(LUI + 30, 'right', 6), (CAF + 80, 'right', 6.5), (4200, 'right', 6)], 1)
    CO.fill(S, [(CR2 + 100, LUI - 100, [('co_muropiedra', 8, 3), ('as_gruta', 8, 3), ('co_obleas', 7.5, 3), ('as_banca', 6.5, 2), ('co_letrero', 9, 4), ('as_galpon', 18, 8)])], 230)
    S['viewLanes'] = open_view((3240, 3420, 60), (2640, 2780, 60))
    S['paving'] = [pave(0, 760, 13, '#a8887a'), pave(760, 2060, 10, '#a8887a'), pave(LUI, END, 12, '#a0948a')]
    old_town(S, [(LUI + 40, CAF - 90)], region='barrio', seed=77, sun=(23, 104), baked='morning', colours={'top': '#4a86c8', 'horizon': '#dfe0d6', 'sun': '#ffe2b8', 'hemiSky': '#eaeae8', 'hemiGround': '#8f9470'}, hemiI=1.65, sunI=2.8, exposure=1.1, saturation=.96, air=.42, strings=False, lines=True, bounce=.26)
    S['finishView'].update(bearingDeg=255, liftM=14)
    return S


# ====================================================================================== the Canary Islands
CAN = region('es', ['¡VAMOS!', '¡ÁNIMO!', 'CANARIAS ♥', 'AUPA', 'VENGA VENGA', '¡DALE!'], ['#f2efe6', '#1f6fb8', '#f6c800', '#d8352a'], [['v', '#f2f2ee', '#1f7ac0', '#fcd116'], ['h', '#aa151b', '#f1bf00', '#f1bf00', '#aa151b']],
             {'finish': 'META', 'flamme': 'ÚLTIMO KM', 'km': 'A {n} KM', 'start': 'SALIDA'}, ('it_utilitaria', 'it_utilitaria', 'it_vespa'), 'canaria')
SOL = {'top': '#2468bc', 'horizon': '#d3e3f0', 'sun': '#fff2dc', 'hemiSky': '#eceff4', 'hemiGround': '#a39c8c', 'hemiI': 1.3, 'sunI': 1.3, 'exposure': 1.1}


def island(rid, title, where, desc, seed, sights, bands, sun, homes=41, tune=None, **o):
    """What the three island roads share: lava, dry scrub, white houses, a clear Atlantic light."""
    S, END, FIN, R = from_template(rid, 'haleakala', title, f'{where}, Canary Islands', desc, seed, sights, stone='#8f8478', **o)
    S['kits'] = ['models/nextregions/canarias.json', 'models/italia/kit.json']; S['packs'] = ['canaria', 'pacific', 'italia', 'alps', 'france']; S['homes'] = {'set': 'canaries', 'map': True, 'seed': homes}; S['frontRow'] = {'sets': []}
    S['buildingKit'] = kit([{'preset': 'kyklades'}]); S['snowLineM'] = 9000; S['treelineM'] = 2100; S['timeOfDay'] = 'morning'; S['terrainBuild'].pop('inland', None)
    S['lighting'] = {'baked': 'morning', 'sun': {'elev': sun[0], 'az': sun[1]}, 'windowM': 6000, 'tune': {**SOL, **(tune or {})}}; S['atmosphere'].update(fogNearM=9000, fogFarM=110000, airDensity=.00004, haze=.12)
    V = S['vegetation']; V.pop('coverBands', None); V.update(cover=['aulaga', 'tabaiba', 'cerrillo', 'codeso', 'aulaga', 'margaritaC'], forestDensity=.6, coverBoost=1.3, vergeDensity=.6)
    Z = V['zones']; Z.update(pack='canaria', bands=bands, town={'palmizio': .6, 'drago': .4}, broadleaf={'pinocanario': 1}, conifer={'pinocanario': 1}, alpine={'pinocanario': 1}, under=['aulaga', 'tabaiba', 'codeso', 'cerrillo'], grasses={k: [['aulaga', .6], ['cerrillo', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')})
    Z['crowns'] = {'pinocanario': [4.6, 7], 'drago': [3.6, 3], 'cardonero': [1.5, .4], 'palmizio': [3.2, 7]}
    Z['roles'].update(snag=['pinocanario0', 'pinocanario1'], regrowth=['pinocanario0', 'pinocanario1'], fireweed='tajinaste', stone='malpais0', creekShrub='retama', dryShrub='tabaiba', moistShrub=['codeso', 'retama'], krummholz=['retama', 'codeso'], chute=['retama', 'tabaiba'], talus=['malpais0', 'malpais1'], openPlant=['tabaiba', 'retama'], dryPlant='aulaga', log=['malpais0', 'malpais0'], stump='malpais0', moss='codeso', branch='aulaga', giants='pinocanario', broadCrowns='drago')
    Z['swap'] = {'alpineflowers': 'tajinaste', 'sage': 'aulaga', 'shrub0': 'tabaiba', 'shrub1': 'retama', 'rock0': 'malpais0', 'rock1': 'malpais1', 'outcrop0': 'malpais0', 'outcrop1': 'malpais1', 'fern': 'codeso', 'grass': 'cerrillo', 'beargrass': 'aulaga', 'paintbrush': 'tajinaste', 'glacierlily': 'margaritaC', 'huckleberry': 'codeso', 'lupine': 'tajinaste'}
    S['suite'] = {'kit': 'common', 'note': 'the common suite; the engine grows the islands’ own trees', 'trees': {'palmizio0': 'palm'}, 'treesNote': 'Canary pine, dragon tree, cardón, palm', 'clouds': .2, 'vergeCards': {'density': .2, 'outM': 11, 'tint': ['#9a9058', '#a89c62', '#86804c', '#b0a068'], 'flowers': .02}}
    S['palette'] = {**S['palette'], 'grass': '#7d7350', 'meadow': '#8a7f58', 'rock': '#5a4c46', 'cliff': '#554842', 'cutRock': '#6a5448', 'scree': '#4a3f3a', 'sand': '#4b4240', 'shrub': '#7a7a4c', 'forest': '#465f34', 'canopy': '#3f562e', 'water': '#1c6a92', 'shallowWater': '#3f9ab0'}
    S['rocks'] = {'kind': 'volcanic', 'amount': .9, 'sizeM': 9, 'veg': .15, 'crags': .7}; S['road']['markings'] = 'es'
    return S, END, FIN, R


def teide():
    BOC, UCA, ROQ = 14890, 17460, 21540
    S, END, FIN, R = island('teide', 'Teide', 'Tenerife', 'Up Spain’s highest mountain, out of the white village of Vilaflor. Fifteen kilometres of Canary pine standing in black cinders, then the trees stop and the road drops into another planet: '
        'the floor of a crater ten miles across, rivers of brown and black lava, the leaning Roque Cinchado, and the cone of Teide filling the sky all the way to the cable car at 2,300 metres.', 32011,
        [sight('Teide', 28.2724, -16.6425, 3715, 3500), sight('Roque Cinchado', 28.2243, -16.6310, heightM=27, wideM=20, minDeg=2)], [{'maxM': 2080, 'mix': {'pinocanario': 1}}, {'mix': {'pinocanario': 1}}], (38, 122), preview=BOC + 2600)
    S['vegetation']['bareAboveM'] = 2090; S['vegetation']['bareKeep'] = .03; S['treelineM'] = 2100
    S['sound'] = {'note': 'wind in the long needles, a blue chaffinch, then nothing at all but the tyres and the wind on the lava', 'base': {'woods': .35, 'open': .3}}
    climbs(S, ('Vilaflor – El Retamar', 0, 12000), ('To the cable car', 19000, END - 40)); zones(S, (0, 900, {'surface': 'worn', 'tone': 1.1, 'edges': True}), (BOC, END, {'surface': 'fresh', 'tone': 1.0, 'edges': True, 'centre': 1}))
    S['mountainRoad'].update(guardwalls=[{'fromM': 900, 'toM': BOC - 200, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#5a4c46', '#4a3f3a', '#6a5a50']}])
    S['raceDay'] = CAN.race(FIN, END, [crowd(0, 200, .6, 2, .85, 'Vilaflor'), crowd(BOC - 60, BOC + 80, .3, 2, .85, 'Boca Tauce'), crowd(ROQ - 120, ROQ + 160, .6, 2, .9, 'Roques de García'), crowd(FIN - 250, END, 1.2, 3, .96, 'El teleférico')], ['TEIDE', 'VILAFLOR', '3715'], 32011, kom=[(12000, 'El Retamar'), (END - 60, 'Teide')])
    S['boards'] = boards(CAN, ('info', 60, 'Vuelta al Volcán', (f'Teleférico {END / 1000:.1f} km',)), ('town', 90, 'Vilaflor', ()), ('info', 9000, 'Parque Nacional', ('del Teide',)), ('info', BOC - 200, 'Boca Tauce', ('2 050 m',)), ('info', ROQ - 300, 'Roques de García', ('Parador',)), ('col', FIN - 30, 'Teleférico del Teide', 2300))
    P = S['place']
    P += [put('gk_cinchado', ROQ + 90, 'left', 62, clearM=16), put('gk_catedralroca', ROQ - 60, 'left', 105, clearM=26), put('gk_roques', ROQ + 230, 'left', 88, facing='along', clearM=22), put('gk_dedo', ROQ - 190, 'left', 58, clearM=9), put('gk_teleferico', FIN - 20, 'right', 34, clearM=22), put('gk_pilona', FIN - 60, 'left', 120, clearM=8), put('gk_mirador', ROQ + 10, 'right', 15, clearM=8), put('gk_mirador', 8200, 'left', 14, clearM=8)]
    P += [put('gk_dedo', m, sd, l, clearM=9, rot=r) for m, sd, l, r in ((16400, 'right', 48, 40), (18600, 'left', 70, 200), (19300, 'right', 60, 110), (23200, 'left', 52, 300))] + CAN.parked(R, [(ROQ - 30, 'right'), (ROQ + 40, 'right'), (FIN - 150, 'right'), (FIN - 190, 'right'), (8240, 'left')])
    S['viewLanes'] = open_view((12300, 13200, 60), (BOC - 300, END, 700)); return S


def masca():
    CHE, MAS, POR, PAL, BUE = 1430, 5160, 14380, 15540, 21000
    S, END, FIN, R = island('masca', 'Masca', 'Tenerife', 'The road that should not be there. Over a windy col from Santiago del Teide, then down a wall of rock in bends as tight as a stair to the stone houses of Masca, hung on a knife-edge above the ocean. '
        'Up again and over the Teno mountains, round one green ravine after another, and a long run through El Palmar to the sea at Buenavista. Late sun on the cliffs.', 32012,
        [sight('Masca on its ridge', 28.3045, -16.8410, heightM=80, wideM=300), sight('The gorge to the sea', 28.2960, -16.8480, 700, 900)], [{'maxM': 420, 'mix': {'cardonero': .6, 'drago': .1, 'palmizio': .3}}, {'maxM': 900, 'mix': {'palmizio': .5, 'cardonero': .3, 'drago': .2}}, {'mix': {'pinocanario': .6, 'palmizio': .4}}], (24, 262),
        tune={'sun': '#ffe2b4', 'horizon': '#e6dccb'}, preview=MAS - 700)
    S['sea'] = True; S['oceanSide'] = 'left'; S['timeOfDay'] = 'golden'; S['lighting']['baked'] = 'golden'; S['vegetation'].update(forestDensity=.22, coverBoost=1.8)
    S['palette'].update(grass='#7f8a4c', meadow='#8c9454', shrub='#66793c'); S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 6, 'marginM': 25}}; S['switchbacks'] = True
    S['sound'] = {'note': 'a horn before each blind bend, goats, a guitar from a terrace in Masca, wind up the gorge', 'base': {'woods': .15, 'open': .35}}
    climbs(S, ('Degollada de Cherfe', 60, CHE), ('Out of Masca', MAS + 200, 11200)); zones(S, (0, END, {'surface': 'worn', 'tone': 1.14, 'pavedM': 5.6, 'centre': 0, 'edges': True}))
    ST = ['#6a5448', '#7a6456', '#5a4a40']; S['mountainRoad'].update(guardwalls=[{'fromM': 900, 'toM': POR - 300, 'dropM': 2.5, 'openAtBuildingsM': 10, 'stones': ST}], chevrons={'fromM': CHE, 'chevronDeg': 70}); S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#6a5448'}
    S['homes']['villages'] = [{'fromM': MAS - 420, 'toM': MAS - 60, 'setbackM': 7, 'houses': ['gc_masca', 'gc_piedra', 'gc_casita']}]; S['homes']['place'] = [{'asset': a, 'atM': m, 'side': sd, 'offM': o, 'turn': t} for a, m, sd, o, t in (('gc_masca', MAS + 40, 'right', 10, 0), ('gc_piedra', MAS + 80, 'right', 12, 8), ('gc_pajar', MAS + 130, 'left', 12, 0), ('gc_pajar', 8000, 'right', 16, 20))]
    S['raceDay'] = CAN.race(FIN, END, [crowd(0, 180, .5, 2, .85, 'Santiago del Teide'), crowd(CHE - 60, CHE + 60, .6, 2, .9, 'Cherfe'), crowd(MAS - 200, MAS + 60, .6, 2, .92, 'Masca'), crowd(POR - 60, POR + 80, .3, 2, .85, 'Las Portelas'), crowd(FIN - 250, END, 1.1, 3, .95, 'Buenavista')], ['MASCA', 'TENO', 'BUENAVISTA'], 32012, kom=[(CHE, 'Degollada de Cherfe'), (11200, 'Baracán')])
    S['boards'] = boards(CAN, ('info', 60, 'Clásica de Teno', (f'Buenavista {END / 1000:.1f} km',)), ('town', 90, 'Santiago del Teide', ()), ('col', CHE - 20, 'Cherfe', 1040), ('info', CHE + 60, 'Masca', ('Curvas peligrosas',)), ('town', MAS - 480, 'Masca', ()), ('town', POR - 200, 'Las Portelas', ()), ('town', PAL, 'El Palmar', ()), ('town', BUE, 'Buenavista del Norte', ()))
    P = S['place']; P += [put('gk_mirador', m, sd, 11, clearM=7) for m, sd in ((2830, 'left'), (7600, 'left'), (10900, 'right'))] + CAN.parked(R, [(CHE - 30, 'right'), (CHE + 20, 'right'), (MAS - 120, 'left'), (15600, 'right'), (18300, 'left')])
    S['homes']['fields'] = [{'fromM': POR + 300, 'toM': 19800, 'side': sd, 'offM': [10, 48]} for sd in ('left', 'right')]
    S['viewLanes'] = open_view((CHE - 60, MAS + 300, 80), (7200, 8200, 60)); S['finishView'].update(bearingDeg=200); return S


def timanfaya():
    FIRE, CAM, CTR, MAN, GER, GE2, UGA = 5880, 4750, 11360, 14010, 32860, 38400, 39300
    S, END, FIN, R = island('timanfaya', 'Lanzarote', 'Lanzarote', 'A lap of the island that burned for six years. From white Yaiza straight across the lava sea of Timanfaya, black and brown to the horizon with the Fire Mountains red on the left; through the low white villages round Mancha Blanca, '
        'and back down La Geria, where every vine grows in its own pit of black ash behind a half-moon of stones. Few climbs, no trees, and always the wind.', 32013,
        [sight('Montañas del Fuego', 29.0060, -13.7530, 510, 2200), sight('La Geria', 28.9720, -13.7070, heightM=60, wideM=800)], [{'mix': {'palmizio': .7, 'cardonero': .3}}], (50, 160), preview=FIRE + 1200)
    S['vegetation']['zones'].update(broadleaf={'palmizio': 1}, conifer={'palmizio': 1}, alpine={'palmizio': 1}); S['vegetation'].update(forestDensity=.02, coverBoost=.8, vergeDensity=.35, bareAboveM=9000); S['road']['zones'][0].update(edges=True, centre=1, pavedM=6.6, surface='fresh', tone=.95)
    S['sound'] = {'note': 'the trade wind, tyres on smooth tarmac, camel bells at the foot of the Fire Mountains, a cockerel in Yaiza', 'base': {'woods': .05, 'open': .5}}
    climbs(S, ('Montañas del Fuego', 1200, 6200)); zones(S, (0, END, {'surface': 'fresh', 'tone': .98, 'edges': True, 'centre': 1, 'pavedM': 6.8}))
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': [9, 70], 'asset': ['fm_zoco'], 'crop': .92} for a, b in ((GER - 900, GE2),) for sd in ('left', 'right')] + [{'fromM': 26000, 'toM': 28200, 'side': sd, 'offM': [10, 46], 'asset': ['fm_zoco']} for sd in ('left', 'right')]
    S['homes']['place'] = [{'asset': a, 'atM': m, 'side': sd, 'offM': 22} for a, m, sd in (('gc_bodega', 33900, 'right'), ('gc_bodega', 35600, 'left'), ('gc_bodega', 37200, 'right'), ('gc_aljibe', 29900, 'left'), ('gc_gofio', 15600, 'right'))]
    S['raceDay'] = CAN.race(FIN, END, [crowd(0, 220, .7, 2, .88, 'Yaiza'), crowd(FIRE - 80, FIRE + 80, .3, 2, .85, 'Timanfaya'), crowd(MAN - 60, MAN + 100, .4, 2, .88, 'Mancha Blanca'), crowd(35500, 35700, .4, 2, .88, 'La Geria'), crowd(FIN - 260, END, 1.1, 3, .95, 'Yaiza')], ['LANZAROTE', 'TIMANFAYA', 'LA GERIA ♥'], 32013, kom=[(6200, 'Montañas del Fuego')])
    S['boards'] = boards(CAN, ('info', 60, 'Vuelta de Fuego', (f'{END / 1000:.1f} km',)), ('info', 2600, 'Parque Nacional', ('de Timanfaya',)), ('info', CTR - 200, 'Centro de Visitantes', ()), ('town', MAN - 300, 'Mancha Blanca', ()), ('town', 14900, 'La Vegueta', ()), ('town', 22300, 'Tiagua', ()), ('info', GER, 'La Geria', ('Bodegas',)), ('town', UGA - 200, 'Uga', ()), ('town', END - 500, 'Yaiza', ()))
    P = S['place']; P += [put('gk_cono', 8600, 'left', 620, clearM=170), put('gk_conoroto', 10300, 'right', 520, clearM=130), put('gk_conoroto', 30800, 'left', 560, clearM=130), put('gk_mirador', 35000, 'left', 13, clearM=8), put('gk_mirador', FIRE + 400, 'right', 13, clearM=8)] + CAN.parked(R, [(CAM, 'left'), (CAM + 40, 'left'), (CTR, 'right'), (MAN + 60, 'left'), (33950, 'left'), (35640, 'right')])
    return S


SCENES = {'patios': patios, 'teide': teide, 'masca': masca, 'timanfaya': timanfaya}
if __name__ == '__main__': IT.main(SCENES)
