#!/usr/bin/env python3
"""[new zealand, 16 Dec 2026] Writes the New Zealand row's four scenes: Aoraki / Mount Cook, Milford Road, Crown Range, Queenstown.

Owner, 16 Dec: "proceed with New Zealand the Norway expansions using the same format as above. Ask questions as needed." Answers: through
Homer Tunnel, the finish outside its far end; no Maori designs (silver fern, lupins, sheep, jade); crowds at each finish; riders keep right.
Routes and lights as on the "Nine more regions" page: Aoraki a clear, cold morning with lupins in flower; Milford rain easing, a waterfall down
every cliff; the Crown Range in late-autumn gold; Queenstown a golden evening.

It stands on tools/italy_scenes.py's, spain_scenes.py's and japan_scenes.py's helpers.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json; Milford's "ele_fix" is the tunnel's straight 1 in 10)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/aotearoa/aotearoa.py    the kits
  python3 tools/newzealand_scenes.py            these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow a,b --cellM 300
                                                (aoraki: 1250,1700 --raise=-43.5950,170.1418,4600,1650; milford 1450,1900; the others 1650,2100)
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (16 Dec 2026). The sun is in the north here.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import spain_scenes as E
from italy_scenes import FINISH_VIEW, kit, put
from france_scenes import pinned, road_spots
from japan_scenes import line, near
from citylib import dem

FERN, NZ, JADE, GOLD = ['fern'], ['nz'], ['h', '#3f8a72', '#f2efe6', '#3f8a72'], ['h', '#d9a832', '#f2efe6', '#7a3a2c']
WORDS = ['GO!', 'GO GO GO!', 'CHOICE!', 'SWEET AS!', 'GOOD ON YA!', 'DIG IN', 'NEARLY THERE', 'GO MATE!', 'HARD OUT!', 'GO TESS', 'GO HAMISH', 'SEND IT', 'LEGS!']
CARS = ('nz_waka', 'nz_wakab', 'nz_ute', 'nz_camper')
TREES = {'tawhai0': 'tawhai', 'tawhairiki0': 'tawhairiki', 'maplegold0': 'maplegold', 'maplered0': 'maplered', 'wiro0': 'wiro', 'tikouka0': 'tikouka', 'tikouka1': 'tikouka', 'tikouka2': 'tikouka', 'rimu0': 'rimu', 'rimu1': 'rimu', 'poplar0': 'goldpoplar', 'poplar1': 'goldpoplar', 'ponga0': 'treefern', 'ponga1': 'treefern'}
CROWNS = {'tawhai': [4.4, 5.5], 'tawhairiki': [3.2, 2.8], 'maplegold': [4.8, 3.4], 'maplered': [4.2, 2.8], 'wiro': [5.4, 2.2], 'tikouka': [1.8, 3], 'rimu': [3.5, 8], 'poplar': [1.8, 1.5], 'ponga': [2.8, 4]}
ROLES = {'snag': ['tawhairiki0', 'tawhairiki0'], 'regrowth': ['tawhairiki0', 'tikouka0'], 'fireweed': 'rupi', 'log': ['karaka0', 'karaka0'], 'stump': 'karaka0', 'moss': 'kiokio', 'branch': 'piupiu', 'stone': 'toka0', 'creekShrub': 'harakeke', 'dryShrub': 'matagouri',
         'moistShrub': ['tarata', 'koromiko'], 'krummholz': ['koromiko', 'matagouri'], 'chute': ['koromiko', 'tarata'], 'talus': ['toka0', 'toka1'], 'openPlant': ['matagouri', 'wi'], 'dryPlant': 'wi', 'giants': 'tawhai|rimu|poplar', 'broadCrowns': 'tawhai|maplegold|wiro'}
SWAP = {'alpineflowers': 'tikumu', 'sage': 'matagouri', 'shrub0': 'koromiko', 'shrub1': 'matagouri', 'rock0': 'toka0', 'rock1': 'toka1', 'fern': 'piupiu', 'grass': 'karaehe', 'beargrass': 'wi', 'paintbrush': 'rupimix', 'glacierlily': 'tikumu', 'huckleberry': 'matagouri', 'lupine': 'rupi'}
every = range


def base(rid, title, region, desc, seed, kits):
    S = I.base(rid, title, region, desc, seed); S['kits'] = kits; S['packs'] = ['aotearoa', 'alps']
    S['verge']['markers'] = {'units': 'km', 'climbs': []}; S['verge']['rails'] = False
    S['snowLineM'], S['treelineM'] = 9000, 4000; S['switchbacks'] = False; S.pop('hairpinWalls', None)
    S['places'].update(trimM=5.4, footprints=['osm']); S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['life'] = {'kit': 'wildlife', 'name': region, 'ravens': 3, 'eagles': 2, 'moments': []}
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; return S


def bush(bands, town, woods, conifer, cover, grasses, **o):
    """Planting: bands by height, the towns' trees, cover along the verge, grasses as cumulative shares."""
    return {'layout': 'forest-edge', 'canopyM': 14, 'edge': {'mownM': 5, 'shrubM': 8}, 'treeScale': [.8, 1.15], 'cover': list(cover), 'coverScale': [.65, 1.15], 'vergeDensity': .85, 'forestDensity': .8, 'rich': True, 'coverBoost': 1.6, 'sliceScatter': True, 'tierKeep': [1, .66, .5], 'offRoad': True,
            'windows': {'everyM': 620, 'lengthM': 230, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .1, 'atLengthM': 240}, **o,
            'zones': {'pack': 'aotearoa', 'dryBelowM': 0, 'bands': bands, 'town': town, 'crowns': CROWNS, 'broadleaf': woods, 'conifer': conifer, 'alpine': {'tawhairiki': 1}, 'roles': ROLES, 'swap': SWAP, 'grasses': {k: grasses for k in ('east', 'alpine', 'subalpine', 'valley')}, 'under': ['wi', 'karaehe', 'matagouri', 'patiti']}}


