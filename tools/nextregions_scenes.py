#!/usr/bin/env python3
"""[new regions, 22 Dec 2026] The scenes of the next regions (Project doc claude/new-regions-plan-2026-12-22.md), one function a route, built for the new engine
and still good in Classic. House sets, landmarks, trees and land were made first: tools/sources/new-regions/README.md.

  patios   Alto de Patios   Bogotá, Colombia   from letras (the Cordillera's plants, light and road)
  teide, masca, timanfaya   Tenerife and Lanzarote, Canary Islands   from haleakala, with the islands' own plants (packs/canaria.js)

  python3 tools/build_park_routes.py <id>; BIKEFREE_RECORD=1 python3 tools/nextregions_scenes.py <id>; python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; python3 tools/new_region.py build <id>
Names of races are invented. Far land snow: patios 9000,9000; teide 9000,9000; masca 9000,9000; timanfaya 9000,9000; lemmon 9000,9000; windypoint 9000,9000; ninhbinh 9000,9000; haivan 9000,9000; mapileng 9000,9000; hanoi 9000,9000; hellsgate 9000,9000; iten 9000,9000; kigali 9000,9000; giants 9000,9000; rio 9000,9000; rastro 9000,9000; buttertubs 9000,9000; hardknott 9000,9000; bealach 9000,9000; london 9000,9000; vik 950,700; dynjandi 620,480; jokulsarlon 800,600"""
from newfive_scenes import *
from france_scenes import road_spots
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
    S.pop('relief', None)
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
    S.pop('relief', None)      # (the grid is used as surveyed: tools/relief.py is not run on it)
    # [patios treatment, 23 Dec 2026] each part of the climb has a file of its own (tools/patios/<part>.py: apply(S, api))
    from patios import dress
    return dress(S, {'END': END, 'FIN': FIN, 'ROOT': ROOT})


# ====================================================================================== the Canary Islands
CAN = region('es', ['¡VAMOS!', '¡ÁNIMO!', 'CANARIAS ♥', 'AUPA', 'VENGA VENGA', '¡DALE!'], ['#f2efe6', '#1f6fb8', '#f6c800', '#d8352a'], [['v', '#f2f2ee', '#1f7ac0', '#fcd116'], ['h', '#aa151b', '#f1bf00', '#f1bf00', '#aa151b']],
             {'finish': 'META', 'flamme': 'ÚLTIMO KM', 'km': 'A {n} KM', 'start': 'SALIDA'}, ('it_utilitaria', 'it_utilitaria', 'it_vespa'), 'canaria')
SOL = {'top': '#2468bc', 'horizon': '#d3e3f0', 'sun': '#fff2dc', 'hemiSky': '#eceff4', 'hemiGround': '#a39c8c', 'hemiI': 1.3, 'sunI': 1.3, 'exposure': 1.1}


def island(rid, title, where, desc, seed, sights, bands, sun, homes=41, tune=None, **o):
    """What the three island roads share: lava, dry scrub, white houses, a clear Atlantic light."""
    S, END, FIN, R = from_template(rid, 'haleakala', title, f'{where}, Canary Islands', desc, seed, sights, stone='#8f8478', **o)
    S.pop('relief', None)   # (this land was looked at as it is)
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
    S['viewLanes'] = open_view((CHE - 60, MAS + 300, 80), (7200, 8200, 60)); S['finishView'].update(bearingDeg=200); S['qcAccept'] = [{'check': 'verge-step', 'fromM': 2780, 'toM': 2880, 'why': 'a grassed bank on the inside of a bend, a centimetre over the limit (looked at from the saddle)'}]; return S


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


# ====================================================================================== the other seven regions
def flag3(d, a, b, c): return [d, a, b, c]
def reg(board, words, shirts, flags, labels, cars, pack): return region(board, words, shirts, flags, dict(zip(('finish', 'flamme', 'km', 'start'), labels)), cars, pack)
SMALL = ('it_utilitaria', 'it_utilitaria', 'it_vespa')
US = reg('us', ['GO GO GO!', 'YOU GOT THIS', 'DIG DEEP', 'ALLEZ!', 'LET’S GO'], ['#b22234', '#3c3b6e', '#f2efe6', '#e0a03a'], [['us']], ('FINISH', 'LAST KM', '{n} KM TO GO', 'START'), ('it_utilitaria',), 'sonora')
VN = reg(None, ['CỐ LÊN!', 'VIỆT NAM ♥', 'NHANH LÊN', 'TUYỆT VỜI', 'ALLEZ!'], ['#da251d', '#ffcd00', '#f2efe6', '#2f6aa8'], [['vn']], ('ĐÍCH', 'KM CUỐI', 'CÒN {n} KM', 'XUẤT PHÁT'), ('it_utilitaria',), 'annam')
IS = reg('no', ['ÁFRAM!', 'KOMA SVO', 'ÍSLAND ♥', 'DUGLEGUR', 'ALLEZ!'], ['#02529c', '#dc1e35', '#f2efe6', '#e0a03a'], [['is']], ('MARK', 'SÍÐASTI KM', '{n} KM EFTIR', 'RÁSMARK'), ('it_utilitaria',), 'norge')
KE = reg(None, ['TWENDE!', 'KENYA ♥', 'HARAKA!', 'POLE POLE', 'HONGERA'], ['#006600', '#bb0000', '#1a1a1a', '#f2efe6'], [['ke']], ('FINISH', 'LAST KM', '{n} KM TO GO', 'START'), ('af_matatu',), 'savanna')
RW = reg(None, ['KOMEZA!', 'RWANDA ♥', 'TURI KUMWE', 'ALLEZ ALLEZ', 'KIGALI'], ['#00a1de', '#fad201', '#20603d', '#f2efe6'], [['h', '#00a1de', '#00a1de', '#fad201', '#20603d']], ('FINISH', 'LAST KM', '{n} KM', 'START'), ('af_matatu',), 'cordillera')
BR = reg(None, ['VAI! VAI!', 'BRASIL ♥', 'FORÇA!', 'BORA BORA', 'VAMOS!'], ['#009739', '#fedd00', '#012169', '#f2efe6'], [['br']], ('CHEGADA', 'ÚLTIMO KM', 'FALTAM {n} KM', 'LARGADA'), ('it_utilitaria',), 'mata')
GB = reg(None, ['GO ON!', 'DIG IN', 'ALLEZ!', 'KEEP GOING', 'COME ON!'], ['#c8102e', '#012169', '#f2efe6', '#e0a03a'], [['gb']], ('FINISH', 'LAST KM', '{n} KM TO GO', 'START'), ('it_utilitaria',), 'manx')
NOON = {'elev': 46, 'az': 150}


def land(rid, tid, title, where, desc, seed, sights, RG, own, kits, homes, bands, town, sun, preset, light='morning', tune=None, sea=False, lakes=False, forest=.7, palette=None, rocks=None, markings='fr', life=None, **o):
    """A finished route's dressing with a new region's own trees, houses, landmarks, light and race."""
    S, END, FIN, R = from_template(rid, tid, title, where, desc, seed, sights, **o)
    if tid == 'atlantic': S['atmosphere']['air'] = .35; S['bridgeColors']['structure'] = '#a9aaa4'; S['weather']['labels']['clear'] = 'A gale going through'      # (the Atlantic Road as Iceland's roads took it, before its own treatment of 23 Dec 2026)
    S['kits'] = [f'models/nextregions/{k}.json' for k in kits] + ['models/italia/kit.json']; S['packs'] = [own] * bool(own) + [p for p in S['packs'] if p != own]; S['homes'] = {'set': homes, 'map': True, 'seed': seed % 97}; S['frontRow'] = {'sets': []}
    S['buildingKit'] = kit([{'preset': preset}]); S['snowLineM'] = 9000; S['treelineM'] = 9000
    B = {k: v for k, v in S['terrainBuild'].items() if k not in ('spotHeights', 'seaSpots', 'levels', 'spotReachM', 'coastline', 'coastlineAll', 'inland', 'mapLakes', 'lakeOffRoadM')}; B.update(padM=9000, lakes=bool(lakes), osmWater=bool(lakes)); S['terrainBuild'] = B; S['sea'] = bool(sea); S.pop('oceanSide', None)
    if sea: S['oceanSide'] = sea
    if lakes: S['water'] = {'lakeReachM': 6000}
    S['timeOfDay'] = light; S['lighting'] = {'baked': light, 'sun': {'elev': sun[0], 'az': sun[1]}, 'windowM': 6000, 'tune': {**SOL, **(tune or {})}}; S['atmosphere'].update(fogNearM=7000, fogFarM=90000, airDensity=.00005, haze=.14); S.get('weather', {}).pop('mist', None); S.pop('grade', None)
    for k in ('relief', 'sky', 'coastRocks'): S.pop(k, None)
    V = S['vegetation']; V.pop('coverBands', None); V.pop('bareAboveM', None); V['forestDensity'] = forest; Z = V['zones']; Z.pop('high', None); Z.update(bands=bands, town=town); mix = {}
    for b in bands: mix.update(b['mix'])
    Z['broadleaf'] = Z['conifer'] = Z['alpine'] = mix; Z.setdefault('crowns', {}).update({'saguaro': [1, 1], 'paloverde': [3, 1.6], 'ocotillo': [1.5, .5], 'areca': [1.8, 9], 'umbrellathorn': [5.4, 5], 'fevertree': [5.6, 7], 'euphorbia': [2.8, 3], 'giantredwood': [6.2, 18], 'araucaria': [5.2, 17], 'rowan': [2.6, 2.5], 'hawthorn': [2.5, 1.2], 'dwarfbirch': [1, .3]})
    Z['roles']['snag'] = Z['roles']['regrowth'] = [f'{k}0' for k in list(mix)[:2]]; Z['roles']['giants'] = '|'.join(mix)
    S['suite']['treesNote'] = 'the region’s own trees, grown by the engine; light ones in Classic'; S['palette'] = {**S['palette'], **(palette or {})}; S['rocks'] = {'kind': rocks or 'bedded', 'amount': .7, 'sizeM': 9, 'veg': .5, 'crags': .5}; S['road']['markings'] = markings; S['viewLanes'] = []
    for k in ('hairpinWalls', 'cables', 'treeRows', 'poles', 'andenes', 'oldTown'): S.pop(k, None)
    S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}; S['switchbacks'] = True; S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 6, 'marginM': 25}}
    return S, END, FIN, R


