#!/usr/bin/env python3
"""[central park, 19 Dec 2026] Writes New York's scene: Central Park, the whole Park Drive as one lap.

Owner, 19 Dec: "completely remade … a single route instead of a grid … about 10km along Central Park", Tokyo as the bar and its models borrowed. Answers: the old map goes,
free ride too; finish at Tavern on the Green like the marathon; peak fall, low golden sun; race day; views opened to what lies off the drive; the real skyline, Tokyo's
building system too; a car-free drive with bike and running lanes; three laps (30 km).

  python3 tools/centralpark_road.py            the road
  node tools/bake_park_landmarks.mjs           the park's landmarks as models
  python3 tools/centralpark_kit.py             lamps, benches, fences, carts
  python3 tools/fetch_osm_corridor.py centralpark && python3 tools/fetch_open_landdata.py centralpark
  python3 tools/newyork_scenes.py              this scene
  python3 tools/build_places.py centralpark && python3 tools/build_terrain_grid.py centralpark
  npm run routes:build
Distances are metres along the GPX: the line is at 60, the ride goes counter-clockwise (left is the inside of the loop, right the city)."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
from japan_scenes import spot

US, NYC = ['us'], ['h', '#e8762d', '#1d4f91']
TREES = {'elm0': 'pelm', 'elm1': 'pelm', 'plane0': 'pplane', 'plane1': 'pplane', 'pinoak0': 'ppinoak', 'pinoak1': 'ppinoak', 'redoak0': 'predoak', 'redoak1': 'predoak', 'sugar0': 'psugar', 'sugar1': 'psugar', 'scarlet0': 'pscarlet', 'scarlet1': 'pscarlet', 'tupelo0': 'ptupelo', 'ginkgo0': 'pginkgo', 'late0': 'plate', 'late1': 'plate'}
CROWNS = {'elm': [7.6, 8], 'plane': [7, 8], 'pinoak': [5.6, 7], 'redoak': [6.6, 7.5], 'sugar': [5.8, 6.5], 'scarlet': [4.8, 5.5], 'tupelo': [4.4, 6], 'ginkgo': [4.6, 5], 'late': [6, 7]}
ROLES = {'snag': ['redoak0'], 'regrowth': ['scarlet0', 'sugar0'], 'fireweed': 'parklawn', 'log': ['schist0', 'schist0'], 'stump': 'schist0', 'moss': 'parklawn', 'branch': 'parklawn', 'stone': 'cobblestone', 'creekShrub': 'parklawn', 'dryShrub': 'parklawn',
         'moistShrub': ['parklawn', 'parklawn'], 'krummholz': ['parklawn', 'parklawn'], 'chute': ['parklawn', 'parklawn'], 'talus': ['schist0', 'schist1'], 'openPlant': ['parklawn'], 'dryPlant': 'parklawn', 'giants': 'elm|plane|redoak', 'broadCrowns': 'elm|plane|redoak|late'}
SWAP = {'alpineflowers': 'parklawn', 'sage': 'none', 'shrub0': 'none', 'shrub1': 'none', 'rock0': 'schist0', 'rock1': 'schist1', 'fern': 'none', 'grass': 'parklawn', 'beargrass': 'parklawn', 'paintbrush': 'parklawn', 'glacierlily': 'parklawn', 'huckleberry': 'none', 'lupine': 'parklawn'}
NY = Region('parkland', board='us', words=['GO GO GO!', 'ALLEZ!', 'DIG DEEP', 'NICE LEGS', 'YOU GOT THIS', 'LAST LAP', 'PEDAL!', 'GO LENA', 'GO MARCUS', 'RIDE ON', 'LOOKING GOOD', 'ONE MORE HILL'], shirts=['#1f5fa8', '#f4f5f0', '#e8762d', '#b3262e'], cars=(),
            trees=TREES, crowns=CROWNS, roles=ROLES, swap=SWAP, under=['parklawn']*4, alpine={'redoak': 1}, grasses=[['parklawn', .8], ['parklawn', 1]], cover=('parklawn', 'parklawn', 'parklawn', 'parklawn'),
            packs=(), labels={'finish': 'START · FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, flags=[US] * 3 + [NYC], tint=('#7f9448', '#93a050', '#6f8a40', '#a89a4a'))
# New Yorkers on an October afternoon
LOOK = {'hairs': [0, 0, 1, 1, 2, 3, 4], 'skin': ['#f0c8a4', '#e2b088', '#c98f63', '#a86f47', '#8a5634', '#6b4128', '#f6d8b8', '#d9a377'], 'jackets': .5, 'sleeves': .85, 'skirts': .08, 'caps': .16, 'packs': .16,
        'shirts': ['#2c3b60', '#3a3f45', '#e9e6de', '#8a3a2c', '#5f6b52', '#c9a24a', '#7a2f36', '#3f5a6b', '#6b4a34', '#a9b7c6', '#1b1d21', '#4f6f8a', '#b5602c'], 'pants': ['#23262c', '#2c3446', '#34455f', '#1b1d21', '#6b6252', '#4a5060'], 'shorts': ['#23262c', '#2c3446', '#3c3f45'], 'skirtCols': ['#23262c', '#6b5a4c', '#7a3f46']}
D = json.load(open(os.path.join(ROOT, 'tools/sources/centralpark-landmarks.json')))
at = {(l.get('label') or l['name']): l['center'] for l in D['landmarks'] + D['skyline'] + D['pieces']}


# the waters at the levels the drive can look down on (the Reservoir really stands a little above it, behind its bank; the Pond lies deep)
LEVEL = {'Jacqueline Kennedy Onassis Reservoir': 29.4, 'The Lake': 16.3, 'Harlem Meer': 4.6, 'The Pond': 13.2, 'Turtle Pond': 31.9, 'Conservatory Water': 12.8, 'The Pool': 15.6}
LK = math.cos(math.radians(40.782)) * 111320
def here(m):
    """(lat, lon, height) of the ridden metre m, as the game counts it (the GPX's points stand 9.92 m apart, not 10)."""
    from centralpark import W
    return (*W.at(m), W.ele(m))
def poly(ring):
    from shapely.geometry import Polygon
    return Polygon([((lo + 73.966) * LK, (la - 40.782) * 111320) for la, lo in ring]).buffer(0)
def geo(x, y): return round(40.782 + y / 111320, 6), round(-73.966 + x / LK, 6)


# (name, metre, parapet stones a side): Dalehead, Dipway, Playmates, the 65th Street Transverse twice, Willowdell, Trefoil, Greywacke, 79th twice, 86th twice, 97th twice, Huddlestone's neighbour, Glen Span, Winterdale, West 77th
ARCHES = [(287, 5), (755, 4), (1189, 4), (1221, 5), (1534, 5), (2110, 4), (2587, 6), (2715, 4), (3087, 6), (4224, 6), (5254, 4), (6625, 6), (7093, 6), (8080, 6), (8444, 5), (8711, 6), (8917, 5)]
RIDE = 6371008.8 / 6378137      # (the game counts a ride on a slightly smaller earth than its map lies on: tools/centralpark/__init__.py)
def path_mouths():
    """The metres where a path of the map runs into the drive, each side."""
    from shapely.geometry import LineString, Point
    xy = lambda q: ((q[1] + 73.966) * LK, (q[0] - 40.782) * 111320); road = LineString([xy(q) for q in line('centralpark')]); out = {'left': set(), 'right': set()}
    for _, w in json.load(open(os.path.join(ROOT, 'tools/sources/centralpark-paths.json')))['ways']:
        g = LineString([xy(q) for q in w])
        if g.distance(road) > 6: continue
        for side, lat in (('left', 10.95), ('right', 9.55)):
            edge = road.parallel_offset(lat, side); x = g.intersection(edge); at_ = [road.project(p) for p in getattr(x, 'geoms', [x]) if p.geom_type == 'Point' and not p.is_empty]
            if len(at_) > 1 and max(at_) - min(at_) < 60: continue      # (a path that only brushes the verge: the fence goes on)
            for p in getattr(x, 'geoms', [x]):
                if p.geom_type != 'Point' or p.is_empty: continue
                run = g.buffer(2.1, cap_style=2).intersection(edge); run = [q for q in getattr(run, 'geoms', [run]) if q.length and q.distance(p) < .5]      # (a path that meets the drive aslant opens a longer piece)
                ms = [road.project(p)] + [road.project(Point(c)) for q in run for c in (q.coords[0], q.coords[-1])]; a, b = min(ms), max(ms)
                if b - a > 34: a = b = ms[0]
                n = max(1, round((b - a) / 2.4)); out[side] |= {round((a + (b - a) * i / n) * RIDE, 1) for i in range(n + 1)}
    return {k: sorted(v) for k, v in out.items()}


def view(m, la, lo, width=56, drop=2.2, start=24, until=None, low=''):
    """The ground between the drive at metre m and a sight lowered to a gentle fall, so the sight is seen: two or three level steps (`sites`), and the trees out of the way (`viewLanes`)."""
    from shapely.geometry import LineString
    a, b, e = here(m); ax, ay, bx, by = (b + 73.966) * LK, (a - 40.782) * 111320, (lo + 73.966) * LK, (la - 40.782) * 111320; L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
    end = until or L - 10
    for p in D['pools']:
        hit = LineString([(ax, ay), (bx, by)]).intersection(poly(p['ring']).buffer(16))
        if not hit.is_empty: end = min(end, LineString([(ax, ay), (bx, by)]).project(__import__('shapely').geometry.Point(hit.bounds[0] if ux > 0 else hit.bounds[2], hit.bounds[1] if uy > 0 else hit.bounds[3])))
    steps, n = [], 3
    for k in range(n):
        s0, s1 = start + (end - start) * k / n, start + (end - start) * (k + 1) / n
        if s1 - s0 < 8: continue
        x, y = ax + ux * (s0 + s1) / 2, ay + uy * (s0 + s1) / 2; steps.append(pad('view', *geo(x, y), width, round(s1 - s0, 1), angle=round(math.degrees(math.atan2(-uy, ux)), 1), levelM=round(max(e - .9 - drop * (k + 1), 16.75 if 'Lake' in str(low) else -99), 2)))
    return steps, [{'lat': geo(ax + ux * s, ay + uy * s)[0], 'lon': geo(ax + ux * s, ay + uy * s)[1], 'widthM': round(width * .72)} for s in range(14, int(L), 14)]


def shore(m, name, width=90):
    """The drive at metre m looking over a near water: the bank between eased down to just over the water, its trees out of the way. → (sites, viewLanes, the point looked at)"""
    from shapely.geometry import Point
    from shapely.ops import nearest_points
    a, b, e = here(m); ax, ay = (b + 73.966) * LK, (a - 40.782) * 111320; q = nearest_points(poly(next(p for p in D['pools'] if p['name'] == name)['ring']), Point(ax, ay))[0]; L = math.hypot(q.x - ax, q.y - ay); ux, uy = (q.x - ax) / L, (q.y - ay) / L
    w = LEVEL[name]; st = []; s0, s1 = 12.5, L - 1; mid = (s0 + s1) / 2
    for a0, a1, lv in ((s0, mid, max(w + 1.3, (e - .7 + w + 1) / 2)), (mid, s1, w + 1.0)):
        c = (a0 + a1) / 2; st.append(pad('view', *geo(ax + ux * c, ay + uy * c), width, round(max(4, a1 - a0), 1), angle=round(math.degrees(math.atan2(-uy, ux)), 1), levelM=round(max(min(e - .5, lv), w + .5), 2)))
    return st, [{'lat': geo(ax + ux * t + uy * o, ay + uy * t - ux * o)[0], 'lon': geo(ax + ux * t + uy * o, ay + uy * t - ux * o)[1], 'widthM': 20} for t in range(14, int(L) + 8, 12) for o in (-28, -10, 10, 28)], geo(ax + ux * (L + 20), ay + uy * (L + 20))


def centralpark():
    S, END, FIN, R = NY.scene('centralpark', 'Central Park', 'New York, United States',
        'A race round the whole Park Drive on an October afternoon, three laps of it. From the line at Tavern on the Green down to Columbus Circle and under the towers of Midtown, up Cat Hill behind the Met, along the Reservoir, down to the Harlem Meer, over Harlem Hill, and home on the rolling West Drive under elms and oaks at the height of their colour.',
        20101, ['models/nyc/park.json', 'models/nyc/alive.json', 'models/nyc/museums.json', 'models/nyc/monuments.json', 'models/nyc/finish.json'], light='golden', air='soft',
        palette={'grass': '#93ae55', 'meadow': '#9ab35a', 'rock': '#86817a', 'cliff': '#7b766f', 'cutRock': '#86817a', 'sand': '#b9ae9a', 'water': '#33566a', 'shallowWater': '#5f7a6c', 'forest': '#8a7a38', 'canopy': '#a8742e', 'farTint': '#b9b2a8', 'village': '#9a958c', 'villageAmount': .9, 'farmland': '#7c9a45', 'hay': '#7c9a45', 'turfNeutral': .25})
    # (owner, 19 Dec: the trees "load in a little late" and "seem a bit flat": 3D ones farther out, a slower swap, rounder crowns, a subtle shine on the leaves; tried here first)
    S['trees'] = {**S['trees'], 'reach': 3.2, 'corridorM': 60, 'swapS': 1.5, 'sheen': .4, 'nearRound': .85, 'volume': .8, 'note': 'Central Park first'}
    S['grade'] = {**S.get('grade', {}), 'contact': 0}      # (owner, 19 Dec: the barriers' and people's blocky marks on the road)
    FIN = 60; N = lambda la, lo: near('centralpark', la, lo)
    S['biome'] = 'forest'; S['season'] = 'fall'; S['osm'].update(corridorM=680, tileDeg=.006, buildingRelations=True); S['places'].update(buildingsM=680, footprints=['osm'], trimM=9, powerM=0, lawn=D['outline'])
    S['terrainBuild'].update(padM=3500, lakes=True, osmWater=True, minLakeHa=.3, fineM=700, spotHeights=road_spots('centralpark', ((0, END),), 60), riverPools=[[*geo(*poly(p['ring']).representative_point().coords[0]), LEVEL[p['name']]] for p in D['pools'] if p['name'] in LEVEL]); S['terrainBuild'].pop('mapLakes', None); S['farLand'] = None; S.pop('farLand'); S['water'] = {'lakeReachM': 2500, 'mirror': .42}
    S['sound'] = {'note': 'the park’s birds, leaves underfoot, a band at the line, the city’s hum behind the wall', 'base': {'woods': .3, 'open': .25}}
    TOP, HOR = '#2f6cb4', '#f0d6b0'
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 17, 'az': 238}, 'windowM': 5000, 'shade': [.5, .34], 'tune': {'top': TOP, 'horizon': HOR, 'sun': '#ffd6a0', 'hemiSky': '#eeeae4', 'hemiGround': '#b39f7c', 'hemiI': 1.5, 'sunI': 1.75, 'exposure': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .08, 'warm': .12, 'lift': .015, 'sun': 1.08, 'sky': 1.0}}
    S['vista'] = {'rock': {'ribs': 0, 'ledges': 0, 'scree': 0, 'cuts': 0}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .9, 'boost': 1.2}, 'haze': {'strength': .2, 'rangeM': 9000, 'falloffM': 600, 'blue': .4}, 'ridgeInk': {'strength': .1, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 12, 'minM': 6000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 14000, 'airDensity': .00016, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds'], 'labels': {'clear': 'Golden afternoon', 'clouds': 'High cloud'}}
    S['groundMesh'] = {'fineCells': 32, 'easeM': [10, 24], 'riseM': [7.6, 12]}
    S['placeReachM'] = {**{a: 450 for a in ('cq_picnica', 'cq_picnicb', 'cq_goal', 'cq_cannon', 'cq_scoreboard', 'cq_piano', 'cq_carta', 'cq_cartb', 'cq_band', 'cq_easel', 'cq_chess', 'cq_wornrockoa', 'cq_wornrockob', 'cq_wornrockoc', 'cq_wornrockod')}, 'cq_ballfield': 600, 'cq_tennis': 600, 'cq_pondbasin': 500, 'cq_cat_bronze': 450, 'cq_wornrockcat': 450, 'cp_boathouse': 600, 'cp_cottage': 500, 'cp_stand': 900, 'cq_bethesda': 900, 'cq_bow': 900, **{a: 800 for a in ('nyc_met', 'cq_metfront', 'cq_metattica', 'cq_metatticb', *('cq_metwall' + c for c in 'abcdefgh'))}}      # (small things in a wood: past this they are a few dots and still a draw each)
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}; S['streetFurniture'] = False; S['placeGlow'] = .5; S['placeLodM'] = [260, 1200, 1300]; S['placeTrim'] = False
    # the drive: 13 m from kerb to kerb, two bike lanes on the ridden road, the runners' lane on the inside of the loop
    # where the park's paths meet the drive: openings in the fences, and (the busier ones, clear of the arches and the crowds) a crossing
    mouths = path_mouths(); CROSS = [round(m * RIDE) for m in (677, 1028, 1423, 1723, 1933, 2185, 3019, 4006, 4698, 4959, 5495, 6131, 6706, 7673, 8180, 8570, 8846, 9150)]
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'tint': [1.3, 1.3, 1.25], 'zones': [{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.2, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['avenue'] = {'asphalt': '#8d867b', 'walk': '#a9a39a', 'kerb': '#a7a297', 'stone': '#958f85', 'lawn': '#435628', 'paint': 'park', 'bankM': 4.6, 'chunkM': 1000, 'smooth': True, 'round': True, 'leaves': 1, 'leafFrom': 3.6, 'leafTo': 6.6,
                   'stretches': [{'fromM': 0, 'toM': END, 'left': 7, 'right': 5.4, 'walkL': .55, 'walkR': .55, 'beyond': 'bank'}], 'crossings': CROSS, 'junctions': []}
    # ---- the city: the map's outlines round the park, the named towers at their real places
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    BIG = {'sk_central_park_tower': 1.08, 'sk_w111': 1.08, 'sk_park432': 1.1, 'sk_one57': 1.05, 'sk_dakota': 1.1, 'sk_san_remo': 1.15, 'sk_beresford': 1.12, 'sk_eldorado': 1.15}      # (a little taller than life, so they stand clear of the trees)
    S['cityBlocks'] = {'seat': True, 'dusk': .3, 'streetLight': 0, 'reliefM': 330, 'shadows': False, 'oneSigns': True, 'chunkM': 900, 'sky': {'top': TOP, 'horizon': HOR},
                       'areas': [{'kind': 'small', 'drop': True, 'pts': D['outline']}],
                       'zones': [Q(0, 420, 'prewar'), Q(420, 1250, 'midtown'), Q(1250, 4900, 'fifth'), Q(4900, 6050, 'harlem'), Q(6050, END + 1, 'prewar')],
                       'landmarks': [{'kind': 'stands'}],
                       'skyline': {'kit': 'models/nyc/skyline.json', 'items': [{'asset': q['asset'], 'name': q['name'], 'lat': q['center'][0], 'lon': q['center'][1], 'ring': q['ring'], 'scale': [1.0, BIG.get(q['asset'], 1.0)]} for q in D['skyline']]}}
    # ---- what stands along the drive
    z = lambda a, b, **o: {'fromM': a, 'toM': b, **o}; it = lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}
    CROWDED = [(0, 330), (END - 420, END)]
    S['street'] = {'kit': 'models/nyc/park-street.json', 'escort': 60, 'signals': False, 'roofs': {'nearM': 420, 'maxH': 80, 'tank': True, 'share': .6}, 'zones': [],
        'lamps': [z(0, END, kind='parklamp', everyM=46)],
        'every': [z(340, END - 440, asset='parkbench', side='right', lat=8.1, everyM=21, r=1.1), z(350, END - 440, asset='parkbench', side='left', lat=9.5, everyM=26, r=1.1), z(360, END - 440, asset='parkbin', side='right', lat=8.0, everyM=128, r=.5), z(366, END - 440, asset='parkrecycle', side='right', lat=8.0, everyM=128, r=.5),
                  z(300, END - 300, asset='leafpile', side='right', lat=10.2, spread=3, everyM=66, r=1, turn=180), z(330, END - 300, asset='leafpile', side='left', lat=12, spread=3, everyM=78, r=1, turn=180)],
        'fences': [z(340, END - 430, side='left', asset='parkrail', stepM=2.4, back=3.4, gates=mouths['left'], gateM=3.1), z(340, END - 430, side='right', asset='parkhoop', stepM=2.4, back=3.6, gates=mouths['right'], gateM=3.1)],
        'items': [it('pretzels', 400, 'right', lat=8.4), it('hotdogs', 596, 'right', lat=8.6), it('icecream', 1336, 'left', lat=10), it('carriage', 742, 'right', lat=9.2, face='along'), it('horse', 747, 'right', lat=9.2, face='along'), 
                  # the drive's stone arches over the paths and the transverse roads: a parapet at each side
                  *[it('parapet', m + d, sd, lat=6.35 if sd == 'right' else 7.95, rot=0) for m, n in ARCHES for sd in ('left', 'right') for d in [(i - (n - 1) / 2) * 3 for i in range(n)]]]}
    S['company'] = 5
    S['streetPeople'] = {'seed': 101, 'look': LOOK, 'zones': []}      # (owner, 19 Dec: nobody walks or runs along the course: people sit on the benches, the race's spectators stand)
    # ---- trees: the mapped woods and lawns between them; rows along the drive, high enough to ride under
    NY.plant(S, [{'mix': {'elm': .2, 'redoak': .2, 'pinoak': .14, 'sugar': .16, 'scarlet': .12, 'plane': .08, 'late': .06, 'tupelo': .04}}], {'plane': .5, 'elm': .3, 'ginkgo': .2}, {'redoak': .3, 'sugar': .25, 'elm': .25, 'scarlet': .2}, offPaving=True, vergeDensity=.4, forestDensity=0, windows={'everyM': 420, 'lengthM': 160, 'reachM': 300, 'downhill': False, 'keep': .1, 'atLengthM': 200})
    S['suite']['treesNote'] = 'elm, plane, oak, maple, tupelo and ginkgo at peak colour'; S['suite']['vergeCards'] = {'density': 0, 'outM': 12, 'tint': ['#7f9448', '#93a050', '#6f8a40', '#b08a3a'], 'flowers': 0}
    S['treeRows'] = [row(330, 900, 11.5, 'right', ('elm0', 'sugar0', 'plane0', 'elm1'), 15, scale=.9), row(340, 1180, 12.8, 'left', ('elm1', 'scarlet0', 'plane1', 'sugar1', 'elm0'), 16, scale=.9),
                     row(1150, 2080, 11.5, 'right', ('plane0', 'elm0', 'sugar0', 'elm1', 'redoak0'), 14, scale=.92), row(1230, 2080, 12.8, 'left', ('elm0', 'elm1', 'scarlet1', 'elm0'), 14, scale=.95),
                     row(2120, END - 430, 12, 'right', ('elm0', 'pinoak0', 'sugar0', 'plane0', 'scarlet0', 'elm1'), 18, scale=.9), row(2130, END - 430, 13.4, 'left', ('redoak0', 'elm1', 'sugar1', 'late0', 'plane1'), 19, scale=.9),
                     row(10, 330, 17, 'left', ('elm0', 'elm1'), 18, scale=.95), row(END - 420, END - 10, 15, 'both', ('elm0', 'sugar0', 'elm1', 'plane0'), 15, scale=.95)]
    # ---- the views the owner asked to open: from the drive to what lies off it
    def lane(label, *ms, w=18):
        la, lo = at[label]; return [{'lat': round(P0[0] + (la - P0[0]) * t / 12, 6), 'lon': round(P0[1] + (lo - P0[1]) * t / 12, 6), 'widthM': w} for m in ms for P0 in [here(m)] for t in range(1, 13)]
    S['viewLanes'] = [*lane('USS Maine Monument', 510, 560, w=13), *lane('Gapstow Bridge', 880, 910, 950, w=22), *lane('Wollman Rink', 1000, w=16), *lane('Friedsam Memorial Carousel', 1150, 1200, w=13), *lane('The Dairy', 1290, w=12), *lane('Naumburg Bandshell', 1700, w=14),
                      *lane('Bethesda Terrace & Fountain', 2030, 2070, w=18), *lane('Loeb Boathouse', 2170, w=14), *lane('Alice in Wonderland', 2270, w=13), *lane("Cleopatra's Needle", 2740, w=13), *lane('The Metropolitan Museum of Art', 2800, 2880, w=20), *lane('Belvedere Castle', 8560, 8640, w=20), *lane('Bow Bridge', 9330, 9420, w=22), *lane('The Dakota', 9250, w=14), *lane('The San Remo', 9120, w=14)]
    S['sites'] = []
    for m, label, w, d in ((890, (40.76672, -73.97535), 80, 1.5), (2045, 'Bethesda Terrace & Fountain', 70, .12), (8330, (40.7838, -73.9650), 70, 1.6), (2120, 'Loeb Boathouse', 40, .5)):
        st, ln = view(m, *(at[label] if isinstance(label, str) else label), w, d, low='Lake' if m in (2045, 2120) else ''); S['sites'] += st; S['viewLanes'] += ln
    RES = 'Jacqueline Kennedy Onassis Reservoir'; SEEN = []
    for m, n in ((3420, RES), (3540, RES), (3740, RES), (3850, RES), (7640, RES), (8060, RES), (5480, 'Harlem Meer'), (2160, 'The Lake'), (9130, 'The Lake'), (9240, 'The Lake'), (9330, 'The Lake'), (9420, 'The Lake'), (6690, 'The Pool')): st, ln, to = shore(m, n); S['sites'] += st; S['viewLanes'] += ln; SEEN.append((m, to))
    # no row tree stands in an opened view
    for m, (la, lo) in [(m, at[q] if isinstance(q, str) else q) for m, q in ((530, 'USS Maine Monument'), (890, (40.76672, -73.97535)), (1200, 'Friedsam Memorial Carousel'), (2045, 'Bethesda Terrace & Fountain'), (2120, 'Loeb Boathouse'), (8330, (40.7838, -73.965)), (8640, 'Belvedere Castle'), *SEEN)]:
        sd = 'right' if N(la, lo)[1] > 0 else 'left'; new = []
        for q in S['treeRows']:
            if q.get('sides', sd) != sd or q['toM'] < m - 24 or q['fromM'] > m + 24: new.append(q); continue
            if 'sides' not in q: new.append({**q, 'sides': 'left' if sd == 'right' else 'right'})
            new += [{**q, 'sides': sd, 'fromM': a, 'toM': b} for a, b in ((q['fromM'], m - 24), (m + 24, q['toM'])) if b > a]
        S['treeRows'] = new
    S['petals'] = {'zones': [{'fromM': 0, 'toM': END, 'k': .35}], 'colors': ['#d98a2b', '#c4562a', '#e2b440', '#a8472a'], 'count': 220}
    # ---- race day: the marathon's finish on West Drive, then the park's own corners
    G = lambda la, lo: N(la, lo)[0]
    S['raceDay'] = NY.race(FIN, END, [(0, 170, 1.3, 3, .97, 'Finish'), (170, 330, .7, 2, .9, 'Tavern on the Green'), (500, 600, .6, 2, .88, 'Merchants’ Gate'), (1330, 1400, .45, 2, .85, 'The Mall'), (2300, 2560, .4, 2, .9, 'Cat Hill'), (3570, 3650, .6, 2, .88, 'Engineers’ Gate'), (5620, 5850, .45, 2, .92, 'Harlem Hill'), (END - 420, END - 180, .7, 2, .9, 'West Drive'), (END - 180, END, 1.3, 3, .97, 'Finish straight')],
                           ['NYC ♥', 'CAT HILL', 'HARLEM HILL', 'ONE MORE LAP', 'SPRINT'], 101, start=None)
    S['raceDay'].update(fromM=0, kmToGo=[], look=LOOK, flammeRouge=False, barriers=[{'fromM': 0, 'toM': 332}, {'fromM': 490, 'toM': 612}, {'fromM': 3560, 'toM': 3660}, {'fromM': END - 430, 'toM': END}], paint=[{'fromM': a, 'toM': b, 'perKm': 20, 'words': .85} for a, b in ((170, 300), (2320, 2600), (5600, 5880))])
    for c in S['raceDay']['crowd']: c['lat'] = [7.95, 6.35]      # (behind the kerbs, not in the runners' lane; at the barriers as ever)
    S['raceDay']['crowd'].append({'fromM': 330, 'toM': END - 420, 'perM': .045, 'rows': 1, 'flags': .03, 'orange': .05, 'cheer': .6, 'lat': [8.1, 6.5], 'name': 'Along the drive'})      # (here and there someone stands and cheers)
    i = NY.info; S['boards'] = [i(100, 'Park Circuit', '3 laps · 9.8 km'), i(470, 'Columbus Circle'), i(1330, 'The Mall'), i(2290, 'Cat Hill'), i(3560, 'Engineers’ Gate'), i(5560, 'Harlem Hill'), i(9180, 'Strawberry Fields')]
    # ---- the sights, each on its own ground
    P = S['place']; pin = lambda asset, label, bearing=0, **o: P.append(pinned(asset, *at[label], bearing, clearM=o.pop('clearM', 14), **o))
    for a, l, c in (('pk_delacorte', 'Delacorte Theater', 22), ('pk_wollman', 'Wollman Rink', 14), ('pk_imagine', 'Strawberry Fields — Imagine', 10), ('pk_bandshell', 'Naumburg Bandshell', 12), ('pk_dairy', 'The Dairy', 12), ('pk_dana', 'Charles A. Dana Discovery Center', 10),
                    ('pk_blockhouse', 'Blockhouse No. 1', 12), ('pk_conservatory', 'Conservatory Garden', 60), ('pk_columbus', 'Columbus Monument', 10), ('pk_pulitzer', 'Pulitzer Fountain', 14), ('pk_cherryhill', 'Cherry Hill Fountain', 12), ('pk_statue_alice', 'Alice in Wonderland', 8), ('pk_statue_andersen', 'Hans Christian Andersen', 8), ('pk_gate', 'Vanderbilt Gate', 8), ('nyc_met', 'The Metropolitan Museum of Art', 60), ('nyc_gugg', 'Solomon R. Guggenheim Museum', 24), ('nyc_needle', "Cleopatra's Needle", 22)):
        pin(a, l, clearM=c)
    for a, l, c in (('pk_bethesda', 'Bethesda Terrace & Fountain', 40), ('pk_bowbridge', 'Bow Bridge', 12), ('pk_gapstow', 'Gapstow Bridge', 12)): pin(a, l, clearM=c, yAbs=6.6 if 'gapstow' in a else 0)
    pin('nyc_belvedere', 'Belvedere Castle', 0, clearM=26)
    def facing_road(asset, label, m, turn=0, **o):      # (a model's front, −z, turned to the drive at metre m)
        la, lo = at[label]; a, b, _ = line('centralpark')[m // 10]; pin(asset, label, math.degrees(math.atan2((b - lo) * math.cos(math.radians(la)), a - la)) + 180 + turn, **o)      # (the NYC kits face +z)
    facing_road('nyc_tavern', 'Tavern on the Green', 110, clearM=30, y=-.7); facing_road('nyc_maine', 'USS Maine Monument', 560, clearM=12); facing_road('nyc_sherman', 'Sherman Monument', 1010, clearM=8, scale=1.4); facing_road('nyc_engineers', "Engineers' Gate", 3610, clearM=6); facing_road('nyc_lebow', 'Fred Lebow', 3600, clearM=3)   # ([route QC] Tavern: y −0.7, its low corner had stood 0.7 m off the ground)
    facing_road('cp_boathouse', 'Loeb Boathouse', 2200, clearM=20)
    facing_road('cp_cottage', 'Swedish Cottage', 8700, clearM=13)
    facing_road('cp_carousel', 'Friedsam Memorial Carousel', 1200, clearM=19)
    # the finish: grandstands and flags on the meadow side, the race's tents by the Tavern
    def beside_road(asset, m, lat, **o): la, lo, b = spot('centralpark', m % END, lat); P.append(pinned(asset, la, lo, b + (90 if lat < 0 else -90) + 180, clearM=9, **o))
    for m in (END - 46, END - 28, END - 10, 8, 26, 44): beside_road('cp_stand', m, -14.5)
    for m in (END - 78, END - 64, 66, 82, 98): beside_road('cp_flags', m, -13)
    for m in (END - 60, END - 52, END - 44, 150, 158, 166): beside_road('cp_tent', m, 15)
    S['paving'] = []
    S['parkGrounds'] = {'file': 'routes/parks/centralpark-grounds.json', 'reachM': 420, 'path': '#8f8b83', 'bridle': '#9a8468', 'drive': '#83827e'}
    S['buildingKit'] = kit([{'preset': 'nyc-brownstone'}]); S['lookouts'] = []
    S['life'].update(eagles=1, ravens=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 36, 'brakeMps2': 2.8, 'side': 'left', 'lane': .2, 'bearingDeg': 206, 'pushM': -15, 'liftM': 5, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 820, 'camera': 'chase'}
    from centralpark import dress      # [central park treatment, 24 Dec 2026] sights, chapters, set pieces: tools/centralpark/
    return dress(S, at)


SCENES = {'centralpark': centralpark}
if __name__ == '__main__': NY.main(SCENES)
