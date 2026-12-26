#!/usr/bin/env python3
"""[grid replacements, 24 Dec 2026] The scenes of the routes that take the old grid maps' place (Skaneateles first), a first pass each: road, land, water, light,
the main sights, chapters. The polish to Pittsburgh's level comes later (claude/pittsburgh-treatment-guide.md).

  eriecanal     Erie Canal         New York, United States   Camillus, the towpath under October maples, Warners, farm hills, the canal over the Nine Mile Creek Aqueduct, the climb through the old forest
  skaneateles   Skaneateles Lake   New York, United States   the village and its pier, the lake road, the climb out of the trees, the ridge, the lake from Bacon Hill

The road comes from the old map's own streets (OpenStreetMap). Models: tools/blender/fingerlakes/fingerlakes.py. Names of races are invented.
  BIKEFREE_RECORD=1 python3 tools/fingerlakes_scenes.py; python3 tools/fetch_osm_corridor.py <id>; python3 tools/fetch_open_landdata.py <id>; python3 tools/new_region.py build <id>
Far land snow: 9000,9000"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones
from region_kit import pinned
from wave2b_scenes import side_of

NY = region('us', ['GO GO GO!', 'YOU GOT THIS', 'DIG DEEP', 'ALLEZ!', 'ALMOST THERE', 'NICE CLIMB'], ['#1f4f9a', '#c8322a', '#f2efe6', '#2f6b3a', '#e0a03a'], [['us'], ['h', '#1d3f66', '#9fb4c8', '#1d3f66']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('vx_sedan', 'vx_suv', 'vx_pickup'), 'appalachia')
WOODS = {'amaple': .34, 'aoak': .2, 'tulip': .14, 'ahemlock': .16, 'awalnut': .1, 'sycamore': .06}
VIEWS = [(2240, 2480), (4800, 5040), (6160, 6400), (8240, 8480), (14880, 15200)]      # (the look-outs over the lake, all to the right)
LAKE = 263.3      # (Skaneateles Lake's height, metres)


def summer(S):
    """Midsummer in upstate New York: maples, oaks, hemlock in the gullies; lawns, hayfields, Queen Anne's lace and chicory by the road"""
    S['packs'] = ['appalachia', 'lowland', 'alps', 'france']
    V = S['vegetation']; V.update(cover=['lawnA', 'oldfield', 'oldfield', 'queenanne', 'lawnA', 'chicory'], canopyM=16, forestDensity=.78, windows={'atLengthM': 240, 'downhill': True, 'downhillM': 260, 'everyM': 520, 'keep': .1, 'lengthM': 240, 'reachM': 420}); Z = V['zones']
    grass = [['oldfield', .4], ['lawnA', .85], ['oldfield', 1]]
    Z.update(pack='appalachia', bands=[{'mix': WOODS, 'wet': {'sycamore': .4, 'ahemlock': .4, 'amaple': .2}}], broadleaf=WOODS, conifer={'ahemlock': .8, 'amaple': .2}, alpine={'amaple': 1}, town={'amaple': .6, 'aoak': .25, 'sycamore': .15},
             crowns={'amaple': [4.6, 3.6], 'aoak': [5.6, 4], 'tulip': [4, 6], 'ahemlock': [3, 1.5], 'awalnut': [5, 4], 'sycamore': [6, 5]}, grasses={k: grass for k in ('east', 'alpine', 'subalpine', 'valley')}, under=['fern', 'amoss', 'oldfield', 'amoss'])
    Z['roles'].update(broadCrowns='amaple|aoak|sycamore|awalnut', giants='tulip|sycamore|ahemlock|aoak', snag=['ahemlock0', 'ahemlock1'], regrowth=['amaple0', 'aredbud0'], openPlant=['sumacA', 'sumacA'], moistShrub=['spicebush', 'spicebush'], fireweed='goldenrodA', dryPlant='chicory')
    S['suite'] = {'kit': 'common', 'note': 'the common suite with the Northeast’s grown trees', 'treesNote': 'July: sugar maple, red oak, tulip tree, hemlock in the gullies', 'clouds': .4, 'vergeCards': {'density': .3, 'flowers': .07, 'outM': 10, 'tint': ['#7f9a4e', '#93a65a', '#6f8c46', '#a4a862']},
                  'trees': {**{f'{a}{k}': b for a, b in (('amaple', 'sugarmaple'), ('aoak', 'redoak'), ('tulip', 'tuliptree'), ('ahemlock', 'hemlock'), ('awalnut', 'blackwalnut'), ('sycamore', 'sycamoreA'), ('aredbud', 'redbud')) for k in (0, 1)}, 'hazel': 'hazel', 'awillow': 'dogwood', 'ajuniper': 'juniper'}}
    S['palette'].update(grass='#6f9142', meadow='#8a9e50', forest='#3f6334', canopy='#38592e', farmland='#8f9a4e', hay='#b8ad62', shrub='#557a3c', water='#3f6f86', shallowWater='#6fa09a', turfNeutral=.35, village='#a59d8e', villageAmount=.5, rock='#8a857a', cliff='#7d786e', sand='#a89f8c')