def rail(S, a, b, style='wbeam', drop=3, **o): S['mountainRoad'].setdefault('guardwalls', []).append({'fromM': a, 'toM': b, 'dropM': drop, 'openAtBuildingsM': 12, **({'style': style} if style else {}), **o})
def at(asset, *spots, clear=5, **o): return [put(asset, m, sd, l, clearM=clear, unlessBuilt=min(clear, 5), **o) for m, sd, l in spots]
def along(asset, *spots, clear=2, **o): return at(asset, *spots, clear=clear, facing='along', **o)
def over(asset, m, clear=12): return [put(asset, m, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=clear)]
def race(S, RG, FIN, END, seed, words, kom, *crowds): S['raceDay'] = RG.race(FIN, END, [crowd(0, 200, .6, 2, .85, crowds[0])] + [crowd(m - 70, m + 90, .4, 2, .88, n) for m, n in crowds[2:]] + [crowd(FIN - 260, END, 1.2, 3, .96, crowds[1])], words, seed, kom=[(min(m, END - 60), n) for m, n in kom])
def signs(S, RG, END, name, start, finish, alt, *towns): S['boards'] = boards(RG, ('info', 60, name, (f'{finish} {END / 1000:.1f} km',)), ('town', 90, start, ()), *[('town', m, n, ()) for m, n in towns if n], ('col', END - 90, finish, alt))


# ---------------------------------------------------------------------------------- Arizona
def lemmon(short=False):
    MOL, BEAR, WIN, SAN, PAL, SUM = 10310, 19690, 23840, 29290, 32870, 41200
    S, END, FIN, R = land('windypoint' if short else 'lemmon', 'swartberg', 'Mount Lemmon · Windy Point' if short else 'Mount Lemmon', 'Arizona, United States', ('The first half of the great climb out of Tucson, to the place where everybody stops: ' if short else 'From Mexico to Canada in one morning. ')
        + 'The Catalina Highway leaves the last houses of Tucson among saguaros and palo verde, swings up through golden canyons of stacked granite, and comes out at Windy Point over the whole desert.' + ('' if short else ' Then the oaks, then the pines, and at 2,500 metres the cabins and cookies of Summerhaven, in the cool smell of a fir forest.'), 32020 + short,
        [sight('The hoodoos of Windy Point', 32.3685, -110.7168, heightM=30, wideM=120), sight('The front range', 32.3500, -110.7100, 2000, 3000)], US, 'sonora', ['lemmon'], 'tucson', [{'maxM': 1250, 'mix': {'saguaro': .42, 'paloverde': .4, 'ocotillo': .18}}, {'maxM': 1750, 'mix': {'oak': .75, 'ocotillo': .25}}, {'maxM': 2150, 'mix': {'scots': .75, 'oak': .25}}, {'mix': {'scots': .55, 'afir': .45}}],
        {'paloverde': .6, 'saguaro': .4}, (26, 96), 'altiplano', tune={'sun': '#ffe4bc', 'horizon': '#ecdcc8'}, forest=.42, rocks='granite', markings='us', palette={'grass': '#9a8a58', 'meadow': '#a69662', 'rock': '#a08a72', 'cliff': '#97806a', 'cutRock': '#a88c70', 'forest': '#3f5636', 'canopy': '#384e30'}, preview=20500)
    S['sound'] = {'note': 'cactus wrens and a far coyote, freewheels coming down, then wind on granite and at the top the pines', 'base': {'woods': .3, 'open': .3}}; climbs(S, ('Mount Lemmon', 6200, END - 60)); rail(S, 8000, END - 300)
    zones(S, (0, END, {'surface': 'worn', 'tone': 1.06, 'pavedM': 7, 'edges': True, 'centre': 1, 'patches': .15}))
    race(S, US, FIN, END, 32020, ['TUCSON', 'LEMMON', 'COOKIES!'], [(BEAR, 'Bear Canyon'), (END - 60, 'Windy Point' if short else 'Summerhaven')], 'Tucson', 'Windy Point' if short else 'Summerhaven', (MOL, 'Molino Canyon'), *([] if short else [(WIN, 'Windy Point'), (PAL, 'Palisades')]))
    signs(S, US, END, 'Catalina Highway', 'Tucson', 'Windy Point' if short else 'Summerhaven', 2010 if short else 2354, (BEAR, 'Bear Canyon'), (0, '') if short else (SUM - 400, 'Summerhaven')); P = S['place']
    S['vegetation']['zones']['roles'].update(snag=['oak0', 'scots0'], regrowth=['oak0', 'scots0']); P += at('lm_hoodoos', (WIN + 40, 'right', 34), (WIN - 160, 'left', 40), (21600, 'right', 46), clear=16) + at('lm_hoodoo1', (18900, 'left', 24), (20600, 'right', 22), (22600, 'left', 26), clear=8) + at('lm_hoodoo2', (19900, 'left', 26), (22100, 'right', 24), (WIN - 420, 'right', 26), clear=8) + at('lm_roca', (17800, 'right', 18), (21200, 'left', 20), clear=6) + at('lm_mirador', (MOL, 'right', 12), (WIN - 40, 'right', 13), clear=8) + along('lm_pretil', *[(WIN - 60 + 8 * k, 'left', 6) for k in range(12)], clear=1)
    if not short: P += at('lm_torre', (SAN, 'left', 40), clear=10) + at('lm_domos', (PAL + 700, 'right', 160), clear=30) + at('lm_silla', (END - 900, 'left', 60), clear=12); S['places']['none'] = [[32.4430, -110.7590, 700]]; S['homes']['villages'] = [{'set': 'sm', 'fromM': SUM - 700, 'toM': END - 120, 'setbackM': 10, 'houses': ['sm_cabin', 'sm_dosplantas', 'sm_aframe', 'sm_casita', 'sm_fila'], 'centre': ['sm_store', 'sm_fire']}]; S['homes']['kit'] = [f'models/homes/homes-{k}.json' for k in ('tu', 'sm', 'yd', 'fm')]
    P += US.parked(R, [(MOL + 30, 'right'), (WIN - 100, 'right'), (WIN - 80, 'right'), (15000, 'left')]); S['viewLanes'] = open_view((WIN - 300, min(WIN + 200, END), 80), (20200, 20700, 60)); return S
def windypoint(): return lemmon(True)


# ---------------------------------------------------------------------------------- Vietnam
RICE = {'grass': '#6f8a3c', 'meadow': '#7f9a44', 'rock': '#8b8a80', 'cliff': '#84837a', 'forest': '#35562c', 'canopy': '#2f4c28', 'sand': '#a8946c', 'water': '#5f7a6c', 'shallowWater': '#7f9480', 'farmland': '#86a048'}
def viet(rid, title, where, desc, seed, sights, homes='vietnam', bands=None, **o):
    S, END, FIN, R = land(rid, 'letras', title, f'{where}, Vietnam', desc, seed, sights, VN, 'annam', ['vietnam'], homes, bands or [{'mix': {'areca': .3, 'platano': .3, 'guadua': .2, 'guamo': .2}}], {'areca': .4, 'platano': .2, 'guamo': .4}, o.pop('sun', (34, 120)), 'manga', palette=RICE, rocks=o.pop('rocks', 'karst'), markings='fr', **o)
    S['packs'] = ['annam', 'cordillera', 'andes']; S['suite'].setdefault('vergeCards', {}).update(tint=['#7a9c44', '#8aa84e', '#6a8c3a', '#98a65c']); S['poles'] = {'side': 'left', 'spacingM': 44, 'lateralM': 6.4}; return S, END, FIN, R


def ninhbinh():
    TRA, HOA = 6410, 10230
    S, END, FIN, R = viet('ninhbinh', 'Ninh Bình', 'Ninh Bình', 'Flat as a pond, and nowhere else looks like it. A loop from the boat landing of Tam Cốc through flooded rice fields the green of a traffic light, with limestone towers standing straight up out of them on every side; past Tràng An’s lakes to the old capital at Hoa Lư, and home along the dykes in the morning mist.', 32030,
        [sight('The towers of Tràng An', 20.2527, 105.9080, heightM=150, wideM=1200), sight('Hoa Lư', 20.2855, 105.9065, heightM=120, wideM=600)], lakes=True, forest=.12, sun=(22, 104), tune={'sun': '#ffe6c0', 'horizon': '#e2e4dc', 'top': '#5a90c4'}, preview=5200)
    S['atmosphere'].update(fogNearM=1800, fogFarM=26000, haze=.36); S['vista']['haze'] = {'strength': .4, 'rangeM': 9000, 'falloffM': 500, 'blue': .25}; S['sound'] = {'note': 'frogs and herons, a sculling oar, water buffalo, scooters on the dyke', 'base': {'woods': .2, 'open': .4}}
    zones(S, (0, END, {'surface': 'worn', 'tone': 1.14, 'pavedM': 6, 'centre': .4, 'edges': False, 'patches': .25})); climbs(S); race(S, VN, FIN, END, 32030, ['NINH BÌNH', 'TAM CỐC ♥'], [(HOA, 'Hoa Lư')], 'Tam Cốc', 'Tam Cốc', (TRA, 'Tràng An'), (HOA, 'Hoa Lư')); signs(S, VN, END, 'Ninh Bình Tour', 'Tam Cốc', 'Tam Cốc', 3, (TRA - 200, 'Tràng An'), (HOA - 200, 'Hoa Lư'))
    S['homes']['villages'] = [{'fromM': a, 'toM': b, 'setbackM': 9} for a, b in ((250, 700), (TRA - 400, TRA - 60), (HOA + 200, HOA + 800), (17320, 18020), (END - 800, END - 120))]; S['homes']['fields'] = []
    S['place'] += at('vk_thuyen', (120, 'left', 14), (150, 'left', 17), (TRA + 40, 'left', 14), (TRA + 70, 'left', 16), clear=3) + at('vk_xemay5', (180, 'right', 7), (HOA + 60, 'right', 7), clear=2) + along('vk_xemay', (3300, 'right', 6), (9200, 'left', 6), (15800, 'right', 6), clear=2) + along('vk_xemayhang', (12600, 'left', 6), (20100, 'right', 6), clear=2) + at('vk_moc', *[(m, 'right', 5) for m in range(1000, END - 500, 2000)], clear=1) + at('vk_ganh', (420, 'right', 6), (18100, 'left', 6), clear=1); S['qcAccept'] = [{'check': 'mesh-coarse', 'fromM': 8640, 'toM': 8760, 'why': 'the foot of the limestone wall, grassed, 6 m from the road (looked at from the saddle)'}]; return S


