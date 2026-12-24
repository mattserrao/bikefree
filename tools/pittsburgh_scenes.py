#!/usr/bin/env python3
"""[pittsburgh, 21 Dec 2026] Writes Pittsburgh's scene: one lap of the city at sunset, the week before Christmas.

Owner, 21 Dec: "Option C … goes through the Christmas market … themed winter/Christmas in Pittsburgh … a ground-up build optimized for the route rather than a grid". Answers: sunset;
fresh snow, some falling lightly at times; the line under the great tree on PPG Place, straight out of the market; a holiday crowd, cheering only near the finish; decorations the whole way
("Christmas magic"); the old PGH map goes.

  python3 tools/pittsburgh_road.py                    the road
  python3 tools/pittsburgh_kit.py                     what stands in the streets: chalets, trees, lamps, snow
  node tools/bake_pittsburgh_landmarks.mjs            the old map's landmarks, bridges and stadiums as models
  python3 tools/fetch_osm_corridor.py pghchristmas && python3 tools/pittsburgh_scenes.py --rivers && python3 tools/fetch_open_landdata.py pghchristmas
  python3 tools/pittsburgh_scenes.py                  this scene
  python3 tools/build_places.py pghchristmas && python3 tools/build_terrain_grid.py pghchristmas && python3 tools/build_far_city.py pghchristmas
  npm run segments && npm run routes:build
Distances are metres along the GPX; the line is at 60."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
import pittsburgh_road as road_

ID = 'pghchristmas'; US, PGH = ['us'], ['v', '#111214', '#f5b800', '#111214']
WHITE = ('frostgress',) * 4
PG = Region('norge', board='us', words=['GO GO GO!', 'DIG DEEP', 'HO HO HO', 'YOU GOT THIS', 'LET IT SNOW', 'PEDAL!', 'SLEIGH IT', 'RIDE ON', 'JOLLY LEGS', 'ONE MORE HILL', 'HERE WE GO'], shirts=['#b3202a', '#f4f5f0', '#1f6b3a', '#f5b800'], cars=(),
            trees={'vinterbjork0': 'vinterbjork', 'vinterbjork1': 'vinterbjork', 'vintereik0': 'vintereik', 'vintereik1': 'vintereik', 'vintereik2': 'vintereik', 'snogran0': 'snogran', 'snogran1': 'snogran'}, crowns={'vinterbjork': [2.4, 3], 'vintereik': [4.6, 7], 'snogran': [2.5, 6]}, roles=json.load(open(os.path.join(ROOT, 'routes/scenes/lofoten.json')))['vegetation']['zones']['roles'], swap=json.load(open(os.path.join(ROOT, 'routes/scenes/lofoten.json')))['vegetation']['zones']['swap'], under=['frostgress'] * 4, alpine={'vintereik': 1}, grasses=[['frostgress', .8], ['frostgress', 1]], cover=WHITE,
            packs=('alps',), labels={'finish': 'START · FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, flags=[US] * 3 + [PGH], tint=('#dfe5e8', '#e9eef0', '#cfd8dc', '#f2f5f6'))
# out in the cold: wool coats and bright hats
LOOK = {'hairs': [0, 0, 1, 1, 2, 3, 4], 'skin': ['#f0c8a4', '#e2b088', '#c98f63', '#a86f47', '#8a5634', '#6b4128', '#f6d8b8'], 'jackets': 1, 'sleeves': 1, 'skirts': 0, 'caps': .55, 'packs': .12,
        'shirts': ['#8f1f28', '#1f5a38', '#2c3b60', '#3a3f45', '#e9e6de', '#c9a24a', '#7a2f36', '#23262c', '#3f5a6b', '#b8482e', '#5a3f6b'], 'pants': ['#23262c', '#2c3446', '#34455f', '#1b1d21', '#4a4038'], 'shorts': ['#23262c'], 'skirtCols': ['#23262c']}
ST, DECKS = road_.streets(); POOL = 216.6
def at(name, k=0): return ST[name][k]


def rivers():
    """The three rivers into the map's cached features: the corridor's tiles hold them only in part."""
    p = os.path.join(ROOT, 'tools/.cache', f'osm-{ID}', 'features.json'); F = json.load(open(p)); F['areas'] = [a for a in F['areas'] if a['tags'].get('water') != 'river' and a['tags'].get('note') != 'pittsburgh']
    for w in json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json')))['rivers']: F['areas'].append({'ring': w['ring'], 'tags': {'natural': 'water', 'water': 'river', 'name': w['name'], 'note': 'pittsburgh'}})
    json.dump(F, open(p, 'w')); print('rivers', len(F['areas']))


# ---------------------------------------------------------------------------------------------------------------- what each stretch is: the street, its width, its buildings, its lights
B = {n: (a, b) for n, (a, b) in zip(('clemente', 'westend', 'mcardle', 'birmingham', 'bloomfield'), DECKS)}
def stretches(END):
    """(from, to, buildings, carriageway half widths left right, pavements left right, beyond, how dressed). Riding on the right: left is the other lane."""
    A = at; g = lambda n, k=0: A(n, k)
    return [
        (0, 104, 'market', 4.4, 4.4, 6, 6, 'stone', 'plaza'), (104, 149, 'downtown', 4.6, 4.6, 3.4, 3.4, 'street', 'main'),
        (149, g('Commonwealth Place'), 'tower', 8, 6.4, 4, 4, 'street', 'main'), (g('Commonwealth Place'), g('Penn Avenue'), 'tower', 7, 6.4, 4, 4, 'street', 'main'), (g('Penn Avenue'), g('6th Street'), 'downtown', 5.6, 5.6, 4, 4, 'street', 'main'),
        (g('6th Street'), B['clemente'][0], 'downtown', 5.6, 5.6, 4, 4, 'street', 'main'), (*B['clemente'], 'none', 5.6, 5.6, 0, 0, 'none', 'bridge'),
        (B['clemente'][1], g('Mazeroski Way'), 'shore', 5.8, 5.8, 4, 4, 'street', 'main'), (g('Mazeroski Way'), g('Reedsdale Street'), 'shore', 5.6, 5.6, 4, 4, 'street', 'main'), (g('Reedsdale Street'), B['westend'][0], 'shore', 6, 6, 3, 3, 'none', 'plain'),
        (B['westend'][0], B['westend'][1], 'none', 6, 6, 0, 0, 'none', 'bridge'), (B['westend'][1], 4560, 'none', 6, 6, 1.8, 1.8, 'none', 'plain'), (4560, 6500, 'works', 5.8, 5.8, 1.8, 1.8, 'none', 'river'), (6500, g('Arlington Avenue'), 'main', 5.8, 5.8, 3, 3, 'street', 'main'),
        (g('Arlington Avenue'), g('Merrimac Street'), 'row', 5, 5, 1.8, .4, 'none', 'climb'), (g('Merrimac Street'), g('Virginia Avenue'), 'home', 5.5, 3.85, 1.9, 1.9, 'street', 'homes'), (g('Virginia Avenue'), g('Grandview Avenue'), 'home', 5.5, 3.85, 1.9, 1.9, 'street', 'homes'), (g('Grandview Avenue'), g('Wyoming Street') - 330, 'overlook', 4.8, 4.8, 2.4, 2.2, 'street', 'view'),
        (g('Wyoming Street') - 330, g('Wyoming Street') + 200, 'shops', 4.8, 4.8, 2.8, 2.8, 'street', 'main'), (g('Wyoming Street') + 200, g('Beltzhoover Avenue'), 'home', 5.5, 3.85, 1.9, 1.9, 'street', 'homes'), (g('Beltzhoover Avenue'), g('East Warrington Avenue'), 'home', 5.5, 3.85, 1.9, 1.9, 'street', 'homes'),
        (g('East Warrington Avenue'), g('Arlington Avenue', 1), 'shops', 4.8, 4.8, 2.6, 2.6, 'street', 'main'), (g('Arlington Avenue', 1), g('South 18th Street'), 'home', 5.5, 3.85, 1.9, 1.9, 'street', 'homes'), (g('South 18th Street'), g('East Carson Street', 1) - 560, 'home', 5.5, 3.85, 1.7, 1.7, 'street', 'slopes'),
        (g('East Carson Street', 1) - 560, g('East Carson Street', 1), 'row', 5.6, 3.95, 2.4, 2.4, 'street', 'homes'), (g('East Carson Street', 1), B['birmingham'][0] - 90, 'south', 6.6, 6.6, 3.6, 3.6, 'street', 'main'), (B['birmingham'][0] - 90, B['birmingham'][1], 'none', 6, 6, 0, 0, 'none', 'bridge'),
        (B['birmingham'][1], 19470, 'uptown', 6.2, 5, 2.8, 2.8, 'street', 'homes'), (19470, g('North Craig Street'), 'campus', 6.6, 6.6, 3.8, 3.8, 'street', 'main'), (g('North Craig Street'), g('Bigelow Boulevard'), 'row', 5.7, 4.1, 2.6, 2.6, 'street', 'homes'), (g('Bigelow Boulevard'), B['bloomfield'][0], 'none', 6, 6, 1.8, 1.8, 'none', 'plain'),
        (*B['bloomfield'], 'none', 6, 6, 0, 0, 'none', 'bridge'), (B['bloomfield'][1], g('Penn Avenue', 1), 'bloom', 5.6, 5.6, 3, 3, 'street', 'main'), (g('Penn Avenue', 1), g('Butler Street'), 'row', 5.7, 4.2, 2.8, 2.8, 'street', 'homes'), (g('Butler Street'), g('Penn Avenue', 2), 'law', 5.4, 5.4, 3, 3, 'street', 'main'),
        (g('Penn Avenue', 2), 26160, 'works', 5.8, 5.8, 2.8, 2.8, 'street', 'plain'), (26160, g('11th Street'), 'hall', 5.8, 5.8, 3.4, 3.4, 'street', 'main'), (g('11th Street'), g('Forbes Avenue'), 'tower', 8, 6.6, 4, 4, 'street', 'main'),
        (g('Forbes Avenue'), g('Market Square') - 5, 'downtown', 5, 5, 3.6, 3.6, 'street', 'main'), (g('Market Square') - 5, END + 1, 'market', 4.4, 4.4, 6, 6, 'stone', 'plaza')]


def district(a, kind):
    """Whose street it is: its lamp banners, its lights' colours."""
    if a < 1165 or kind in ('market',) or a >= at('11th Street'): return 'down'
    if a < 3500: return 'shore'
    if a < at('Arlington Avenue'): return 'strip'
    if a < at('South 18th Street'): return 'mount'
    if a < B['birmingham'][1]: return 'south'
    if a < B['bloomfield'][0]: return 'oak'
    if a < at('Butler Street'): return 'bloom'
    return 'law' if a < at('Penn Avenue', 2) else 'strip'
