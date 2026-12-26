#!/usr/bin/env python3
"""[new regions 2, 22 Dec 2026] The scenes of two more roads, one function a route, built for the new engine and still good in Classic.

  nuwaraeliya   Tea Country   Central Province, Sri Lanka   from letras (green mountains, morning)
  kotor         Kotor         Bay of Kotor, Montenegro      from sacalobra (limestone over the sea)

  BIKEFREE_RECORD=1 python3 tools/wave2b_scenes.py <id>; python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; python3 tools/new_region.py build <id>
House sets: tools/blender/homes/homes_w2b.py · landmarks: tools/blender/nextregions/nextregions_w2b.py · tea: js/engine/land-kinds.js (TEA_GLSL)
Names of races are invented. Far land snow: nuwaraeliya 9000,9000 · kotor 9000,9000"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones
from region_kit import pinned

LK = region('lk', ['GO GO GO!', 'JAYAWEWA!', 'TEA TIME', 'ALMOST THERE', 'HILL COUNTRY ♥', 'KEEP CLIMBING'], ['#8d153a', '#eb7400', '#00534e', '#ffbe29', '#f2efe6'], [['v', '#00534e', '#eb7400', '#8d153a'], ['v', '#ffbe29', '#8d153a', '#00534e']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('te_tuktuk', 'te_tuktukb', 'te_tuktukg'), 'cordillera')
ME = region('me', ['IDEMO!', 'BRAVO!', 'JOŠ MALO', 'BOKA ♥', 'GORE!', 'AJDE AJDE'], ['#c40308', '#d3ae3b', '#1f4f7a', '#f2efe6'], [['v', '#c40308', '#d3ae3b', '#1f4f7a'], ['h', '#1f4f7a', '#f2efe6', '#1f4f7a']],
            {'finish': 'CILJ', 'flamme': 'POSLJEDNJI KM', 'km': 'JOŠ {n} KM', 'start': 'START'}, ('kt_car', 'it_utilitaria', 'it_vespa'), 'italia')


# ====================================================================================== Tea Country
def nuwaraeliya():
    BLUE, PAL, LAB, TOP, TOWN = 1710, 3410, 9450, 17692, 19480
    S, END, FIN, R = from_template('nuwaraeliya', 'letras', 'Tea Country', 'Central Province, Sri Lanka',
        'Up through the tea. From Ramboda, where white falls drop beside the road, bend after bend between clipped green bushes that follow every fold of the hills, silver oaks standing over them and pickers’ baskets by the road. '
        'Past the long white factory at Labookellie into the cloud forest at two thousand metres, then down to Nuwara Eliya: gables, hedges and a red-brick post office, a hill station in the morning mist.', 33001,
        [sight('Ramboda falls', *side_of('nuwaraeliya', 1540, 132), heightM=80, wideM=60, minDeg=4), sight('The tea factory at Labookellie', 7.02432, 80.71915, heightM=18, wideM=80, minDeg=4), sight('The post office', 6.9742, 80.7660, heightM=19, wideM=26, minDeg=3)], stone='#a89a8a', preview=LAB - 700, paved=6.8)
    S['kits'] = ['models/nextregions/tea.json', 'models/ascenso/kit.json']
    S['sound'] = {'note': 'water falling beside the road, bulbuls and a barbet in the oaks, a tuk-tuk’s two-stroke, voices from the tea; a bus horn before every bend', 'base': {'woods': .32, 'open': .34}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Early, mist in the valleys', 'clouds': 'Cloud on the tea', 'rain': 'Monsoon rain'}, 'mist': {'fromM': 15400, 'toM': 18300, 'rampM': 1500, 'fadeM': 900, 'amount': .5}}
    S['timeOfDay'] = 'morning'; S['lighting'].update(sun={'elev': 24, 'az': 96}); S['lighting']['tune'].update(elev=24, az=96, top='#4a86c4', horizon='#dfe6dc', sun='#ffe6bc', hemiSky='#eaeee6', hemiGround='#8a9a66', exposure=1.12); S['lighting'].pop('fine', None)
    S['snowLineM'] = 9000; S['treelineM'] = 5000; S['atmosphere'].update(fogNearM=2400, fogFarM=40000, haze=.34); S['vista']['haze'] = {'strength': .32, 'rangeM': 12000, 'falloffM': 1500, 'blue': .3}
    S['palette'].update(grass='#6f9440', meadow='#7fa24a', forest='#335c34', canopy='#2b5230', farmland='#86a83f', hay='#9aa65a', rock='#77726a', cliff='#66675a', turfNeutral=.3)
    S['osm'].update(corridorM=2600); S['places'].update(buildingsM=950, trimM=5.6, footprints=['osm'], landcoverCellM=20, recast=[{'from': [1], 'to': 12, 'toM': 15900, 'keep': .06, 'patchM': 210}, {'from': [13, 6, 5], 'to': 12, 'toM': 15900, 'keep': .22, 'patchM': 160, 'seed': 6}], none=[[7.04293, 80.697906, 40], [7.042322, 80.698435, 30], [7.024202, 80.719521, 40], [7.045758, 80.69666, 40], [6.976589, 80.76431, 7], [6.976469, 80.764848, 7]])      # (warehouses under the falls; the factory's own outline; two houses whose yard walls reached the finish straight)
    S['groundMesh'].update(fineCells=48)
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 35}}
    S['homes'] = {'set': 'teacountry', 'map': True, 'seed': 41}; S['frontRow'] = {'sets': []}; S['poles'] = {'side': 'left', 'spacingM': 48, 'lateralM': 6.8}; S.pop('mapLakes', None); S['terrainBuild'].update(mapLakes=True, minLakeHa=4, spotHeights=road_spots('nuwaraeliya', ((1200, 17700),), step=20), spotReachM=26)
    S['buildingKit']['styles'] = [{'preset': 'hillcountry', 'shops': .2}]; S.pop('oldTown', None)
    V = S['vegetation']; V.update(cover=['cespedon', 'pastocorto', 'helecho', 'cespedon', 'helecho'], forestDensity=.74, windows={**V['windows'], 'everyM': 430, 'lengthM': 260, 'keep': .3}); Z = V['zones']; Z.pop('high', None)
    Z['orchard'] = {'eucalipto': .93, 'guamo': .07}; Z['bands'] = [{'maxM': 1500, 'mix': {'guamo': .14, 'eucalipto': .5, 'platano': .12, 'guadua': .1, 'yarumo': .14}, 'wet': {'guadua': .4, 'sarro': .3, 'platano': .3}}, {'maxM': 1880, 'mix': {'eucalipto': .5, 'guamo': .3, 'encenillo': .2}, 'wet': {'sarro': .4, 'encenillo': .6}},
                  {'mix': {'encenillo': .66, 'roble': .22, 'sarro': .12}, 'wet': {'encenillo': .6, 'sarro': .4}}]
    Z['town'] = {'gualanday': .22, 'eucalipto': .28, 'guamo': .3, 'pino': .2}; Z['broadleaf'] = {'guamo': .1, 'encenillo': .2, 'eucalipto': .6, 'yarumo': .1}; Z['conifer'] = {'eucalipto': .5, 'pino': .5}; Z['alpine'] = {'encenillo': 1}
    S['suite']['treesNote'] = 'silver oaks over the tea (the engine’s own; eucalyptus in Classic), rain and cloud forest between the gardens, jacarandas and pines in the town'
    S['treeRows'] = [row(TOWN + 120, END - 200, 8.2, 'both', ('pino0', 'gualanday0'), 30)]
    S['rocks'] = {**S['rocks'], 'kind': 'gneiss', 'amount': .3, 'crags': .15}; S['scrub'] = {**S['scrub'], 'kinds': {'bush': 2, 'bracken': 4}, 'perHa': 90}
    S['road']['markings'] = 'fr'; S['life']['name'] = 'Nuwara Eliya'; S['life'].pop('cows', None); S['life'].pop('birds', None)
    zones(S, (0, 700, {'surface': 'patched', 'tone': 1.1}), (700, TOWN, {'surface': 'worn', 'tone': 1.14, 'patches': .25}), (TOWN, END, {'surface': 'fresh', 'tone': 1.08, 'pavedM': 8, 'edges': True}))
    climbs(S, ('Ramboda Pass', 1000, TOP))
    S['mountainRoad'].update(guardwalls=[{'fromM': 900, 'toM': TOP - 300, 'dropM': 3.2, 'openAtBuildingsM': 12, 'segmentM': 6, 'stones': ['#a39c8c', '#928b7c', '#b0a896']}], waterfalls=[], culverts={'fromM': 600, 'toM': TOP, 'minDepthM': 3, 'maxCount': 18}); S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#9a9282', 'courses': True}
    S['raceDay'] = LK.race(FIN, END, [crowd(0, 200, .5, 2, .85, 'Ramboda'), crowd(PAL - 60, PAL + 60, .3, 1, .8, 'Palagolla'), crowd(LAB - 120, LAB + 120, .6, 2, .9, 'Labookellie'), crowd(TOP - 140, TOP + 40, .7, 2, .92, 'The top of the road'), crowd(FIN - 260, END, 1.2, 3, .96, 'Nuwara Eliya')],
                           ['RAMBODA', 'TWO LEAVES', 'AND A BUD', 'NUWARA ELIYA'], 33001, kom=[(TOP, 'The top of the road')])
    S['boards'] = boards(LK, ('info', 60, 'Tea Country Classic', (f'Nuwara Eliya {END / 1000:.1f} km',)), ('town', 120, 'Ramboda', ()), ('info', 1180, 'Ramboda Falls', ('300 m',)), ('town', PAL - 120, 'Palagolla', ()), ('info', 6000, 'Nuwara Eliya', ('14 km',)), ('info', LAB - 420, 'Labookellie', ('Tea factory', '400 m')), ('info', 12700, 'Nuwara Eliya', ('8 km',)),
                         ('col', TOP, 'The top of the road', 2012), ('town', TOWN - 60, 'Nuwara Eliya', ()))
    side = I.uphill('nuwaraeliya', .5); up = lambda m: side(m) or 'left'; dn = lambda m: {'right': 'left', 'left': 'right'}[up(m)]; P = S['place']
    # the great things
    P += [put('te_falls', m, sd, l, clearM=26, pinned=True, scale=k) for m, sd, l, k in FALLS_AT]
    P += [put('te_factory', LAB, 'right', 40, clearM=36, unlessBuilt=0, pinned=True), put('te_arch', LAB - 60, 'right', 9.5, facing='along', rot=0, clearM=5), put('te_factory2', 2920, 'right', 52, clearM=24, unlessBuilt=0), put('te_postoffice', FIN - 150, 'right', 27, clearM=18, unlessBuilt=0, pinned=True), put('te_lawn', FIN - 150, 'right', 12.5, clearM=7), put('te_lawn', FIN - 60, 'left', 13, clearM=7), put('te_lawn', FIN - 420, 'left', 13, clearM=7)]
    # by the road
    P += things('te_teashop', [(180, 'left', 8.5), (1180, 'right', 8.5), (PAL + 40, 'right', 8.5), (6340, 'left', 8.5), (LAB + 130, 'left', 8.5), (12480, 'left', 8.5), (TOP + 50, 'left', 9)], 4) + things('te_stall', [(300, 'right', 8), (4420, 'left', 8), (LAB + 170, 'left', 8), (11620, 'right', 8), (13980, 'left', 8), (18120, 'right', 8), (18180, 'right', 8), (18760, 'left', 8), (19260, 'right', 8)], 3)
    P += things('te_baskets', [(2560, 'left', 9), (5120, 'right', 9), (7240, 'left', 9), (8420, 'right', 9), (LAB - 640, 'left', 9), (10320, 'left', 9), (12020, 'right', 9), (13420, 'left', 9), (15180, 'right', 9)], 3) + things('te_weigh', [(5760, 'right', 11), (8720, 'left', 11), (11200, 'left', 11), (14600, 'right', 11)], 5)
    P += things('te_shelter', [(120, 'right', 7.5), (PAL - 50, 'left', 7.5), (LAB - 200, 'left', 7.5), (13100, 'right', 7.5), (TOWN + 60, 'right', 8)], 3) + [put('te_bus', m, sd, 7.4, facing='along', rot=0 if sd == 'left' else 180, clearM=5, unlessBuilt=3) for m, sd in ((150, 'right'), (LAB + 60, 'left'), (FIN - 330, 'left'))]
    P += LK.parked(R, [(210, 'left'), (218, 'left'), (320, 'right'), (1210, 'right'), (PAL + 62, 'right'), (6362, 'left'), (LAB + 100, 'left'), (LAB + 108, 'left'), (12500, 'left'), (TOP + 74, 'left'), (18140, 'right'), (TOWN + 40, 'right'), (FIN - 300, 'left'), (FIN - 230, 'right')], 6.6)
    P += [put('te_kmpost', m, 'left', 5.3, unlessBuilt=.5) for m in every(1000, 20001, 1000)] + [put('te_lamp', m, sd, 6.4, unlessBuilt=1) for m in every(TOWN + 100, END - 100, 60) for sd in ('left', 'right')]
    P += [put('te_drain', m + d, up(m), 5.7, facing='along', rot=90, clearM=1, unlessBuilt=3) for m in every(1500, 17000, 700) for d in (0, 6, 12, 18)]
    P += [put('te_rows', m, up(m) if k % 3 else dn(m), 16, clearM=0, unlessBuilt=8) for k, m in enumerate(every(2000, 15800, 110))]      # (Classic’s tea: the engine draws its own and leaves these out)
    LK.fill(S, [(700, 15800, [('te_kmpost', 6, 2), ('te_baskets', 9, 3), ('as_banca', 6.5, 2), ('te_tuktukb', 6.8, 2), ('te_stall', 8, 3), ('te_tuktuk', 6.8, 2)]), (15900, TOWN, [('te_stall', 8, 3), ('te_tuktukg', 6.8, 2), ('as_banca', 6.5, 2), ('te_teashop', 8.5, 4)])], 260)
    S['viewLanes'] = open_view((1180, 1420, 60), (LAB - 900, LAB + 150, 46), (1900, 3300, 34), (13000, 14000, 34))
    S['paving'] = [pave(0, 260, 9, '#a08c7a'), pave(LAB - 90, LAB + 110, 12, '#a69c8e'), pave(TOWN + 60, END, 10, '#a69e92')]
    S['finishView'].update(bearingDeg=150, liftM=12)
    S.pop('relief', None)      # (the grid is used as surveyed: tools/relief.py is not run on it)
    S['qcAccept'] = [{'check': 'path-jog', 'fromM': 15770, 'toM': 15870, 'why': 'a tight bend, as mapped (looked at: it rides as a corner)'}, {'check': 'heading-jitter', 'fromM': 16780, 'toM': 16880, 'why': 'a tight bend, as mapped (looked at: it rides as a corner)'}, {'check': 'path-jog', 'fromM': 17830, 'toM': 17930, 'why': 'a tight bend, as mapped (looked at: it rides as a corner)'}]      # (each spot looked at in the engine, 22 Dec 2026)
    from nuwaraeliya import dress; return dress(S, dict(END=END, FIN=FIN, R=R, put=put, row=row, LK=LK))      # [nuwaraeliya treatment, 26 Dec 2026] the route's own parts (tools/nuwaraeliya/)


# (which piece of hillside the falls come down: metre, side, metres off the road to the foot of the rock)
FALLS_AT = [(1540, 'right', 132, .92)]


# ====================================================================================== Kotor
BENDS = [780, 1110, 1430, 2350, 2490, 2630, 3140, 3700, 4040, 6260, 7490, 8320, 9190, 9530, 9830, 10130, 10470, 10800, 11090, 11380, 11850, 12270, 12840, 13390, 13950]
CLIMB = [[(42.42624, 18.77304), (42.42604, 18.77312), (42.42582, 18.77361), (42.42578, 18.7739), (42.42546, 18.77389), (42.42507, 18.77405), (42.42487, 18.77433), (42.42445, 18.77424), (42.42395, 18.77468), (42.42372, 18.77492), (42.42313, 18.7749), (42.4229, 18.775), (42.42243, 18.77489), (42.422, 18.77505)], [(42.42217, 18.77215), (42.42189, 18.77252), (42.42164, 18.77306), (42.42136, 18.77341), (42.42142, 18.77402), (42.42143, 18.77452), (42.42163, 18.77495), (42.422, 18.77505)]]      # (the town wall's two arms up the cliff, from the map)
def run_of(asset, pts, step, **o):
    """pieces end to end along a line of places [lat, lon]: each turned to lie along its leg"""
    out = []; kx = 111320 * math.cos(math.radians(pts[0][0]))
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L_ = math.hypot((c - a) * 111320, (d - b) * kx); n = max(1, round(L_ / step)); br = math.degrees(math.atan2((d - b) * kx, (c - a) * 111320))
        out += [{'asset': asset, 'lat': round(a + (c - a) * (i + .5) / n, 6), 'lon': round(b + (d - b) * (i + .5) / n, 6), 'rot': round(90 - br, 1), 'pinned': True, 'clearM': 0, **o} for i in range(n)]
    return out
def kotor():
    TRO, TOP25, HOR, SV, KRS, NJE = 3000, 14100, 15200, 16800, 17770, 20100
    S, END, FIN, R = from_template('kotor', 'sacalobra', 'Kotor', 'Bay of Kotor, Montenegro',
        'Straight up from the sea. From the edge of Kotor, its walls zig-zagging up the cliff behind it, an old carriage road folds itself twenty-five times into a bare grey mountainside, and at every bend the bay lies deeper: dark blue water between mountains, a white ship, red roofs. '
        'Over the rim to the stone fields of the plateau, and down to Njeguši, where hams hang in the smoke of beechwood.', 33002,
        [sight('The Bay of Kotor, from the bends', 42.4330, 18.7620, topM=4, wideM=900), sight('Kotor under its walls', 42.4247, 18.7715, heightM=30, wideM=420), sight('The fortress of San Giovanni', 42.42196, 18.7752, heightM=26, wideM=60, minDeg=2), sight('Lovćen', 42.3992, 18.8184, 1749, 2600)], stone='#cbbfa6', preview=11800, paved=5.2)
    S['kits'] = ['models/nextregions/boka.json', 'models/italia/kit.json']; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 35}}; S['groundMesh'].update(fineCells=48, easeM=[6, 16]); S.pop('qcAccept', None)
    S['sea'] = True; S['oceanSide'] = 'right'; S['terrainBuild'].pop('spotHeights', None); S['terrainBuild'].pop('spotReachM', None)
    S['terrainBuild'].update(coastline='points', seaPoints=[[42.4350, 18.7620], [42.4300, 18.6950], [42.4800, 18.6900], [42.3400, 18.6700]], coastlineAll=False, padM=9000, lakes=False, osmWater=False, mapLakes=False)
    S['terrainBuild'].update(spotHeights=road_spots('kotor', ((4700, 18000),), step=10), spotReachM=24)
    S['sound'] = {'note': 'a ship’s horn from far below, cicadas, swifts along the wall, a goat bell; wind on the plateau, applause in Njeguši', 'base': {'woods': .25, 'open': .3}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A June evening', 'clouds': 'Cloud off Lovćen', 'rain': 'Rain on the bay'}}
    S['effects']['grade'].update(warm=.02, saturation=1.02)
    S['timeOfDay'] = 'golden'; S['lighting'].update(sun={'elev': 24, 'az': 276}); S['lighting']['tune'] = {'top': '#2f74c0', 'horizon': '#ecdcc0', 'sun': '#ffdca8'}
    S['palette'].update(grass='#8d9058', meadow='#a39a62', rock='#c4c0b4', cliff='#bab4a6', cutRock='#b9b1a0', scree='#cdc8bb', forest='#48643a', canopy='#3d5832', sand='#cfc6ae', water='#174a66', shallowWater='#3a8a92', village='#b8ab92')
    S['osm'].update(corridorM=1900); S['buildingKit']['styles'] = [{'preset': 'bokelj'}]; S['places'].update(buildingsM=1450, reachCells=9, trimM=5.2, footprints=['osm'], powerM=0, recast=[{'from': [1, 2, 3], 'to': 6, 'fromM': 4700, 'toM': 14900, 'keep': .1, 'patchM': 130, 'mapped': True}, {'from': [1, 2, 3], 'to': 6, 'fromM': 1900, 'toM': 4700, 'keep': .55, 'patchM': 120, 'mapped': True, 'seed': 7}, {'from': [1, 3], 'to': 13, 'fromM': 14900, 'keep': .55, 'patchM': 190, 'mapped': True, 'seed': 8}]); S['places'].pop('none', None)
    S['homes'] = {'set': 'boka', 'map': True, 'seed': 12}; S['frontRow'] = {'sets': []}; S['snowLineM'] = 9000; S['treelineM'] = 760
    V = S['vegetation']; V.pop('bareAboveM', None); V.pop('bareKeep', None); V.update(forestDensity=.6, vergeDensity=.6, windows={'everyM': 300, 'lengthM': 240, 'reachM': 420, 'downhill': True, 'downhillM': 340, 'keep': .08, 'atLengthM': 300, 'at': [m + 60 for m in BENDS]})
    Z = V['zones']; Z['bands'] = [{'maxM': 130, 'mix': {'cipresso': .34, 'olivo': .26, 'encina': .24, 'pinocarrasco': .1, 'mimosa': .06}}, {'maxM': 480, 'mix': {'roverella': .44, 'encina': .26, 'cipresso': .16, 'pinocarrasco': .14}, 'sunny': {'roverella': .5, 'encina': .3, 'cipresso': .2}}, {'maxM': 830, 'mix': {'roverella': .8, 'encina': .2}},
                  {'mix': {'beech': .58, 'roverella': .42}, 'sunny': {'roverella': .8, 'beech': .2}}]
    Z['town'] = {'cipresso': .36, 'olivo': .24, 'palmizio': .16, 'mimosa': .1, 'encina': .14}; Z['broadleaf'] = {'roverella': .8, 'encina': .2}; Z['broadleafMaxM'] = 840; Z['conifer'] = {'pinocarrasco': .7, 'cipresso': .3}; Z['alpine'] = {'beech': 1}; Z['crowns'] = {**Z['crowns'], 'beech': [5, 4]}
    S['suite']['trees'] = {**S['suite']['trees'], 'beech0': 'beech', 'beech1': 'beech'}; S['suite']['note'] = 'the common suite: cypress, olive and holm oak by the bay, downy oak and hornbeam scrub on the wall, beech on the plateau'
    S['rocks'] = {**S['rocks'], 'kind': 'karst', 'amount': .9, 'cutFace': .8}; S['relief'] = {**S['relief'], 'amount': .9, 'drama': .1}
    S['road']['markings'] = 'it'
    zones(S, (0, TRO, {'surface': 'worn', 'tone': 1.2, 'pavedM': 6.2, 'centre': .9}), (TRO, TOP25 + 300, {'surface': 'patched', 'tone': 1.24, 'warm': -.06, 'pavedM': 5.2, 'centre': 0, 'patches': .3}), (TOP25 + 300, END, {'surface': 'worn', 'tone': 1.2, 'pavedM': 6, 'centre': .9}))
    climbs(S, ('Kotor serpentine', 0, 14500))
    ST = ['#b9bcbd', '#a8abad', '#c6c8c8', '#9a9ea1']
    S['mountainRoad'].update(guardwalls=[{'fromM': 700, 'toM': HOR - 80, 'dropM': 2.4, 'openAtBuildingsM': 12, 'stones': ST}, {'fromM': HOR + 80, 'toM': KRS, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ST}], culverts={'fromM': 600, 'toM': 14300, 'minDepthM': 3.5, 'maxCount': 16}); S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#a9adb0'}
    S.pop('hairpinWalls')      # (between the legs: rock, not a masonry wall ten metres high)
    S['raceDay'] = ME.race(FIN, END, [crowd(0, 220, .7, 2, .88, 'Kotor'), crowd(TRO - 60, TRO + 100, .4, 2, .85, 'Trojica'), crowd(BENDS[13] - 60, BENDS[13] + 70, .5, 2, .9, 'Bend 14'), crowd(BENDS[24] - 120, BENDS[24] + 120, .8, 2, .94, 'Bend 25'), crowd(HOR - 60, HOR + 60, .4, 1, .85, 'The look-out'), crowd(FIN - 260, END, 1.2, 3, .96, 'Njeguši')],
                           ['KOTOR', '25 KRIVINA', 'NJEGUŠI', 'LOVĆEN'], 33002, kom=[(14500, 'The top of the bends')])
    S['boards'] = boards(ME, ('info', 60, 'Kup Boke', (f'Njeguši {END / 1000:.1f} km', '25 krivina')), ('town', 130, 'Kotor', ()), ('info', TRO - 80, 'Trojica', ('Njeguši 18 km',)), ('info', HOR - 90, 'Vidikovac', ('Boka Kotorska',)), ('col', KRS, 'Krstac', 933), ('town', NJE - 100, 'Njeguši', ()))
    S['boards'] += [{**ME.info(m - 30, 'krivina', f'{round(near_ele("kotor", m))} m', side='right'), 'number': k + 1} for k, m in enumerate(BENDS)]
    S['terrainBuild']['openSides'] = open_sides('kotor', 4300, 15300)
    side = I.uphill('kotor', .5); up = lambda m: side(m) or 'left'; dn = lambda m: {'right': 'left', 'left': 'right'}[up(m)]; P = S['place']
    # Kotor itself, where it stands: the wall round the old town, its gate, its clock, the cathedral; the wall that climbs to San Giovanni
    P += [pinned('kt_cathedral', 42.42420, 18.77105, 270, overRoad=True, clearM=22), pinned('kt_clock', 42.42478, 18.77010, 250, overRoad=True, clearM=6), pinned('kt_gate', 42.42474, 18.76976, 254, overRoad=True, clearM=12), pinned('kt_bastion', 42.42250, 18.77168, 210, overRoad=True, clearM=12), pinned('kt_bastion', 42.42566, 18.76972, 320, overRoad=True, clearM=12)]
    P += run_of('kt_wall', [(42.42265, 18.77150), (42.42322, 18.77128), (42.42388, 18.77034), (42.42459, 18.76981)], 23.5, overRoad=True) + run_of('kt_wall', [(42.42489, 18.76978), (42.42562, 18.76974), (42.42600, 18.77092), (42.42620, 18.77170), (42.42622, 18.77290)], 23.5, overRoad=True)
    P += [q for arm in CLIMB for q in run_of('kt_zid', arm, 11.6)] + [{'asset': 'kt_kula', 'lat': a, 'lon': b, 'rot': 20 * k, 'pinned': True, 'clearM': 0} for arm in CLIMB for k, (a, b) in enumerate(arm[1:-1:2])] + [pinned('kt_fort', 42.42196, 18.77520, 262, clearM=10), pinned('kt_chapel', 42.42385, 18.77385, 265, clearM=8)]
    P += run_of('kt_quay', [(42.42402, 18.76962), (42.42450, 18.76893), (42.42525, 18.76775)], 30, overRoad=True, yAbs=0)
    P += [pinned('kt_ship', 42.4300, 18.7655, 340 - 90, overRoad=True, clearM=0, yAbs=0)] + [pinned('kt_yacht', a, b, r, overRoad=True, clearM=0, yAbs=0) for a, b, r in ((42.4265, 18.7650, 20), (42.4245, 18.7664, 110), (42.4330, 18.7600, 200), (42.4380, 18.7570, 60), (42.4440, 18.7600, 330), (42.4500, 18.7560, 150), (42.4290, 18.7612, 280), (42.4236, 18.7672, 10), (42.4239, 18.7676, 12), (42.4242, 18.7679, 8))] + [pinned('kt_boat', a, b, r, overRoad=True, clearM=0, yAbs=.1) for a, b, r in ((42.4256, 18.7672, 40), (42.4350, 18.7655, 170), (42.4410, 18.7640, 90), (42.4470, 18.7530, 30))]
    # up the wall
    P += things('kt_oleander', [(70, 'left', 6.4), (240, 'right', 6.4), (420, 'left', 6.4), (610, 'right', 6.4)], 2) + things('kt_austro', [(TRO + 40, 'left', 30), (5290, 'left', 34)], 14)
    P += [put('kt_telescope', m, dn(m), 6.4, facing='along', rot=90, clearM=2) for m in (5000, HOR + 60)] + things('kt_stall', [(HOR + 20, 'left', 8), (SV + 30, 'right', 8), (NJE + 60, 'left', 8), (NJE + 240, 'right', 8), (FIN - 160, 'left', 8), (FIN - 120, 'right', 8)], 3)
    P += [put('kt_kilometar', m, 'right', 4.6, unlessBuilt=.5) for m in every(1000, 21000, 1000)]
    P += ME.parked(R, [(170, 'left'), (180, 'left'), (330, 'right'), (TRO + 60, 'right'), (5020, dn(5000)), (HOR - 20, 'left'), (HOR - 8, 'left'), (SV - 20, 'right'), (NJE + 30, 'left'), (FIN - 190, 'right'), (FIN - 180, 'right')])
    # the plateau
    P += things('kt_stog', [(17300, 'right', 18), (18100, 'left', 20), (18900, 'right', 16), (19300, 'left', 18), (19340, 'left', 24), (19900, 'right', 22), (20500, 'left', 20)], 5) + things('kt_table', [(SV - 60, 'left', 9), (18500, 'right', 9), (NJE + 150, 'left', 9)], 3) + things('kt_well', [(17900, 'right', 10), (19600, 'left', 11), (NJE + 200, 'right', 11)], 4)
    S['homes']['place'] = [{'asset': 'mn_smokehouse', 'atM': m, 'side': sd, 'offM': 13} for m, sd in ((NJE - 260, 'left'), (NJE + 120, 'right'), (FIN - 240, 'left'))] + [{'asset': 'mn_crkva', 'atM': NJE + 320, 'side': 'left', 'offM': 18}, {'asset': 'mn_tavern', 'atM': FIN - 80, 'side': 'left', 'offM': 15}, {'asset': 'mn_stairhouse', 'atM': NJE + 420, 'side': 'right', 'offM': 14}]
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': [9, 60], 'asset': ['fm_muro']} for a, b, sd in ((16300, 17200, 'right'), (18300, 19200, 'left'), (19300, 20000, 'right'))]
    ME.fill(S, [(300, 700, [('it_muretto', 7, 4), ('kt_oleander', 6.4, 2)]), (HOR + 200, END - 300, [('kt_stog', 16, 5), ('kt_kilometar', 6, 2), ('kt_table', 9, 3), ('kt_car', 6.2, 2), ('kt_well', 11, 4)])], 260)
    S['viewLanes'] = open_view(*[(m - 50, m + 170, 60) for m in BENDS if m > 4000], (HOR - 150, HOR + 200, 60))
    S['paving'] = [pave(0, 430, 10, '#c4b8a0'), pave(HOR - 50, HOR + 90, 9, '#bfb8a8'), pave(NJE + 40, END, 9, '#c0baaa')]
    S.setdefault('andenes', {'zones': []}); S.pop('oldTown', None)
    old_town(S, [(20, 400)], region='boka', seed=61, sun=(24, 276), baked='golden', colours={'top': '#2f74c0', 'horizon': '#ecdcc0', 'sun': '#ffdca8', 'hemiSky': '#ebe8e0', 'hemiGround': '#a89c84'}, hemiI=1.7, sunI=3.2, exposure=1.1, saturation=.98, air=.3, lines=True, bounce=.28)
    S['finishView'].update(bearingDeg=120, liftM=12)
    S.pop('relief', None)      # (the grid is used as surveyed: tools/relief.py is not run on it)
    S['qcAccept'] = [{'check': 'heading-jitter', 'fromM': 0, 'toM': 60, 'why': 'the turn out of the old town’s gate at the start, as mapped'}, {'check': 'path-jog', 'fromM': 800, 'toM': 900, 'why': 'a tight bend, as mapped (looked at: it rides as a corner)'}, {'check': 'path-jog', 'fromM': 12160, 'toM': 12260, 'why': 'a tight bend, as mapped (looked at: it rides as a corner)'}]      # (each spot looked at in the engine, 22 Dec 2026)
    import kotor as own; return own.dress(S, {'put': put, 'NJE': NJE, 'FIN': FIN, 'END': END})      # [kotor treatment, 24 Dec 2026] tools/kotor/
def side_of(rid, m, off):
    """lat, lon of a place off metres to the right of the road at m"""
    L = line(rid); a, b = L[m // 10 - 1], L[m // 10 + 1]; kx = 111320 * math.cos(math.radians(a[0])); dx, dy = (b[1] - a[1]) * kx, (b[0] - a[0]) * 111320; n = math.hypot(dx, dy); return round(L[m // 10][0] - dx / n * off / 111320, 6), round(L[m // 10][1] + dy / n * off / kx, 6)
def open_sides(rid, a, b, step=10):
    """terrainBuild.openSides along the valley's side of the road, bend after bend: the ground there no higher than the road, falling away at once, so the view is free over the wall"""
    L = line(rid); dn = I.uphill(rid, .25); out = []
    for m in range(a, b, step):
        s = dn(m)
        if not s: continue
        (la, lo, *_), (lc, ld, *_) = L[m // 10 - 1][:3], L[m // 10 + 1][:3]; kx = 111320 * math.cos(math.radians(la)); dx, dy = (ld - lo) * kx, (lc - la) * 111320; n = math.hypot(dx, dy); k = 1 if s == 'left' else -1; out.append([*L[m // 10][:2], round(L[m // 10][2], 1), round(k * dy / n, 3), round(-k * dx / n, 3)])
    return [{'points': out, 'outM': 46, 'slope': .5, 'maxCutM': 8}]
def near_ele(rid, m): L = line(rid); return L[min(len(L) - 1, m // 10)][2]


SCENES = {'nuwaraeliya': nuwaraeliya, 'kotor': kotor}
if __name__ == '__main__': IT.main(SCENES)