def haivan():
    LAN, GATE, NAM = 980, 12640, 23500
    S, END, FIN, R = viet('haivan', 'Hải Vân Pass', 'Thừa Thiên Huế – Đà Nẵng', 'The Ocean Cloud pass, on the old road from Huế to Đà Nẵng. Off the sandbar of Lăng Cô, over the lagoon, then ten kilometres of long open bends with the South China Sea getting bigger behind you. Cloud on the north side, the old brick gate and bunkers in the gap at 490 metres, and sun all the way down to Nam Ô’s beach.', 32031,
        [sight('Hải Vân Gate', 16.1885, 108.1310, heightM=10, wideM=30), sight('Lăng Cô’s lagoon', 16.2350, 108.0650, heightM=20, wideM=2500)], sea='left', lakes=True, forest=.8, sun=(40, 108), rocks='granite', bands=[{'maxM': 60, 'mix': {'cocotero': .5, 'areca': .2, 'almendro': .3}}, {'mix': {'guamo': .5, 'guadua': .2, 'platano': .1, 'yarumo': .2}}], preview=9000)
    S['sound'] = {'note': 'surf on the sandbar, trucks far below, cicadas, wind in the gap', 'base': {'woods': .35, 'open': .35}}; climbs(S, ('Đèo Hải Vân', 3000, GATE)); rail(S, 3200, END - 1600)
    zones(S, (0, END, {'surface': 'worn', 'tone': 1.08, 'pavedM': 7.4, 'edges': True, 'centre': 1})); race(S, VN, FIN, END, 32031, ['HẢI VÂN', 'ĐÀ NẴNG', 'HUẾ'], [(GATE, 'Hải Vân')], 'Lăng Cô', 'Nam Ô', (LAN, 'Lăng Cô'), (GATE, 'Hải Vân')); signs(S, VN, END, 'Giải Hải Vân', 'Lăng Cô', 'Nam Ô', 6, (GATE - 200, 'Đèo Hải Vân 496 m'), (NAM, 'Nam Ô'))
    S['terrainBuild'].update(lowLandM=2.6, lakeOffRoadM=26, spotHeights=road_spots('haivan', ((0, 2400),)), spotReachM=90); S['homes']['villages'] = [{'fromM': 150, 'toM': 800, 'setbackM': 9}, {'fromM': NAM, 'toM': END - 200, 'setbackM': 9}]
    S['place'] += [put('vk_haivan', GATE + 20, 'left', 24, clearM=12)] + at('vk_bunker', (GATE - 60, 'right', 26), (GATE + 90, 'left', 40), clear=6) + at('vk_xemay5', (GATE - 20, 'right', 7), (400, 'right', 7), clear=2) + along('vk_xemay', (6400, 'left', 6), (15900, 'left', 6), (21000, 'right', 6), clear=2) + at('vk_moc', *[(m, 'right', 5) for m in range(1000, END - 500, 2000)], clear=1) + at('vk_thuyen', (1400, 'left', 22), clear=3) + VN.parked(R, [(GATE - 90, 'left')]); S['viewLanes'] = open_view((6000, 6500, 70), (8800, 9300, 70), (GATE + 300, GATE + 900, 70)); return S


def mapileng():
    PASS = 11050
    S, END, FIN, R = viet('mapileng', 'Mã Pí Lèng', 'Hà Giang', 'The road that took six years and a thousand young people with hand drills. From the old stone street of Đồng Văn across a plateau of grey, broken limestone, then out onto a ledge hacked into the cliff eight hundred metres above the Nho Quế, a thread of jade at the bottom of the deepest gorge in the country. Then down to Mèo Vạc’s market.', 32032,
        [sight('Tu Sản gorge', 23.2480, 105.4250, 700, 1500), sight('Mã Pí Lèng', 23.2400, 105.4000, 1600, 1500)], homes='hagiang', forest=.3, sun=(38, 128), bands=[{'mix': {'guamo': .3, 'guadua': .25, 'eucalipto': .2, 'yarumo': .25}}], preview=PASS - 700)
    S['palette'].update(grass='#7a8a4a', rock='#8a8a84', cliff='#86867e'); S['sound'] = {'note': 'wind in the gorge, goat bells, a flute from the maize fields, horns before the bends', 'base': {'woods': .2, 'open': .4}}
    zones(S, (0, END, {'surface': 'worn', 'tone': 1.12, 'pavedM': 5.6, 'edges': False, 'centre': .3, 'patches': .3})); climbs(S, ('Mã Pí Lèng', 4900, 8080)); rail(S, 1500, END - 1200, style=None, drop=2.5, stones=['#8a8a84', '#7c7c76', '#989890']); race(S, VN, FIN, END, 32032, ['HÀ GIANG', 'MÃ PÍ LÈNG'], [(8080, 'Mã Pí Lèng')], 'Đồng Văn', 'Mèo Vạc', (PASS, 'Mã Pí Lèng')); signs(S, VN, END, 'Con đường Hạnh Phúc', 'Đồng Văn', 'Mèo Vạc', 990, (PASS - 200, 'Mã Pí Lèng'))
    S['homes']['villages'] = [{'fromM': a, 'toM': b, 'setbackM': 8} for a, b in ((120, 700), (4600, 4900), (14300, 14700), (END - 900, END - 150))]
    S['place'] += along('vk_xemay', (3000, 'right', 5.5), (8300, 'right', 5.5), (PASS + 60, 'right', 6), (16800, 'left', 5.5), clear=2) + at('vk_xemay5', (PASS + 20, 'right', 6.5), clear=2) + at('vk_moc', *[(m, 'right', 4.6) for m in range(1000, END - 500, 2000)], clear=1) + at('vk_ganh', (460, 'left', 5.5), clear=1); S['viewLanes'] = open_view((9000, 13000, 90)); S['qcAccept'] = [{'check': c, 'fromM': 8900, 'toM': 12300, 'why': 'the ledge cut into the cliff: rock straight up from the road’s inner edge is what this road is (looked at from the saddle; no ground comes through the road)'} for c in ('verge-wall', 'mesh-coarse')]; return S


def hanoi():
    DON, TRQ, NOR, FLG = 1000, 3090, 7030, 17310
    S, END, FIN, R = viet('hanoi', 'Hanoi', 'Hà Nội', 'Dusk in the old city, when the lights come on. Away from Hoàn Kiếm’s lake through the Old Quarter’s tangle of wires and lanterns, out to West Lake and the red pagoda of Trấn Quốc on its island, a full lap of the shore with the wind off the water, and back past the flag tower to the red bridge.', 32033,
        [sight('Trấn Quốc pagoda', 21.0480, 105.8368, heightM=15, wideM=20), sight('West Lake', 21.0580, 105.8250, heightM=20, wideM=2500)], lakes=True, forest=.25, light='golden', sun=(11, 262), tune={'sun': '#ffc88c', 'horizon': '#f0c8a0', 'top': '#4a6ea8', 'exposure': 1.18}, preview=NOR)
    S['atmosphere'].update(fogNearM=2200, fogFarM=30000, haze=.3); S['sound'] = {'note': 'scooters by the hundred, a street loudspeaker, bowls and stools, wind on West Lake', 'base': {'woods': .1, 'open': .3}}
    zones(S, (0, END, {'surface': 'worn', 'tone': 1.1, 'pavedM': 8, 'edges': True, 'centre': 1})); climbs(S); S['places'].update(buildingsM=600); S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2, 'frontM': 22, 'reachM': 700, 'streetsM': 36, 'maxGrade': .3, 'zones': [[0, END - 60]], 'forecourts': []}
    race(S, VN, FIN, END, 32033, ['HÀ NỘI ♥', 'HỒ TÂY'], [(NOR, 'Hồ Tây')], 'Hoàn Kiếm', 'Hoàn Kiếm', (DON, 'Đồng Xuân'), (TRQ, 'Trấn Quốc'), (NOR, 'Hồ Tây')); signs(S, VN, END, 'Vòng quanh Hồ Tây', 'Hoàn Kiếm', 'Hoàn Kiếm', 17, (TRQ - 200, 'Trấn Quốc'), (NOR, 'Hồ Tây'))
    S['treeRows'] = [row(200, 2400, 6.4, 'both', ('guamo0', 'guamo1'), 26), row(3200, 14500, 6.4, 'right', ('guamo0', 'almendro0'), 24)]; S['paving'] = [pave(0, END, 9, '#a89a8c')]
    S['place'] += [put('vk_tranquoc', TRQ + 20, 'right', 46, clearM=10), put('vk_thaprua', 60, 'left', 90, clearM=8), put('vk_thehuc', 140, 'left', 40, clearM=10), put('vk_cotco', FLG, 'right', 60, clearM=14)] + at('vk_denlong', *[(m, 'right', 0) for m in range(420, 1500, 60)], clear=0, facing='along', overRoad=True) + at('vk_xemay5', *[(m, sd, 6.6) for m, sd in ((260, 'right'), (520, 'left'), (820, 'right'), (1180, 'left'), (4200, 'right'), (9100, 'right'), (15200, 'left'))], clear=2) + along('vk_xemay', *[(m, 'left', 6) for m in range(1700, END - 400, 1300)], clear=2) + at('vk_ganh', (640, 'right', 6), (1050, 'left', 6), clear=1)
    # [hanoi treatment, 23 Dec 2026] each part of the lap has a file of its own (tools/hanoi/<part>.py: apply(S, api)); the road first, the light last
    import importlib; api = dict(END=END, FIN=FIN, put=put, at=at, pinned=pinned, ROOT=ROOT)
    for part in ('road', 'city', 'dress', 'lake', 'light'): importlib.import_module(f'hanoi.{part}').apply(S, api)
    return S


