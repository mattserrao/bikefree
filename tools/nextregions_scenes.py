#!/usr/bin/env python3
"""[new regions, 22 Dec 2026] The scenes of the next regions (Project doc claude/new-regions-plan-2026-12-22.md), one function a route, built for the new engine
and still good in Classic. House sets, landmarks, trees and land were made first: tools/sources/new-regions/README.md.

  patios   Alto de Patios   Bogotá, Colombia   from letras (the Cordillera's plants, light and road)

  python3 tools/build_park_routes.py <id>; BIKEFREE_RECORD=1 python3 tools/nextregions_scenes.py <id>; python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; python3 tools/new_region.py build <id>
Names of races are invented. Far land snow: patios 9000,9000"""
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
    S.pop('relief', None)      # (the grid is used as surveyed: tools/relief.py is not run on it)
    return S


SCENES = {'patios': patios}
if __name__ == '__main__': IT.main(SCENES)
