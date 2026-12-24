#!/usr/bin/env python3
"""[japan, 16 Dec 2026] Writes the Japan row's four scenes: Shimanami Kaido, Kyoto, Mount Fuji, Tokyo.

Owner, 16 Dec: "proceed with Japan using the same format as above. Ask questions as needed." Answers: all cherry blossom (spring on every
route, snow on Fuji); Tokyo the Palace and Ginza at dusk, four laps; Fuji the full climb, its upper half as a second start; crowds at the Imabari and
Arashiyama finishes, Fuji's last kilometres, and Tokyo's "finish and key marks". Otherwise the earlier rows' decisions: a light of its own for
each, real place names in the menu and invented race names on the banners.

It stands on tools/italy_scenes.py's and tools/france_scenes.py's helpers.

  python3 tools/fetch_gsi_dem.py <id>           Japan's surveyed ground, in the height cache (before everything below)
  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json; Tokyo: a lap loop, "raceLaps" 4)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/nippon/nippon.py        the kits
  python3 tools/japan_scenes.py                 these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id>
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (16 Dec 2026).
"""
import json, math, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
from citylib import sources
from italy_scenes import FINISH_VIEW, kit, put
from france_scenes import pinned, road_spots

JP, HANA, HOSHI = ['jp'], ['h', '#f7d3dc', '#fbe8ec', '#f1bccb'], ['h', '#1f3558', '#f6e9c4']
WORDS = ['がんばれ!', 'GANBARE!', 'ファイト!', 'いけ!', 'もう少し!', 'ラスト!', '風になれ', 'がんばれハル', 'ファイトミオ', 'いけいけケン', 'よいしょ!', '踏め!']
CARS = ('jp_kei', 'jp_kuruma', 'jp_keitora')
TREES = {'sakura0': 'sakura', 'sakura1': 'sakura', 'yamazakura0': 'yamazakura', 'kusu0': 'kusu', 'keyaki0': 'keyaki', 'konara0': 'konara', 'momiji0': 'momiji', 'sugi0': 'sugi', 'sugi1': 'sugi', 'akamatsu0': 'akamatsu',
         'kuromatsu0': 'kuromatsu', 'kuromatsu1': 'kuromatsu', 'madake0': 'madake', 'madake1': 'madake', 'shidare0': 'shidare', 'shidare1': 'shidare'}
CROWNS = {'sakura': [4.6, 2.6], 'yamazakura': [4.6, 4], 'kusu': [7.4, 5], 'keyaki': [6, 5.5], 'konara': [5, 4.6], 'momiji': [3.6, 2], 'sugi': [2.5, 5], 'akamatsu': [4, 6], 'kuromatsu': [4.2, 3.2], 'madake': [2.6, 5], 'shidare': [4.4, 1.6]}
ROLES = {'snag': ['sugi0', 'akamatsu0'], 'regrowth': ['konara0', 'yamazakura0'], 'fireweed': 'renge', 'log': ['iwa0', 'iwa0'], 'stump': 'iwa0', 'moss': 'shibakusa', 'branch': 'sasa', 'stone': 'iwa0', 'creekShrub': 'sasa', 'dryShrub': 'susuki',
         'moistShrub': ['tsubaki', 'sasa'], 'krummholz': ['tsutsuji', 'sasa'], 'chute': ['sasa', 'tsubaki'], 'talus': ['iwa0', 'iwa1'], 'openPlant': ['sasa', 'susuki'], 'dryPlant': 'susuki', 'giants': 'sugi|kusu|keyaki', 'broadCrowns': 'kusu|keyaki|konara'}
SWAP = {'alpineflowers': 'sumire', 'sage': 'susuki', 'shrub0': 'tsubaki', 'shrub1': 'tsutsuji', 'rock0': 'iwa0', 'rock1': 'iwa1', 'fern': 'sasa', 'grass': 'shibakusa', 'beargrass': 'susuki', 'paintbrush': 'renge', 'glacierlily': 'sumire', 'huckleberry': 'tsutsuji', 'lupine': 'renge'}
every = range


def line(rid):
    return [tuple(map(float, m)) for m in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', open(os.path.join(I.ROOT, 'routes', 'parks', f'{rid}.gpx')).read())]


def near(rid, lat, lon):
    """(metres along, metres to the right of the way) of a place."""
    P = line(rid); k = math.cos(math.radians(lat)) * 111320
    i = min(range(len(P)), key=lambda j: ((P[j][1] - lon) * k) ** 2 + ((P[j][0] - lat) * 111320) ** 2); a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
    dx, dy = (b[1] - a[1]) * k, (b[0] - a[0]) * 111320; L = math.hypot(dx, dy) or 1; x, y = (lon - P[i][1]) * k, (lat - P[i][0]) * 111320
    return i * 10, round((x * dy - y * dx) / L, 1)


def base(rid, title, region, desc, seed, kits):
    S = I.base(rid, title, region, desc, seed)
    S['kits'] = kits; S['packs'] = ['japan', 'alps']
    S['verge']['markers'] = {'units': 'km', 'climbs': []}; S['verge']['rails'] = False
    S['snowLineM'], S['treelineM'] = 9000, 4000; S['switchbacks'] = False; S.pop('hairpinWalls', None)
    S['places'].update(trimM=5.2, footprints=['osm']); S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['life'] = {'kit': 'wildlife', 'name': region, 'ravens': 5, 'eagles': 2, 'moments': []}
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 4, 'marginM': 25}}
    return S