def suite(clouds, note, density, tint, flowers=.04): return {'kit': 'common', 'note': 'the common suite with the South Island’s grown trees', 'trees': TREES, 'treesNote': note, 'clouds': clouds, 'vergeCards': {'density': density, 'outM': 11, 'tint': list(tint), 'flowers': flowers}}


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o)
    R['labels'] = {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#1d1f21', '#f2efe6', '#3f8a72', '#ff7a1a', '#6a4fb0']; return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'nz', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'nz', 'title': title, 'lines': list(lines)}
def alt(m, title, a, side='left'): return {'atM': m, 'kind': 'col', 'style': 'nz', 'title': title, 'alt': a, 'side': side}
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def row(a, b, l, sd='both', sp=('poplar0', 'poplar1'), e=8, **o): return {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({} if sd == 'both' else {'sides': sd}), **o}
def fences(R, spans, lat=7.4, gap=.03): return [put('nz_taiapa', round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=3) for a, b, sd in spans for m in [a + 7.2 * k for k in range(int((b - a) / 7.2))] if R.random() > gap]
def lupins(R, spans, lat=(8.2, 11.5), step=15, rot=90): return [put('nz_lupins', round(m + R.uniform(-3, 3), 1), sd, round(R.uniform(*lat), 1), facing='along', rot=rot + R.uniform(-7, 7), unlessBuilt=4) for a, b, sd in spans for m in every(a, b, step)]


def falls(rid, spans, rnd, reach=(130, 950), gap=170, slope=.9, n=40, wide=(9, 20)):
    """Waterfalls down the steep gullies the road looks at: the survey's ground is scanned either side of it for the hollows in its cliffs."""
    D = dem.Sampler(14, nodata_fallback=True, kept=True); P = line(rid); k = math.cos(math.radians(P[0][0])) * 111320; C = []
    g = lambda x, y, la, lo: D(la + y / 110950, lo + x / k)
    for a, b in spans:
        for m in every(a, b, 60):
            i = min(len(P) - 2, max(1, m // 10)); (la, lo, e), (c, d, _) = P[i - 1], P[i + 1]; dx, dy = (d - lo) * k, (c - la) * 110950; L = math.hypot(dx, dy) or 1
            for s in (1, -1):
                ux, uy = dy / L * s, -dx / L * s
                for q in every(reach[0], reach[1], 40):
                    x, y = ux * q, uy * q; h = g(x, y, la, lo); gx, gy = (g(x + 20, y, la, lo) - g(x - 20, y, la, lo)) / 40, (g(x, y + 20, la, lo) - g(x, y - 20, la, lo)) / 40; st = math.hypot(gx, gy)
                    if st < slope or h < e + 40: continue
                    nx, ny = gx / st, gy / st; hollow = (g(x - ny * 30, y + nx * 30, la, lo) + g(x + ny * 30, y - nx * 30, la, lo)) / 2 - h            # (the ground either side of the line stands higher: a gully)
                    if hollow > 2.5: C.append((hollow * st / (1 + q / 900), la + y / 110950, lo + x / k, h - e))
    C.sort(reverse=True); out = []
    for v, la, lo, up in C:
        if any(math.hypot((la - o['lat']) * 110950, (lo - o['lon']) * k) < gap for o in out): continue
        out.append({'name': f'Falls {len(out) + 1}', 'lat': round(la, 6), 'lon': round(lo, 6), 'upM': round(rnd.uniform(140, 320)), 'downM': round(min(420, up * 1.1)), 'widthM': round(rnd.uniform(*wide), 1), 'wetM': round(rnd.uniform(14, 26)), 'bold': round(rnd.uniform(.6, 1), 2), 'liftM': 2.5})
        if len(out) >= n: break
    return out


# ====================================================================================== Aoraki / Mount Cook
def beside(rid, spots, side='right'):
    """[(m, lateral m)] beside the road as [[lat, lon], ...]: a river's braid drawn along the valley."""
    P = line(rid); k = math.cos(math.radians(P[0][0])) * 111320; s = 1 if side == 'right' else -1; out = []
    for m, q in spots: i = min(len(P) - 12, max(10, m // 10)); (la, lo, _), (a, b, _), (c, d, _) = P[i], P[i - 10], P[i + 10]; dx, dy = (d - b) * k, (c - a) * 110950; L = math.hypot(dx, dy) or 1; out.append([round(la - dx / L * s * q / 110950, 6), round(lo + dy / L * s * q / k, 6)])
    return out


def offroad(rid, places, need=8):
    """Only the placed models that stand `need` m clear of every stretch of the road: on stacked hairpins a thing beside one leg can stand in the next."""
    P = line(rid); k = math.cos(math.radians(P[0][0])) * 111320; XY = [(lo * k, -la * 110950) for la, lo, *_ in P]; out = []
    for q in places:
        i = min(len(XY) - 2, max(1, int(q['atM'] // 10))); f = q['atM'] / 10 - i; (a, b), (x0, y0), (x1, y1) = XY[i - 1], XY[i], XY[min(len(XY) - 1, i + 1)]; dx, dy = x1 - a, y1 - b; L = math.hypot(dx, dy) or 1; sg = q['lateralM'] * (1 if q['side'] == 'right' else -1)
        x, y = x0 + (x1 - x0) * f - dy / L * sg, y0 + (y1 - y0) * f + dx / L * sg
        if min(math.hypot(x - u, y - v) for u, v in XY) >= min(need, q['lateralM'] - .6): out.append(q)
    return out


# [route polish, 18 Dec 2026] the side streams the road bridges, as mapped (OSM), downstream: name -> (bridge from, to, width, path)
BECKS = {
    'Twin Stream': (4968, 5012, 7, [[-43.91683, 170.10888], [-43.91671, 170.11066], [-43.91698, 170.11146], [-43.91693, 170.11389], [-43.91733, 170.11549], [-43.91737, 170.11714], [-43.91768, 170.11887], [-43.91831, 170.12058], [-43.91835, 170.12117], [-43.91806, 170.12346]]),
    'Bush Stream': (12290, 12335, 8, [[-43.86302, 170.0981], [-43.86296, 170.10014], [-43.8628, 170.10156], [-43.86246, 170.10327], [-43.86215, 170.10478], [-43.86177, 170.10564], [-43.86171, 170.10673], [-43.86134, 170.10831], [-43.8617, 170.109], [-43.86154, 170.11085]]),
    'Freds Stream': (16578, 16624, 9, [[-43.82687, 170.10371], [-43.82729, 170.1048], [-43.82741, 170.10693], [-43.82727, 170.10943], [-43.82736, 170.11065], [-43.82692, 170.11236], [-43.82677, 170.11379]]),
    'Birch Hill Stream': (19360, 19408, 8, [[-43.80085, 170.10956], [-43.8012, 170.11171], [-43.80196, 170.11329], [-43.80199, 170.1155], [-43.8021, 170.11879]]),
    'Sawyer Stream': (23278, 23322, 7, [[-43.76669, 170.11797], [-43.76697, 170.11976], [-43.76755, 170.1207], [-43.7686, 170.1224], [-43.76923, 170.12377], [-43.76983, 170.12472], [-43.77107, 170.12597], [-43.77209, 170.12622]]),
    'Black Birch Stream': (24908, 24952, 8, [[-43.7467, 170.10953], [-43.74739, 170.11138], [-43.74798, 170.11239], [-43.74913, 170.11398], [-43.74987, 170.11457], [-43.75062, 170.11505], [-43.75166, 170.1156], [-43.75223, 170.1155], [-43.75311, 170.11529], [-43.75409, 170.11611], [-43.75505, 170.1169], [-43.75541, 170.11781], [-43.75596, 170.11891], [-43.75671, 170.12035], [-43.75756, 170.12085]]),
}


def aoraki():
    END = (len(line('aoraki')) - 1) * 10; FIN = END - 60; R = random.Random(101); N = lambda la, lo: near('aoraki', la, lo)[0]; GLE, BIR, UNW = 5790, 19930, 24560
    S = base('aoraki', 'Aoraki / Mount Cook', 'Canterbury, New Zealand',
             'Straight at the highest mountain in the country. Along the milk-blue head of Lake Pukaki, past the sheep at Glentanner and up the long braided valley of the Tasman, lupins in flower on both sides and the white wall of Aoraki growing for an hour until the road runs out at its foot. A clear, cold morning.', 10101, ['models/aotearoa/aoraki.json'])
    S['osm'].update(corridorM=1500); DRY = lambda m, pad=26: not any(a - pad < m < b + pad for a, b, *_ in BECKS.values())   # (off the bridges)
    S['places'].update(buildingsM=400, powerM=0); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'wind in the tussock, skylarks, sheep; an avalanche muttering a long way off; a crowd at the village', 'base': {'woods': .05, 'open': .5}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 34, 'az': 62}, 'windowM': 6000, 'tune': {'exposure': 1.1, 'top': '#2f74c4', 'horizon': '#d9e8f0', 'sun': '#fff3de', 'hemiSky': '#eaf2fa', 'hemiGround': '#b0a68c', 'hemiI': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .08, 'warm': .08, 'lift': .015, 'sun': 1.1, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#c6a95a', 'meadow': '#cdb264', 'rock': '#8f918e', 'cliff': '#8a8c88', 'cutRock': '#9a988e', 'scree': '#878a82', 'sand': '#b5b3a8', 'water': '#4fb0c4', 'shallowWater': '#8fd2d8', 'snow': '#f4f8fb', 'ice': '#cfe4ee', 'forest': '#6f7444', 'canopy': '#62683c', 'shrub': '#8a8450', 'hay': '#cdb878', 'farmland': '#b5aa62', 'village': '#a8a08c', 'villageAmount': .5, 'farTint': '#a3bacf', 'farTintAmount': .32, 'alpineScree': .12, 'turfNeutral': .75}
    S['snowLineM'], S['treelineM'] = 1700, 1150
    S['vegetation'] = bush([{'mix': {'rimu': 1}}], {'tawhairiki': .85, 'rimu': .15}, {'tawhairiki': 1}, {'rimu': 1}, ('wi', 'karaehe', 'wi', 'rupi', 'wi', 'rupimix', 'wi', 'karaehe'), [['wi', .62], ['karaehe', 1]], forestDensity=.02, vergeDensity=1.0, coverBoost=2.2, coverScale=[.6, .95], treeScale=[.3, .75])
    # [route polish, 18 Dec] the Mackenzie's own plants: tussock, grey-brown matagouri as its own model, nz_scrub (they were bright green balls), a few young wilding pines (it was
    # round-headed beeches, like a savanna), the old pine plantations where the map has them, mountain beech only round the village
    Z = S['vegetation']['zones']; Z['roles'] = {**ROLES, 'creekShrub': 'wi', 'dryShrub': 'wi', 'moistShrub': ['wi', 'wi'], 'krummholz': ['wi', 'wi'], 'chute': ['wi', 'wi'], 'regrowth': ['rimu0', 'rimu1'], 'openPlant': ['wi', 'wi'], 'dryPlant': 'wi', 'giants': 'none', 'broadCrowns': 'tawhairiki'}; Z['under'] = ['wi', 'karaehe', 'patiti']; Z['swap'] = {**SWAP, 'sage': 'wi', 'shrub0': 'wi', 'shrub1': 'wi', 'huckleberry': 'wi', 'alpineflowers': 'karaehe', 'glacierlily': 'wi'}; Z['flowers'] = {k: ['rupi', 'rupimix'] for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    pines = lambda a, b, sd, l0, l1, e=7, **o: row(a, b, l0, sd, ('rimu0', 'rimu0', 'rimu1'), e, latToM=l1, scale=.62, **o)
    S['treeRows'] = [pines(500, 1030, 'left', 13, 90), pines(500, 800, 'right', 105, 190, 9), pines(5430, 6040, 'left', 50, 130, 5), pines(5430, 6040, 'left', 60, 200, 7), pines(16130, 16480, 'right', 19, 110, 4), pines(16130, 16480, 'right', 40, 170, 6),
                     *[pines(a, b, sd, l0, l1, e, gap=.3) for a, b, sd, l0, l1, e in ((3650, 4350, 'left', 60, 260, 22), (7900, 8700, 'left', 60, 260, 24), (10900, 11750, 'left', 55, 260, 20), (11200, 11600, 'right', 60, 190, 26), (14800, 15500, 'left', 60, 240, 22), (25400, 26500, 'right', 70, 260, 26))],   # (wilding pines seeding up the hillsides)
                     row(5700, 5775, 26, 'right', ('rimu1',), 7, scale=.7), row(24470, 24640, 62, 'left', ('tawhairiki0',), 9, latToM=110, scale=.8), row(27480, 27740, 24, 'left', ('tawhairiki0',), 9, latToM=110, scale=.8), row(27560, END, 26, 'right', ('tawhairiki0',), 10, latToM=150, scale=.8)]
    S['suite'] = suite(.2, 'open tussock: matagouri on the fans, a little mountain beech by the village', .34, ['#d0b264', '#dcc07a', '#bca05a', '#c6ac66'], .08); S['suite']['trees'] = {**TREES, 'rimu0': 'ponderosa', 'rimu1': 'spruce'}; S['suite']['treesNote'] = 'open tussock with wilding pines (ponderosa and spruce stand in for the kit’s rimu here), mountain beech by the village'
    S['vista'] = {'rock': {'ribs': .9, 'ledges': .5, 'scree': .25, 'cuts': .5}, 'snow': {'gullies': .95, 'ledges': .6, 'blanket': .75}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .4, 'boost': 1}, 'haze': {'strength': .07, 'rangeM': 40000, 'falloffM': 1200, 'blue': .7}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 600}, 'clouds': {'count': 0, 'minM': 17000, 'maxM': 26000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 14000, 'fogFarM': 160000, 'airDensity': .000015, 'airFalloff': .0018, 'haze': .08}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear, cold morning', 'clouds': 'Cloud on the Divide', 'rain': 'A nor’wester'}}
    S['farLand'] = {'file': 'routes/scenes/aoraki-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 130000}; S['water'] = {'lakeReachM': 6000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.22, 'warm': .03, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, END - 700, pavedM=6.8, centre=.95, patches=.15), w(END - 700, END, surface='fresh', tone=1.16, pavedM=6.2, centre=.5)]}
    S['groundMesh'].update(easeM=[10, 34]); S['verge']['markers']['climbs'] = []   # (no French bornes: they read "Sommet à 9 km")
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14} for a, b in ((600, 1225), (1300, 4940), (10500, 12270), (12360, 14080), (14165, 15715), (15830, 16200))], culverts={'fromM': 400, 'toM': END, 'minDepthM': 2.5, 'maxCount': 24}, chevrons={'fromM': 300, 'chevronDeg': 55})
    S['buildingKit'] = kit([{'preset': 'alpine-nz'}], reachM=4500); S['frontRow'] = {'skip': [[24300, 24800], [27500, END]]}   # (five-storey fronts stood here: the village is low and dark)
    S['bridges'] = [{'fromM': a + 8, 'toM': b - 8, 'name': f'{n} Bridge', 'style': 'haunch'} for n, (a, b, *_) in BECKS.items()]; S['bridgeColors'] = {'structure': '#a9a79c', 'rail': '#c9c8be'}
    MILK = '#7fb4bd'; S['streams'] = [{'name': n, 'path': p, 'widthM': w_, 'minRoadM': 12, 'belowRoadM': 3, 'color': '#86aeb0'} for n, (a, b, w_, p) in BECKS.items()]
    S['streams'] += [{'name': 'Tasman River', 'path': beside('aoraki', q), 'widthM': w_, 'color': MILK} for w_, q in (   # (two braids, down the whole valley)
        (16, [(20600, 420), (20400, 250), (20200, 185), (20000, 215), (19700, 300), (19500, 270), (19200, 240), (18900, 290), (18600, 250), (18300, 300), (18000, 320), (17700, 380), (17300, 520), (16900, 470), (16500, 560), (16000, 620), (15500, 560), (15000, 480), (14700, 420), (14500, 330), (14300, 260), (14100, 205), (13900, 260), (13700, 330), (13400, 430), (12900, 600), (12300, 680), (11700, 640), (11100, 520), (10700, 400), (10500, 320), (10300, 240), (10100, 190), (9900, 215), (9700, 230), (9400, 340), (9000, 520), (8600, 640)]),
        (10, [(20400, 300), (20100, 260), (19800, 250), (19500, 330), (19200, 310), (18900, 230), (18600, 330), (18300, 360), (18000, 400), (17500, 520), (17000, 560), (16400, 480), (15700, 690), (15000, 560), (14600, 480), (14400, 380), (14200, 330), (14000, 270), (13800, 340), (13500, 480)]))]
    LAY = ((1262, 'right'), (14122, 'right'), (15772, 'right'), (25900, 'left')); S['placeLodM'] = [110, 360]
    S['paving'] = [{'fromM': FIN - 60, 'toM': END, 'reachM': 18, 'color': '#a9a598', 'pattern': 'plain'}, {'fromM': 0, 'toM': 60, 'reachM': 16, 'color': '#a9a598', 'pattern': 'plain'}, *[{'fromM': m - 19, 'toM': m + 19, 'reachM': 12, 'color': '#a59c84', 'mesh': False} for m in (1262, 14122, 15772, 25900)]]   # (the lay-bys' gravel)
    S['raceDay'] = race(FIN, END, [(0, 140, .35, 2, .75, 'Lake Pukaki'), (GLE - 60, GLE + 80, .3, 2, .8, 'Glentanner'), (FIN - 900, FIN - 420, .45, 2, .88, 'Mount Cook Village'), (FIN - 420, FIN - 130, .9, 2, .93, 'Mount Cook Village'), (FIN - 130, END, 1.3, 3, .97, 'Finish')], ['AORAKI', 'COOK ♥', 'CLOUD PIERCER', 'PUKAKI'], 101, [FERN, NZ, FERN, NZ, JADE, ['h', '#6a4fb0', '#f2efe6', '#d0609c']], kom=[(FIN - 20, 'Mount Cook Village')])
    S['boards'] = [info(50, 'Long White Cloud Classic', f'Mount Cook Village {END / 1000:.1f} km'), info(260, 'Lake Pukaki'), town(GLE - 160, 'Glentanner'), *[info(BECKS[n][0] - 34, n, side='left') for n in BECKS], info(23560, 'Mount Cook Airport'), info(12700, 'Aoraki / Mount Cook', 'National Park · 14 km'), info(15700, 'Aoraki / Mount Cook', '3,724 m', side='left'), info(BIR - 200, 'Birch Hill Flat'), info(26000, 'Hooker Valley', side='left'), town(END - 820, 'Mount Cook Village')]
    P = S['place']; side = I.uphill('aoraki', .5); up = lambda m: side(m) or 'left'
    # [route polish, 18 Dec] what stands there, where the map has it: the Mount Cook Station barn, Glentanner's park centre, helipads and grass strip, the airport's hangars,
    # the alpine club's lodge, the lay-by's monument; in the village the motel's gabled rows and the lodge at the turn (both 2-3 storeys), the hotel and the visitor centre across the fan
    P += [put('nz_woolshed', 470, 'right', 62, clearM=26, unlessBuilt=0), put('nz_centre', GLE + 24, 'right', 46, clearM=34, unlessBuilt=0),
          put('nz_airfield', 5906, 'right', 60, rot=-20, clearM=55, unlessBuilt=0),
          *[put('nz_layby', m, sd, 7.8, lean=True, roadYM=-.04, unlessBuilt=0) for m, sd in LAY],
          put('nz_unwin', 24556, 'left', 42, clearM=30, unlessBuilt=0), put('nz_cairn', 15797, 'right', 12, unlessBuilt=0),
          *[put(a_, m, 'left', l, clearM=27, unlessBuilt=0) for a_, m, l in (('nz_motel', 27772, 42), ('nz_motel', 27804, 42), ('nz_motel', 27778, 76), ('nz_motelb', 27808, 76))], put('nz_mtlodge', FIN + 6, 'left', 41, clearM=34, unlessBuilt=0), *[pinned('nz_motelb', la, lo, 10, clearM=c_) for la, lo, c_ in ((-43.737516, 170.100738, 20), (-43.73697, 170.10009, 20), (-43.73692, 170.10045, 13))], pinned('nz_lodge', -43.733105, 170.093624, 120, clearM=60, boxM=[100, 24])]
    P += lupins(R, [(120, 620, 'left'), (200, 560, 'right'), (3400, 3800, 'right'), (4400, 4760, 'left'), (GLE + 120, GLE + 480, 'left'), (8800, 9300, 'right'), (11800, 12240, 'left'), (12450, 12800, 'right'), (14200, 14700, 'left'), (14300, 14600, 'right'), (16000, 16480, 'left'), (11050, 11500, 'right'), (15100, 15640, 'right'), (19500, 19880, 'right'), (20520, 20900, 'left'), (23350, 23900, 'left'), (23400, 23700, 'right'), (25000, 25500, 'right'), (25620, 26180, 'right'), (25600, 25860, 'left'), (26800, 27300, 'left'), (FIN - 560, FIN - 260, 'right')])
    grow = lambda asset, spans, lat, step: [put(asset, round(m + R.uniform(-step * .4, step * .4), 1), sd, round(R.uniform(*lat), 1), facing='along', rot=90 + R.uniform(-25, 25), unlessBuilt=5) for a, b, sd in spans for m in every(a, b, step)]
    P += grow('nz_tussock', [(660, 3380, 'left'), (1320, 3300, 'right'), (3850, 4900, 'right'), (6600, 7560, 'right'), (6600, 8780, 'left'), (8450, 9600, 'right'), (9700, 11700, 'right'), (10450, 10960, 'left'), (12850, 14060, 'left'), (12850, 14060, 'right'), (14760, 15960, 'left'), (14640, 15700, 'right'), (16500, 19440, 'left'), (16520, 19480, 'right'), (20920, 23330, 'left'), (19900, 23360, 'right'), (23950, 24960, 'right'), (25520, 27400, 'left'), (25520, 27400, 'right')], (8.4, 13), 36)
    P += grow('nz_scrub', [(1400, 5300, 'left'), (6700, 9600, 'left'), (8500, 12200, 'right'), (10500, 16000, 'left'), (12400, 13900, 'right'), (16700, 24300, 'left'), (16700, 23200, 'right'), (23800, 27300, 'right'), (25000, 27300, 'left')], (15, 30), 95)
    P += fences(R, [(2300, 2900, 'left'), (GLE - 700, GLE - 120, 'left'), (GLE + 520, GLE + 1400, 'left'), (7600, 8400, 'right'), (9700, 10400, 'left'), (10980, 11700, 'left'), (15300, 15700, 'left')])
    P += [put('nz_hipi', m, sd, l, clearM=7, unlessBuilt=6) for m, sd, l in ((2500, 'left', 20), (2760, 'left', 26), (5200, 'left', 18), (6500, 'left', 20), (6900, 'left', 26), (7900, 'right', 20), (8250, 'right', 24), (10000, 'left', 19), (11080, 'left', 17), (11230, 'left', 13), (11280, 'left', 24), (15370, 'left', 15), (15420, 'left', 25))]
    P += [put('nz_hut', m, sd, l, clearM=8, unlessBuilt=8) for m, sd, l in ((13400, up(13400), 26), (21600, up(21600), 24))] + [put('nz_tarn', m, sd, 20, clearM=8, unlessBuilt=7) for m, sd in ((17300, 'right'), (18500, 'left'), (21100, 'right'), (22600, 'left'), (25790, 'right'), (26500, 'left'))]
    P += [put('nz_kawhe', m, sd, 11, clearM=6, unlessBuilt=3) for m, sd in ((90, 'left'), (GLE + 72, 'right'), (FIN - 150, 'right'))] + [put('nz_haki', m, sd, 8, unlessBuilt=2) for m, sd in ((24, 'right'), (GLE + 30, 'right'), (FIN - 30, 'right'), (FIN - 100, 'left'))]
    P += [put('nz_kea', m, sd, 7.4, unlessBuilt=2) for m, sd in ((FIN - 240, 'right'), (24700, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (30, 42, 110, 3000, 19950, UNW, 26200, 26212, FIN - 520, FIN - 505, FIN - 490)], kinds=('nz_waka', 'nz_waka', 'nz_camper'))
    P += [put(k_, m, sd, l, facing='along', rot=0 if sd == 'right' else 180, roadYM=-.04, clearM=2, unlessBuilt=0) for k_, m, sd, l in (('nz_camper', 1252, 'right', 8), ('nz_waka', 1268, 'right', 8), ('nz_waka', 14114, 'right', 8), ('nz_camper', 14128, 'right', 8), ('nz_camper', 15761, 'right', 8), ('nz_waka', 15774, 'right', 8), ('nz_waka', 25894, 'left', 8))]
    P += [put(k_, m, sd, l, facing='along', rot=0 if sd == 'right' else 180, clearM=2, unlessBuilt=0) for k_, m, sd, l in (
          ('nz_camper', 5752, 'right', 22), ('nz_waka', 5764, 'right', 22), ('nz_camper', 5776, 'right', 22), ('nz_waka', 5850, 'right', 24))]
    S['place'] = P = [q for q in P if 'atM' not in q or q['asset'] in ('nz_camper', 'nz_waka') or DRY(q['atM'])]
    S['visitors'] = {'spots': [{'atM': m, 'side': sd, 'lateralM': l, 'radiusM': r_, 'count': n} for m, sd, l, r_, n in ((1262, 1, 10, 6, 4), (GLE + 20, 1, 30, 9, 6), (5888, 1, 48, 5, 3), (14122, 1, 10, 7, 4), (15782, 1, 11, 6, 5), (25900, -1, 9, 4, 3))]}
    flock = lambda a, b, lat, n: {'kind': 'flock', 'path': [{'atM': m, 'side': -1, 'lateralM': lat + 6 * (i % 2)} for i, m in enumerate(every(a, b, 60))], 'animal': 'sheep', 'n': n, 'dog': 'collie', 'speed': .5, 'oval': [11, 6], 'drawM': 600, 'label': 'merinos on the move'}
    S['life'].update(eagles=5, ravens=2, movers=[flock(2340, 2880, 24, 26), flock(6900, 7500, 24, 30)])
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 4, 'side': 'right', 'pushM': 8, 'liftM': 12, 'pitchDeg': 10, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 15700, 'camera': 'chase'}
    from aoraki import dress; return dress(S, dict(R=R, put=put, pinned=pinned, row=row, info=info, town=town, race=race, FLAGS=[FERN, NZ, FERN, NZ, JADE]))      # [aoraki treatment, 26 Dec 2026] (tools/aoraki/: the ride as it is now)


# ====================================================================================== Milford Road
def milford():
    END = (len(line('milford')) - 1) * 10; FIN = END - 60; R = random.Random(102); T0, T1, TUT, CHA = 16735, 17960, 3540, 9560
    S = base('milford', 'Milford Road', 'Fiordland, New Zealand',
             'Out of the wettest place in the country. From the boats at Milford Sound under Mitre Peak the road runs up through dripping rainforest, then the walls close in, a thousand metres straight up, with water coming down every one of them. Seven per cent, then ten, to a hole in the mountain: Homer Tunnel, twelve hundred metres of bare wet rock, and out of its far end into the light. The rain is just easing.', 10202, ['models/aotearoa/milford.json'])
    S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=350, powerM=0)
    S['terrainBuild'].update(padM=8000, spotHeights=road_spots('milford', ((0, 600), (16300, 16720), (17980, END - 10))), spotReachM=26)
    S['biome'] = 'forest'; S['sound'] = {'note': 'water everywhere: drips, a river in the trees, falls on every side; a boat’s horn; keas at the tunnel', 'base': {'woods': .6, 'open': .3}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 46, 'az': 332}, 'windowM': 5000, 'tune': {'exposure': 1.12, 'top': '#7f9cb2', 'horizon': '#d7e0e2', 'sun': '#fff1da', 'hemiSky': '#e2ebee', 'hemiGround': '#7f8a78', 'hemiI': 1.55, 'sunI': .95}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .09, 'warm': .02, 'lift': .02, 'sun': 1.06, 'sky': .98}}
    S['palette'] = {**S['palette'], 'grass': '#5f7540', 'meadow': '#6a7d46', 'rock': '#6a7069', 'cliff': '#626860', 'cutRock': '#6f746c', 'scree': '#7f847c', 'sand': '#8a8c80', 'water': '#2a5a60', 'shallowWater': '#4f8584', 'snow': '#f1f5f6', 'forest': '#37552f', 'canopy': '#2f4c2a', 'shrub': '#4f6838', 'hay': '#7a8450', 'farmland': '#66784a', 'village': '#7f8a78', 'villageAmount': .4, 'farTint': '#93a9b2', 'farTintAmount': .42, 'alpineScree': .5, 'turfNeutral': .6}
    S['snowLineM'], S['treelineM'] = 1500, 960
    S['vegetation'] = bush([{'maxM': 140, 'mix': {'tawhai': .42, 'rimu': .24, 'ponga': .3, 'tikouka': .04}, 'wet': {'ponga': .6, 'rimu': .4}}, {'maxM': 480, 'mix': {'tawhai': .72, 'rimu': .1, 'ponga': .18}}, {'mix': {'tawhairiki': .8, 'tawhai': .2}}], {'tawhai': .5, 'ponga': .3, 'tikouka': .2}, {'tawhai': .75, 'ponga': .25}, {'rimu': 1}, ('piupiu', 'kiokio', 'piupiu', 'patiti', 'piupiu', 'harakeke' if 0 else 'kiokio'), [['piupiu', .45], ['kiokio', .7], ['patiti', 1]], forestDensity=1.0, vergeDensity=1.0, coverBoost=2.3)
    S['vegetation']['zones']['roles'] = {**ROLES, 'openPlant': ['toetoe', 'koromiko'], 'dryShrub': 'koromiko', 'dryPlant': 'patiti', 'stone': 'karaka0', 'talus': ['karaka0', 'karaka1'], 'creekShrub': 'toetoe'}; S['vegetation']['zones']['under'] = ['piupiu', 'kiokio', 'patiti', 'tarata']
    S['vegetation']['zones']['swap'] = {**SWAP, 'rock0': 'karaka0', 'rock1': 'karaka1', 'sage': 'koromiko', 'shrub1': 'tarata', 'beargrass': 'toetoe', 'grass': 'patiti', 'paintbrush': 'kiokio', 'lupine': 'kiokio', 'huckleberry': 'koromiko'}
    S['vegetation']['windows'].update(everyM=430, lengthM=250, reachM=420, keep=.06, at=[900, TUT, 6750, 8820, 11000, 12400, 13500, 14700, 15800]); S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': v} for a, b, v in ((0, 700, 20), (3350, 3800, 22), (12900, 13500, 14), (14500, 16700, 16))]
    S['suite'] = suite(.5, 'silver beech, rimu and tree ferns in the rainforest; mountain beech above, then bare wet rock', .34, ['#5f7a40', '#6c864a', '#526c38', '#788c50'], .01)
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .35, 'scree': .25, 'cuts': .7}, 'snow': {'gullies': .9, 'ledges': .5, 'blanket': .5}, 'meadow': {'mottle': .9}, 'forest': {'crowns': 1.0, 'boost': 1.6}, 'haze': {'strength': .42, 'rangeM': 9000, 'falloffM': 1400, 'blue': .4}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 300}, 'clouds': {'count': 26, 'minM': 3000, 'maxM': 12000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 2600, 'fogFarM': 36000, 'airDensity': .0002, 'airFalloff': .0012, 'lakeMist': True}
    S['weather'] = {'presets': ['clear', 'rain', 'clouds'], 'labels': {'clear': 'Rain easing', 'rain': 'Seven metres a year', 'clouds': 'Cloud in the valley'}, 'bankBaseM': 420, 'bankTop': 130, 'bank': .55, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 160, 'fogInM': 1400, 'fogMinM': 1400, 'bankSky': True, 'bankBurnM': 3000}
    S['farLand'] = {'file': 'routes/scenes/milford-far.json', 'nearM': 7200, 'holeM': 4600, 'visibilityM': 70000}; S['water'] = {'lakeReachM': 4000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.04, 'warm': -.02, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 12000, pavedM=6.6, centre=.95, patches=.2), w(12000, T0, pavedM=6.4, centre=.85, patches=.35), w(T0, T1, pavedM=6.2, centre=0, edges=False), w(T1, END, pavedM=6.4, centre=.7, patches=.3)]}
    S['groundMesh'].update(easeM=[8, 28], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#7c8078'}
    S['verge']['markers']['climbs'] = [{'name': 'Homer Tunnel', 'fromM': 6900, 'toM': T1}]; S['verge']['debris'] = [{'fromM': 12300, 'toM': T0 - 20, 'density': .5}]
    S['mountainRoad'].update(tunnels=[{'name': 'Homer Tunnel', 'fromM': T0, 'toM': T1, 'valleySide': 1}], waterfalls=falls('milford', ((2400, 5000), (9500, T0 - 60)), R, n=52), guardwalls=[{'fromM': 3000, 'toM': T0 - 30, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}],
        culverts={'fromM': 700, 'toM': T0 - 60, 'minDepthM': 2, 'maxCount': 60}, chevrons={'fromM': 600, 'chevronDeg': 55}, snowbanks=[{'lat': -44.7630, 'lon': 167.9712, 'radiusM': 300, 'count': 26}])
    S['buildingKit'] = kit([{'preset': 'alpine-nz'}], reachM=4000)
    S['paving'] = [{'fromM': 0, 'toM': 160, 'reachM': 20, 'color': '#8f9088', 'pattern': 'plain'}, {'fromM': FIN - 80, 'toM': END, 'reachM': 16, 'color': '#8f9088', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 170, .5, 2, .8, 'Milford Sound'), (T0 - 330, T0 - 40, .6, 2, .9, 'Homer Tunnel'), (FIN - 240, FIN - 110, 1.0, 2, .94, 'Finish'), (FIN - 110, END, 1.4, 3, .97, 'Finish')], ['MILFORD', 'HOMER!', 'LIGHT AHEAD', 'WET LEGS', 'KEA ♥'], 102, [FERN, NZ, FERN, NZ, JADE], kom=[(T1 + 14, 'Homer Tunnel')])
    S['raceDay']['noCrowd'] = [[T0 - 30, T1 + 30]]
    S['boards'] = [info(60, 'Homer Hill Climb', f'Finish {END / 1000:.1f} km'), info(TUT - 120, 'Tutoko River'), info(6600, 'Homer Tunnel', '10 km · 8 %'), info(CHA - 120, 'The Chasm'), info(12200, 'Avalanche area', 'No stopping 4 km'), info(T0 - 420, 'Homer Tunnel', '1.2 km · 1 in 10'), alt(T1 + 40, 'Homer Tunnel', 929)]
    P = S['place']; side = I.uphill('milford', .8); up = lambda m: side(m) or 'right'; dn = lambda m: 'left' if up(m) == 'right' else 'right'
    la0, lo0, _ = line('milford')[0]
    P += [pinned('nz_terminal', -44.67092, 167.92480, 300, clearM=22), pinned('nz_cruise', -44.66990, 167.92170, 320, yAbs=-.2), pinned('nz_wharf', -44.67060, 167.92400, 315, yAbs=.6), pinned('nz_cruise', -44.66640, 167.91480, 300, yAbs=-.2)]
    P += [put('nz_kayaks', m, sd, 9, clearM=3, unlessBuilt=3) for m, sd in ((70, 'left'), (84, 'left'))] + [put('nz_boatshed', 150, 'left', 17, clearM=6, unlessBuilt=5)] + [put('nz_gate', m, 'right', 1.0, facing='along', rot=180, overRoad=True) for m in (11950,)]
    P += [pinned('nz_homer', *line('milford')[T0 // 10 - 1][:2], 0, clearM=1)][:0]
    P += [put('nz_mosslog', m, sd, l, clearM=3, unlessBuilt=3, rot=r) for m, sd, l, r in [(1150 + 460 * k, ('left', 'right')[k % 2], 8.5 + (k * 1.7) % 4, (k * 47) % 180) for k in range(22)]]
    P += [put(('nz_crag', 'nz_cragb')[k % 2], m, up(m), 17 + (k * 3) % 8, clearM=7, unlessBuilt=4, y=-2) for k, m in enumerate((10200, 11250, 12150, 12700, 13350, 13800, 14350, 15100, 15650, 16180, 16480))]
    P += [put('nz_kea', m, sd, 6.8, unlessBuilt=2) for m, sd in ((T0 - 90, up(T0 - 90)), (T0 - 160, dn(T0 - 160)), (FIN - 70, 'right'), (12300, dn(12300)))] + [put('nz_hut', m, sd, 20, clearM=8, unlessBuilt=8) for m, sd in ((5200, up(5200)),)]
    P += [put('nz_kawhe', m, sd, 11, clearM=6, unlessBuilt=3) for m, sd in ((110, 'right'), (FIN - 50, 'left'))] + [put('nz_haki', m, sd, 8, unlessBuilt=2) for m, sd in ((30, 'right'), (T0 - 60, dn(T0 - 60)), (FIN - 24, 'right'))] + [put('nz_picnic', m, sd, 8.6, unlessBuilt=2) for m, sd in ((TUT + 60, 'left'), (CHA - 40, 'right'), (CHA - 26, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (190, 202, 214, 420, TUT + 90, TUT + 102, 6100, CHA - 80, CHA - 68, CHA - 56, 12250, T0 - 380, T0 - 366, FIN - 150)])
    S['life'].update(eagles=2, ravens=2)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 95, 'side': 'right', 'pushM': 8, 'liftM': 12, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 5}
    S['qcAccept'] = [{'check': c, 'fromM': T0, 'toM': T1, 'why': 'inside Homer Tunnel: the mountain beside the bore, hidden behind the lining (looked at from the saddle; clipping check clean)'} for c in ('verge-wall', 'mesh-coarse')]
    S['preview'] = {'positionM': 13600, 'camera': 'chase'}
    from milford import dress      # [milford treatment, 23 Dec 2026] the rainforest, mist and light, rivers, boulders, the bare rock of Homer Tunnel: tools/milford/
    return dress(S, {'put': put, 'up': up, 'dn': dn, 'R': random.Random(1953), 'END': END, 'FIN': FIN, 'T0': T0, 'T1': T1, 'pinned': pinned, 'info': info, 'parked': parked, 'falls': falls, 'line': line})


# ====================================================================================== Crown Range
def crownrange():
    END = (len(line('crownrange')) - 1) * 10; FIN = END - 60; R = random.Random(103); JUN, ZIG, TER, STEEP = 4880, 5300, 8030, 13400
    S = base('crownrange', 'Crown Range', 'Otago, New Zealand',
             'The highest main road in the country. Out of Arrowtown through gold poplars and down to the river, then straight up the Zig Zag, six hairpins stacked over the Wakatipu basin. Across the high sheep country of the Crown Terrace, and up into red tussock for a last three kilometres that never ease. April, low sun.', 10303, ['models/aotearoa/crown.json'])
    S['osm'].update(corridorM=1300); S['places'].update(buildingsM=350, trimM=5.2); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'poplar leaves, magpies, sheep on the terrace; wind in the tussock; a crowd at the saddle', 'base': {'woods': .2, 'open': .4}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 24, 'az': 318}, 'windowM': 6000, 'tune': {'exposure': 1.08, 'top': '#3f7fc6', 'horizon': '#ecdcc0', 'sun': '#ffdca4', 'hemiSky': '#eef0f2', 'hemiGround': '#b39a70', 'hemiI': 1.25, 'sunI': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .08, 'warm': .22, 'lift': .015, 'sun': 1.14, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#b89a58', 'meadow': '#c2a260', 'rock': '#8f877a', 'cliff': '#8a8072', 'cutRock': '#9a8c76', 'scree': '#a89c88', 'sand': '#b5aa94', 'water': '#3f7f94', 'shallowWater': '#7fb0b4', 'snow': '#f4f6f8', 'forest': '#8a7a40', 'canopy': '#7c6e3a', 'shrub': '#8f8148', 'hay': '#cbb070', 'farmland': '#a6a458', 'village': '#a59a80', 'villageAmount': .55, 'farTint': '#a9b4c6', 'farTintAmount': .34, 'alpineScree': .35, 'turfNeutral': 1}
    S['snowLineM'], S['treelineM'] = 1480, 870
    S['vegetation'] = bush([{'maxM': 520, 'mix': {'maplegold': .3, 'wiro': .2, 'poplar': .24, 'maplered': .14, 'tikouka': .12}, 'wet': {'wiro': .85, 'tikouka': .15}}, {'mix': {'poplar': .3, 'tawhairiki': .45, 'maplegold': .25}}], {'maplegold': .36, 'maplered': .24, 'poplar': .22, 'wiro': .1, 'tikouka': .08}, {'maplegold': .4, 'wiro': .3, 'poplar': .3}, {'tawhairiki': 1}, ('karaehe', 'wi', 'karaehe', 'wikura', 'wi'), [['wi', .5], ['karaehe', .78], ['wikura', 1]], forestDensity=.5, vergeDensity=.95, coverBoost=2.0)
    # [route polish, 18 Dec] April in Otago: no lupins in flower, no bright green shrubs; above the terrace snow tussock and nothing else (the road climbs out of the trees at km 12)
    Z = S['vegetation']['zones']; Z['roles'] = {**ROLES, 'fireweed': 'wi', 'creekShrub': 'wi', 'dryShrub': 'wi', 'moistShrub': ['wi', 'wi'], 'krummholz': ['wi', 'wi'], 'chute': ['wi', 'wi'], 'openPlant': ['wi', 'wi']}
    Z['swap'] = {**SWAP, 'shrub0': 'wi', 'shrub1': 'wi', 'sage': 'wi', 'huckleberry': 'wi', 'paintbrush': 'wi', 'lupine': 'wi', 'alpineflowers': 'karaehe', 'glacierlily': 'wi'}; Z['under'] = ['wi', 'karaehe', 'wikura', 'patiti']
    Z['flowers'] = {'valley': ['wi', 'karaehe'], 'subalpine': ['wi'], 'alpine': ['wi'], 'east': ['wi'], 'creek': ['karaehe']}; Z['high'] = {'aboveM': 738, 'overM': 40, 'cover': ['wi', 'wi', 'wi', 'wikura', 'wi', 'karaehe']}
    S['vegetation']['windows'].update(at=[ZIG + 700, ZIG + 1500, ZIG + 2300, TER, 10500, 12500])
    S['viewLanes'] = [{'fromM': ZIG, 'toM': TER + 300, 'widthM': 16}, {'fromM': 7940, 'toM': 8075, 'widthM': 36}, {'fromM': 11980, 'toM': END, 'widthM': 130}]
    S['suite'] = suite(.24, 'gold poplars, willows and maples round Arrowtown; matagouri on the terrace, red tussock above', .32, ['#bca05c', '#c9ae6a', '#a88f50', '#b39a58'], .02)
    S['vista'] = {'rock': {'ribs': .7, 'ledges': .5, 'scree': .4, 'cuts': .5}, 'snow': {'gullies': .8, 'ledges': .4, 'blanket': .55}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .7, 'boost': 1.3}, 'haze': {'strength': .09, 'rangeM': 36000, 'falloffM': 1300, 'blue': .6}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 14, 'minM': 6000, 'maxM': 17000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 14000, 'fogFarM': 160000, 'airDensity': .000022, 'airFalloff': .0016, 'haze': .1}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late-autumn gold', 'clouds': 'Cloud over the basin', 'rain': 'A southerly'}}
    S['farLand'] = {'file': 'routes/scenes/crownrange-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 110000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.22, 'warm': .08, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 900, surface='fresh', tone=1.16, pavedM=6.4, centre=.6), w(900, ZIG, pavedM=6.6, centre=.9, patches=.15), w(ZIG, TER, pavedM=6.2, centre=.75, patches=.3), w(TER, END, pavedM=6.4, centre=.9, patches=.2)]}
    S['groundMesh'].update(easeM=[7, 28], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#978b78'}
    S['verge']['markers']['climbs'] = [{'name': 'Crown Range', 'fromM': ZIG, 'toM': FIN}]
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': d, 'openAtBuildingsM': 14} for a, b, d in ((ZIG, 7990, 3), (8042, TER + 200, 3), (STEEP - 800, 13200, 5), (13256, 14494, 5), (14560, FIN, 5))], culverts={'fromM': 900, 'toM': END, 'minDepthM': 2.5, 'maxCount': 22}, chevrons={'fromM': 900, 'chevronDeg': 55})
    S['poles'] = {'side': 'left', 'spacingM': 48, 'lateralM': 6.6, 'toM': ZIG - 300}
    S['buildingKit'] = kit([{'preset': 'otago'}], reachM=4500)
    S['andenes'] = {'fromM': 0, 'toM': 900, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 460]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 150, 'reachM': 16, 'color': '#b3a68e', 'pattern': 'slab'}, {'fromM': FIN - 90, 'toM': END, 'reachM': 20, 'color': '#b0a48e', 'pattern': 'plain'}]
    S['treeRows'] = [row(40, 620, 8.2, sp=('maplegold0', 'maplered0'), e=13), row(1000, 1480, 9.5, e=7), row(1760, 1960, 9.5, 'left', e=7), row(2520, 2740, 9.5, 'right', e=7), row(3500, 3620, 9.5, 'left', e=7), row(3800, 4200, 9.5, 'left', e=7), row(8800, 9100, 10, 'right', e=8), row(9150, 9300, 10, 'right', e=8), row(10050, 10400, 10, 'left', e=8),
                     row(4560, 4700, 13, 'left', ('wiro0',), 9, latToM=70), row(4768, 4860, 13, 'both', ('wiro0',), 10, latToM=80), row(7880, 7990, 12, 'left', ('rimu0',), 5, latToM=60, scale=.8)]
    # the Arrow River under the road at Arrow Junction, as mapped
    S['bridges'] = [{'fromM': 4710, 'toM': 4752, 'name': 'Arrow River Bridge', 'style': 'haunch'}]; S['bridgeColors'] = {'structure': '#a9a294', 'rail': '#c9c8be'}
    S['streams'] = [{'name': 'Arrow River', 'widthM': 13, 'minRoadM': 12, 'belowRoadM': 4, 'color': '#4c6a66', 'path': [[-44.9731, 168.85313], [-44.97365, 168.85287], [-44.97427, 168.85278], [-44.97538, 168.85221], [-44.9755, 168.85218], [-44.97594, 168.85234], [-44.97639, 168.85201], [-44.97692, 168.85175], [-44.9775, 168.85152], [-44.97793, 168.85135], [-44.97821, 168.85116], [-44.97847, 168.85083], [-44.97875, 168.85072], [-44.97906, 168.85075], [-44.97928, 168.8511], [-44.97954, 168.85154], [-44.98007, 168.85214], [-44.98044, 168.85233], [-44.98121, 168.85256], [-44.98176, 168.85254]]}]
    # the three lookouts where the map has them (the Zig Zag's, Eastburn's, the big one at 918 m)
    S['lookouts'] = [{'atM': 8016, 'side': 'ocean', 'widthM': 10, 'lengthM': 46}, {'atM': 13228, 'side': 'ocean', 'widthM': 10, 'lengthM': 40}, {'atM': 14527, 'side': 'ocean', 'widthM': 15, 'lengthM': 62, 'style': 'asphalt'}]; S['placeLodM'] = [65, 190]
    S['raceDay'] = race(FIN, END, [(0, 200, .7, 2, .82, 'Arrowtown'), (ZIG + 900, ZIG + 1080, .35, 2, .85, 'The Zig Zag'), (TER - 150, 7988, .5, 2, .88, 'The Zig Zag lookout'), (8044, 8110, .4, 2, .88, 'The Zig Zag lookout'), (14566, FIN - 800, .3, 2, .88, 'The last wall'), (FIN - 800, FIN - 300, .6, 2, .92, 'Crown Range'), (FIN - 300, FIN - 110, 1.0, 3, .95, 'Crown Range'), (FIN - 110, END, 1.4, 3, .97, 'Finish')], ['CROWN', 'ZIG ZAG', 'ARROWTOWN ♥', 'TUSSOCK'], 103, [FERN, NZ, FERN, NZ, GOLD, JADE], kom=[(TER, 'The Zig Zag')])
    S['boards'] = [info(50, 'Crown Range Climb', f'Summit {END / 1000:.1f} km'), town(230, 'Arrowtown'), info(JUN - 120, 'Arrow Junction'), info(ZIG - 60, 'Crown Range Road', '10.8 km · 6.2 %'), alt(TER - 40, 'The Zig Zag', 606), info(9300, 'Crown Terrace'), info(STEEP - 60, 'Summit', '2.7 km · 11 %'), alt(FIN - 130, 'Crown Range Summit', 1076)]
    TORS = ((6496, 'right', 15, 90, 1), (6512, 'right', 24, 70, 1.2), (9240, 'right', 22, 90, 1), (11460, 'left', 15, 90, .9), (12330, 'left', 14, 90, 1), (13330, 'left', 13, 85, 1), (13890, 'left', 15, 90, 1.2), (14250, 'left', 14, 90, 1), (14700, 'left', 14, 90, 1), (14980, 'left', 15, 90, 1.1), (15600, 'left', 15, 90, 1.1))
    CUTS = [(m, 'right') for m in (5560, 5840, 5862, 6010, 6600, 7612, 7790)] + [(m, 'left') for m in (6345, 7115, 12450, 12615, 12637, 12860, 13150, 13540, 13770, 14060, 14160, 14440, 15180, 15370, 15392)]
    P = S['place']; side = I.uphill('crownrange', .6); up = lambda m: side(m) or 'left'; dn = lambda m: 'left' if up(m) == 'right' else 'right'
    grow = lambda asset, spans, lat, step, **o: [put(asset, round(m + R.uniform(-step * .4, step * .4), 1), sd, round(R.uniform(*lat), 1), facing='along', rot=90 + R.uniform(-22, 22), unlessBuilt=5, **o) for a, b, sd in spans for m in every(a, b, step)]
    string = lambda asset, spans, lat, step, **o: [put(asset, m, sd, lat, lean=True, unlessBuilt=2, **o) for a, b, sd in spans for m in every(a, b, step)]   # (their fronts to the road)
    # Arrowtown: Buckingham Street's shops wall to wall, the old hotel among them; front gardens behind hedges and pickets (side streets left open)
    P += [put(a, m, sd, 13.2 if a != 'nz_pub' else 13.4, roadYM=.02, clearM=13, unlessBuilt=0) for a, m, sd in (('nz_shop', 15, 'right'), ('nz_shopb', 25, 'right'), ('nz_shopc', 34.6, 'right'), ('nz_pub', 47, 'right'), ('nz_shop', 59.8, 'right'), ('nz_shopc', 69, 'right'), ('nz_shopb', 78.6, 'right'),
         ('nz_shopc', 14, 'left'), ('nz_shop', 23.2, 'left'), ('nz_shopb', 33, 'left'), ('nz_shopc', 42.6, 'left'), ('nz_shop', 51.8, 'left'), ('nz_pub', 64.4, 'left'), ('nz_shopb', 77.4, 'left'))]
    P += [put(a, m, sd, 13, clearM=10, unlessBuilt=0) for a, m, sd in (('nz_cottage', 112, 'left'), ('nz_cottageb', 133, 'left'), ('nz_cottage', 160, 'right'), ('nz_cottageb', 260, 'right'), ('nz_cottage', 350, 'left'), ('nz_cottageb', 430, 'left'))] + [put('nz_church', 200, 'right', 21, clearM=16, unlessBuilt=0), put('nz_cottageb', 9110, 'left', 15, clearM=8, unlessBuilt=6)]
    SIDE = {'left': (320, 380, 790, 1190), 'right': (130, 265, 470, 720, 1030)}
    P += [q for sd in ('left', 'right') for q in string('nz_hedge', [(236, 1420, sd)], 10.4, 17) if not any(abs(q['atM'] - x) < 15 for x in SIDE[sd]) and abs(q['atM'] - 350) > 14 and abs(q['atM'] - 430) > 14 and not 470 < q['atM'] < 620 and R.random() < .82]
    # McDonnell Road runs between two golf courses: the greens where the map has them, schist walls at the gates; then the vines
    P += [put('nz_golfgreen', m, sd, l, facing='along', rot=r, lean=True, clearM=24, unlessBuilt=0) for m, sd, l, r in ((1660, 'left', 20, 90), (2060, 'left', 26, 90), (2215, 'right', 24, 90), (2330, 'left', 19, 90), (2430, 'right', 25, -90), (2835, 'right', 19, 90), (2850, 'left', 27, -90))]
    P += string('nz_schistwall', [(1530, 1590, 'left'), (1500, 1590, 'right'), (1980, 2160, 'right'), (2480, 2650, 'left'), (4790, 4880, 'right'), (5050, 5250, 'left'), (8200, 8300, 'left'), (9560, 9680, 'left')], 8.2, 12)
    P += [q for l in (14, 22.5, 31) for q in string('nz_vineyard', [(3640, 3890, 'right'), (4210, 4330, 'left'), (4300, 4450, 'right')], l, 27)]
    # the Zig Zag: briar in hip and schist on the banks, matagouri between
    P += offroad('crownrange', grow('nz_briar', [(3230, 3460, 'right'), (4900, 5280, 'right'), (5360, 6230, 'right'), (5900, 6230, 'left'), (6270, 6490, 'left'), (6540, 6900, 'right'), (6600, 6880, 'left'), (6960, 7230, 'left'), (7000, 7230, 'right'), (7270, 7390, 'right'), (7420, 7540, 'left'), (7570, 7940, 'right'), (8300, 8400, 'right'), (9320, 9560, 'left')], (8.2, 14), 18) + grow('nz_briar', [(6476, 6530, 'right')], (12, 30), 5) + grow('nz_tuft', [(6470, 6534, 'right')], (9, 32), 4))
    P += [put('nz_rockstack', m, sd, l, facing='along', rot=r, lean=True, scale=k, clearM=6, unlessBuilt=0) for m, sd, l, r, k in TORS]
    P += [put('nz_cutstack', m, sd, 11, roadYM=0, lean=True, clearM=6, unlessBuilt=0) for m, sd in CUTS]
    P += [put('nz_cutstack', m, 'right', l, roadYM=0, scale=k, clearM=6, unlessBuilt=0) for m, l, k in ((6110, 11, 1), (6136, 9, .85), (6153, 7.8, .75))]
    # the Crown Terrace: macrocarpa shelterbelts, the woolsheds, hay
    P += string('nz_beltstack', [(9380, 9520, 'left'), (10460, 10600, 'right')], 34, 36, clearM=5) + [put('nz_beltstack', m, sd, l, lean=False, rot=90, clearM=5, unlessBuilt=3) for m, sd in ((9740, 'right'), (10180, 'right'), (9900, 'left'), (10760, 'left')) for l in (36, 71.5)]
    P += [put('nz_woolshedb', 8650, 'left', 27, y=-.4, clearM=22, unlessBuilt=0), put('nz_woolshed', 10900, 'right', 32, clearM=19, unlessBuilt=14), put('nz_woolshedb', 10010, 'right', 27, clearM=20, unlessBuilt=0)]
    P += fences(R, [(3050, 3340, 'left'), (TER + 260, 9080, 'left'), (TER + 700, 8780, 'right'), (9320, 10000, 'right'), (10420, 11300, 'left'), (11500, 12100, 'right')])
    P += [put('nz_hipi', m, sd, l, facing='along', lean=True, y=-.15, clearM=7, unlessBuilt=6) for m, sd, l in ((8760, 'left', 13), (9450, 'right', 18), (9800, 'right', 24), (9850, 'right', 14), (10330, 'right', 20))] + [put('nz_hay', m, sd, 17, clearM=6, unlessBuilt=5) for m, sd in ((8560, 'right'), (8574, 'right'), (9650, 'left'), (9664, 'left'), (10250, 'right'))]
    # above the last farm: big snow tussock at the verge
    P += offroad('crownrange', grow('nz_tuft', [(11700, 12200, 'left'), (12150, 12340, 'right'), (12200, 14470, 'left'), (12350, 13200, 'right'), (13260, 14480, 'right'), (14480, 15900, 'left'), (14570, 15880, 'right')], (7.4, 16), 8, scale=1.1), 7)
    # the lookouts and the saddle
    P += [put('nz_saddle', 16012, 'right', 13.5, roadYM=0, clearM=14, unlessBuilt=0), put('nz_kawhe', 8030, 'right', 10, roadYM=.1, clearM=6, unlessBuilt=0), put('nz_kawhe', FIN - 88, 'right', 11, clearM=6, unlessBuilt=0)] + [put('nz_haki', m, sd, l, unlessBuilt=0) for m, sd, l in ((8, 'right', 7.6), (8038, 'right', 8.5), (16030, 'right', 9), (FIN - 120, 'left', 8))]
    P += [put('nz_lamp', m, sd, 5.9, unlessBuilt=1) for m, sd in ((30, 'left'), (56, 'right'), (92, 'left'), (122, 'right'))] + [put('nz_pouaka', m, sd, 6.6, unlessBuilt=2) for m, sd in ((2480, 'right'), (8610, 'left'), (10860, 'right'), (9972, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (300, 560, 1300, 3000, JUN - 60, 9200, 11350, FIN - 200, FIN - 186, FIN - 172, FIN - 158)])
    P += [put(k_, round(14496 + 3.8 + 2.6 * i, 1), 'right', 15.2, roadYM=.1, rot=r, unlessBuilt=0) for i, k_, r in ((2, 'nz_waka', 0), (3, 'nz_wakab', 180), (5, 'nz_ute', 0), (6, 'nz_waka', 0), (9, 'nz_wakab', 0), (14, 'nz_waka', 180), (15, 'nz_ute', 0), (18, 'nz_wakab', 0))] + [put('nz_camper', 14550, 'right', 8, facing='along', roadYM=.1, unlessBuilt=0), put('nz_camper', 8000, 'right', 6.4, facing='along', roadYM=.1, unlessBuilt=0), put('nz_waka', 8018, 'right', 6.2, facing='along', roadYM=.1, unlessBuilt=0), put('nz_ute', 13216, 'right', 7, facing='along', roadYM=.1, unlessBuilt=0)]
    flock = lambda a, b, sd, lat, n: {'kind': 'flock', 'path': [{'atM': m, 'side': sd, 'lateralM': lat + 6 * (i % 2)} for i, m in enumerate(every(a, b, 60))], 'animal': 'sheep', 'n': n, 'dog': 'collie', 'speed': .5, 'oval': [11, 6], 'drawM': 600, 'label': 'merinos on the move'}
    S['life']['movers'] = [flock(9450, 9940, 1, 22, 30), flock(11560, 12060, 1, 20, 30)]
    S['life'].update(eagles=5, ravens=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 232, 'side': 'left', 'pushM': 10, 'liftM': 14, 'pitchDeg': -3, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 14800, 'camera': 'chase'}
    from crownrange import dress; return dress(S, dict(R=R, put=put, pinned=pinned, row=row, info=info, town=town, alt=alt, race=race, END=END, FIN=FIN, FLAGS=[FERN, NZ, FERN, NZ, GOLD, JADE]))      # [crownrange treatment, 26 Dec 2026] (tools/crownrange/: the ride as it is now)


# ====================================================================================== Queenstown
def remarkables():
    """[route polish, 18 Dec 2026] The Remarkables as the wall of teeth they are. The far grid's 140 m cells round the range to a loaf; this cuts its spurs and gullies back into the
    west face and its notches into the crest, in routes/scenes/queenstown-far.json. Run once after (not twice over the same file):
      python3 tools/far_terrain_route.py queenstown --snow 1350,2500 --cellM 140 --radiusM 21000 --z 12 && python3 -c "import sys; sys.path.insert(0, 'tools'); import newzealand_scenes as N; N.remarkables()" """
    import base64, json; import numpy as np
    path = os.path.join(I.ROOT, 'routes', 'scenes', 'queenstown-far.json'); d = json.load(open(path)); n, c = d['n'], d['cellM']; H = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']
    la0, lo0 = d['center']; kx = 111320 * math.cos(math.radians(la0)); ii, jj = np.meshgrid(np.arange(n), np.arange(n)); N_ = ((n - 1) / 2 - jj) * c + (la0 + 45.058) * 110540; E_ = (ii - (n - 1) / 2) * c + (lo0 - 168.815) * kx
    # how far from the road: nothing is drawn taller within 5 km of it (the near ground takes over there)
    P_ = line('queenstown')[::40]; X_ = (ii - (n - 1) / 2) * c; Y_ = ((n - 1) / 2 - jj) * c; D_ = np.min([np.hypot(X_ - (lo - lo0) * kx, Y_ - (la - la0) * 110540) for la, lo, *_ in P_], axis=0); far = np.clip((D_ - 4700) / 1500, 0, 1)
    # the range runs north-south, its west face from the lake at 310 m to 2,300 m; `along` is measured down the spurs, which lean a little south. The spurs' flanks are steep, so rock; their gullies and crest hold the snow
    w = np.clip((H - 520) / 600, 0, 1) * np.clip((7600 - np.abs(N_ + 900)) / 1800, 0, 1) * np.clip((E_ + 4600) / 900, 0, 1) * np.clip((5200 - E_) / 1800, 0, 1) * np.clip((D_ - 3600) / 1500, 0, 1); along = N_ + .22 * E_ + 110 * np.sin(E_ / 610)
    saw = lambda x, L, ph: np.abs(((x / L + ph) % 1) * 2 - 1); teeth = .68 * saw(along, 1260, .13) + .32 * saw(along + 160 * np.sin(N_ / 900), 640, .41); crest = np.clip((H - 1650) / 450, 0, 1)
    spur = teeth ** 1.5; G = H + w * ((spur - .4) * (560 + 300 * crest) + .34 * np.clip(H - 900, 0, None))   # (and drawn a third taller above 900 m: they fill the eye as they do there)
    # cliffs and ledges round the spurs: the cliffs come out as bare rock, the ledges and the gullies' floors white
    T = 430; u = G / T + .55 * saw(along, 2300, .3) + .25 * saw(along, 530, 0); f = u - np.floor(u); st = np.clip((f - .42) / .4, 0, 1); G = G + w * np.clip((G - 900) / 300, 0, 1) * .72 * T * (st * st * (3 - 2 * st) - f)
    # Cecil Peak, Walter Peak, the Bayonets over the lake: the same craggy hand, lighter
    o = (1 - w) * far * np.clip((H - 700) / 600, 0, 1); crag = .6 * saw(E_ * .8 + N_ * .6 + 240 * np.sin(N_ / 1300), 1180, .2) + .4 * saw(N_ * .8 - E_ * .5, 820, .6); H = G + o * ((crag - .5) * 420 + .2 * np.clip(H - 900, 0, None))
    q = np.clip(np.round(H - d['base']), 0, 32767).astype('<i2'); d['h'] = base64.b64encode(q.tobytes()).decode(); d['crag'] = 1; json.dump(d, open(path, 'w'), separators=(',', ':')); print('the Remarkables:', int(H[w > 0].max()), 'm')


def queenstown():
    END = (len(line('queenstown')) - 1) * 10; FIN = END - 60; R = random.Random(104); HAY, SHO, FRA, LAKE = 4100, 10900, 14650, 15300
    S = base('queenstown', 'Queenstown', 'Otago, New Zealand',
             'The road into town on the best evening of the year. From the old gold-rush street of Arrowtown past Lake Hayes lying like glass, over the Shotover River, and along Lake Wakatipu with snow still on the Remarkables across the water, to the beach at Queenstown Bay, where the old steamer is coming in and everyone has come down to watch.', 10404, ['models/aotearoa/queens.json'])
    S['osm'].update(corridorM=900); S['places'].update(buildingsM=170, trimM=5.6, powerM=0, none=[[-45.032935, 168.660864, 8], [-45.032685, 168.660152, 6], [-45.032814, 168.660628, 6]]); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'a steamer’s whistle, gulls, a busker on the beach; wind in the willows at Lake Hayes', 'base': {'woods': .15, 'open': .35}}
    # [route polish, 18 Dec] late November, two hours before sunset, the air washed clean: the trees in leaf, lupins out, snow still on the Remarkables (it was an orange haze with autumn trees and summer flowers; the mountains could not be seen)
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 25, 'az': 330}, 'windowM': 6000, 'tune': {'exposure': 1.09, 'top': '#2f6fc0', 'horizon': '#dfe6ea', 'sun': '#fff0d6', 'hemiSky': '#eaf0f8', 'hemiGround': '#b0a488', 'hemiI': 1.22, 'sunI': 1.2}}
    # (dof 0: the game softens everything beyond 150 m, fully by 1.2 km: that made lumps of the mountains. No cumulus either: it stood across them)
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .08, 'warm': .08, 'lift': .015, 'sun': 1.12, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#7f9a50', 'meadow': '#96a458', 'rock': '#8f857c', 'cliff': '#8a7f78', 'cutRock': '#9a8c7a', 'scree': '#a89a8c', 'sand': '#c2b49a', 'water': '#1f5f9c', 'shallowWater': '#5fb0c4', 'snow': '#f8f6f6', 'forest': '#4f6a3c', 'canopy': '#466036', 'shrub': '#77804a', 'hay': '#c4ac6c', 'farmland': '#9ca256', 'village': '#a59a84', 'villageAmount': .55, 'farTint': '#9fb0cc', 'farTintAmount': .3, 'alpineScree': .4, 'turfNeutral': .7}
    S['snowLineM'], S['treelineM'] = 1300, 1000
    S['vegetation'] = bush([{'maxM': 480, 'mix': {'wiro': .2, 'poplar': .12, 'maplegold': .28, 'maplered': .04, 'tikouka': .18, 'tawhai': .1, 'rimu': .08}, 'wet': {'wiro': .85, 'tikouka': .15}}, {'mix': {'rimu': .5, 'tawhai': .28, 'tawhairiki': .22}}], {'maplegold': .24, 'tikouka': .26, 'poplar': .18, 'wiro': .16, 'maplered': .16}, {'tawhai': .4, 'wiro': .3, 'maplegold': .3}, {'rimu': .6, 'tawhai': .4}, ('patiti', 'karaehe', 'patiti', 'wi', 'karaehe', 'patiti'), [['patiti', .5], ['karaehe', .85], ['wi', 1]], forestDensity=.5, vergeDensity=.85, coverBoost=1.7)
    # lupins only where they are planted (below): the pack sowed single spikes over every lawn. Above 354 m — the terraces either side of the Shotover, the banks over the lakes — dry tawny grass, below it the green of the lake flats
    Z = S['vegetation']['zones']; Z['roles'] = {**ROLES, 'fireweed': 'wi', 'dryShrub': 'koromiko', 'openPlant': ['koromiko', 'wi']}; Z['under'] = ['wi', 'karaehe', 'koromiko', 'patiti']; Z['swap'] = {**SWAP, 'sage': 'koromiko', 'shrub1': 'koromiko', 'huckleberry': 'karaehe', 'lupine': 'karaehe', 'paintbrush': 'tikumu', 'beargrass': 'karaehe'}; Z['flowers'] = {'valley': ['karaehe', 'tikumu', 'patiti'], 'subalpine': ['karaehe', 'wi', 'karaehe', 'patiti', 'tikumu'], 'alpine': ['wi'], 'east': ['wi', 'karaehe'], 'creek': ['toetoe', 'harakeke', 'karaehe']}
    Z['high'] = {'aboveM': 354, 'overM': 7, 'ground': '#b59c5e', 'cards': '#c4ab6a', 'cover': ['wi', 'karaehe', 'karaehe', 'wi', 'patiti', 'karaehe', 'wi']}
    S['vegetation']['windows'].update(at=[3300, HAY, 4900, SHO, LAKE + 900, 17400, 18600, 19700, 20500]); S['viewLanes'] = [{'fromM': 0, 'toM': 3000, 'widthM': 24}, {'fromM': 3000, 'toM': 7300, 'widthM': 40}, {'fromM': 7300, 'toM': 10800, 'widthM': 15}, {'fromM': 10800, 'toM': 11300, 'widthM': 60}, {'fromM': 11300, 'toM': 13700, 'widthM': 16}, {'fromM': 13700, 'toM': 14750, 'widthM': 80}, {'fromM': LAKE + 300, 'toM': 20800, 'widthM': 38}, {'fromM': 20800, 'toM': END, 'widthM': 13}, {'lat': -45.0341, 'lon': 168.6600, 'widthM': 60}] + [{'lat': round(-45.027505 - .00567e-3 * s_, 6), 'lon': round(168.651137 + .00987e-3 * s_, 6), 'widthM': 26} for s_ in range(0, 380, 30)]
    S['suite'] = suite(.22, 'November: willows at the lakes, poplars, limes, oaks and chestnuts in full leaf, beech and Douglas fir on the hills, cabbage trees (the pack’s autumn names grown as green species)', .3, ['#86a050', '#98aa58', '#7a9248', '#a6ac62'], .02)
    S['suite']['trees'] = {**TREES, 'wiro0': 'willow', 'maplegold0': 'tilleul', 'maplered0': 'momiji', 'poplar0': 'birch', 'poplar1': 'keyaki', 'rimu0': 'alpspruce', 'rimu1': 'ponderosa'}
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .5, 'scree': .5, 'cuts': .5}, 'snow': {'gullies': .95, 'ledges': .6, 'blanket': .6}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .07, 'rangeM': 40000, 'falloffM': 1200, 'blue': .7}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 0, 'minM': 17000, 'maxM': 26000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 14000, 'fogFarM': 160000, 'airDensity': .000016, 'airFalloff': .0018, 'haze': .08}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear evening', 'clouds': 'Cloud on the Remarkables', 'rain': 'Summer rain'}}
    S['farLand'] = {'file': 'routes/scenes/queenstown-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 130000}; S['water'] = {'lakeReachM': 6000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .06, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 800, surface='fresh', tone=1.16, pavedM=6.4, centre=.6), w(800, 6000, pavedM=6.4, centre=.9, patches=.15), w(6000, LAKE, surface='fresh', tone=1.14, pavedM=7, centre=1), w(LAKE, END - 900, pavedM=7, centre=1, patches=.12), w(END - 900, END, surface='fresh', tone=1.16, pavedM=6.6, centre=.3)]}
    S['groundMesh'].update(easeM=[8, 28], fineRoad=True)
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3.5, 'openAtBuildingsM': 14} for a, b in ((2600, 6000), (LAKE + 300, 20800))], culverts={'fromM': 900, 'toM': 20800, 'minDepthM': 3, 'maxCount': 12}, chevrons={'fromM': 900, 'chevronDeg': 60})
    S['bridges'] = [{'fromM': 10940, 'toM': 11270}]; S['bridgeColors'] = {'structure': '#b5b2a8', 'rail': '#d8d5cb'}
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 6.6, 'toM': 3000}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 6000, 'preset': 'otago'}, {'fromM': 6000, 'preset': 'queenstown'}], reachM=4000, dusk=.4); S['placeGlow'] = .85
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.7, 'frontM': 24, 'reachM': 700, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 620], [15140, 15330], [END - 1400, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 150, 'reachM': 16, 'color': '#b3a68e', 'pattern': 'slab'}, {'fromM': 12822, 'toM': 12904, 'reachM': 17, 'color': '#a39a8a', 'pattern': 'slab'}, {'fromM': 13876, 'toM': 13930, 'reachM': 17, 'color': '#a39a8a', 'pattern': 'slab'}, {'fromM': 20975, 'toM': 21420, 'reachM': 15, 'color': '#b0a590', 'pattern': 'slab'}, {'fromM': 15180, 'toM': 15286, 'reachM': 15, 'color': '#a39a8a', 'pattern': 'slab'}, {'fromM': FIN - 560, 'toM': END, 'reachM': 20, 'color': '#b9ac96', 'pattern': 'slab'}]
    # (the avenue stood on both sides from the first bend: now one poplar row to the west, the mountains open to the other hand)
    S['treeRows'] = [row(200, 620, 13.5, 'left', ('maplegold0', 'poplar1'), 34, scale=.8), {**row(830, 1400, 11, 'right', ('maplered0', 'maplered0'), 12, scale=.8), 'gap': .2}, row(1480, 2050, 13, 'right', ('poplar0', 'poplar1'), 11), {**row(2150, 2700, 11, 'right', ('maplered0', 'maplered0'), 13, scale=.8), 'gap': .2}, row(2900, 3900, 24, 'right', ('wiro0', 'wiro0'), 44, scale=.85),
                     row(4480, 5600, 62, 'right', ('wiro0', 'wiro0'), 30, scale=.7), row(7350, 8300, 11, 'right', ('maplegold0', 'poplar1'), 17), row(9450, 10500, 12, 'right', ('poplar0', 'poplar1'), 13), row(12040, 12420, 15, 'left', ('poplar0', 'maplegold0'), 15), row(12780, 12950, 11.5, 'left', ('poplar0', 'poplar0'), 14, scale=.7),
                     row(13880, 14700, 15, 'right', ('maplegold0', 'poplar0'), 24), row(15150, 15320, 8.4, 'both', ('poplar0', 'poplar0'), 18, scale=.65), row(LAKE + 560, 16650, 10, 'left', ('tikouka0', 'tikouka1', 'tikouka2'), 34), row(16680, 17320, 17, 'left', ('wiro0', 'wiro0'), 58, scale=.75), row(17540, 17790, 15, 'left', ('maplegold0', 'tikouka0', 'poplar0'), 15),
                     *[row(a, b, l, 'right', ('rimu0', 'rimu0', 'rimu1'), 9, scale=.8) for a, b in ((18300, 18480), (18640, 18900), (19060, 19640), (19760, 20000)) for l in (24, 33, 43)], row(20300, 20960, 8, 'left', ('tikouka0', 'tikouka2', 'maplegold0'), 24), row(21100, 21400, 8.2, 'both', ('poplar0', 'tikouka0'), 26, scale=.6)]
    S['raceDay'] = race(FIN, END, [(0, 180, .6, 2, .8, 'Arrowtown'), (FRA - 60, FRA + 80, .3, 2, .8, 'Frankton'), (FIN - 820, FIN - 360, .6, 2, .88, 'Queenstown'), (FIN - 360, FIN - 120, 1.1, 3, .94, 'Queenstown Bay'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['QT ♥', 'WAKATIPU', 'REMARKABLE', 'TO THE BEACH'], 104, [FERN, NZ, FERN, NZ, JADE, GOLD])
    S['boards'] = [info(50, 'Lakes District Dash', f'Queenstown Bay {END / 1000:.1f} km'), town(210, 'Arrowtown'), info(3040, 'Lake Hayes'), info(6350, 'Ladies Mile', 'Queenstown 15 km'), info(SHO - 60, 'Shotover River'), town(13600, 'Frankton'), info(LAKE + 260, 'Lake Wakatipu', 'Queenstown 6 km'), info(17900, 'The Remarkables', '2,319 m', side='left'), town(20700, 'Queenstown'), info(FIN - 420, 'Queenstown Bay', '0.4 km')]
    # the Shotover, braided on grey shingle, in the ground's own trough; the lookout over the lake where the map has its car park
    S['streams'] = [{'name': 'Shotover River', 'widthM': 30, 'minRoadM': 12, 'belowRoadM': 4, 'color': '#5f8f9c', 'path': [[-44.9950, 168.7590], [-44.9962, 168.7584], [-44.9974, 168.7576], [-44.9986, 168.7574], [-44.9998, 168.7577], [-45.0012, 168.7582], [-45.0024, 168.7580], [-45.0036, 168.7572], [-45.0048, 168.7560], [-45.0060, 168.7555], [-45.0082, 168.7560], [-45.0110, 168.7580]]}]
    S['lookouts'] = [{'atM': 17925, 'side': 'inland', 'widthM': 10, 'lengthM': 44, 'style': 'asphalt'}]   # ('inland': the rider's left)
    P = S['place']; LN = line('queenstown'); WAK, HAYES = 308.0, 329.0   # (the two lakes' levels in the ground grid)
    def brg(m): i = min(len(LN) - 3, max(2, m // 10)); (a, b, _), (c, d, _) = LN[i - 2], LN[i + 2]; return math.degrees(math.atan2((d - b) * math.cos(math.radians(a)), c - a)) % 360
    def off(asset, m, sd, lat, turn=0, **o): (la, lo), = beside('queenstown', [(m, lat)], sd); return pinned(asset, la, lo, round((brg(m) + (90 if sd == 'right' else -90) + turn) % 360, 1), **o)   # (turn 0: its front away from the road; 180: to the road)
    string = lambda asset, spans, lat, step, **o: [put(asset, m, sd, lat, lean=True, unlessBuilt=2, **o) for a, b, sd in spans for m in every(a, b, step)]
    # Arrowtown: shops wall to wall, the old hotel, a stone church; hedges and pickets along the avenue
    P += [put(a, m, sd, 13.2 if a != 'nz_pub' else 13.4, roadYM=.02, clearM=13, unlessBuilt=0) for a, m, sd in (('nz_shopc', 14, 'right'), ('nz_shop', 23.4, 'right'), ('nz_pub', 36, 'right'), ('nz_shopb', 48.6, 'right'), ('nz_shopc', 58.2, 'right'), ('nz_shop', 67.3, 'right'),
         ('nz_shopb', 15, 'left'), ('nz_shopc', 24.6, 'left'), ('nz_shop', 33.8, 'left'), ('nz_shopb', 43.8, 'left'), ('nz_shopc', 53.4, 'left'), ('nz_pub', 65.8, 'left'))]
    P += [put('nz_stpeters', 112, 'right', 24, clearM=17, unlessBuilt=0)] + [put(a, m, sd, 13, clearM=10, unlessBuilt=0) for a, m, sd in (('nz_cottage', 104, 'left'), ('nz_cottageb', 128, 'left'), ('nz_cottage', 330, 'left'), ('nz_cottageb', 262, 'right'), ('nz_cottage', 470, 'right'))]
    SIDE = {'left': (190, 400, 560, 700), 'right': (150, 236, 400, 620)}
    P += [z for sd in ('left', 'right') for z in string('nz_hedge', [(152, 780, sd)], 10.4, 17) if not any(abs(z['atM'] - x) < 15 for x in SIDE[sd]) and not any(abs(z['atM'] - x) < 14 for x in (262, 330, 470)) and R.random() < .78]
    # golf either side of the road as the map has it, schist walls at the gates; then the sheep
    P += [put('nz_golfgreen', m, sd, l, facing='along', rot=t, lean=True, clearM=24, unlessBuilt=0) for m, sd, l, t in ((1420, 'right', 22, 90), (1760, 'left', 24, 90), (2130, 'left', 20, 90), (14110, 'left', 21, 90), (14330, 'left', 27, -90), (14560, 'left', 21, 90))]
    P += string('nz_schistwall', [(1010, 1080, 'right'), (1300, 1370, 'left'), (2030, 2090, 'left'), (2480, 2660, 'left'), (3100, 3260, 'left'), (5860, 5920, 'left'), (6000, 6060, 'left')], 8.4, 12)
    # Lake Hayes: the boathouse and jetties under the bank, a sail or two; the winery where it is, vines round it
    P += [off('nz_boathouse', 4330, 'right', 53, 180, yAbs=HAYES + 1.2, clearM=14), off('nz_wharf', 4390, 'right', 50, yAbs=HAYES + .3), off('nz_yachts', 4760, 'right', 190, 60, yAbs=HAYES), off('nz_wharf', 5120, 'right', 94, yAbs=HAYES + .3), put('nz_boathouse', 6558, 'right', 58, clearM=34, unlessBuilt=0), off('nz_wharf', 6770, 'right', 86, yAbs=HAYES + .3)]
    P += [put('nz_winery', 5960, 'left', 30, clearM=24, unlessBuilt=0)] + [z for l in (13.5, 22, 30.5) for z in string('nz_vinesg', [(2700, 2860, 'left'), (5760, 5870, 'left'), (6070, 6180, 'left')] + ([(6420, 6640, 'left')] if l < 25 else []), l, 27)]
    # Ladies Mile: the sheep country's woolshed, shelterbelts at right angles to the road so that the mountains stand between them
    P += [put('nz_woolshedb', 8618, 'left', 23.5, y=-.1, clearM=26, unlessBuilt=0), put('nz_woolshedb', 9900, 'right', 30, clearM=20, unlessBuilt=0)] + [put('nz_shelterbelt', m, sd, l, rot=90, clearM=5, unlessBuilt=3) for m, sd in ((9150, 'left'), (9060, 'right'), (9700, 'left'), (10180, 'left')) for l in (33, 68.5)]
    P += [put('nz_shelterbelt', m, sd, l, rot=90, clearM=6, unlessBuilt=0) for m, sd in ((7735, 'left'), (8655, 'left'), (9062, 'right')) for l in (30, 65, 100)]   # (tall ones, close to the road: the picture of this part, each with sheep up at the fence before it)
    P += [put('nz_hipi', m, sd, l, facing='along', rot=t, lean=True, scale=1.35, clearM=6, unlessBuilt=0) for m, sd, l, t in ((7688, 'left', 12, 80), (7704, 'left', 14, 100), (7716, 'left', 19, 60), (8562, 'left', 12.5, 90), (8574, 'left', 14, 78), (8588, 'left', 16, 100), (9008, 'right', 12, 95), (9024, 'right', 13.5, 110), (9040, 'right', 18, 60))]
    P += fences(R, [(1100, 1290, 'left'), (2880, 3080, 'left'), (7400, 8040, 'left'), (8080, 8560, 'left'), (8700, 9130, 'left'), (8350, 9040, 'right'), (9180, 9680, 'left'), (9080, 9860, 'right')])
    P += [put('nz_hipi', m, sd, l, facing='along', lean=True, y=-.15, clearM=7, unlessBuilt=6) for m, sd, l in ((1160, 'left', 14), (1230, 'left', 22), (2940, 'left', 15), (7620, 'left', 15), (8480, 'left', 17), (8760, 'left', 14), (8960, 'left', 22), (9300, 'left', 16), (9560, 'right', 16), (10080, 'left', 14))] + [put('nz_hay', m, sd, 17, clearM=6, unlessBuilt=5) for m, sd in ((8520, 'left'), (8534, 'left'), (9820, 'right'), (9420, 'left'))]
    # the old Lower Shotover bridge beside the new one
    P += [off('nz_oldbridge', 11100, 'right', 40, yAbs=322.4, clearM=6)]
    # the shops at Five Mile and Frankton
    P += [put('nz_strip', m, sd, l, clearM=21, unlessBuilt=0) for m, sd, l in ((12844, 'left', 21), (12882.5, 'left', 21), (15205, 'left', 18.5), (15246, 'left', 18.5), (15262, 'right', 18.5))]
    P += [put(R.choice(('nz_waka', 'nz_wakab', 'nz_ute', 'nz_waka')), round(m + 2.9 * k, 1), sd, l, rot=R.choice((0, 180)), unlessBuilt=0) for m, sd, l, n_ in ((12828, 'left', 10.4, 9), (12866, 'left', 10.4, 11), (15190, 'left', 8.8, 7), (15232, 'left', 8.8, 8), (15248, 'right', 8.8, 8)) for k in range(n_) if R.random() < .72]
    P += [put('nz_strip', 12236, 'left', 34, clearM=40, unlessBuilt=0), put('nz_strip', 12276, 'left', 36, clearM=40, unlessBuilt=0)] + string('nz_hedge', [(12780, 12815, 'left'), (17570, 17730, 'left'), (14760, 14900, 'left')], 9.6, 17)
    # Frankton Road: hedges, walls, gates and letterboxes at the road; the airport behind its fence, a jet on the apron; cottages and cars before the bus hub
    P += string('nz_hedge', [(12020, 12180, 'left'), (12330, 12460, 'left'), (12520, 12760, 'left'), (12060, 12400, 'right'), (12930, 13120, 'left'), (12640, 12780, 'right'), (14015, 14220, 'right'), (14290, 14430, 'right'), (14625, 14740, 'right'), (14640, 14880, 'left'), (14790, 15010, 'right'), (14940, 15130, 'left')], 9.4, 17) + string('nz_schistwall', [(14040, 14100, 'left'), (14180, 14290, 'left'), (14390, 14440, 'left')], 8.2, 12)
    P[:] = [z for z in P if z['asset'] != 'nz_hedge' or z['atM'] < 12000] + offroad('queenstown', [z for z in P if z['asset'] == 'nz_hedge' and z['atM'] >= 12000], 7)   # (the road folds back on itself at the bus hub)
    P += string('nz_wirefence', [(13150, 13710, 'left')], 9.2, 24) + [put('nz_jetliner', 13560, 'left', 46, facing='along', rot=70, clearM=32, unlessBuilt=0), put('nz_jetliner', 13330, 'left', 92, facing='along', rot=84, clearM=32, unlessBuilt=0)]
    P += [put(a, m, sd, l, clearM=13, unlessBuilt=0) for a, m, sd, l in (('nz_cottage', 12110, 'right', 18), ('nz_cottage', 12190, 'right', 19), ('nz_cottage', 12300, 'right', 18), ('nz_cottage', 12400, 'left', 19), ('nz_cottage', 12580, 'left', 18), ('nz_cottage', 12690, 'left', 19), ('nz_cottage', 12980, 'left', 18), ('nz_cottageb', 14050, 'right', 18), ('nz_cottage', 14130, 'right', 19), ('nz_cottageb', 14350, 'right', 18), ('nz_cottage', 14450, 'right', 19), ('nz_cottageb', 14640, 'right', 18), ('nz_cottage', 14720, 'left', 18), ('nz_cottageb', 14830, 'left', 19), ('nz_cottage', 14880, 'right', 18), ('nz_cottageb', 14990, 'left', 18))]
    P += [put('nz_pouaka', m, sd, 6.6, unlessBuilt=2) for m, sd in ((12992, 'left'), (14062, 'right'), (14362, 'right'), (14842, 'left'), (14892, 'right'))] + [put('nz_strip', 13905, 'right', 22, clearM=22, unlessBuilt=0)] + [put(R.choice(('nz_waka', 'nz_wakab', 'nz_ute', 'nz_waka')), round(13882 + 2.9 * k, 1), 'right', 10.6, rot=R.choice((0, 180)), unlessBuilt=0) for k in range(15) if R.random() < .75]
    # what grows where. Lake Hayes: bulrush and flax down the wet edge; its banks and the Shotover's terraces: briar, rock and tawny tussock
    grow = lambda asset, spans, lat, step, **o: [put(asset, round(m + R.uniform(-step * .4, step * .4), 1), sd, round(R.uniform(*lat), 1), facing='along', rot=90 + R.uniform(-22, 22), unlessBuilt=5, **o) for a, b, sd in spans for m in every(a, b, step)]
    P += grow('nz_raupo', [(3350, 3660, 'right'), (4440, 5080, 'right'), (5150, 5700, 'right'), (6650, 7240, 'right')], (11, 17), 40, lean=True) + grow('nz_raupo', [(4440, 4760, 'right'), (6660, 7200, 'right')], (30, 46), 62, lean=True)
    P += grow('nz_briarg', [(3720, 4780, 'left'), (4960, 5700, 'left'), (6780, 7160, 'left'), (11380, 11760, 'right'), (9240, 9460, 'left'), (10560, 10900, 'right'), (18060, 18280, 'right'), (18920, 19050, 'right')], (9, 22), 15) + grow('nz_tuftg', [(3700, 4800, 'left'), (5000, 5700, 'left'), (8350, 8560, 'left'), (9180, 10880, 'left'), (9300, 10880, 'right'), (11300, 11900, 'right'), (11300, 11900, 'left'), (13240, 13600, 'right')], (7.6, 17), 11)
    P += [put('nz_rockstack', m, sd, l, facing='along', rot=90, lean=True, scale=k, clearM=6, unlessBuilt=0) for m, sd, l, k in ((3880, 'left', 17, .9), (4060, 'left', 15, 1.1), (4092, 'left', 22, .8), (4420, 'left', 17, 1), (5210, 'left', 16, .9), (11480, 'right', 15, 1), (11640, 'right', 17, 1.1), (18150, 'right', 15, .9), (18980, 'right', 15, 1))]
    # lupins as they seed: solid banks of them, on gravel and by water only
    P += [put('nz_lupins', round(m + R.uniform(-2, 2), 1), sd, round(l + R.uniform(-.8, .8), 1), facing='along', rot=90 + R.uniform(-8, 8), lean=True, unlessBuilt=4) for a, b, sd, ls in ((4180, 4300, 'right', (9.5, 14)), (4860, 5010, 'right', (9, 13)), (6660, 6800, 'right', (9, 13.5)), (10700, 10900, 'left', (9, 13.5)), (11290, 11370, 'left', (8.5, 12)), (16700, 16830, 'left', (8.5, 12.5)), (16960, 17090, 'left', (8.5, 12)), (17190, 17300, 'left', (8.5, 12.5))) for l in ls for m in every(a, b, 11)]
    # Lake Wakatipu: the marina in the Frankton Arm, jetties and boathouses where the road runs at the water, sails
    P += [off('nz_marinaboat', 16752, 'left', 66, 0, yAbs=WAK), off('nz_boathouse', 16815, 'left', 46, 180, yAbs=WAK + 1.2, clearM=14), off('nz_boathouse', 17120, 'left', 39, 180, yAbs=WAK + 1.2, clearM=14), off('nz_wharf', 17060, 'left', 36, yAbs=WAK + .3), off('nz_yachts', 16330, 'left', 170, 60, yAbs=WAK), off('nz_yachts', 17230, 'left', 120, 70, yAbs=WAK), off('nz_yachts', 18150, 'left', 210, 60, yAbs=WAK), off('nz_yachts', 19650, 'left', 230, 60, yAbs=WAK)]
    S_ = dem.Sampler(14, nodata_fallback=True, kept=True); edge = lambda m: next(l for l in every(8, 160) if S_(*beside('queenstown', [(m, l)], 'left')[0]) < WAK + .7)   # (metres from the road to the lake)
    P += [off('nz_shingle', m, 'left', edge(m) + 2, 180, yAbs=WAK) for m in (16690, 16730, 16770, 16880, 16920, 16960, 17000, 17040, 17080, 17160, 17200, 17240, 17280)] + [off('nz_beachboats', m, 'left', edge(m) - 5, 180, yAbs=WAK + 1.15) for m in (16905, 17215)]
    # Queenstown: St Peter's and the hotels at their places, the beach, the jetty, the steamer coming in, the gondola up Bob's Peak
    P += [put('nz_stpeters', 21653, 'right', 24, clearM=17, unlessBuilt=0), put('nz_lakehotel', FIN + 32, 'right', 17, clearM=19, unlessBuilt=0)] + [put('nz_hotelq', m, sd, l, clearM=19, unlessBuilt=0) for m, sd, l in ((21770, 'left', 24), (21880, 'right', 22))]
    # the town begins at the bend at km 21: shops, the old hotel and the arcade at the pavement, street trees, cars at the kerb
    P += [put(a, m, sd, l, roadYM=.02, clearM=c, unlessBuilt=0) for a, m, sd, l, c in (('nz_shopb', 21018, 'right', 12.8, 14), ('nz_shop', 21027.6, 'right', 12.8, 14), ('nz_shopc', 21036.4, 'right', 12.8, 14), ('nz_pub', 21048.6, 'right', 13, 16), ('nz_shop', 21061.4, 'right', 12.8, 14), ('nz_shopb', 21071, 'right', 12.8, 14), ('nz_shopc', 21080.4, 'right', 12.8, 14),
         ('nz_shopc', 21016, 'left', 12.8, 14), ('nz_shop', 21025, 'left', 12.8, 14), ('nz_shopb', 21034.6, 'left', 12.8, 14), ('nz_lakehotel', 21053, 'left', 15, 22), ('nz_shop', 21070.6, 'left', 12.8, 14), ('nz_shopc', 21079.4, 'left', 12.8, 14), ('nz_shopb', 21088.6, 'left', 12.8, 14))]
    P += [put('nz_hotelq', 21112, 'right', 19, clearM=24, unlessBuilt=0), put('nz_strip', 21122, 'left', 19, clearM=24, unlessBuilt=0), put('nz_pub', 21146, 'left', 14, clearM=14, unlessBuilt=0), put('nz_hotelq', 21240, 'left', 20, clearM=24, unlessBuilt=0)] + string('nz_hedge', [(21150, 21400, 'right'), (21290, 21400, 'left'), (20830, 20970, 'left'), (20850, 20960, 'right')], 9.8, 17)
    P += [put(R.choice(('nz_waka', 'nz_wakab', 'nz_ute', 'nz_waka')), m, sd, 5.9, facing='along', rot=0 if sd == 'left' else 180, unlessBuilt=0) for sd, o in (('left', 0), ('right', 3)) for m in every(21010 + o, 21056, 7) if R.random() < .55] + [put('nz_lamp', m, sd, 7.2, unlessBuilt=1) for m, sd in ((21022, 'left'), (21046, 'right'), (21088, 'left'), (21128, 'right'), (21170, 'left'))]
    P += [pinned('nz_steamer', -45.033142, 168.659535, 125, yAbs=WAK), off('nz_wharf', 21893, 'left', 33, yAbs=WAK + .3), off('nz_jet', 21872, 'left', 47, 60, yAbs=WAK + .1), off('nz_yachts', 21850, 'left', 190, 60, yAbs=WAK), pinned('nz_gondola', -45.027505, 168.651137, 129, clearM=30)]
    P += [put('nz_beachboats', m, 'left', 20, y=.05, clearM=4, unlessBuilt=0) for m in (21862, 21926)] + [put('nz_market', FIN - 172, 'left', 11, clearM=8, unlessBuilt=3), put('nz_busker', 21846, 'left', 10, clearM=3)]
    P += [put('nz_lamp', m, sd, 5.9, unlessBuilt=1) for m, sd in [(34 + 36 * k, ('left', 'right')[k % 2]) for k in range(4)] + [(15170 + 34 * k, ('left', 'right')[k % 2]) for k in range(4)] + [(FIN - 700 + 34 * k, ('left', 'right')[k % 2]) for k in range(20)]] + [put('nz_kawhe', m, sd, 11, clearM=6, unlessBuilt=3, **o) for m, sd, o in ((86, 'right', {}), (17935, 'left', {'roadYM': .1}), (FIN - 102, 'left', {}))] + [put('nz_haki', m, sd, 8, unlessBuilt=2) for m, sd in ((6, 'right'), (21812, 'left'))]
    P += [put('nz_picnic', m, sd, 8.6, unlessBuilt=2, roadYM=.1) for m, sd in ((17912, 'left'),)] + [put('nz_pouaka', m, sd, 6.6, unlessBuilt=2) for m, sd in ((1240, 'left'), (2420, 'right'), (5200, 'left'), (8590, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (300, 520, 1700, 3580, 5400, 5985, 7500, 9600, 12600, 13900, 15100, 15190, 15240, 15290, 16600, 18700, 20200, 20900, 21200, 21350)], kinds=('nz_waka', 'nz_wakab', 'nz_ute', 'nz_camper', 'nz_waka')) + [put('nz_camper', 17952, 'left', 7, facing='along', roadYM=.1, unlessBuilt=0)]
    S['placeLodM'] = [90, 260]
    flock = lambda a, b, sd, lat, n: {'kind': 'flock', 'path': [{'atM': m, 'side': sd, 'lateralM': lat + 6 * (i_ % 2)} for i_, m in enumerate(every(a, b, 60))], 'animal': 'sheep', 'n': n, 'dog': 'collie', 'speed': .5, 'oval': [11, 6], 'drawM': 600, 'label': 'merinos on the move'}
    S['life']['movers'] = [flock(8700, 9100, -1, 22, 30), {'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails on the Frankton Arm', 'center': {'atM': 18600, 'side': -1, 'lateralM': 550}, 'count': 4, 'r': [120, 320], 'when': 'day'}, {'kind': 'gliders', 'kit': 'mv_paraglider', 'label': 'paragliders off Bob’s Peak', 'center': [-45.0318, 168.6555], 'count': 3, 'alt': [70, 130], 'r': [70, 140], 'speed': 9, 'bank': .28, 'when': 'day'}]
    S['life'].update(eagles=2, ravens=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 196, 'side': 'left', 'pushM': 10, 'liftM': 9, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 4, 'clear': {'fromDeg': 130, 'toDeg': 260, 'rM': 150, 'dipDeg': 3, 'buildM': 60, 'nearDeg': [140, 250]}}
    S['preview'] = {'positionM': 17800, 'camera': 'chase'}; return S


SCENES = {'aoraki': aoraki, 'milford': milford, 'crownrange': crownrange, 'queenstown': queenstown}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
