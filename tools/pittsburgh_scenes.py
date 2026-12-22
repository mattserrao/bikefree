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
            packs=('alps',), labels={'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, flags=[US] * 3 + [PGH], tint=('#dfe5e8', '#e9eef0', '#cfd8dc', '#f2f5f6'))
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
        (g('Arlington Avenue'), g('Merrimac Street'), 'row', 5, 5, 1.8, .4, 'none', 'climb'), (g('Merrimac Street'), g('Virginia Avenue'), 'home', 4.6, 4.6, 1.9, 1.9, 'street', 'homes'), (g('Virginia Avenue'), g('Grandview Avenue'), 'home', 4.6, 4.6, 1.9, 1.9, 'street', 'homes'), (g('Grandview Avenue'), g('Wyoming Street') - 330, 'overlook', 4.8, 4.8, 2.4, 2.2, 'street', 'view'),
        (g('Wyoming Street') - 330, g('Wyoming Street') + 200, 'shops', 4.8, 4.8, 2.8, 2.8, 'street', 'main'), (g('Wyoming Street') + 200, g('Beltzhoover Avenue'), 'home', 4.6, 4.6, 1.9, 1.9, 'street', 'homes'), (g('Beltzhoover Avenue'), g('East Warrington Avenue'), 'home', 4.6, 4.6, 1.9, 1.9, 'street', 'homes'),
        (g('East Warrington Avenue'), g('Arlington Avenue', 1), 'shops', 4.8, 4.8, 2.6, 2.6, 'street', 'main'), (g('Arlington Avenue', 1), g('South 18th Street'), 'home', 4.6, 4.6, 1.9, 1.9, 'street', 'homes'), (g('South 18th Street'), g('East Carson Street', 1) - 560, 'home', 4.6, 4.6, 1.7, 1.7, 'street', 'slopes'),
        (g('East Carson Street', 1) - 560, g('East Carson Street', 1), 'row', 4.8, 4.8, 2.4, 2.4, 'street', 'homes'), (g('East Carson Street', 1), B['birmingham'][0] - 90, 'main', 6.6, 6.6, 3.6, 3.6, 'street', 'main'), (B['birmingham'][0] - 90, B['birmingham'][1], 'none', 6, 6, 0, 0, 'none', 'bridge'),
        (B['birmingham'][1], 19470, 'uptown', 6, 6, 2.8, 2.8, 'street', 'homes'), (19470, g('North Craig Street'), 'oakland', 6.6, 6.6, 3.8, 3.8, 'street', 'main'), (g('North Craig Street'), g('Bigelow Boulevard'), 'row', 5.2, 5.2, 2.6, 2.6, 'street', 'homes'), (g('Bigelow Boulevard'), B['bloomfield'][0], 'none', 6, 6, 1.8, 1.8, 'none', 'plain'),
        (*B['bloomfield'], 'none', 6, 6, 0, 0, 'none', 'bridge'), (B['bloomfield'][1], g('Penn Avenue', 1), 'shops', 5.6, 5.6, 3, 3, 'street', 'main'), (g('Penn Avenue', 1), g('Butler Street'), 'row', 5.4, 5.4, 2.8, 2.8, 'street', 'homes'), (g('Butler Street'), g('Penn Avenue', 2), 'shops', 5.4, 5.4, 3, 3, 'street', 'main'),
        (g('Penn Avenue', 2), 26320, 'works', 5.8, 5.8, 2.8, 2.8, 'street', 'plain'), (26320, g('11th Street'), 'strip', 5.8, 5.8, 3.4, 3.4, 'street', 'main'), (g('11th Street'), g('Forbes Avenue'), 'tower', 8, 6.6, 4, 4, 'street', 'main'),
        (g('Forbes Avenue'), g('Market Square') - 5, 'downtown', 5, 5, 3.6, 3.6, 'street', 'main'), (g('Market Square') - 5, END + 1, 'market', 4.4, 4.4, 6, 6, 'stone', 'plaza')]