def spring(bands, town, woods, conifer, cover=('shibakusa', 'shibakusa', 'sumire', 'kayakusa', 'shibakusa', 'nanohana'), **o):
    return {'layout': 'forest-edge', 'canopyM': 13, 'edge': {'mownM': 5, 'shrubM': 8}, 'treeScale': [.85, 1.15], 'cover': list(cover), 'coverScale': [.6, 1.1], 'vergeDensity': .85, 'forestDensity': .8, 'rich': True, 'coverBoost': 1.6, 'sliceScatter': True, 'petalGlow': .85,
            'tierKeep': [1, .66, .5], 'offRoad': True, 'windows': {'everyM': 620, 'lengthM': 230, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .1, 'atLengthM': 240}, **o,
            'zones': {'pack': 'japan', 'dryBelowM': 0, 'bands': bands, 'town': town, 'crowns': CROWNS, 'broadleaf': woods, 'conifer': conifer, 'alpine': conifer, 'roles': ROLES, 'swap': SWAP,
                      'grasses': {k: [['shibakusa', .6], ['kayakusa', .85], ['sasa', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}, 'under': ['sasa', 'shibakusa', 'tsubaki', 'kayakusa']}}


def suite(clouds, note, density=.3, tint=('#86a654', '#97b464', '#78994a', '#a8b870'), flowers=.07): return {'kit': 'common', 'note': 'the common suite with the Japanese grown trees', 'trees': TREES, 'treesNote': note, 'clouds': clouds, 'vergeCards': {'density': density, 'outM': 11, 'tint': list(tint), 'flowers': flowers}}


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o)
    R['labels'] = {'finish': 'フィニッシュ', 'flamme': 'ラスト 1 KM', 'km': '残り {n} KM', 'start': 'スタート'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#e9a3b8', '#f4f5f0', '#b3262e', '#1f3558', '#ff7a1a']
    return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'jp', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'jp', 'title': title, 'lines': list(lines)}
def alt(m, title, a, side='left'): return {'atM': m, 'kind': 'col', 'style': 'jp', 'title': title, 'alt': a, 'side': side}
def sight(rid, peak, spans, dist=(16, 30, 46, 64, 84), width=10, cone=36):
    """View lanes toward a mountain: where it stands within `cone` degrees of the way, the trees go from the line of sight (points `dist` m out, each once)."""
    L = line(rid); k = math.cos(math.radians(peak[0])) * 111320; seen, out = set(), []
    for a, b in spans:
        for i in range(a // 10, b // 10 + 1):
            (p, q, _), (c, d, _) = L[max(0, i - 2)], L[min(len(L) - 1, i + 2)]; la, lo, _ = L[i]; h = math.atan2((d - q) * k, (c - p) * 111320); f = math.atan2((peak[1] - lo) * k, (peak[0] - la) * 111320)
            if abs(math.degrees((f - h + math.pi) % math.tau - math.pi)) > cone: continue
            for r in dist:
                x, y = lo * k + math.sin(f) * r, la * 111320 + math.cos(f) * r; g = (round(x / 9), round(y / 9))
                if g not in seen: seen.add(g); out.append({'lat': round(y / 111320, 6), 'lon': round(x / k, 6), 'widthM': width})
    return out


class clearings:
    """Ground kept free of trees beside a route (viewLanes points): glades, openings fanned out to a view, car parks. Each spot once."""
    def __init__(self, rid): self.L, self.out, self.seen = line(rid), [], set()

    def spot(self, m, lat, ahead, r, grid=0):
        L = self.L; i = min(len(L) - 3, max(2, int(m // 10))); (a, b, _), (c, d, _) = L[i - 2], L[i + 2]; la, lo, _ = L[i]; k = math.cos(math.radians(la)) * 111320
        dx, dy = (d - b) * k, (c - a) * 111320; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n; e, f = dx * ahead + dy * lat + lo * k, dy * ahead - dx * lat + la * 111320
        if grid:
            g = (round(e / grid), round(f / grid))
            if g in self.seen: return
            self.seen.add(g)
        self.out.append({'lat': round(f / 111320, 6), 'lon': round(e / k, 6), 'widthM': r})

    def glade(self, m, side, lat, r): self.spot(m, side * lat, 0, r)

    def fan(self, a, b, side, reach=130):
        """From every 20 m of the road a..b: free out to `reach` m, over the bearings 10 to 60 degrees to that side of the way."""
        for m in range(a, b + 1, 20):
            for t in (12, 27, 42, 58):
                for d in (18, 34, 52, 72, 94, reach - 12): w = math.radians(t); self.spot(m, side * d * math.sin(w), d * math.cos(w), 13, grid=14)

    def lots(self, pads):
        for p in pads:
            sg = 1 if p['side'] == 'right' else -1
            for m in range(int(p['atM'] - p['lengthM'] / 2), int(p['atM'] + p['lengthM'] / 2) + 1, 8): self.spot(m, sg * (3.5 + p['widthM'] / 2), m % 10, p['widthM'] / 2 + 3)


def moat_walls(rid, names, asset, step, high, reach, over=1.2):
    """Castle stone along the far banks of the mapped moats: a wall length every `step` metres of the water's edge where the land behind is
    farther from the road than the water, `over` metres showing above the bank."""
    F = sources.features(rid); L = line(rid)[::3]; out = []
    if not F: return out
    k = math.cos(math.radians(L[0][0])) * 111320; T = [((b - L[0][1]) * k, (a - L[0][0]) * 111320) for a, b, _ in L]; D = lambda x, y: min(math.hypot(x - u, y - v) for u, v in T); seen = []
    for A in F['areas']:
        t = A['tags']
        if names not in (t.get('name') or '') or not (t.get('natural') == 'water' or t.get('water') or t.get('waterway')): continue
        R = [((b - L[0][1]) * k, (a - L[0][0]) * 111320) for a, b in A['ring']]; s2 = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])); sg = 1 if s2 > 0 else -1
        for (x0, y0), (x1, y1) in zip(R, R[1:] + R[:1]):
            n = math.hypot(x1 - x0, y1 - y0); m = int(n / step)
            if n < step * .6: continue
            ox, oy = (y1 - y0) / n * sg, -(x1 - x0) / n * sg                          # out of the water
            for i in range(max(1, m)):
                u = (i + .5) / max(1, m); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; d = D(x, y)
                if not reach[0] < d < reach[1] or D(x + ox * 12, y + oy * 12) < d + 3 or any(math.hypot(x - a, y - b) < step * .7 for a, b in seen): continue
                seen.append((x, y)); out.append(pinned(asset, round(L[0][0] + y / 111320, 6), round(L[0][1] + x / k, 6), round(math.degrees(math.atan2(-ox, -oy)) % 360, 1), y=round(over - high, 2), clearM=2))
    return out


def parked(R, spots, lat=5.9, kinds=CARS): return [put(R.choice(kinds), m, sd, lat, facing='along', rot=0 if sd == 'right' else 180, clearM=2, unlessBuilt=2) for m, sd in spots]
def row(a, b, l, sd='both', sp=('sakura0', 'sakura1'), e=9, **o): return {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({} if sd == 'both' else {'sides': sd}), **o}
def petals(*z, **o): return {'zones': [{'fromM': a, 'toM': b, 'k': k} for a, b, k in z], **o}


# ====================================================================================== Shimanami Kaido
def shimanami():
    END = 28420; FIN = END - 60; B1, B1E, RAMP, B2, B2E = 1030, 2495, 16700, 17640, 21420
    R = random.Random(81)
    S = base('shimanami', 'Shimanami Kaidō', 'Ehime, Japan',
             'The sea road. From Hakata beach over a first great bridge to Ōshima, between citrus terraces and fishing harbours, then up onto the three Kurushima Kaikyō bridges, four kilometres of road hung sixty-five metres over the tide rips of the Inland Sea, and down into Imabari under its white castle. Cherry blossom everywhere, a clear April morning.', 8101,
             ['models/nippon/shima.json'])
    S['sea'] = True; S['oceanSide'] = 'right'; S['biome'] = 'coast'
    S['osm'].update(corridorM=1100); S['places'].update(buildingsM=260, footprints=['osm', 'ms'], none=[[34.06338, 133.00670, 120]])
    S['terrainBuild'].update(coastline='n', padM=8000, spotHeights=road_spots('shimanami', ((400, 1300), (2240, 2700), (RAMP, 17600), (21520, 22700))), spotReachM=50, lowLandM=1.6, moats=[{'outer': [34.0621, 133.0057, 34.0650, 133.0085], 'inner': [34.0626, 133.0062, 34.0645, 133.0079], 'clearM': 17}])
    S['sound'] = {'note': 'small waves, halyards, a ferry’s horn far off; wind in the bridge cables; a drum and the crowd in Imabari', 'base': {'woods': .2, 'open': .35}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 38, 'az': 128}, 'windowM': 6000, 'tune': {'exposure': 1.06, 'top': '#3f86d0', 'horizon': '#dbe8ee', 'sun': '#fff2dc', 'hemiSky': '#fff1ee', 'hemiGround': '#b3a596'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .07, 'warm': .14, 'lift': .015, 'sun': 1.1, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#86a052', 'meadow': '#97ad5c', 'rock': '#a79c88', 'cliff': '#a89a80', 'cutRock': '#9c8f78', 'scree': '#b3a890', 'sand': '#e2d6b8', 'water': '#1a668e', 'shallowWater': '#45a3a8', 'forest': '#4f7038', 'canopy': '#44632f', 'shrub': '#6a8040', 'hay': '#b0b068', 'farmland': '#93a556', 'village': '#a39a8a', 'villageAmount': .7, 'farTint': '#93b0c4', 'farTintAmount': .34, 'turfNeutral': .2}
    S['vegetation'] = spring([{'maxM': 60, 'mix': {'konara': .26, 'kusu': .2, 'kuromatsu': .2, 'yamazakura': .16, 'sakura': .1, 'madake': .08}, 'wet': {'madake': .5, 'kusu': .5}}, {'mix': {'konara': .4, 'yamazakura': .24, 'akamatsu': .2, 'kusu': .1, 'sugi': .06}}],
                             {'sakura': .42, 'kusu': .2, 'kuromatsu': .22, 'momiji': .16}, {'konara': .5, 'yamazakura': .3, 'kusu': .2}, {'akamatsu': .6, 'kuromatsu': .4})
    S['vegetation']['windows'].update(at=[3000, 5200, 10400, 13200, 22300])
    S['suite'] = suite(.22, 'oak and wild cherry on the hills, pine on the shore, camphor and cherries in the villages')
    S['vista'] = {'rock': {'ribs': .25, 'ledges': .5, 'scree': .1, 'cuts': .4}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .2, 'rangeM': 20000, 'falloffM': 800, 'blue': .55}, 'ridgeInk': {'strength': .26, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 16, 'minM': 6000, 'maxM': 16000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 4500, 'fogFarM': 60000, 'airDensity': .00008, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear April morning', 'clouds': 'Cloud over the islands', 'rain': 'Spring rain'}}
    S['water'] = {'lakeReachM': 3000}
    Z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.16, 'warm': .04, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [Z(0, 2700, pavedM=6.2, centre=.7), Z(2700, RAMP, surface='worn', tone=1.2, pavedM=6.4, centre=.9), Z(RAMP, 22700, pavedM=6.4, centre=.7), Z(22700, END, pavedM=7)]}
    ST = {'steel': '#dfe5e4', 'deck': '#b4bec0', 'cable': '#cfd6d5', 'concrete': '#b9b5aa'}
    S['bridges'] = [{'fromM': 4400, 'toM': 4450}, {'fromM': 15665, 'toM': 15715}, {'fromM': B1, 'toM': B1E, 'name': 'Hakata–Ōshima Bridge', 'style': 'strait', 'halfM': 7, 'towers': [{'atM': 1510, 'topM': 118}, {'atM': 2070, 'topM': 118}], 'anchors': [1372, 2208], 'hangerM': 12, 'colors': ST},
                    {'fromM': B2, 'toM': B2E, 'name': 'Kurushima Kaikyō bridges', 'style': 'strait', 'halfM': 8.5, 'hangerM': 15, 'colors': ST, 'anchors': [17690, 18610, 20085, 21600],
                     'towers': [{'atM': 17830, 'topM': 145}, {'atM': 18430, 'topM': 148}, {'atM': 18800, 'topM': 180}, {'atM': 19820, 'topM': 180}, {'atM': 20360, 'topM': 180}, {'atM': 21390, 'topM': 180}]}]
    S['verge']['markers']['climbs'] = []
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14} for a, b in ((500, B1 - 10), (B1E + 10, 7600), (8200, RAMP), (RAMP, B2 - 20), (21580, 22600))], culverts={'fromM': 2700, 'toM': 16500, 'minDepthM': 3, 'maxCount': 14}, chevrons={'fromM': 2700, 'chevronDeg': 60})
    S['groundMesh'].update(easeM=[8, 30], fineRoad=True)
    S['poles'] = {'side': 'left', 'spacingM': 40, 'lateralM': 6.4, 'fromM': 2800, 'toM': 16600}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 23400, 'preset': 'shima'}, {'fromM': 23400, 'toM': 24900, 'preset': 'shima'}, {'fromM': 24900, 'preset': 'toshi', 'maxFloors': 5, 'blades': .3, 'roofs': {'flat': .5, 'tile': .5}, 'forms': {'flat': .5, 'gable': .4, 'hip': .1}, 'archetypes': {'block': .6, 'village': 1, 'cottage': .7}}], reachM=4500)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.6, 'frontM': 26, 'reachM': 800, 'streetsM': 40, 'maxGrade': .3, 'zones': [[22700, 23480], [24780, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 18, 'color': '#b9b3a4', 'pattern': 'slab'}, {'fromM': FIN - 260, 'toM': END, 'reachM': 18, 'color': '#b5b0a2', 'pattern': 'slab'}]
    PINE = ('kuromatsu0', 'kuromatsu1')
    S['treeRows'] = [row(40, 470, 7.6), row(3330, 3420, 7.8, 'left'), row(5120, 5360, 7.8), row(9400, 9436, 7.8, 'left'), row(11560, 11780, 7.8, 'left'), row(14740, 15130, 7.8), row(22650, 23230, 7.8), row(25250, 26400, 8, e=11), row(27400, FIN - 20, 8, e=10)]
    S['treeRows'] += [row(a, b, 8.6, sd, PINE, 13, gap=.25) for a, b, sd in ((3640, 3930, 'right'), (4020, 4230, 'right'), (9040, 9440, 'right'), (11590, 11800, 'right'), (15010, 15210, 'right'), (17080, 17180, 'right'))]      # (black pines along the beaches)
    S['petals'] = petals((0, 560, .7), (3080, 3450, .4), (5080, 5400, .6), (9380, 9480, .4), (11500, 11820, .5), (14700, 15170, .6), (22600, 23400, .6), (25200, 26500, .5), (27350, END, .9))
    S['raceDay'] = race(FIN, END, [(0, 150, .4, 2, .75, 'Hakata'), (FIN - 900, FIN - 420, .5, 2, .85, 'Imabari'), (FIN - 420, FIN - 130, .9, 2, .92, 'Imabari-jō'), (FIN - 130, END, 1.3, 3, .97, 'Finish')], ['しまなみ', 'IMABARI ♥', '潮風'], 81, [JP] * 4 + [HANA, ['h', '#2f6fa8', '#f4f5f0']])
    S['boards'] = [info(50, '春風クラシック|Harukaze Classic', '今治城まで 28.4 km'), town(120, '伯方島|Hakata-jima'), info(1240, '伯方・大島大橋|Hakata-Ōshima Bridge', '1,230 m'), town(2760, '大島|Ōshima'), town(5100, '宮窪|Miyakubo'), alt(7930, '宮窪峠|Miyakubo Pass', 70), town(9300, '余所国|Yosokuni'), town(14600, '吉海|Yoshiumi'), info(16640, '来島海峡大橋|Kurushima Kaikyō Bridge', '4.1 km · 65 m'), town(22760, '今治|Imabari'), info(FIN - 600, '今治城|Imabari Castle', '0.6 km')]
    P = S['place']; m, l = near('shimanami', 34.06333, 133.00690)
    P += [pinned('jp_shiro', 34.06333, 133.00690, 52, clearM=26, boxM=[40, 36]), pinned('jp_yagura', 34.06430, 133.00642, 330, clearM=14), pinned('jp_yagura', 34.06283, 133.00768, 110, clearM=14), pinned('jp_shiromon', 34.06355, 133.00760, 60, clearM=16)]
    # [deep polish, 18 Dec] the map has almost none of Ōshima's houses: its villages stand here where their names, bus stops and shrines are (OpenStreetMap), 24 m at a time
    V = ('jp_mura', 'jp_murab', 'jp_murac'); turn = 0
    for spots, sd in (((3098, 3124, 3150, 3176, 3208, 3234, 3260, 3286, 3590, 3622), 'left'), ((3112, 3140, 3182, 3222, 3360), 'right'), ((3990,), 'left'), ((5052, 5078, 5104), 'left'), ((5032, 5058, 5088), 'right'), ((7092, 7118), 'left'), ((8820, 8846, 8872, 8990), 'left'),
                      ((9500, 9526, 9548, 9590, 9616, 9642, 9690, 9716, 9760, 9786, 9830, 9856, 9900, 9926), 'left'), ((9860, 9888, 9916), 'right'), ((11012, 11038, 11092, 11118, 11144, 11200, 11226, 11330, 11356, 11382, 11480, 11506), 'left'), ((11080, 11106, 11160, 11186, 11300, 11326, 11352, 11420, 11446), 'right'),
                      ((11850, 11876, 11930, 12010, 12036, 12090, 12116, 12142), 'left'), ((11866, 11892, 11990, 12016, 12060), 'right'), ((13150, 13176, 13220, 13246, 13300, 13326, 13400, 13426, 13452, 13510), 'left'), ((14484, 14510, 14540, 14566, 14610, 14636), 'left'),
                      ((16098, 16124, 16149, 16200, 16226, 16252, 16290, 16316, 16342, 16380, 16406, 16440, 16466, 16510, 16536), 'left'), ((16262, 16290, 16330, 16356), 'right')):
        for m in spots: P.append(put(V[turn % 3], m, sd, 17 if m in (5078, 5088, 5104) else 16.6 if m in (11012, 11356, 11352, 11892, 16290) else 15.95, clearM=15, boxM=[25, 22.4], unlessBuilt=9)); turn += 1 + (turn % 7 == 3)
    for k, spots in (('jp_hausu', ((11270, 'left'), (11246, 'right'), (11980, 'left'), (12192, 'right'), (12232, 'left'), (12345, 'right'), (12440, 'left'), (12612, 'left'), (12790, 'left'), (13080, 'left'))),
                     ('jp_champble', ((11940, 'right'), (12112, 'right'), (12260, 'left'), (12222, 'right'), (12288, 'left'), (12318, 'left'), (12470, 'left'), (12840, 'left'), (12868, 'left'), (11410, 'left'))), ('jp_champcolza', ((12142, 'right'), (12346, 'left'), (12498, 'left'), (12526, 'left'), (12818, 'left'), (11600, 'right'), (11628, 'right'))),
                     ('jp_taiyo', ((12250, 'right'), (12278, 'right'), (12306, 'right'), (12640, 'left'), (12668, 'left'), (12696, 'left'), (12724, 'left'), (12752, 'left')))):      # the reclaimed flats: plastic houses, barley, rape in flower, sun panels on the old salt pans
        P += [put(k, m, sd, 15.6 if m == 12142 else 14.8, y=.2 if 'champ' in k else 0, clearM=15, boxM=[27, 18]) for m, sd in spots]
    # citrus on its terraces where the hillside comes down to the road
    for a, n, sd in ((868, 6, 'left'), (2886, 4, 'left'), (4632, 6, 'left'), (5690, 2, 'left'), (6190, 8, 'left'), (6726, 9, 'left'), (7490, 14, 'left'), (8190, 7, 'right'), (8736, 4, 'right'), (9090, 7, 'left'), (10518, 5, 'left'), (15148, 4, 'left')):
        P += [put('jp_danbatab' if k % 4 == 2 else 'jp_danbata', round(a + 18.1 * k, 1), sd, 12.4, lean=True, roadYM=-.1, clearM=11) for k in range(n)]
    # the harbours, at the road's height over the water, and the shrines on the shore
    P += [put('jp_gyoko', 9680, 'right', 14.2, roadYM=.06, clearM=28, boxM=[56, 16]), put('jp_gyokob', 14560, 'right', 14.2, roadYM=.06, clearM=19), put('jp_gyoko', 16470, 'right', 14.2, roadYM=.1, clearM=28, boxM=[56, 16]), put('jp_gyoko', 23300, 'left', 14.2, roadYM=.1, clearM=28, boxM=[56, 16])]
    P += [put('jp_yashiro', 3450, 'right', 15, clearM=15), put('jp_yashiro', 16172, 'left', 15, clearM=13), put('jp_yashiro', 23401, 'right', 15, clearM=15)]
    P += [put('jp_tera', m, sd, 10.4, clearM=14, boxM=[26, 20]) for m, sd in ((26648, 'right'), (26953, 'left'), (26966, 'right'), (27075, 'left'), (27104, 'right'))] + [put('jp_tera', m, sd, l, clearM=17) for m, sd, l in ((26945, 'left', 42), (26968, 'right', 42), (27013, 'left', 42), (27084, 'left', 46))]      # (Teramachi, the street of temples)
    # the shipyards of Yoshiumi: the fence, the berths open to the road, the cranes over all
    P += [put('jp_zosen', m, 'right', l, roadYM=h, clearM=30, boxM=[46, 60], overRoad=True) for m, l, h in ((13230, 40, 3.75), (13742, 23, .3), (14232, 23, .3))] + [put('jp_koba', m, 'right', 23, roadYM=.45, clearM=27, boxM=[52, 30], overRoad=True) for m in (13372, 13428, 13484, 13876, 14010)]
    P += [put('jp_zosenhei', m, 'right', 7.5, roadYM=.14, unlessBuilt=2, clearM=6, boxM=[12.4, 5.8]) for a, b in ((13276, 13338), (13516, 13570), (13620, 13712), (13776, 13842), (13912, 13970), (14046, 14200)) for m in every(a, b, 12)]
    P += [put('jp_jibu', m, 'right', l, rot=q, roadYM=.3, clearM=9) for m, l, q in ((13300, 30, 160), (13545, 32, 200), (13690, 40, 200), (13806, 46, 150), (13955, 48, 230), (14100, 40, 190))] + [put('jp_kuren', 13890, 'right', 96, rot=10, clearM=4), put('jp_kuren', 13420, 'right', 150, rot=62, clearM=4)]
    # the bridges: the cycle way with its blue line on both sides, the lamps; the spiral ramps at either end of the Kurushima crossing
    for a, b, kind, lamp in ((B1 + 14, B1E - 6, 'jp_jitensha', 6.2), (B2 + 14, B2E - 6, 'jp_jitenshab', 7.7)):
        P += [put(kind, m, sd, 4.55, roadYM=0, lean=True, overRoad=True) for m in every(a, b, 24) for sd in ('left', 'right')] + [put('jp_hashito', m, ('left', 'right')[i % 2], lamp, roadYM=0, overRoad=True) for i, m in enumerate(every(a + 16, b, 48))]
    P += [put('jp_rasen', 17482, 'right', 28, roadYM=-12.3, clearM=24, overRoad=True), put('jp_rasen', 21530, 'left', 29, roadYM=-12.3, clearM=24, overRoad=True)]
    # on the water: coasters, a ferry and fishing boats in the straits, the tide rips under the bridges, sea-bream cages in the bays
    L = line('shimanami')
    def sea(asset, m, lat, turn=0, **o):
        (a, c, _), (d, e, _) = L[m // 10 - 1], L[m // 10 + 1]; k = math.cos(math.radians(a)) * 111320; x, y = (e - c) * k, (d - a) * 111320; n = math.hypot(x, y); x, y = x / n, y / n; la, lo, _ = L[m // 10]
        return pinned(asset, round(la - x * lat / 111320, 6), round(lo + y * lat / k, 6), round((math.degrees(math.atan2(x, y)) + turn) % 360, 1), yAbs=0, **o)
    P += [sea('jp_naiko', 1600, 800, -70, scale=1.6), sea('jp_gyosenw', 1500, 560, 20, scale=1.3), sea('jp_tanka', 3900, 760, 80), sea('jp_ikesu', 4420, 130, 10), sea('jp_ikesu', 4560, 165, 10), sea('jp_gyosenw', 5900, 170, 200), sea('jp_naiko', 6560, 600, 60), sea('jp_ikesu', 9260, 150, 20), sea('jp_ikesu', 9400, 190, 20), sea('jp_gyosenw', 10300, 180, 160),
          sea('jp_tanka', 14700, 420, 30), sea('jp_ikesu', 15330, 120, 0), sea('jp_gyosenw', 15900, 220, 40), sea('jp_feri', 16900, 720, 30, scale=1.3)]
    P += [sea('jp_naiko', 18350, 560, -62, scale=1.7), sea('jp_gyosenw', 18250, 420, 15, scale=1.5), sea('jp_tanka', 19050, 820, 118, scale=1.8), sea('jp_feri', 19250, 500, -80, scale=1.6), sea('jp_naiko', 19700, -1000, 100, scale=1.8), sea('jp_feri', 20700, -640, -75, scale=1.6), sea('jp_tanka', 21000, -1050, 95, scale=1.8), sea('jp_gyosenw', 20800, -560, 40, scale=1.5), sea('jp_tanka', 20550, 620, -110, scale=1.6)]
    P += [sea('jp_uzu', m, l, q, scale=k) for m, l, q, k in ((18250, 680, 10, 3.4), (19000, 560, 60, 3), (19150, 1000, 20, 4.5), (20650, -800, 30, 3.6), (21000, -750, 80, 3), (19500, -1100, 0, 4), (20500, 600, 20, 2.6))]      # (the strait's overfalls, seen far down from the deck)
    P += [put('jp_chari', m, 'right', 9.5, clearM=4, unlessBuilt=3) for m in (90, 2730, 17430, 22700)] + [put('jp_jihan', m, sd, 6.6, unlessBuilt=2, clearM=2) for m, sd in ((110, 'left'), (3192, 'left'), (5118, 'left'), (9570, 'left'), (11064, 'left'), (14521, 'left'), (16275, 'left'), (22760, 'left'), (26100, 'left'), (27600, 'left'))]
    P += [put('jp_nobori', m, sd, 7.2, unlessBuilt=2) for m, sd in ((20, 'left'), (60, 'right'), (2740, 'left'), (FIN - 300, 'left'), (FIN - 240, 'right'), (FIN - 180, 'left'))] + [put('jp_hanami', m, sd, 12, clearM=4, unlessBuilt=3) for m, sd in ((160, 'left'), (260, 'right'), (5180, 'right'), (11640, 'left'), (14980, 'left'), (FIN - 360, 'right'))]
    P += [put('jp_yatai', m, sd, 8.6, unlessBuilt=2, clearM=3) for m, sd in ((36, 'right'), (FIN - 210, 'right'), (FIN - 150, 'left'), (FIN - 90, 'right'))] + [put('jp_todai', 6354, 'right', 13, clearM=8), put('jp_todai', 15772, 'right', 11, clearM=8)]
    P += [put('jp_teibo', round(m, 1), 'right', 7.4, unlessBuilt=3, lean=True) for a, b in ((10240, 10360), (10440, 10740), (14280, 14480), (15420, 15640), (15730, 16060)) for m in every(a, b, 6)]
    P += parked(R, [(m, sd) for m, sd in ((330, 'left'), (345, 'right'), (3244, 'right'), (5150, 'right'), (8900, 'left'), (9572, 'right'), (9800, 'right'), (11130, 'right'), (11406, 'left'), (12070, 'left'), (14520, 'right'), (22850, 'left'), (23900, 'right'), (24950, 'left'), (25500, 'right'), (25900, 'left'), (26350, 'left'), (26800, 'right'), (27200, 'left'))], kinds=('jp_kei', 'jp_kuruma'))
    S['placeTrim'] = True; S['placeLodM'] = [125, 600]
    S['life'].update(eagles=4, ravens=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 30, 'clear': {'fromDeg': 74, 'toDeg': 142, 'rM': 190, 'dipDeg': 1.5, 'buildM': 165, 'nearDeg': [86, 140]}, 'bearingDeg': 256, 'side': 'right', 'pushM': 8, 'liftM': 9, 'pitchDeg': 6, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 19000, 'camera': 'chase'}
    # [shimanami treatment, 24 Dec 2026] each part of the ride has a file of its own (tools/shimanami/<part>.py: apply(S, api)), the light last
    import shimanami as shima
    return shima.dress(S, dict(END=END, FIN=FIN, ROOT=I.ROOT, put=put, pinned=pinned, R=random.Random(810)))


# ====================================================================================== Kyoto
KINLANE = [[35.037535, 135.731365], [35.037735, 135.731165], [35.037934, 135.730966], [35.038134, 135.730766], [35.038334, 135.730566], [35.038534, 135.730366], [35.038734, 135.730166]]   # the line of sight from the road to the Golden Pavilion, kept open


def kyoto():
    END = 22720; FIN = END - 60
    R = random.Random(82); N = lambda la, lo: near('kyoto', la, lo)
    YAS, HEI, GIN, GOS, KIN_, RYO, NIN, HIR, BAM, TOG = N(35.00367, 135.7777)[0], N(35.0125, 135.78245)[0], N(35.0268, 135.794)[0], N(35.0293, 135.763)[0], N(35.0382, 135.7308)[0], N(35.0335, 135.7187)[0], N(35.0282, 135.71378)[0], N(35.0257, 135.6905)[0], N(35.0185, 135.6738)[0], N(35.0129, 135.6777)[0]
    T0, T1 = 22434, 22602
    S = base('kyoto', 'Kyoto', 'Kyoto, Japan',
             'The old capital from end to end in the week the cherries open. From the vermilion gates of Fushimi Inari up the east side by the pagoda and Gion, under the great torii, past Ginkaku-ji and the Imperial Park, round by the golden pavilion and Ninna-ji’s gate, then through the bamboo to the timber bridge at Arashiyama. Soft late-afternoon sun.', 8202,
             ['models/nippon/kyoto.json'])
    S['biome'] = 'forest'; S['osm'].update(corridorM=520, tileDeg=.008); S['places'].update(buildingsM=62, trimM=5.6, powerM=0, none=[[a, b, 24] for a, b in KINLANE] + [[35.0185, 135.6738, 60], [35.0180, 135.6745, 50], [35.0176, 135.6752, 46]])
    S['terrainBuild'].update(padM=6000, lakes=True, riverPools=[[35.0129, 135.6765, 32.1], [35.0285, 135.7712, 49.4]])
    S['sound'] = {'note': 'temple bells, a tram’s crossing bell, crows; bamboo creaking; the river at Arashiyama', 'base': {'woods': .25, 'open': .15}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 27, 'az': 246}, 'windowM': 5000, 'tune': {'exposure': 1.06, 'top': '#5f94d2', 'horizon': '#f0e2d2', 'sun': '#ffe6bf', 'hemiSky': '#fff1ee', 'hemiGround': '#b3a596'}}
    S['timeOfDay'] = 'midday'
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .07, 'warm': .2, 'lift': .02, 'sun': 1.12, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#86a052', 'meadow': '#93a85a', 'rock': '#9c9484', 'cliff': '#9c9078', 'water': '#4f7a78', 'shallowWater': '#7fa29a', 'forest': '#4a6a38', 'canopy': '#3f5f32', 'farTint': '#a3aeb8', 'farTintAmount': .34, 'village': '#a59c8e', 'villageAmount': .8, 'farmland': '#93a058', 'hay': '#a8a868', 'turfNeutral': .3}
    S['vegetation'] = spring([{'maxM': 90, 'mix': {'sakura': .2, 'kusu': .2, 'momiji': .2, 'akamatsu': .16, 'madake': .14, 'konara': .1}}, {'mix': {'konara': .3, 'sugi': .28, 'yamazakura': .2, 'akamatsu': .16, 'momiji': .06}}], {'sakura': .4, 'kusu': .16, 'momiji': .22, 'kuromatsu': .22},
                             {'konara': .4, 'yamazakura': .3, 'momiji': .3}, {'sugi': .6, 'akamatsu': .4}, cover=('shibakusa', 'shibakusa', 'sumire', 'hanabira', 'shibakusa'), offPaving=True, vergeDensity=.5, forestDensity=.75)
    S['vegetation']['windows'].update(at=[KIN_ + 60, HIR], atLengthM=160)
    S['suite'] = suite(.3, 'cherries and maples, pine and camphor in the temple gardens, cedar on the hills, timber bamboo at Arashiyama', .2, flowers=.015)
    S['vista'] = {'rock': {'ribs': .1, 'ledges': .2, 'scree': 0, 'cuts': .2}, 'meadow': {'mottle': .7}, 'forest': {'crowns': 1.0, 'boost': 1.5}, 'haze': {'strength': .5, 'rangeM': 7000, 'falloffM': 700, 'blue': .35}, 'ridgeInk': {'strength': .25, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 18, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 2200, 'fogFarM': 24000, 'airDensity': .0003, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late sun', 'clouds': 'Blossom cloud', 'rain': 'Spring rain'}}
    Z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.15, 'warm': .06, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [Z(0, 1500, surface='worn', tone=1.2, pavedM=5.8, centre=0), Z(1500, KIN_ + 100), Z(KIN_ + 100, BAM - 200, pavedM=6.4, centre=.9), Z(BAM - 200, N(35.0176, 135.6768)[0], surface='worn', tone=1.3, warm=.15, pavedM=4.2, centre=0, edges=False), Z(N(35.0176, 135.6768)[0], END, pavedM=6.6, centre=.8)]}
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['bridges'] = [{'fromM': 10595, 'toM': 10745, 'name': 'Kamo-Ōhashi', 'style': 'haunch'}, {'fromM': T0, 'toM': T1, 'name': 'Togetsukyō', 'style': 'haunch'}]; S['bridgeColors'] = {'structure': '#9a968d', 'rail': '#4b3b2d'}   # ([visual review, 21 Dec] slim dark rails on a grey deck, not thick brown slabs)
    S['groundMesh'].update(fineRoad=True)
    S['poles'] = {'side': 'left', 'spacingM': 38, 'lateralM': 5.9, 'toM': 2000}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 1900, 'preset': 'machiya'}, {'fromM': 1900, 'toM': YAS - 500, 'preset': 'toshi', 'maxFloors': 5, 'blades': .25, 'archetypes': {'block': .5, 'village': 1, 'cottage': .6}, 'roofs': {'flat': .5, 'tile': .5}, 'forms': {'flat': .5, 'gable': .5}}, {'fromM': YAS - 500, 'toM': HEI + 300, 'preset': 'machiya'},
                            {'fromM': HEI + 300, 'toM': KIN_ - 900, 'preset': 'toshi', 'maxFloors': 6, 'blades': .3, 'archetypes': {'block': .5, 'village': 1, 'cottage': .6}, 'roofs': {'flat': .5, 'tile': .5}, 'forms': {'flat': .5, 'gable': .5}}, {'fromM': KIN_ - 900, 'preset': 'machiya', 'walls': {'render': .7, 'boards': .3}}], reachM=2600, detailReachM=320, lowKeepM=140)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.8, 'frontM': 24, 'reachM': 700, 'streetsM': 38, 'maxGrade': .3, 'zones': [[0, KIN_ + 200], [NIN - 300, NIN + 900], [BAM + 700, END]], 'forecourts': []}
    pv = lambda a, b, r, c='#b0aa9c', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, **o}
    S['paving'] = [pv(0, 130, 18), pv(1480, YAS - 60, 12), pv(YAS - 60, YAS + 60, 20), pv(YAS + 60, 5520, 12), pv(5760, HEI - 120, 12), pv(HEI - 120, HEI + 120, 18), pv(HEI + 120, 15600, 12), pv(NIN - 50, NIN + 50, 14, '#c9c1ac'), pv(17200, 18760, 10), pv(19500, 21700, 10), pv(FIN - 200, END, 12)]
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 6, 'marginM': 25}}
    S['viewLanes'] = [{'lat': a, 'lon': b, 'widthM': 15} for a, b in KINLANE]
    S['treeRows'] = [row(60, 88, 7.4, 'right'), row(HEI - 420, HEI - 40, 7.8), row(HEI + 40, HEI + 420, 7.8), row(GIN - 900, GIN - 60, 7.6, 'right', ('sakura0', 'shidare0', 'sakura1')), row(GOS - 480, GOS + 520, 8.2, 'left', ('keyaki0', 'sakura0', 'sakura1'), 10), row(KIN_ - 800, KIN_ - 200, 7.6), row(RYO - 500, RYO + 60, 7.4, 'right'),
                     row(NIN + 60, NIN + 520, 7.4, 'left', ('sakura0', 'shidare1', 'sakura1')), row(HIR - 420, HIR + 420, 7.6, 'left'), row(BAM - 60, BAM + 420, 4.6, 'both', ('madake0', 'madake1'), 2.6, gap=.02), row(BAM - 60, BAM + 420, 7.4, 'both', ('madake1', 'madake0'), 3, gap=.04), row(BAM - 60, BAM + 420, 10.6, 'both', ('madake0', 'madake1'), 3.4, gap=.06), row(BAM + 760, TOG - 130, 6.8)]
    S['petals'] = petals((40, 300, .8), (YAS - 160, YAS + 120, .5), (HEI - 440, HEI + 440, .9), (GIN - 920, GIN + 40, .9), (GOS - 500, GOS + 540, .5), (KIN_ - 820, KIN_ - 160, .6), (RYO - 520, RYO + 80, .6), (NIN - 60, NIN + 560, .9), (HIR - 440, HIR + 440, .7), (BAM + 740, END, 1))
    S['raceDay'] = race(FIN, END, [(0, 160, .5, 2, .8, 'Fushimi Inari'), (YAS - 90, YAS + 90, .4, 2, .8, 'Gion'), (HEI - 90, HEI + 90, .4, 2, .8, 'Heian-jingū'), (NIN - 70, NIN + 90, .35, 2, .8, 'Ninna-ji'), (FIN - 560, FIN - 160, .9, 2, .92, 'Arashiyama'), (FIN - 160, END, 1.2, 2, .97, 'Togetsukyō')], ['京都 ♥', '古都', 'ARASHIYAMA', '桜'], 82, [JP] * 4 + [HANA, HANA])
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 150}, {'fromM': FIN - 420, 'toM': END}]
    S['boards'] = [info(60, '古都スプリント|Koto Classic', '嵐山まで 23 km'), town(140, '伏見稲荷|Fushimi Inari'), info(YAS - 420, '八坂の塔|Yasaka Pagoda'), info(YAS - 70, '祇園|Gion'), info(HEI - 160, '平安神宮|Heian-jingū'), info(GIN - 60, '銀閣寺|Ginkaku-ji'), info(GOS - 420, '京都御苑|Imperial Park'), info(KIN_ - 60, '金閣寺|Kinkaku-ji', side='left'), info(RYO - 60, '龍安寺|Ryōan-ji'), info(NIN - 90, '仁和寺|Ninna-ji'), info(HIR - 60, '広沢池|Hirosawa Pond'), info(BAM - 90, '竹林の小径|Bamboo Grove'), info(FIN - 420, '渡月橋|Togetsukyō')]
    P = S['place']
    P += [pinned('jp_romon', 34.96725, 135.77185, 270, clearM=14, boxM=[18, 14]), pinned('jp_goju', 34.99858, 135.77925, 270, clearM=16), pinned('jp_nishimon', 35.00370, 135.77762, 270, clearM=24, boxM=[34, 26]), put('jp_otorii', HEI, 'right', .1, facing='along', overRoad=True, clearM=8), pinned('jp_niomon', 35.02822, 135.71378, 180, clearM=20, boxM=[30, 18]),
          pinned('jp_kinkaku', 35.0390, 135.7299, 150, clearM=46, scale=1.4)]
    P += [put('jp_otorii', 74, 'right', .1, facing='along', overRoad=True, scale=.62, clearM=6)] + [put('jp_senbon', 86 + 6 * k, 'right', 11, facing='along', clearM=7) for k in range(7)]
    P += [put('jp_tsuiji', round(m, 1), 'left', 11.5, facing='along', rot=90, unlessBuilt=2) for m in every(GOS - 460, GOS + 500, 6)]
    P += [put('jp_takegaki', round(m, 1), sd, 3.5, facing='along', rot=90) for m in every(BAM - 50, BAM + 400, 6) for sd in ('left', 'right')]
    P += [put('jp_togetsu', round(m, 1), sd, 4.9, facing='along', rot=90, overRoad=True) for m in every(T0 + 3, T1, 6) for sd in ('left', 'right')]
    P += [put(k, m, sd, 13, clearM=6, unlessBuilt=5) for k, m, sd in (('jp_machi', 320, 'left'), ('jp_machib', 345, 'left'), ('jp_machic', 420, 'right'), ('jp_machi', 900, 'left'), ('jp_machib', YAS - 300, 'right'), ('jp_machi', YAS - 260, 'left'), ('jp_machic', YAS + 240, 'right'), ('jp_machib', YAS + 300, 'left'), ('jp_machi', NIN + 180, 'right'), ('jp_machic', BAM + 620, 'left'), ('jp_machi', BAM + 650, 'right'), ('jp_machib', BAM + 690, 'left'), ('jp_machi', BAM + 780, 'right'))]
    P += [put('jp_toro', m, sd, 6.8, unlessBuilt=1.5) for m, sd in ((20, 'left'), (YAS - 30, 'right'), (YAS + 30, 'right'), (HEI - 60, 'left'), (HEI - 60, 'right'), (HEI + 60, 'left'), (HEI + 60, 'right'), (NIN - 22, 'right'), (NIN + 22, 'right'), (KIN_ - 30, 'left'), (RYO, 'right'))]
    P += [put('jp_chochin', m, sd, 7.4, unlessBuilt=1.5) for m, sd in ((90, 'left'), (YAS - 120, 'left'), (YAS - 60, 'right'), (YAS + 80, 'left'), (FIN - 330, 'left'), (FIN - 300, 'right'), (FIN - 240, 'left'))] + [put('jp_chaya', m, sd, 8.6, unlessBuilt=2, clearM=3) for m, sd in ((130, 'left'), (HEI + 150, 'right'), (GIN - 300, 'right'), (RYO - 120, 'right'), (HIR + 60, 'right'), (FIN - 380, 'right'), (FIN - 270, 'left'))]
    P += [put('jp_jinrikisha', m, sd, 6.8, facing='along', unlessBuilt=1.5) for m, sd in ((YAS - 40, 'left'), (HEI - 110, 'right'), (BAM + 560, 'right'), (FIN - 350, 'left'))] + [put('jp_ema', m, sd, 7.6, unlessBuilt=2) for m, sd in ((36, 'left'), (YAS + 44, 'right'), (HEI + 90, 'left'))] + [put('jp_hanami', m, sd, 11.5, clearM=4, unlessBuilt=2.5) for m, sd in ((HEI - 250, 'left'), (HEI + 260, 'right'), (GOS - 200, 'left'), (NIN + 260, 'left'), (HIR - 160, 'left'), (HIR + 220, 'left'))]
    P += [put('jp_jihan', m, sd, 7, unlessBuilt=1.5) for m, sd in ((240, 'left'), (1700, 'right'), (3000, 'left'), (GIN - 520, 'left'), (GOS + 620, 'right'), (KIN_ + 130, 'right'), (NIN + 620, 'right'), (HIR + 500, 'right'))] + [put('jp_jizo', m, sd, 7.4, unlessBuilt=2, clearM=2) for m, sd in ((700, 'right'), (KIN_ + 420, 'left'), (HIR - 520, 'right'))]
    P += [put('jp_yakata', m, sd, l, facing='along', rot=90, y=.1, clearM=0) for m, sd, l in ((TOG - 10, 'right', 34), (TOG + 26, 'right', 52), (TOG + 40, 'left', 40))]
    P += [put('jp_randen', N(35.0282, 135.7122)[0] + 40, 'left', 16, facing='along', clearM=4, unlessBuilt=3)]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (520, 1100, 1650, 2300, 2900, 3500, 5200, 7200, 7900, 9600, 10400, 11800, 12600, 13300, 14200, 15100, KIN_ + 260, RYO + 260, NIN + 700, HIR + 700, 20600, 21000)], 5.6, ('jp_kei', 'jp_kuruma', 'jp_kei'))
    S['farCity'] = {'box': [135.665, 34.955, 135.805, 35.047], 'cellM': 92, 'clearM': 130, 'file': 'routes/scenes/kyoto-farcity.json', 'storeys': [2, 4], 'mansard': False, 'floorM': 12, 'maxBlocks': 10500, 'tiers': ['balanced', 'high'], 'lowBlocks': 1500, 'walls': ['#8a857c', '#a39c8e', '#c9c0ae', '#7a756e', '#b5ab98', '#938b80'],
                    'keepOut': [[35.0245, 135.7625, 560], [35.0393, 135.7300, 260], [35.0276, 135.6897, 260], [35.0300, 135.7137, 190], [35.0036, 135.7790, 110], [34.9672, 135.7735, 150], [35.0160, 135.7824, 170], [35.0129, 135.6776, 190]]}
    # [kyoto finish, 20 Dec 2026] the lanes of the old capital closed by its townhouses, the city between them from the map (cityBlocks), the late sun along the streets
    from old_town import old_town
    S.pop('buildingKit'); S['andenes']['zones'] = [[0, 15600], [NIN - 300, NIN + 900], [18500, 18760], [20620, 21480], [BAM + 700, END]]; S['vista']['haze'].update(strength=.28)
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'dusk': .4, 'streetLight': 0, 'reliefM': 34, 'chunkM': 520, 'sky': {'top': '#5488cc', 'horizon': '#ecdcc8'}, 'zones': [Q(0, 1900, 'kominka'), Q(1900, YAS - 500, 'koto'), Q(YAS - 500, HEI + 300, 'kominka'), Q(HEI + 300, KIN_ - 900, 'koto'), Q(KIN_ - 900, END + 1, 'kominka')],
                       'far': {'file': 'routes/scenes/kyoto-farcity.json', 'kind': 'kominka', 'storeys': [2, 3], 'floorM': 12, 'maxBlocks': 6000, 'tallM': 8}}
    S['cityBlocks']['infill'] = [{'fromM': 9050, 'toM': 9550, 'side': 'left', 'kind': 'koto'}, {'fromM': 11050, 'toM': 11550, 'side': 'right', 'kind': 'koto'}, {'fromM': 13050, 'toM': 13450, 'side': 'left', 'kind': 'kominka'}]   # ([route QC, 21 Dec] the map's empty plots between the shops of Kitaōji: filled)
    gates = [[34.96725, 135.77185, 12], [34.99858, 135.77925, 14], [35.0037, 135.77762, 22], [35.02822, 135.71378, 22], [35.0390, 135.7299, 40]]
    old_town(S, [(112, 1480), (4570, 4960), (7300, 7660), (7990, 8500), (13660, 14020), (14070, 15560), (16210, 16410), (17210, 17960), (18480, 18740), (20640, 20890), (21900, 22040), (22100, T0 - 24)], region='kyoto', seed=82, sun=(19, 244), baked='golden', colours={'top': '#5488cc', 'horizon': '#ecdcc8', 'sun': '#ffd8a6', 'hemiSky': '#f0ebe8', 'hemiGround': '#a89c88'}, hemiI=1.6, sunI=3.0, exposure=1.08, saturation=.98, air=.4, lines=True, bounce=.22, strings=False,
             busy=[(112, 160), (22100, T0)], open=gates, grade={'saturation': 1.02, 'contrast': .08, 'warm': .12, 'lift': .016, 'sun': 1.12, 'sky': 1.0})
    S['life'].update(eagles=1, ravens=7)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'bearingDeg': 332, 'side': 'right', 'pushM': 14, 'liftM': 10, 'pitchDeg': 1, 'clear': {'fromDeg': 96, 'toDeg': 178, 'rM': 120, 'dipDeg': 3, 'buildM': 80, 'nearDeg': [92, 182]}, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': HEI - 60, 'camera': 'chase'}
    return S


