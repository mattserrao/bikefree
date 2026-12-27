#!/usr/bin/env python3
"""[new regions 2, 22 Dec 2026] Two high Asian roads, one function a route, built for the new engine and still good in Classic. The pattern: tools/nextregions_scenes.py.

  hunza    Hunza      Gojal, Pakistan      from aoraki (a turquoise lake under snow peaks, gold poplars): October, bare rock, everything green or gold only where water is led
  songkul  Song-Kul   Naryn, Kyrgyzstan    from transfagarasan (spruce and hairpins, alpine turf): July, gravel all the way, over the Moldo-Ashuu to the yurts on the shore

  python3 tools/build_park_routes.py <id>; BIKEFREE_RECORD=1 python3 tools/wave2a_scenes.py <id>; python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; python3 tools/new_region.py build <id>
  then commit the new terrain grid, python3 tools/relief.py <id> (Hunza's Passu Cones are its "spires"), and python3 tools/settle.py <id> once more.
Houses: tools/blender/homes/homes_w2a.py. Landmarks: tools/blender/nextregions/nextregions_w2a.py. Names of races are invented. Far land snow: hunza 3300,5400 songkul 3700,4300"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones
from france_scenes import pinned

PK = region('za', ['SHABASH!', 'CHALO CHALO', 'ZABARDAST', 'HUNZA ♥', 'GOJAL', 'PASSU!'], ['#1f7a4c', '#f4f2ec', '#e07a2c', '#1f9fae', '#d9a42a'], [['v', '#f4f5f0', '#1a6a3a', '#1a6a3a']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('kk_jeep', 'kk_truck', 'kk_truckb', 'kk_jeep'), 'alps')
KG = region('at', ['ALGA!', 'ALGA ALGA', 'AZAMAT!', 'SONG-KÖL ♥', 'MOLDO-ASHUU', 'JAILOO'], ['#d8262c', '#f7cf2a', '#f4f2ec', '#3f7fb4', '#5f8f3a'], [['h', '#d8262c', '#d8262c', '#d8262c', '#f7cf2a']],
            {'finish': 'MARA', 'flamme': 'AKYRKY KM', 'km': '{n} KM KALDY', 'start': 'START'}, ('sk_gaz', 'sk_ural'), 'alps')


# the irrigated ground: terraces in dry stone where it climbs, haystacks on the level, a stone wall along the road's edge
FIELDS = [(3560, 4120, 'left'), (4180, 4900, 'left'), (4420, 5120, 'right'), (6980, 7880, 'both'), (8950, 9720, 'both'), (9900, 10500, 'left'), (11150, 11600, 'both'), (12480, 12900, 'left'), (13600, 14480, 'both'), (21460, 21860, 'right'), (22000, 23150, 'both'), (24060, 24950, 'both'), (25650, 26300, 'right')]


# ====================================================================================== Hunza
def hunza():
    SHI, BR, GUL, GHU, HUS, UP, TOP, PAS, PA2, CON = 4300, 6600, 8500, 11300, 13000, 14200, 16970, 22400, 25100, 27100
    S, END, FIN, R = from_template('hunza', 'aoraki', 'Hunza', 'Hunza, Pakistan',
        'The Karakoram Highway in October. Out of the last lake tunnel onto the shore of Attabad, an opaque turquoise under bare walls, then over the long bridge to Gulmit: stone houses, apricots turning orange, rows of golden poplars. '
        'Past Hussaini’s bridge of rope and planks, up over the grey foot of the glaciers, and down to Passu, where the road runs straight at the Cones: a row of saw-toothed spires three and a half kilometres above the river.', 33001,
        [sight('Attabad Lake', 36.3440, 74.8660, heightM=10, wideM=900, minDeg=.2), sight('The Passu Cones', 36.5290, 74.9290, 6000, 2600), sight('The Passu Glacier', 36.4585, 74.8660, 2900, 600), sight('Hussaini’s bridge', 36.42382, 74.88254, 2440, 200, minDeg=1)],
        stone='#a89c8a', preview=25300, paved=7)
    S['kits'] = ['models/nextregions/hunza.json']
    S['sound'] = {'note': 'poplar leaves, water in the channels, a truck’s horn far off, wind along the lake; at Passu almost nothing', 'base': {'woods': .15, 'open': .45}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'October, high and clear', 'clouds': 'Cloud on the Karakoram', 'rain': 'A front from the west'}}
    S['snowLineM'] = 4550; S['treelineM'] = 2750
    S['palette'].update(grass='#9d8f66', meadow='#a7986e', rock='#8a8178', cliff='#79726b', cutRock='#928a80', scree='#948b80', sand='#b3a898', water='#23a7b3', shallowWater='#6fd0cf', forest='#8a7c3c', canopy='#a08a3a', farmland='#a89a4e', shrub='#8f8458', hay='#c8ac62', village='#ab9c86', farTint='#a3b3c6', alpineScree=.9, turfNeutral=.8)
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'windowM': 6000, 'baked': 'afternoon', 'sun': {'elev': 34, 'az': 226}, 'shade': [1, .62], 'tune': {'elev': 34, 'az': 226, 'top': '#1f62b8', 'horizon': '#cfe0ec', 'sun': '#fff0d4', 'hemiSky': '#e6ecf4', 'hemiGround': '#a8987f', 'hemiI': 1.5, 'sunI': 3.0, 'exposure': 1.06}}
    S['atmosphere'].update(fogNearM=16000, fogFarM=170000, haze=.06, airDensity=1.2e-5); S['vista']['rock'] = {'ribs': 1.2, 'ledges': .6, 'scree': .7, 'cuts': .7}; S['vista']['snow'] = {'gullies': 1.1, 'ledges': .9, 'blanket': 1}
    S['terrainBuild'].update(mapLakes=True, osmWater=True, minLakeHa=2, padM=9000, mapLakeLevels={'Attabad lake': 2417})      # (the lake is younger than the survey)
    S['relief'] = {'lakeBedM': 7, 'amount': 1.1, 'drama': 0, 'sharpen': 1.1, 'gullyM': 420, 'depth': .26, 'spires': [{'box': [36.500, 74.880, 36.562, 74.975], 'aboveM': 3700, 'spacingM': 230, 'riseM': [120, 1080], 'seed': 7}]}
    S['rocks'] = {**S['rocks'], 'kind': 'schist', 'amount': 1.1, 'veg': .04, 'crags': .9}; S['scrub'] = {'kinds': {'sage': 4, 'thorn': 2}, 'perHa': 60, 'stones': 1.3, 'tufts': .15, 'tuftTint': [.86, .76, .5]}
    S['places'].update(buildingsM=900, trimM=5.6); S['homes'] = {'set': 'hunza', 'map': True, 'seed': 33, 'place': [{'asset': 'hz_jamat', 'atM': GUL + 160, 'side': 'left', 'offM': 40}, {'asset': 'hz_dukan', 'atM': GUL + 60, 'side': 'right', 'offM': 12}, {'asset': 'hz_dukan', 'atM': SHI + 40, 'side': 'left', 'offM': 12}, {'asset': 'hz_sarai', 'atM': PA2 - 420, 'side': 'left', 'offM': 20}],
        'fields': [{'fromM': a, 'toM': b, 'side': x, 'offM': [11, 58], 'plotM': 56, 'crop': .8, 'extras': .3, 'asset': ['fm_fascia', 'fm_muro', 'fm_pagliaio']} for a, b, sd in FIELDS for x in (('left', 'right') if sd == 'both' else (sd,))]}
    S['buildingKit']['styles'] = [{'preset': 'gojal'}]; S['frontRow'] = {'sets': []}; S['poles'] = {'side': 'right', 'spacingM': 52, 'lateralM': 7.2}
    V = S['vegetation']; V.update(treeScale=[.8, 1.2], forestDensity=.85, canopyM=15, coverBoost=.5, vergeDensity=.35); Z = V['zones']
    Z['bands'] = [{'mix': {'poplar': .76, 'maplegold': .15, 'maplered': .05, 'wiro': .04}, 'wet': {'wiro': .25, 'poplar': .75}}]; Z['town'] = {'poplar': .7, 'maplegold': .24, 'maplered': .06}; Z['broadleaf'] = {'maplegold': .25, 'poplar': .75}; Z['conifer'] = {'poplar': 1}; Z['alpine'] = {'wiro': 1}
    Z['flowers'] = {k: ['wi'] for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}; V['cover'] = ['wi', 'karaehe', 'wi']; S['suite']['vergeCards'].update(density=.1, flowers=0)
    S['suite']['treesNote'] = 'Lombardy poplars gone gold in rows, apricots orange, willows along the channels; nothing grows where no water is led'
    P2 = ('poplar0', 'poplar1'); AP = ('maplegold0', 'maplegold0', 'maplered0')
    S['treeRows'] = [row(3520, 4080, 8.6, 'left', P2, 6), row(4120, 5150, 8.4, 'right', P2, 6), row(4200, 4900, 19, 'left', P2, 6), row(6980, 7900, 8.4, 'both', P2, 6), row(7050, 7900, 19, 'right', AP, 17), row(7000, 7900, 21, 'left', P2, 6), row(8060, 8420, 8.6, 'left', P2, 6), row(9080, 9700, 8.2, 'both', P2, 5.5), row(9100, 9700, 17, 'right', AP, 16), row(9900, 10500, 9, 'left', P2, 7), row(11130, 11600, 8.4, 'both', P2, 6), row(12550, 12960, 8.6, 'left', P2, 6),
                     row(13620, 14500, 8.4, 'right', P2, 6), row(13620, 14450, 18, 'left', P2, 6), row(21500, 21880, 8.6, 'right', P2, 6), row(22000, 23150, 8.4, 'both', P2, 5.5), row(22000, 23100, 18, 'left', P2, 6), row(22000, 23100, 18, 'right', AP, 18), row(24050, 24950, 8.6, 'left', P2, 6), row(24100, 24900, 17, 'right', AP, 12), row(25650, 26300, 24, 'right', P2, 7), row(25600, 26250, 11, 'left', AP, 13)]
    S['road']['markings'] = 'fr'; S['life']['name'] = 'Gojal'; S['life'].update(eagles=3, ravens=5)
    zones(S, (0, 3500, {'surface': 'fresh', 'tone': 1.16, 'pavedM': 7.2, 'edges': True}), (3500, 5200, {'surface': 'worn', 'tone': 1.2, 'pavedM': 7}), (5200, 13600, {'surface': 'fresh', 'tone': 1.18, 'pavedM': 7.2, 'edges': True}), (13600, 20600, {'surface': 'worn', 'tone': 1.24, 'warm': .06, 'pavedM': 7, 'patches': .3}), (20600, END, {'surface': 'fresh', 'tone': 1.16, 'pavedM': 7.2, 'edges': True}))
    climbs(S, ('Borith', 12000, TOP), ('Under the cones', 24000, 28500))
    S['bridges'] = [{'fromM': 5250, 'toM': 5380, 'name': 'Shishkat'}, {'fromM': 6350, 'toM': 6840, 'name': 'Gulmit Bridge'}, {'fromM': 7950, 'toM': 7990, 'name': 'Gulmit Nala'}, {'fromM': 11055, 'toM': 11115, 'name': 'Ghulkin Nala'}, {'fromM': 21900, 'toM': 21950, 'name': 'Passu Nala'}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 60, 'toM': 3450, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#b0a594', '#a3988a', '#bdb3a2']}, {'fromM': 10600, 'toM': 11000, 'dropM': 3}, {'fromM': 12950, 'toM': 21400, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#a39888', '#978c7e', '#b0a594']}, {'fromM': 26400, 'toM': END - 120, 'style': 'wbeam', 'dropM': 4}], culverts={'fromM': 400, 'toM': END - 100, 'minDepthM': 2.5, 'maxCount': 14}, chevrons={'fromM': 13000, 'chevronDeg': 55})
    S['raceDay'] = PK.race(FIN, END, [crowd(0, 160, .5, 2, .85, 'Attabad'), crowd(GUL - 60, GUL + 220, .6, 2, .9, 'Gulmit'), crowd(HUS - 40, HUS + 60, .4, 2, .85, 'Hussaini'), crowd(TOP - 90, TOP + 30, .7, 2, .93, 'The glacier view'), crowd(PAS, PAS + 160, .5, 2, .9, 'Passu'), crowd(FIN - 230, END, 1.2, 3, .97, 'The Passu Cones')],
                           ['TUPOPDAN', 'GULMIT', 'ATTABAD'], 33001, kom=[(TOP, 'Borith')])
    S['boards'] = boards(PK, ('info', 60, 'Tour of the Karakoram', (f'Passu Cones {FIN / 1000:.1f} km',)), ('info', 420, 'Attabad Lake', ()), ('town', 3560, 'Shishkat', ()), ('town', 7060, 'Gulmit', ()), ('info', GUL + 330, 'Passu', ('16 km',)), ('town', GHU - 160, 'Ghulkin', ()), ('info', HUS - 180, 'Hussaini Bridge', ('200 m',)), ('town', 13640, 'Hussaini', ()),
                         ('info', 14900, 'Borith Lake', ('2 km',)), ('col', TOP - 20, 'Glacier View', 2665), ('town', 21960, 'Passu', ()), ('info', 25060, 'Passu Cones', ('Viewpoint',)), ('info', 26900, 'Khunjerab Pass', ('100 km',)))
    P = S['place']; up = lambda m: ('right', 'left')[m % 2]
    # the lake: boats and landing stages by the viewpoints, white blocks along the drop
    for m in (440, 1180, 2060, 3020): P += [put('kk_drishya', m + d, 'left', 7.4, clearM=1) for d in (-8, 0, 8)] + [put('kk_bench', m + 3, 'left', 5.8, clearM=1)]
    P += things('kk_dukan', [(480, 'right', 8), (2090, 'right', 8), (SHI + 90, 'right', 8), (GUL - 90, 'left', 8), (GUL + 120, 'left', 8), (HUS + 30, 'right', 8), (TOP - 30, 'left', 8), (PAS + 240, 'left', 8), (25140, 'left', 8), (FIN - 150, 'left', 9)], 3)
    P += things('kk_chai', [(500, 'right', 7.5), (GUL + 10, 'right', 7.5), (HUS + 50, 'right', 8), (TOP - 50, 'left', 8), (PAS + 210, 'right', 8), (25165, 'left', 8), (FIN - 170, 'left', 9)], 2) + things('kk_khubani', [(4480, 'left', 8), (7300, 'right', 8.5), (GUL - 200, 'right', 8), (9300, 'left', 9), (11350, 'left', 8), (13800, 'left', 8), (14300, 'right', 9), (22250, 'left', 8.5), (22800, 'right', 8), (24400, 'left', 8.5)], 3)
    # Hussaini's bridge, end to end as mapped, and the Passu one farther up
    P += [pinned('kk_pul', 36.42382, 74.88254, 328, yAbs=2438, scale=1.1, clearM=0), pinned('kk_pul', 36.44755, 74.90053, 57, yAbs=2452, scale=1.3, clearM=0)]
    # the last kilometre of the two glaciers over the road
    P += [pinned('kk_gilas', 36.4583, 74.8650, 97, yAbs=2700, scale=10, clearM=0)]
    P += [pinned('kk_gilas', 36.4161, 74.8717, 93, yAbs=2578, scale=10, clearM=0)]
    P += [put('kk_burj', 9010, 'left', 62, clearM=12, unlessBuilt=8), put('kk_burj', 22950, 'left', 58, clearM=12, unlessBuilt=8)]
    P += [put(('kk_truck', 'kk_truckb')[k % 2], m, sd, 7.2, facing='along', rot=180 if sd == 'right' else 0, clearM=4, unlessBuilt=3) for k, (m, sd) in enumerate(((700, 'right'), (3700, 'right'), (7750, 'left'), (GUL + 270, 'right'), (10150, 'right'), (12650, 'right'), (15600, 'left'), (18300, 'left'), (20750, 'right'), (PAS + 330, 'right'), (25320, 'left'), (26800, 'left'), (28300, 'left')))]
    P += [put('kk_jeep', m, sd, 7, facing='along', rot=rt, clearM=3) for m, sd, rt in ((520, 'right', 170), (SHI + 130, 'left', 8), (GUL + 40, 'left', 0), (HUS + 75, 'right', 175), (TOP - 70, 'left', 5), (25190, 'left', 10), (25205, 'left', -5), (FIN - 190, 'right', 180))]
    P += [put('kk_mile', m, 'left', 5.1, unlessBuilt=.5) for m in every(1000, 29001, 1000)] + [put('kk_cairn', m, sd, 8, clearM=2) for m, sd in ((TOP - 10, 'right'), (18900, 'right'), (27700, 'left'))]
    P += [put('kk_gabion', m + d, 'right', 6.6, clearM=0) for m in (2500, 15150, 19400) for d in (-9, -3, 3, 9)]
    PK.fill(S, [(700, 3400, [('kk_bench', 6.5, 2), ('kk_cairn', 7.5, 2), ('kk_gabion', 7, 3)]), (3600, 5100, [('kk_khubani', 9, 3), ('kk_chai', 8, 2)]), (6950, 10700, [('kk_khubani', 9, 3), ('kk_chai', 8, 2), ('kk_dukan', 8, 3)]), (11200, 14500, [('kk_khubani', 9, 3), ('kk_bench', 6.5, 2), ('kk_gabion', 7, 3)]), (14600, 21300, [('kk_cairn', 8, 2), ('kk_gabion', 7, 3), ('kk_jeep', 7, 3)]), (21500, 26400, [('kk_khubani', 9, 3), ('kk_bench', 6.5, 2), ('kk_chai', 8, 2)]), (26500, END - 250, [('kk_cairn', 8, 2), ('kk_gabion', 7, 3)])], 260)
    S['streams'] = [{'name': 'Hunza River', 'path': HUNZA_RIVER, 'widthM': 34, 'minRoadM': 16, 'belowRoadM': 4, 'color': '#7f918c'}]
    S['viewLanes'] = open_view((0, 3500, 60), (12740, 13150, 60), (14420, 14560, 60), (19800, 20200, 40), (20800, 21550, 40), (TOP - 200, TOP + 700, 60), (24950, 25700, 40), (26300, END, 60))
    S['paving'] = [pave(0, 60, 11, '#a39a8c', 'plain'), pave(GUL - 40, GUL + 220, 11, '#a39a8c', 'plain'), pave(FIN - 120, END, 14, '#a39a8c', 'plain')]
    S['lookouts'] = [{'atM': m, 'side': sd, 'widthM': 10, 'lengthM': 44, 'style': 'gravel'} for m, sd in ((TOP - 45, 'left'), (25170, 'left'))]
    S['finishView'].update(bearingDeg=66, liftM=14, pitchDeg=9, pushM=8, side='right')
    # [hunza treatment, 24 Dec 2026] each part of the ride has a file of its own (tools/hunza/<part>.py: apply(S, api)); its models: tools/hunza/kit.py, its ground: tools/hunza/ground.py
    import importlib; from hunza import Road; S['kits'].append('models/hunza/hunza.json'); api = dict(END=END, FIN=FIN, put=put, pinned=pinned, row=row, things=things, pave=pave, crowd=crowd, boards=boards, PK=PK, W=Road(), R=random.Random(524))
    S['roadKit'] = {'kit': 'models/hunza/street.json', 'items': []}; S['places']['none'] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hunza/none.json')))
    for part in ('sights', 'village', 'land'): importlib.import_module(f'hunza.{part}').apply(S, api)
    return S


# ====================================================================================== Song-Kul
def songkul():
    HER, FOR, HP, VIEW, PASS, STEP, BR2, CAMP = 1900, 5200, 7200, 14620, 17700, 22600, 29420, 30560
    S, END, FIN, R = from_template('songkul', 'transfagarasan', 'Song-Kul', 'Naryn, Kyrgyzstan',
        'Gravel, a horse’s pace and an enormous sky. From a plank bridge in a dry valley up past herders’ cottages and stands of dark, narrow spruce, then the thirty bends of the Moldo-Ashuu, stacked up a green wall to 3,225 metres. '
        'Over the top there are no more trees: only short grass, flowers, herds of horses and cloud shadows, and at the end of the road the lake, wide and blue, with white felt yurts on its shore.', 33002,
        [sight('Song-Kul', 41.7720, 75.1250, heightM=4, wideM=6000, minDeg=.1), sight('The Moldo-Ashuu wall', 41.6630, 75.0220, 3150, 1200), sight('The yurts on the shore', 41.7586, 75.1255, heightM=5, wideM=60, minDeg=1)], stone='#a89c84', preview=30750, paved=6)
    S['kits'] = ['models/nextregions/songkul.json']
    S['sound'] = {'note': 'gravel under the tyres, larks, a horse blowing, wind over the grass; at the lake dogs and a kettle', 'base': {'woods': .15, 'open': .5}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'July, clouds building', 'clouds': 'A storm over the pass', 'rain': 'Hail, then sun'}}
    S['snowLineM'] = 3950; S['treelineM'] = 2920
    S['palette'].update(grass='#7f9f4c', meadow='#93a656', rock='#8f887c', cliff='#81796d', cutRock='#9a8f7e', scree='#9a9080', sand='#b4a88e', water='#2f7fb0', shallowWater='#7fb8c4', forest='#24402c', canopy='#22392a', farmland='#8fa04e', shrub='#7f8a4a', village='#a39a80', farTint='#9db4cc', alpineScree=.7, turfNeutral=.5)
    S['lighting'] = {'windowM': 5000, 'baked': 'morning', 'sun': {'elev': 40, 'az': 212}, 'shade': [1, .62], 'tune': {'elev': 40, 'az': 212, 'top': '#2a70c4', 'horizon': '#d4e4ee', 'sun': '#fff2dc', 'hemiSky': '#eaeff4', 'hemiGround': '#94a070', 'hemiI': 1.6, 'sunI': 3.0, 'exposure': 1.07}}
    S['atmosphere'].update(fogNearM=14000, fogFarM=160000, haze=.07, airDensity=2e-5); S['vista']['clouds'] = {'count': 16, 'minM': 6000, 'maxM': 22000, 'spanM': 1800}; S['effects']['sky'] = {'clouds': .34, 'glow': .42, 'burst': 1}
    S['terrainBuild'].update(mapLakes=True, osmWater=True, minLakeHa=20, padM=9000)
    S['relief'] = {'lakeBedM': 7, 'amount': .9, 'drama': .12, 'sharpen': .9, 'gullyM': 420, 'depth': .20}
    S['rocks'] = {**S['rocks'], 'kind': 'schist', 'amount': .7, 'veg': .5, 'crags': .6}; S['scrub'] = {**S['scrub'], 'kinds': {'tussock': 3}, 'perHa': 30, 'stones': .5, 'high': {'fromM': 2600, 'kinds': {'tussock': 3}}, 'tuftTint': [.62, .80, .34], 'tuftMaxM': 3400}
    S['places'].update(buildingsM=900, trimM=5.4); S['homes'] = {'set': 'naryn', 'map': True, 'seed': 34, 'villages': [{'fromM': HER - 420, 'toM': HER + 60, 'setbackM': 14, 'everyM': 60}]}; S['frontRow'] = {'sets': []}; S.pop('poles', None)
    V = S['vegetation']; V.update(bareAboveM=2950, bareKeep=0, treeScale=[.85, 1.35], forestDensity=.9, vergeDensity=.6, coverBoost=1.2); Z = V['zones']; Z.update(dryBelowM=0, bareAboveM=2980)
    Z['bands'] = [{'maxM': 2920, 'mix': {'molid': 1}, 'wet': {'molid': .7, 'zada': .3}}, {'mix': {'molid': 1}}]; Z['alpine'] = {'molid': 1}; Z['conifer'] = {'molid': 1}; Z['broadleaf'] = {'molid': 1}; Z['town'] = {'ash': .8, 'paltin': .2}
    S['suite']['treesNote'] = 'Schrenk’s spruce, tall, narrow and dark, on the shaded slopes only; no tree above 2,900 m'
    S['treeRows'] = [row(HER - 420, HER - 40, 9, 'right', ('ash0', 'ash1'), 11), row(150, 420, 15, 'left', ('paltin0', 'ash0', 'paltin1'), 14)]
    S['life'] = {**{k: v for k, v in S['life'].items() if k != 'cows'}, 'name': 'Song-Kul', 'eagles': 5, 'ravens': 3, 'marmots': [{'atM': m, 'radiusM': 120, 'count': 4} for m in (15300, 19300, 23900)]}
    g = {'surface': 'sterrato', 'edges': False, 'centre': 0}
    S['road'] = {'markings': 'fr', 'surface': 'sterrato', 'soil': '#b09c7c', 'zones': [{**g, 'fromM': 0, 'toM': HP, 'tone': .96, 'warm': .04, 'pavedM': 6.2}, {**g, 'fromM': HP, 'toM': PASS, 'tone': .90, 'warm': .02, 'pavedM': 5.8}, {**g, 'fromM': PASS, 'toM': 30200, 'tone': .94, 'warm': .05, 'pavedM': 5.8}, {**g, 'fromM': 30200, 'toM': END, 'tone': .92, 'warm': .08, 'pavedM': 4.6}]}
    climbs(S, ('Moldo-Ashuu', 2000, PASS)); S['mountainRoad'].update(guardwalls=[], waterfalls=[]); S['hairpinWalls'] = {'minDropM': 1.6, 'parapetM': 0, 'color': '#9a8f7e', 'courses': True}
    S['raceDay'] = KG.race(FIN, END, [crowd(10, 70, .4, 1, .85, 'The bridge'), crowd(HP - 30, HP + 20, .3, 1, .85, 'The first bend'), crowd(VIEW - 30, VIEW + 30, .35, 1, .9, 'The balcony'), crowd(PASS - 60, PASS + 20, .5, 1, .95, 'Moldo-Ashuu'), crowd(FIN - 34, END - 8, .45, 1, .96, 'Song-Kul')],
                           ['JAILOO ♥', 'KYMYZ!', '3225'], 33002, kom=[(PASS, 'Moldo-Ashuu')]); S['raceDay'].pop('helicopter', None); S['raceDay'].update(barriers=[{'fromM': FIN - 30, 'toM': FIN + 12}], paint=[])
    for c in S['raceDay']['crowd']: c['barrier'] = False      # (a few dozen herders and their guests, not a stadium)
    S['boards'] = boards(KG, ('info', 60, 'Jailoo Gravel', (f'Song-Köl {FIN / 1000:.1f} km',)), ('info', HP - 160, 'Moldo-Ashuu', ('10,5 km', '3225 m')), *[('info', m, 'Moldo-Ashuu', (f'{(PASS - m) / 1000:.0f} km',)) for m in (9700, 12700, 15700)], ('col', PASS - 14, 'Moldo-Ashuu', 3225), ('info', 21200, 'Song-Köl', ('10 km',)), ('info', 29760, 'Song-Köl', ()))
    P = S['place']
    P += [put('sk_koprue', m, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=0, roadYM=.145, keep=True) for m in [22 + 3.5 * k for k in range(8)] + [BR2 - 21 + 3.5 * k for k in range(13)]]
    # the valley: wagons and hives in the grass, a lorry of hay
    P += things('sk_vagon', [(640, 'right', 15), (2760, 'left', 14), (3860, 'right', 13), (6250, 'left', 13), (19650, 'right', 18), (24600, 'left', 20)], 6, rot=8) + things('sk_aara', [(655, 'right', 24), (2780, 'left', 22), (3845, 'right', 22), (6262, 'left', 20)], 5)
    P += [put('sk_gaz', m, sd, 7, facing='along', rot=rt, clearM=4) for m, sd, rt in ((HER - 180, 'left', 0), (5700, 'right', 175), (21950, 'left', 5), (CAMP + 60, 'right', 170))] + [put('sk_ural', m, sd, 7, facing='along', rot=rt, clearM=2) for m, sd, rt in ((HER - 60, 'right', 180), (VIEW + 30, 'right', 180), (PASS + 40, 'left', 10), (CAMP + 20, 'left', 20))]
    # the pass and the balcony over the bends
    P += [put('sk_ashuu', PASS + 6, 'right', 10, clearM=4), put('sk_cairn', PASS + 26, 'right', 9, clearM=2), put('sk_cairn', PASS + 34, 'right', 13, clearM=2), put('sk_cairn', PASS - 30, 'left', 9, clearM=2), put('sk_at', PASS + 60, 'right', 15, clearM=5, rot=-20)]
    P += things('sk_cairn', [(VIEW - 14, 'right', 8), (9120, 'right', 7), (12050, 'right', 7)], 2)
    P += things('sk_vagon', [(10450, 'left', 9), (13050, 'right', 10)], 5) + things('sk_at', [(9080, 'right', 11), (VIEW + 6, 'left', 13)], 4) + things('sk_dasturkon', [(9104, 'right', 8), (14040, 'left', 8)], 2) + things('sk_boz', [(9120, 'right', 12), (14060, 'left', 12), (VIEW - 26, 'left', 13)], 4)
    P += [put('sk_tash' if k % 3 else 'sk_tash2', m, ('left', 'right')[(k * 5 + k // 3) % 2], 10 + (k * 7) % 9, clearM=5, rot=(k * 67) % 360) for k, m in enumerate((2300, 4400, 6500, 7700, 8450, 9650, 10100, 10900, 11350, 11850, 12300, 12800, 13400, 13900, 15200, 15650, 16200, 16800, 17300, 18300, 19250, 21100, 22050, 24250, 26000, 27100))]
    # summer camps on the steppe, each its own: (metre, side, how far off, yurts)
    def camp(m, sd, far, n, *extra):
        for k in range(n): P.append(put(('sk_boz', 'sk_boz', 'sk_boz2')[k % 3], m + (k - (n - 1) / 2) * 13, sd, far + (k % 2) * 7, clearM=5, rot=R.choice((-14, 0, 10, 18))))
        for a, dm, dl in extra: P.append(put(a, m + dm, sd, far + dl, clearM=9 if a == 'sk_kashaa' else 3, rot=R.choice((-10, 0, 12))))
    camp(3900, 'left', 26, 1, ('sk_bak', 9, -4), ('sk_tezek', -9, 0))
    camp(18950, 'right', 24, 2, ('sk_at', 24, -6), ('sk_tezek', -18, 2))
    camp(20450, 'left', 24, 3, ('sk_kashaa', 40, 6), ('sk_bak', 14, -8), ('sk_dasturkon', -4, -9))
    camp(22700, 'right', 22, 2, ('sk_kerege', -26, 0), ('sk_at', 22, -4), ('sk_ural', 4, -9))
    camp(19700, 'left', 20, 2, ('sk_dasturkon', 0, -8)); camp(21600, 'right', 20, 3, ('sk_tezek', 26, 0)); camp(23700, 'left', 22, 3, ('sk_at', -30, -6), ('sk_bak', 26, -4)); camp(26450, 'left', 22, 2, ('sk_vagon', 28, 0)); camp(28500, 'left', 20, 3, ('sk_kerege', 32, 2), ('sk_dasturkon', 0, -8)); camp(29900, 'left', 24, 3, ('sk_at', 30, -8), ('sk_tezek', -26, 0))
    camp(25300, 'left', 26, 4, ('sk_kashaa', -48, 2), ('sk_tezek', 32, 0), ('sk_at', 8, -16))
    camp(27600, 'right', 26, 2, ('sk_bak', 16, -4), ('sk_kashaa', 44, 8))
    # the shore: the big camps on both sides of the last bends
    camp(CAMP, 'left', 24, 4, ('sk_at', 34, -8), ('sk_dasturkon', 6, -9), ('sk_bak', -30, -4)); camp(CAMP + 40, 'right', 22, 3, ('sk_kashaa', -46, 10), ('sk_tezek', 26, 2))
    camp(CAMP + 330, 'left', 22, 5, ('sk_at', -40, -6), ('sk_dasturkon', -7, -8), ('sk_dasturkon', 14, -9), ('sk_kerege', 44, 2)); camp(CAMP + 350, 'right', 24, 4, ('sk_vagon', 36, -4), ('sk_at', -34, -8), ('sk_tezek', 0, -8), ('sk_gaz', -20, -10))
    # riders come in to watch, by the line; and the streams' gravel and stones
    P += [put('sk_chabandes', FIN - 52, 'left', 12, clearM=5, rot=12), put('sk_chabandes', FIN + 10, 'right', 14, clearM=5, rot=-15), put('sk_chabandes', PASS + 44, 'left', 12, clearM=5), put('sk_chabandes', 23150, 'right', 26, clearM=5, rot=30), put('sk_at', FIN - 88, 'right', 14, clearM=5, rot=8)]
    P += [put(a, FIN - 60 + dm, sd, l, clearM=5, rot=r) for a, dm, sd, l, r in (('sk_boz', 20, 'left', 24, 0), ('sk_boz', 34, 'left', 27, 14), ('sk_boz', 6, 'left', 28, -10), ('sk_boz', 14, 'right', 20, 6), ('sk_boz2', 30, 'right', 24, 0), ('sk_boz', 46, 'right', 21, -12))]
    P += STONES('songkul', KURTKA, 12, 150) + STONES('songkul', STEPPE_RIVER, 14, 170)
    P += [put('sk_kazyk', m, sd, 4.9, unlessBuilt=.5) for m in every(HP + 100, PASS, 100) for sd in ('right',)] + [put('sk_kazyk', m, 'left', 4.9, unlessBuilt=.5) for m in every(PASS + 200, 30001, 200)]
    KG.fill(S, [(300, 1400, [('sk_cairn', 8, 2), ('sk_tezek', 12, 3)]), (2100, HP - 200, [('sk_at1', 12, 3), ('sk_cairn', 8, 2), ('sk_bak', 10, 3)]), (HP + 200, PASS - 300, [('sk_cairn', 7, 2)]), (PASS + 300, 30000, [('sk_at1', 14, 3), ('sk_cairn', 9, 2), ('sk_at1', 20, 3), ('sk_tezek', 14, 3), ('sk_at1', 11, 3)])], 420)
    S['viewLanes'] = open_view((HP, PASS, 60)); S['paving'] = []
    S['streams'] = [{'name': 'The valley’s stream', 'path': KURTKA, 'widthM': 3.4, 'bedM': .5, 'minRoadM': 14, 'belowRoadM': 2, 'color': '#6d8583'}, {'name': 'Song-Kul’s river', 'path': STEPPE_RIVER, 'widthM': 3.6, 'bedM': .5, 'minRoadM': 14, 'belowRoadM': 1.5, 'color': '#4f7f92'}]
    S['finishView'].update(bearingDeg=12, liftM=11, pitchDeg=-3, pushM=10, side='left')
    import songkul as parts      # [songkul treatment, 26 Dec 2026] each part has a file of its own (tools/songkul/<part>.py: apply(S, api))
    return parts.dress(S, dict(put=put, KG=KG, crowd=crowd, FIN=FIN, END=END, VIEW=VIEW, PASS=PASS))


def river(rid, name, cut=None):
    """A river as mapped, downstream (tools/.cache/osm-<id>/features.json, kept in tools/sources/new-regions/wave2a-rivers.json)."""
    F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'new-regions', 'wave2a-rivers.json'); return json.load(open(F))[f'{rid}/{name}']


def STONES(rid, path, stepM, withinM):
    """Stones and gravel along a stream, piece by piece down its bed, where the road runs near it."""
    L = line(rid)[::3]; k = 111320 * math.cos(math.radians(path[0][0])); D = lambda a, b: math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * k); out, s = [], 0; R = random.Random(5)
    for a, b in zip(path, path[1:]):
        s += D(a, b)
        if s < stepM: continue
        s = 0; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = min(D(m, q) for q in L)
        if 11 < d < withinM: out.append(pinned(R.choice(('sk_shagyl', 'sk_shagyl2')), round(m[0], 6), round(m[1], 6), math.degrees(math.atan2((b[1] - a[1]) * k, (b[0] - a[0]) * 111320)) - 90 + R.choice((0, 180)) + R.uniform(-8, 8), clearM=0))
    return out


HUNZA_RIVER, KURTKA, STEPPE_RIVER = river('hunza', 'Hunza River'), river('songkul', 'Kurtka'), river('songkul', 'Steppe')
SCENES = {'hunza': hunza, 'songkul': songkul}
if __name__ == '__main__': IT.main(SCENES)