def skaneateles():
    SHORE, FARM, NUN, RIDGE, LAST = 1500, 6000, 9700, 14300, 19900
    S, END, FIN, R = from_template('skaneateles', 'flanders', 'Skaneateles Lake', 'New York, United States',
        'A summer evening on the cleanest of the Finger Lakes. Roll out past the blue inn and the long white pier, then follow the east shore under old maples, with sails and boathouses below. The road turns up through the hemlocks, '
        'comes out among barns and hayfields high above the water, and ends on Bacon Hill with the whole lake shining beneath you.', 34001,
        [sight('The pier at Clift Park', 42.9447, -76.4292, heightM=5, wideM=150, minDeg=2), sight('The inn by the lake', 42.94542, -76.43117, heightM=16, wideM=34, minDeg=4), sight('The far shore', 42.8650, -76.3900, topM=400, wideM=3000, minDeg=1)],
        stone='#a8a49a', preview=17600, paved=7)
    S['kits'] = ['models/fingerlakes/skaneateles.json', 'models/vehicles/style.json', 'models/life/boats.json']; summer(S)
    S['sound'] = {'note': 'halyards tapping on masts, a screen door, crickets and red-winged blackbirds, a tractor over the hill, cows at the gate', 'base': {'woods': .3, 'open': .36}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear July evening', 'clouds': 'Cloud over the lake', 'rain': 'Summer rain'}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'windowM': 6000, 'baked': 'golden', 'shade': [1, .62], 'sun': {'elev': 17, 'az': 284}, 'tune': {'elev': 17, 'az': 284, 'top': '#3f7cc0', 'horizon': '#e4dcc8', 'sun': '#ffdba8', 'hemiSky': '#e8eaea', 'hemiGround': '#8a9466', 'hemiI': 1.65, 'sunI': 3.1, 'exposure': 1.1}}
    S['atmosphere'].update(fogNearM=5000, fogFarM=60000, airDensity=7e-5, air=.3); S['vista']['haze'] = {'strength': .24, 'rangeM': 14000, 'falloffM': 1200, 'blue': .5}
    S['terrainBuild'].update(lakes=True, mapLakes=True, osmWater=True, minLakeHa=2, padM=9000, fineM=1000, mapLakeLevels={'Skaneateles Lake': LAKE}, mapLakesSkip=['Finger Lakes']); S['water'] = {'lakeReachM': 14000}
    S['places'].update(buildingsM=420, trimM=5.4, powerM=0); S['osm'].update(corridorM=1200); S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; S['road']['markings'] = 'us'
    US_ = {'edges': True, 'centre': 1, 'pavedM': 7, 'patches': .12}; zones(S, (0, SHORE - 200, {**US_, 'surface': 'fresh', 'tone': 1.1, 'pavedM': 8.4}), (SHORE - 200, NUN, {**US_, 'surface': 'worn', 'tone': 1.12}), (NUN, END, {'surface': 'worn', 'tone': 1.18, 'pavedM': 6.2, 'centre': .8, 'patches': .25, 'edges': False}))
    climbs(S, ('Nunnery Road', NUN - 200, 10350), ('The ridge', RIDGE, 15000))
    S['homes'] = {'set': 'northeast', 'map': [[SHORE - 100, END]], 'seed': 71, 'place': [{'asset': a, 'atM': m, 'side': s, 'offM': o, 'turn': t} for a, m, s, o, t in (
        ('ne_church', 571, 'right', 30, 0), ('ne_church', 640, 'left', 28, 0), ('ne_store', 13225, 'left', 15, 0), ('ne_church', 13275, 'left', 26, 0), ('ne_capecod', 13190, 'left', 18, 0), ('ne_farmhouse', 13310, 'right', 17, 0), ('ne_colonial', 13350, 'left', 18, 0), ('ne_victorian', 900, 'right', 24, 0), ('ne_colonial', 1080, 'right', 26, 0), ('ne_victorian', 1290, 'left', 22, 0), ('ne_colonial', 2150, 'right', 34, 0), ('ne_victorian', 3050, 'right', 36, 0),
        ('ne_barn', 7450, 'left', 34, 18), ('ne_farmhouse', 7490, 'left', 22, 0), ('ne_barn', 11020, 'left', 32, -16), ('ne_farmhouse', 11065, 'left', 20, 0), ('ne_barn', 12950, 'right', 36, 20), ('ne_farmhouse', 13000, 'right', 21, 0),
        ('ne_barn', 16420, 'left', 30, 14), ('ne_farmhouse', 16465, 'left', 20, 0), ('ne_barn', 18650, 'right', 34, -14), ('ne_farmhouse', 18700, 'right', 21, 0), ('ne_barn', END - 420, 'left', 34, 20), ('ne_farmhouse', END - 370, 'left', 22, 0))]}
    S['homes']['place'] += [{'asset': a, 'atM': m, 'side': s, 'offM': o, 'turn': t} for a, m, s, o, t in (('fm_silo', 7430, 'left', 48, 0), ('fm_silo', 11000, 'left', 46, 0), ('fm_silo', 12930, 'right', 50, 0), ('fm_silo', 16400, 'left', 44, 0), ('fm_silo', 18630, 'right', 48, 0), ('fm_silo', END - 440, 'left', 48, 0),
        *[('fm_mais', m + 26 * k, s, 18 + 25 * j, 0) for m, s, n in ((8300, 'left', 5), (10700, 'right', 5), (13250, 'left', 5), (15700, 'left', 6), (17150, 'left', 5), (19150, 'left', 5)) for k in range(n) for j in range(2)],
        *[('fm_rotoballe', m, s, o, 30) for m, s, o in ((6600, 'left', 20), (6650, 'left', 34), (8900, 'right', 22), (12250, 'right', 20), (12290, 'right', 34), (14950, 'right', 22), (16900, 'right', 20), (16950, 'right', 33), (18200, 'right', 21), (21100, 'right', 24), (21150, 'right', 38))],
        *[('fm_meli', m + 20 * k, 'left', 17, 0) for m in (5600, 14000) for k in range(4)], ('fm_trattore', 13130, 'right', 14, 30), ('fm_trattore', 18900, 'right', 15, -20))]
    S['frontRow'] = {'sets': []}; S['poles'] = {'side': 'left', 'spacingM': 48, 'lateralM': 6.8}; S['buildingKit']['styles'] = [{'preset': 'cny-village', 'fromM': 0, 'toM': SHORE}, {'preset': 'cny-farmhouse', 'fromM': SHORE}]
    S['rocks'] = {'kind': 'bedded', 'amount': .2, 'crags': 0}; S['scrub'] = {'kinds': {'bracken': 2, 'bush': 1, 'tussock': 1}, 'perHa': 55, 'stones': 0, 'tufts': .8, 'tuftTint': [.56, .78, .32], 'edge': {'bush': 3, 'sapling': 2, 'bracken': 3}}
    S['raceDay'] = NY.race(FIN, END, [crowd(0, 460, .5, 2, .85, 'Skaneateles'), crowd(10240, 10380, .6, 2, .9, 'The top of Nunnery Road'), crowd(14900, 15060, .5, 1, .88, 'The overlook'), crowd(FIN - 260, END, 1.0, 3, .95, 'Bacon Hill')],
                           ['SKANEATELES', 'LAKE LAP', 'BACON HILL', 'FINGER LAKES'], 34001, kom=[(10350, 'Nunnery Road'), (15050, 'The overlook')])
    S['boards'] = [{**b, 'front': True} for b in boards(NY, ('info', 60, 'Finger Lakes Evening Classic', (f'Bacon Hill {END / 1000:.1f} km',)), ('town', 110, 'Skaneateles', ()), ('town', 13120, 'Borodino', ()), ('info', 1420, 'East Lake Road', ('Lake shore',)), ('info', NUN - 380, 'Nunnery Road', ('Climb 0.7 km',)), ('info', 14850, 'Lake view', ()), ('info', 19950, 'Bacon Hill', ('1.8 km',)))]
    P = S['place']
    # the village's lake front
    P += [pinned('sk_inn', 42.945395, -76.431200, 158, clearM=22, scale=1.0), pinned('sk_gazebo', 42.94530, -76.42990, 180, clearM=6), {**pinned('sk_pier', 42.94530, -76.42953, 65, clearM=6), 'yAbs': LAKE + 1.5}]
    boats = [(42.9443, -76.4303, 'mv_sailboat', 20), (42.9438, -76.4311, 'mv_sailboat', 200), (42.9434, -76.4297, 'mv_sailboat', 35), (42.9441, -76.4276, 'mv_sailboat', 190), (42.9436, -76.4266, 'mv_launch', 80), (42.9431, -76.4283, 'mv_sailboat', 15), (42.9449, -76.4289, 'mv_rowboat', 120), (42.9440, -76.4252, 'mv_launch', 40)]
    P += [{**pinned(a, la, lo, b, clearM=1), 'yAbs': LAKE} for la, lo, a, b in boats]
    P += NY.parked(R, [(140, 'left'), (150, 'left'), (240, 'left'), (250, 'left'), (262, 'left'), (400, 'left'), (520, 'right'), (700, 'left'), (7480, 'left'), (11080, 'left'), (13020, 'right'), (14930, 'right'), (14940, 'right'), (18710, 'right'), (END - 340, 'left')], 7.2)
    S['treeRows'] = [row(620, SHORE - 60, 9, 'both', ('amaple0', 'amaple1', 'aoak0'), 17), row(SHORE + 60, 3300, 9.5, 'left', ('amaple0', 'amaple1', 'aoak0'), 21), row(3500, 5300, 9.5, 'left', ('amaple1', 'aoak1'), 26), row(12960, 13160, 9.5, 'left', ('amaple0', 'amaple1'), 16), row(18600, 18800, 9.5, 'left', ('amaple0', 'amaple1'), 16)]
    S['viewLanes'] = open_view(*[(a - 40, b + 40, 150) for a, b in VIEWS], (13480, 14020, 70), (17600, 18000, 90), (19850, 21000, 110), (END - 900, END, 60)) + json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'skaneateles-views.json')))      # (tools/view_fan.py: the woods that would hide the lake)
    S['places']['none'] = [[*side_of('skaneateles', m, q), r] for a, b in VIEWS for m in range(a, b + 1, 80) for q, r in ((75, 50), (165, 65), (290, 80))] + [[42.94505, -76.42985, 75], [42.94512, -76.42890, 45], [*side_of('skaneateles', 13226, 12), 13]]      # (Clift Park is a lawn; where the road looks out over the lake no house stands in the view)
    S['paving'] = [pave(20, 460, 9, '#b4b0a6'), pave(FIN - 80, END, 12, '#a8a296')]
    old_town(S, [(205, 430, None, {'sides': ['left']}), (296, 420, None, {'sides': ['right']})], region='mainstreet', seed=81, sun=(17, 284), baked='golden', colours=S['lighting']['tune'], light=False)
    S['finishView'].update(bearingDeg=304, liftM=16, pushM=12, side='right', clearM=300)
    from skaneateles import dress      # [skaneateles treatment, 24 Dec 2026] tools/skaneateles/
    return dress(S, {'END': END, 'FIN': FIN, 'R': R, 'row': row, 'zones': zones, 'crowd': crowd, 'race': lambda c: NY.race(FIN, END, c, ['SKANEATELES'], 34001), 'boards': lambda *b: boards(NY, *b), 'parked': lambda q: NY.parked(R, q, 8.0)})