# ====================================================================================== Mount Fuji
def fuji():
    END = 26780; FIN = END - 60; GATE, K1, G1, G2, JUK, G3, G4, OKU, ONI = 3300, 6165, 9000, 11650, 13212, 15450, 19965, 24115, 24460
    GAL = ((25240, 25336), (26356, 26444))                       # the road's two avalanche galleries, as mapped
    # [deep polish, 18 Dec] the toll gate, the stations and the car parks stand at their mapped places (OpenStreetMap); the cone is seen from the road: sight(), below
    R = random.Random(83)
    S = base('fuji', 'Mount Fuji', 'Fujiyoshida, Yamanashi, Japan',
             'The sacred mountain by its own toll road. From the blossom and red pines of Fujiyoshida, dead straight at the cone, then long bends up through oak, larch and silver fir, twenty-seven kilometres and nearly fourteen hundred metres to the Fifth Station at the edge of the trees, the snow cone overhead and the cloud below. A cold, clear April dawn.', 8303,
             ['models/nippon/fuji.json'])
    S['osm'].update(corridorM=1000); S['places'].update(buildingsM=260); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'a shrine bell, bush warblers; higher up only wind in the firs; drums and shouting at the Fifth Station', 'base': {'woods': .4, 'open': .25}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 30, 'az': 112}, 'windowM': 6500, 'tune': {'exposure': 1.1, 'top': '#3f7fcf', 'horizon': '#c9d9ea', 'sun': '#fff4e8', 'hemiSky': '#fdf6f0', 'hemiGround': '#cbbfa6', 'hemiI': 1.7}}
    S['effects'] = {'canopyShade': {'strength': .75}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .05, 'lift': .015, 'sun': 1.14, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#839a52', 'meadow': '#93a45c', 'rock': '#6f625c', 'cliff': '#6b5d57', 'cutRock': '#5f524c', 'scree': '#7a6860', 'forest': '#62774a', 'canopy': '#3c5532', 'shrub': '#66783f', 'water': '#4f7f94', 'shallowWater': '#7fa5a8', 'hay': '#b3a870', 'farmland': '#93a058', 'village': '#a39a8c', 'villageAmount': .65, 'snow': '#f4f8ff', 'farTint': '#a3b2c6', 'farTintAmount': .34, 'alpineScree': .85}
    S['snowLineM'] = 2410; S['treelineM'] = 2340; S['packs'] = ['japan', 'alps', 'norge']
    V = S['vegetation'] = spring([{'maxM': 1080, 'mix': {'akamatsu': .5, 'sakura': .2, 'konara': .16, 'yamazakura': .14}}, {'maxM': 1620, 'mix': {'konara': .42, 'yamazakura': .16, 'akamatsu': .24, 'alarch': .18}}, {'maxM': 1980, 'mix': {'alarch': .36, 'afir': .28, 'konara': .14, 'bjork': .22}}, {'maxM': 2190, 'mix': {'afir': .4, 'aspruce': .16, 'alarch': .34, 'bjork': .1}}, {'mix': {'afir': .46, 'aspruce': .24, 'alarch': .22, 'bjork': .08}}],
                                 {'sakura': .6, 'akamatsu': .25, 'momiji': .15}, {'konara': .6, 'yamazakura': .4}, {'afir': .6, 'aspruce': .4}, cover=('shibakusa', 'kayakusa', 'shibakusa', 'sumire', 'sasa'), canopyM=15, forestDensity=.84, vergeDensity=.72)
    V['windows'].update(everyM=700, at=[K1, G1, 11800, JUK, 14600, 16200, 17200, 18300, G4, 21300, 22600, 23300, OKU, 24900, 25900], atLengthM=300)
    Zs = V['zones']; Zs['broadleafMaxM'] = 1620; Zs['alpine'] = {'alarch': .6, 'afir': .4}; Zs['crowns'] = {**CROWNS, 'alarch': [3, 4], 'afir': [2.8, 4], 'aspruce': [3, 4], 'bjork': [3, 4.5]}; Zs['roles'] = {**ROLES, 'moistShrub': ['tsutsuji', 'tsutsuji'], 'chute': ['tsutsuji', 'tsutsuji'], 'openPlant': ['shibakusa', 'shibakusa'], 'dryPlant': 'shibakusa', 'dryShrub': 'tsutsuji', 'creekShrub': 'tsutsuji', 'krummholz': ['pinmugo0', 'pinmugo1'], 'talus': ['iwa0', 'iwa1'], 'stone': 'iwa0'}; Zs['under'] = ['sasa', 'shibakusa', 'sasa', 'shibakusa']; Zs['grasses'] = {'east': [['shibakusa', .6], ['kayakusa', .75], ['sasa', 1]], 'valley': [['shibakusa', .6], ['kayakusa', .75], ['sasa', 1]], 'subalpine': [['shibakusa', .66], ['sasa', 1]], 'alpine': [['shibakusa', .7], ['sasa', 1]]}; Zs['swap'] = {**SWAP, 'shrub0': 'tsutsuji', 'sage': 'tsutsuji', 'beargrass': 'shibakusa', 'rock0': 'iwa0', 'rock1': 'iwa1'}
    # [second deep round, 18 Dec] the climb's woods, one after the other, each from its first metre to its last: what stands within 60 m of the road
    W = {'pine': (3900, 5950), 'glades': (5950, 8230), 'cypress': (8230, 10450), 'larch': (10450, 12980), 'mixed': (12980, 14080), 'birch': (14080, 16880), 'firs': (16880, 19560), 'lava': (19560, 22360), 'treeline': (22360, 24300)}
    Zs['stands'] = [{'fromM': W[k][0], 'toM': W[k][1], 'reachM': 60, 'share': 1, 'mix': mix} for k, mix in (('pine', {'akamatsu': 1}), ('glades', {'konara': .5, 'yamazakura': .5}), ('cypress', {'sugi': 1}), ('larch', {'alarch': 1}), ('mixed', {'konara': .6, 'afir': .4}), ('birch', {'bjork': 1}), ('firs', {'aspruce': .8, 'afir': .2}), ('lava', {'alarch': .75, 'bjork': .25}), ('treeline', {'afir': .7, 'alarch': .3}))]
    Zs['high'] = {'aboveM': 1708, 'overM': 12, 'cover': ['sasa', 'sasa', 'sasa', 'shibakusa']}                       # (bamboo grass from the birches up)
    V['coverBands'] = [{'maxM': 1270, 'cover': ['shibakusa'], 'keep': .55}, {'maxM': 1400, 'cover': ['shibakusa'], 'keep': 1}, {'maxM': 1508, 'cover': ['shibakusa'], 'keep': .25}, {'maxM': 1645, 'cover': ['shibakusa'], 'keep': .7}, {'maxM': 1862, 'cover': ['sasa'], 'keep': 1}, {'maxM': 2004, 'cover': ['sasa'], 'keep': .3}, {'cover': ['sasa'], 'keep': .6}]
    alp = json.load(open(os.path.join(I.SC, 'alpedhuez.json')))['suite']['trees']
    S['suite'] = suite(.2, 'red pine and cherry at the foot, oak and larch, then silver fir and spruce with white birches, to the treeline', .24, ('#8fa25a', '#a0ac66', '#7f9450', '#b3b274'), .04); S['suite']['trees'] = {**{k: v for k, v in alp.items() if k.startswith(('aspruce', 'afir', 'alarch', 'pinmugo'))}, **TREES, 'bjork0': 'bjork', 'bjork1': 'bjork'}
    S['vista'] = {'rock': {'ribs': .55, 'ledges': .1, 'scree': .8, 'cuts': .4}, 'snow': {'gullies': .9, 'ledges': .3, 'blanket': 1}, 'meadow': {'mottle': .9}, 'forest': {'crowns': 1.0, 'boost': 1.5}, 'haze': {'strength': .1, 'rangeM': 30000, 'falloffM': 1500, 'blue': .5}, 'ridgeInk': {'strength': .26, 'thresh': .22, 'startM': 600}, 'clouds': {'count': 12, 'minM': 7000, 'maxM': 18000, 'spanM': 800}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 110000, 'airDensity': .00004, 'airFalloff': .0011}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Clear, sea of cloud below', 'clouds': 'In the cloud', 'rain': 'Mountain rain'}, 'bankBaseM': 1330, 'bankTop': 130, 'bank': .85, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 130, 'fogInM': 900, 'fogMinM': 900, 'bankSky': True, 'bankBurnM': 3800}
    S['cloudSea'] = {'topM': 930, 'reliefM': 150, 'cover': 1, 'windMps': 4, 'windDeg': 80, 'lit': '#fff6ea', 'shade': '#93a6c6', 'rim': '#ffd8ae', 'power': .9, 'visibilityM': 90000, 'reachM': 90000, 'nearM': 5000}   # (the morning's cloud on the lakes and over Kōfu, from above)
    S['farLand'] = {'file': 'routes/scenes/fuji-far.json', 'nearM': 13000, 'holeM': 5000, 'visibilityM': 170000}
    Z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.15, 'warm': .04, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [Z(0, GATE, pavedM=6.8), Z(GATE, 14050, surface='worn', tone=1.18, pavedM=6.8), Z(14050, END, surface='worn', tone=1.2, pavedM=6.8, patches=.15)]}
    S['groundMesh'].update(easeM=[9, 32], fineRoad=True)
    S['verge']['markers']['climbs'] = [{'name': 'Fuji Subaru Line', 'fromM': 0, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 15000, 'toM': END - 300, 'density': .4}]; S['verge']['poles'] = [{'fromM': a, 'toM': b, 'spacingM': 40} for a, b in ((17000, GAL[0][0] - 15), (GAL[0][1] + 15, GAL[1][0] - 15), (GAL[1][1] + 15, END - 200))]
    S['mountainRoad'].update(guardwalls=[{'fromM': 6000, 'toM': FIN - 260, 'style': 'wbeam', 'dropM': 3.5, 'openAtBuildingsM': 14}], culverts={'fromM': 2000, 'toM': END - 300, 'minDepthM': 3, 'maxCount': 30}, chevrons={'fromM': 4000, 'chevronDeg': 60})
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 3400, 'preset': 'shima', 'roofs': {'tile': .6, 'seam': .4}, 'solar': .1}, {'fromM': 3400, 'preset': 'shima', 'roofs': {'seam': 1}, 'walls': {'render': .5, 'boards': .5}}], reachM=4200)
    S['andenes'] = {'fromM': 0, 'toM': 10, 'widthM': 1.5, 'frontM': 22, 'reachM': 500, 'streetsM': 30, 'zones': [], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 160, 'reachM': 17, 'color': '#b0aa9c', 'pattern': 'slab'}, {'fromM': GATE - 40, 'toM': GATE + 40, 'reachM': 15, 'color': '#8f8c88', 'pattern': 'plain'}, {'fromM': FIN - 260, 'toM': FIN - 40, 'reachM': 17, 'color': '#8a8682', 'pattern': 'plain'}, {'fromM': FIN - 40, 'toM': END, 'reachM': 74, 'color': '#8f8b86', 'pattern': 'plain'}]
    pad = lambda m, side, w, n: {'atM': m, 'side': 'right' if side == 'right' else 'inland', 'widthM': w, 'lengthM': n, 'style': 'asphalt'}
    S['lookouts'] = [pad(JUK, 'right', 13, 64), pad(G4, 'left', 17, 92), pad(OKU, 'left', 13, 72)]      # (three draw calls each, all along the route: only where there is a view)
    S['sites'] = [{'name': 'Gogōme', 'lat': 35.394276 + 3 / 111320, 'lon': 138.73261 + 52 / 90800, 'widthM': 106, 'lengthM': 126, 'angle': 0, 'levelM': 2299.9}]
    S['treeRows'] = [row(40, 190, 9.2), row(190, 440, 9.2, 'right'), row(440, 2400, 15.5, e=10)] + [row(a, b, l, sd, ('akamatsu0',), 10, gap=.12) for a, b in ((2700, GATE - 40), (GATE + 50, 4180)) for l, sd in ((9, 'right'), (19, 'left'))]
    S['viewLanes'] = [{'fromM': 440, 'toM': 2420, 'widthM': 13}] + sight('fuji', (35.3606, 138.7274), ((210, 2420), (2660, 3240), (3340, 3900), (4250, 5050), (5560, 6010), (6180, 6860)))
    S['treeRows'] += [row(W['cypress'][0], W['cypress'][1], 9.2, sp=('sugi0',), e=13, gap=.1)] + [{**row(W['larch'][0], W['larch'][1], 9.5, sp=('alarch0',), e=8.5, gap=.04), 'rows': 3, 'rowM': 7.5}]
    S['treeRows'] += [{**row(a, b, 9.5, sp=('aspruce0', 'aspruce0', 'afir0'), e=5.5, gap=.05), 'latToM': 30} for a, b in ((17140, 18180), (18380, 19520))]      # (the dark firs close in on the road, let it out once, and close again)
    F_ = clearings('fuji')
    S['viewLanes'] += [{'fromM': W['larch'][0], 'toM': W['larch'][1], 'widthM': 29}]                                  # (the plantation's rows stand in the wild wood's place)
    for m in range(W['glades'][0] + 60, W['glades'][1] - 40, 130): F_.glade(m, (-1, 1)[m // 130 % 2], 24, 21)        # the oak wood's sunlit glades, left and right in turn
    for m in range(W['cypress'][0] + 150, W['cypress'][1], 190): F_.glade(m, (-1, 1)[m // 190 % 2], 30, 17)         # (thinned here and there: shafts of light in the dark)
    for m in range(W['birch'][0] + 60, W['birch'][1], 110): F_.glade(m, (-1, 1)[m // 110 % 2], 34, 19)
    for m in range(W['lava'][0] + 700, W['lava'][1], 190): F_.glade(m, (-1, 1)[m // 190 % 2], 22, 19)
    # the openings: no tree between the road and the far view, over the cloud on the lakes or up at the snow
    for a, b, sd in ((9620, 9760, 1), (12560, 12760, 1), (13130, 13330, 1), (14520, 14690, 1), (16880, 17110, 1), (19560, 19760, 1), (19880, 20340, -1), (21170, 21330, -1), (22640, 22760, 1), (22990, 23230, -1), (23860, 23960, -1)): F_.fan(a, b, sd)
    F_.lots(S['lookouts']); S['viewLanes'] += F_.out
    S['petals'] = petals((0, 1560, .85), (1560, 2700, .4))
    S['raceDay'] = race(FIN, END, [(0, 170, .5, 2, .8, 'Fujiyoshida'), (FIN - 3000, FIN - 2600, .35, 2, .88, 'Okuniwa'), (FIN - 1900, GAL[0][0] - 20, .5, 2, .9, 'Okuniwa'), (FIN - 1000, GAL[1][0] - 16, .9, 2, .94, 'Gogōme'), (GAL[1][1] + 14, END, 1.3, 3, .98, 'Fuji Gogōme')],
                        ['富士山', 'FUJI ♥', '五合目', 'あと少し!', '日本一'], 83, [JP] * 5 + [HANA, HOSHI], kom=[(FIN - 70, '富士山五合目')])
    S['raceDay'].update(kmToGo=[20, 15, 10, 5, 4, 3, 2], paint=[{'fromM': a, 'toM': b, 'perKm': 26, 'words': .85} for a, b in ((20, 300), (14000, 14150), (FIN - 3000, FIN - 2500), (FIN - 1900, FIN - 100))])
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 150}, {'fromM': GAL[1][1] + 14, 'toM': END}]
    S['boards'] = [info(60, '富士登頂レース|Fuji Dawn Climb', '五合目まで 26.8 km', '標高差 1,375 m'), town(220, '富士吉田|Fujiyoshida'), info(GATE - 90, '富士スバルライン|Fuji Subaru Line', '料金所'), info(K1 - 60, '一合目下|Below the 1st Station', '1,291 m', side='left'), alt(G1, '一合目|1st Station', 1440), alt(G2 - 20, '二合目|2nd Station', 1596), info(JUK - 60, '樹海台|Jukaidai', '1,663 m'), alt(G3, '三合目|3rd Station', 1786),
                   alt(G4 - 75, '四合目 大沢|Ōsawa', 2020), info(OKU - 60, '奥庭|Okuniwa', '2,230 m', side='left'), info(ONI - 40, '御庭|Oniwa', '2,242 m', side='left'), alt(FIN - 120, '五合目|5th Station', 2305)]
    side = I.uphill('fuji', .5); opp = {'right': 'left', 'left': 'right'}; up = lambda m: side(m) or 'right'; dn = lambda m: opp[up(m)]; P = S['place']
    on = lambda asset, m, sd, l, **o: put(asset, m, sd, l, roadYM=.1, **o)                # (on a car park's pad, or off the ground: at the road's height)
    # the start: the great torii stands where the cone rises through it, from a hundred metres before to its foot
    P += [put('jp_fujitorii', 340, 'left', 16, facing='along', clearM=11, unlessBuilt=5), put('jp_ryokinjo', GATE, 'right', 0, facing='along', overRoad=True, clearM=17, roadYM=0)]
    # the Fifth Station: the row of shops and the shrine on the left of the square, the guest house on its right
    at5 = lambda asset, e, n, bearing, **o: pinned(asset, round(35.394276 + n / 111320, 6), round(138.73261 + e / 90800, 6), bearing, **o)
    P += [at5('jp_gogome', 76, 32, 218, clearM=44, boxM=[76, 24]), at5('jp_unjo', 74, -38, 328, clearM=44, boxM=[44, 20]), at5('jp_komitake', 20, 47, 186, clearM=40), at5('jp_fujitorii', 21, 33, 186, clearM=5, scale=.42), at5('jp_zansetsu', -12, -40, 190, clearM=24), at5('jp_zansetsu', 62, 112, 200, clearM=62), at5('jp_zansetsu', 150, -96, 300, clearM=48)]
    # the avalanche galleries, 8 m at a time along the road, and the way in
    for a, b in GAL:
        P += [put('jp_sekkaku', m + 4, 'right', 0, facing='along', rot=90, overRoad=True, lean=True, roadYM=0, clearM=15) for m in range(a, b, 8)] + [put('jp_sekkakuiri', a, 'right', 0, facing='along', rot=90, overRoad=True, roadYM=0, clearM=12)]
    # the car parks below the stations
    P += [put('jp_toire', K1 + 22, 'left', 13, clearM=10), on('jp_toire', JUK + 27, 'right', 12, clearM=12), on('jp_toire', OKU + 24, 'left', 12, clearM=8), on('jp_osawa', G4 + 30, 'left', 18.5, clearM=20)]
    P += [put('jp_shajo', m, sd, l, roadYM=.08, lean=True, clearM=3) for m, sd, l in ((JUK - 14, 'right', 14.6), (G4 - 30, 'left', 18.6), (OKU - 20, 'left', 14.6))]
    P += [on(R.choice(('jp_kei', 'jp_kuruma')), m, sd, l, rot=R.choice((0, 180)), clearM=2) for m, sd, l in ((JUK + 2, 'right', 13.2), (JUK + 7.2, 'right', 13.2), (JUK + 17.6, 'right', 13.2), (G4 - 13, 'left', 17.2), (G4 - 7.8, 'left', 17.2), (G4 + 2.6, 'left', 17.2), (OKU - 3, 'left', 13.2), (OKU + 7.4, 'left', 13.2))]
    # the empty stretches, one thing to find in each: shrines, mushroom logs, log stacks, check dams in the gullies, serows on the lava
    P += [put('jp_hokora', m, sd, 11, clearM=7, unlessBuilt=6) for m, sd in ((G1 + 60, 'right'), (13705, 'left'))]
    P += [put('jp_fuketsu', 5520, 'right', 16, rot=38, clearM=14, unlessBuilt=8), put('jp_fuketsu', 7300, 'left', 16, rot=-38, clearM=14, unlessBuilt=8)]
    P += [put('jp_dobajo', m, 'right', 15, rot=14, clearM=15, unlessBuilt=9) for m in (8265, 11385, 12270)]
    P += [put('jp_sawa', m, 'left', 11, clearM=9, unlessBuilt=7) for m in (9950, 11690, 16430, 17590, 22250)]
    P += [put('jp_tozan', m, sd, 8.8, clearM=7, unlessBuilt=6) for m, sd in ((12040, 'left'), (15320, 'right'), (23480, 'right'))]
    P += [put('jp_kokekabe', m, sd, 6.6, clearM=9, lean=True, unlessBuilt=6) for a, n, sd in ((9440, 4, 'left'), (14730, 3, 'right'), (17690, 4, 'left'), (19090, 4, 'left')) for m in range(a, a + 14 * n, 14)]
    P += [put('jp_kamoshika', m, up(m), l, clearM=8, unlessBuilt=5, rot=r, y=.3) for m, l, r in ((10040, 11, 40), (16640, 10.5, -35), (21240, 11, 40), (23180, 10.5, -35))]
    inside = lambda m, pad=12: any(a - pad < m < b + pad for a, b in GAL) or any(abs(m - v['atM']) < v['lengthM'] / 2 + pad for v in S['lookouts'])
    taken = [(q['atM'], q['side']) for q in P if q.get('atM') and q.get('clearM', 0) >= 4]; room = lambda m, sd: not inside(m) and not any(abs(m - t) < 17 and sd == u for t, u in taken)
    for m in range(1620, 7400, 85):                                                        # the old lava flow the pines grow on
        sd = R.choice(('left', 'right'))
        if R.random() < .4 and not W['pine'][0] < m < W['pine'][1] and room(m, sd) and abs(m - GATE) > 60: P.append(put('jp_kokeiwa', m, sd, round(R.uniform(10, 15), 1), rot=R.choice((0, 180)) + R.randrange(-25, 26, 5), y=-.15, clearM=4, unlessBuilt=6, scale=round(R.uniform(.75, 1.25), 2)))
    for m in range(W['pine'][0] + 20, W['pine'][1], 27):                                   # …and where it lies open: humps of mossy lava close on both sides
        for sd in ('left', 'right'):
            if R.random() < .8 and room(m, sd) and not (sd == 'right' and 5425 < m < 5540): P.append(put('jp_kokeiwa', m + R.randrange(-5, 6), sd, round(R.uniform(11.5, 19), 1), rot=R.choice((0, 180)) + R.randrange(-30, 31, 5), y=-.25, clearM=3, unlessBuilt=7, scale=round(R.uniform(1.25, 2.1), 2)))
    for m in range(W['firs'][0] + 40, W['treeline'][1], 105):                              # dead firs, silver among the dark ones
        sd = R.choice(('left', 'right'))
        if room(m, sd) and not any(a - 30 < m < b + 10 for a, b in ((19560, 20340), (22990, 23230))): P.append(put('jp_tachigare', m, sd, round(R.uniform(13, 18), 1), rot=R.randrange(-30, 31, 10), clearM=6, unlessBuilt=6, scale=round(R.uniform(.85, 1.15), 2)))
    for m in range(9600, FIN - 400, 90):
        if R.random() < .14 + .32 * (m - 9600) / 17000 and room(m, up(m)): P.append(put('jp_yogan', m, up(m), round(R.uniform(11, 17), 1), rot=R.randrange(0, 360, 20), y=-.1, clearM=4, unlessBuilt=6, scale=round(R.uniform(.6, 1.3), 2)))
    for m in range(17400, FIN - 60, 46):                                                   # what April has left of the snow, thicker as the road climbs
        if R.random() < .16 + .55 * (m - 17400) / 9300 and room(m, up(m)): P.append(put('jp_zansetsu', m, up(m), round(R.uniform(7.2, 10.5), 1), rot=R.choice((0, 180)), lean=True, y=-.3, clearM=3, unlessBuilt=3, scale=round(R.uniform(.7, 1.35), 2)))
    P += [put('jp_toro', m, sd, 7, unlessBuilt=2) for m in (120, 180) for sd in ('left', 'right')] + [put('jp_nobori', m, sd, 7.2, unlessBuilt=2) for m, sd in ((30, 'left'), (80, 'right'), (GATE - 45, 'left'))] + [put('jp_hanami', m, sd, 12, clearM=4, unlessBuilt=3) for m, sd in ((420, 'right'), (640, 'right'), (900, 'left'), (1250, 'right'))]
    P += [put('jp_chochin', m, sd, 7.6, unlessBuilt=2) for m, sd in ((60, 'right'), (140, 'left'))] + [put('jp_yatai', m, sd, 9, unlessBuilt=2, clearM=3) for m, sd in ((100, 'left'), (150, 'right'))] + [put('jp_jihan', m, sd, 7.6, unlessBuilt=2) for m, sd in ((200, 'right'), (1400, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (500, 780, 1100, 1700, 2200, 3000)], kinds=('jp_kei', 'jp_kuruma'))
    S['life'].update(eagles=3, ravens=6)
    S['placeTrim'] = True; S['placeLodM'] = [80, 280]
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 186, 'side': 'right', 'pushM': 12, 'liftM': 18, 'pitchDeg': 9, 'clear': {'fromDeg': 20, 'toDeg': 86, 'rM': 340, 'dipDeg': -9}, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 24600, 'camera': 'chase'}
    return S


# ====================================================================================== Tokyo
def spot(rid, m, lat, ahead=0):
    """(lat, lon, the way's bearing) of a point `lat` m to the right of the road (left: minus), `ahead` m on from metre m."""
    L = line(rid); i = min(len(L) - 3, max(2, int(m // 10))); (a, b, _), (c, d, _) = L[i - 2], L[i + 2]; la, lo, _ = L[i]; k = math.cos(math.radians(la)) * 111320; dx, dy = (d - b) * k, (c - a) * 111320; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n; ahead += m % 10
    return round(la + (dy * ahead - dx * lat) / 111320, 6), round(lo + (dx * ahead + dy * lat) / k, 6), round(math.degrees(math.atan2(dx, dy)) % 360, 1)


# Tokyo on an April evening: navy, charcoal, beige and white; office suits, spring coats, school blazers; black and dark brown hair
TOKYO_LOOK = {'hairs': [0, 0, 0, 0, 1, 1, 2], 'skin': ['#f3cfa9', '#efc79c', '#e6b98c', '#f6d8b8', '#dcab7c', '#f1c99f', '#c68642'], 'jackets': .42, 'sleeves': .8, 'skirts': .22, 'caps': .06, 'packs': .12,
              'shirts': ['#2c3b60', '#4a505a', '#e9e6de', '#c9b697', '#4a5566', '#8f9aa8', '#f2efe8', '#7a2f36', '#3f5a6b', '#b9a88c', '#d9c3c0', '#e4ded2', '#5f6b52', '#a9b7c6', '#1b1d21', '#d7d2c6'],
              'pants': ['#23262c', '#2c3446', '#3c3f45', '#1b1d21', '#6b6252', '#4a5060', '#8b8069'], 'shorts': ['#2c3446', '#8b8069', '#3c3f45'], 'skirtCols': ['#23262c', '#2c3446', '#6b5a4c', '#7a3f46', '#8b8069', '#4a5566']}


def tokyo():
    """[tokyo marquee, 19 Dec 2026] just after sunset: the city from the map's own outlines (cityBlocks), the avenues' real lanes (avenue), the game's people on the pavements
    (streetPeople), grown cherries and ginkgo. Placed models only where a thing is one of a kind: the station, the gates and turrets, the moat walls, the railway."""
    END = 7470; FIN = 60
    N = lambda la, lo: near('tokyo', la, lo)
    KAJ, EKI, EKE, HIB, OTE, TAK, CHI, HAN, MIY, SAK, NIJ, HBC, SUK, G4 = (N(*q)[0] for q in ((35.67627, 139.76981), (35.67975, 139.76566), (35.6826, 139.7651), (35.6858, 139.7634), (35.6868, 139.7616), (35.69077, 139.7572), (35.6888, 139.7500), (35.6848, 139.7443), (35.6790, 139.7470), (35.67735, 139.7525), (35.6773, 139.7548), (35.6746, 139.7602), (35.6732, 139.7627), (35.67131, 139.76504)))
    S = base('tokyo', 'Tokyo', 'Tokyo, Japan',
             'The last stage: four laps just after sunset. Up Ginza under its lit signs, past the red-brick station and through an old town on festival night, round the moats and stone walls of the Imperial Palace with the cherries of Chidorigafuchi hanging over the water, down the hill to Sakuradamon and back through a bamboo grove to Ginza, the clock gate and the line.', 8404,
             ['models/nippon/tokyo.json', 'models/nippon/machi.json'])
    S['biome'] = 'forest'; S['osm'].update(corridorM=560, tileDeg=.006); S['places'].update(buildingsM=230, trimM=11.8, powerM=0)
    S['terrainBuild'].update(padM=5000, lakes=True, minLakeHa=.4)
    S['sound'] = {'note': 'a crossing’s chirp, trains over the viaduct, a band on Ginza; frogs in the moat; the crowd each lap', 'base': {'woods': .12, 'open': .2}}
    TOP, HOR = '#234f96', '#e9bd98'
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 9, 'az': 262}, 'windowM': 5000, 'tune': {'elev': 46, 'az': 238, 'top': TOP, 'horizon': HOR, 'sun': '#ffd2b0', 'hemiSky': '#cdd3d2', 'hemiGround': '#b8a58f', 'hemiI': 1.24, 'sunI': .35, 'exposure': 1.08}, 'wet': {'hemi': .85, 'exposure': .97, 'top': '#26324c', 'horizon': '#7d7f97', 'sky': '#aab6d0', 'ground': '#6f6a70'}}   # (tune's elev and az: the sun has set — no disc over the moat)
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .35, 'lift': .01, 'sun': 1.0, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#6f8f4c', 'meadow': '#789852', 'rock': '#8f8a80', 'cliff': '#8f877a', 'water': '#2b4f78', 'shallowWater': '#4a6f8f', 'forest': '#4f6a3c', 'canopy': '#456034', 'farTint': '#8f93b4', 'farTintAmount': .3, 'village': '#8d8a86', 'villageAmount': .9, 'farmland': '#7f8c58', 'hay': '#7f8c58', 'turfNeutral': .3}
    S['vegetation'] = spring([{'mix': {'kusu': .36, 'kuromatsu': .34, 'keyaki': .3}}], {'keyaki': .4, 'kusu': .3, 'kuromatsu': .3}, {'keyaki': .55, 'kusu': .45}, {'kuromatsu': 1}, cover=('shibakusa', 'shibakusa', 'shibakusa'), offPaving=True, vergeDensity=.35, forestDensity=.7)
    Z9 = S['vegetation']['zones']; Z9['swap'] = {**SWAP, 'lupine': 'shibakusa', **{k: 'shibakusa' for k in ('alpineflowers', 'paintbrush', 'glacierlily')}, 'sage': 'shibakusa', 'fern': 'shibakusa', 'beargrass': 'shibakusa'}; Z9['roles'] = {**ROLES, 'fireweed': 'shibakusa'}; Z9['grasses'] = {k: [['shibakusa', 1]] for k in Z9['grasses']}; Z9['under'] = ['shibakusa', 'tsubaki', 'tsutsuji']      # (a city's lawns: mown grass, azalea and camellia; no field flowers)
    S['suite'] = suite(.25, 'the moats’ cherries and black pines, zelkova and camphor', 0, tint=('#6f8f4c', '#789852', '#648444', '#83a35a'), flowers=0); S['suite']['trees'] = {**S['suite']['trees'], 'icho0': 'icho'}
    S['vista'] = {'rock': {'ribs': 0, 'ledges': 0, 'scree': 0, 'cuts': 0}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .8, 'boost': 1.2}, 'haze': {'strength': .42, 'rangeM': 7000, 'falloffM': 500, 'blue': .5}, 'ridgeInk': {'strength': .15, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 14, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 1200, 'fogFarM': 13000, 'airDensity': .0002, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'After sunset', 'clouds': 'Low cloud, city glow', 'rain': 'Neon in the rain'}}
    S['groundMesh'] = {'fineCells': 32, 'easeM': [8, 17]}
    # the corners, and the streets that go on from them (where the real street does)
    CORNERS = [(325, 70, 60), (790, 45, 0), (1180, 60, 0), (1465, 60, 70), (1675, 0, 70), (2060, 80, 70), (2235, 0, 60), (4035, 60, 0), (7095, 90, 90)]
    edge = lambda a, b, **o: {'fromM': a, 'toM': b, 'edges': False, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'tint': [1.5, 1.56, 1.3], 'zones': sorted([{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.35, 'warm': 0, 'edges': False}] + [edge(m - 30, m + 30, centre=0, surface='fresh', tone=1.35, warm=0) for m, _, _ in CORNERS], key=lambda z: z['fromM'])}
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['placeGlow'] = .95; S['placeLodM'] = [110, 4000]; S['streetFurniture'] = False
    av = lambda a, b, l, r, wl=4.2, wr=4.2, by='street', **o: {'fromM': a, 'toM': b, 'left': l, 'right': r, 'walkL': wl, 'walkR': wr, 'beyond': by, **o}
    S['avenue'] = {'asphalt': '#8d918a', 'walk': '#a9a39a', 'kerb': '#b9b5ac', 'stone': '#b5a999', 'stretches': [
        av(0, 325, 7.4, 7.4), av(325, 790, 8, 8, 4.4, 4.4), av(790, 1180, 7.6, 7.6, 4, 3.6), av(1180, 1465, 7.6, 11, 4.4, 5, beyondR='stone'), av(1465, 1675, 7.6, 7.6),
        av(1675, 2060, 7.6, 7.6, 4, 4.2, 'stone'), av(2060, 2235, 7.6, 7.6), av(2235, 3000, 7.2, 8, 3.1, 4.4, beyondL='none'),
        av(3000, 3290, 3.6, 3.6, 3, 2.6, 'none'), av(3290, 4000, 3.6, 3.6, 3, 3, 'none'), av(4000, 4035, 3.6, 3.6, 3, 3, 'none'), av(4035, 4068, 6.2, 8, 3, 4, 'none', beyondR='stone'), av(4068, 4960, 6.2, 8, 3, 4, 'none', beyondR='lawn'), av(4960, 5480, 6.2, 7.4, 3, 4, 'none', beyondR='lawn'),
        av(5480, 5900, 6.6, 8, 3.2, 4.2, 'none', beyondR='lawn'), av(5900, 6100, 6.6, 8, 3.2, 4.2, 'none', beyondR='lawn'), av(6100, 6500, 6.8, 8, 3.2, 4.2, 'none', beyondR='lawn'), av(6500, 7095, 7.4, 7.4), av(7095, END, 7.4, 7.4)],
        'junctions': [{'atM': m, 'ahead': a, 'back': b, 'r': 18} for m, a, b in CORNERS], 'lawns': [{'fromM': 1222, 'toM': 1290, 'side': 'right', 'lat': [21, 40]}, {'fromM': 1345, 'toM': 1425, 'side': 'right', 'lat': [21, 40]}], 'banks': [{'fromM': 3560, 'toM': 4030, 'side': 'right', 'from': 40, 'y': 19.4}], 'scramble': 7095, 'crossings': [140, 225, 466, 640, 984, 1330, 1580, 1852, 1966, 2492, 2650, 2862, 4480, 5520, 5830, 6070, 6474, 6650, 6856, 6970, 7290]}
    # two places where the red tower stands clear over the roofs, as it does down the real avenues (what is between stays under the line)
    SIGHTS = [{'atM': m, 'lat': 35.65858, 'lon': 139.74543, 'halfDeg': 2.2, 'underDeg': 2.6} for m in (4180, 4300, 4420, 4540, 4640)]; KOKY = 34
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'dusk': 1, 'streetLight': 1,
                       # the palace stands in its trees: low halls under copper roofs; Hibiya Park has pavilions, not towers (the second review, A2, A3)
                       'areas': [{'kind': 'palace', 'maxM': 10, 'pts': [[35.6903, 139.7565], [35.6893, 139.7601], [35.6868, 139.7609], [35.6858, 139.7609], [35.6823, 139.7601], [35.6790, 139.7590], [35.6775, 139.7532], [35.6785, 139.7500], [35.6812, 139.7468], [35.6845, 139.7450], [35.6878, 139.7462], [35.6890, 139.7505], [35.6906, 139.7525]]},
                                 {'kind': 'small', 'drop': True, 'pts': [[35.6803, 139.7645], [35.6806, 139.7667], [35.6826, 139.7667], [35.68285, 139.7651], [35.6818, 139.7649]]},
                                 {'kind': 'pavilion', 'maxM': 8, 'pts': [[35.6766, 139.7561], [35.6752, 139.7589], [35.6744, 139.7595], [35.6718, 139.7583], [35.6711, 139.7555], [35.6737, 139.7543], [35.6757, 139.7549]]}],
                       'sights': SIGHTS, 'chunkM': 280, 'sky': {'top': TOP, 'horizon': HOR}, 'zones': [Q(0, 325, 'ginza'), Q(325, 790, 'hibiya', minM=32, maxM=66), Q(1600, 1800, 'government', side='left', minM=4, maxM=7), Q(790, 2235, 'marunouchi'), Q(2235, 3000, 'government', side='left'), Q(2235, 3000, 'marunouchi', minM=50, maxM=130), Q(3000, 4035, 'government', minM=10, maxM=26),
                       Q(4035, 4960, 'small', side='left'), Q(4035, 4960, 'quarter', minM=20, maxM=44), Q(4960, 6100, 'small', side='left'), Q(4960, 6100, 'government', minM=24, maxM=60), Q(6100, 6790, 'hibiya'), Q(6950, 7095, 'ginza', side='left', minM=22, maxM=27), Q(6790, 7470, 'ginza')],
                       'infill': [{'fromM': a, 'toM': b, 'side': sd, 'lat': l, 'kind': k} for a, b, sd, l, k in ((360, 770, 'left', 13.2, 'pencil'), (360, 770, 'right', 13.2, 'pencil'), (6510, 7070, 'left', 12.4, 'ginza'), (6510, 7070, 'right', 12.4, 'ginza'), (7120, 7465, 'right', 12.4, 'ginza'), (7120, 7465, 'left', 12.4, 'ginza'), (5, 300, 'left', 12.4, 'ginza'), (5, 300, 'right', 12.4, 'ginza'))],
                       # Ginza 4-chōme's four corners, as they look from the crossing (no maker's name on any): the clock store, the round glass tower, the lattice cube, the department store
                       'special': [{'lat': 35.671555, 'lon': 139.765042, 'r': 6, 'h': 28, 'style': 'ginza', 'type': 2, 'wall': '#d9ccb4', 'trim': '#6b5f4e', 'shop': 1, 'gh': 5.6}, {'lat': 35.671174, 'lon': 139.764644, 'r': 6, 'h': 48, 'style': 'ginza', 'type': 1, 'wall': '#c9d4da', 'shop': 1, 'signs': True},
                                   {'lat': 35.670721, 'lon': 139.764969, 'r': 8, 'h': 56, 'style': 'ginza', 'type': 5, 'wall': '#f2f0ec', 'shop': 1, 'gh': 6}, {'lat': 35.671182, 'lon': 139.765776, 'r': 12, 'h': 48, 'style': 'ginza', 'type': 4, 'wall': '#d6cdbd', 'shop': 1, 'gh': 6}],
                       'landmarks': [{'kind': 'clocktower', 'lat': 35.671545, 'lon': 139.765042, 'y': 28, 'rot': 45, 'scale': 1.3}, {'kind': 'arches'}, {'kind': 'station', 'lat': 35.681237, 'lon': 139.765975, 'rot': -107, 'L': 318}],
                       'far': {'file': 'routes/scenes/tokyo-farcity.json', 'storeys': [5, 17], 'floorM': 2, 'maxBlocks': 5600}}
    # [second pass] what stands in the street (tools/blender/nippon/tokyo_street.py; js/world/toolbox/city/tokyo-street.js)
    z = lambda a, b, st, **o: {'fromM': a, 'toM': b, 'set': st, **o}; it = lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}
    S['company'] = 5
    S['sakura'] = {'uplight': .58, 'rows': [{'fromM': 2965, 'toM': 3280, 'side': 'left', 'lateralM': 8.7, 'everyM': 12, 'scale': 1.18}, {'fromM': 2965, 'toM': 3290, 'side': 'right', 'lateralM': 8.3, 'everyM': 12, 'scale': 1.18}, {'fromM': 3292, 'toM': 4025, 'side': 'left', 'lateralM': 8.9, 'everyM': 10, 'scale': 1.2}, {'fromM': 3292, 'toM': 3545, 'side': 'right', 'lateralM': 8.7, 'everyM': 10.4, 'scale': 1.2},
                             {'fromM': 3556, 'toM': 4020, 'side': 'right', 'lateralM': 8.5, 'everyM': 14.5, 'scale': 1.2}, {'fromM': 3310, 'toM': 3990, 'side': 'left', 'lateralM': 18.5, 'everyM': 13, 'jitterM': 4}, {'fromM': 3315, 'toM': 3530, 'side': 'right', 'lateralM': 18.5, 'everyM': 13, 'jitterM': 4}],
                   'carpet': [{'fromM': 2950, 'toM': 4035}], 'rafts': [{'fromM': 3545, 'toM': 4025, 'side': 'right', 'lat': [10, 60], 'y': 19.4}]}
    S['street'] = {
        'escort': 52,
        'zones': [z(0, 325, 'ginza'), z(345, 560, 'shops'), z(560, 780, 'bars'), z(800, 900, 'bars', side='right'), z(800, 1170, 'shops', side='left'), z(900, 1170, 'office', side='right'), z(1195, 1455, 'office', side='left'), z(1195, 1455, 'office', side='right', sparse=1.6), z(1480, 2225, 'office'), z(2250, 2990, 'office', side='right'), z(2250, 3000, 'moat', side='left'),
                  z(3010, 4020, 'hanami'), z(4050, 4950, 'park', side='right', sparse=1.3), z(4050, 5780, 'moat', side='left'), z(4960, 5480, 'ministry', side='right'), z(5500, 6090, 'ministry', side='right'), z(5800, 6490, 'moat', side='left'), z(6105, 6490, 'park', side='right', sparse=.7), z(6510, 6790, 'office'), z(6790, 7080, 'ginza'), z(7110, END, 'ginza')],
        'lamps': [z(0, 325, '', kind='gaslamp', everyM=24), z(345, 2990, '', everyM=33), z(3000, 4030, '', kind='gaslamp', everyM=32), z(4050, 5800, '', everyM=38), z(5800, 6500, '', kind='gaslamp', everyM=30), z(6510, 6790, '', everyM=33), z(6790, END, '', kind='gaslamp', everyM=24)],
        'every': [z(3000, 3540, '', asset='bonbori', side='left', lat=6.3, everyM=14), z(3000, 3540, '', asset='bonbori', side='right', lat=6.0, everyM=14), z(3650, 4010, '', asset='bonbori', side='left', lat=6.3, everyM=10), z(3650, 4010, '', asset='bonbori', side='right', lat=6.2, everyM=10), *[z(a, b, '', asset='chochinretsu', side=sd, lat=7.4, everyM=9.1, r=.1, inCrowd=True) for a, b in ((3556, 3650),) for sd in ('left', 'right')],
                  z(3310, 3985, '', asset='hanami', side='left', lat=11.5, spread=3.5, everyM=12, flatM=1.6, turn=60, r=2), z(3315, 3530, '', asset='hanami', side='right', lat=11.5, spread=9, everyM=10, flatM=1.6, turn=60, r=2), z(3000, 4010, '', asset='uplight', lat=7.5, everyM=10, r=.2, turn=40, rot=180)],
        'cars': [z(345, 1160, '', gapM=44), z(1215, 1440, '', side='right', rank=True), z(1490, 2990, '', gapM=60), z(4060, 6090, '', gapM=95), z(6110, 6990, '', gapM=70)],
        'fences': [z(3296, 3550, '', side='left', asset='takegaki', back=.1), z(3296, 3545, '', side='right', asset='takegaki', back=.1), z(3560, 3990, '', side='left', asset='takegaki', back=.1), z(4060, 4470, '', side='right', hedge=True, gates=[4260]), z(4500, 4950, '', side='right', asset='ikegaki', back=.5), z(4970, 5460, '', side='right', hedge=True, gates=[5180]), z(5510, 6080, '', side='right', hedge=True, gates=[5640, 5940]), z(6110, 6490, '', side='right', asset='ikegaki', back=1.8)],
        'items': [*[it('chika', m, sd, back=2.1, face='along', rot=r) for m, sd, r in ((262, 'right', 0), (1112, 'left', 0), (1408, 'left', 180), (1800, 'right', 0), (2330, 'right', 0), (4140, 'right', 180), (6040, 'right', 0), (6600, 'left', 0), (7040, 'right', 180), (7168, 'left', 0))],
                  *[it('busstop', m, sd, back=2.2) for m, sd in ((610, 'left'), (1010, 'left'), (1372, 'left'), (1930, 'right'), (2560, 'right'), (4400, 'right'), (5060, 'right'), (5750, 'right'), (6260, 'right'), (6700, 'left'))],
                  *[it('koban', m, sd, back=3) for m, sd in ((812, 'left'), (4085, 'right'), (6128, 'right'))], *[it('annai', m, sd, back=1.3) for m, sd in ((300, 'left'), (1215, 'right'), (2110, 'left'), (3330, 'right'), (5900, 'left'), (6480, 'right'))],
                  it('funsui', 6330, 'right', back=26, r=10, up=0), *[it('post', m, sd, back=.9) for m, sd in ((205, 'left'), (530, 'right'), (1040, 'left'), (1560, 'right'), (2420, 'right'), (6560, 'right'), (7190, 'right'))],
                  *[it('toro', m, 'left', back=2.2) for m in range(3350, 4000, 80)], it('meihi', 3548, 'right', back=2.4, r=3), it('boathouse', 3733, 'right', lat=19, rot=180, y=20.0, r=8), *[it('demise', m, sd, lat=10.6, r=2.2) for m, sd in ((3566, 'left'), (3578, 'left'), (3590, 'left'), (3602, 'left'), (3614, 'left'), (3470, 'right'), (3482, 'right'))],
                  *[it(b, m, 'right', lat=l, rot=q, y=19.46, r=2) for b, m, l, q in (('kobune', 3650, 34, 20), ('kobune2', 3672, 62, 100), ('kobune', 3745, 40, -30), ('kobune2', 3768, 33, 60), ('kobune', 3790, 74, 10), ('kobune', 3815, 45, 130), ('kobune2', 3850, 49, 75), ('kobune', 3905, 47, -50), ('kobune2', 3925, 38, 15), ('kobune', 3960, 50, 160), ('kobune2', 3610, 55, 40))], *[it('cones', m, sd, lat=8.2) for m, sd in ((1160, 'right'), (2240, 'left'), (4055, 'left'), (6505, 'right'))], it('teamcar', 1020, 'right', lat=6.4, face='along', paint='#c9302a'), it('teamcar', 6236, 'right', lat=6.8, face='along', paint='#f4f4f0'), it('teamcar', 4085, 'left', lat=5, face='along', paint='#1d5fa8')]}
    S['streetPeople'] = {'seed': 84, 'look': TOKYO_LOOK, 'zones': [{'fromM': a, 'toM': b, 'per100': n, 'walk': w, **o} for a, b, n, w, o in ((300, 1150, 11, [1.7, 3.9], {}), (1190, 1460, 12, [1.7, 4.2], {}), (1460, 2240, 9, [1.7, 3.9], {}), (2240, 3000, 7, [1.7, 4], {'side': 'right'}), (2240, 3000, 3, [1.6, 2.6], {'side': 'left', 'jog': 1.6}),
                         (3000, 4030, 9, [1.4, 2.4], {'jog': .5}), (4040, 5900, 4, [1.7, 3.6], {'side': 'right'}), (4040, 6500, 3, [1.6, 2.6], {'side': 'left', 'jog': 2}), (5900, 6500, 5, [1.7, 3.8], {'side': 'right'}), (6500, 7000, 13, [1.7, 3.9], {}), (300, 320, 5, [1.7, 3.8], {}))]}
    pv = lambda a, b, r, c='#b5a999', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, 'cellM': 5, **o}
    S['paving'] = [pv(0, 760, 46, '#8d8b88', 'plain'), pv(760, 1180, 46, '#8d8b88', 'plain'), pv(1180, 1470, 100, '#c2b7a4'), pv(1470, OTE + 260, 46, '#9d978d', 'plain'), pv(HBC + 10, END, 46, '#8d8b88', 'plain'), pv(3000, 4030, 48, '#7d9a4e', 'lawn')]
    S['treeRows'] = [row(340, 770, 9.3, 'both', ('icho0',), 15, scale=.8), row(800, 1160, 8.9, 'both', ('keyaki0',), 18, scale=.5), row(1195, 1450, 9, 'left', ('icho0',), 13, scale=.85), row(1195, 1450, 12.4, 'right', ('icho0',), 15, scale=.8), row(1485, 1655, 8.9, 'both', ('icho0',), 13, scale=.85), row(1695, 2045, 8.9, 'both', ('icho0',), 14, scale=.85), row(2080, 2220, 8.9, 'both', ('icho0',), 13, scale=.8), row(2255, 2985, 9.3, 'right', ('icho0',), 14, scale=.9),
                     row(OTE + 60, TAK - 40, 9.5, 'left', ('shidare0', 'kuromatsu0', 'shidare1', 'kuromatsu1'), 24, scale=.72),
                     {'fromM': 3310, 'toM': 3990, 'lateralM': 27, 'latToM': 46, 'sides': 'left', 'everyM': 19, 'species': ['kuromatsu0', 'kusu0', 'kuromatsu1', 'keyaki0'], 'scale': .9}, {'fromM': 3320, 'toM': 3530, 'lateralM': 26, 'latToM': 44, 'sides': 'right', 'everyM': 17, 'species': ['kusu0', 'kuromatsu0', 'keyaki0'], 'scale': .9},
                     row(4060, 4950, 9.5, 'right', ('icho0',), 15, scale=.9), row(HAN + 20, SAK - 130, 8.2, 'left', ('sakura0', 'kuromatsu0', 'sakura1', 'kuromatsu1'), 24, scale=.75), row(4965, 5460, 9, 'right', ('keyaki0', 'sakura0', 'kusu0'), 18, scale=.7),
                     row(5500, 6080, 9.5, 'right', ('kuromatsu0', 'kuromatsu1', 'keyaki0'), 17, scale=.85), row(SAK + 90, HBC - 110, 8.9, 'left', ('shidare0', 'kuromatsu1', 'shidare1', 'kuromatsu0'), 24, scale=.72), row(6100, 6480, 9.4, 'right', ('icho0',), 14, scale=.9), row(6510, 6780, 8.9, 'both', ('icho0',), 15, scale=.8), row(6800, 6985, 8.7, 'both', ('icho0',), 17, scale=.62)]
    S['treeRows'] += [{'ring': r, 'species': ['kuromatsu0', 'kuromatsu0', 'akamatsu0'], 'spacingM': 6, 'edgeM': 1, 'scale': .85, 'squat': .8, 'gap': .1} for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'tokyo-gaien-lawns.json')))]   # ([visual review, 21 Dec] the Kōkyo Gaien's black pines on its mapped lawns, OSM landuse=grass by the road at km 1.25–2.3: tools/data/tokyo-gaien-lawns.json)
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((EKE + 40, TAK + 320, 30), (CHI - 100, CHI + 420, 22), (4030, HBC - 60, 27))]
    S['petals'] = petals((TAK + 40, CHI + 480, 1), (HAN - 280, SAK - 100, .6), light=.95)
    S['raceDay'] = race(FIN, END, [(0, 150, 1.3, 3, .97, 'Finish'), (150, 300, .7, 2, .9, 'Ginza'), (EKI + 60, EKE - 60, .6, 2, .88, 'Tokyo Station'), (CHI - 45, CHI + 45, .5, 2, .85, 'Chidorigafuchi'), (SAK - 70, SAK + 70, .4, 2, .85, 'Sakuradamon'), (NIJ - 60, NIJ + 80, .45, 2, .85, 'Nijūbashi'), (G4 - 110, G4 + 80, 1.2, 3, .95, 'Ginza 4-chōme'), (END - 240, END, 1.2, 3, .97, 'Chūō-dōri')], ['東京 ♥', '銀座', 'ラスト一周', 'SPRINT', '風の都'], 84, [JP] * 4 + [HANA, HOSHI], start=None)
    S['raceDay'].update(kmToGo=[], barriers=[{'fromM': 0, 'toM': 320}, {'fromM': EKI + 40, 'toM': EKE - 40}, {'fromM': CHI - 60, 'toM': CHI + 60}, {'fromM': SAK - 90, 'toM': NIJ + 100}, {'fromM': G4 - 130, 'toM': END}], flammeRouge=True, look=TOKYO_LOOK, fanShirts=['#b3262e', '#f4f5f0', '#1f3558', '#e9a3b8'])
    S['raceDay']['labels'].update(finish='スタート · フィニッシュ')
    S['raceDay']['paint'] = [{'fromM': a, 'toM': b, 'perKm': 22, 'words': .85} for a, b in ((150, 218), (EKI + 60, EKE - 60), (CHI - 40, CHI + 200), (NIJ - 60, NIJ + 60))]
    S['boards'] = [info(90, '風のクリテリウム|Kaze Criterium', '4 周 · 7.5 km'), info(EKI - 60, '東京駅|Tokyo Station'), info(OTE - 80, '大手門|Ōtemon'), info(CHI - 120, '千鳥ヶ淵|Chidorigafuchi'), info(HAN - 80, '半蔵門|Hanzōmon'), info(SAK - 150, '桜田門|Sakuradamon'), info(NIJ - 80, '二重橋|Nijūbashi'), info(G4 - 160, '銀座四丁目|Ginza 4-chōme')]
    P = S['place']; L0 = line('tokyo'); ROADY = lambda m: round(L0[m // 10][2], 2)
    from japan_ground import walls
    P += [pinned('jp_otemon', 35.68606, 139.76049, 100, clearM=24, boxM=[34, 16], scale=1.35), pinned('jp_fujimi', 35.68215, 139.75985, 120, clearM=16, yAbs=.5), pinned('jp_fujimi', 35.68059, 139.75292, 150, clearM=18, yAbs=2.5),
          pinned('jp_nijubashi', *spot('tokyo', 5975, -34.5)[:2], spot('tokyo', 5975, 0)[2], yAbs=ROADY(5975) - 2.95, clearM=20), pinned('jp_otemon', *spot('tokyo', 5975, -63)[:2], spot('tokyo', 5975, 0)[2] + 90, clearM=14, yAbs=ROADY(5975) + .2, scale=.8), pinned('jp_fujimi', *spot('tokyo', 6012, -70)[:2], spot('tokyo', 6012, 0)[2] + 90, clearM=14, yAbs=ROADY(5975) + .4, scale=1.1), pinned('jp_otemon', *spot('tokyo', 5786, -29)[:2], 200, clearM=18), pinned('jp_otemon', 35.68376, 139.74564, 270, clearM=14, scale=.7), pinned('jp_otemon', 35.68965, 139.75786, 20, clearM=18), pinned('jp_kokkai', 35.67592, 139.7449, 112, clearM=110, boxM=[208, 60], yAbs=KOKY, scale=1.3), pinned('jp_tower', 35.65858, 139.74543, 20, clearM=40, scale=1.9)]
    # the palace's walls along the moats, a white plaster one on them near the gates (tools/japan_ground.py dug the moats)
    W = walls(); last = None; GB = spot('tokyo', 5975, -58)
    W = [w for w in W if math.hypot((w[0] - GB[0]) * 111320, (w[1] - GB[1]) * 90400) > 9]      # (open where the bridge comes in)
    W = [w for w in W if sum(1 for v in W if math.hypot((v[0] - w[0]) * 111320, (v[1] - w[1]) * 90400) < 26) > 4 and math.hypot((w[0] - spot('tokyo', 2990, -34)[0]) * 111320, (w[1] - spot('tokyo', 2990, -34)[1]) * 90400) > 32]      # (no lone lengths)
    P += [pinned('jp_ishiga', a, b, y, yAbs=round(l + h - 9.5, 2), clearM=2) for a, b, y, l, h, _ in W]; K = math.cos(math.radians(35.68)) * 111320
    for a, b, y, l, h, n in W:
        if n not in ('桔梗濠', '大手濠', '平川濠', '凱旋濠', '乾濠') or math.hypot((a - 35.68606) * 111320, (b - 139.76049) * K) < 21 or last and math.hypot((a - last[0]) * 111320, (b - last[1]) * K) < 11.7: continue
        last = (a, b); t = math.radians(y); P.append(pinned('jp_dobei', round(a - math.cos(t) * 1.7 / 111320, 6), round(b - math.sin(t) * 1.7 / K, 6), y, yAbs=round(l + h, 2)))
    # the moats' near edge: a railing on a granite kerb, at the pavement's back; swans and boats on the water
    P += [put('jp_saku', m, 'left', l, lean=True, rot=180, roadYM=.1) for a, b, l in ((2262, 2990, 10.5), (3070, 3290, 6.9), (4060, 5470, 9.4), (5650, 5750, 10), (5870, 6490, 10.1)) for m in every(a, b, 12)]
    P += [put('jp_saku', m, 'right', 6.9, lean=True, roadYM=.1) for m in every(3566, 4014, 12)]
    for m, l, y, n in ((2330, -36, .9, 'hakucho'), (2440, -40, .9, 'hakucho'), (2700, -33, 1.1, 'hakucho'), (3130, -34, 1.6, 'hakucho'), (3690, 52, 19.4, 'hakucho'), (3900, 30, 19.4, 'hakucho'), (4210, -36, 20.4, 'hakucho'), (4640, -48, 3.4, 'hakucho'), (5230, -34, 3.4, 'hakucho'), (5640, -36, 3.4, 'hakucho'), (5920, -34, .6, 'hakucho'), (6260, -36, .1, 'hakucho')): la, lo, g = spot('tokyo', m, l); P.append(pinned('jp_' + n, la, lo, (g + m) % 360, yAbs=round(y + .1, 2)))
    # the railway: over the street before the station, then beside the road on its brick arches; two trains
    la0, lo0, _ = spot('tokyo', 782, 0); brg = 15.4; dl = lambda d, o=0: (round(la0 + (d * math.cos(math.radians(brg)) - o * math.sin(math.radians(brg))) / 111320, 6), round(lo0 + (d * math.sin(math.radians(brg)) + o * math.cos(math.radians(brg))) / K, 6))
    P += [pinned('jp_gado' if k == 0 else 'jp_koka', *dl(k * 24), brg + 270, yAbs=2.9, clearM=8) for k in every(-4, 10)]
    S['cityBlocks']['trains'] = [{'asset': 'jp_densha', 'a': list(dl(-58, o)), 'b': list(dl(206, o)), 'yAbs': 9.5, 'v': v, 'offS': t} for o, v, t in ((-2.4, 11, 0), (2.4, 13, 31))]
    S['life'] = {'kit': 'wildlife', 'name': 'Tokyo', 'ravens': 6, 'eagles': 0, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 40, 'bearingDeg': 215, 'side': 'left', 'pushM': 8, 'liftM': 7, 'pitchDeg': 5, 'arcM': 8, 'arcUpM': 4}
    S.pop('roadStub')
    S['preview'] = {'positionM': 200, 'camera': 'chase'}
    S['vegetation']['petalGlow'] = .85
    import tokyo as T      # [tokyo treatment, 24 Dec 2026] its own parts
    return T.dress(S)


SCENES = {'shimanami': shimanami, 'kyoto': kyoto, 'fuji': fuji, 'tokyo': tokyo}


def main():
    I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
