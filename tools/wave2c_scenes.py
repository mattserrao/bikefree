#!/usr/bin/env python3
"""[new regions 2, 22 Dec 2026] Two of the six far places, one function a route, built for the new engine and still sound in Classic.

  jebeljais   Jebel Jais         Ras Al Khaimah, United Arab Emirates   from dades (bare bedded rock, desert light, the hairpins)
  denali      Denali Park Road   Denali National Park, Alaska           from icefields (spruce valley, high mountains, a park road)

  python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; BIKEFREE_RECORD=1 python3 tools/wave2c_scenes.py <id>; python3 tools/new_region.py build <id>
House set hajar: tools/blender/homes/homes_w2c.py. Landmarks emirates, denali: tools/blender/nextregions/nextregions_w2c.py. The ground's bands and autumn colour: js/engine/land-w2c.js.
Names of races are invented. Far land snow: jebeljais 9000,9000; denali 1650,2250
Denali itself stands 80 km off, past the far land's edge, and is in sight from km 16 to 21 (checked on the elevation model: about 3° up, half a degree over the ridges before it). After new_region.py build, once more:
  python3 tools/far_terrain_route.py denali --snow 1650,2250 --cellM 300 --raise=63.4026,-150.1100,5200,1150     (one summit raised on the same bearing at 26 km, to stand for it)
  python3 tools/denali/mountain.py; python3 tools/denali/ground.py     (that summit made a massif; the river beds)"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones

AE = region('ae', ['YALLA!', 'YALLA YALLA', 'GO GO GO!', 'ALLEZ!', 'JAIS ♥', 'MABROUK'], ['#00732f', '#f4f2ec', '#c8202a', '#1d2430', '#e8623a'], [['ae']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('ae_suv', 'ae_pickup', 'ae_suvb'), 'maghreb')
AK = region('us', ['GO GO GO!', 'KEEP GOING', 'NICE CLIMB', 'DENALI ♥', 'ALMOST THERE', 'HEY BEAR!'], ['#a8322a', '#e0a23a', '#2f5a4a', '#f2efe6'], [['us']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('dn_bus',), 'northern-rockies')


# ====================================================================================== Jebel Jais
def jebeljais():
    HAIR, UP, DECK, ZIP = 5100, 19500, 25330, 26080
    S, END, FIN, R = from_template('jebeljais', 'dades', 'Jebel Jais', 'Ras Al Khaimah, United Arab Emirates',
        'The road to the roof of the Emirates. Along the gravel floor of a wadi among acacias, ghaf trees and small palm gardens, then up: twenty-two kilometres of new, perfectly smooth asphalt '
        'in sweeping bends across bare grey and ochre rock, bed upon bed of it, with hardly a plant in sight. Past the viewing decks and the zip line’s tower to where the road ends, at 1,740 metres, over ridge behind blue ridge.', 32021,
        [sight('The layered wall over the first hairpins', 25.9185, 56.1445, heightM=300, wideM=900), sight('The bends stacked below, from the upper road', 25.9259, 56.1316, 960, 520)], stone='#a59a8a', preview=15600, paved=6.9)
    S['kits'] = ['models/nextregions/emirates.json']
    S['sound'] = {'note': 'tyres on new asphalt, wind over bare rock, a goat bell somewhere above, a motorbike far down the bends; doves and bulbuls in the palm gardens', 'base': {'woods': .1, 'open': .42}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Just after sunrise', 'clouds': 'High winter cloud', 'rain': 'A rare winter shower'}}
    S['snowLineM'] = 9000; S['treelineM'] = 2500; S['timeOfDay'] = 'morning'
    S['lighting'].update(baked='morning', sun={'elev': 17, 'az': 118}, tune={'elev': 17, 'az': 118, 'top': '#3f78bc', 'horizon': '#eed8bc', 'sun': '#ffd6a2', 'hemiSky': '#e6e8ee', 'hemiGround': '#a8917a', 'hemiI': 1.5, 'sunI': 3.0, 'exposure': 1.08}); S['lighting']['fine'] = {'spanM': 170, 'aheadM': 45, 'zones': [[0, 230]]}
    S['atmosphere'].update(fogNearM=5200, fogFarM=78000, haze=.26); S['vista']['haze'] = {'strength': .3, 'rangeM': 17000, 'falloffM': 1200, 'blue': .45}; S['vista']['rock'] = {'ribs': .5, 'ledges': 1.8, 'scree': .5, 'cuts': 1.0}; S['vista']['clouds'] = {'count': 5, 'minM': 9000, 'maxM': 20000, 'spanM': 900}
    S['palette'] = {**S['palette'], 'grass': '#a08e70', 'meadow': '#a8967a', 'rock': '#958c80', 'cliff': '#8c8276', 'sand': '#b8a78c', 'farTint': '#a8b0c0', 'farTintAmount': .36, 'scree': '#a09482', 'cutRock': '#9c9082', 'forest': '#77804c', 'canopy': '#6c7644', 'shrub': '#948660', 'village': '#aa9c86', 'farmland': '#7f9450', 'turfNeutral': .95}
    S['places'].update(buildingsM=420, footprints=['osm'], landcover='worldcover'); S['homes'] = {'set': 'hajar', 'map': True, 'seed': 61}; S.pop('hairpinWalls', None); S.pop('poles', None)
    S['homes']['place'] = [{'asset': a, 'atM': m, 'side': sd, 'offM': o, 'turn': t, 'yard': True} for a, m, sd, o, t in (('hj_bayt', 420, 'right', 24, 8), ('hj_hosh', 560, 'left', 26, -6), ('hj_majlis', 900, 'right', 22, 0), ('hj_hajar', 1320, 'right', 26, 14), ('hj_ghurfa', 1390, 'right', 30, -10), ('hj_block', 1980, 'right', 24, 0), ('hj_masjid', 1905, 'right', 25, 0), ('hj_hosh', 2150, 'right', 27, 10), ('hj_hajar', 2720, 'left', 24, 0),
                             ('hj_ghurfa', 3120, 'left', 21, 12), ('hj_block', 4060, 'right', 23, 0), ('hj_bayt', 4230, 'right', 26, -12), ('hj_hajar', 4420, 'right', 22, 6))]
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': [o, o + 34], 'asset': ['hj_nakhl']} for a, b, sd, o in ((470, 560, 'right', 34),)]      # (one garden plot: elsewhere the wadi's floor slopes too much for them)
    S['buildingKit']['styles'] = [{'preset': 'ksour'}]
    Z = S['vegetation']['zones']; mix = {'tamaris': .62, 'genevrier': .38}; Z['bands'] = [{'maxM': 455, 'mix': mix, 'wet': {'tamaris': .5, 'genevrier': .3, 'dattier': .2}}, {'maxM': 700, 'mix': {'tamaris': .9, 'genevrier': .1}}, {'mix': {'tamaris': 1}}]
    Z.update(town={'dattier': .5, 'genevrier': .3, 'tamaris': .2}, broadleaf=mix, conifer=mix, alpine={'tamaris': 1}); S['vegetation'].update(forestDensity=.22, vergeDensity=.1, coverBoost=.5, cover=['buisson', 'seche', 'alfa'], treeScale=[.85, 1.3])
    Z['roles'].update(moistShrub=['buisson', 'buisson'], openPlant=['buisson', 'alfa'], creekShrub='buisson'); Z['swap'].update(shrub0='buisson', paintbrush='alfa', glacierlily='alfa', lupine='alfa')
    S['suite']['treesNote'] = 'umbrella acacias and ghaf on the wadi’s gravel, date palms in the walled gardens; nothing above'; S['suite']['vergeCards'] = {'density': .05, 'outM': 11, 'tint': ['#a89a74', '#9c9068'], 'flowers': 0}
    S['treeRows'] = [row(60, 330, 9.5, 'right', ('dattier0', 'dattier1'), 13), row(470, 560, 17, 'right', ('dattier0', 'dattier1'), 8), row(1035, 1135, 14, 'right', ('dattier1', 'dattier0'), 8), row(4105, 4205, 15, 'right', ('dattier0', 'dattier1'), 8), row(2010, 2090, 18, 'right', ('dattier0', 'dattier1'), 8)] \
        + [row(a, b, l, sd, ('tamaris0', 'genevrier0', 'tamaris1'), e) for a, b, l, sd, e in ((600, 1000, 17, 'right', 46), (680, 1300, 13, 'left', 58), (1420, 1950, 15, 'right', 42), (1500, 2600, 12, 'left', 66), (3600, 4900, 14, 'right', 55), (3700, 4800, 12, 'left', 70))]
    S['groundMesh'].update(easeM=[6.5, 17], fineCells=48)      # (the mountain comes close to the road again: fresh cuts on one side, the drop on the other)
    S['rocks'] = {'kind': 'bedded', 'amount': 1.3, 'sizeM': 12, 'veg': 0, 'crags': 1.2, 'cutFace': 1}; S['scrub'] = {'kinds': {'thorn': 2, 'sage': 2}, 'perHa': 26, 'stones': 1.4, 'tufts': .06, 'tuftTint': [.86, .76, .5]}; S['relief'] = {'amount': 1.1, 'drama': .3, 'sharpen': 1, 'gullyM': 420, 'depth': .22}
    S['road']['markings'] = 'fr'; S['road']['zones'] = [{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': .86, 'warm': 0, 'pavedM': 6.9, 'centre': 1, 'patches': 0, 'edges': False}]
    climbs(S, ('Jebel Jais', HAIR, FIN))
    S['mountainRoad'].update(guardwalls=[{'fromM': 2500, 'toM': 3000, 'style': 'wbeam', 'dropM': 2.6}, {'fromM': HAIR - 200, 'toM': DECK - 90, 'style': 'wbeam', 'dropM': 3}, {'fromM': DECK + 90, 'toM': END - 60, 'style': 'wbeam', 'dropM': 3}], chevrons={'fromM': HAIR, 'chevronDeg': 62}, waterfalls=[])
    S['verge']['debris'] = [{'fromM': HAIR, 'toM': END - 200, 'density': .12}]
    LAY = [(6120, 'left'), (9300, 'left'), (12700, 'right'), (15700, 'right'), (18900, 'right'), (21350, 'right'), (23900, 'right')]      # (pull-ins on the drop side, each with a steel shade)
    S['lookouts'] = [{'atM': m, 'side': 'inland' if sd == 'left' else 'right', 'widthM': 15, 'lengthM': 52, 'style': 'asphalt'} for m, sd in LAY] + [{'atM': DECK, 'side': 'right', 'widthM': 26, 'lengthM': 120, 'style': 'asphalt'}, {'atM': ZIP, 'side': 'right', 'widthM': 14, 'lengthM': 50, 'style': 'asphalt'}]
    S['raceDay'] = AE.race(FIN, END, [crowd(0, 160, .5, 2, .85, 'The wadi'), crowd(HAIR + 60, HAIR + 200, .4, 2, .88, 'First hairpin'), crowd(DECK - 110, DECK + 120, .7, 2, .92, 'The viewing decks'), crowd(FIN - 260, FIN - 90, .9, 2, .95, 'Last bends'), crowd(FIN - 90, END, 1.4, 3, .98, 'The top')],
                           ['JEBEL JAIS', '1740 M', 'ROOF OF THE UAE'], 32021, kom=[(FIN - 20, 'Jebel Jais')])
    S['boards'] = boards(AE, ('info', 60, 'سباق القمم|Tour of the Peaks', (f'Jebel Jais {FIN / 1000:.1f} km',)), ('info', 1220, 'وادي البيح|Wadi Bih', ()), ('info', HAIR - 180, 'جبل جيس|Jebel Jais', ('22 km',)), *[('info', m, 'جبل جيس|Jebel Jais', (f'{round((FIN - m) / 1000)} km',)) for m in (9780, 14780, 19780)],
                         ('col', DECK - 260, 'منصة المشاهدة|Viewing Deck Park', 1610), ('col', FIN - 30, 'جبل جيس|Jebel Jais', 1740))
    P = S['place']
    # the viewing decks: the terraces hung out over the drop, their sails and kiosks
    P += [put('ae_deckpark', DECK, 'right', 34, roadYM=.12, clearM=30, keep=True)] + [put('ae_kiosk', DECK + d, 'right', 13, clearM=4, rot=r, keep=True) for d, r in ((-44, 0), (-34, 0), (40, 6))] + [put('ae_kioskb', DECK - 24, 'right', 13.5, clearM=4, keep=True)] + [put('ae_sail', DECK + 24, 'right', 14, clearM=6, keep=True)]
    P += [put('ae_zipline', ZIP, 'right', 17, roadYM=.1, clearM=10, keep=True)] + [put('ae_kiosk', ZIP - 20, 'right', 11, clearM=4, keep=True)]
    for m, sd in LAY: P += [put('ae_shade', m, sd, 11.5, clearM=6, keep=True), put('ae_bench', m + 13, sd, 11, clearM=2), put('ae_bin', m - 9, sd, 8, clearM=1), put('ae_lamp', m + 22, sd, 7.6, clearM=1)]
    # walls that hold the road: gabions and coursed stone, on the uphill side at the foot of the cuts
    hill_ = lambda m: 'right' if any(a <= m < b for a, b in ((5450, 6900), (9050, 10700), (13900, 15050), (17450, 18200), (21800, 23350), (26250, 26900))) else 'left'
    for m0, n, kind in ((5300, 7, 'ae_gabion'), (6250, 6, 'ae_retain'), (7600, 8, 'ae_gabion'), (8500, 6, 'ae_retain'), (9420, 7, 'ae_gabion'), (10900, 7, 'ae_retain'), (12250, 7, 'ae_gabion'), (13050, 5, 'ae_retain'), (14350, 8, 'ae_gabion'), (15950, 7, 'ae_retain'), (16700, 6, 'ae_gabion'), (18950, 7, 'ae_gabion'), (19900, 7, 'ae_retain'), (21950, 7, 'ae_gabion'), (22550, 6, 'ae_retain'), (24600, 7, 'ae_gabion')):
        P += [put(kind, m0 + 8 * k, hill_(m0), 5.5, lean=True, clearM=1, keep=True) for k in range(n)]
    for m0, n in ((5700, 6), (7050, 7), (10300, 7), (11600, 6), (14900, 5), (17000, 6), (20500, 7), (23000, 6), (25700, 5), (26380, 6)): P += [put('ae_rockfence', m0 + 10 * k, hill_(m0), 5.4, lean=True, clearM=1, keep=True) for k in range(n)]
    P += [put('ae_km', m, 'right', 5.1, unlessBuilt=.5) for m in every(1000, 26001, 1000)]
    P += things('ae_tank', [(610, 'left', 15), (2190, 'right', 14), (4300, 'right', 14)], 3) + things('ae_trough', [(1250, 'left', 11), (3350, 'left', 10)], 3) + things('ae_tent', [(1700, 'right', 24), (3760, 'left', 18)], 5) + things('ae_falaj', [(1010, 'right', 12), (4080, 'right', 13)], 3)
    P += AE.parked(R, [(130, 'left'), (930, 'right'), (2130, 'right'), (4240, 'right')]) + [put(c, m, sd, 8.4, facing='along', rot=8, clearM=2, keep=True) for c, m, sd in (('ae_suv', 9284, 'left'), ('ae_pickup', 15716, 'right'), ('ae_suvb', 18886, 'right'), ('ae_suv', 21366, 'right'), ('ae_suvb', DECK - 56, 'right'), ('ae_suv', DECK - 51, 'right'), ('ae_pickup', DECK + 52, 'right'), ('ae_suv', DECK + 57, 'right'), ('ae_suvb', ZIP + 16, 'right'))]
    AE.fill(S, [(300, HAIR - 200, [('ae_boulder', 10, 3), ('ae_wadiwall', 12, 4), ('ae_goatpen', 16, 6), ('ae_boulderb', 11, 3), ('ae_sign', 6.4, 2)])], 230)
    busy = [q['atM'] for q in P if q['asset'] in ('ae_gabion', 'ae_retain', 'ae_rockfence', 'ae_deckpark', 'ae_zipline')] + [m for m, _ in LAY]; UPPER = [('ae_arrow', 4.6), ('ae_sign', 5.2), ('ae_arrow', 4.6)]
    for k, m in enumerate(range(HAIR + 90, FIN - 320, 430)):      # (above the wadi: at the foot of the cut, never on the drop)
        if min(abs(m - b) for b in busy) > 42: P.append(put(UPPER[k % 3][0], m, hill_(m), UPPER[k % 3][1], clearM=1, keep=True))
    S['life'].update(name='Ras Al Khaimah', ravens=2, eagles=3, goats=[{'atM': m, 'radiusM': 120, 'count': n, 'lateralM': l} for m, n, l in ((5900, 6, 45), (11300, 7, 60), (16300, 6, 50), (20200, 8, 60), (24200, 6, 45))])
    S['viewLanes'] = []; S['paving'] = [pave(0, 90, 11, '#a59a8a'), pave(FIN - 70, END, 13, '#a59a8a')]
    S['terrainBuild'].update(lakes=False, osmWater=False, inland=True)
    # the top: the hill's crown is graded flat round the end of the road (the elevation model has it 20 m higher), so the finish stands in the open
    L = line('jebeljais'); (la, lo, el), (lb, lc, _) = L[-1], L[-12]; k = math.cos(math.radians(la)); d = math.hypot(la - lb, (lo - lc) * k); u = ((la - lb) / d, (lo - lc) * k / d); g = lambda m, r=0: (round(la + (u[0] * m - u[1] * r) / 111320, 6), round(lo + (u[1] * m + u[0] * r) / 111320 / k, 6))
    S['sites'] = [pad('The top', *g(72), 214, 214, round(math.degrees(math.atan2(u[1], u[0])), 1), levelM=round(el - .25, 1)), pad('The look-out', round(la + (165 * math.cos(2.44) + 78 * u[0]) / 111320, 6), round(lo + (165 * math.sin(2.44) + 78 * u[1]) / 111320 / k, 6), 190, 330, 50, levelM=round(el - .3, 1))]      # (opened to the south-east, where the land falls away)
    P += [put(a, END + m, sd, l, clearM=3, keep=True, **o) for a, m, sd, l, o in (('ae_sail', 34, 'right', 17, {}), ('ae_kiosk', 30, 'left', 16, {}), ('ae_kioskb', 40, 'left', 17, {}), ('ae_shade', 62, 'right', 20, {}), *[(('ae_suv', 'ae_pickup', 'ae_suvb')[i % 3], 78 + 4 * i, 'left', 14, {'facing': 'along', 'rot': 88}) for i in range(7)], ('ae_lamp', 48, 'right', 12, {}), ('ae_lamp', 58, 'left', 12, {}), ('ae_bench', 24, 'right', 11, {}))]
    S['finishView'].update(bearingDeg=145, liftM=16, side='right', pitchDeg=-6, turnDeg=60)
    S.pop('relief', None)      # (the grid is used as surveyed: tools/relief.py is not run on it)
    S['qcAccept'] = [{'check': 'verge-wall', 'fromM': 3600, 'toM': 3720, 'why': 'the road’s own rock cutting'}, {'check': 'verge-wall', 'fromM': 21100, 'toM': 21280, 'why': 'the road’s own rock cutting'}, {'check': 'verge-step', 'fromM': 21100, 'toM': 21280, 'why': 'the road’s own rock cutting'}, {'check': 'mesh-coarse', 'fromM': 21100, 'toM': 21280, 'why': 'the road’s own rock cutting'}, {'check': 'lookout-floating', 'fromM': 15600, 'toM': 15800, 'why': 'a lay-by built out on its own wall above the slope'}, {'check': 'lookout-floating', 'fromM': 18800, 'toM': 19000, 'why': 'a lay-by built out on its own wall above the slope'}, {'check': 'lookout-floating', 'fromM': 25200, 'toM': 25460, 'why': 'a lay-by built out on its own wall above the slope'}, {'check': 'lookout-floating', 'fromM': 26000, 'toM': 26160, 'why': 'a lay-by built out on its own wall above the slope'}]      # (each spot looked at in the engine, 22 Dec 2026)
    # [jebeljais treatment, 26 Dec 2026] each part of the ride has a file of its own (tools/jebeljais/<part>.py: apply(S, api)); where everything lies: tools/jebeljais/plan.py
    import importlib; S['place'][:] = []; S['roadKit'] = {'kit': 'models/jebeljais/street.json', 'items': [], 'lie': {'jidar': 4, 'silsila': 4, 'falaj': 4}}
    S['sculptedRock'] = {'file': 'models/jebeljais/rock.bin.gz', 'nearM': 260, 'farM': 900, 'reachM': 7000, 'thin': True, 'phone': {'_vrachosbeds': .22}}
    it = lambda a, m, sd, lat, **o: S['roadKit']['items'].append({'asset': a, 'atM': round(float(m), 1), 'side': sd, 'lat': round(float(lat), 1), **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items()}})
    for part in ('light', 'land', 'bends', 'places', 'life'): importlib.import_module(f'jebeljais.{part}').apply(S, dict(END=END, FIN=FIN, R=random.Random(2612), row=row, it=it, put=put))
    return S


# ====================================================================================== Denali Park Road
def denali():
    TEK, IGL, SAB, EF, PR, POLY = 200, 6250, 15970, 22560, 25979, 26500
    EFB, PRB = (22690, 22810), (25906, 26051)
    S, END, FIN, R = from_template('denali', 'icefields', 'Denali Park Road', 'Denali National Park, Alaska, United States',
        'The one road into Denali, all gravel, in the first week of September. From Teklanika through thin black spruce and golden willow beside a river as wide as a valley, up Igloo Creek and over Sable Pass, '
        'where the open tundra has turned crimson, down to the braided East Fork and up along the ledge above it, over the new steel bridge at Pretty Rocks to the coloured mountains of Polychrome.', 32022,
        [sight('Polychrome Mountain', 63.5480, -149.8450, 1750, 2200), sight('The Alaska Range over the Plains of Murie', 63.4300, -149.8300, 2500, 9000), sight('Pretty Rocks bridge', 63.5363, -149.8170, 1122, 145)], stone='#94897a', preview=SAB - 900, paved=5.8)
    S['kits'] = ['models/nextregions/denali.json', 'models/newfive/canada.json']
    S['roadAlign'] = {'turns': {'minRadiusM': 10, 'maxShiftM': 4, 'marginM': 25}}
    S['sound'] = {'note': 'gravel under the tyres, wind in the dwarf birch, the braided rivers, sandhill cranes high over; ravens, a ground squirrel’s whistle, now and then a green bus', 'base': {'woods': .3, 'open': .48}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'First week of September', 'clouds': 'Cloud off the Range', 'rain': 'Cold rain on the tundra'}}
    S['snowLineM'] = 1700; S['treelineM'] = 1010; S['timeOfDay'] = 'morning'
    S['lighting'].update(sun={'elev': 26, 'az': 146}, tune={**S['lighting']['tune'], 'elev': 26, 'az': 146, 'top': '#3a78c4', 'horizon': '#d4e0e8', 'sun': '#ffe2b6', 'hemiGround': '#94785a'})
    S['palette'] = {**S['palette'], 'grass': '#96703c', 'meadow': '#a85a38', 'rock': '#87807a', 'cliff': '#7d736c', 'sand': '#a8a29a', 'forest': '#38482f', 'canopy': '#32422c', 'scree': '#958a80', 'cutRock': '#9a8474', 'shrub': '#a0402c', 'farTint': '#a4b4cc', 'farTintAmount': .3, 'turfNeutral': .1, 'alpineScree': 1.0, 'village': '#8a8070'}
    S['atmosphere'].update(fogNearM=14000, fogFarM=160000); S['vista']['clouds'] = {'count': 12, 'minM': 9000, 'maxM': 22000, 'spanM': 1700}; S['relief'] = {**S['relief'], 'drama': .12}
    S['terrainBuild'].update(mapLakes=True, osmWater=True, minLakeHa=3); S['homes'] = {'set': 'canadianrockies', 'map': True, 'seed': 63, 'yards': False}; S['places'].update(buildingsM=400)
    Z = S['vegetation']['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'maxM': 940, 'mix': {'espruce': .93, 'aspen': .07}, 'wet': {'espruce': .8, 'aspen': .2}}, {'maxM': 1010, 'mix': {'espruce': .85, 'aspen': .15}}, {'mix': {'aspen': .3, 'espruce': .7}}]
    Z.update(alpine={'espruce': 1}, conifer={'espruce': .9, 'aspen': .1}, broadleaf={'aspen': .25, 'espruce': .75}, town={'espruce': 1}); S['vegetation'].update(forestDensity=1, vergeDensity=.7, cover=['drygrass', 'huckleberry', 'bunchgrass', 'huckleberry'], treeScale=[.6, 1.3]); S['vegetation']['windows'].update(everyM=420, lengthM=240, keep=.04)
    Z['roles'].update(moistShrub=['huckleberry', 'huckleberry'], creekShrub='huckleberry', dryShrub='huckleberry', giants='none', broadCrowns='none')
    S['suite']['treesNote'] = 'black spruce, thin and small, to about 1,000 m; quaking aspen and balsam poplar gone gold by the rivers; dwarf birch, willow and blueberry above'; S['suite']['vergeCards'] = {'density': .28, 'outM': 11, 'tint': ['#b04a2c', '#c8923a', '#8a6a34', '#a83428'], 'flowers': .01}
    S['scrub'] = {'kinds': {'bush': 3, 'tussock': 2, 'bracken': 1}, 'perHa': 150, 'stones': .6, 'tufts': .6, 'tuftTint': [.86, .52, .26], 'stoneColor': '#8a8178', 'tuftMaxM': 1700}; S['rocks'] = {'kind': 'volcanic', 'amount': .8, 'sizeM': 9, 'veg': .3, 'crags': .7}
    S['road'] = {'markings': 'us', 'surface': 'sterrato', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'sterrato', 'tone': .75, 'warm': .04, 'pavedM': 5.8, 'centre': 0, 'patches': 0, 'edges': False}]}
    zones(S, (SAB + 200, EF - 60, {'tone': .79, 'warm': .08}), (EF + 260, PRB[0] - 20, {'tone': .81, 'warm': .16, 'pavedM': 5.4}), (PRB[0] - 20, PRB[1] + 20, {'tone': .71, 'warm': 0, 'pavedM': 5.8}), (PRB[1] + 20, END, {'tone': .82, 'warm': .18, 'pavedM': 5.6}))
    climbs(S, ('Sable Pass', 5000, SAB), ('Polychrome', EFB[1] + 40, FIN))
    S['bridges'] = [{'fromM': IGL - 14, 'toM': IGL + 14, 'name': 'Igloo Creek', 'style': 'placed', 'halfM': 5}, {'fromM': EFB[0], 'toM': EFB[1], 'name': 'East Fork', 'style': 'placed', 'halfM': 5}, {'fromM': PRB[0], 'toM': PRB[1], 'name': 'Pretty Rocks', 'style': 'placed', 'halfM': 6}]
    S['mountainRoad'].update(guardwalls=[], waterfalls=[], culverts={'fromM': 1200, 'toM': END - 200, 'minDepthM': 2.5, 'maxCount': 16}); S['verge']['markers']['units'] = 'mi'; S['verge']['debris'] = [{'fromM': EF + 400, 'toM': END - 100, 'density': .3}]
    S['lookouts'] = [{'atM': TEK, 'side': 'right', 'widthM': 16, 'lengthM': 90, 'style': 'gravel'}, {'atM': 4600, 'side': 'right', 'widthM': 9, 'lengthM': 34, 'style': 'gravel'}, {'atM': SAB, 'side': 'inland', 'widthM': 9, 'lengthM': 40, 'style': 'gravel'}, {'atM': 19600, 'side': 'inland', 'widthM': 9, 'lengthM': 34, 'style': 'gravel'}, {'atM': POLY + 90, 'side': 'inland', 'widthM': 9, 'lengthM': 70, 'style': 'gravel'}]
    S['raceDay'] = AK.race(FIN, END, [crowd(FIN - 90, END, .7, 2, .9, 'Polychrome Overlook')], ['POLYCHROME', 'SABLE PASS', 'BEARS AHEAD'], 32022, kom=[(SAB, 'Sable Pass'), (FIN - 20, 'Polychrome')]); S['raceDay']['barriers'] = [{'fromM': FIN - 90, 'toM': END}]; S['raceDay']['helicopter'] = False; S['raceDay']['paint'] = []; S['raceDay']['spray'] = False      # (nothing to paint on: gravel)
    S['boards'] = boards(AK, ('info', 60, 'Denali Park Road', (f'Polychrome {FIN / 1609.34:.0f} mi',)), ('info', 6180, 'Igloo Creek', ()), ('col', SAB - 20, 'Sable Pass', 1201), ('info', EFB[0] - 90, 'East Fork Toklat River', ()), ('info', PRB[0] - 120, 'Pretty Rocks', ()), ('col', FIN - 30, 'Polychrome Overlook', 1143))
    P = S['place']
    # the bridges: pieces along the road's own line and grade; the road runs through
    along = lambda a, m, **o: put(a, m, 'right', 0, facing='along', rot=90, lean=True, roadYM=0, overRoad=True, clearM=0, keep=True, **o)
    P += [along('dn_truss', round(PRB[0] + 7.25 + 14.5 * k, 2)) for k in range(10)] + [along('dn_trussend', PRB[0] - .2), along('dn_trussend', PRB[1] + .2)]
    P += [along('dn_girder', EFB[0] + 6 + 12 * k) for k in range(10)] + [along('dn_plank', IGL - 9.3 + 9.3 * k) for k in range(3)]
    # the rest stop at Teklanika, and the few other built things
    P += [put('dn_bus', TEK - 28 + 14 * k, 'right', 9.6, facing='along', rot=180 if k == 2 else 0, clearM=3, keep=True) for k in range(4)] + [put('dn_shelter', TEK + 6, 'right', 20, clearM=8, keep=True), put('dn_toilets', TEK - 22, 'right', 19, clearM=5, keep=True), put('dn_wayside', TEK + 24, 'right', 14.5, clearM=2, keep=True), put('dn_picnic', TEK - 6, 'right', 15, rot=12, clearM=2), put('dn_bearbox', TEK + 32, 'right', 13, clearM=2)]
    P += things('dn_cabin', [(6480, 'right', 26), (22440, 'right', 24)], 9) + things('dn_woodpile', [(6496, 'right', 24), (22424, 'right', 23)], 3) + things('dn_parksign', [(90, 'left', 7), (6120, 'right', 7), (SAB - 60, 'left', 7), (EFB[0] - 60, 'right', 7), (FIN - 70, 'right', 7)], 2)
    P += [put('dn_wayside', m, sd, l, clearM=2) for m, sd, l in ((4606, 'right', 10), (SAB + 6, 'left', 10), (19604, 'left', 10), (POLY + 84, 'left', 11.5), (POLY + 104, 'left', 11.5))] + [put('dn_bus', m, sd, 8.8, facing='along', clearM=3, keep=True) for m, sd in ((SAB + 2, 'left'), (POLY + 76, 'left'), (POLY + 90, 'left'))] + things('dn_shelter', [(POLY + 60, 'right', 13)], 6)
    P += [put('dn_milepost', round(m), 'right', 4.9, unlessBuilt=.5) for m in every(860, END - 200, 1609)] + things('dn_rangertruck', [(6455, 'right', 9), (22462, 'right', 9)], 3)
    P += things('dn_tors', [(23900, 'right', 46), (24900, 'right', 52), (25400, 'right', 44), (26330, 'right', 40)], 10) + things('dn_spires', [(23450, 'right', 38), (25100, 'left', 46), (25700, 'right', 36)], 8)
    P += [put(a, m, sd, l, clearM=5, unlessBuilt=3, scale=sc, rot=r) for a, m, sd, l, sc, r in (('dn_erratic', 9900, 'left', 15, 2.0, 30), ('dn_erratic', 13900, 'right', 14, 2.3, -20), ('dn_erraticb', 14800, 'left', 13, 2.4, 0), ('dn_erratic', 15500, 'right', 16, 2.2, 60), ('dn_erraticb', 16700, 'right', 12, 2.6, 15), ('dn_erratic', 17500, 'left', 14, 2.4, 0), ('dn_erratic', 18350, 'right', 15, 2.1, 80), ('dn_erraticb', 19100, 'left', 12, 2.5, 40), ('dn_erratic', 20100, 'right', 15, 2.4, -50), ('dn_erraticb', 20800, 'left', 12, 2.4, 0), ('dn_erratic', 21500, 'right', 14, 2.2, 20))]
    AK.fill(S, [(500, 5800, [('dn_drift', 11, 4), ('dn_erratic', 10, 4), ('dn_log', 8, 3), ('dn_erraticb', 9, 3), ('dn_drift', 14, 4)]), (5800, 13500, [('dn_log', 8, 3), ('dn_erratic', 9, 4), ('dn_burl', 8, 2), ('dn_erraticb', 9, 3), ('dn_antlers', 6.5, 2)]), (13500, EF - 200, [('dn_erraticb', 8, 3), ('dn_erratic', 11, 4), ('dn_antlers', 6, 2), ('dn_cairn', 9, 2)]), (EF + 300, FIN - 300, [('dn_rockfall', 8, 3), ('dn_erraticb', 8, 3), ('dn_rockfall', 9, 4)])], 260)
    S['life'].update(name='Denali', ravens=4, eagles=3, bears=[{'atM': 17400, 'radiusM': 110, 'lateralM': 170}], goats=[{'atM': m, 'radiusM': 150, 'count': n, 'lateralM': l} for m, n, l in ((9400, 7, 120), (12700, 8, 130), (24300, 9, 90), (25500, 6, 80))], squirrels=[{'atM': m, 'radiusM': 60, 'count': 3} for m in (15900, 19600, 26500)], soft={'goat': 'goatWhite'})
    for k in ('cows', 'marmots'): S['life'].pop(k, None)
    S['viewLanes'] = open_view((300, 2600, 60), (3300, 5200, 60), (6600, 8200, 40), (9400, 11200, 40)); S['paving'] = []
    S['finishView'].update(bearingDeg=212, liftM=13, side='left')
    S.pop('relief', None)      # (the grid is used as surveyed, but for the river beds: tools/denali/ground.py)
    from denali import dress      # [denali treatment, 24 Dec 2026] the rivers, the animals, the park's own things: tools/denali/
    return dress(S, dict(put=put, along=along, zones=zones, AK=AK, things=things, END=END, FIN=FIN, TEK=TEK, SAB=SAB, PRB=PRB, POLY=POLY))


SCENES = {'jebeljais': jebeljais, 'denali': denali}
if __name__ == '__main__': IT.main(SCENES)