def pghchristmas():
    S, END, FIN, R = PG.scene(ID, 'Pittsburgh', 'Pittsburgh, United States',
        'Sunset, the week before Christmas, and the snow is still fresh. Over the yellow bridge to the ballpark, across the Ohio and up McArdle Roadway to Grandview, where the whole city lies lit below; down through the South Side Slopes, along Carson Street, past the Cathedral of Learning and home through the Strip to the market in Market Square and the great tree on PPG Place.',
        21121, [], light='evening', air='clear', snow=(-330, 160), clouds=8)
    S['title'] = 'Pittsburgh'; FIN = 60; Z = stretches(END); N = lambda la, lo: near(ID, la, lo)
    S['biome'] = 'forest'; S['season'] = 'winter'; S['packs'] = ['norge', 'alps']; S['people'] = {'tempC': -2}
    S['osm'].update(corridorM=420, tileDeg=.011, buildingRelations=True); S['places'].update(buildingsM=250, footprints=['osm'], trimM=8.4, powerM=0)
    S['terrainBuild'].update(padM=5000, lakes=True, osmWater=True, minLakeHa=1, fineM=700, riverPools=[[*w['in'], POOL] for w in json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json')))['rivers']]); S['terrainBuild'].pop('mapLakes', None); S.pop('farLand', None); S['water'] = {'lakeReachM': 6000, 'mirror': .5}
    S['sound'] = {'note': 'sleigh bells far off, a choir in the market, snow underfoot, a towboat on the river', 'base': {'woods': .1, 'open': .25}}
    # ---- the light: the sun on the hills over the Ohio, the snow blue in the shade and rose where it is lit, every window on
    TOP, HOR = '#4d7cbc', '#f4cfa6'
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 8, 'az': 238}, 'windowM': 5000, 'shade': [.6, .45], 'tune': {'elev': 8, 'az': 238, 'top': TOP, 'horizon': HOR, 'sun': '#ffd0a4', 'hemiSky': '#d5dcea', 'hemiGround': '#b9b2b0', 'hemiI': 1.42, 'sunI': .85, 'exposure': 1.12}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.04, 'contrast': .08, 'warm': 0, 'lift': .012, 'sun': 1.0, 'sky': 1.0}}; S['grade'] = {**S.get('grade', {}), 'contact': 0}
    S['palette'] = {**S['palette'], 'grass': '#e6ecf4', 'meadow': '#edf2f8', 'rock': '#6e778c', 'cliff': '#646c82', 'cutRock': '#6c7488', 'scree': '#b9c0ca', 'sand': '#d3d8e0', 'water': '#2f4a68', 'shallowWater': '#5a728c', 'snow': '#f4f7fc', 'ice': '#d4e6f0', 'forest': '#a9a7ac', 'canopy': '#8f8a90', 'forestFloor': '#e2e7ef', 'shrub': '#c6cad2', 'hay': '#e8edf4',
                    'farmland': '#e6ecf3', 'village': '#dfe4ec', 'villageAmount': .4, 'farTint': '#b9a9bc', 'farTintAmount': .34, 'alpineScree': .1, 'turfNeutral': 1}
    PG.plant(S, [{'mix': {'vintereik': .84, 'snogran': .1, 'vinterbjork': .06}}], {'vintereik': .8, 'snogran': .2}, {'vintereik': .9, 'snogran': .1}, canopyM=14, forestDensity=.9, vergeDensity=.2, coverBoost=.6, offPaving=True, windows={'everyM': 420, 'lengthM': 180, 'reachM': 300, 'downhill': True, 'downhillM': 260, 'keep': .1, 'atLengthM': 220})
    S['vegetation']['zones']['flowers'] = {k: ['frostgress'] * 2 for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    S['suite']['treesNote'] = 'bare woods on the hillsides, snow on every limb'; S['suite']['clouds'] = .22; S['suite']['vergeCards'] = {'density': 0, 'outM': 11, 'tint': list(PG.tint), 'flowers': 0}
    S['snowLineM'] = 5000; S['palette']['canopy'] = '#9a8f8d'      # (the ground's own colour is the snow: the height shader's would whiten the woods and the rock too)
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
    S['avenue'] = {'asphalt': '#7f8186', 'walk': '#a7a49e', 'kerb': '#a9a7a2', 'stone': '#a8998c', 'snow': 1, 'snowbank': 1, 'lawn': '#eef2f7', 'smooth': True, 'chunkM': 420, 'stretches': [{'fromM': a, 'toM': b, 'left': l, 'right': r, 'walkL': wl, 'walkR': wr, 'beyond': by, **({'beyondL': 'none'} if d == 'view' else {})} for a, b, _, l, r, wl, wr, by, d in Z], 'crossings': [], 'junctions': []}
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': n, 'style': 'placed', 'halfM': 9} for n, (a, b) in B.items()]
    # ---- the city
    S['cityBlocks'] = {'dusk': .95, 'streetLight': .8, 'snow': 1, 'festive': 1, 'reliefM': 42, 'chunkM': 640, 'oneSigns': True, 'shadows': False, 'sky': {'top': TOP, 'horizon': HOR}, 'boards': 'en',
                       'zones': [{'fromM': a, 'toM': b, 'kind': f'pgh-{k}'} for a, b, k, *_ in Z if k != 'none'], 'otherwise': 'pgh-home', 'baked': {'file': 'models/pittsburgh/landmarks.json'}}
    S['cityBlocks']['open'] = [{'fromM': at('Grandview Avenue') - 30, 'toM': at('Wyoming Street') - 300, 'side': 'left', 'outM': 90}]; S['cityBlocks']['lightCellM'] = 5
    # ---- what stands in the streets (tools/pittsburgh_kit.py), by how each stretch is dressed
    z = lambda a, b, **o: {'fromM': a, 'toM': b, **o}; it = lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}; BOTH = (('left', 4), ('right', 5)); CAR = ['#8f1f28', '#23262c', '#c9ccce', '#2c3b60', '#5f6b52', '#e9ebea', '#6b4a34']
    lamps, every, fences, items, rows = [], [], [], [], []
    for a, b, kind, l, r, wl, wr, by, d in Z:
        if b - a < 24: continue
        if d in ('main', 'plaza'): lamps.append(z(a, b, kind='pghlamp', everyM=30))
        elif d in ('homes', 'slopes', 'view', 'plain', 'river', 'climb'): lamps.append(z(a, b, kind='pghlamp', everyM={'view': 34, 'homes': 52, 'slopes': 52, 'climb': 46}.get(d, 60), side='right' if d in ('climb',) else None)); lamps[-1] = {k: v for k, v in lamps[-1].items() if v is not None}
        for sd, W in BOTH:
            h, w = (l, wl) if sd == 'left' else (r, wr)
            if d == 'bridge' and a != B['clemente'][0]: fences.append(z(a - 14, b + 14, side=sd, asset='deckrail', stepM=4, back=.12))
            if d == 'main':
                every += [z(a + 9, b - 6, assets=['baretree1', 'baretree2', 'baretree1'], side=sd, lat=round(h + .95, 2), everyM=17, r=.9, turn=360, scales=[.72, .9]), z(a + 14, b - 6, assets=['gifts', 'spruce3', 'bauble1', 'spruce3', 'parkbench', 'nutcracker', 'spruce3', 'candycane', 'shokasen', 'snowheap', 'bauble2', 'parkbench'], side=sd, lat=round(h + 1.1, 2), everyM=26, r=1.0, scales=[.8, 1])]
            elif d in ('homes', 'slopes'):
                every += [z(a + 12, b - 8, asset=None, assets=['sedan', 'suv', 'hatch', 'sedan'], side=sd, lat=round(h - .1, 2), everyM=34, face='along', paints=CAR, r=2.4, rot=0 if sd == 'right' else 180),
                          z(a + 20, b - 8, assets=['snowman', 'reindeer', 'spruce3', 'candycane', 'spruce1', 'snowheap', 'reindeer', 'gifts', 'spruce3'], side=sd, lat=round(h + w + 1.0, 2), spread=1.2, everyM=24, r=1.0, scales=[.75, 1]), z(a + 16, b - 10, assets=['baretree1', 'baretree3', 'spruce2', 'baretree2'], side=sd, lat=round(h + w + 2.4, 2), spread=3, everyM=30, r=1.4, turn=360, scales=[.75, 1])]
            elif d in ('view', 'plain', 'river', 'climb'):
                every += [z(a + 10, b - 8, assets=['baretree1', 'spruce2', 'baretree3', 'baretree2', 'spruce1'], side=sd, lat=round(h + w + 2.2, 2), spread=5, everyM=26 if d != 'climb' else 20, r=1.3, turn=360, scales=[.8, 1.1], flatM=2.4)]
    # the market: chalets both sides of the way through the square, the arch at each end; then the plaza, the rink, the tree
    LINE = 60; tree = N(*road_.TREE); m0 = at('Market Square')
    for k, m in enumerate(range(m0 + 6, END - 92, 6)):
        for sd in ('left', 'right'): items.append(it(f'chalet{(k + (sd == "left")) % 3 + 1}', m, sd, lat=7.1, r=1.9))
    items += [it('xarch', m0 - 6, 'right', lat=0, face='along', r=.1), it('xarch', END - 78, 'right', lat=0, face='along', r=.1), it('rink', tree[0], 'left' if tree[1] < 0 else 'right', lat=round(abs(tree[1]), 1), r=12), it('greattree', tree[0], 'left' if tree[1] < 0 else 'right', lat=round(abs(tree[1]), 1), r=1, up=.75)]
    items += [it('firepit', m, sd, lat=5.2, r=.5) for m, sd in ((m0 + 27, 'left'), (m0 + 75, 'right'), (END - 100, 'left'))] + [it('nutcracker', m, sd, lat=5.0, r=.5, scale=1.15) for m in (m0 - 3, END - 74) for sd in ('left', 'right')] + [it(a, m, sd, lat=q, r=1) for a, m, sd, q in (('bauble1', 96, 'left', 6.4), ('bauble2', 90, 'right', 6.4), ('gifts', 84, 'left', 6.2), ('candycane', 108, 'right', 6.2))]
    # the city's other trees, and the crèche by the steel tower
    g = at('Grant Street', 0); items += [it('nativity', g + 150, 'right', lat=13.5, r=4), it('greattree', at('Forbes Avenue') - 40, 'left', lat=14, r=2, scale=.62), it('greattree', at('Penn Avenue') + 40, 'right', lat=13, r=2, scale=.7), it('greattree', at('Wyoming Street') - 60, 'right', lat=10, r=2, scale=.42), it('greattree', 20780, 'right', lat=19, r=3, scale=.62), it('greattree', B['clemente'][1] + 70, 'left', lat=12, r=2, scale=.5)]
    items += [it('towboat', m, sd, lat=q, y=POOL + .3, r=1, rot=r_) for m, sd, q, r_ in ((B['clemente'][0] + 130, 'left', 190, 90), (B['westend'][0] + 560, 'right', 260, 70), (B['birmingham'][0] + 420, 'left', 210, 95))]
    S['street'] = {'kit': 'models/pittsburgh/street.json', 'escort': 60, 'signals': False, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': lamps, 'every': every, 'fences': fences, 'items': items}
    rv = 'left'      # (Grandview is ridden east, the city below on the left and ahead)
    S['festive'] = {'k': 1, 'far': .5, 'clear': [[m0 - 40, m0]], 'trees': [{'lat': 40.44182, 'lon': -80.01268, 'h': 46, 'r': 24, 'scheme': 'multi'}],
                    'zones': [z(a, b, dress=d, **({'halfM': 9} if d == 'plaza' else {}), **({'side': rv} if d == 'view' else {})) for a, b, _, _, _, _, _, _, d in Z]}
    S['petals'] = {'snow': True, 'colors': ['#f6f9ff', '#e9eefa', '#ffffff'], 'count': 1500, 'zones': [z(a, b, k=k) for a, b, k in ((0, 1100, .5), (4600, 7300, .35), (8800, 12300, .7), (14800, 17300, .55), (19700, 22300, .7), (26300, END, .6))]}
    WK = {'plaza': 26, 'main': 9, 'homes': 2.2, 'slopes': 2, 'view': 6}
    S['streetPeople'] = {'seed': 212, 'look': LOOK, 'zones': [z(a, b, per100=WK[d] if kind not in ('tower', 'downtown', 'main') or d != 'main' else 13, walk=[1.2, max(1.7, min(wl, wr) - .5)]) for a, b, kind, l, r, wl, wr, by, d in Z if d in WK and b - a > 30]}
    S['buildingKit'] = kit([{'preset': 'pittsburgh-rowhouse'}]); S['lookouts'] = []; S['paving'] = []; S['company'] = 5
    S['raceDay'] = PG.race(FIN, END, [(0, 100, 1.1, 3, .95, 'Finish'), (END - 76, END, 1.1, 3, .95, 'Market Square')], ['PGH ♥', 'YINZ GOT THIS', 'MCARDLE', 'GRANDVIEW', 'ALMOST HOME'], 2112, start=None)
    S['raceDay'].update(fromM=0, kmToGo=[], look=LOOK, flammeRouge=False, barriers=[{'fromM': 0, 'toM': 100}, {'fromM': END - 70, 'toM': END}])
    i = PG.info; S['boards'] = [i(at('P J McArdle Roadway') - 60, 'McArdle Roadway', '1.5 km · 5.9 %'), i(at('Grandview Avenue') + 40, 'Grandview Avenue')]
    S['life'].update(eagles=0, ravens=0)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'brakeMps2': 3.0, 'side': 'right', 'lane': .2, 'bearingDeg': 200, 'pushM': 8, 'liftM': 5, 'pitchDeg': -4, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 11000, 'camera': 'chase'}
    return S


SCENES = {ID: pghchristmas}
if __name__ == '__main__': rivers() if '--rivers' in sys.argv else PG.main(SCENES)
