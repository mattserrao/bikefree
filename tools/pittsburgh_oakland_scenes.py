#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] Writes the scene of Pittsburgh's second route, the game's showcase: Oakland and Phipps, at blue hour, the week before Christmas.

Owner, 22 Dec: "a second, alternate route for Pittsburgh then really polish this map … still go over … the three sisters bridges, as well as through downtown and the Christmas market, but should
travel to Pitt and Carnegie Mellon as well as through Phipps Conservatory … the major showcase for the game". Answers: home over the South Side, blue hour, Phipps oversized, the Christmas lap left as it is.

  python3 tools/pittsburgh_oakland_route.py --fetch && python3 tools/pittsburgh_oakland_road.py      the road
  node tools/bake_pittsburgh_landmarks.mjs oakland                                                  landmarks and bridges, round this lap's decks
  python3 tools/pittsburgh_oakland_scenes.py                                                        this scene (needed once before the fetch)
  python3 tools/fetch_osm_corridor.py pghoakland && python3 tools/pittsburgh_oakland_scenes.py --rivers && python3 tools/fetch_open_landdata.py pghoakland
  python3 tools/build_places.py pghoakland && python3 tools/build_terrain_grid.py pghoakland
  npm run segments && npm run routes:build
What stands in the streets is the Christmas lap's (tools/pittsburgh_kit.py). Distances are metres along the GPX; the line is at 60."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
import pittsburgh_oakland_road as road_
import pittsburgh_scenes as christmas
from pittsburgh_scenes import PG, LOOK, LIGHTS, STREET, YARD, POOL

ID = 'pghoakland'; ST, DECKS = road_.streets(); christmas.ID = ID
def at(name, k=0): return ST[name][k]
B = dict(zip(('clemente', 'warhol', 'forbes', 'schenley', 'hotmetal', 'smithfield'), DECKS))
GLASS = (at('Phipps Conservatory') - 60, at('Schenley Drive', 1) - 10)      # Phipps: off Panther Hollow Road, through every room, out by the front doors


def stretches(END):
    """(from, to, buildings, carriageway half widths left right, pavements left right, beyond, how dressed), as the Christmas lap's."""
    g = at; F = 'Forbes Avenue'
    return [
        (0, 104, 'market', 4.4, 4.4, 6, 6, 'stone', 'plaza'), (104, 149, 'downtown', 4.6, 4.6, 3.4, 3.4, 'street', 'main'), (149, g('Commonwealth Place'), 'tower', 8, 6.4, 4, 4, 'street', 'main'), (g('Commonwealth Place'), g('Penn Avenue'), 'tower', 7, 6.4, 4, 4, 'street', 'main'),
        (g('Penn Avenue'), g('6th Street'), 'downtown', 5.6, 5.6, 4, 4, 'street', 'main'), (g('6th Street'), B['clemente'][0], 'downtown', 5.6, 5.6, 4, 4, 'street', 'main'), (*B['clemente'], 'none', 5.6, 5.6, 0, 0, 'none', 'bridge'),
        (B['clemente'][1], g('East General Robinson Street'), 'shore', 5.8, 5.8, 4, 4, 'street', 'main'), (g('East General Robinson Street'), B['warhol'][0], 'shore', 5.6, 5.6, 4, 4, 'street', 'main'), (*B['warhol'], 'none', 5.6, 5.6, 0, 0, 'none', 'bridge'),
        (B['warhol'][1], g('Liberty Avenue', 1), 'downtown', 5.6, 5.6, 4, 4, 'street', 'main'), (g('Liberty Avenue', 1), g('Grant Street'), 'tower', 7, 6.4, 4, 4, 'street', 'main'), (g('Grant Street'), g(F), 'tower', 8, 6.6, 4, 4, 'street', 'main'),
        (g(F), 6300, 'uptown', 6.2, 5, 2.8, 2.8, 'street', 'homes'), (6300, g('Bigelow Boulevard'), 'south', 6.6, 6.6, 3.6, 3.6, 'street', 'main'), (g('Bigelow Boulevard'), g('Fifth Avenue'), 'campus', 6.6, 6.6, 3.8, 3.8, 'street', 'main'), (g('Fifth Avenue'), g('South Bellefield Avenue'), 'campus', 6.6, 6.6, 3.8, 3.8, 'street', 'main'),
        (g('South Bellefield Avenue'), g(F, 1), 'campus', 5.6, 5.6, 3.8, 3.8, 'street', 'main'), (g(F, 1), B['forbes'][0], 'campus', 6.2, 6.2, 3.8, 3.8, 'street', 'main'), (*B['forbes'], 'none', 6.2, 6.2, 2.4, 2.4, 'none', 'bridge'), (B['forbes'][1], g('The Cut'), 'campus', 6.2, 6.2, 3.8, 3.8, 'street', 'main'),
        (g('The Cut'), g('Frew Street'), 'campus', 3.6, 3.6, 2.4, 2.4, 'none', 'view'), (g('Frew Street'), g('Tech Street'), 'campus', 4.6, 4.6, 2.4, 2.4, 'street', 'plain'), (g('Tech Street'), g('Schenley Drive'), 'campus', 4.6, 4.6, 2.2, 2.2, 'none', 'plain'), (g('Schenley Drive'), GLASS[0], 'none', 5, 5, 2.4, 2.4, 'none', 'plain'),
        (GLASS[1], B['schenley'][0], 'none', 5.6, 5.6, 3, 3, 'none', 'main'), (*B['schenley'], 'none', 5.6, 5.6, 2.4, 2.4, 'none', 'bridge'), (B['schenley'][1], g('Bates Street') - 160, 'campus', 5.6, 5.6, 3.6, 3.6, 'street', 'main'), (g('Bates Street') - 160, g('Bates Street') + 420, 'row', 5.6, 3.95, 2.4, 2.4, 'street', 'homes'),
        (g('Bates Street') + 420, B['hotmetal'][0], 'works', 5.8, 5.8, 1.8, 1.8, 'none', 'plain'), (*B['hotmetal'], 'none', 6, 6, 0, 0, 'none', 'bridge'), (B['hotmetal'][1], g('East Carson Street'), 'south', 5.8, 5.8, 3.4, 3.4, 'street', 'main'), (g('East Carson Street'), 17300, 'south', 6.6, 6.6, 3.6, 3.6, 'street', 'main'), (17300, B['smithfield'][0], 'works', 6.2, 6.2, 3, 3, 'street', 'main'),
        (*B['smithfield'], 'none', 6, 6, 0, 0, 'none', 'bridge'), (B['smithfield'][1], g(F, 2), 'downtown', 5.6, 5.6, 4, 4, 'street', 'main'), (g(F, 2), g('Market Square') - 5, 'downtown', 5, 5, 3.6, 3.6, 'street', 'main'), (g('Market Square') - 5, END + 1, 'market', 4.4, 4.4, 6, 6, 'stone', 'plaza')]