# ---------------------------------------------------------------------------------- Iceland
def icel(rid, title, where, desc, seed, sights, **o):
    S, END, FIN, R = land(rid, 'atlantic', title, f'{where}, Iceland', desc, seed, sights, IS, 'isles', ['island'], 'iceland', [{'mix': {'dwarfbirch': 1}}], {'rowan': .5, 'dwarfbirch': .5}, o.pop('sun', (24, 150)), 'rorbu', forest=o.pop('forest', .05), rocks='volcanic', markings='no', palette={'grass': '#7d8248', 'meadow': '#8a8c50', 'rock': '#55504b', 'cliff': '#4f4a46', 'cutRock': '#5e5650', 'scree': '#46413e', 'sand': '#2f2d2e', 'forest': '#6a7a3c', 'canopy': '#5f7034', 'water': '#3f6a80', 'shallowWater': '#6f98a4'}, **o)
    S['place'] += at('il_stika', *[(m, sd, 5.2) for m in range(300, END - 300, 700) for sd in ('left', 'right')], clear=0, y=.35, keep=True); zones(S, (0, END, {'surface': 'worn', 'tone': .98, 'pavedM': 6.4, 'edges': True, 'centre': 1})); return S, END, FIN, R


def vik():
    SOL, DYR, REY = 10850, 24910, 31500
    S, END, FIN, R = icel('vik', 'Vík', 'South Iceland', 'The Ring Road at its best. Under the sixty-metre curtain of Skógafoss, then east between the green sea-cliffs of a vanished coast and the black sand plain, glaciers in the gaps, with the wind doing what it likes. One stiff climb over the shoulder of Reynisfjall, and Vík’s red-roofed church on its hill above the sea stacks.', 32040,
        [sight('Skógafoss', 63.5320, -19.5114, heightM=60, wideM=30), sight('Reynisdrangar', 63.4000, -19.0280, heightM=66, wideM=300), sight('Mýrdalsjökull', 63.6200, -19.1000, 1450, 8000)], sea='right', lakes=True, preview=1500)
    S['snowLineM'] = 900; S['sound'] = {'note': 'the roar of the fall, then wind, golden plovers, surf on black sand', 'base': {'woods': .05, 'open': .5}}; climbs(S, ('Reynisfjall', 27300, 29020)); rail(S, 29500, 33000)
    race(S, IS, FIN, END, 32040, ['VÍK', 'SKÓGAFOSS', 'HRINGVEGUR'], [(29020, 'Reynisfjall')], 'Skógafoss', 'Vík', (DYR, 'Dyrhólaey')); signs(S, IS, END, 'Hringvegurinn', 'Skógar', 'Vík', 90, (END - 700, 'Vík í Mýrdal'))
    S['homes']['villages'] = [{'fromM': 300, 'toM': 620, 'setbackM': 14}, {'fromM': END - 900, 'toM': END - 200, 'setbackM': 11, 'centre': ['ih_sjoppa', 'ih_gisti']}]; S['homes']['place'] = [{'asset': a, 'atM': m, 'side': sd, 'offM': o} for a, m, sd, o in (('ih_torfbaer', 3600, 'left', 30), ('ih_fjos', 7200, 'left', 40), ('ih_hus', 7280, 'left', 26), ('ih_fjos', 14600, 'left', 50), ('ih_tvilyft', 14700, 'left', 30), ('ih_skemma', 21500, 'left', 36), ('ih_vikurkirkja', END - 420, 'left', 60))]
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': 'left', 'offM': [12, 60], 'asset': ['fm_rullur']} for a, b in ((6800, 7600), (14200, 15000), (21000, 21900))]
    S['place'] += [put('il_skogafoss', 20, 'left', 545, pinned=True, clearM=40)] + at('il_drangar', (END - 300, 'right', 420), clear=60) + at('il_bru', (SOL, 'right', 0), clear=0, facing='along', overRoad=True) + at('il_skilti', (2000, 'right', 6), (DYR - 200, 'right', 6), clear=2) + at('il_varda', (16500, 'right', 9), (27300, 'left', 10), clear=2) + IS.parked(R, [(240, 'left'), (280, 'left'), (DYR, 'right')]); return S


def dynjandi():
    H1 = 13500
    S, END, FIN, R = icel('dynjandi', 'Dynjandi', 'Westfjords', 'The emptiest road in Iceland, over the Dynjandisheiði in the light that does not end. From the ferry shore at Flókalundur up onto a stony plateau of tarns and snow patches at five hundred metres, down, up again, and then the long drop into Arnarfjörður, where Dynjandi spreads down the mountain like a bridal veil a hundred metres high.', 32041,
        [sight('Dynjandi', 65.7327, -23.1995, heightM=100, wideM=60)], sea='left', lakes=True, light='golden', sun=(9, 340), tune={'sun': '#ffd6a0', 'horizon': '#f4d4b0', 'top': '#5a86bc', 'exposure': 1.16}, preview=27900)
    S['snowLineM'] = 620; S['sound'] = {'note': 'snipe drumming, meltwater everywhere, a whooper swan, then the fall from two kilometres off', 'base': {'woods': .05, 'open': .5}}; climbs(S, ('Dynjandisheiði', 300, 11000), ('Second summit', 16800, 19000)); rail(S, 2000, END - 800, drop=5)
    race(S, IS, FIN, END, 32041, ['VESTFIRÐIR', 'DYNJANDI'], [(11000, 'Dynjandisheiði')], 'Flókalundur', 'Dynjandi', (H1, 'Dynjandisheiði')); signs(S, IS, END, 'Vestfjarðahringur', 'Flókalundur', 'Dynjandi', 6); S['homes']['place'] = [{'asset': 'ih_gisti', 'atM': 120, 'side': 'left', 'offM': 24}, {'asset': 'ih_sumarhus', 'atM': 260, 'side': 'right', 'offM': 24}]
    S['place'] += [put('il_dynjandi', 29420, 'left', 622, pinned=True, clearM=40)] + at('il_varda', *[(m, sd, 9) for m, sd in ((6200, 'left'), (8800, 'right'), (11200, 'left'), (14600, 'right'), (18900, 'left'))], clear=2) + at('il_skilti', (900, 'right', 6), (END - 900, 'right', 6), clear=2) + at('il_rett', (2600, 'left', 40), clear=14) + IS.parked(R, [(END - 160, 'right'), (END - 200, 'right')]); return S


def jokulsarlon():
    FJA, LAG = 20530, 30250
    S, END, FIN, R = icel('jokulsarlon', 'Jökulsárlón', 'South Iceland', 'Flat, cold and strange. The Ring Road squeezed between the ice cap and the ocean: grey gravel plains, glacier tongues coming down between black mountains on the left, a glimpse of Fjallsárlón, and at the end a bridge, with blue icebergs drifting under it to the sea.', 32042,
        [sight('Jökulsárlón', 64.0600, -16.2100, heightM=20, wideM=2500), sight('Öræfajökull', 63.9900, -16.6500, 1900, 9000)], sea='right', lakes=True, sun=(20, 128), preview=FJA)
    S['snowLineM'] = 700; S['sound'] = {'note': 'wind over gravel, skuas, ice cracking, the river running out under the bridge', 'base': {'woods': .0, 'open': .55}}; climbs(S); race(S, IS, FIN, END, 32042, ['JÖKULSÁRLÓN', 'VATNAJÖKULL'], [(FJA, 'Fjallsárlón')], 'Hof', 'Jökulsárlón', (FJA, 'Fjallsárlón')); signs(S, IS, END, 'Hringvegurinn', 'Hof', 'Jökulsárlón', 5, (FJA - 200, 'Fjallsárlón'))
    S['terrainBuild'].update(lagoonsAtSea=True, osmCorridorM=5200, waterFile='tools/sources/new-regions/jokulsarlon-lagoon.json', lakeLevels=[{'lat': 64.065, 'lon': -16.215, 'level': .9}], caps=[{'box': [64.0445, -16.305, 64.095, -16.150], 'm': 2.5}]); S['homes']['villages'] = [{'fromM': 150, 'toM': 450, 'setbackM': 14}]; S['homes']['place'] = [{'asset': 'ih_torfbaer', 'atM': 520, 'side': 'left', 'offM': 34}, {'asset': 'ih_fjos', 'atM': 5200, 'side': 'left', 'offM': 44}]
    S['place'] += [put('il_hengibru', LAG, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=8)] + at('il_tunga', (12500, 'left', 3200), (24500, 'left', 3600), clear=300, scale=10) + along('il_hjolabatur', (END - 180, 'left', 16), clear=4) + at('il_varda', (9000, 'right', 9), (16800, 'left', 9), clear=2) + IS.parked(R, [(LAG + 220, 'right'), (LAG + 250, 'right'), (FJA, 'left')]); return S


# ---------------------------------------------------------------------------------- East Africa
def rift(rid, title, where, desc, seed, sights, **o):
    return land(rid, 'swartberg', title, f'{where}, Kenya', desc, seed, sights, KE, 'savanna', ['afrika'], 'riftvalley', o.pop('bands', None) or [{'mix': {'umbrellathorn': .5, 'fevertree': .25, 'euphorbia': .25}}], {'umbrellathorn': .5, 'fevertree': .5}, o.pop('sun', (22, 86)), 'karoo', markings='fr', palette={'grass': '#a5904e', 'meadow': '#b09a56', 'rock': '#97705a', 'cliff': '#8a6450', 'cutRock': '#a0644a', 'sand': '#b8946a', 'forest': '#5f6e34', 'canopy': '#546230', 'shrub': '#7a7a42'}, **o)