def october(S):
    """The same woods in the second week of October: sugar maples in orange and gold, oaks in russet, hemlocks dark between them (after summer(S))"""
    S['season'] = 'fall'; V = S['vegetation']; V['cover'] = ['lawnA', 'oldfield', 'oldfield', 'goldenrodA', 'lawnA']; Z = V['zones']; mix = {'amaple': .46, 'aoak': .18, 'tulip': .14, 'ahemlock': .1, 'awalnut': .07, 'sycamore': .05}
    Z.update(bands=[{'mix': mix, 'wet': {'sycamore': .4, 'amaple': .4, 'ahemlock': .2}}], broadleaf=mix, conifer={'ahemlock': .6, 'amaple': .4}, town={'amaple': .7, 'aoak': .2, 'sycamore': .1})
    S['suite']['treesNote'] = 'October: sugar and red maple, red and scarlet oak at their peak, hemlock between them'; S['suite']['vergeCards'] = {'density': .25, 'flowers': .02, 'outM': 10, 'tint': ['#8a9a50', '#a39a55', '#7a8c48', '#b0903e']}
    S['palette'].update(grass='#86964a', meadow='#a59c56', forest='#94702c', canopy='#b0702a', farmland='#b09a58', hay='#c0a45c', shrub='#96702f', turfNeutral=.3)


