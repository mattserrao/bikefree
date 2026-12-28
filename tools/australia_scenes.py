#!/usr/bin/env python3
"""[australia, 17 Dec 2026] Writes the Australia row's four scenes: the Twelve Apostles, Silverton and Mundi Mundi, Falls Creek, Sydney.

Owner, 17 Dec: "Australia and Morocco. Ask questions to define them out." Answers: both without stopping, on separate branches; kit from the
landscape and wildlife (wattle gold, eucalyptus green, red earth, surf blue; no Aboriginal designs); Sydney finishes at the Opera House at blue
hour, one lap; a few animals, true to life, mostly at Silverton, nothing crossing the road; a second start at Bogong; crowds at each finish and at
the Opera House; riders keep right. Lights as on the "Nine more regions" page: a stormy swell with the sun breaking through; sunset over the
plain; cool morning fog in the valley; blue hour with the city's lights on the water.

It stands on tools/italy_scenes.py's base and the New Zealand, Norway and South Africa rows' helpers; plants: the "southern" pack.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/southern/southern.py    the kits
  python3 tools/australia_scenes.py             these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow 5000,6000 --cellM 300
  python3 tools/build_far_city.py sydney
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (17 Dec 2026). The sun is in the north here.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import newzealand_scenes as N
import norway_scenes as NO
import southafrica_scenes as ZA
import spain_scenes as E
from italy_scenes import FINISH_VIEW, ITA_CROWNS, ITA_TREES, kit, put
from france_scenes import pinned, road_spots
from japan_scenes import line

AU, WAT, SRF, RED = ['au'], ['h', '#f2b92e', '#f7f4ea', '#2f6b4a'], ['h', '#2f86a8', '#f7f4ea', '#f2b92e'], ['h', '#b5502e', '#f7f4ea', '#e8b04a']
WORDS = ['GO GO GO!', 'GO YOU GOOD THING', 'RIPPER!', 'TOO EASY', 'ON YA MATE', 'DIG DEEP', 'NO WORRIES', 'HAVE A GO', 'SEND IT', 'LEGEND!', 'SNAGS AFTER']
CARS = ('au_kar', 'au_ute', 'au_karb', 'au_kar')
SP = ('alpineash', 'redgum', 'snowgum', 'mulga', 'norfolk', 'fig')
TREES = {**ITA_TREES, **{f'{s}{i}': s for s in SP for i in (0, 1)}}
CROWNS = {**ITA_CROWNS, 'alpineash': [4.2, 14], 'redgum': [6, 6], 'snowgum': [3.4, 3], 'mulga': [2.6, 2.4], 'norfolk': [3.4, 6], 'fig': [9, 5]}
ROLES = {'snag': ['redgum1', 'alpineash1'], 'regrowth': ['snowgum1', 'redgum1'], 'fireweed': 'everlasting', 'log': ['tor0', 'tor0'], 'stump': 'tor0', 'moss': 'lawn', 'branch': 'tussock', 'stone': 'tor0', 'creekShrub': 'teatree', 'dryShrub': 'coastbush',
         'moistShrub': ['teatree', 'wattle'], 'krummholz': ['banksia', 'teatree'], 'chute': ['heath', 'tussock'], 'talus': ['tor0', 'tor1'], 'openPlant': ['wattle', 'heath'], 'dryPlant': 'heath', 'giants': 'alpineash|redgum|fig', 'broadCrowns': 'redgum|fig|snowgum'}
COAST = {**ROLES, 'log': ['limestone0', 'limestone0'], 'stump': 'limestone0', 'stone': 'limestone0', 'talus': ['limestone0', 'limestone1'], 'snag': ['redgum1', 'norfolk1'], 'openPlant': ['coastbush', 'banksia']}
OUTB = {**ROLES, 'log': ['ironstone0', 'ironstone0'], 'stump': 'ironstone0', 'stone': 'ironstone0', 'talus': ['ironstone0', 'ironstone1'], 'snag': ['mulga1', 'redgum1'], 'regrowth': ['mulga0', 'mulga1'], 'creekShrub': 'saltbush', 'dryShrub': 'bluebush', 'moistShrub': ['saltbush', 'spinifex0'], 'krummholz': ['saltbush', 'bluebush'], 'chute': ['spinifex0', 'bluebush'],
        'openPlant': ['saltbush', 'spinifex0'], 'dryPlant': 'bluebush', 'moss': 'drygrass', 'branch': 'spinifex1'}
SWAP = {'alpineflowers': 'everlasting', 'sage': 'heath', 'shrub0': 'wattle', 'shrub1': 'teatree', 'rock0': 'tor0', 'rock1': 'tor1', 'fern': 'tussock', 'grass': 'lawn', 'beargrass': 'kangaroograss', 'paintbrush': 'everlasting', 'glacierlily': 'paperdaisy', 'huckleberry': 'heath', 'lupine': 'paperdaisy'}
SET = {'': (ROLES, {}, {'snowgum': 1}, ['tussock', 'kangaroograss', 'heath', 'lawn']), 'coast': (COAST, {'rock0': 'limestone0', 'rock1': 'limestone1', 'shrub0': 'coastbush', 'shrub1': 'banksia'}, {'norfolk': 1}, ['coastbush', 'tussock', 'kangaroograss', 'lawn']),
       'outback': (OUTB, {'rock0': 'ironstone0', 'rock1': 'ironstone1', 'shrub0': 'saltbush', 'shrub1': 'bluebush', 'grass': 'drygrass', 'fern': 'drygrass', 'sage': 'bluebush', 'huckleberry': 'bluebush', 'lupine': 'desertpea'}, {'mulga': 1}, ['bluebush', 'drygrass', 'saltbush', 'drygrass'])}
every, water, sides = range, NO.water, ZA.sides


def base(rid, title, region, desc, seed, kits):
    S = N.base(rid, title, region, desc, seed, kits); S['packs'] = ['southern', 'italia', 'alps']; S['places'].update(powerM=0); S['biome'] = 'coast'; return S


def scrub(land, bands, town, woods, conifer, cover, grasses, **o):
    V = N.bush(bands, town, woods, conifer, cover, grasses, **o); r, s, a, u = SET[land]
    V['zones'].update(pack='southern', crowns=CROWNS, alpine=a, roles=r, swap={**SWAP, **s}, under=u); return V


def wood(clouds, note, density, tint, flowers=.04): S = N.suite(clouds, note, density, tint, flowers); S.update(note='the common suite with Australia’s grown trees', trees=TREES); return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o); R['labels'] = {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#2f6b4a', '#f2b92e', '#2f86a8', '#b5502e', '#f7f4ea']; return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'au', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'au', 'title': title, 'lines': list(lines)}
def alt(m, title, a=0, *lines, side='left'): return {'atM': m, 'kind': 'col', 'style': 'au', 'title': title, 'alt': a, 'lines': list(lines), 'side': side}
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def fences(R, spans, lat=8, gap=.03): return [put('au_fence', round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=3) for a, b, sd in spans for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))] if R.random() > gap]
def rail(a, b, sd, lat=6.6): return [put('au_rail', round(m, 1), sd, lat, facing='along', rot=90, roadYM=-.1, lean=True, unlessBuilt=3) for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))]]
def lamps(a, b, step=42, lat=5.8): return [put('au_lamp', m, ('left', 'right')[k % 2], lat, unlessBuilt=.5) for k, m in enumerate(every(a, b, step))]
def things(name, spots, clear=5, **o): return [put(name, m, sd, l, clearM=clear, unlessBuilt=min(clear, 4), **o) for m, sd, l in spots]


# ====================================================================================== the Twelve Apostles
def apostles():
    END = (len(line('apostles')) - 1) * 10; FIN = END - 60; R = random.Random(141); GIB, TWE, VIS, LOC, RUT, SEN = 5650, 6250, 6620, 10220, 12030, 15160
    S = base('apostles', 'Twelve Apostles', 'Victoria, Australia',
             'The Great Ocean Road where it runs out of land. From the pub at Princetown over the hills behind the beach, then out along the top of the cliffs with the Southern Ocean thumping in below and the Twelve Apostles standing in the surf. Short climbs, long sweeps, the wind off the water; past the gorge where the Loch Ard went down, and into Port Campbell for a sprint above the bay.', 14101, ['models/southern/apostles.json'])
    S['treelineM'] = 4000; S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=420, trimM=5.4)
    S['terrainBuild'].update(coastline='s', coastlineAll=True, lakeOffRoadM=24, padM=9000, minLakeHa=1)
    S['sound'] = {'note': 'surf booming under the cliffs, wind in the coast scrub, magpies inland; a crowd at Port Campbell', 'base': {'woods': .12, 'open': .62}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 24, 'az': 292}, 'windowM': 6000, 'tune': {'exposure': 1.12, 'top': '#3f5e7c', 'horizon': '#d4d6cc', 'sun': '#ffe6b8', 'hemiSky': '#d6e0ea', 'hemiGround': '#9a9684', 'hemiI': 1.35, 'sunI': 1.45}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.04, 'contrast': .12, 'warm': 0, 'lift': .01, 'sun': 1.16, 'sky': .92}}
    S['palette'] = {**S['palette'], 'grass': '#8c9460', 'meadow': '#979c68', 'rock': '#c8a06c', 'cliff': '#cda066', 'cutRock': '#c9a26c', 'scree': '#cbab7c', 'sand': '#e6cf9e', 'water': '#1f5f78', 'shallowWater': '#4fa0a6', 'forest': '#647444', 'canopy': '#59693c', 'shrub': '#788450', 'hay': '#b8ac68', 'farmland': '#94a458', 'village': '#aaa48e', 'villageAmount': .4, 'farTint': '#94a8ba', 'farTintAmount': .36, 'alpineScree': .1, 'turfNeutral': .6}
    S['vegetation'] = scrub('coast', [{'mix': {'redgum': .7, 'norfolk': .05, 'mulga': .25}}], {'norfolk': .45, 'redgum': .4, 'fig': .15}, {'redgum': 1}, {'norfolk': 1}, ('coastbush', 'teatree', 'tussock', 'heath', 'coastbush', 'banksia', 'kangaroograss', 'paperdaisy', 'tussock', 'teatree', 'wattle', 'heath'), [['tussock', .4], ['kangaroograss', .75], ['lawn', 1]], forestDensity=.32, vergeDensity=.95, coverBoost=2.1, coverScale=[.6, 1.1])
    S['vegetation']['windows'].update(at=[3400, 4600, GIB, TWE, 7400, 8600, LOC, 11200, RUT, 13400, 14600, SEN, 16400]); S['viewLanes'] = [{'fromM': 4800, 'toM': 17000, 'widthM': 60}]
    S['suite'] = wood(.75, 'gums on the farms, Norfolk Island pines in Port Campbell, wind-cut scrub on the cliffs', .36, ['#8a9854', '#9aa65c', '#7a8848', '#aca464'], .08)
    S['vista'] = {'rock': {'ribs': .5, 'ledges': 1.5, 'scree': .25, 'cuts': .7}, 'meadow': {'mottle': 1.1}, 'forest': {'crowns': .5, 'boost': 1}, 'haze': {'strength': .28, 'rangeM': 18000, 'falloffM': 700, 'blue': .35}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 46, 'minM': 4000, 'maxM': 15000, 'spanM': 1300}}
    S['atmosphere'] = {'fogNearM': 5200, 'fogFarM': 70000, 'airDensity': .00009, 'airFalloff': .0016, 'haze': .28}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sun through the storm', 'clouds': 'A front coming in', 'rain': 'A Southern Ocean squall'}}
    S['farLand'] = {'file': 'routes/scenes/apostles-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 80000}; S['water'] = {'lakeReachM': 3000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.16, 'warm': .04, 'pavedM': 6.8, 'centre': 1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 5600, patches=.25), w(5600, 7200, surface='fresh', tone=1.1), w(7200, 16800, patches=.2), w(16800, END, surface='fresh', tone=1.1, pavedM=7)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['verge']['markers']['climbs'] = [{'name': 'Gibson Hill', 'fromM': 4000, 'toM': 7560}, {'name': 'Rutledge Hill', 'fromM': 12050, 'toM': 13550}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 1800, 'toM': 16900, 'style': 'wbeam', 'dropM': 2.6, 'openAtBuildingsM': 12}], culverts={'fromM': 1500, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 12}, chevrons={'fromM': 900, 'chevronDeg': 55})
    S['poles'] = {'side': 'right', 'spacingM': 52, 'lateralM': 8.4, 'toM': 5200}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#b8b0a0', 'rail': '#d8d2c2'}
    S['buildingKit'] = kit([{'preset': 'seaside'}], reachM=4000)
    S['andenes'] = {'fromM': 17300, 'toM': END, 'widthM': 1.8, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[17500, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 80, 'reachM': 14, 'color': '#b9ae98', 'pattern': 'plain'}, {'fromM': VIS - 60, 'toM': VIS + 60, 'reachM': 12, 'color': '#b4a994', 'pattern': 'plain'}, {'fromM': FIN - 140, 'toM': END, 'reachM': 15, 'color': '#bfb49c', 'pattern': 'slab'}]
    S['treeRows'] = [N.row(1000, 1700, 12, 'right', ('redgum0', 'redgum1'), 19), N.row(17420, FIN - 40, 8.6, 'both', ('norfolk0', 'norfolk1'), 26, scale=.8)]
    S['raceDay'] = race(FIN, END, [(0, 140, .6, 2, .8, 'Princetown'), (TWE - 60, VIS + 120, .7, 2, .9, 'Twelve Apostles'), (LOC - 60, LOC + 60, .35, 2, .84, 'Loch Ard Gorge'), (FIN - 460, FIN - 120, 1.0, 3, .94, 'Port Campbell'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['APOSTLES!', 'SURF’S UP', 'PORT CAMPBELL', 'WINDY EH'], 141, [AU, SRF, AU, WAT, AU], kom=[(7540, 'Gibson Hill'), (13530, 'Rutledge Hill')])
    S['boards'] = [info(50, 'Shipwreck Coast Classic', f'Port Campbell {END / 1000:.1f} km'), town(20, 'Princetown'), info(900, 'Great Ocean Road', 'Port Campbell 17 km'), info(GIB - 120, 'Gibson Steps'), alt(TWE - 160, 'The Twelve Apostles', 0, 'Look-out'), info(LOC - 160, 'Loch Ard Gorge', 'Wrecked 1878'), info(RUT - 120, 'Rutledge Creek'), info(SEN - 120, 'Sentinel Rock'), town(17300, 'Port Campbell'), info(FIN - 400, 'Finish', '0.4 km')]
    P = S['place']; H = random.Random(1410)
    # the stacks where they stand (OSM's coastline), and the arch off Loch Ard Gorge
    P += [pinned(a, la, lo, H.randrange(360), yAbs=-.2, scale=round(s * 2.3, 2)) for a, la, lo, s in STACKS[:2] + STACKS[9:]]   # (more than twice life ([visual review, 21 Dec]: was 1.65, the stacks in view 1 % of the ride): at their true height the cliff's edge hides them from the road)
    # [route audit, 23 Dec 2026] the Apostles off the road itself: tools/cliff_edge.py brings the cliff to the road from km 5.7 to 8.8 and the stacks stand below it, their heads about level with the rider
    P += [{'asset': a, 'atM': m, 'side': 'left', 'lateralM': d, 'yAbs': -.2, 'rot': H.randrange(360), 'scale': k, 'clearM': 0, 'overRoad': True} for m, d, a, k in ((6080, 120, 'au_stackc', .95), (6350, 190, 'au_stack', 1.15), (6480, 105, 'au_stackb', 1.35), (6700, 235, 'au_stackc', 1.2), (6860, 125, 'au_stack', 1.35), (7030, 180, 'au_stackb', 1.6), (7170, 95, 'au_stack', 1.4), (7340, 260, 'au_stackc', 1.45),
          (7480, 135, 'au_stackb', 1.75), (7660, 100, 'au_stackc', 1.4), (7850, 210, 'au_stack', 1.6), (8010, 120, 'au_stackb', 1.7), (8230, 165, 'au_stack', 1.5), (8420, 100, 'au_stackc', 1.25), (8640, 220, 'au_stackb', 1.7))]
    P += things('au_boardwalk', ((GIB, 'left', 24), (TWE - 10, 'left', 40), (TWE + 90, 'left', 44), (LOC + 40, 'left', 30), (RUT, 'left', 34), (SEN, 'left', 34)), 8)
    P += [pinned('au_heli', -38.66245, 143.10855, 250, y=62), put('au_heli', VIS + 60, 'right', 62, rot=40, clearM=8, unlessBuilt=3), put('au_pub', 17480, 'right', 22, clearM=13, unlessBuilt=9), put('au_surfclub', END - 4, 'left', 44, clearM=11, unlessBuilt=4), put('au_pub', 60, 'right', 24, clearM=13, unlessBuilt=8)]
    P += things('au_cows', ((1300, 'right', 26), (2500, 'right', 24), (3500, 'right', 30), (9200, 'right', 26), (13900, 'right', 28), (16100, 'right', 26)), 7) + things('au_hay', ((2100, 'right', 24), (9600, 'right', 28), (15600, 'right', 26)), 7)
    P += things('au_roo', ((3900, 'right', 19), (12700, 'right', 20)), 5) + things('au_cockatoo', ((700, 'right', 11), (8900, 'right', 12), (16500, 'right', 11)), 3) + things('au_rocks', ((7300, 'left', 18), (8300, 'left', 20), (11800, 'left', 20), (13000, 'left', 18), (14300, 'left', 20), (16000, 'left', 18)), 6) + things('au_sign', ((3700, 'right', 5.6), (12400, 'right', 5.6)), 1)
    P += fences(R, [(1900, 3800, 'right'), (8000, 9800, 'right'), (12900, 16900, 'right')], 10)
    P += [pinned('au_surfers', a, b, (c + 180) % 360, yAbs=-.05) for a, b, c, *_ in water('apostles', ((2400, 5600), (11200, 12200)), (300, 900), 26, 260, step=100, q0=30)[:5]]
    bay = water('apostles', ((17500, END),), (90, 600), 16, 120, step=40, q0=20); P += [pinned('au_yacht', a, b, R.randrange(360), yAbs=-.1) for a, b, *_ in bay[1:4]]
    P += [put('au_stall', m, sd, 11.5, clearM=5, unlessBuilt=3) for m, sd in ((70, 'left'), (VIS + 90, 'right'), (FIN - 90, 'left'))] + [put('au_flag', m, sd, 7.8, unlessBuilt=2) for m, sd in ((22, 'left'), (VIS - 30, 'right'), (FIN - 26, 'left'), (FIN - 150, 'right'))] + [put('au_bench', m, 'left', 10, unlessBuilt=2) for m in (GIB + 40, TWE + 40, LOC - 20, RUT + 30, FIN - 190, FIN - 30)]
    P += lamps(17400, END - 20) + parked(R, [(m, R.choice(('left', 'right'))) for m in (110, 122, GIB - 40, GIB - 28, VIS + 10, VIS + 22, VIS + 34, 6900, LOC - 90, LOC - 78, RUT - 40, SEN - 30, 17380, 17440, 17560, 17600, FIN - 230, FIN - 218)], kinds=CARS + ('au_van',))
    S['life'] = {'kit': 'wildlife', 'name': 'Shipwreck Coast', 'ravens': 1, 'eagles': 1, 'gulls': 12, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 230, 'side': 'left', 'pushM': 8, 'liftM': 12, 'pitchDeg': 1, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 6100, 'camera': 'chase'}
    # [apostles treatment, 23 Dec 2026] each part has a file of its own: tools/apostles/<part>.py apply(S, api)
    import importlib; from apostles.way import Way; api = dict(END=END, FIN=FIN, way=Way(), put=put, pinned=pinned, row=N.row)
    for part in ('coast', 'fields', 'town', 'light'): importlib.import_module(f'apostles.{part}').apply(S, api)
    from apostles import coast, life; life.apply(S, api, coast.LOOKOUTS)
    return S


# (kit, lat, lon, scale): the Apostles seen from the look-outs, Gog and Magog off Gibson Beach, and the arch off Loch Ard Gorge
STACKS = [('au_stack', -38.66831, 143.10782, 1.35), ('au_stackc', -38.6683, 143.10685, 1.1), ('au_stackb', -38.66096, 143.09558, 1.3), ('au_stack', -38.66209, 143.09753, 1.15), ('au_stackc', -38.66175, 143.09506, 1.15), ('au_stack', -38.66067, 143.09329, .85), ('au_stackb', -38.65822, 143.08815, 1.45), ('au_stack', -38.6625, 143.09963, .95), ('au_stackc', -38.66336, 143.10092, 1.1),
          ('au_stackb', -38.65516, 143.0816, 1.6), ('au_stack', -38.65582, 143.08352, 1), ('au_stack', -38.65665, 143.08354, 1.2), ('au_stackb', -38.65212, 143.0756, 1.1), ('au_stack', -38.65142, 143.07661, 1.3), ('au_stackc', -38.65102, 143.0745, 1.1), ('au_arch', -38.6490, 143.0680, 1.2), ('au_arch', -38.6292, 143.0222, 1.3)]


# ====================================================================================== Silverton and Mundi Mundi
def silverton():
    END = (len(line('silverton')) - 1) * 10; FIN = END - 60; R = random.Random(142); GRID, UMB, SIL, RES = 4200, 11750, 25300, 28200
    S = base('silverton', 'Silverton & Mundi Mundi', 'New South Wales, Australia',
             'Into the sunset. Out of Broken Hill under the black hill the town was built on, past the last verandas, and away: one red road through saltbush and stony creek beds with wind turbines turning on the ranges. Dips, long false flats, emus at the fence. Silverton is a hotel, a church and a lot of sky. Then the last rise to the Mundi Mundi lookout, where the whole of the outback opens at once and the sun goes down into it.', 14202, ['models/southern/silverton.json'])
    S['biome'] = 'desert'; S['treelineM'] = 4000; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=260, trimM=5.4); S['terrainBuild'].update(padM=9000, lakes=False, osmWater=False)
    S['sound'] = {'note': 'a hot wind, galahs going to roost, crickets; a pub piano; a crowd on the lookout', 'base': {'woods': .06, 'open': .42}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 8, 'az': 272}, 'windowM': 6000, 'tune': {'exposure': 1.1, 'top': '#5a7cb4', 'horizon': '#ffc59e', 'sun': '#ffc992', 'hemiSky': '#ece2d2', 'hemiGround': '#c08a66', 'hemiI': 1.4, 'sunI': 1.55}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': .92, 'contrast': .07, 'warm': .03, 'lift': .02, 'sun': 1.14, 'sky': 1.05}}
    S['palette'] = {**S['palette'], 'grass': '#b5703f', 'meadow': '#b97746', 'rock': '#9a5a3e', 'cliff': '#934f36', 'cutRock': '#a85c3a', 'scree': '#a8643f', 'sand': '#c87d4a', 'water': '#4f7a7c', 'shallowWater': '#8a9a84', 'forest': '#9c7048', 'canopy': '#8a6a44', 'shrub': '#a07a52', 'hay': '#c08a54', 'farmland': '#b87a4a', 'village': '#b88a66', 'villageAmount': .5, 'farTint': '#b48ca8', 'farTintAmount': .34, 'alpineScree': .3, 'turfNeutral': 1}
    S['vegetation'] = scrub('outback', [{'mix': {'mulga': .9, 'redgum': .1}}], {'redgum': .5, 'mulga': .35, 'pinodom': .15}, {'mulga': .8, 'redgum': .2}, {'mulga': 1}, ('saltbush', 'bluebush', 'drygrass', 'spinifex0', 'bluebush', 'drygrass', 'saltbush', 'everlasting', 'spinifex1', 'bluebush', 'desertpea', 'drygrass'), [['drygrass', .7], ['kangaroograss', .85], ['drygrass', 1]], forestDensity=.1, vergeDensity=.6, coverBoost=1.5, coverScale=[.6, 1.1])
    S['vegetation']['windows'].update(at=[4400, 6400, 8600, 11000, 13600, 16200, 19000, 21800, 27000, 28800, 30000]); S['viewLanes'] = [{'fromM': 26000, 'toM': END, 'widthM': 70}]
    S['suite'] = wood(.3, 'river red gums in the dry creeks, mulga on the stony rises, saltbush and bluebush', .22, ['#c0905a', '#b8864e', '#c89c66', '#a08a5c'], .05)
    S['vista'] = {'rock': {'ribs': .9, 'ledges': .7, 'scree': .7, 'cuts': .6}, 'meadow': {'mottle': 1.5}, 'forest': {'crowns': .25, 'boost': 1}, 'haze': {'strength': .28, 'rangeM': 22000, 'falloffM': 900, 'blue': .15}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 16, 'minM': 7000, 'maxM': 19000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 7000, 'fogFarM': 110000, 'airDensity': .00006, 'airFalloff': .0014, 'haze': .3}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Outback sunset', 'clouds': 'High cloud, red under', 'rain': 'Rain, at last'}}
    S['farLand'] = {'file': 'routes/scenes/silverton-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 110000}; S['water'] = {'lakeReachM': 2000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .18, 'pavedM': 6.6, 'centre': .9, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 3400, tone=1.16, warm=.1, pavedM=7, centre=1, patches=.15), w(3400, SIL - 400, patches=.35), w(SIL - 400, SIL + 500, patches=.4, warm=.24), w(SIL + 500, END, pavedM=6.2, centre=.6, patches=.45, warm=.24)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['verge']['markers']['climbs'] = [{'name': 'Mundi Mundi', 'fromM': 28950, 'toM': 29650}]
    S['mountainRoad'].update(guardwalls=[], culverts={'fromM': 3600, 'toM': FIN - 300, 'minDepthM': 2, 'maxCount': 18}, chevrons={'fromM': 3400, 'chevronDeg': 60})
    S['poles'] = {'side': 'right', 'spacingM': 60, 'lateralM': 12, 'toM': SIL + 300}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#b08a6a', 'rail': '#d0b090'}
    S['buildingKit'] = kit([{'preset': 'outback'}], reachM=4000, dusk=.35); S['placeGlow'] = .6
    S['andenes'] = {'fromM': 0, 'toM': 3200, 'widthM': 2.4, 'frontM': 26, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 2000]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 160, 'reachM': 18, 'color': '#c69a74', 'pattern': 'slab'}, {'fromM': SIL - 60, 'toM': SIL + 260, 'reachM': 14, 'color': '#c07a4c', 'pattern': 'plain'}, {'fromM': FIN - 160, 'toM': END, 'reachM': 16, 'color': '#b87448', 'pattern': 'plain'}]
    S['treeRows'] = [N.row(80, 2000, 8.8, 'both', ('redgum1', 'mulga0', 'redgum1'), 24, scale=.6)]
    S['raceDay'] = race(FIN, END, [(0, 170, .8, 2, .84, 'Broken Hill'), (SIL - 40, SIL + 240, .6, 2, .9, 'Silverton'), (FIN - 420, FIN - 120, .9, 2, .93, 'Mundi Mundi'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['MUNDI MUNDI', 'SILVER CITY', 'EAT DUST', 'BIG SKY'], 142, [AU, RED, AU, RED, AU])
    S['boards'] = [info(50, 'Silver City Sunset Race', f'Mundi Mundi {END / 1000:.1f} km'), town(300, 'Broken Hill'), info(3500, 'Silverton', '22 km'), alt(GRID, 'Kangaroos', 0, 'Next 25 km'), info(UMB - 80, 'Umberumberka Creek', 'Floodway'), info(20000, 'Silverton', '5 km'), town(SIL - 420, 'Silverton'), alt(RES, 'Emus', 0, 'Next 5 km'), alt(FIN - 420, 'Mundi Mundi', 249, 'Look-out')]
    P = S['place']; up, dn = sides('silverton', .2)
    P += [pinned('au_spoil', -31.962256, 141.4644, 324, scale=2.4, clearM=70), pinned('au_spoil', -31.964509, 141.461085, 324, scale=2.1, clearM=60), pinned('au_headframe', -31.962564, 141.462078, 324, clearM=24, scale=1.5), pinned('au_headframe', -31.96519, 141.4578, 310, clearM=20, scale=1.2)]
    P += [put('au_pub', m, sd, 18, clearM=12, unlessBuilt=3) for m, sd in ((70, 'right'), (420, 'left'))] + [put('au_hotel', SIL + 190, 'right', 22, clearM=11, unlessBuilt=2), pinned('au_church', -31.8858, 141.2246, 120, clearM=9), put('au_ironhouse', SIL + 90, 'left', 24, clearM=8, unlessBuilt=4), put('au_ironhouse', SIL - 160, 'right', 26, clearM=8, unlessBuilt=4), put('au_ruin', SIL + 330, 'left', 26, clearM=8, unlessBuilt=4), put('au_ruin', 17600, 'right', 34, clearM=8, unlessBuilt=3)]
    # the wind farm on the Barrier Ranges, north of Silverton (the real one stands a little further on)
    P += [pinned('au_turbine', -31.842 + .0042 * (k % 3) - .0052 * (k // 3), 141.232 + .0075 * (k // 3) + .0035 * (k % 3), 285 + R.randrange(-4, 5), clearM=8) for k in range(15)]
    P += things('au_emu', ((7800, 'right', 17), (14900, 'left', 18), (22400, 'right', 16), (RES - 60, 'left', 14), (RES + 620, 'right', 16), (30100, 'left', 18)), 5) + things('au_roo', ((5600, 'left', 18), (10100, 'right', 20), (18700, 'left', 18), (27300, 'right', 18), (29500, 'left', 20)), 5) + things('au_camel', ((13200, 'right', 24), (SIL - 900, 'left', 22)), 5)
    P += things('au_windpump', ((6900, 'left', 34), (15800, 'right', 36), (21200, 'left', 34)), 8) + things('au_tank', ((7000, 'left', 46), (SIL + 120, 'right', 44), (15860, 'right', 50)), 5) + things('au_galah', ((2600, 'left', 10), (UMB + 120, 'right', 11), (SIL + 40, 'left', 12)), 3) + things('au_rocks', ((5000, 'right', 16), (9000, 'left', 18), (12300, 'right', 16), (16900, 'left', 18), (20400, 'right', 16), (26700, 'left', 16), (29800, 'right', 15), (30500, 'left', 16)), 6) + things('au_sign', ((GRID + 90, 'right', 5.8), (12900, 'right', 5.8), (RES + 60, 'right', 5.8)), 1)
    P += [put('au_roadtrain', 3560, 'left', 15, facing='along', clearM=20, unlessBuilt=3), put('au_roadtrain', 19700, 'right', 17, facing='along', clearM=20, unlessBuilt=3)]
    P += fences(R, [(6000, 7600, 'left'), (14000, 16400, 'right'), (20600, 22200, 'left'), (27500, 28800, 'right')], 13, .06)
    P += [put('au_stall', m, sd, 11.5, clearM=5, unlessBuilt=3) for m, sd in ((110, 'left'), (SIL + 60, 'right'), (FIN - 100, 'right'))] + [put('au_flag', m, sd, 7.8, unlessBuilt=2) for m, sd in ((22, 'right'), (SIL + 150, 'right'), (FIN - 26, 'right'), (FIN - 140, 'left'))] + [put('au_bench', m, sd, 9.5, unlessBuilt=2) for m, sd in ((SIL + 20, 'right'), (FIN - 40, 'left'), (FIN - 70, 'left'))]
    P += lamps(60, 2600, 46, 6.2) + parked(R, [(m, R.choice(('left', 'right'))) for m in (130, 190, 260, 380, 520, 700, 860, 1040, 1300, 1620, 2050, 2500, SIL - 60, SIL + 20, SIL + 32, SIL + 280, FIN - 250, FIN - 238, FIN - 226, FIN - 180)], kinds=('au_ute', 'au_kar', 'au_ute', 'au_van', 'au_karb'))
    P += things('au_rocks', ((3200, 'left', 22), (6200, 'right', 28), (8100, 'left', 40), (10600, 'right', 24), (13400, 'left', 30), (18200, 'right', 26), (23800, 'left', 34), (25600, 'right', 22), (28100, 'left', 28), (29600, 'right', 36)), 5) + things('au_windpump', ((3900, 'right', 38), (11200, 'left', 42), (25100, 'right', 40), (28600, 'left', 36)), 8) + things('au_ruin', ((9800, 'right', 30), (24200, 'left', 32)), 8)   # ([visual review, 21 Dec] more to see on the plain: outcrops, pumps, a ruin or two)
    S['life'] = {'kit': 'wildlife', 'name': 'Barrier Ranges', 'ravens': 5, 'eagles': 2, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 276, 'side': 'right', 'pushM': 10, 'liftM': 12, 'pitchDeg': -1, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 26000, 'camera': 'chase'}
    # [silverton treatment, 23 Dec 2026] each part of the ride has a file of its own (tools/silverton/<part>.py: apply(S, api)); its models: tools/silverton/kit.py, its ground: tools/silverton/ground.py
    import importlib
    S['kits'].append('models/silverton/outback.json'); api = dict(END=END, FIN=FIN, put=put, pinned=pinned, row=N.row, R=random.Random(1885))
    for part in ('town', 'plain', 'edge'): importlib.import_module(f'silverton.{part}').apply(S, api)
    for p in S['place']:
        if p['asset'][:3] == 'sv_' or p['asset'] in ('au_pub', 'au_hotel', 'au_church', 'au_headframe', 'au_spoil'): p['keep'] = True      # (tools/settle.py leaves them where the parts set them)
    return S


# ====================================================================================== Falls Creek
def falls():
    END = (len(line('falls')) - 1) * 10; FIN = END - 60; R = random.Random(143); LOO, CLO, BOG, FAI, HOW = 8450, 10620, 14700, 15590, 25230
    S = base('falls', 'Falls Creek', 'Victoria, Australia',
             'The mountain stage, and it starts in fog. From Mount Beauty the road winds up the Kiewa through tree ferns and tall wet forest, dips to the hydro village at Bogong, crosses Fainter Creek and then simply goes up: thirteen kilometres through alpine ash as straight as masts, until the trees turn to snow gums, the light comes in, and Falls Creek appears above you with its lodges and its cowbells.', 14303, ['models/southern/falls.json'])
    S['biome'] = 'forest'; S['treelineM'] = 4000; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=300, trimM=5.4); S['terrainBuild'].update(padM=8000, minLakeHa=1)
    S['sound'] = {'note': 'lyrebirds and bellbirds in the fog, the Kiewa below, wind in the ash; cowbells at the top', 'base': {'woods': .62, 'open': .2}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 27, 'az': 62}, 'windowM': 6000, 'tune': {'exposure': 1.16, 'top': '#4f86bc', 'horizon': '#dfe8e6', 'sun': '#ffeecb', 'hemiSky': '#e2edf0', 'hemiGround': '#8f9a7e', 'hemiI': 1.45, 'sunI': 1.25}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .07, 'warm': .02, 'lift': .025, 'sun': 1.08, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#7f9250', 'meadow': '#8b9b58', 'rock': '#a09888', 'cliff': '#978e7e', 'cutRock': '#b48a64', 'scree': '#a89c88', 'sand': '#c8b890', 'water': '#3f6f74', 'shallowWater': '#7fa49a', 'forest': '#5c7048', 'canopy': '#526640', 'shrub': '#72824e', 'hay': '#b0a866', 'farmland': '#8ea05a', 'village': '#a39c88', 'villageAmount': .4, 'farTint': '#7f9cbc', 'farTintAmount': .42, 'alpineScree': .25, 'turfNeutral': .4}
    S['vegetation'] = scrub('', [{'maxM': 620, 'mix': {'redgum': .42, 'ponga2': .42, 'alpineash': .16}}, {'maxM': 960, 'mix': {'alpineash': .55, 'ponga2': .3, 'redgum': .15}}, {'maxM': 1330, 'mix': {'alpineash': .95, 'snowgum': .05}}, {'mix': {'snowgum': 1}}], {'redgum': .5, 'snowgum': .3, 'pinodom': .2}, {'alpineash': .6, 'redgum': .4}, {'alpineash': 1}, ('tussock', 'heath', 'teatree', 'kangaroograss', 'wattle', 'tussock', 'paperdaisy', 'heath', 'tussock', 'everlasting', 'teatree', 'kangaroograss'), [['tussock', .5], ['kangaroograss', .8], ['lawn', 1]], forestDensity=.9, vergeDensity=1.0, coverBoost=2.0, coverScale=[.65, 1.2])
    S['vegetation']['zones']['crowns'] = {**CROWNS, 'ponga2': [2.2, 1.6]}
    S['vegetation']['windows'].update(at=[2900, 5200, LOO, 11600, 17500, 19400, 21300, 23200, 25000, 26600, 27800]); S['viewLanes'] = [{'fromM': 26500, 'toM': END, 'widthM': 26}]
    S['suite'] = wood(.4, 'tree ferns and red gums by the Kiewa, alpine ash above, snow gums at the top', .42, ['#869a56', '#94a45c', '#74884a', '#a0a060'], .07); S['suite']['trees'] = {**TREES, 'ponga20': 'ponga2', 'ponga21': 'ponga2'}
    S['vista'] = {'rock': {'ribs': .7, 'ledges': .6, 'scree': .35, 'cuts': .7}, 'meadow': {'mottle': 1}, 'forest': {'crowns': 1, 'boost': 1.3}, 'haze': {'strength': .42, 'rangeM': 12000, 'falloffM': 700, 'blue': .7}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 18, 'minM': 5000, 'maxM': 15000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 2600, 'fogFarM': 42000, 'airDensity': .0009, 'airFalloff': .0052, 'haze': .34}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Fog in the valley', 'clouds': 'Cloud on the High Plains', 'rain': 'Mountain rain'}}
    S['farLand'] = {'file': 'routes/scenes/falls-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 60000}; S['water'] = {'lakeReachM': 2600}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.1, 'warm': .02, 'pavedM': 6.4, 'centre': 1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 1200, pavedM=6.8), w(1200, BOG - 500, patches=.25), w(BOG - 500, HOW, patches=.3, pavedM=6.2), w(HOW, END, surface='fresh', tone=1.08, pavedM=6.6)]}
    S['groundMesh'].update(easeM=[7, 24], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1.2, 'parapetM': .4, 'color': '#9c8c78', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Falls Creek', 'fromM': FAI + 50, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 3000, 'toM': END - 600, 'density': .4}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 2500, 'toM': 29000, 'style': 'wbeam', 'dropM': 3.5, 'openAtBuildingsM': 14}], culverts={'fromM': 1200, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 18}, chevrons={'fromM': 2000, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 50, 'lateralM': 7.4, 'toM': 1600}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#a89c88', 'rail': '#c8beaa'}
    S['buildingKit'] = kit([{'preset': 'highcountry'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 700]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 15, 'color': '#b4aa94', 'pattern': 'slab'}, {'fromM': FIN - 120, 'toM': END, 'reachM': 7.5, 'color': '#a89e8c', 'pattern': 'slab'}]      # (7.5: the ridge falls off on both sides, wider flags tore on it)
    S['treeRows'] = [N.row(60, 700, 8.8, 'both', ('redgum1', 'fig0', 'redgum0'), 22, scale=.55)]
    S['raceDay'] = race(FIN, END, [(0, 160, .7, 2, .82, 'Mount Beauty'), (BOG - 80, BOG + 60, .4, 2, .85, 'Bogong'), (21250, 21350, .35, 2, .88, 'The ash'), (HOW - 60, HOW + 80, .5, 2, .9, 'Howmans Gap'), (FIN - 460, FIN - 120, 1.0, 3, .95, 'Falls Creek'), (FIN - 120, END, 1.4, 3, .98, 'Finish')], ['FALLS ♥', 'SNOW GUMS!', 'STEEP EH', 'UP UP UP'], 143, [AU, WAT, AU, WAT, AU], kom=[(FIN - 20, 'Falls Creek')])
    S['boards'] = [info(50, 'High Country Classic', f'Falls Creek {END / 1000:.1f} km'), town(280, 'Mount Beauty'), info(1300, 'Falls Creek', '28 km'), info(LOO - 90, 'Roper’s Look-out'), info(CLO - 160, 'Clover Flat'), town(BOG - 320, 'Bogong'), alt(FAI + 60, 'Fainter Creek', 560, 'The climb begins'), alt(21300, 'Alpine ash', 1050), alt(HOW, 'Howmans Gap', 1290), alt(FIN - 300, 'Falls Creek', 1531)]
    P = S['place']; up, dn = sides('falls')
    P += [pinned('au_powerhouse', -36.8066, 147.2238, 70, clearM=22), put('au_powerhouse', CLO, 'left', 70, rot=0, clearM=20, unlessBuilt=6, scale=.8)]
    P += [put('au_lodge' if k % 2 else 'au_lodgeb', m, sd, l, clearM=14, unlessBuilt=8) for k, (m, sd, l) in enumerate(((28780, up(28780), 26), (29060, 'left', 26), (29260, 'right', 26), (FIN - 110, 'left', 26), (FIN + 20, 'right', 28)))] + [put('au_cabin', m, sd, l, clearM=7, unlessBuilt=5) for m, sd, l in ((1500, 'right', 24), (16100, up(16100), 20), (24700, up(24700), 20), (27300, up(27300), 20))]
    P += [put('au_lift', 28900 + 150 * k, 'right', 44 + 6 * k, rot=20, clearM=5, unlessBuilt=4) for k in range(4)]
    P += [put('au_snowpole', m, ('left', 'right')[k % 2], 4.7, unlessBuilt=1) for k, m in enumerate(every(24200, FIN - 260, 46))]
    P += things('au_koala', ((2300, 'right', 8.5), (5700, up(5700), 8.5), (12500, up(12500), 8.5), (17900, up(17900), 9)), 3) + things('au_roo', ((900, 'right', 18), (26200, up(26200), 13)), 5) + things('au_cockatoo', ((400, 'left', 10), (BOG + 140, up(BOG + 140), 8.5), (HOW + 160, up(HOW + 160), 9)), 3) + things('au_logs', ((3500, up(3500), 10), (18800, up(18800), 10), (22100, up(22100), 10)), 4) + things('au_rocks', [(m, up(m), 10.5) for m in (6900, 13200, 19900, 23700, 25900, 27000, 28200)], 5) + things('au_cows', ((1100, 'left', 26),), 7) + things('au_sign', ((800, 'right', 5.4), (24000, 'right', 5.4)), 1)
    P += [put('au_stall', m, sd, 11.5, clearM=5, unlessBuilt=3) for m, sd in ((70, 'right'), (BOG - 20, up(BOG)), (HOW + 30, up(HOW + 30)), (FIN - 90, 'right'))] + [put('au_flag', m, sd, 7.6, unlessBuilt=2) for m, sd in ((22, 'left'), (BOG, up(BOG)), (FIN - 26, 'right'), (FIN - 140, 'left'))] + [put('au_bench', m, sd, 8.6, unlessBuilt=2) for m, sd in ((LOO, dn(LOO)), (BOG + 40, up(BOG)), (FIN - 50, 'left'))]
    P += lamps(40, 700, 46) + lamps(29000, END - 10, 40) + parked(R, [(m, R.choice(('left', 'right'))) for m in (120, 220, 340, 470, 610, LOO + 20, 14420, HOW - 30, HOW - 18, 28700, 28712, 28900, 29120, 29200, 29330)], kinds=CARS + ('au_van',))
    S['life'] = {'kit': 'wildlife', 'name': 'High Country', 'ravens': 4, 'eagles': 1, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 250, 'side': 'left', 'pushM': 8, 'liftM': 14, 'pitchDeg': -2, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 20800, 'camera': 'chase'}
    from falls import dress      # [falls treatment, 23 Dec 2026] the forest in acts, fog and cloud, the towns, what lives there: tools/falls/
    return dress(S, dict(put=put, up=up, dn=dn, R=R, END=END, FIN=FIN, BOG=BOG))


# ====================================================================================== Sydney
def moved(S, D):
    """Every distance in a scene D metres earlier: the lap below is written from the Opera House; the ridden line starts 150 m down Macquarie Street, so that
    start and finish do not close into an endless loop."""
    ONE, MANY = {'fromM', 'toM', 'atM', 'positionM', 'finishM', 'startM'}, {'at', 'zones'}
    def go(o, key=None):
        if isinstance(o, dict): return {k: (max(0, v - D) if k in ONE and isinstance(v, (int, float)) and v < 90000 else go(v, k)) for k, v in o.items()}
        if isinstance(o, list): return [(max(0, v - D) if key in MANY and isinstance(v, (int, float)) else go(v, key)) for v in o]
        return o
    S['place'] = [p for p in S['place'] if not ('atM' in p and p['atM'] < D + 2)]; S['raceDay'] = {**go(S['raceDay']), 'startM': 30}; return {k: (v if k in ('raceDay', 'terrainBuild', 'farCity', 'vista', 'qcAccept') else go(v, k)) for k, v in S.items()}


STREETS = [(-33.8645, 151.2087, 9), (-33.8680, 151.2085, 16), (-33.8712, 151.2085, 21), (-33.8655, 151.2073, 12), (-33.8690, 151.2070, 18), (-33.8725, 151.2070, 21), (-33.8655, 151.2113, 20), (-33.8680, 151.2110, 25), (-33.8710, 151.2105, 26), (-33.8670, 151.2045, 14), (-33.8700, 151.2040, 11), (-33.8680, 151.2025, 5), (-33.8740, 151.2095, 24),
           (-33.8595, 151.2046, 42), (-33.8605, 151.2046, 40), (-33.8595, 151.2070, 24), (-33.8605, 151.2076, 14), (-33.8597, 151.2148, 23), (-33.8635, 151.2152, 13), (-33.8640, 151.2178, 5), (-33.8567, 151.2062, 20), (-33.8665, 151.2158, 23), (-33.8690, 151.2120, 27), (-33.8575, 151.2078, 16), (-33.8690, 151.2180, 10)]
DECK = ((-900, 47.6), (-855, 48.7), (-795, 50.3), (-735, 51.2), (-675, 51.75), (-615, 52.25), (-555, 52.7), (-495, 53.15), (-435, 53.6), (-375, 54.1), (-315, 54.55), (-255, 55.0), (-195, 55.5), (-135, 56.0), (-75, 56.4), (-15, 56.65), (46, 56.5), (106, 55.8), (166, 55.1), (226, 54.45), (286, 53.75), (346, 53.0), (404, 52.4))   # (harbour.py ROAD: the bridge's road, metres along it from the crown)
def deck_y(x): a, b = next((p, q) for p, q in zip(DECK, DECK[1:]) if p[0] <= x <= q[0]); return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) - .1
def city_floor(step=.0009):
    """The elevation model reads the city's towers as hills (80 m of them west of Macquarie Street). Ceilings for the ground, cell by cell, from the ridden streets' own heights and the streets between them (estimates)."""
    K = [tuple(p) for p in road_spots('sydney', ((0, 6150), (10100, 14100)), step=50)] + STREETS; out = []
    for i in range(int(.0225 / step)):
        for j in range(int(.0175 / step) + 1):
            a, o = -33.8770 + i * step, 151.2012 + j * step; w = [(1 / (((a + step / 2 - la) * 111) ** 2 + ((o + step / 2 - lo) * 92) ** 2 + .0004) ** 1.5, e) for la, lo, e in K]; out.append({'box': [round(a, 5), round(o, 5), round(a + step, 5), round(o + step, 5)], 'm': round(sum(x * e for x, e in w) / sum(x for x, _ in w) + .5, 1)})
    return out


def sydney():
    D = 150; END = (len(line('sydney')) - 1) * 10 + D; FIN = END - 60; R = random.Random(144); GAL, MAC, CAT, HYD, TOW, YOR, BR0, BR1, BR2, BR3, KEN, WAL, ROC, QUA = 1300, 2780, 4280, 4600, 5100, 5300, 6880, 7876, 8944, 9935, 11000, 11900, 13050, 13600
    S = base('sydney', 'Sydney Harbour', 'New South Wales, Australia',
             'The last stage, as the lights come on. One lap from the foot of Macquarie Street, with the Opera House behind you: out through the figs of the Domain to Mrs Macquarie’s Point and back, past the cathedral and Hyde Park, up York Street between the towers and straight over the Harbour Bridge, under the arch with the ferries far below. Turn, do it again, then down through the wharves of Walsh Bay and the lanes of The Rocks to Circular Quay, and sprint for the sails.', 14404, ['models/southern/sydney.json'])
    S['treelineM'] = 4000; S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=560, tileDeg=.006); S['places'].update(buildingsM=230, trimM=7.4, none=[[-33.8607, lo, 34] for lo in (151.20985, 151.21055, 151.21125, 151.21195, 151.21265)])
    S['terrainBuild'].update(bareEarthM=130, caps=city_floor() + [{'box': [-33.8607, 151.21335, -33.8596, 151.2147], 'm': 8.6}, {'box': [-33.8596, 151.2129, -33.8580, 151.2147], 'm': 6.4}], coastline='e', coastlineAll=True, harbours=True, seaPoints=[[-33.8535, 151.2130], [-33.8560, 151.2300], [-33.80796, 151.23892], [-33.80599, 151.27927], [-33.84488, 151.16125], [-33.83626, 151.28511]], lakeOffRoadM=14, padM=6000, levels=[[-33.85390, 151.20885, 114, 120, 26, 4.3]], lakes=True, minLakeHa=200, osmWater=False, spotHeights=road_spots('sydney', ((0, 6900 - D), (8280 - D, 8580 - D), (9920 - D, END - 10 - D)), step=20), spotReachM=30, seaSpots=road_spots('sydney', ((0, 6900 - D), (8280 - D, 8580 - D), (9920 - D, END - 10 - D)), step=20))
    S['sound'] = {'note': 'ferry horns, halyards, traffic a long way off, fruit bats in the figs; a band on the forecourt and the crowd', 'base': {'woods': .12, 'open': .24}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 23, 'az': 284}, 'windowM': 5000, 'tune': {'top': '#2680cc', 'horizon': '#fadcb2', 'sun': '#ffcf94', 'hemiSky': '#f0eee6', 'hemiGround': '#b4ac8c', 'hemiI': 1.35, 'sunI': 1.9, 'exposure': 1.14}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.08, 'contrast': .05, 'warm': 0, 'lift': .03, 'sun': 1.0, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#8fad58', 'meadow': '#9ab362', 'rock': '#b08a5e', 'cliff': '#b28c5e', 'cutRock': '#b48e60', 'sand': '#d0b48a', 'water': '#1c6396', 'shallowWater': '#3f8ea6', 'forest': '#5c7a46', 'canopy': '#527040', 'farTint': '#a8a4b8', 'farTintAmount': .3, 'village': '#8e8c8c', 'villageAmount': .9, 'farmland': '#7c8c5a', 'hay': '#8a8c62', 'turfNeutral': .4}
    S['vegetation'] = scrub('coast', [{'mix': {'fig': .55, 'redgum': .25, 'norfolk': .2}}], {'fig': .45, 'redgum': .3, 'norfolk': .25}, {'fig': .6, 'redgum': .4}, {'norfolk': 1}, ('lawn', 'lawn', 'lawn'), [['lawn', .8], ['kangaroograss', 1]], forestDensity=.55, vergeDensity=.3, coverBoost=.7, offPaving=True)
    Z = S['vegetation']['zones']; Z['swap'].update(rock0='lawn', rock1='lawn', shrub0='teatree', huckleberry='lawn', alpineflowers='lawn', paintbrush='lawn', glacierlily='lawn', lupine='lawn', sage='lawn', fern='lawn')   # (mown parkland: no boulders, and the coast's bush reads as one)
    Z['roles'] = {**Z['roles'], 'log': ['lawn', 'lawn'], 'stump': 'lawn', 'stone': 'lawn', 'talus': ['lawn', 'lawn'], 'branch': 'lawn', 'dryShrub': 'teatree', 'openPlant': ['teatree', 'banksia'], 'fireweed': 'lawn'}; Z['under'] = ['lawn', 'kangaroograss', 'lawn']
    S['vegetation']['windows'].update(at=[2300, MAC, 3300]); S['viewLanes'] = [{'fromM': 2000, 'toM': 3600, 'widthM': 24}, {'fromM': 13500, 'toM': END, 'widthM': 40}]
    S['suite'] = wood(.35, 'Moreton Bay figs and palms in the Domain, Norfolk Island pines, street gums', .14, ['#7c9052', '#8a9c5a', '#6c8046', '#929a5c'], .02)
    S['vista'] = {'rock': {'ribs': .2, 'ledges': .8, 'scree': 0, 'cuts': .3}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .7, 'boost': 1.1}, 'haze': {'strength': .1, 'rangeM': 16000, 'falloffM': 500, 'blue': .4}, 'ridgeInk': {'strength': .15, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 16, 'minM': 5000, 'maxM': 16000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 3200, 'fogFarM': 32000, 'airDensity': .0001, 'airFalloff': .0016, 'haze': 0, 'air': .04}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Golden evening', 'clouds': 'Cloud, city glow', 'rain': 'A southerly buster'}}
    S['farLand'] = {'file': 'routes/scenes/sydney-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 40000}; S['water'] = {'style': 'lake', 'lakeReachM': 3000}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.22, 'warm': .02, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [z(0, END)]}; S['verge'] = {'markers': None, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['groundMesh'].update(fineRoad=True); S['placeGlow'] = 1.0
    # the bridge itself is a placed model (au_bridge); here it only keeps the ground off the deck
    S['bridges'] = [{'fromM': BR0, 'toM': BR1, 'name': 'Sydney Harbour Bridge', 'style': 'placed', 'halfM': 24}, {'fromM': BR2, 'toM': BR3, 'name': 'Sydney Harbour Bridge', 'style': 'placed', 'halfM': 24}, {'fromM': BR1, 'toM': 8250, 'name': 'Bradfield Highway'}, {'fromM': 8600, 'toM': BR2, 'name': 'Bradfield Highway'}]; S['bridgeColors'] = {'structure': '#8a8f92', 'rail': '#a4aaac'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': CAT - 100, 'preset': 'sydney', 'minFloors': {'n': 4, 'withinM': 60}}, {'fromM': CAT - 100, 'toM': 6300, 'preset': 'sydney', 'minFloors': {'n': 9, 'withinM': 140}, 'maxFloors': 34}, {'fromM': 6300, 'toM': KEN - 300, 'preset': 'terraces'}, {'fromM': KEN - 300, 'toM': 11500, 'preset': 'sydney', 'minFloors': {'n': 6, 'withinM': 90}, 'maxFloors': 24}, {'fromM': 11500, 'toM': QUA - 60, 'preset': 'terraces'}, {'fromM': QUA - 60, 'preset': 'sydney', 'minFloors': {'n': 8, 'withinM': 90}, 'maxFloors': 34}], reachM=2600, detailReachM=320, lowKeepM=130, dusk=.85)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.4, 'frontM': 30, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, GAL], [4160, BR0 - 120], [BR3 + 150, END]], 'forecourts': []}
    pv = lambda a, b, r, c='#a8a49c', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, 'cellM': 5, **o}
    S['paving'] = [pv(0, 420, 14, '#b9a28c'), pv(420, GAL - 100, 13), pv(CAT - 100, 6200, 14), pv(10350, 11560, 13), pv(WAL - 60, 12700, 12, '#a89c88', 'plain'), pv(ROC - 60, QUA, 12, '#b09c80'), pv(QUA, END - 160, 18, '#b4aa9c'), pv(END - 160, END, 26, '#b9a28c')]
    S['treeRows'] = [N.row(370, 760, 14, 'left', ('fig0', 'fig1'), 24, scale=.75), N.row(780, GAL - 60, 9, 'left', ('fig0', 'fig1'), 26, scale=.7), N.row(420, 750, 9.4, 'right', ('fig1', 'fig0'), 27, scale=.5), N.row(950, 1330, 10, 'right', ('fig0', 'fig1'), 25, scale=.6), N.row(4010, 4170, 10, 'right', ('fig1', 'norfolk1'), 22, scale=.7), N.row(6770, 6880, 11, 'right', ('norfolk1', 'fig1'), 22, scale=.55), N.row(12500, 12740, 9.5, 'right', ('fig1', 'norfolk0', 'fig0'), 23, scale=.65), N.row(6480, 6760, 12, 'left', ('fig0', 'fig1'), 24, scale=.6), N.row(10000, 10260, 12, 'right', ('fig1', 'fig0'), 25, scale=.6), N.row(GAL + 80, 2600, 11, 'right', ('fig0', 'fig1', 'fig0'), 24, scale=.8), N.row(3000, 4100, 11, 'right', ('fig1', 'norfolk0', 'fig0'), 26, scale=.8), N.row(4380, 4560, 9, 'both', ('fig0', 'fig1'), 22, scale=.7), N.row(4640, 5000, 8.6, 'both', ('fig1',), 26, scale=.5), N.row(ROC + 20, QUA - 60, 8.4, 'left', ('redgum1',), 24, scale=.5), N.row(QUA + 40, END - 200, 9, 'right', ('norfolk1', 'fig1'), 30, scale=.6)]
    S['raceDay'] = race(FIN, END, [(0, 330, .9, 2, .92, 'Macquarie Street'), (MAC - 120, MAC + 120, .5, 2, .88, 'Mrs Macquarie’s Point'), (CAT - 60, HYD, .5, 2, .88, 'Hyde Park'), (TOW - 60, TOW + 60, .5, 2, .88, 'Town Hall'), (590, 800, .3, 2, .86, 'Botanic Gardens'), (950, 1110, .35, 2, .86, 'State Library'), (6600, 6800, .4, 2, .86, 'Bridge Stairs'), (12100, 12300, .4, 2, .86, 'Walsh Bay'), (ROC, ROC + 300, .8, 2, .93, 'The Rocks'), (QUA, FIN - 200, .9, 3, .95, 'Circular Quay'), (FIN - 200, END, 1.5, 3, .98, 'Finish')], ['SYDNEY ♥', 'THE COATHANGER', 'SAILS!', 'SPRINT!', 'OI OI OI'], 144, [AU, SRF, AU, WAT, AU], kom=[(7530, 'Harbour Bridge')])
    for c in S['raceDay']['crowd']:
        if c['fromM'] < 1000 or c['name'] in ('Mrs Macquarie’s Point', 'Finish'): c['sides'] = 'right'   # (the return lane is on the left)
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 306, 'sides': 'right'}, {'fromM': 338, 'toM': 420, 'sides': 'right'}, {'fromM': MAC - 140, 'toM': MAC + 140, 'sides': 'right'}, {'fromM': CAT - 80, 'toM': HYD}, {'fromM': ROC - 20, 'toM': 13980}, {'fromM': 14016, 'toM': END, 'sides': 'right'}]   # (open where the lap's two ends cross at the foot of Macquarie Street)
    S['raceDay']['noCrowd'] = [{'fromM': 304, 'toM': 340}, {'fromM': 13980, 'toM': 14016}]
    S['boards'] = [info(D + 50, 'Harbour Lights Grand Prix', f'One lap · {(END - D) / 1000:.1f} km'), info(GAL - 80, 'The Domain'), info(MAC - 260, 'Mrs Macquarie’s Point'), info(CAT - 160, 'St Mary’s Cathedral'), info(HYD - 40, 'Hyde Park'), info(TOW - 160, 'Town Hall'), info(6400, 'Harbour Bridge', 'Opened 1932'), info(WAL - 60, 'Walsh Bay'), info(ROC - 80, 'The Rocks'), info(QUA - 60, 'Circular Quay'), info(FIN - 300, 'Finish', '0.3 km')]
    P = S['place']; L = line('sydney'); mid = [(L[737][k] + L[914][k]) / 2 for k in (0, 1)]
    P += [pinned('au_opera', -33.85678, 151.21528, 8, clearM=150, yAbs=5.4, scale=1.5), pinned('au_bridge', round(mid[0], 6), round(mid[1], 6), 297.5, yAbs=0, clearM=0), pinned('au_cathedral', -33.87125, 151.21352, 190, clearM=52, boxM=[46, 108]), pinned('au_tower', -33.87045, 151.20885, 90, clearM=32), pinned('au_townhall', -33.87318, 151.20628, 98, clearM=28), pinned('au_liner', -33.85775, 151.21045, 285, yAbs=-.3)]
    # [route polish] the bridge's footways, its flags over the crown; The Rocks, Walsh Bay, York Street and Macquarie Street with their own houses
    def on_bridge(x, y): t = math.radians(27.5); E_, N_ = x * math.sin(t) - y * math.cos(t), x * math.cos(t) + y * math.sin(t); return round(mid[0] + N_ / 111320, 7), round(mid[1] + E_ / 111320 / math.cos(math.radians(mid[0])), 7)
    P += [pinned('au_brfence', *on_bridge(x, s * 24.3), 297.5 if s < 0 else 117.5, yAbs=round(deck_y(x) + .2, 2), clearM=0) for x in every(-634, 345, 12) for s in (-1, 1)] + [pinned('au_flag', *on_bridge(0, s * 15.2), 297.5, yAbs=134.5, scale=1.7, clearM=0) for s in (-1, 1)]
    beside = lambda m, d, off=-D: (lambda a, b: (a[0] - d * (b[1] - a[1]) * .8305 / math.hypot(b[0] - a[0], (b[1] - a[1]) * .8305) / 111320, a[1] + d * (b[0] - a[0]) / math.hypot(b[0] - a[0], (b[1] - a[1]) * .8305) / 111320 / .8305))(L[int(m + off) // 10], L[int(m + off) // 10 + 1])
    P += [pinned('au_arcade', *beside(D + 5085, 24.5), 262, clearM=26, boxM=[192, 40])]
    house = lambda name, spots, clear, **o: [put(name, D + m, sd, lat, clearM=clear, **o) for m, sd, lat in spots]
    P += house('au_civic', ((860, 'right', 31), (1064, 'right', 31), (1455, 'right', 30)), 14) + house('au_parkwall', [(m, 'left', 8.2) for m in every(236, 566, 9)], 2)
    P += house('au_tavern', ((11372, 'left', 17), (13150, 'right', 17), (8470, 'right', 18)), 12) + house('au_terr', ((11080, 'left', 15.5), (11102, 'left', 15.5), (11124, 'left', 15.5), (11290, 'left', 15.5), (13040, 'right', 15.5), (13062, 'right', 15.5), (8372, 'right', 16), (8394, 'right', 16), (8416, 'right', 16), (8438, 'right', 16), (6470, 'right', 16), (6492, 'right', 16), (6514, 'right', 16)), 13) + house('au_tavern', ((6545, 'right', 18),), 12, roadYM=0) + house('au_bond', ((6580, 'right', 17),), 15, roadYM=0)
    P += house('au_store', ((12640, 'left', 23), (12910, 'left', 22)), 24, roadYM=0) + house('au_bond', ((11830, 'right', 16), (11990, 'right', 16), (12110, 'right', 16), (12790, 'right', 16), (12980, 'right', 16)), 15) + house('au_pier', ((11850, 'left', 35), (11955, 'left', 35), (12060, 'left', 35), (12165, 'left', 35)), 24, roadYM=-.9)
    P += house('au_parkwall', [(m, 'right', 7.4) for a, b in ((3930, 4010), (6604, 6722), (9862, 9985)) for m in every(a, b, 9)], 2, roadYM=0) + house('au_tavern', ((5972, 'right', 18),), 12) + house('au_bond', ((6000, 'right', 17), (6052, 'right', 17), (10566, 'right', 18), (1122, 'right', 42)), 24) + house('au_terr', ((6028, 'right', 16), (1010, 'right', 17), (11322, 'right', 15.5), (11344, 'right', 15.5), (11366, 'right', 15.5), (10120, 'right', 17), (10142, 'right', 17)), 13)
    P += parked(R, [(D + m, sd) for a, b, sd in ((460, 560, 'right'), (900, 1000, 'right'), (1060, 1130, 'right'), (4560, 4660, 'left'), (5960, 6060, 'right'), (10470, 10540, 'right'), (11060, 11130, 'right'), (11210, 11290, 'right')) for m in every(a, b, 9)], 5.9, ('au_kar', 'au_kar', 'au_karb')) + house('au_stall', ((4008, 'right', 10), (4024, 'right', 10), (12470, 'right', 10)), 4) + house('au_bench', ((12440, 'right', 7.5), (12490, 'right', 7.5), (12520, 'right', 7.5), *((m, 'right', 8) for m in (430, 470, 520, 566, 815, 835, 880, 905, 930))), 2)
    P += rail(D + 12400, D + 12560, 'left', 7.2)
    # ferries at the Quay's wharves and out on the harbour
    P += [pinned('au_wharf', -33.86085, lo, 2, yAbs=0, clearM=6) for lo in (151.20985, 151.21055, 151.21125, 151.21195, 151.21265)] + [pinned('au_ferry', -33.86030, 151.21020, 275, yAbs=-.1), pinned('au_ferry', -33.86035, 151.21160, 272, yAbs=-.1), pinned('au_ferry', -33.8548, 151.2125, 215, yAbs=-.1), pinned('au_ferry', -33.8532, 151.2205, 340, yAbs=-.1), pinned('au_ferry', -33.8515, 151.2065, 10, yAbs=-.1), pinned('au_ferry', -33.8588, 151.2280, 300, yAbs=-.1)]
    seas = water('sydney', ((2050, 3050), (6850, 7850), (11750, 12450)), (90, 800), 20, 170, step=60, q0=30); P += [pinned('au_yacht', a, b, R.randrange(360), yAbs=-.1) for a, b, *_ in seas[1::3][:9]]
    # the skyline's towers, on real blocks between the Quay and Park Street
    P += [pinned(('au_office', 'au_officec')[k % 2], la, lo, 84 + R.randrange(-6, 7), clearM=20, scale=s) for k, (la, lo, s) in enumerate(((-33.8626, 151.2103, 1.15), (-33.8634, 151.2085, 1.3), (-33.8641, 151.2110, 1.2), (-33.8652, 151.2094, 1.4), (-33.8657, 151.2074, 1.1), (-33.8664, 151.2112, 1.35), (-33.8675, 151.2089, 1.2), (-33.8684, 151.2105, 1.1), (-33.8693, 151.2079, 1.3), (-33.8712, 151.2094, 1.15), (-33.8628, 151.2068, 1.25), (-33.8722, 151.2081, 1.1), (-33.8396, 151.2070, .9), (-33.8388, 151.2085, 1.0), (-33.8402, 151.2090, .8)))]
    P += rail(13640, 13960, 'left', 9.6) + [put('au_lamp', m, sd, 6, unlessBuilt=.4) for a, b, st in ((20, GAL - 40, 34), (4180, 6700, 30), (10350, 11560, 32), (11700, 12560, 36), (12800, END - 10, 28)) for m in every(a, b, st) for sd in ('left', 'right') if abs(m - 4270) > 9 and abs(m - 13220) > 9 and not (a == 20 and sd == 'left' and m < 420) and abs(m - 322) > 20 and abs(m - 13998) > 26 and not (sd == 'left' and m > 13990)] + [put('au_lamp', m, 'right', 6.4, unlessBuilt=.4) for m in every(GAL + 40, 4100, 46)]
    P += things('au_ibis', ((1500, 'right', 9), (3500, 'right', 9.5), (4520, 'left', 8.5), (QUA + 130, 'left', 8)), 2) + things('au_bench', ((1900, 'right', 9.5), (2500, 'right', 9.5), (MAC - 40, 'right', 12), (3300, 'right', 9.5), (QUA + 60, 'left', 8)), 2) + [put('au_bus', m, 'right', 7.6, facing='along', rot=90, clearM=3, unlessBuilt=.5) for m in (980, 4900, 5600, 11340, 13750)]
    P += [put('au_stall', m, sd, 11.5, clearM=5, unlessBuilt=2) for m, sd in ((D + 92, 'right'), (MAC + 40, 'right'), (ROC + 160, 'right'), (FIN - 160, 'right'))] + [put('au_flag', m, sd, 7.8, unlessBuilt=1) for m, sd in ((D + 22, 'right'), (330, 'left'), (GAL + 10, 'right'), (HYD - 20, 'left'), (QUA + 20, 'left'), (FIN - 26, 'right'), (FIN - 120, 'left'))]
    S['farCity'] = {'box': [151.180, -33.895, 151.240, -33.826], 'cellM': 92, 'clearM': 240, 'file': 'routes/scenes/sydney-farcity.json', 'storeys': [3, 9], 'mansard': False, 'floorM': 3.2, 'maxBlocks': 4200, 'tiers': ['balanced', 'high'], 'lowBlocks': 1200, 'dusk': .8, 'walls': ['#8f979c', '#b5a488', '#7a868e', '#a99f92', '#c2b69e', '#6f7b84'], 'keepOut': [[-33.8568, 151.2153, 260], [-33.8712, 151.2135, 200], [-33.8640, 151.2165, 420], [-33.8700, 151.2175, 200]]}
    S['life'] = {'kit': 'wildlife', 'name': 'Sydney', 'ravens': 0, 'eagles': 0, 'gulls': 12, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 30, 'side': 'left', 'pushM': 6, 'liftM': 9, 'pitchDeg': 4, 'arcM': 8, 'arcUpM': 4}
    S['qcAccept'] = [{'check': 'mesh-coarse', 'fromM': 12700, 'toM': 12780, 'why': 'the cut bank where Hickson Road turns into The Rocks: 1.5 m, grassed, 6 m from the road (looked at)'}]
    def astray(p):   # a lamp or rail of one stretch standing in another that runs beside it
        if p['asset'] not in ('au_lamp', 'au_rail', 'au_parkwall') or 'atM' not in p: return False
        k = int((p['atM'] - D) // 10); k = max(0, min(k, len(L) - 2)); la, lo = beside(p['atM'], p['lateralM'] * (1 if p['side'] == 'right' else -1)) if 0 <= k < len(L) - 1 and D <= p['atM'] < END - 11 else (0, 0)
        return any(math.hypot((la - q[0]) * 111320, (lo - q[1]) * 92440) < 8 for i, q in enumerate(L) if abs(i - k) > 12)
    S['place'] = P = [p for p in P if not astray(p)]
    # [run 2, 20 Dec 2026] the Victorian city between Hyde Park and the Rocks: sandstone fronts closed on both sides, Town Hall left standing in its gap
    from old_town import old_town
    old_town(S, [(HYD + 120, TOW - 70), (TOW + 90, 6100)], seed=144, sun=(23, 284), baked='golden', region='sydney', colours={'top': '#2680cc', 'horizon': '#fadcb2', 'sun': '#ffcf94', 'hemiSky': '#f0eee6', 'hemiGround': '#b4ac8c'},
             hemiI=1.6, sunI=2.6, exposure=1.12, saturation=.94, air=.35, strings=False, lines=True, bounce=.3, reachM=650)
    S.pop('roadStub', None); S['preview'] = {'positionM': 7000, 'camera': 'chase'}
    import sydney as treatment; return treatment.dress(moved(S, D))      # [sydney treatment, 23 Dec 2026] each part has a file of its own: tools/sydney/<part>.py


SCENES = {'apostles': apostles, 'silverton': silverton, 'falls': falls, 'sydney': sydney}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