def hellsgate():
    FIS, CEN = 990, 7670
    S, END, FIN, R = rift('hellsgate', 'Hell’s Gate', 'Nakuru', 'The only national park in Kenya you can ride through, on dirt, with zebra on the road. In at Elsa Gate past Fischer’s Tower and between walls of red columns, to the mouth of the gorge; then the Buffalo Circuit climbs hard to the rim with steam drifting off the hill, and drops you back among the gazelles.', 32050,
        [sight('Fischer’s Tower', -.8620, 36.3610, heightM=25, wideM=20), sight('The red walls', -.8720, 36.3450, 2050, 1500), sight('Central Tower', -.8890, 36.3270, heightM=40, wideM=40)], forest=.10, preview=2600, tune={'sun': '#ffe0b0', 'horizon': '#ecdcc4'})
    S['sound'] = {'note': 'zebra barking, hoopoes, tyres on dirt, steam from the wells', 'base': {'woods': .1, 'open': .45}}; climbs(S, ('Buffalo Circuit', 9800, 14400)); zones(S, (0, END, {'surface': 'gravel', 'tone': 1.2, 'warm': .35, 'pavedM': 5, 'edges': False, 'centre': 0}))
    race(S, KE, FIN, END, 32050, ['HELL’S GATE', 'NAIVASHA'], [(14200, 'Buffalo Circuit')], 'Elsa Gate', 'Elsa Gate', (CEN, 'Central Tower')); signs(S, KE, END, 'Rift Valley Gravel', 'Elsa Gate', 'Elsa Gate', 1947); S['homes']['map'] = False
    S['place'] += over('af_lango', 240) + at('af_fischer', (FIS, 'left', 60), clear=20) + at('af_kati', (CEN, 'left', 110), clear=26) + at('af_genge', *[(m, sd, l) for m, sd, l in ((2300, 'left', 150), (2360, 'left', 152), (3400, 'right', 160), (4300, 'left', 170), (5600, 'right', 150))], clear=30) + along('af_mvuke', *[(m, 'right', 26) for m in range(12600, 13500, 30)], clear=3) + at('af_kisima', (12300, 'right', 40), (13700, 'left', 60), clear=10) + at('af_kichuguu', *[(m, sd, 12) for m, sd in ((1700, 'right'), (6300, 'left'), (10400, 'right'), (18200, 'left'), (20600, 'right'))], clear=3) + at('af_kilele', (14300, 'left', 14), clear=8); S['viewLanes'] = open_view((13800, 14800, 80)); return S


def iten():
    TAM, VIEW = 15030, 24660
    S, END, FIN, R = rift('iten', 'Iten', 'Elgeyo-Marakwet', 'Out of the bottom of the Rift Valley to the town where half the world’s fastest runners live. It starts in thorn scrub and dry heat by the Kerio, climbs in long ramps through Tambach’s maize terraces, and hangs along the escarpment with nothing on the right but air, up to the arch at Iten, 2,350 metres, thin blue sky and red-dirt running paths.', 32051,
        [sight('The Kerio Valley', .6200, 35.6200, 1200, 6000), sight('The escarpment', .6600, 35.5200, 2300, 2000)], bands=[{'maxM': 1600, 'mix': {'umbrellathorn': .7, 'euphorbia': .3}}, {'maxM': 2050, 'mix': {'umbrellathorn': .3, 'eucalipto': .4, 'euphorbia': .1, 'fevertree': .2}}, {'mix': {'eucalipto': .6, 'pino': .4}}], forest=.4, preview=22500)
    S['packs'] += ['andes']; S['sound'] = {'note': 'heat and crickets, a matatu’s horn, school at break, footsteps of thirty runners', 'base': {'woods': .2, 'open': .35}}; climbs(S, ('Kerio to Iten', 1500, END - 60)); rail(S, 6000, END - 1500)
    zones(S, (0, END, {'surface': 'patched', 'tone': 1.14, 'warm': .16, 'pavedM': 6.2, 'edges': False, 'centre': .7, 'patches': .4})); race(S, KE, FIN, END, 32051, ['ITEN', 'HOME OF CHAMPIONS', 'KERIO'], [(TAM, 'Tambach'), (END - 60, 'Iten')], 'Kerio Valley', 'Iten', (TAM, 'Tambach'), (VIEW, 'The view point')); signs(S, KE, END, 'Rift Valley Tour', 'Kerio Valley', 'Iten', 2353, (TAM - 200, 'Tambach'), (END - 600, 'Iten'))
    S['homes']['villages'] = [{'fromM': a, 'toM': b, 'setbackM': 10} for a, b in ((200, 520), (TAM - 300, TAM + 400), (19800, 20300), (END - 900, END - 200))]; S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': 'left', 'offM': [10, 50], 'asset': ['fm_mais', 'fm_platanos']} for a, b in ((TAM + 600, TAM + 2200), (20600, 22000))]
    S['place'] += over('af_tao', END - 340) + at('af_kilele', (VIEW, 'right', 13), clear=8) + along('af_boda', (TAM, 'right', 6), (TAM + 60, 'left', 6), (END - 500, 'right', 6), (8300, 'right', 6), clear=2) + at('af_tangi', (TAM + 200, 'left', 26), (END - 700, 'left', 30), clear=6) + at('af_kichuguu', (2600, 'left', 10), (4900, 'right', 10), clear=3) + KE.parked(R, [(TAM + 90, 'left'), (VIEW + 40, 'right'), (END - 560, 'left')]); S['viewLanes'] = open_view((VIEW - 400, VIEW + 200, 90), (17500, 18200, 70)); return S


def kigali():
    GOLF, COB, CEND = 3020, 12180, 12880
    S, END, FIN, R = land('kigali', 'letras', 'Kigali', 'Kigali, Rwanda', 'The circuit of the first World Championships in Africa. Away under the coloured dome of the Convention Centre, round the green valley of Nyarutarama and up past the golf course, through clean tree-lined avenues, and then the one everyone came for: the cobbles of Kimihurura, rough, uneven and lined ten deep. Two laps.', 32052,
        [sight('The Convention Centre', -1.9542, 30.0930, heightM=40, wideM=70), sight('The hills of Kigali', -1.9600, 30.0600, 1600, 2500)], RW, None, ['afrika'], 'kigali', [{'mix': {'eucalipto': .5, 'guamo': .2, 'platano': .3}}], {'guamo': .4, 'gualanday': .3, 'eucalipto': .3}, (40, 92), 'manga', forest=.4, markings='fr', palette={'grass': '#6f8a44', 'meadow': '#7f9650', 'rock': '#9a5a40', 'cliff': '#94543c', 'cutRock': '#a85a3c', 'sand': '#b06a48'}, preview=COB)
    S['packs'] = ['cordillera', 'andes']; S['sound'] = {'note': 'drums, vuvuzelas, moto-taxis held at the barriers, a hundred thousand people', 'base': {'woods': .15, 'open': .3}}; climbs(S, ('Côte de Kacyiru', 6000, 7500)); S['places'].update(buildingsM=600)
    zones(S, (0, COB, {'surface': 'fresh', 'tone': 1.02, 'pavedM': 8, 'edges': True, 'centre': 1}), (COB, CEND, {'surface': 'cobble', 'tone': 1.0, 'warm': .12, 'pavedM': 6, 'edges': False, 'centre': 0}), (CEND, END, {'surface': 'fresh', 'tone': 1.02, 'pavedM': 8, 'edges': True, 'centre': 1})); S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.2, 'frontM': 24, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, END - 60]], 'forecourts': []}
    race(S, RW, FIN, END, 32052, ['KIGALI', 'KIMIHURURA', 'AMAHORO'], [(7500, 'Kacyiru'), (CEND, 'Kimihurura')], 'Kigali', 'Kigali', (GOLF, 'Kigali Golf'), (6500, 'Kacyiru'), (COB + 160, 'Kimihurura'), (COB + 320, 'Kimihurura'), (COB + 480, 'Kimihurura'), (CEND - 60, 'Kimihurura')); signs(S, RW, END, 'Grand Prix Kigali', 'Kigali', 'Kigali', 1494, (COB - 200, 'Kimihurura')); S['treeRows'] = [row(200, 2200, 6.8, 'both', ('gualanday0', 'guamo0'), 24), row(3600, 10400, 6.8, 'both', ('guamo0', 'guamo1'), 28)]
    S['place'] += [put('af_kuba', END - 420, 'right', 90, clearM=36)] + at('af_uruziga', (END - 60, 'left', 30), clear=14) + at('af_bendera', (300, 'right', 12), (END - 240, 'left', 12), clear=4) + along('af_boda', *[(m, sd, 6.4) for m, sd in ((900, 'right'), (4100, 'left'), (5600, 'right'), (8700, 'left'), (10500, 'right'))], clear=2) + RW.parked(R, [(1500, 'right'), (6200, 'left'), (9300, 'right')]); return S


