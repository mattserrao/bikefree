#!/usr/bin/env python3
"""[grid replacements, 24 Dec 2026] The scenes of the routes that take the old grid maps' place (Skaneateles first), a first pass each: road, land, water, light,
the main sights, chapters. The polish to Pittsburgh's level comes later (claude/pittsburgh-treatment-guide.md).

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
    return S


SCENES = {'skaneateles': skaneateles}
if __name__ == '__main__': IT.main(SCENES)