LIGHTS = {'down': dict(schemes=['warm', 'gold', 'warm', 'redgreen'], eaves='warm', trees='warm'), 'shore': dict(schemes=['gold', 'gold', 'ice'], eaves='gold', trees='gold'), 'mount': dict(schemes=['ice', 'ice', 'warm'], eaves='multi', trees='ice'), 'south': dict(schemes=['redgreen', 'warm', 'multi'], eaves='warm', trees='warm'),
          'oak': dict(schemes=['bluegold', 'gold'], eaves='gold', trees='blue'), 'bloom': dict(schemes=['tricolor'], eaves='tricolor', trees='warm'), 'law': dict(schemes=['ice', 'blue', 'warm'], eaves='ice', trees='ice'), 'strip': dict(schemes=['multi', 'warm'], eaves='multi', trees='warm')}
# what stands on a shopping street's pavement, district by district
STREET = {'down': ['nutcracker', 'spruce3', 'santamail', 'parkbench', 'spruce3', 'starpost', 'shokasen', 'gifts', 'parkbench', 'bauble1'], 'shore': ['spruce3', 'parkbench', 'starpost', 'spruce3', 'hotdogs', 'shokasen', 'snowheap'], 'mount': ['spruce3', 'parkbench', 'penguins', 'spruce3', 'santamail', 'candycane'],
          'south': ['spruce3', 'parkbench', 'sleigh', 'spruce3', 'nutcracker', 'pretzels', 'candycane', 'shokasen', 'spruce3'], 'oak': ['spruce3', 'parkbench', 'starpost', 'spruce3', 'snowman', 'parkbench', 'shokasen'], 'bloom': ['produce', 'spruce3', 'cafe', 'sleigh', 'spruce3', 'parkbench', 'candycane'],
          'law': ['spruce3', 'parkbench', 'penguins', 'spruce3', 'santamail', 'bikes', 'starpost'], 'strip': ['produce', 'smoker', 'produce', 'spruce3', 'pretzels', 'produce', 'snowheap', 'sleigh']}