# ---------------------------------------------------------------------------------- California, Brazil
def giants():
    MIR, MYE, WEO, FOU, RED = 6180, 13350, 21710, 25730, 32280
    S, END, FIN, R = land('giants', 'transfagarasan', 'Avenue of the Giants', 'California, United States', 'Nothing here is hard, and nobody hurries. The old Redwood Highway along the Eel River, between trees that were standing when Rome fell: trunks wider than the road, a green roof ninety metres up, sunbeams coming down through the mist in columns. Tiny lumber towns, a tree you can ride a bike inside, and ferns up to the bars.', 32060,
        [sight('Founders Grove', 40.3520, -123.9250, heightM=100, wideM=300)], US, 'grove', ['redwoods'], 'redwoodtown', [{'mix': {'giantredwood': .6, 'fag': .08}}], {'giantredwood': .4, 'fag': .6}, (34, 128), 'atlantic', forest=1.0, markings='us', palette={'grass': '#5f7a3a', 'meadow': '#6c8642', 'forest': '#2c4a28', 'canopy': '#274224', 'rock': '#77706a', 'cutRock': '#7a5c46'}, tune={'sun': '#fff0cc', 'horizon': '#dfe6dc'}, preview=FOU)
    S['vegetation'].update(treeScale=[.75, 1.2], windows={'everyM': 2600, 'lengthM': 120, 'reachM': 160, 'keep': .3}, edge={'mownM': 3.6, 'shrubM': 6}); S['atmosphere'].update(fogNearM=900, fogFarM=16000, haze=.4); S['sky'] = {'shafts': 1, 'flare': 1}; S['sound'] = {'note': 'hush; a varied thrush, needles under the tyres, the Eel over its stones', 'base': {'woods': .6, 'open': .1}}
    climbs(S); zones(S, (0, END, {'surface': 'worn', 'tone': .98, 'pavedM': 6.2, 'edges': True, 'centre': 1, 'patches': .3})); race(S, US, FIN, END, 32060, ['BIG TREES', 'HUMBOLDT', 'AVENUE'], [(29500, 'Dyerville')], 'Phillipsville', 'Pepperwood', (MYE, 'Myers Flat'), (WEO, 'Weott'), (FOU, 'Founders Grove'), (RED, 'Redcrest')); signs(S, US, END, 'Avenue of the Giants', 'Phillipsville', 'Pepperwood', 33, (MYE - 200, 'Myers Flat'), (WEO - 200, 'Weott'), (RED - 200, 'Redcrest'))
    S['homes']['villages'] = [{'fromM': a, 'toM': b, 'setbackM': 13} for a, b in ((120, 420), (MYE - 260, MYE + 200), (WEO - 200, WEO + 200), (RED - 200, RED + 220))]
    S['place'] += at('rw_hoehle', *[(m, sd, 11) for m, sd in ((4300, 'left'), (10900, 'right'), (18800, 'left'), (29900, 'right'))], clear=9) + at('rw_tor', (MYE + 420, 'left', 16), clear=10) + along('rw_stamm', (FOU + 60, 'right', 22), (16400, 'left', 20), clear=8) + at('rw_wurzel', (FOU + 100, 'right', 22), (16440, 'left', 20), clear=6) + at('rw_stumpf', (8000, 'right', 12), (24200, 'left', 12), (35200, 'right', 12), clear=5) + at('rw_steg', (FOU - 60, 'right', 26), clear=12) + at('rw_baer', (WEO + 60, 'right', 9), (RED + 50, 'left', 9), clear=3) + at('rw_schild', (700, 'right', 7), (FOU - 260, 'right', 7), clear=3) + at('rw_scheibe', (WEO + 100, 'right', 14), clear=4) + along('rw_laster', (RED + 120, 'right', 8), clear=5) + at('rw_picknick', (FOU - 120, 'left', 12), (12000, 'left', 12), clear=4) + US.parked(R, [(FOU - 30, 'left'), (FOU, 'left'), (MYE + 60, 'right')]); return S


BRA = {'grass': '#6a8a40', 'meadow': '#78964a', 'forest': '#2c5230', 'canopy': '#27482a', 'rock': '#7f7a72', 'cliff': '#79736c', 'cutRock': '#8a6650', 'sand': '#e0d2ae', 'water': '#2a7f8c', 'shallowWater': '#5fb0ac'}
def rio():
    ARP, POS, LEB, JB, HOR = 960, 2130, 3990, 6710, 8850
    S, END, FIN, R = land('rio', 'cartagena', 'Rio de Janeiro', 'Rio de Janeiro, Brazil', 'Beach, city, jungle, in under fourteen kilometres. Along the black-and-white waves of Copacabana’s pavement and round the rocks of Arpoador to Ipanema and Leblon, the Two Brothers straight ahead; past the Botanical Garden, and then the wall: up through Tijuca’s wet green forest at seventeen per cent to the Chinese pavilion, and all of Rio laid out below.', 32061,
        [sight('Dois Irmãos', -22.9890, -43.2440, 533, 900), sight('Corcovado', -22.9519, -43.2105, 710, 700), sight('Sugarloaf from the top', -22.9493, -43.1546, 396, 500), sight('Vista Chinesa', -22.9732, -43.2497, heightM=9, wideM=14)], BR, None, ['brasil'], 'rio', [{'maxM': 40, 'mix': {'cocotero': .4, 'almendro': .6}}, {'mix': {'guamo': .3, 'yarumo': .3, 'sarro': .15, 'platano': .1, 'guadua': .15}}], {'cocotero': .4, 'almendro': .6}, (26, 78), 'bocagrande', forest=.95, sea='left', lakes=True, rocks='gneiss', palette=BRA, tune={'sun': '#ffe2b0', 'horizon': '#e6e0cc'}, preview=2600)
    S['buildings'] = {'reachM': 6000, 'chunkM': 1500}; S['groundMesh'].pop('easeM', None); S['palette'].pop('beach', None); S['weather']['labels']['clear'] = 'Sunset over the sea'; S['life'] = {**S['life'], 'cows': [], 'gulls': 10}      # [cartagena treatment] (Rio was dressed from Cartagena as it was before: these stay Rio's own)
    S['sound'] = {'note': 'surf and a radio, footvolley, buses, then monkeys and water in the forest', 'base': {'woods': .4, 'open': .3}}; S['terrainBuild']['caps'] = [{'box': b, 'm': m} for b, m in (([-22.9890, -43.1925, -22.9640, -43.1740], 6), ([-22.9900, -43.2270, -22.9800, -43.1935], 6), ([-22.9800, -43.2290, -22.9668, -43.2020], 9))]; climbs(S, ('Vista Chinesa', HOR + 300, END - 40)); S['places'].update(buildingsM=600); rail(S, HOR + 800, END - 300, style=None, drop=2.5)
    zones(S, (0, LEB, {'surface': 'fresh', 'tone': 1.05, 'pavedM': 9, 'edges': True, 'centre': 1}), (LEB, HOR, {'surface': 'patched', 'tone': 1.08, 'pavedM': 8, 'edges': True}), (HOR, END, {'surface': 'worn', 'tone': 1.0, 'pavedM': 5.8, 'edges': True, 'centre': .8, 'patches': .3})); S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.4, 'frontM': 24, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[LEB, HOR]], 'forecourts': []}
    race(S, BR, FIN, END, 32061, ['RIO ♥', 'COPACABANA', 'IPANEMA', 'TIJUCA'], [(END - 60, 'Vista Chinesa')], 'Copacabana', 'Vista Chinesa', (ARP, 'Arpoador'), (POS, 'Ipanema'), (LEB, 'Leblon'), (HOR, 'Horto')); signs(S, BR, END, 'Volta do Rio', 'Copacabana', 'Vista Chinesa', 413, (POS, 'Ipanema'), (LEB - 400, 'Leblon'), (JB, 'Jardim Botânico')); S['treeRows'] = [row(60, LEB, 8.4, 'left', ('cocotero0', 'cocotero1'), 22)]
    S['place'] += along('bz_calcadao', *[(m, 'left', 7.2) for m in range(12, 840, 12)], clear=1, keep=True) + at('bz_quiosque', *[(m, 'left', 16) for m in (180, 560, 1750, 2400, 3100, 3700)], clear=7) + at('bz_guardasol', *[(m, 'left', 34) for m in range(120, 3900, 190)], clear=3) + at('bz_posto', *[(m, 'left', 22) for m in (380, 1980, 2900, 3600)], clear=4) + at('bz_rede', (480, 'left', 44), (2200, 'left', 46), (3300, 'left', 44), clear=8) + at('bz_poste', *[(m, 'right', 7) for m in range(60, LEB, 60)], clear=0) + [put('bz_vista', FIN + 20, 'left', 20, clearM=14)] + along('bz_onibus', (1300, 'right', 8), (5400, 'right', 7.5), (7600, 'right', 7.5), clear=4) + at('bz_acucar', (40, 'left', 3400), clear=400, scale=10, rot=90) + BR.parked(R, [(2700, 'right'), (6100, 'right')]); S['viewLanes'] = open_view((END - 500, END, 90)); return S


def rastro():
    FOOT = 16300
    S, END, FIN, R = land('rastro', 'letras', 'Serra do Rio do Rastro', 'Santa Catarina, Brazil', 'Two hundred and fifty bends in twenty-four kilometres, and most of them in the last seven. Out of the coal town of Lauro Müller through banana gardens and wooden Italian farmhouses, until the valley closes and the road goes straight at a green wall and folds itself up it, concrete, lamplit, one hairpin stacked on the next, to a lookout among araucaria pines at 1,420 metres.', 32062,
        [sight('The wall of the Serra', -28.3920, -49.5420, 1400, 1500)], BR, 'mata', ['brasil'], 'santacatarina', [{'maxM': 900, 'mix': {'yarumo': .3, 'sarro': .25, 'guamo': .25, 'platano': .2}}, {'maxM': 1300, 'mix': {'sarro': .3, 'guamo': .4, 'araucaria': .3}}, {'mix': {'araucaria': .85, 'encenillo': .15}}], {'platano': .4, 'guamo': .6}, (36, 70), 'salento', forest=.95, rocks='volcanic', palette=BRA, preview=FOOT + 3600)
    S['sound'] = {'note': 'a sawmill, trucks grinding up in first, water falling off the wall, a toucan', 'base': {'woods': .5, 'open': .2}}; climbs(S, ('Serra do Rio do Rastro', FOOT, END - 60)); S['roadAlign']['turns'].update(minRadiusM=8.5, maxShiftM=7)
    zones(S, (0, FOOT, {'surface': 'worn', 'tone': 1.05, 'pavedM': 6.8, 'edges': True, 'centre': 1}), (FOOT, END, {'surface': 'worn', 'tone': 1.42, 'warm': .02, 'pavedM': 6.4, 'edges': True, 'centre': 1, 'patches': .05})); rail(S, FOOT, END - 200, style=None, drop=2, stones=['#b8b6b0', '#c2c0ba', '#aeaca6']); S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .8, 'color': '#b8b6b0'}
    race(S, BR, FIN, END, 32062, ['SERRA!', 'RASTRO', 'CATARINA'], [(FOOT, 'Pé da Serra'), (END - 60, 'Mirante')], 'Lauro Müller', 'Mirante da Serra', (FOOT, 'Pé da Serra')); signs(S, BR, END, 'Desafio da Serra', 'Lauro Müller', 'Mirante da Serra', 1420, (FOOT - 200, 'Serra do Rio do Rastro'))
    S['homes']['villages'] = [{'fromM': a, 'toM': b, 'setbackM': 11} for a, b in ((150, 700), (5200, 5700), (10800, 11200))]; S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': [10, 50], 'asset': ['fm_platanos', 'fm_mais']} for a, b in ((1400, 4600), (7000, 9800)) for sd in ('left', 'right')]
    S['place'] += at('bz_poste', *[(m, 'left', 5) for m in range(FOOT + 40, END - 100, 45)], clear=0) + at('bz_mirante', (END - 20, 'right', 22), clear=14) + at('bz_paredao', (FOOT + 900, 'left', 26), (FOOT + 2700, 'left', 26), clear=20) + at('bz_placa', (1000, 'right', 7), (FOOT - 400, 'right', 7), clear=3) + along('bz_caminhao', (8200, 'right', 7), (FOOT - 200, 'right', 8), clear=5) + BR.parked(R, [(5400, 'right'), (END - 200, 'right'), (END - 230, 'right')]); S['viewLanes'] = open_view((FOOT + 3000, END, 60)); return S