def eriecanal():
    TOW, OFF, WAR, FARM, HILL, BACK, AQ, PARK, TRAIL = 1910, 5290, 6260, 8000, 10650, 15810, 17130, 18840, 22090; WATER = 124.2
    S, END, FIN, R = from_template('eriecanal', 'flanders', 'Erie Canal', 'New York, United States',
        'October in the canal country. Out of Camillus and onto the towpath, straight and quiet, with the old Erie Canal beside you under burning maples. Over the farm hills by Warners, past pumpkins and cut corn, then back to the water: '
        'the canal crosses Nine Mile Creek on a stone aqueduct, and you cross with it. Past the canal store, and up through the old forest to an open hilltop.', 34002,
        [sight('The Erie Canal', 43.0640, -76.3185, heightM=4, wideM=400, minDeg=2), sight('The Nine Mile Creek Aqueduct', 43.05899, -76.28567, heightM=9, wideM=52, minDeg=4), sight('The canal store', 43.05250, -76.30290, heightM=9, wideM=18, minDeg=4)], stone='#a8a49a', preview=TOW + 900, paved=6.8)
    S['kits'] = ['models/fingerlakes/erie.json', 'models/vehicles/style.json', 'models/life/boats.json']; summer(S); october(S)
    S['sound'] = {'note': 'gravel under the tyres, geese overhead, leaves coming down, a mule bell at the canal park', 'base': {'woods': .34, 'open': .3}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'October morning', 'clouds': 'Grey over the canal', 'rain': 'Autumn rain'}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'windowM': 6000, 'baked': 'golden', 'shade': [1, .62], 'sun': {'elev': 22, 'az': 138}, 'tune': {'elev': 22, 'az': 138, 'top': '#3a78bc', 'horizon': '#ead9bc', 'sun': '#ffd9a2', 'hemiSky': '#ece8e0', 'hemiGround': '#a08c5e', 'hemiI': 1.6, 'sunI': 3.0, 'exposure': 1.1}}
    S['atmosphere'].update(fogNearM=4000, fogFarM=50000, airDensity=8e-5, air=.34); S['vista']['haze'] = {'strength': .26, 'rangeM': 12000, 'falloffM': 1200, 'blue': .4}
    water = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'eriecanal-water.json'))); canal = {'widthM': 12.5, 'minRoadM': 16, 'roadKeepM': 5, 'levelM': WATER, 'bedM': 1.2, 'color': '#1f2c22', 'bank': False, 'mirror': '#5a4a26', 'leaves': .8}
    S['streams'] = [{**canal, 'name': 'Erie Canal', 'path': water['west']}, {**canal, 'name': 'Erie Canal, the canal park', 'path': water['mid']}, {**canal, 'name': 'Erie Canal, east', 'path': water['east']}, {'name': 'Nine Mile Creek', 'path': water['creek'], 'widthM': 9, 'bedM': .9, 'minRoadM': 12, 'belowRoadM': 5.5, 'color': '#4f5f4c'}]
    S['bridges'] = [{'fromM': AQ - 34, 'toM': AQ + 34, 'name': 'Nine Mile Creek'}]
    S['terrainBuild'].update(lakes=True, mapLakes=True, osmWater=False, minLakeHa=90, padM=8000, fineM=1000, mapLakesSkip=['Finger Lakes']); S['water'] = {'lakeReachM': 14000}
    S['places'].update(buildingsM=420, trimM=5.0, powerM=0); S['osm'].update(corridorM=1200); S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}; S['places']['none'] = [[*side_of('eriecanal', PARK + d, 20), 20] for d in (-20, 10, 40)]      # (the canal store stands there)
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; S['road']['markings'] = 'us'
    US_ = {'edges': True, 'centre': 1, 'pavedM': 7, 'patches': .12}; lane = {'surface': 'worn', 'tone': 1.16, 'pavedM': 6.2, 'centre': .8, 'patches': .25, 'edges': False}; tow = {'surface': 'gravel', 'tone': 1.25, 'warm': .16, 'pavedM': 4.2, 'centre': 0, 'patches': 0, 'edges': False}
    zones(S, (0, 1500, {**US_, 'surface': 'fresh', 'tone': 1.1}), (1500, TOW, lane), (TOW, OFF, tow), (OFF, FARM, {**US_, 'surface': 'worn', 'tone': 1.12}), (FARM, 13980, lane), (13980, BACK, {**US_, 'surface': 'worn', 'tone': 1.12}), (BACK, PARK + 180, tow), (PARK + 180, TRAIL, lane), (TRAIL, END, {**tow, 'warm': .3, 'pavedM': 3.8}))
    climbs(S, ('Pottery Hill', 9300, 10900), ('Camillus Forest', TRAIL + 700, END - 60))
    H = [('ne_church', 215, 'left', 24, 0), ('ne_store', 60, 'left', 14, 0), ('ne_store', 90, 'right', 14, 0), ('ne_victorian', 460, 'right', 18, 0), ('ne_colonial', 560, 'left', 20, 0), ('ne_victorian', 1420, 'right', 22, 0), ('ne_store', WAR - 180, 'right', 15, 0), ('ne_church', WAR + 120, 'left', 26, 0)]
    for m, sd in ((7000, 'left'), (8600, 'right'), (9900, 'left'), (11300, 'right'), (12500, 'left'), (13300, 'right'), (14600, 'left'), (20500, 'right'), (21600, 'left')): H += [('ne_barn', m, sd, 34, 16), ('ne_farmhouse', m + 46, sd, 20, 0), ('fm_silo', m - 22, sd, 47, 0)]
    for m, sd, n in ((7300, 'right', 6), (8900, 'left', 6), (11600, 'left', 6), (12800, 'right', 5), (14900, 'right', 6), (20800, 'left', 5)): H += [('fm_mais', m + 26 * k, sd, 18 + 25 * j, 0) for k in range(n) for j in range(2)]
    H += [('fm_rotoballe', m, sd, o, 30) for m, sd, o in ((7800, 'left', 20), (7850, 'left', 33), (9500, 'right', 21), (10300, 'right', 20), (10350, 'right', 34), (12050, 'right', 21), (13700, 'left', 20), (13750, 'left', 33), (21000, 'right', 20), (21050, 'right', 34))] + [('fm_meli', m + 20 * k, sd, 17, 0) for m, sd in ((10950, 'left'), (19900, 'right')) for k in range(5)] + [('fm_trattore', 9000, 'right', 14, 30), ('fm_trattore', 13400, 'left', 15, -20)]
    S['homes'] = {'set': 'northeast', 'map': [[1500, END]], 'seed': 72, 'place': [{'asset': a, 'atM': m, 'side': sd, 'offM': o, 'turn': t} for a, m, sd, o, t in H]}
    S['frontRow'] = {'sets': []}; S['poles'] = {'side': 'left', 'spacingM': 48, 'lateralM': 6.8, 'gaps': [[TOW - 60, OFF + 40], [BACK - 40, PARK + 160], [TRAIL - 60, END]]}; S['buildingKit']['styles'] = [{'preset': 'cny-village', 'fromM': 0, 'toM': 1500}, {'preset': 'cny-farmhouse', 'fromM': 1500}]
    S['rocks'] = {'kind': 'bedded', 'amount': .15, 'crags': 0}; S['scrub'] = {'kinds': {'bracken': 2, 'bush': 1, 'tussock': 2}, 'perHa': 60, 'stones': 0, 'tufts': .8, 'tuftTint': [.66, .70, .32], 'edge': {'bush': 3, 'sapling': 2, 'bracken': 3}}
    S['raceDay'] = NY.race(FIN, END, [crowd(0, 200, .5, 2, .85, 'Camillus'), crowd(WAR - 60, WAR + 100, .5, 2, .88, 'Warners'), crowd(10700, 10860, .5, 2, .9, 'Pottery Hill'), crowd(PARK - 60, PARK + 120, .4, 1, .88, 'The canal park'), crowd(FIN - 200, END, 1.0, 3, .95, 'Camillus Forest')],
                           ['LOW BRIDGE', 'TOWPATH', 'CAMILLUS', '15 MILES'], 34002, kom=[(10860, 'Pottery Hill'), (END - 60, 'Camillus Forest')])
    S['boards'] = [{**b, 'front': True} for b in boards(NY, ('info', 60, 'Canal Country Classic', (f'Camillus Forest {END / 1000:.1f} km',)), ('town', 130, 'Camillus', ()), ('info', TOW - 120, 'Erie Canal towpath', ('Gravel 3.4 km',)), ('town', WAR - 260, 'Warners', ()), ('info', BACK - 160, 'Erie Canal towpath', ('Gravel 3.2 km',)), ('info', AQ - 160, 'Nine Mile Creek Aqueduct', ('Built 1841',)), ('info', TRAIL - 120, 'Camillus Forest', ('Climb to the finish',)))]
    P = S['place']
    P += [{**pinned('er_aqueduct', *side_of('eriecanal', AQ, -14), 162, clearM=30), 'yAbs': WATER}, put('er_store', PARK + 30, 'right', 13, clearM=16, unlessBuilt=0)]
    P += [{**pinned('mv_canalboat', *side_of('eriecanal', m, -14), b, clearM=1), 'yAbs': WATER} for m, b in ((PARK + 10, 70), (2700, 148))] + [{**put('er_bridge', m, 'left', 14, facing='along', rot=0, clearM=8, unlessBuilt=2)} for m in (3560, 16480)]
    P += things('er_sign', [(TOW + 30, 'right', 6), (OFF - 40, 'right', 6), (BACK + 40, 'right', 6), (AQ - 90, 'right', 8), (PARK - 30, 'right', 8), (TRAIL + 40, 'right', 5.5)], 3)
    P += NY.parked(R, [(110, 'left'), (150, 'right'), (440, 'left'), (WAR - 90, 'left'), (WAR + 60, 'right'), (8650, 'right'), (11350, 'right'), (PARK + 70, 'right'), (PARK + 78, 'right'), (21650, 'left')], 7.0)
    maple = ('amaple0', 'amaple1', 'amaple0', 'aoak0'); S['treeRows'] = [row(TOW + 60, OFF - 60, 7.5, 'right', maple, 15), row(TOW + 60, OFF - 60, 25, 'left', maple, 15), row(BACK + 60, AQ - 90, 7.5, 'right', maple, 15), row(BACK + 60, AQ - 90, 25, 'left', maple, 15), row(AQ + 90, PARK - 60, 7.5, 'right', maple, 15), row(AQ + 90, PARK - 60, 25, 'left', maple, 15), row(480, 1200, 9.5, 'both', maple, 22), row(12950, 13250, 9.5, 'left', maple, 16)]
    S['viewLanes'] = open_view((7500, 7950, 70), (10700, 11200, 80), (11750, 12200, 70), (13600, 14000, 70), (AQ - 80, AQ + 80, 60), (PARK - 60, PARK + 140, 40), (END - 330, END, 120)) + json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources', 'eriecanal-views.json')))
    S['paving'] = [pave(20, 200, 9, '#b4b0a6'), pave(PARK - 10, PARK + 80, 12, '#b0a48c')]
    old_town(S, [(30, 175)], region='mainstreet', seed=82, sun=(22, 138), baked='golden', colours=S['lighting']['tune'], light=False)
    S['finishView'].update(bearingDeg=62, liftM=18, pushM=12, side='right', clearM=300)
    from eriecanal import dress      # [eriecanal treatment, 25 Dec 2026] tools/eriecanal/
    return dress(S, {'END': END, 'FIN': FIN, 'R': R, 'row': row, 'zones': zones, 'crowd': crowd, 'race': lambda c: NY.race(FIN, END, c, ['TOWPATH'], 34002), 'boards': lambda *b: boards(NY, *b), 'parked': lambda q: NY.parked(R, q, 8.0)})


SCENES = {'skaneateles': skaneateles, 'eriecanal': eriecanal}
if __name__ == '__main__': IT.main(SCENES)