YARD = ['snowman', 'reindeer', 'spruce3', 'penguins', 'sleigh', 'candycane', 'reindeer', 'spruce1', 'starpost', 'reindeer', 'gifts', 'santamail', 'snowman', 'spruce3']


def pghchristmas():
    S, END, FIN, R = PG.scene(ID, 'Pittsburgh', 'Pittsburgh, United States',
        'Sunset, the week before Christmas, and the snow is still fresh. Over the yellow bridge to the ballpark, across the Ohio and up McArdle Roadway to Grandview, where the whole city lies lit below; down through the South Side Slopes, along Carson Street, past the Cathedral of Learning and home through the Strip to the market in Market Square and the great tree on PPG Place.',
        21121, [], light='evening', air='clear', snow=(-330, 160), clouds=8)
    S['title'] = 'Pittsburgh'; FIN = 60; Z = stretches(END); N = lambda la, lo: near(ID, la, lo)
    S['biome'] = 'forest'; S['season'] = 'winter'; S['packs'] = ['norge', 'alps']; S['people'] = {'tempC': -2}
    S['osm'].update(corridorM=420, tileDeg=.011, buildingRelations=True); S['places'].update(buildingsM=250, footprints=['osm'], trimM=8.4, powerM=0)
    S['terrainBuild'].update(padM=5000, lakes=True, osmWater=True, minLakeHa=1, fineM=700, riverPools=[[*w['in'], POOL] for w in json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json')))['rivers']]); S['terrainBuild'].pop('mapLakes', None); S.pop('farLand', None); S['water'] = {'lakeReachM': 6000, 'mirror': .5}
    # Grandview's side: the ground beside it no higher than the road, falling away to the rivers
    lap, _, _, _ = road_.lap(); g0, g1 = at('Grandview Avenue') - 20, at('Wyoming Street') - 300; pts = []
    for m in range(g0, g1, 10):
        i = round(m / 10); a, b = lap[i - 1], lap[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1]); q = lap[i]; pts.append([round(40.44 + q[1] / road_.KY, 6), round(-80 + q[0] / road_.KX, 6), round(q[2], 1), round(-(b[1] - a[1]) / L, 3), round((b[0] - a[0]) / L, 3)])
    S['terrainBuild']['openSides'] = [{'points': pts, 'outM': 130, 'slope': .3}]
    S['sound'] = {'note': 'sleigh bells far off, a choir in the market, snow underfoot, a towboat on the river', 'base': {'woods': .1, 'open': .25}}
    # ---- the light: the sun on the hills over the Ohio, the snow blue in the shade and rose where it is lit, every window on
    TOP, HOR = '#2d5190', '#f2b48c'
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 8, 'az': 238}, 'windowM': 5000, 'shade': [.6, .45], 'tune': {'elev': 4, 'az': 238, 'top': TOP, 'horizon': HOR, 'sun': '#ffb084', 'hemiSky': '#d2d6d8', 'hemiGround': '#aaa69c', 'hemiI': 1.08, 'sunI': .5, 'exposure': 1.08}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': .9, 'contrast': .06, 'warm': 0, 'lift': .012, 'sun': 1.0, 'sky': 1.0}}; S['grade'] = {**S.get('grade', {}), 'contact': 0}
    S['palette'] = {**S['palette'], 'grass': '#e6ecf4', 'meadow': '#edf2f8', 'rock': '#6e778c', 'cliff': '#646c82', 'cutRock': '#6c7488', 'scree': '#b9c0ca', 'sand': '#d3d8e0', 'water': '#2f4a68', 'shallowWater': '#5a728c', 'snow': '#f4f7fc', 'ice': '#d4e6f0', 'forest': '#a9a7ac', 'canopy': '#8f8a90', 'forestFloor': '#e2e7ef', 'shrub': '#c6cad2', 'hay': '#e8edf4',
                    'farmland': '#e6ecf3', 'village': '#dfe4ec', 'villageAmount': .4, 'farTint': '#b9a9bc', 'farTintAmount': .34, 'alpineScree': .1, 'turfNeutral': 1}
    PG.plant(S, [{'mix': {'vintereik': .84, 'snogran': .1, 'vinterbjork': .06}}], {'vintereik': .8, 'snogran': .2}, {'vintereik': .9, 'snogran': .1}, canopyM=14, forestDensity=.9, vergeDensity=.2, coverBoost=.6, offPaving=True, windows={'everyM': 420, 'lengthM': 180, 'reachM': 300, 'downhill': True, 'downhillM': 260, 'keep': .1, 'atLengthM': 220})
    S['vegetation']['zones']['flowers'] = {k: ['frostgress'] * 2 for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    S['suite']['treesNote'] = 'bare woods on the hillsides, snow on every limb'; S['suite']['clouds'] = .22; S['suite']['vergeCards'] = {'density': 0, 'outM': 11, 'tint': list(PG.tint), 'flowers': 0}
    S['snowLineM'] = 5000; S['palette']['canopy'] = '#9a8f8d'; S['palette']['steepSoil'] = '#8c8a92'; S['palette'].pop('argillite', None)      # (the ground's own colour is the snow: the height shader's would whiten the woods and the rock too)
    S['treeRows'] = [{'ring': r, 'spacingM': 7.4, 'ground': '#837d8a', 'edgeM': 2, 'species': ['vintereik0', 'vintereik1', 'vintereik2', 'vintereik0', 'vintereik1', 'snogran0', 'vintereik2'], 'scale': 1.0, 'fromM': 0, 'toM': END} for r in json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json')))['woods']]
    S['vista'] = {'rock': {'ribs': .15, 'ledges': .25, 'scree': 0, 'cuts': 0}, 'snow': {'gullies': 0, 'ledges': 0}, 'meadow': {'mottle': .1}, 'forest': {'crowns': .3, 'boost': .7}, 'haze': {'strength': .14, 'rangeM': 12000, 'falloffM': 700, 'blue': .3}, 'ridgeInk': {'strength': .12, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 10, 'minM': 7000, 'maxM': 16000, 'spanM': 1300}}
    S['atmosphere'] = {'fogNearM': 2200, 'fogFarM': 22000, 'airDensity': .00005, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'snow'], 'labels': {'clear': 'Sunset on fresh snow', 'clouds': 'Snow clouds', 'snow': 'Snow'}}
    S['groundMesh'] = {'fineCells': 32, 'easeM': [9, 20], 'fineRoad': True}
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300, 'rails': False}; S['streetFurniture'] = False; S['placeGlow'] = 1.2; S['placeLodM'] = [160, 700]; S['placeTrim'] = False
    # ---- the road: ploughed to the asphalt, wet with salt; the market and the plaza on stone
    sett = lambda a, b: {'fromM': a, 'toM': b, 'surface': 'sett', 'tone': 1.0, 'warm': 0, 'edges': False, 'centre': 0}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'tint': [1.28, 1.14, .96], 'zones': [sett(0, 104), {'fromM': 104, 'toM': at('Market Square') - 5, 'surface': 'worn', 'tone': 1.08, 'warm': 0, 'edges': False, 'patches': .25}, sett(at('Market Square') - 5, END)]}
    CORNERS = [(at(n, k), 0, 0) for n, k in ()]
    S['avenue'] = {'asphalt': '#8d8d88', 'walk': '#a7a49e', 'kerb': '#a9a7a2', 'stone': '#a8998c', 'snow': 1, 'snowbank': 1, 'rails': [{'fromM': a - 14, 'toM': b + 14} for n, (a, b) in B.items() if n != 'clemente'], 'lawn': '#eef2f7', 'smooth': True, 'chunkM': 420, 'stretches': [{'fromM': a, 'toM': b, 'left': l, 'right': r, 'walkL': wl, 'walkR': wr, 'beyond': by, **({'beyondL': 'none'} if d == 'view' else {})} for a, b, _, l, r, wl, wr, by, d in Z], 'crossings': [], 'junctions': []}
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': n, 'style': 'placed', 'halfM': 9} for n, (a, b) in B.items()]
    # ---- the city
    S['cityBlocks'] = {'seat': True, 'dusk': 1, 'streetLight': .85, 'nightGlow': .42, 'snow': 1, 'festive': 1, 'reliefM': 42, 'chunkM': 640, 'oneSigns': True, 'shadows': False, 'sky': {'top': TOP, 'horizon': HOR}, 'boards': 'en',
                       'zones': [{'fromM': a, 'toM': b, 'kind': f'pgh-{k}'} for a, b, k, *_ in Z if k != 'none'], 'otherwise': 'pgh-home', 'baked': {'file': 'models/pittsburgh/landmarks.bin.gz', 'skip': ['grandview-overlooks']}}
    S['cityBlocks']['open'] = [{'fromM': 4500, 'toM': 6500, 'side': 'left', 'outM': 120}, {'fromM': at('Grandview Avenue') - 30, 'toM': at('Wyoming Street') - 300, 'side': 'left', 'outM': 90}]; S['cityBlocks']['lightCellM'] = 5; S['cityBlocks']['lightHighM'] = [212, 170]
    # ---- what stands in the streets (tools/pittsburgh_kit.py), by how each stretch is dressed
    z = lambda a, b, **o: {'fromM': a, 'toM': b, **o}; it = lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}; BOTH = (('left', 4), ('right', 5)); CAR = ['#8f1f28', '#23262c', '#c9ccce', '#2c3b60', '#5f6b52', '#e9ebea', '#6b4a34']
    lamps, every, fences, items, rows = [], [], [], [], []
    for a, b, kind, l, r, wl, wr, by, d in Z:
        if b - a < 24: continue
        if d in ('main', 'plaza'): lamps.append(z(a, b, kind=f'lamp-{district(a, kind)}', everyM=30))
        elif d in ('homes', 'slopes', 'view', 'plain', 'river', 'climb'): lamps.append(z(a, b, kind=f'lamp-{district(a, kind)}' if d == 'view' else 'pghlamp', everyM={'view': 34, 'homes': 38, 'slopes': 38, 'climb': 30}.get(d, 40), side='right' if d in ('climb',) else None)); lamps[-1] = {k: v for k, v in lamps[-1].items() if v is not None}
        for sd, W in BOTH:
            h, w = (l, wl) if sd == 'left' else (r, wr)
            if d == 'main':
                every += [z(a + 9, b - 6, assets=['baretree1', 'baretree2', 'baretree1'], side=sd, lat=round(h + .95, 2), everyM=17, r=.9, turn=360, scales=[.72, .9]), z(a + 14, b - 6, assets=STREET[district(a, kind)], side=sd, lat=round(h + 1.25, 2), everyM=19 if district(a, kind) in ('strip', 'bloom') else 24, r=1.0, scales=[.8, 1])]
            elif d in ('homes', 'slopes'):
                if sd == 'left': every.append(z(a + 12, b - 8, asset=None, assets=['sedan', 'suv', 'hatch', 'sedan'], side=sd, lat=round(h - 1.12, 2), everyM=30, face='along', paints=CAR, r=2.4, rot=0))      # (parked in their own lane on the far side: the rider's half stays clear)
                every += [z(a + 14, b - 8, assets=YARD, side=sd, lat=round(h + w + .9, 2), spread=1.6, everyM=13, r=1.0, scales=[.75, 1]), z(a + 16, b - 10, assets=['baretree1', 'baretree3', 'spruce2', 'baretree2'], side=sd, lat=round(h + w + 2.4, 2), spread=3, everyM=30, r=1.4, turn=360, scales=[.75, 1])]
            elif d == 'view' and sd == 'left': every.append(z(a + 40, b - 30, assets=['baretree2', 'spruce3'], side=sd, lat=round(h + w - .7, 2), everyM=74, r=1, turn=360, scales=[.62, .7]))
            elif d in ('view', 'plain', 'river', 'climb'):
                every += [z(a + 10, b - 8, assets=['baretree1', 'spruce2', 'baretree3', 'baretree2', 'spruce1'], side=sd, lat=round(h + w + 2.2, 2), spread=5, everyM=26 if d != 'climb' else 20, r=1.3, turn=360, scales=[.8, 1.1], flatM=2.4)]
    # the market: chalets both sides of the way through the square, the arch at each end; then the plaza, the rink, the tree
    LINE = 60; tree = N(*road_.TREE); m0 = at('Market Square')
    for k, m in enumerate(range(m0 + 6, END - 92, 6)):
        for sd in ('left', 'right'): items.append(it(f'chalet{(k + (sd == "left")) % 3 + 1}', m, sd, lat=7.1, r=1.9))
    items += [it('xarch', m0 - 6, 'right', lat=0, face='along', r=.1), it('xarch', END - 78, 'right', lat=0, face='along', r=.1), it('rink', tree[0], 'left' if tree[1] < 0 else 'right', lat=round(abs(tree[1]), 1), r=12, up=.32), it('greattree', tree[0], 'left' if tree[1] < 0 else 'right', lat=round(abs(tree[1]), 1), r=1, up=1.05)]
    items += [it('firepit', m, sd, lat=5.2, r=.5) for m, sd in ((m0 + 27, 'left'), (m0 + 75, 'right'), (END - 100, 'left'))] + [it('nutcracker', m, sd, lat=5.0, r=.5, scale=1.15) for m in (m0 - 3, END - 74) for sd in ('left', 'right')] + [it(a, m, sd, lat=q, r=1) for a, m, sd, q in (('bauble1', 96, 'left', 6.4), ('bauble2', 90, 'right', 6.4), ('gifts', 84, 'left', 6.2), ('candycane', 108, 'right', 6.2))]
    # the city's other trees, and the crèche by the steel tower
    g = at('Grant Street', 0); items += [it('nativity', g + 150, 'right', lat=13.5, r=4), it('greattree', at('Forbes Avenue') - 40, 'left', lat=14, r=2, scale=.62), it('greattree', at('Penn Avenue') + 40, 'right', lat=13, r=2, scale=.7), it('greattree', at('Wyoming Street') - 60, 'right', lat=10, r=2, scale=.42), it('greattree', 20780, 'right', lat=19, r=3, scale=.62), it('greattree', B['clemente'][1] + 70, 'left', lat=12, r=2, scale=.5)]
    # Grandview's platforms; hoops of light over the road where a district begins
    gv = at('Grandview Avenue'); items += [it('overlook', m, 'left', lat=8.0, r=1, rot=180) for m in (gv + 330, gv + 590, gv + 820)]
    items += [it('lightarch', m, 'right', lat=0, face='along', r=.1) for m in (1990, at('East Carson Street', 1) + 60, at('East Carson Street', 1) + 78, 19530, 19548, B['bloomfield'][1] + 30, B['bloomfield'][1] + 48, 26200, 26218, 26236)]
    # along the Ohio: mills with their furnaces lit, coal cranes on the bank
    WC = at('West Carson Street'); items += [it('stack', m, 'left', lat=q, r=18, rot=r_) for m, q, r_ in ((WC + 330, 46, 0), (WC + 960, 50, 4), (WC + 1640, 46, -5))] + [it('gantry', m, 'left', lat=62, r=5, rot=180) for m in (WC + 160, WC + 620, WC + 1300, WC + 1900)] + [it('starpost', m, 'left', lat=9.5, r=1, scale=1.5) for m in range(WC + 120, 6400, 260)]
    fences.append(z(WC + 60, 6480, side='left', asset='track', stepM=12, back=round(17 - 5.8 - 1.8, 2)))
    # what goes by itself: a holiday train by the river, towboats on all three, both inclines, sledges on the hills
    PL = json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json'))); inc = {q['name'].split()[0]: q['path'] for q in PL['inclines']}; TR = ['loco'] + ['boxcar', 'hopper', 'hopper'] * 4
    river = lambda *p, **o: {'kind': 'line', 'path': [list(q) for q in p], 'asset': 'towboat', 'y': POOL + .3, 'speed': 2.6, 'restM': 60, **o}
    movers = [{'kind': 'line', 'cars': TR, 'gapM': 14.6, 'fromM': WC + 60, 'toM': 6480, 'side': 'left', 'lat': 17, 'upM': .42, 'speed': 9, 'restM': 500, 'offsetM': 700},
              river((40.4452, -80.0110), (40.4462, -80.0040), (40.4483, -79.9950), (40.4540, -79.9850)), river((40.4452, -80.0190), (40.4478, -80.0262), (40.4530, -80.0330), offsetM=500), river((40.4400, -80.0140), (40.4360, -80.0040), (40.4335, -79.9900), (40.4335, -79.9740), (40.4300, -79.9650), offsetM=900), river((40.4335, -79.9700), (40.4345, -79.9860), (40.4375, -80.0050), offsetM=300),
              *[{'kind': 'shuttle', 'asset': a, 'path': inc[n][::k], 'upM': 1.6, 'speed': 2.7, 'waitS': 14, 'phase': ph, 'trackM': 2.1, 'turns': False} for n, a in (('Duquesne', 'incline1'), ('Monongahela', 'incline2')) for k, ph in ((1, 0), (-1, 0))],
              *[{'kind': 'sled', 'asset': a, 'atM': m, 'side': sd, 'from': 46, 'to': lo, 'speed': 5, 'waitS': 5, 'count': 2, 'phase': k * .23} for k, (m, sd, lo) in enumerate(((2560, 'right', 13), (2590, 'right', 13), (12180, 'right', 11), (15240, 'left', 11), (15290, 'left', 11), (18760, 'left', 12), (18800, 'left', 12), (21700, 'left', 13), (21740, 'left', 13))) for a in (('sled1', 'sled2')[k % 2],)]]
    S['street'] = {'kit': 'models/pittsburgh/street.json', 'escort': 60, 'signals': False, 'movers': movers, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': lamps, 'every': every, 'fences': fences, 'items': items}
    rv = 'left'      # (Grandview is ridden east, the city below on the left and ahead)
    S['festive'] = {'k': 1, 'far': .5, 'clear': [[m0 - 40, m0]], 'trees': [{'lat': 40.44182, 'lon': -80.01268, 'h': 46, 'r': 24, 'scheme': 'multi'}],
                    'zones': [z(a, b, dress=d, **({'halfM': 9} if d == 'plaza' else {}), **({'side': rv} if d == 'view' else {}), **LIGHTS[district(a, kd)]) for a, b, kd, _, _, _, _, _, d in Z]}
    S['petals'] = {'snow': True, 'colors': ['#f6f9ff', '#e9eefa', '#ffffff'], 'count': 1500, 'zones': [z(a, b, k=k) for a, b, k in ((0, 1100, .5), (4600, 7300, .35), (8800, 12300, .7), (14800, 17300, .55), (19700, 22300, .7), (26160, END, .6))]}
    WK = {'plaza': 26, 'main': 9, 'homes': 3.4, 'slopes': 3, 'view': 8}
    S['streetPeople'] = {'seed': 212, 'look': LOOK, 'zones': [z(a, b, per100=WK[d] if kind not in ('tower', 'downtown', 'south', 'hall') or d != 'main' else 13, walk=[1.2, max(1.7, min(wl, wr) - .5)]) for a, b, kind, l, r, wl, wr, by, d in Z if d in WK and b - a > 30]}
    S['buildingKit'] = kit([{'preset': 'pittsburgh-rowhouse'}]); S['lookouts'] = []; S['paving'] = []; S['company'] = 5
    S['raceDay'] = PG.race(FIN, END, [(0, 100, .8, 2, .95, 'Finish'), (END - 76, END, 1.1, 3, .95, 'Market Square')], ['PGH ♥', 'YINZ GOT THIS', 'MCARDLE', 'GRANDVIEW', 'ALMOST HOME'], 2112, start=None)
    S['raceDay'].update(fromM=0, kmToGo=[], look=LOOK, flammeRouge=False, barriers=[{'fromM': 0, 'toM': 100}, {'fromM': END - 70, 'toM': END}])
    i = PG.info; S['boards'] = [i(at('P J McArdle Roadway') - 60, 'McArdle Roadway', '1.5 km · 5.9 %'), i(at('Grandview Avenue') + 40, 'Grandview Avenue')]
    S['life'].update(eagles=0, ravens=0)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'brakeMps2': 3.0, 'side': 'right', 'lane': .2, 'turnDeg': 55, 'bearingDeg': 352, 'pushM': -18, 'liftM': 3.2, 'pitchDeg': 7, 'arcM': 7, 'arcUpM': 2}   # (from past the line back to the tree and the gantry)
    S['preview'] = {'positionM': 11000, 'camera': 'chase'}
    return S


SCENES = {}      # (the Christmas lap itself was removed on 24 Dec 2026: this file stays for what pittsburgh_oakland_scenes.py takes from it)