# ---------------------------------------------------------------------------------- Britain
def moor(rid, title, where, desc, seed, sights, homes, sun, **o):
    S, END, FIN, R = land(rid, 'snaefell', title, f'{where}, Britain', desc, seed, sights, GB, 'isles', ['britain'], homes, o.pop('bands', None) or [{'maxM': 330, 'mix': {'hawthorn': .35, 'ash': .3, 'rowan': .2, 'beech': .15}}, {'mix': {'rowan': .6, 'hawthorn': .4}}], {'ash': .5, 'rowan': .2, 'beech': .3}, sun, 'manx', forest=o.pop('forest', .22), markings='fr', palette=o.pop('palette', None) or {'grass': '#76874a', 'meadow': '#83924f', 'rock': '#8d8878', 'cliff': '#878272', 'forest': '#4a6334', 'canopy': '#41582e', 'shrub': '#7a7448'}, **o); S['vegetation']['bareAboveM'] = 430; S['vegetation']['bareKeep'] = .04; return S, END, FIN, R


def buttertubs():
    HAR, BUT, THW, MUK, GUN, LOW = 2330, 8070, 10600, 12510, 17170, 20770
    S, END, FIN, R = moor('buttertubs', 'Buttertubs', 'Yorkshire', 'The pass that stopped a nation in 2014. Out of Hawes between drystone walls and field barns, up past Hardraw onto the open fell, steep, then steeper, then a false flat along the edge of the drop to the Buttertubs, deep fluted holes in the limestone. A wild descent to Thwaite, and twenty kilometres of Swaledale, the prettiest valley in England, down to Reeth’s green.', 32070,
        [sight('Lovely Seat', 54.3480, -2.1880, 675, 1500), sight('Swaledale', 54.3780, -2.1000, 450, 1800)], 'dales', (40, 160), rocks='karst', preview=6600)
    S['sound'] = {'note': 'lambs and curlews, a beck under the wall, wind in the wire', 'base': {'woods': .15, 'open': .45}}; climbs(S, ('Buttertubs', 2300, 7000)); zones(S, (0, END, {'surface': 'patched', 'tone': 1.04, 'pavedM': 5.8, 'edges': False, 'centre': .6, 'patches': .4})); rail(S, 6800, 9800, drop=6)
    race(S, GB, FIN, END, 32070, ['YORKSHIRE', 'BUTTERTUBS', 'EY UP'], [(7000, 'Buttertubs')], 'Hawes', 'Reeth', (HAR, 'Hardraw'), (6700, 'Buttertubs'), (MUK, 'Muker'), (GUN, 'Gunnerside')); signs(S, GB, END, 'Tour of the Dales', 'Hawes', 'Reeth', 204, (THW - 150, 'Thwaite'), (MUK - 150, 'Muker'), (GUN - 150, 'Gunnerside'))
    S['homes']['villages'] = [{'fromM': a, 'toM': b, 'setbackM': 7} for a, b in ((40, 420), (HAR - 160, HAR + 160), (THW - 100, THW + 200), (MUK - 160, MUK + 240), (GUN - 140, GUN + 220), (LOW - 120, LOW + 140), (END - 500, END - 160))]; S['homes']['place'] = [{'asset': 'ds_laithe', 'atM': m, 'side': sd, 'offM': o} for m, sd, o in ((900, 'left', 40), (1500, 'right', 60), (3100, 'left', 50), (11300, 'right', 50), (13400, 'left', 40), (14200, 'right', 60), (15300, 'left', 44), (16100, 'right', 50), (18400, 'left', 40), (19500, 'right', 55), (22200, 'left', 44), (24100, 'right', 50))]
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': [7, 60], 'asset': ['fm_muro'], 'crop': .95} for a, b in ((500, 4200), (10900, 12200), (12900, 17000), (17500, 20600), (21000, 26000)) for sd in ('left', 'right')]
    S['place'] += at('gb_buttertubs', (BUT, 'right', 15), (BUT + 60, 'left', 16), clear=12) + over('gb_grid', 5050, 3) + over('gb_grid', 9900, 3) + at('gb_finger', (560, 'right', 5.5), (THW + 260, 'left', 5.5), clear=1) + at('gb_phone', (MUK + 60, 'right', 6), (HAR + 60, 'left', 6), clear=1) + at('gb_postbox', (GUN + 60, 'right', 5.5), clear=1) + at('gb_snowpole', *[(m, 'left', 4.4) for m in range(5200, 9800, 200)], clear=0) + at('gb_trig', (7100, 'left', 60), clear=3) + at('gb_fold', (6000, 'right', 50), clear=14) + at('gb_stile', (4300, 'right', 7), clear=3) + GB.parked(R, [(BUT - 60, 'right'), (MUK + 120, 'left')]); return S


def hardknott():
    LIT, WRY, COC, HAR, FORT = 7650, 12470, 15860, 17520, 18600
    S, END, FIN, R = moor('hardknott', 'Hardknott', 'Cumbria', 'The steepest road in England, and it saves it for when you are tired. From Ambleside by oakwoods and slate walls into Little Langdale, over the Wrynose, down to the lonely farm at Cockley Beck; then Hardknott, a strip of patched tarmac thrown up the fellside at twenty-five per cent and more. A Roman fort on the far side, and Eskdale all the way to Boot.', 32071,
        [sight('Hardknott', 54.4040, -3.1800, 549, 900), sight('The Scafells', 54.4540, -3.2120, 978, 2500), sight('The fort', 54.4030, -3.2050, heightM=3, wideM=110, minDeg=1)], 'lakeland', (30, 215), rocks='volcanic', preview=HAR - 500, bands=[{'maxM': 260, 'mix': {'oak': .45, 'ash': .2, 'rowan': .15, 'beech': .2}}, {'mix': {'rowan': .7, 'hawthorn': .3}}], forest=.4)
    S['sound'] = {'note': 'becks everywhere, a raven, Herdwicks, rain in the bracken', 'base': {'woods': .25, 'open': .4}}; climbs(S, ('Wrynose', 9600, WRY), ('Hardknott', 16100, HAR)); zones(S, (0, LIT, {'surface': 'worn', 'tone': 1.0, 'pavedM': 5.6, 'edges': False, 'centre': .5, 'patches': .3}), (LIT, END, {'surface': 'patched', 'tone': 1.0, 'pavedM': 4.4, 'edges': False, 'centre': 0, 'patches': .6}))
    race(S, GB, FIN, END, 32071, ['HARDKNOTT', '30%', 'FRED WHO?', 'DIG IN'], [(WRY, 'Wrynose'), (HAR, 'Hardknott')], 'Ambleside', 'Boot', (WRY, 'Wrynose'), (16900, 'Hardknott'), (HAR, 'Hardknott')); signs(S, GB, END, 'Lakeland Monster', 'Ambleside', 'Boot', 53, (LIT - 200, 'Little Langdale'), (WRY - 150, 'Wrynose Pass 393 m'), (HAR - 120, 'Hardknott Pass 393 m'))
    S['homes']['villages'] = [{'fromM': 40, 'toM': 500, 'setbackM': 7}, {'fromM': LIT - 200, 'toM': LIT + 200, 'setbackM': 8}, {'fromM': END - 450, 'toM': END - 120, 'setbackM': 8}]; S['homes']['place'] = [{'asset': 'lk_farm', 'atM': COC, 'side': 'left', 'offM': 26}, {'asset': 'lk_bankbarn', 'atM': COC + 40, 'side': 'left', 'offM': 40}, {'asset': 'lk_inn', 'atM': END - 700, 'side': 'right', 'offM': 18}]
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': [7, 55], 'asset': ['fm_muro'], 'crop': .95} for a, b in ((4200, 7300), (20200, 23000)) for sd in ('left', 'right')]
    S['terrainBuild']['levels'] = [[54.40322, -3.20362, 244, 106, 60, 255]]
    S['place'] += [put('gb_fort', 18780, 'right', 155, clearM=66)] + at('gb_packhorse', (COC + 120, 'left', 22), clear=8) + over('gb_grid', 9400, 3) + over('gb_grid', 19400, 3) + at('gb_finger', (3600, 'right', 5.2), (COC - 40, 'right', 5.2), clear=1) + at('gb_phone', (LIT + 80, 'right', 5.6), (END - 300, 'left', 5.6), clear=1) + at('gb_fold', (COC - 500, 'right', 44), clear=14) + at('gb_passing', *[(m, 'left', 4) for m in range(10000, 19000, 700)], clear=0) + along('gb_kerb', *[(HAR + 100 + 6 * k, 'left', 3.6) for k in range(14)], clear=0) + GB.parked(R, [(WRY + 30, 'right'), (COC + 80, 'right')], lat=5.2); S['viewLanes'] = open_view((15000, HAR + 900, 60)); return S