def district(a, kind):
    """Whose street it is: its lamp banners, its lights' colours."""
    if B['clemente'][1] <= a < B['warhol'][0]: return 'shore'
    if a < at('Forbes Avenue') or a >= B['smithfield'][0] or kind == 'market': return 'down'
    if a < B['hotmetal'][0]: return 'oak'
    return 'south'


def phipps():
    """The conservatory (js/world/toolbox/structures/glasshouse.js), five times life size, as the old Oakland map had it."""
    G = json.load(open(os.path.join(ROOT, 'routes/scenes/pittsburgh-oakland.json')))['glasshouses'][0]; return {**G, 'pathM': list(GLASS), 'floor': '#b9b0a2'}


def pghoakland():
    S, END, FIN, R = PG.scene(ID, 'Pittsburgh: Oakland', 'Pittsburgh, United States',
        'Blue hour, the week before Christmas, and every window in the city is lit. Over two of the yellow Three Sisters bridges and under the towers of Grant Street, out along Forbes to the Cathedral of Learning, through Carnegie Mellon’s campus and right through the glass rooms of Phipps Conservatory; then down to the river, across the Hot Metal Bridge, the length of East Carson Street, and home over Smithfield Street to the market in Market Square and the great tree on PPG Place.',
        22121, [], light='evening', air='clear', snow=(-330, 160), clouds=8)
    END = round(road_.lap()[1])      # (the kit counts 10 m a point; this road's points stand 9.9 m apart)
    S['title'] = 'Pittsburgh: Oakland'; FIN = 60; Z = stretches(END); N = lambda la, lo: near(ID, la, lo)
    S['biome'] = 'forest'; S['season'] = 'winter'; S['packs'] = ['norge', 'alps']; S['people'] = {'tempC': -2}
    S['osm'].update(corridorM=420, tileDeg=.011, buildingRelations=True); S['places'].update(buildingsM=250, footprints=['osm'], trimM=8.4, powerM=0)
    S['terrainBuild'].update(padM=5000, lakes=True, osmWater=True, minLakeHa=1, fineM=700, riverPools=[[*w['in'], POOL] for w in json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json')))['rivers']]); S['terrainBuild'].pop('mapLakes', None); S.pop('farLand', None); S['water'] = {'lakeReachM': 6000, 'mirror': .5}
    S['sound'] = {'note': 'sleigh bells far off, a choir in the market, snow underfoot, a towboat on the river', 'base': {'woods': .1, 'open': .25}}
    # ---- the light: the sun on the hills over the Ohio, the snow blue in the shade and rose where it is lit, every window on
    TOP, HOR = '#2d5190', '#f2b48c'
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 8, 'az': 238}, 'windowM': 5000, 'shade': [.6, .45], 'tune': {'elev': 1, 'az': 238, 'top': '#16305f', 'horizon': '#8684ae', 'sun': '#8f7fb4', 'hemiSky': '#93a8dc', 'hemiGround': '#626a92', 'hemiI': .74, 'sunI': .03, 'exposure': 1.06}}      # (phones' older look: the sun is down, as in the new one, so nothing throws a long shadow and the lamps have the street)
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
    sett = lambda a, b: {'fromM': a, 'toM': b, 'surface': 'cobble', 'tone': 1.0, 'warm': 0, 'edges': False, 'centre': 0}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'tint': [1.28, 1.14, .96], 'zones': [sett(0, 104), {'fromM': 104, 'toM': at('Market Square') - 5, 'surface': 'worn', 'tone': 1.08, 'warm': 0, 'edges': False, 'patches': .25}, {**sett(at('The Cut') + 4, at('Frew Street')), 'surface': 'brick'}, {**sett(*GLASS), 'surface': 'brick', 'tone': 1.15}, sett(at('Market Square') - 5, END)]}
    CORNERS = [(at(n, k), 0, 0) for n, k in ()]
    S['avenue'] = {'asphalt': '#8d8d88', 'walk': '#a7a49e', 'kerb': '#a9a7a2', 'stone': '#a8998c', 'snow': 1, 'snowbank': 1, 'rails': [{'fromM': a - 14, 'toM': b + 14} for n, (a, b) in B.items() if n not in ('clemente', 'warhol')], 'lawn': '#eef2f7', 'smooth': True, 'chunkM': 420, 'stretches': [{'fromM': a, 'toM': b, 'left': l, 'right': r, 'walkL': wl, 'walkR': wr, 'beyond': by, **({'beyondL': 'none'} if d == 'view' else {})} for a, b, _, l, r, wl, wr, by, d in Z], 'crossings': [], 'junctions': []}
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': n, 'style': 'placed', 'halfM': 9} for n, (a, b) in B.items()]
    # ---- the city
    S['cityBlocks'] = {'dusk': 1, 'streetLight': .85, 'nightGlow': .42, 'snow': 1, 'festive': 1, 'reliefM': 42, 'chunkM': 960, 'oneSigns': True, 'shadows': False, 'sky': {'top': TOP, 'horizon': HOR}, 'boards': 'en',
                       'zones': [{'fromM': a, 'toM': b, 'kind': f'pgh-{k}'} for a, b, k, *_ in Z if k != 'none'], 'otherwise': 'pgh-home', 'baked': {'file': 'models/pittsburgh/landmarks-oakland.bin.gz', 'skip': ['grandview-overlooks']}}
    S['cityBlocks']['lightCellM'] = 5; S['cityBlocks']['lightHighM'] = [212, 170]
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
    g = at('Grant Street', 0); items += [it('nativity', g + 150, 'right', lat=13.5, r=4), it('greattree', at('Penn Avenue') + 40, 'right', lat=13, r=2, scale=.7), it('greattree', at('Fifth Avenue') + 120, 'right', lat=24, r=3, scale=.7), it('greattree', B['clemente'][1] + 70, 'left', lat=12, r=2, scale=.5)]
    # hoops of light over the road where a district begins
    items += [it('lightarch', m, 'right', lat=0, face='along', r=.1) for m in (B['warhol'][1] + 40, B['warhol'][1] + 58, 6900, 6918, at('East Carson Street') + 60, at('East Carson Street') + 78, B['smithfield'][1] + 30, B['smithfield'][1] + 48)]
    # what goes by itself: towboats on the Mon and the Allegheny, both inclines on Mount Washington, across the water from Carson Street and the Smithfield Street Bridge
    PL = json.load(open(os.path.join(ROOT, 'tools/sources/pittsburgh-places.json'))); inc = {q['name'].split()[0]: q['path'] for q in PL['inclines']}
    river = lambda *p, **o: {'kind': 'line', 'path': [list(q) for q in p], 'asset': 'towboat', 'y': POOL + .3, 'speed': 2.6, 'restM': 60, **o}
    movers = [river((40.4452, -80.0110), (40.4462, -80.0040), (40.4483, -79.9950), (40.4540, -79.9850)), river((40.4400, -80.0140), (40.4360, -80.0040), (40.4335, -79.9900), (40.4335, -79.9740), (40.4300, -79.9650), offsetM=900), river((40.4260, -79.9560), (40.4300, -79.9650), (40.4335, -79.9700), (40.4345, -79.9860), (40.4375, -80.0050), offsetM=300),
              *[{'kind': 'shuttle', 'asset': a, 'path': inc[n][::k], 'upM': 1.6, 'speed': 2.7, 'waitS': 14, 'phase': ph, 'trackM': 2.1, 'turns': False} for n, a in (('Duquesne', 'incline1'), ('Monongahela', 'incline2')) for k, ph in ((1, 0), (-1, 0))]]
    S['street'] = {'kit': 'models/pittsburgh/street.json', 'escort': 60, 'signals': False, 'movers': movers, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': lamps, 'every': every, 'fences': fences, 'items': items}
    rv = 'left'      # (Grandview is ridden east, the city below on the left and ahead)
    S['festive'] = {'k': 1, 'far': .5, 'clear': [[m0 - 40, m0]], 'trees': [{'lat': 40.44182, 'lon': -80.01268, 'h': 46, 'r': 24, 'scheme': 'multi'}],
                    'zones': [z(a, b, dress=d, **({'halfM': 9} if d == 'plaza' else {}), **({'side': rv} if d == 'view' else {}), **LIGHTS[district(a, kd)]) for a, b, kd, _, _, _, _, _, d in Z]}
    S['petals'] = {'snow': True, 'colors': ['#f6f9ff', '#e9eefa', '#ffffff'], 'count': 1500, 'zones': [z(a, b, k=k) for a, b, k in ((0, 2300, .5), (3000, 5200, .3), (7000, 10300, .7), (11600, 13800, .6), (14700, 17000, .4), (18200, END, .6))]}
    WK = {'plaza': 26, 'main': 9, 'homes': 3.4, 'slopes': 3, 'view': 8}
    S['streetPeople'] = {'seed': 221, 'look': LOOK, 'zones': [z(a, b, per100=WK[d] if kind not in ('tower', 'downtown', 'south', 'hall') or d != 'main' else 13, walk=[1.2, max(1.7, min(wl, wr) - .5)]) for a, b, kind, l, r, wl, wr, by, d in Z if d in WK and b - a > 30]}
    S['glasshouses'] = [phipps()]
    S['buildingKit'] = kit([{'preset': 'pittsburgh-rowhouse'}]); S['lookouts'] = []; S['paving'] = []; S['company'] = 5
    S['raceDay'] = PG.race(FIN, END, [(0, 100, .8, 2, .95, 'Finish'), (END - 76, END, 1.1, 3, .95, 'Market Square')], ['PGH ♥', 'YINZ GOT THIS', 'HAIL TO PITT', 'TARTANS', 'ALMOST HOME'], 2212, start=None)
    S['raceDay'].update(winter=True, fromM=0, kmToGo=[], look=LOOK, flammeRouge=False, barriers=[{'fromM': 0, 'toM': 100}, {'fromM': END - 70, 'toM': END}])
    S['boards'] = []
    S['life'].update(eagles=0, ravens=0)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'brakeMps2': 3.0, 'side': 'right', 'lane': .2, 'bearingDeg': 200, 'pushM': 8, 'liftM': 5, 'pitchDeg': -4, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 1300, 'camera': 'chase'}
    # each part of the lap has a file of its own for what only it has (tools/pghoakland/<area>.py: apply(S, api))
    import importlib
    api = dict(at=at, B=B, GLASS=GLASS, END=END, Z=Z, z=z, it=it, N=N, ROOT=ROOT, road=road_, district=district)
    for area in ('downtown', 'oakland', 'phipps', 'southside', 'buildings', 'road', 'life', 'magic', 'city', 'street'): importlib.import_module(f'pghoakland.{area}').apply(S, api)
    return S


SCENES = {ID: pghoakland}
if __name__ == '__main__': christmas.rivers() if '--rivers' in sys.argv else PG.main(SCENES)