def bealach():
    TOR, HP, SUM = 300, 10530, 11220
    S, END, FIN, R = moor('bealach', 'Bealach na Bà', 'Highland', 'The Pass of the Cattle, and the nearest thing Britain has to an Alp. From the sea loch at Kishorn into a great amphitheatre of red sandstone terraces; a long straight ramp under the cliffs, getting steeper, then four real hairpins at the top of the corrie and out onto a stony plateau with Skye across the water. All of it down again, fast, to the white cottages of Applecross.', 32072,
        [sight('Sgùrr a’ Chaorachain', 57.4210, -5.6650, 792, 1200), sight('Skye', 57.3000, -6.1500, 900, 9000)], 'highland', (22, 236), rocks='bedded', sea='left', lakes=True, preview=8600, forest=.10, bands=[{'maxM': 160, 'mix': {'rowan': .5, 'hawthorn': .2, 'ash': .3}}, {'mix': {'rowan': 1}}],
        palette={'grass': '#7c7a48', 'meadow': '#86824e', 'rock': '#80685c', 'cliff': '#7a6256', 'cutRock': '#80685a', 'forest': '#4f6636', 'canopy': '#465a30', 'shrub': '#7a6f48'})
    S['sound'] = {'note': 'an eagle’s wings, wind, stags in the corrie, oystercatchers on the shore', 'base': {'woods': .05, 'open': .5}}; climbs(S, ('Bealach na Bà', 1500, SUM)); zones(S, (0, END, {'surface': 'patched', 'tone': 1.02, 'pavedM': 4.4, 'edges': False, 'centre': 0, 'patches': .5})); rail(S, 8000, SUM, drop=4)
    race(S, GB, FIN, END, 32072, ['BEALACH', 'ALBA', 'APPLECROSS'], [(SUM, 'Bealach na Bà')], 'Kishorn', 'Applecross', (HP, 'The hairpins'), (SUM, 'The summit')); signs(S, GB, END, 'Tour of the Isles', 'Loch Kishorn', 'Applecross', 5, (SUM - 120, 'Bealach na Bà 626 m'), (END - 500, 'Applecross')); S['homes']['villages'] = [{'fromM': 60, 'toM': 320, 'setbackM': 10}, {'fromM': END - 520, 'toM': END - 120, 'setbackM': 8}]
    S['place'] += at('gb_buttress', (8200, 'right', 170), (9100, 'right', 190), clear=40, scale=2) + at('gb_passing', *[(m, ('left', 'right')[k % 2], 4) for k, m in enumerate(range(700, END - 500, 600))], clear=0) + along('gb_kerb', *[(HP - 60 + 6 * k, 'left', 3.6) for k in range(20)], clear=0) + at('gb_toposcope', (SUM + 60, 'left', 10), clear=3) + at('gb_boat', (END - 60, 'left', 26), (200, 'left', 30), clear=4) + at('gb_phone', (END - 360, 'right', 5.6), clear=1) + at('gb_snowpole', *[(m, 'right', 3.8) for m in range(9800, 13000, 200)], clear=0) + over('gb_grid', 1500, 3) + GB.parked(R, [(SUM + 40, 'right'), (SUM + 70, 'right')], lat=5.2); S['viewLanes'] = open_view((6000, 14000, 80)); return S


def london():
    ARCH, NEL, HG, BB, WH, NEE, MON, TOW, TRI = 10400, 10290, 1260, 1780, 2130, 2710, 5200, 5900, 5870
    S, END, FIN, R = land('london', 'flanders', 'London', 'London, Britain', 'Summer evening, roads closed, and the whole postcard on both sides. Down the Mall’s red tarmac under the flags, through Admiralty Arch, past Horse Guards to Big Ben, and a long fast run along the Thames with the wheel across the water, St Paul’s over the roofs and the City’s glass going gold. Round the Tower and Tower Bridge, and back to sprint at the Palace. Two laps.', 32073,
        [sight('Big Ben', 51.5007, -.1246, heightM=96, wideM=14), sight('Buckingham Palace', 51.5014, -.1419, heightM=24, wideM=108), sight('St Paul’s', 51.5138, -.0984, heightM=111, wideM=60), sight('Tower Bridge', 51.5055, -.0754, heightM=65, wideM=240)], GB, None, ['london', 'britain'], 'london', [{'mix': {'ash': .5, 'fieldmaple': .5}}], {'ash': .5, 'fieldmaple': .5}, (15, 284), 'haussmann', light='golden', forest=.3, lakes=True, palette={'grass': '#6f8c44', 'meadow': '#7c984c', 'water': '#5a665c', 'shallowWater': '#6c7668'}, tune={'sun': '#ffd8a0', 'horizon': '#f0d8b8', 'top': '#4a7cb8', 'exposure': 1.14}, stone='#a8a49c', preview=1500)
    S['sound'] = {'note': 'Big Ben, gulls, a crowd six deep, a brass band by the Horse Guards', 'base': {'woods': .1, 'open': .3}}; climbs(S); S['places'].update(buildingsM=900); S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 3, 'frontM': 28, 'reachM': 700, 'streetsM': 44, 'maxGrade': .3, 'zones': [[0, END - 60]], 'forecourts': []}
    zones(S, (0, 640, {'surface': 'fresh', 'tone': 1.05, 'warm': .55, 'pavedM': 11, 'edges': True, 'centre': 0}), (640, ARCH, {'surface': 'fresh', 'tone': 1.0, 'pavedM': 9, 'edges': True, 'centre': 1}), (ARCH, END, {'surface': 'fresh', 'tone': 1.05, 'warm': .55, 'pavedM': 11, 'edges': True, 'centre': 0}))
    race(S, GB, FIN, END, 32073, ['LONDON', 'THE MALL', 'BIG BEN'], [(TOW, 'The Tower')], 'The Mall', 'The Mall', (HG, 'Whitehall'), (BB, 'Westminster'), (NEE, 'The Embankment'), (MON, 'Monument'), (TOW, 'Tower Hill')); signs(S, GB, END, 'London Evening Classic', 'The Mall', 'The Mall', 6); S['treeRows'] = [row(40, 600, 9, 'both', ('ash0', 'fieldmaple0'), 18), row(BB + 260, 3900, 8.4, 'right', ('ash0', 'ash1'), 20)]; S['paving'] = [pave(0, END, 12, '#a8a49c')]
    X = lambda a, la, lo, rot, c, **o: pinned(a, la, lo, rot, clearM=c, **o)
    S['place'] += [X('ld_admiralty', 51.50672, -.12885, 225, 10, overRoad=True), X('ld_nelson', 51.50774, -.12795, 180, 12), X('ld_clock', 51.50073, -.12458, 0, 10), X('ld_parliament', 51.49945, -.12440, 90, 60), X('ld_wheel', 51.50332, -.11955, 270, 30), X('ld_needle', 51.50852, -.12030, 150, 8), X('ld_stpauls', 51.51385, -.09935, 270, 50), X('ld_monument', 51.51014, -.08595, 0, 7), X('ld_whitetower', 51.50810, -.07600, 330, 50), X('ld_towerbridge', 51.50548, -.07535, 72, 60), X('ld_palace', 51.50125, -.14195, 60, 60), X('ld_memorial', 51.50186, -.14063, 60, 18), X('ld_city1', 51.5145, -.0800, 20, 24), X('ld_city2', 51.5155, -.0825, 0, 24), X('ld_city3', 51.5138, -.0790, 0, 24), X('ld_city4', 51.5125, -.0835, 10, 24), X('ld_city1', 51.5045, -.0865, 45, 24, scale=1.3)]
    S['places']['none'] = [[la, lo, r] for la, lo, r in ((51.50073, -.12458, 14), (51.49945, -.12440, 80), (51.50672, -.12885, 34), (51.5135, -.0985, 85), (51.51014, -.08595, 8), (51.5081, -.0760, 40), (51.50125, -.14195, 80), (51.50774, -.12795, 10), (51.5145, -.0800, 30), (51.5155, -.0825, 30), (51.5138, -.0790, 30), (51.5125, -.0835, 30), (51.510026, -0.078953, 12), (51.509167, -0.078387, 12), (51.509612, -0.078035, 12), (51.509563, -0.077636, 12), (51.509723, -0.077672, 12))]
    S['place'] += along('ld_flag', *[(m, sd, 8) for m in range(60, 620, 36) for sd in ('left', 'right')], clear=0) + at('ld_lamp', *[(m, 'right', 7) for m in range(BB + 240, 4000, 36)], clear=0) + along('ld_redbus', (HG - 200, 'left', 7.5), (3300, 'left', 7.5), (4700, 'left', 7), clear=4) + along('ld_blackcab', (HG + 160, 'left', 7), (2950, 'left', 7), (3900, 'left', 7), (5000, 'right', 7), clear=2) + at('gb_phone', (HG + 60, 'left', 7), (BB + 60, 'left', 8), clear=1) + at('gb_postbox', (HG + 90, 'left', 7), clear=1)
    # [london treatment, 23 Dec 2026] each part of the lap has a file of its own (tools/london/<part>.py: apply(S, api)), the light last
    import importlib
    api = dict(END=END, FIN=FIN, z=lambda a, b, **o: {'fromM': a, 'toM': b, **o}, it=lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}, put=put, at=at, pinned=pinned, R=random.Random(2012), ROOT=IT.ROOT if hasattr(IT, 'ROOT') else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    S['street'] = {'kit': 'models/london/street.json', 'kits': [], 'signals': False, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'items': [], 'movers': []}; S['streetPeople'] = {'seed': 12, 'zones': []}
    for part in ('ground', 'sights', 'life', 'light'): importlib.import_module(f'london.{part}').apply(S, api)
    return S


SCENES = {'patios': patios, 'teide': teide, 'masca': masca, 'timanfaya': timanfaya, 'lemmon': lemmon, 'windypoint': windypoint, 'ninhbinh': ninhbinh, 'haivan': haivan, 'mapileng': mapileng, 'hanoi': hanoi, 'vik': vik, 'dynjandi': dynjandi, 'jokulsarlon': jokulsarlon, 'hellsgate': hellsgate, 'iten': iten, 'kigali': kigali, 'giants': giants, 'rio': rio, 'rastro': rastro, 'buttertubs': buttertubs, 'hardknott': hardknott, 'bealach': bealach, 'london': london}
if __name__ == '__main__': IT.main(SCENES)
