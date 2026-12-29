#!/usr/bin/env python3
"""[norway, 17 Dec 2026] Writes the Norway row's four scenes: the Atlantic Road, Trollstigen, Dalsnibba, Lofoten.

Owner, 16 Dec: "proceed with New Zealand the Norway expansions using the same format as above. Ask questions as needed." Answers: Dalsnibba keeps
the whole climb and gets a second start, "The upper half"; Lofoten is "Moonlit and easy to read" (blue night, snow glow, lit cabins, bright green
lights); crowds at each finish; riders keep right. Routes and lights as on the "Nine more regions" page: the Atlantic Road in storm light, Trollstigen
on a midsummer evening, Dalsnibba a cool clear morning with the old snow still at the top, Lofoten a winter night under the northern lights.

It stands on tools/newzealand_scenes.py's helpers (and through it Italy's, Spain's and Japan's).

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json; "ele_fix" holds the bridges' and tunnels' true heights)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/norge/norge.py          the kits
  python3 tools/norway_scenes.py                these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow a,b --cellM 300
                                                (atlantic 900,1500; trollstigen 1150,1600; dalsnibba 1150,1600; lofoten 0,60)
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (16 Dec 2026).
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import newzealand_scenes as N
import spain_scenes as E
from italy_scenes import FINISH_VIEW, kit, put
from france_scenes import pinned, road_spots
from japan_scenes import line, near
from newzealand_scenes import falls, row, suite
from citylib import dem

NO, KNIT, SEA, SNOW = ['no'], ['h', '#1f2f5c', '#a5342a', '#1f2f5c'], ['h', '#2f6f86', '#f2efe6', '#2f6f86'], ['h', '#dbe6f0', '#1f3f66', '#dbe6f0']
WORDS = ['HEIA!', 'HEIA HEIA!', 'KOM IGJEN!', 'STÅ PÅ!', 'OPP OPP OPP', 'BRA!', 'SNART FRAMME', 'GO ON!', 'HEIA INGRID', 'HEIA LARS', 'KLATRE!', 'TØFT!']
CARS = ('no_bil', 'no_bilb', 'no_bobil', 'no_bil')
TREES = {'bjork0': 'bjork', 'bjork1': 'bjork', 'rogn0': 'rogn', 'older0': 'older', 'furu0': 'furu', 'furu1': 'furu', 'furu2': 'furu', 'vinterbjork0': 'vinterbjork', 'vinterbjork1': 'vinterbjork'}
CROWNS = {'bjork': [3, 4.5], 'rogn': [2.6, 2.6], 'older': [3, 3.2], 'furu': [2.8, 6], 'vinterbjork': [2.4, 3]}
ROLES = {'snag': ['bjork0', 'bjork1'], 'regrowth': ['bjork0', 'rogn0'], 'fireweed': 'geitrams', 'log': ['stein0', 'stein0'], 'stump': 'stein0', 'moss': 'blabar', 'branch': 'blabar', 'stone': 'stein0', 'creekShrub': 'vier', 'dryShrub': 'einer',
         'moistShrub': ['vier', 'blabar'], 'krummholz': ['vier', 'einer'], 'chute': ['vier', 'bregne'], 'talus': ['stein0', 'stein1'], 'openPlant': ['lyng', 'eng'], 'dryPlant': 'lyng', 'giants': 'furu|bjork', 'broadCrowns': 'bjork|older'}
SWAP = {'alpineflowers': 'myrull', 'sage': 'lyng', 'shrub0': 'vier', 'shrub1': 'einer', 'rock0': 'stein0', 'rock1': 'stein1', 'fern': 'bregne', 'grass': 'gress', 'beargrass': 'eng', 'paintbrush': 'geitrams', 'glacierlily': 'smorblomst', 'huckleberry': 'blabar', 'lupine': 'geitrams'}
SNOWY = {'snag': ['vinterbjork0', 'vinterbjork1'], 'regrowth': ['vinterbjork0', 'vinterbjork1'], 'fireweed': 'frostgress', 'log': ['sno0', 'stein0'], 'stump': 'sno0', 'moss': 'sno0', 'branch': 'frostgress', 'stone': 'stein0', 'creekShrub': 'frostgress', 'dryShrub': 'frostgress',
         'moistShrub': ['frostgress', 'sno0'], 'krummholz': ['frostgress', 'sno0'], 'chute': ['frostgress', 'sno0'], 'talus': ['stein0', 'sno1'], 'openPlant': ['frostgress', 'sno0'], 'dryPlant': 'frostgress', 'giants': 'vinterbjork', 'broadCrowns': 'vinterbjork'}
SNOWSWAP = {'alpineflowers': 'frostgress', 'sage': 'frostgress', 'shrub0': 'frostgress', 'shrub1': 'sno0', 'rock0': 'sno0', 'rock1': 'sno1', 'fern': 'frostgress', 'grass': 'frostgress', 'beargrass': 'frostgress', 'paintbrush': 'frostgress', 'glacierlily': 'frostgress', 'huckleberry': 'sno0', 'lupine': 'frostgress'}
every = range


def base(rid, title, region, desc, seed, kits):
    S = N.base(rid, title, region, desc, seed, kits); S['packs'] = ['norge', 'alps']; S['roadStub'] = {'lengthM': 4, 'markings': 'it'}; return S


def bush(bands, town, woods, conifer, cover, grasses, snow=False, **o):
    V = N.bush(bands, town, woods, conifer, cover, grasses, **o); Z = V['zones']
    if snow: Z['flowers'] = {k: ['frostgress', 'sno0'] for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    Z.update(pack='norge', crowns=CROWNS, alpine={'vinterbjork': 1} if snow else {'bjork': 1}, roles=SNOWY if snow else ROLES, swap=SNOWSWAP if snow else SWAP, under=['frostgress', 'sno0', 'frostgress', 'frostgress'] if snow else ['blabar', 'gress', 'bregne', 'lyng']); return V


def wood(clouds, note, density, tint, flowers=.04): S = suite(clouds, note, density, tint, flowers); S.update(note='the common suite with the fjords’ grown trees', trees=TREES); return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o); R['labels'] = {'finish': 'MÅL', 'flamme': 'SISTE KM', 'km': '{n} KM IGJEN', 'start': 'START'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#a5342a', '#f2efe6', '#1f2f5c', '#2f6f86', '#d9a63c']; return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'no', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'no', 'title': title, 'lines': list(lines)}
def alt(m, title, a, side='left'): return {'atM': m, 'kind': 'col', 'style': 'no', 'title': title, 'alt': a, 'side': side}
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def fences(R, spans, lat=7.2, gap=.03): return [put('no_skigard', round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=3) for a, b, sd in spans for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))] if R.random() > gap]


def water(rid, spans, reach, clear, gap, n=99, step=40, lo=-99, hi=.15, q0=20, dem_=[]):
    """Spots on the sea beside the road: (lat, lon, bearing to the road, metres along, metres off), all the ground `clear` m round each between lo and hi."""
    if not dem_: dem_.append(dem.Sampler(14, nodata_fallback=True, kept=True))
    D, P = dem_[0], line(rid); k = math.cos(math.radians(P[0][0])) * 111320; out = []
    for a, b in spans:
        for m in every(a, b, step):
            i = min(len(P) - 2, max(1, m // 10)); (la, lo_, _), (c, d, _) = P[i - 1], P[i + 1]; dx, dy = (d - lo_) * k, (c - la) * 110950; L = math.hypot(dx, dy) or 1
            for s in (1, -1):
                ux, uy = dy / L * s, -dx / L * s
                for q in every(reach[0], reach[1], q0):
                    p, r = la + uy * q / 110950, lo_ + ux * q / k
                    if any(math.hypot((p - o[0]) * 110950, (r - o[1]) * k) < gap for o in out): continue
                    if not all(lo <= D(p + clear * math.sin(t) / 110950, r + clear * math.cos(t) / k) <= hi for t in [math.tau * j / 10 for j in range(10)]) or not lo <= D(p, r) <= hi: continue
                    if min(math.hypot((p - x[0]) * 110950, (r - x[1]) * k) for x in P[max(0, i - 150):i + 150:2]) < min(q * .8, clear + 12): continue
                    out.append((round(p, 6), round(r, 6), round(math.degrees(math.atan2(-ux, -uy)) % 360), m, q * s)); break
    return out[:n]


def low(rid, m, q=40):
    """The side that falls away at m: 1 right, -1 left."""
    D = water.__defaults__[-1]; D or D.append(dem.Sampler(14, nodata_fallback=True, kept=True)); P = line(rid); i = m // 10; (a, b, _), (c, d, _) = P[i - 2], P[i + 2]; k = math.cos(math.radians(a)) * 111320; dx, dy = (d - b) * k, (c - a) * 110950; L = math.hypot(dx, dy); f = lambda s: D[0](P[i][0] - dx / L * s * q / 110950, P[i][1] + dy / L * s * q / k); return 1 if f(1) < f(-1) else -1


def spot(P, k, m, q):
    """(lat, lon) of a place m metres along and q off the road (+ right)."""
    i = min(len(P) - 3, max(2, int(m // 10))); (a, b, _), (c, d, _) = P[i - 2], P[i + 2]; dx, dy = (d - b) * k, (c - a) * 110950; L = math.hypot(dx, dy); f = m - 10 * i
    return P[i][0] + (dy * f - dx * q) / L / 110950, P[i][1] + (dx * f + dy * q) / L / k


def ground(rid):
    """(metres along, metres off: + right) → the map's height there."""
    D = water.__defaults__[-1]; D or D.append(dem.Sampler(14, nodata_fallback=True, kept=True)); P = line(rid); k = math.cos(math.radians(P[0][0])) * 111320; return lambda m, q: D[0](*spot(P, k, m, q))


def path(rid, way, G, piece=8.0, s=-1):
    """The floating path: 8 m pieces end to end along `way` [(metres along, metres off) …] (s: -1 left, 1 right), all at one height over the highest ground under it."""
    P = line(rid); k = math.cos(math.radians(P[0][0])) * 111320; X = [(lo * k, la * 110950) for la, lo in (spot(P, k, m, s * q) for m, q in way)]; y = max(G(m, s * q) for m, q in way) + .7; S = [X[0]]
    for b in X[1:]:
        while (d := math.dist(S[-1], b)) >= piece: S.append((S[-1][0] + (b[0] - S[-1][0]) * piece / d, S[-1][1] + (b[1] - S[-1][1]) * piece / d))
    return [pinned('no_svevesti', round((a[1] + b[1]) / 2 / 110950, 6), round((a[0] + b[0]) / 2 / k, 6), round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) - 90, 1), yAbs=round(y, 2)) for a, b in zip(S, S[1:])]


# ====================================================================================== the Atlantic Road
def atlantic():
    import japan_scenes; FIRST = japan_scenes.FIRST['atlantic'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlantic/first.gpx')      # [second round, 28 Dec 2026] built on the first line, then taken over by tools/atlantic/second.py
    END = (len(line('atlantic')) - 1) * 10; FIN = END - 60; R = random.Random(111); HUS, FAR, SKO, VEV, ISL, STO0, STO1, MEM = 2850, 7020, 11060, 16020, 16800, 19450, 19720, 19970
    S = base('atlantic', 'The Atlantic Road', 'Møre og Romsdal, Norway',
             'Out to where the land breaks up. From the farms and fishing beaches of Hustadvika the road strikes out over the sea, hopping from skerry to skerry on one bridge after another, until the great bent one, Storseisundet, throws you up at the sky and drops you round a corner into the wind. A gale is going through, the sun is under the cloud, and the whole Norwegian Sea is coming in.', 11101, ['models/norge/atlanter.json'])
    S['sea'] = True; S['oceanSide'] = 'left'; S['biome'] = 'coast'; S['osm'].update(corridorM=1600); S['places'].update(buildingsM=400, powerM=0)
    S['terrainBuild'].update(coastline='n', lakeOffRoadM=24, coastlineAll=True, seaSpots=road_spots('atlantic', ((0, 16830), (17000, 18800), (19160, STO0 - 10), (STO1 + 10, 21290), (21380, END - 10)), step=20), padM=9000, spotHeights=road_spots('atlantic', ((VEV - 300, VEV + 700), (17050, 18780), (19220, 19400), (19780, 21260), (21420, 22200), (22850, END - 10))), spotReachM=22)
    S['sound'] = {'note': 'a gale and breaking seas; gulls; an engine beating out to sea; a crowd behind the bridge', 'base': {'woods': .05, 'open': .75}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 17, 'az': 246}, 'windowM': 6000, 'tune': {'exposure': 1.08, 'top': '#3d566a', 'horizon': '#b4c0c6', 'sun': '#ffe6c4', 'hemiSky': '#cfdce6', 'hemiGround': '#8a8c80', 'hemiI': 1.35, 'sunI': 1.15}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .1, 'warm': -.06, 'lift': .02, 'sun': 1.08, 'sky': .96}}
    S['palette'] = {**S['palette'], 'grass': '#8f9a62', 'meadow': '#9ba56c', 'rock': '#8a8b88', 'cliff': '#7c7a73', 'cutRock': '#8d8a80', 'scree': '#8f8c82', 'sand': '#b5ad98', 'water': '#24505f', 'shallowWater': '#4d8488', 'forest': '#4f6a3a', 'canopy': '#466034', 'shrub': '#75703f', 'hay': '#b0a45c', 'farmland': '#94a052', 'village': '#8f8f78', 'villageAmount': .4, 'farTint': '#8fa0ac', 'farTintAmount': .4, 'alpineScree': .5, 'turfNeutral': .5}
    S['snowLineM'], S['treelineM'] = 900, 400
    S['vegetation'] = bush([{'maxM': 60, 'mix': {'bjork': .5, 'older': .2, 'furu': .2, 'rogn': .1}}, {'mix': {'furu': .6, 'bjork': .4}}], {'rogn': .4, 'bjork': .6}, {'bjork': .7, 'older': .3}, {'furu': 1}, ('lyng', 'strandrug', 'eng', 'lyng', 'strandrug', 'blabar'), [['strandrug', .4], ['eng', .75], ['lyng', 1]], forestDensity=.35, vergeDensity=.6, coverBoost=1.2)
    # (no junipers or willows as round bushes: the heath out here is knee high — heather, bilberry, shore grass, and stones)
    Z = S['vegetation']['zones']; Z['roles'] = {**Z['roles'], 'creekShrub': 'strandrug', 'dryShrub': 'lyng', 'moistShrub': ['strandrug', 'blabar'], 'krummholz': ['lyng', 'blabar'], 'chute': ['lyng', 'bregne'], 'fireweed': 'eng'}; Z['swap'] = {**Z['swap'], 'shrub0': 'strandrug', 'shrub1': 'lyng', 'lupine': 'blaklokke', 'paintbrush': 'eng'}
    S['vegetation']['windows'].update(at=[FAR, 9000, SKO, 13200, VEV, 17600, 20400]); S['viewLanes'] = [{'fromM': ISL - 400, 'toM': END, 'widthM': 420}]
    S['suite'] = wood(.62, 'bent birch and pine on the farms; heather, juniper and shore grass on the skerries', .3, ['#98a05a', '#a6a864', '#8a8c4c', '#7f7a48'], .04)
    S['vista'] = {'rock': {'ribs': .8, 'ledges': .5, 'scree': .3, 'cuts': .5}, 'snow': {'gullies': .8, 'ledges': .4, 'blanket': .3}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .6, 'boost': 1}, 'haze': {'strength': .34, 'rangeM': 14000, 'falloffM': 1200, 'blue': .35}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 30, 'minM': 4500, 'maxM': 15000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 4200, 'fogFarM': 52000, 'airDensity': .00012, 'airFalloff': .0012, 'haze': .5}
    S['weather'] = {'presets': ['clear', 'rain', 'clouds'], 'labels': {'clear': 'A gale going through', 'rain': 'Full storm', 'clouds': 'Low cloud off the sea'}}
    S['farLand'] = {'file': 'routes/scenes/atlantic-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 70000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.06, 'warm': 0, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, VEV, pavedM=6.4, centre=.9, patches=.2), w(VEV, END, surface='fresh', tone=1.02, pavedM=6.8, centre=1)]}
    S['groundMesh'].update(easeM=[8, 28], fineRoad=True); S['verge']['markers']['climbs'] = [{'name': 'Storseisundet', 'fromM': STO0 - 60, 'toM': 19590}]
    low = lambda a, b, n: {'fromM': a, 'toM': b, 'style': 'haunch', 'piers': [round(a + (b - a) * (k + .5) / n) for k in range(n)], 'haunchM': 15}   # (the low bridges: thin steel rails like the great one's, so that the sea is seen through them)
    S['bridges'] = [{'fromM': STO0, 'toM': STO1, 'style': 'haunch', 'piers': [19530, 19640], 'haunchM': 60}, low(16840, 16990, 4), low(18810, 19035, 6), low(19045, 19145, 3), low(21300, 21370, 2)]; S['bridgeColors'] = {'structure': '#a9aaa4', 'rail': '#c4c9c9'}   # (the great one first: test/norway.test.mjs takes the first 'haunch' for Storseisundet)
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 1.6, 'openAtBuildingsM': 12} for a, b in ((16990, 18800), (19150, STO0 - 4), (STO1 + 4, 21290), (21380, 22300), (22850, END - 200))], culverts={'fromM': 600, 'toM': VEV - 300, 'minDepthM': 2.5, 'maxCount': 12}, chevrons={'fromM': 900, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 50, 'lateralM': 11.5, 'fromM': 2350, 'toM': VEV - 500}; S['water'] = {'lakeReachM': 4000}
    S['buildingKit'] = kit([{'preset': 'fjord', 'maxFloors': 2, 'maxBlockFloors': 2, 'blockBalconies': 0, 'balconies': .05}], reachM=4000)   # (no blocks of flats out here)
    S['paving'] = [{'fromM': 0, 'toM': 70, 'reachM': 16, 'color': '#a5a297', 'pattern': 'plain'}, {'fromM': FIN - 60, 'toM': END, 'reachM': 16, 'color': '#a5a297', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 120, .5, 2, .78, 'Hustadvika'), (VEV - 60, VEV + 60, .35, 2, .84, 'Vevang'), (19740, 19900, .9, 3, .95, 'Storseisundet'), (FIN - 420, FIN - 120, .9, 2, .92, 'Averøy'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['HUSTADVIKA', 'VIND!', 'STORM', 'OVER BRUA'], 111, [NO, SEA, NO, KNIT, NO], kom=[(19586, 'Storseisundet')])
    S['boards'] = [info(50, 'Havrittet', f'Averøy {END / 1000:.1f} km'), info(HUS - 60, 'Hustad'), info(FAR - 160, 'Farstad', 'Farstadsanden'), info(SKO - 100, 'Skotten'), town(VEV - 120, 'Vevang'), info(16560, 'Atlanterhavsvegen', 'Atlantic Road · 8 km'), info(19300, 'Storseisundbrua', '260 m', side='left'), info(20600, 'Eldhusøya'), town(22250, 'Averøy')]
    # the coast itself [deep polish, 18 Dec 2026]: skerries whose backs lie with the land (south-west to north-east), seas breaking to windward
    P = S['place']; seas = water('atlantic', ((ISL - 600, 23400),), (46, 520), 17, 80, step=40); big = [s for s in seas if abs(s[4]) > 110]; small = [s for s in seas if abs(s[4]) <= 110]; strike = lambda: round(135 + R.uniform(-22, 22))
    P += [pinned('no_skjerrock', a, b, strike(), yAbs=-.1, scale=round(R.uniform(.8, 1.35), 2)) for a, b, *_ in big[::3]] + [pinned('no_skjerrockb', a, b, strike(), yAbs=-.1, scale=round(R.uniform(.8, 1.5), 2)) for a, b, *_ in (big[1::3] + small[1::3])]
    P += [pinned('no_brenning', a, b, strike(), yAbs=-.1) for a, b, *_ in (small[::3] + big[2::6])]
    far = [s for s in water('atlantic', ((17200, 18600), (20100, 20900)), (420, 900), 32, 400, step=100)]
    if far: P += [pinned('no_skjerrock', far[0][0], far[0][1], 135, yAbs=-.6, scale=1.5), pinned('no_fyr', far[0][0], far[0][1], far[0][2], yAbs=4.6)]
    P += [pinned('no_skoyte', a, b, (c + 70) % 360, yAbs=.1) for i, (a, b, c, *_) in enumerate(far[1:6])]
    P += [pinned('no_haholmen', 63.0254, 7.3835, 190, yAbs=-.3)]
    # bare gneiss beside the road over the islands, where the ground is dry and near level (nothing within 4.5 m of the road's middle)
    G = ground('atlantic'); taken = [(q['fromM'] - 12, q['toM'] + 12) for q in S['bridges']] + [(19735, 19905), (22950, END)]
    for m in every(16560, 22940, 13):
        for s in (1, -1):
            k = R.uniform(.6, 1.5) * (1.25 if R.random() < .2 else 1); l = 6.0 + 3.2 * k + R.random() ** 2 * 30; h = G(m, s * l)
            if R.random() < .3 or any(a < m < b for a, b in taken) or (s < 0 and (17715 < m < 17885 or 20510 < m < 20650)) or h < 1 or max(abs(h - G(m + d, s * (l + e))) for d, e in ((9, 0), (-9, 0), (0, 5), (0, -2))) > 3.2: continue
            P += [put('no_svarock', m, 'right' if s > 0 else 'left', round(l, 1), facing='along', rot=round(R.choice((90, 270)) + R.uniform(-32, 32)), scale=round(k, 2), y=round(-.25 * k, 2), clearM=round(3.2 * k, 1), unlessBuilt=3)]
    # Eldhusøya: the service house by the car park, the floating path out round the island, all at one height
    P += [put('no_eldhus', 20610, 'left', 27, clearM=15, unlessBuilt=4)] + path('atlantic', [(20622, 40), (20632, 25), (20650, 17), (20680, 15), (20720, 17), (20750, 20), (20767, 30), (20780, 42), (20786, 54)], G)
    # the anglers' walk at Myrbærholmen, outside the bridge's rail on both sides, at the road's height; the marble column over the rocks past Vevang
    P += [put('no_fiskebrub' if (m, sd) in ((21315, 'left'), (21335, 'right'), (21355, 'left')) else 'no_fiskebru', m, sd, 6.7, roadYM=-.1) for m in every(21305, 21370, 10) for sd in ('left', 'right')]
    P += [put('no_kolonne' if i % 5 else 'no_kapitel', 17730 + 9 * i, 'left', round(11 + 9 * math.sin(i * .55) ** 2 + i * .7, 1), facing='along', rot=90 + round(38 * math.cos(i * 1.1)), clearM=3, y=-.12) for i in every(16)]
    # the farms: a long house, its barn across the yard, a storehouse, bales in their white wrap
    P += [put('no_laanb', 112, 'right', 27, rot=14, clearM=10, unlessBuilt=7), put('no_stabbur', 98, 'left', 25, rot=-24, clearM=6, unlessBuilt=6)]
    for k, (m, sd, gard, barn) in enumerate(((330, 'left', 'no_laan', 1), (1180, 'right', 'no_laanb', 1), (4020, 'right', 'no_laan', 1), (5180, 'left', 'no_laanb', 1), (8560, 'left', 'no_laan', 1), (9080, 'right', 'no_laanb', 1), (12020, 'left', 'no_laan', 1), (12900, 'right', 'no_laanb', 1), (14260, 'right', 'no_laan', 1), (22640, 'right', 'no_laanb', 0))):
        t = 1 if sd == 'right' else -1   # (turned a little toward the rider who comes up the road)
        P += [put(gard, m, sd, 22, rot=t * (12, 20, 8)[k % 3], clearM=10, unlessBuilt=8), put('no_flagg', m + 15, sd, 15, unlessBuilt=2), put('no_postkasse', m - 14, sd, 6.6, unlessBuilt=2)]
        if barn: P += [put('no_fjos', m + 36, sd, 34, rot=t * (52, 64, 40)[k % 3], clearM=14, unlessBuilt=10), put('no_stabbur', m - 18, sd, 25, rot=t * 24, clearM=6, unlessBuilt=6), put('no_baller', m + 66, sd, 17 + 3 * (k % 3), facing='along', rot=75, clearM=6, unlessBuilt=5)]
    P += [put('no_baller', m, sd, l, facing='along', rot=r, clearM=6, unlessBuilt=5) for m, sd, l, r in ((610, 'right', 18, 95), (2130, 'right', 24, 80), (3720, 'left', 20, 70), (6330, 'right', 16, 100), (7830, 'left', 22, 85), (9420, 'left', 19, 80), (10380, 'left', 17, 95), (11720, 'right', 20, 75), (13320, 'left', 22, 90), (14880, 'left', 18, 85))]
    P += [put('no_traktor', m, sd, l, facing='along', rot=r, clearM=4, unlessBuilt=3) for m, sd, l, r in ((640, 'right', 14, 30), (5262, 'left', 13, 200), (9432, 'left', 13, 340), (13305, 'left', 14, 160))]
    # the church at Hustad in its yard; boathouses and warehouses where the land meets the sea
    P += [put('no_hustadkyrkje', HUS + 30, 'right', 30, clearM=18, unlessBuilt=9)]
    P += [put('no_naustrad', m, sd, l, rot=125 if sd == 'right' else -125, clearM=9, unlessBuilt=8) for m, sd, l in ((1520, 'left', 24), (15745, 'right', 22), (16760, 'left', 18), (20190, 'right', 22), (22430, 'left', 22))]
    P += [put('no_sjohus', m, sd, l, rot=r, clearM=9, unlessBuilt=8, roadYM=y) for m, sd, l, r, y in ((15800, 'right', 33, 118, -1.6), (15824, 'right', 38, 128, -1.6), (22380, 'right', 29, 115, -1.9))]
    P += [put('no_robat', m, sd, l, facing='along', rot=r, clearM=3, unlessBuilt=2) for m, sd, l, r in ((1500, 'left', 12, 40), (1545, 'left', 11, 160), (15720, 'right', 12, 70), (16735, 'left', 10, 20), (17000, 'right', 15, 80), (20170, 'right', 12, 60), (22060, 'left', 13, 120))]
    walls = lambda a, b, sd, l=7.4: [put('no_steingard', round(a + 6.35 * k, 1), sd, l, facing='along', rot=90, unlessBuilt=3) for k in range(int((b - a) / 6.35)) if k % 19 not in (7, 8)]
    for a, b, sd in ((HUS - 40, HUS + 110, 'right'), (420, 780, 'left'), (4460, 4900, 'left'), (5330, 5600, 'right'), (8760, 9040, 'left'), (9640, 9960, 'left'), (11880, 12260, 'left'), (14320, 14700, 'right'), (15300, 15560, 'left'), (1040, 1330, 'left'), (2080, 2320, 'left'), (6420, 6640, 'right'), (10120, 10400, 'left'), (13000, 13350, 'right')): P += walls(a, b, sd)
    P += [put('no_sau', m, sd, 18, clearM=7, unlessBuilt=6) for m, sd in ((700, 'left'), (2200, 'left'), (4800, 'left'), (8950, 'left'), (11960, 'left'), (13150, 'right'), (14600, 'right'), (17420, 'right'), (20030, 'left'), (22050, 'right'))]
    P += [put('no_vaffel', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((90, 'right'), (19850, 'right'), (20565, 'left'), (FIN - 110, 'left'))] + [put('no_flagg', m, sd, 8, unlessBuilt=2) for m, sd in ((22, 'right'), (19800, 'left'), (19880, 'right'), (20580, 'left'), (FIN - 26, 'right'), (FIN - 100, 'left'))] + [put('no_benk', m, sd, 9, unlessBuilt=2) for m, sd in ((1740, 'left'), (17690, 'left'), (20480, 'right'), (20494, 'right'), (20930, 'left'), (FIN - 80, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (130, 142, 1000, HUS + 80, FAR + 60, FAR + 74, 9900, SKO + 90, VEV + 90, 17700, 22600, FIN - 200, FIN - 186)], kinds=CARS[:1] * 2 + CARS[2:3]) + parked(R, [(m, 'left') for m in (20524, 20531, 20538, 20545)], lat=9, kinds=CARS[:1] * 2 + CARS[2:3])
    S['visitors'] = {'spots': [{'atM': a, 'side': -1, 'lateralM': l, 'radiusM': r, 'count': n} for a, l, r, n in ((20590, 15, 9, 7), (17770, 13, 14, 5), (1740, 11, 5, 3), (20935, 12, 8, 4))], 'walking': .4, 'kids': .12, 'dogs': .12}
    S['life'].update(ravens=0, eagles=2, gulls=9)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'bearingDeg': 285, 'side': 'left', 'pushM': 10, 'liftM': 12, 'pitchDeg': -1, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 19300, 'camera': 'chase'}
    # [atlantic treatment, 23 Dec 2026] each part has a file of its own: tools/atlantic/<part>.py apply(S, api)
    import importlib; from sea_slope import Way; api = dict(END=END, FIN=FIN, way=Way('atlantic', FIRST), put=put, pinned=pinned, path=lambda way, G: path('atlantic', way, G), row=row)
    for part in ('light', 'bridge', 'shore', 'fields'): importlib.import_module(f'atlantic.{part}').apply(S, api)
    del japan_scenes.FIRST['atlantic']; importlib.import_module('atlantic.second').apply(S, api); return S


# ====================================================================================== Trollstigen
# the bends' walls and rock faces: (model, from metre, how many, step, side, scale)
MURAR = (
            ('bergvegg', 13880, 1, 11.5, 'left', 1), ('ur', 13894, 1, 12, 'left', 1), ('ur', 13910, 1, 12, 'left', 1), ('mur', 13924, 5, 8.1, 'left', 1), ('ur', 13983, 1, 12, 'left', 1),
            ('ur', 13998, 1, 12, 'left', 1), ('bergvegg', 14013, 1, 11.5, 'left', 1), ('ur', 14028, 1, 12, 'left', 1), ('ur', 14043, 1, 12, 'left', 1), ('ur', 14058, 1, 12, 'left', 1),
            ('bergvegg', 14073, 3, 11.5, 'left', 1), ('bergvegg', 14110, 2, 11.5, 'left', 1), ('bergvegg', 14136, 1, 11.5, 'left', 1), ('mur', 14479, 6, 8.1, 'left', 1),
            ('bergvegg', 14577, 2, 11.5, 'left', 1), ('mur', 14603, 6, 8.1, 'left', 1), ('bergvegg', 14678, 2, 11.5, 'left', 1), ('bergvegg', 14792, 3, 11.5, 'left', 1),
            ('bergvegg', 14829, 1, 11.5, 'left', 1), ('ur', 14844, 1, 12, 'left', 1), ('bergvegg', 14859, 3, 11.5, 'left', 1), ('bergvegg', 14896, 3, 11.5, 'left', 1),
            ('ur', 14934, 1, 12, 'left', 1), ('mur', 15029, 8, 8.1, 'right', 1), ('mur', 15096, 8, 8.1, 'right', 1), ('mur', 15162, 3, 8.1, 'right', 1), ('murb', 15189, 1, 0, 'right', 0.9),
            ('murc', 15196, 1, 0, 'right', 0.86), ('murc', 15203, 1, 0, 'right', 0.86), ('murc', 15210, 1, 0, 'right', 0.94), ('murb', 15217, 1, 0, 'right', 1.35),
            ('murb', 15228, 1, 0, 'right', 1.1), ('murb', 15237, 1, 0, 'right', 0.76), ('murb', 15243, 1, 0, 'right', 0.76), ('mur', 15282, 2, 8.1, 'left', 1),
            ('mur', 15308, 6, 8.1, 'left', 1), ('mur', 15358, 11, 8.1, 'left', 1), ('mur', 15449, 8, 8.1, 'left', 1), ('mur', 15516, 6, 8.1, 'left', 1),
            ('bergvegg', 15567, 3, 11.5, 'left', 1), ('mur', 15604, 7, 8.1, 'left', 1), ('murb', 15663, 1, 0, 'left', 0.84), ('murb', 15670, 1, 0, 'left', 1.11),
            ('murc', 15679, 1, 0, 'left', 0.92), ('murc', 15686, 1, 0, 'left', 1.1), ('murc', 15695, 1, 0, 'left', 0.96), ('murc', 15703, 1, 0, 'left', 0.96),
            ('murb', 15711, 1, 0, 'left', 1.35), ('murb', 15722, 1, 0, 'left', 1.25), ('murb', 15732, 1, 0, 'left', 0.95), ('murb', 15740, 1, 0, 'left', 0.65),
            ('murb', 15745, 1, 0, 'left', 0.65), ('ur', 15766, 1, 12, 'right', 1), ('bergvegg', 15815, 2, 11.5, 'right', 1), ('bergvegg', 15841, 2, 11.5, 'right', 1),
            ('mur', 15867, 1, 8.1, 'right', 1), ('murb', 15877, 1, 0, 'right', 0.92), ('murb', 15885, 1, 0, 'right', 0.92), ('murb', 15892, 1, 0, 'right', 1.35),
            ('murc', 15903, 1, 0, 'right', 1.33), ('murc', 15914, 1, 0, 'right', 1.19), ('murc', 15923, 1, 0, 'right', 1.06), ('murc', 15932, 1, 0, 'right', 0.93),
            ('murb', 15940, 1, 0, 'right', 1.35), ('murb', 15950, 1, 0, 'right', 1.22), ('murb', 15960, 1, 0, 'right', 0.96), ('murb', 15968, 1, 0, 'right', 0.7),
            ('murb', 15974, 1, 0, 'right', 0.7), ('mur', 16077, 6, 8.1, 'left', 1), ('bergvegg', 16128, 3, 11.5, 'left', 1), ('bergvegg', 16166, 2, 11.5, 'left', 1),
            ('ur', 16192, 1, 12, 'left', 1), ('bergvegg', 16207, 2, 11.5, 'left', 1), ('mur', 16233, 5, 8.1, 'left', 1), ('bergvegg', 16275, 1, 11.5, 'left', 1),
            ('mur', 16290, 1, 8.1, 'left', 1), ('murc', 16380, 1, 0, 'left', 1.35), ('murc', 16391, 1, 0, 'left', 1.35), ('murc', 16402, 1, 0, 'left', 1.35),
            ('murc', 16412, 1, 0, 'left', 1.34), ('murc', 16423, 1, 0, 'left', 1.16), ('murc', 16433, 1, 0, 'left', 0.98), ('murb', 16441, 1, 0, 'left', 1.35),
            ('murb', 16510, 1, 0, 'right', 0.84), ('murb', 16525, 1, 0, 'right', 1.27),
            ('murc', 16535, 1, 0, 'right', 1.35), ('murc', 16546, 1, 0, 'right', 1.24), ('murc', 16556, 1, 0, 'right', 1.08), ('murc', 16565, 1, 0, 'right', 0.91),
            ('murc', 16573, 1, 0, 'right', 0.91), ('murb', 16580, 1, 0, 'right', 1.35), ('murb', 16591, 1, 0, 'right', 1.07), ('mur', 16631, 2, 8.1, 'left', 1),
            ('mur', 16698, 5, 8.1, 'left', 1), ('bergvegg', 16740, 1, 11.5, 'left', 1), ('bergvegg', 16755, 3, 11.5, 'left', 1), ('mur', 16792, 7, 8.1, 'left', 1),
            ('mur', 16851, 3, 8.1, 'left', 1), ('murb', 16877, 1, 0, 'left', 0.9), ('murb', 16884, 1, 0, 'left', 0.9), ('murc', 16892, 1, 0, 'left', 0.86), ('murc', 16899, 1, 0, 'left', 1.21),
            ('murc', 16909, 1, 0, 'left', 1.07), ('murc', 16917, 1, 0, 'left', 0.92), ('murc', 16925, 1, 0, 'left', 0.92), ('murb', 16932, 1, 0, 'left', 1.35),
            ('murb', 16943, 1, 0, 'left', 1.17), ('murb', 16953, 1, 0, 'left', 0.89), ('murb', 16960, 1, 0, 'left', 0.61), ('murb', 16965, 1, 0, 'left', 0.61),
            ('bergvegg', 16986, 2, 11.5, 'right', 1), ('mur', 17052, 5, 8.1, 'right', 1), ('mur', 17094, 7, 8.1, 'right', 1), ('mur', 17153, 11, 8.1, 'right', 1),
            ('mur', 17244, 5, 8.1, 'right', 1), ('murb', 17286, 1, 0, 'right', 0.81), ('murb', 17293, 1, 0, 'right', 0.81), ('murb', 17300, 1, 0, 'right', 0.94),
            ('murb', 17307, 1, 0, 'right', 1.15), ('murc', 17316, 1, 0, 'right', 0.82), ('murc', 17323, 1, 0, 'right', 0.82), ('murc', 17330, 1, 0, 'right', 1.06),
            ('murc', 17338, 1, 0, 'right', 0.92), ('murb', 17346, 1, 0, 'right', 1.35), ('murb', 17357, 1, 0, 'right', 1.16), ('murb', 17366, 1, 0, 'right', 0.87),
            ('murb', 17373, 1, 0, 'right', 0.87), ('murb', 17380, 1, 0, 'right', 0.58), ('murb', 17385, 1, 0, 'right', 0.58), ('ur', 17406, 1, 12, 'left', 1),
            ('bergvegg', 17447, 3, 11.5, 'left', 1), ('bergvegg', 17484, 2, 11.5, 'left', 1), ('mur', 17510, 6, 8.1, 'left', 1), ('bergvegg', 17561, 3, 11.5, 'left', 1),
            ('bergvegg', 17598, 3, 11.5, 'left', 1), ('mur', 17636, 11, 8.1, 'left', 1), ('bergvegg', 17727, 2, 11.5, 'left', 1), ('bergvegg', 17753, 1, 11.5, 'left', 1),
            ('mur', 17767, 7, 8.1, 'left', 1), ('mur', 17826, 5, 8.1, 'left', 1), ('mur', 17868, 6, 8.1, 'left', 1), ('bergvegg', 17919, 2, 11.5, 'left', 1),
            ('bergvegg', 17945, 2, 11.5, 'left', 1), ('ur', 17971, 1, 12, 'left', 1), ('mur', 17986, 6, 8.1, 'left', 1), ('mur', 18037, 5, 8.1, 'left', 1), ('murb', 18079, 1, 0, 'left', 0.94),
            ('murc', 18087, 1, 0, 'left', 0.88), ('murc', 18094, 1, 0, 'left', 0.88), ('murb', 18101, 1, 0, 'left', 1.35), ('murb', 18112, 1, 0, 'left', 1.09),
            ('murb', 18121, 1, 0, 'left', 0.79), ('bergvegg', 18159, 1, 11.5, 'right', 1), ('bergvegg', 18200, 3, 11.5, 'right', 1), ('mur', 18237, 8, 8.1, 'right', 1),
            ('bergvegg', 18304, 1, 11.5, 'right', 1), ('mur', 18319, 10, 8.1, 'right', 1), ('mur', 18402, 10, 8.1, 'right', 1), ('mur', 18485, 10, 8.1, 'right', 1),
            ('bergvegg', 18568, 1, 11.5, 'right', 1), ('mur', 18582, 9, 8.1, 'right', 1), ('bergvegg', 18657, 3, 11.5, 'right', 1), ('bergvegg', 18694, 3, 11.5, 'right', 1),
            ('ur', 18732, 1, 12, 'right', 1), ('mur', 18747, 5, 8.1, 'right', 1), ('bergvegg', 18789, 3, 11.5, 'right', 1), ('mur', 18827, 10, 8.1, 'right', 1),)
UNDER = (
    (14932, 'right'), (14940, 'right'), (14948, 'right'), (14956, 'right'), (14964, 'right'), (15029, 'left'), (15037, 'left'), (15045, 'left'), (15053, 'left'), (15077, 'left'),
    (15085, 'left'), (15094, 'left'), (15102, 'left'), (15110, 'left'), (15118, 'left'), (15126, 'left'), (15134, 'left'), (15142, 'left'), (15150, 'left'), (15158, 'left'), (15166, 'left'),
    (15175, 'left'), (15183, 'left'), (15191, 'left'), (15199, 'left'), (15207, 'left'), (15239, 'left'), (15247, 'left'), (15385, 'right'), (15393, 'right'), (15401, 'right'),
    (15409, 'right'), (15418, 'right'), (15426, 'right'), (15434, 'right'), (15442, 'right'), (15450, 'right'), (15458, 'right'), (15466, 'right'), (15474, 'right'), (15482, 'right'),
    (15490, 'right'), (15499, 'right'), (15507, 'right'), (15523, 'right'), (15531, 'right'), (15539, 'right'), (15547, 'right'), (15555, 'right'), (15563, 'right'), (15571, 'right'),
    (15580, 'right'), (15588, 'right'), (15596, 'right'), (15604, 'right'), (15612, 'right'), (15620, 'right'), (15628, 'right'), (15636, 'right'), (15644, 'right'), (15652, 'right'),
    (15661, 'right'), (15669, 'right'), (15677, 'right'), (15685, 'right'), (15693, 'right'), (15701, 'right'), (15709, 'right'), (15717, 'right'), (15725, 'right'), (15733, 'right'),
    (15758, 'right'), (15968, 'left'), (15976, 'left'), (15985, 'left'), (15993, 'left'), (16049, 'left'), (16163, 'right'), (16171, 'right'), (16179, 'right'), (16187, 'right'),
    (16195, 'right'), (16203, 'right'), (16211, 'right'), (16219, 'right'), (16228, 'right'), (16236, 'right'), (16244, 'right'), (16252, 'right'), (16260, 'right'), (16268, 'right'),
    (16276, 'right'), (16284, 'right'), (16292, 'right'), (16479, 'right'), (16624, 'left'), (16657, 'left'), (16665, 'left'), (16673, 'left'), (16681, 'left'), (16770, 'right'),
    (16778, 'right'), (16786, 'right'), (16794, 'right'), (16803, 'right'), (16811, 'right'), (16819, 'right'), (16827, 'right'), (16835, 'right'), (16843, 'right'), (16851, 'right'),
    (16859, 'right'), (16867, 'right'), (16875, 'right'), (16884, 'right'), (16892, 'right'), (16900, 'right'), (16956, 'right'), (16965, 'right'), (16973, 'right'), (17118, 'left'),
    (17127, 'left'), (17135, 'left'), (17143, 'left'), (17151, 'left'), (17159, 'left'), (17167, 'left'), (17175, 'left'), (17183, 'left'), (17191, 'left'), (17199, 'left'), (17208, 'left'),
    (17216, 'left'), (17224, 'left'), (17232, 'left'), (17240, 'left'), (17248, 'left'), (17256, 'left'), (17264, 'left'), (17272, 'left'), (17280, 'left'), (17289, 'left'), (17297, 'left'),
    (17305, 'left'), (17313, 'left'), (17321, 'left'), (17329, 'left'), (17337, 'left'), (17345, 'left'), (17353, 'left'), (17361, 'left'), (17370, 'left'), (17386, 'left'), (17394, 'left'),
    (17556, 'right'), (17564, 'right'), (17572, 'right'), (17580, 'right'), (17588, 'right'), (17596, 'right'), (17604, 'right'), (17613, 'right'), (17621, 'right'), (17629, 'right'),
    (17637, 'right'), (17645, 'right'), (17653, 'right'), (17661, 'right'), (17669, 'right'), (17677, 'right'), (17685, 'right'), (17694, 'right'), (17702, 'right'), (17710, 'right'),
    (17718, 'right'), (17726, 'right'), (17734, 'right'), (17742, 'right'), (17750, 'right'), (17758, 'right'), (17766, 'right'), (17775, 'right'), (17783, 'right'), (17791, 'right'),
    (17799, 'right'), (17807, 'right'), (17815, 'right'), (17823, 'right'), (17831, 'right'), (17839, 'right'), (17847, 'right'), (17856, 'right'), (17864, 'right'), (17872, 'right'),
    (17880, 'right'), (17888, 'right'), (17896, 'right'), (17904, 'right'), (17912, 'right'), (17920, 'right'), (17928, 'right'), (17937, 'right'), (17945, 'right'), (17953, 'right'),
    (17961, 'right'), (17969, 'right'), (17977, 'right'), (17985, 'right'), (17993, 'right'), (18001, 'right'), (18009, 'right'), (18018, 'right'), (18026, 'right'), (18034, 'right'),
    (18042, 'right'), (18050, 'right'), (18058, 'right'), (18066, 'right'), (18074, 'right'), (18082, 'right'), (18090, 'right'), (18099, 'right'), (18107, 'right'), (18115, 'right'),
    (18123, 'right'), (18131, 'right'), (18139, 'right'), (18252, 'left'), (18261, 'left'), (18269, 'left'), (18277, 'left'), (18285, 'left'), (18293, 'left'), (18301, 'left'),
    (18309, 'left'), (18317, 'left'), (18325, 'left'), (18333, 'left'), (18342, 'left'), (18350, 'left'), (18358, 'left'), (18366, 'left'), (18374, 'left'), (18382, 'left'), (18390, 'left'),
    (18398, 'left'), (18406, 'left'), (18414, 'left'), (18423, 'left'), (18431, 'left'), (18439, 'left'), (18447, 'left'), (18455, 'left'), (18463, 'left'), (18471, 'left'), (18479, 'left'),
    (18487, 'left'), (18495, 'left'), (18504, 'left'), (18512, 'left'), (18520, 'left'), (18528, 'left'), (18536, 'left'), (18544, 'left'), (18552, 'left'), (18560, 'left'), (18568, 'left'),
    (18576, 'left'), (18585, 'left'), (18593, 'left'), (18601, 'left'), (18609, 'left'), (18617, 'left'), (18625, 'left'), (18633, 'left'), (18641, 'left'), (18649, 'left'), (18657, 'left'),
    (18666, 'left'), (18674, 'left'), (18682, 'left'), (18690, 'left'), (18698, 'left'), (18706, 'left'), (18714, 'left'), (18722, 'left'), (18730, 'left'), (18738, 'left'), (18747, 'left'),
    (18755, 'left'), (18763, 'left'), (18771, 'left'), (18779, 'left'), (18787, 'left'), (18795, 'left'), (18803, 'left'), (18811, 'left'), (18819, 'left'), (18828, 'left'), (18836, 'left'),
)
# … and the pale line of every leg as it is seen from the valley
FJERN = (
    (14830, 'right'), (14842, 'right'), (14854, 'right'), (14866, 'right'), (14878, 'right'), (14890, 'right'), (14902, 'right'), (14914, 'right'), (14926, 'right'), (14938, 'right'),
    (14950, 'right'), (14962, 'right'), (14974, 'right'), (14998, 'left'), (15010, 'left'), (15022, 'left'), (15034, 'left'), (15046, 'left'), (15058, 'left'), (15070, 'left'),
    (15082, 'left'), (15094, 'left'), (15106, 'left'), (15118, 'left'), (15130, 'left'), (15142, 'left'), (15154, 'left'), (15166, 'left'), (15178, 'left'), (15190, 'left'), (15202, 'left'),
    (15214, 'left'), (15226, 'left'), (15238, 'left'), (15250, 'left'), (15262, 'left'), (15334, 'right'), (15346, 'right'), (15358, 'right'), (15370, 'right'), (15382, 'right'),
    (15394, 'right'), (15406, 'right'), (15418, 'right'), (15430, 'right'), (15442, 'right'), (15454, 'right'), (15466, 'right'), (15478, 'right'), (15490, 'right'), (15502, 'right'),
    (15514, 'right'), (15526, 'right'), (15538, 'right'), (15550, 'right'), (15562, 'right'), (15574, 'right'), (15586, 'right'), (15598, 'right'), (15610, 'right'), (15622, 'right'),
    (15634, 'right'), (15646, 'right'), (15658, 'right'), (15670, 'right'), (15682, 'right'), (15694, 'right'), (15706, 'right'), (15718, 'right'), (15730, 'right'), (15742, 'right'),
    (15754, 'right'), (15850, 'left'), (15862, 'left'), (15874, 'left'), (15886, 'left'), (15898, 'left'), (15910, 'left'), (15946, 'left'), (15958, 'left'), (15970, 'left'),
    (15982, 'left'), (15994, 'left'), (16114, 'right'), (16126, 'right'), (16138, 'right'), (16150, 'right'), (16162, 'right'), (16174, 'right'), (16186, 'right'), (16198, 'right'),
    (16210, 'right'), (16222, 'right'), (16234, 'right'), (16246, 'right'), (16258, 'right'), (16270, 'right'), (16282, 'right'), (16294, 'right'), (16306, 'right'), (16462, 'right'),
    (16474, 'right'), (16618, 'left'), (16738, 'right'), (16750, 'right'), (16762, 'right'), (16774, 'right'), (16786, 'right'), (16798, 'right'), (16810, 'right'), (16822, 'right'),
    (16834, 'right'), (16846, 'right'), (16858, 'right'), (16870, 'right'), (16882, 'right'), (16894, 'right'), (16906, 'right'), (16930, 'right'), (16942, 'right'), (16954, 'right'),
    (16966, 'right'), (16978, 'right'), (17098, 'left'), (17110, 'left'), (17122, 'left'), (17134, 'left'), (17146, 'left'), (17158, 'left'), (17170, 'left'), (17182, 'left'),
    (17194, 'left'), (17206, 'left'), (17218, 'left'), (17230, 'left'), (17242, 'left'), (17254, 'left'), (17266, 'left'), (17278, 'left'), (17290, 'left'), (17302, 'left'), (17314, 'left'),
    (17326, 'left'), (17338, 'left'), (17350, 'left'), (17362, 'left'), (17374, 'left'), (17386, 'left'), (17494, 'right'), (17506, 'right'), (17518, 'right'), (17530, 'right'),
    (17542, 'right'), (17554, 'right'), (17566, 'right'), (17578, 'right'), (17590, 'right'), (17602, 'right'), (17614, 'right'), (17626, 'right'), (17638, 'right'), (17650, 'right'),
    (17662, 'right'), (17674, 'right'), (17686, 'right'), (17698, 'right'), (17710, 'right'), (17722, 'right'), (17734, 'right'), (17746, 'right'), (17758, 'right'), (17770, 'right'),
    (17782, 'right'), (17794, 'right'), (17806, 'right'), (17818, 'right'), (17830, 'right'), (17842, 'right'), (17854, 'right'), (17866, 'right'), (17878, 'right'), (17890, 'right'),
    (17902, 'right'), (17914, 'right'), (17926, 'right'), (17938, 'right'), (17950, 'right'), (17962, 'right'), (17974, 'right'), (17986, 'right'), (17998, 'right'), (18010, 'right'),
    (18022, 'right'), (18034, 'right'), (18046, 'right'), (18058, 'right'), (18070, 'right'), (18082, 'right'), (18094, 'right'), (18106, 'right'), (18118, 'right'), (18130, 'right'),
    (18142, 'right'), (18226, 'left'), (18238, 'left'), (18250, 'left'), (18262, 'left'), (18274, 'left'), (18286, 'left'), (18298, 'left'), (18310, 'left'), (18322, 'left'),
    (18334, 'left'), (18346, 'left'), (18358, 'left'), (18370, 'left'), (18382, 'left'), (18394, 'left'), (18406, 'left'), (18418, 'left'), (18430, 'left'), (18442, 'left'), (18454, 'left'),
    (18466, 'left'), (18478, 'left'), (18490, 'left'), (18502, 'left'), (18514, 'left'), (18526, 'left'), (18538, 'left'), (18550, 'left'), (18562, 'left'), (18574, 'left'), (18586, 'left'),
    (18598, 'left'), (18610, 'left'), (18622, 'left'), (18634, 'left'), (18646, 'left'), (18658, 'left'), (18670, 'left'), (18682, 'left'), (18694, 'left'), (18706, 'left'), (18718, 'left'),
    (18730, 'left'), (18742, 'left'), (18754, 'left'), (18766, 'left'), (18778, 'left'), (18790, 'left'), (18802, 'left'), (18814, 'left'), (18826, 'left'), (18838, 'left'),
)


def trollstigen():
    END = (len(line('trollstigen')) - 1) * 10; FIN = END - 60; R = random.Random(112); RAU, CAMP, HP, FOSS, VIEW = 1440, 9870, 14980, 16345, 19030
    HAIR = ((14980, 'Brandlisvingen'), (15270, 'Grustaksvingen'), (15780, 'Fivasvingen'), (16010, 'Kjelstadsvingen'), (16650, 'Nikkasvingen'), (17010, 'Langdalsvingen'), (17430, 'Uri Martin Svingen'), (18180, 'Bispesvingen'))
    S = base('trollstigen', 'Trollstigen', 'Møre og Romsdal, Norway',
             'The trolls’ ladder. From the station at Åndalsnes, up the green valley of the Istra with Trolltindene standing over it, to a wall at the end that looks like the end of the world. Eleven hairpins have been hung on it, with a waterfall coming down through the middle of them and a stone bridge across the spray. Half past nine on a midsummer evening, the sun still on the peaks.', 11202, ['models/norge/troll.json'])
    S['osm'].update(corridorM=1500); S['places'].update(buildingsM=400, trimM=5.2, none=[[62.45396, 7.66453, 14]]); S['terrainBuild'].update(padM=8000)
    S['sound'] = {'note': 'the river, cuckoos in the birches, sheep bells; Stigfossen growing to a roar; a crowd at the top', 'base': {'woods': .45, 'open': .35}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 27, 'az': 305}, 'windowM': 5000, 'tune': {'exposure': 1.2, 'top': '#4690d6', 'horizon': '#f3e2c4', 'sun': '#ffe2b4', 'hemiSky': '#e8f0f8', 'hemiGround': '#a9b290', 'hemiI': 1.75, 'sunI': 1.45}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .07, 'warm': .05, 'lift': .035, 'sun': 1.14, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#86a64e', 'meadow': '#94b257', 'rock': '#6c7275', 'cliff': '#5f666a', 'cutRock': '#71777a', 'scree': '#82878a', 'sand': '#a5a296', 'water': '#3a7f8a', 'shallowWater': '#74b0b0', 'snow': '#f7f3f0', 'forest': '#4c7038', 'canopy': '#426632', 'shrub': '#6c8344', 'hay': '#a8b05c', 'farmland': '#86a24c', 'village': '#8f937c', 'villageAmount': .45, 'farTint': '#9fb2c4', 'farTintAmount': .22, 'alpineScree': 1.1, 'turfNeutral': .5}; S['palette'].pop('argillite', None)   # (its red and green bands are Glacier's rock, not Romsdal's gneiss)
    S['snowLineM'], S['treelineM'] = 1080, 620
    # the valley floor climbs so gently that its woods are told apart by height: alder by the Rauma, birch, pine on the moraine, rowan and birch by the camp, an alder swamp, birch with
    #  the mountain's blocks in it, then birch scrub [deep polish, 18 Dec 2026]
    S['vegetation'] = bush([{'maxM': 16, 'mix': {'older': .5, 'bjork': .4, 'rogn': .1}}, {'maxM': 24.5, 'mix': {'bjork': .92, 'rogn': .08}}, {'maxM': 28.5, 'mix': {'furu': .8, 'bjork': .2}}, {'maxM': 34, 'mix': {'bjork': .7, 'rogn': .3}}, {'maxM': 43, 'mix': {'older': .75, 'bjork': .25}}, {'maxM': 125, 'mix': {'bjork': .9, 'rogn': .1}}, {'maxM': 200, 'mix': {'bjork': .5, 'furu': .3, 'rogn': .2}}, {'mix': {'bjork': .85, 'rogn': .15}}], {'bjork': .6, 'rogn': .4}, {'bjork': .75, 'older': .25}, {'furu': 1}, ('bregne', 'gress', 'geitrams', 'gress', 'blabar', 'eng', 'gress'), [['gress', .6], ['eng', .74], ['bregne', 1]], forestDensity=.8, vergeDensity=.95, coverBoost=1.5)
    Z = S['vegetation']['zones']; Z['roles'] = {**Z['roles'], 'creekShrub': 'bregne', 'dryShrub': 'gress', 'moistShrub': ['bregne', 'gress'], 'krummholz': ['gress', 'bregne'], 'chute': ['bregne', 'gress'], 'openPlant': ['gress', 'gress'], 'dryPlant': 'gress'}; Z['swap'] = {**Z['swap'], 'shrub0': 'bregne', 'shrub1': 'bregne', 'paintbrush': 'blaklokke', 'lupine': 'gress', 'sage': 'gress', 'beargrass': 'gress'}
    Z['grasses'] = {**Z['grasses'], 'alpine': [['gress', .82], ['bregne', .92], ['myrull', 1]], 'subalpine': [['gress', .68], ['bregne', 1]]}
    S['vegetation']['windows'].update(at=[5200, 6900, 7900, CAMP, 11250, 12200, 13200, 14600]); S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w_} for a, b, w_ in ((9380, 9800, 70), (11080, 11420, 60), (10380, 10560, 36), (11940, 12160, 32), (12340, 12560, 36), (12780, 13260, 44), (13800, 14920, 58), (14920, 15800, 34), (15800, END, 18))]
    S['suite'] = wood(.2, 'birch and alder along the Istra, pine on the moraines; willow and bare rock on the wall', .34, ['#86a24e', '#94b05a', '#769244', '#a0a858'], .07)
    S['vista'] = {'rock': {'ribs': 1.3, 'ledges': .5, 'scree': .9, 'cuts': .8}, 'snow': {'gullies': 1.3, 'ledges': .9, 'blanket': .5}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .12, 'rangeM': 18000, 'falloffM': 1500, 'blue': .4}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 12, 'minM': 6000, 'maxM': 16000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 6000, 'fogFarM': 80000, 'airDensity': .00004, 'airFalloff': .001, 'haze': .08}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A midsummer evening', 'clouds': 'Cloud on Trolltindene', 'rain': 'Romsdal rain'}}
    S['farLand'] = {'file': 'routes/scenes/trollstigen-far.json', 'nearM': 7200, 'holeM': 4600, 'visibilityM': 90000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.14, 'warm': .04, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 4200, surface='fresh', tone=1.1, pavedM=6.8, centre=1), w(4200, 13800, pavedM=6.2, centre=.7, patches=.2), w(13800, END, pavedM=5.8, centre=0, patches=.4)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .7, 'color': '#a9a79b', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Trollstigen', 'fromM': 9900, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 13900, 'toM': 18600, 'density': .4}]
    S['bridges'] = [{'fromM': 1360, 'toM': 1520, 'style': 'haunch', 'piers': [1410, 1470], 'haunchM': 30}, {'fromM': 4170, 'toM': 4230, 'style': 'haunch', 'piers': [], 'haunchM': 30}, {'fromM': 16324, 'toM': 16364, 'style': 'quay'}]; S['bridgeColors'] = {'structure': '#7b7a74', 'rail': '#8b9294'}
    S['mountainRoad'].update(tunnels=[{'name': 'Vangentunnelen', 'fromM': 700, 'toM': 740, 'valleySide': 1}], waterfalls=[{'name': 'Stigfossen', 'lat': 62.4577, 'lon': 7.6727, 'upM': 260, 'downM': 330, 'widthM': 34, 'wetM': 50, 'bold': 1, 'liftM': 3.5}] + falls('trollstigen', ((9000, 16000),), R, n=20, reach=(260, 1300), gap=300),
        guardwalls=[{'fromM': 13900, 'toM': 18700, 'dropM': 2.5, 'stones': ['#7d807d', '#8b8e89', '#6f7370', '#979a92', '#85857a', '#757a7c'], 'mortar': '#565a56', 'gaps': [{'fromM': 16322, 'toM': 16364}]}], culverts={'fromM': 4300, 'toM': 16300, 'minDepthM': 2, 'maxCount': 40}, chevrons={'fromM': 900, 'chevronDeg': 55}, snowbanks=[{'lat': 62.4545, 'lon': 7.6640, 'radiusM': 420, 'count': 34}])
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 6.6, 'toM': 8800}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 1300, 'preset': 'andalsnes'}, {'fromM': 1300, 'preset': 'fjord'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 1300, 'widthM': 1.6, 'frontM': 24, 'reachM': 700, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 680]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 16, 'color': '#a9a79e', 'pattern': 'slab'}, {'fromM': FIN - 200, 'toM': END, 'reachM': 11, 'color': '#8d8c84', 'pattern': 'slab'}]
    S['paving'] += [{'fromM': a, 'toM': b, 'reachM': 12, 'color': '#85847c', 'pattern': 'plain'} for a, b in ((9812, 9874), (14362, 14410))]   # (the camping's yard and the Isterdalen lay-by: not `lookouts`, which are three draw calls each all along the route)
    S['raceDay'] = race(FIN, END, [(0, 180, .7, 2, .8, 'Åndalsnes'), (CAMP + 14, CAMP + 110, .4, 2, .82, 'Trollstigen camping'), (FOSS - 110, FOSS - 30, .8, 2, .93, 'Stigfossen'), (FOSS + 30, FOSS + 110, .8, 2, .93, 'Stigfossen'), (18120, 18260, .7, 2, .92, 'Bispesvingen'), (FIN - 420, FIN - 120, .45, 1, .94, 'Trollstigen'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['TROLL!', 'TROLLSTIGEN', 'ELLEVE SVINGER', 'BISPEN', 'ÅNDALSNES'], 112, [NO, KNIT, NO, NO, SEA], kom=[(18700, 'Trollstigen')])
    for c in S['raceDay']['crowd']:   # (the terrace and the view stay open on the left; the barriers only at the line)
        if c['name'] == 'Trollstigen': c['sides'] = 'right'
    S['raceDay']['barriers'] = [{'fromM': a, 'toM': b} for a, b in ((0, 180), (CAMP + 12, CAMP + 112), (FOSS - 112, FOSS - 26), (FOSS + 28, FOSS + 112), (18118, 18262), (FIN - 110, END))] + [{'fromM': FIN - 422, 'toM': FIN - 110, 'sides': 'right'}]   # (a fan behind a barrier stands clear of the road's sloping shoulder)
    S['boards'] = [info(50, 'Trollrittet', f'Trollstigen {END / 1000:.1f} km'), town(260, 'Åndalsnes'), info(4120, 'Trollstigen', '15 km · 12 %'), info(CAMP - 120, 'Isterdalen'), info(13900, 'Trollstigen', '11 hairpins · 12 %')] + [info(m - 26, n, f'Sving {i + 1}', side=('right', 'left')[i % 2]) for i, (m, n) in enumerate(HAIR)] + [info(FOSS - 130, 'Stigfossen', '320 m'), alt(FIN - 160, 'Trollstigen', 700)]
    P = S['place']; side = I.uphill('trollstigen', .6); up = lambda m: side(m) or 'left'; PK = lambda m, q: spot(line('trollstigen'), math.cos(math.radians(line('trollstigen')[0][0])) * 111320, m, q)
    # the summits, drawn sharper than the map's 40 m grid knows them: Bispen and Kongen over the bends on the west, Trolltindene's teeth all down the east side
    P += [pinned('no_bispen', 62.4618, 7.6500, 60, yAbs=1322), pinned('no_kongen', 62.4726, 7.6396, 20, yAbs=1440)] + [pinned('no_trolltind', a, b, c, yAbs=y, scale=k) for a, b, c, y, k in ((62.4858, 7.7176, 30, 1655, 1.1), (62.4810, 7.7306, 70, 1600, 1), (62.4726, 7.6994, 10, 1520, .9), (62.4618, 7.7514, 60, 1690, 1.1), (62.4498, 7.7072, 100, 1490, .9))]
    # Åndalsnes: the station, the red train and the climbing centre stand on the fjord's side of the town, where they are; the troll by the road
    (a, b), (c, d), (e, f) = PK(24, 178), PK(30, 192), PK(120, 205); P += [pinned('no_stasjon', a, b, 345, clearM=16), pinned('no_tog', c, d, 345, clearM=8), pinned('no_tindesenter', e, f, 165, clearM=26)]
    P += [put('no_troll', m, sd, l, rot=r, clearM=5, unlessBuilt=4, scale=k) for m, sd, l, r, k in ((206, 'right', 11, -25, .8), (CAMP - 54, 'right', 23, -30, 1.25), (13786, 'right', 11, -35, 1), (FIN - 168, 'left', 17, 20, 1))] + [put('no_skilt', m, 'right', 5.6, facing='along', rot=180, unlessBuilt=1) for m in (4330, 9560, 13960)]
    # the farms of Isterdalen, at their own places: the long house, the barn and its ramp, the storehouse, bales and a tractor in the yard
    for k, (m, sd, l, gard, barn) in enumerate(((4534, 'right', 27, 'no_laan', 0), (5448, 'right', 26, 'no_laan', 38), (5935, 'right', 24, 'no_laan', 44), (6574, 'right', 24, 'no_laan', 40), (7700, 'left', 21, 'no_laan', 0), (9135, 'right', 24, 'no_laan', 36))):
        t = 1 if sd == 'right' else -1; P += [put(gard, m, sd, l, rot=t * (14, 22, 8)[k % 3], clearM=11, unlessBuilt=8), put('no_flagg', m + 14, sd, l - 9, unlessBuilt=2), put('no_stabbur', m - 22, sd, l + 2, rot=t * 26, clearM=6, unlessBuilt=6)]
        if barn: P += [put('no_fjos', m + 40, sd, barn, rot=t * (48, 62, 35)[k % 3], clearM=15, unlessBuilt=10)]
    P += [put('no_baller', m, sd, l, facing='along', rot=r, clearM=6, unlessBuilt=5) for m, sd, l, r in ((4640, 'right', 14, 80), (5330, 'left', 13, 95), (5610, 'right', 18, 75), (6060, 'right', 20, 88), (6690, 'right', 17, 100), (9290, 'right', 18, 80), (9450, 'right', 22, 95))]
    walls = lambda a, b, sd, l=7.6: [put('no_steingard', round(a + 6.35 * k, 1), sd, l, facing='along', rot=90, unlessBuilt=3) for k in range(int((b - a) / 6.35)) if k % 23 not in (9, 10)]
    for a, b, sd in ((4420, 4500, 'right'), (4580, 4790, 'right'), (5200, 5420, 'left'), (6000, 6190, 'right'), (6480, 6560, 'left'), (9190, 9420, 'right'), (9560, 9740, 'left'), (11120, 11400, 'right')): P += walls(a, b, sd)
    P += fences(R, [(2300, 2700, 'left'), (5500, 5700, 'right'), (7740, 8020, 'left'), (10420, 10700, 'left')]) + [put('no_sau', m, sd, l, clearM=7, unlessBuilt=6) for m, sd, l in ((2500, 'left', 18), (5640, 'right', 16), (6620, 'right', 18), (9330, 'right', 24), (9620, 'left', 13), (11240, 'right', 15), (18990, 'left', 14), (19030, 'left', 17))]
    # Soggesetra and Bøsetra: the summer farms' log huts on their clearings
    P += [put('no_stabbur', m, sd, l, rot=r, clearM=7, unlessBuilt=6) for m, sd, l, r in ((9640, 'left', 15, 12), (11215, 'right', 20, 20), (11262, 'right', 24, -14), (13225, 'right', 22, 30))]
    # Trollstigen camping: the turf-roofed inn, its row of log cabins, tents on the meadow
    P += [put('no_tunet', CAMP + 24, 'right', 29, rot=8, clearM=44, unlessBuilt=0), put('no_hytterad', CAMP + 78, 'right', 22, rot=-4, clearM=17, unlessBuilt=0), put('no_telt', CAMP - 88, 'right', 18, rot=6, clearM=9), put('no_telt', CAMP - 112, 'right', 25, rot=200, clearM=9)] + [put('no_bobil', CAMP - 86 + 8 * k, 'right', 32 + (k % 2) * 2, rot=20 + 9 * k, clearM=4) for k in range(5)]
    # fallen blocks in the birch wood under the wall: green with moss low down, bare grey higher up
    for m in every(11560, 13840, 37):
        if any(abs(m - x) < 30 for x in (11700, 12548, 13225, 13786)) or 13560 < m < 13760 or R.random() < .25: continue
        P += [put('no_urb' if m < 13000 or R.random() < .4 else 'no_ur', m, up(m), round(9.8 + R.random() * 1.2, 1), roadYM=-.7, rot=round(R.uniform(-12, 12)), scale=round(R.uniform(.8, 1.15), 2), clearM=5, unlessBuilt=3)]
    # the bends: dry-stone walls where the road is built up, living rock where it is cut in, blocks at rest between (read off the ground as it is drawn: on the bank's own side)
    for a, m, n, st, sd, k in MURAR: P += [put(f'no_{a}', round(m + (st / 2 if st else 4 * k) + i * st, 1), sd, {'mur': 8.0, 'murb': 5.25, 'murc': 5.25, 'bergvegg': 9.2, 'ur': 10.4}[a], roadYM=-.62, lean=a != 'ur', clearM=3, **({'scale': .72} if a == 'bergvegg' and i % 2 else {'scale': k} if k != 1 else {}), **({'overRoad': True} if a in ('murb', 'murc') else {})) for i in every(n)]
    P += [put('no_ur', m - 3, sd, 11.2, rot=R.randint(-15, 15), roadYM=-.7, scale=.72, clearM=3) for (a0, m0, n0, *_), (a, m, n, st, sd, k) in zip(MURAR, MURAR[1:]) if a == 'mur' and n > 3 and a0 != 'mur' and not any(abs(m - h) < 24 for h, _ in HAIR)]   # (where a wall begins: the blocks it was built from)
    P += [put('no_murb', m, 'right', 5.5, roadYM=-.62, lean=True, clearM=3, scale=k, overRoad=True) for m, k in ((15951.5, 1.22), (16521.5, 1.02))] + [put('no_murb', 16509, 'right', 8.3, facing='along', rot=180, roadYM=-.62, clearM=3, scale=.72)] + [put('no_ur', 16501, 'right', 10.5, rot=20, roadYM=-.7, scale=.8, clearM=3)]   # (two short pieces where the road bends against the wall)
    # … and below the road, on the drop's side: the pale terraces that carry each leg, seen zigzagging up the headwall from the valley
    P += [put('no_mur', m, sd, 15.2, rot=180, roadYM=-4.3, lean=True, clearM=3) for m, sd in UNDER] + [put('no_murlinje', m, sd, 11, rot=180, roadYM=0, lean=True) for m, sd in FJERN]
    # Stigfossen's bridge in natural stone; the platforms over the drop, the great one far out on the edge, where the bends below look up to it
    P += [put('no_stigbru', FOSS, 'right', 0, facing='along', rot=90, roadYM=0, lean=True, overRoad=True), put('no_plattform', 18640, 'left', 17, rot=180, roadYM=-.5, clearM=6), put('no_plattform', 18935, 'left', 18, rot=170, roadYM=-.6, clearM=6)]
    a, b = PK(18961, -171); P += [pinned('no_plattform', a, b, 22, y=5, scale=1.2, clearM=8)]
    P += [put('no_senter', 19212, 'left', 25, clearM=42, unlessBuilt=0, roadYM=-.35)] + [put('no_varde', m, sd, l, clearM=3, unlessBuilt=3) for m, sd, l in ((18820, 'left', 12), (19010, 'right', 12), (19120, 'left', 14), (FIN - 90, 'right', 15), (FIN + 30, 'right', 13))]
    P += [put('no_ur' if k % 3 else 'no_bergvegg', m, sd, 12 + 3 * (k % 2), rot=(k * 37) % 50 - 25, clearM=5, unlessBuilt=3) for k, (m, sd) in enumerate(((18870, 'right'), (18905, 'right'), (18960, 'right'), (19005, 'right'), (19045, 'right'), (19085, 'right'), (19098, 'left'), (FIN - 10, 'right'), (FIN + 45, 'right')))]
    P += [put('no_vaffel', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((100, 'right'), (FIN - 64, 'right'))] + [put('no_flagg', m, sd, 8, unlessBuilt=2) for m, sd in ((22, 'right'), (CAMP + 44, 'right'), (CAMP - 4, 'right'), (FIN - 24, 'right'), (FIN - 110, 'left'))] + [put('no_benk', m, sd, 9, unlessBuilt=2) for m, sd in ((11650, 'right'), (FIN - 50, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (140, 152, 320, 480, 1800, 3400, 11620, 13700, 13712)]) + parked(R, [(m, 'right') for m in (CAMP - 52, CAMP - 41, CAMP - 34, CAMP - 18, 14368, 14376, 14392, 14404)], lat=7.6) + parked(R, [(m, 'right') for m in (FIN - 330, FIN - 316, FIN - 302, FIN - 270)], lat=7)
    S['visitors'] = {'spots': [{'atM': a, 'side': sd, 'lateralM': l, 'radiusM': r, 'count': n} for a, sd, l, r, n in ((19205, -1, 20, 12, 9), (18640, -1, 20, 4, 5), (FOSS, 1, 6.3, 1.2, 4), (18935, -1, 21, 4, 5), (CAMP + 24, 1, 16, 6, 4))], 'walking': .4, 'kids': .15, 'dogs': .1}
    S['life'].update(eagles=3, ravens=4)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 22, 'side': 'left', 'pushM': 10, 'liftM': 14, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 15900, 'camera': 'chase'}
    from trollstigen import dress      # [trollstigen treatment, 24 Dec 2026] the troll peaks, Stigfossen, bare rock at the bends, the farms, the light: tools/trollstigen/
    return dress(S, {'put': put, 'pinned': pinned, 'info': info, 'town': town, 'walls': walls, 'fences': fences, 'up': up, 'R': random.Random(1936), 'END': END, 'FIN': FIN, 'CAMP': CAMP, 'FOSS': FOSS})


# ====================================================================================== Dalsnibba
def dalsnibba():
    END = (len(line('dalsnibba')) - 1) * 10; FIN = END - 60; R = random.Random(113); HOT, FLY, KNU, HALF, DJU, TOLL = 1000, 3670, 5410, 10000, 15740, 16300
    S = base('dalsnibba', 'Dalsnibba', 'Møre og Romsdal, Norway',
             'From the fjord to the sky, fourteen hundred and sixty metres without a rest. Geiranger’s quay with a white ship lying off it, past the old hotel and the farms, round the Knuten loop, over a pass of bare rock where the lake still has ice on it, and then the toll road: ten per cent between walls of old snow to a steel platform with the fjord, tiny and blue, right below your wheel. Too much in one go? Start halfway up.', 11303, ['models/norge/geiranger.json'])
    S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=400, trimM=5.2, powerM=0, none=[[62.03045, 7.27682, 14], [62.09884, 7.20714, 12]]); S['terrainBuild'].update(padM=8000, spotHeights=road_spots('dalsnibba', ((0, 260),)), spotReachM=22)
    S['sound'] = {'note': 'a ship’s horn, gulls on the quay, falls on both sides; meltwater under snow; wind; a crowd at the top', 'base': {'woods': .35, 'open': .4}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 34, 'az': 118}, 'windowM': 5000, 'tune': {'exposure': 1.1, 'top': '#2f78c4', 'horizon': '#d4e4ee', 'sun': '#fff2dc', 'hemiSky': '#e6f0f8', 'hemiGround': '#8f9a80', 'hemiI': 1.3, 'sunI': 1.1}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .08, 'warm': .04, 'lift': .015, 'sun': 1.1, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#75934a', 'meadow': '#839f50', 'rock': '#86898a', 'cliff': '#7c8082', 'cutRock': '#8e9192', 'scree': '#96999a', 'sand': '#a9a79c', 'water': '#1f6a80', 'shallowWater': '#4fa0a6', 'snow': '#f6f9fc', 'ice': '#cfe4ee', 'forest': '#456a36', 'canopy': '#3c602f', 'shrub': '#687f42', 'hay': '#a0aa5a', 'farmland': '#7f9c4a', 'village': '#8f937f', 'villageAmount': .45, 'farTint': '#9db4cc', 'farTintAmount': .34, 'alpineScree': 1.5, 'turfNeutral': .8}
    S['snowLineM'], S['treelineM'] = 1230, 760
    S['vegetation'] = bush([{'maxM': 300, 'mix': {'bjork': .55, 'older': .22, 'rogn': .15, 'furu': .08}, 'wet': {'older': .6, 'bjork': .4}}, {'mix': {'bjork': .85, 'rogn': .15}}], {'bjork': .55, 'rogn': .45}, {'bjork': .75, 'older': .25}, {'furu': 1}, ('bregne', 'eng', 'blaklokke', 'gress', 'blabar', 'smorblomst', 'lyng'), [['gress', .5], ['eng', .8], ['lyng', 1]], forestDensity=.8, vergeDensity=.95, coverBoost=2.0)
    S['vegetation'].update(bareAboveM=960, bareKeep=.12); S['vegetation']['zones'].update(bareAboveM=990, bare='stein0')
    S['vegetation']['windows'].update(at=[600, 1500, 2500, FLY, KNU, 7000, 8200]); S['viewLanes'] = [{'fromM': 900, 'toM': 5600, 'widthM': 14}, {'fromM': TOLL, 'toM': END, 'widthM': 20}]
    S['suite'] = wood(.22, 'birch, alder and rowan up to 700 m, willow scrub above it, then rock, heather and old snow', .32, ['#7f9c4c', '#8da856', '#708c44', '#98a058'], .05)
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .5, 'scree': .5, 'cuts': .6}, 'snow': {'gullies': .95, 'ledges': .65, 'blanket': .6}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .03, 'rangeM': 40000, 'falloffM': 1500, 'blue': .8}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 8, 'minM': 9000, 'maxM': 18000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 14000, 'fogFarM': 160000, 'airDensity': .000015, 'airFalloff': .0018, 'haze': .06}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A cool clear morning', 'clouds': 'Cloud in the fjord', 'rain': 'Sleet at the top'}}
    S['farLand'] = {'file': 'routes/scenes/dalsnibba-far.json', 'nearM': 9400, 'holeM': 6800, 'visibilityM': 110000}; S['water'] = {'lakeReachM': 5000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.24, 'warm': .05, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 700, surface='fresh', tone=1.1, warm=.01, pavedM=6.2, centre=.4), w(700, TOLL, pavedM=6.4, centre=.85, patches=.25), w(TOLL, END, pavedM=5.8, centre=0, patches=.35)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .6, 'color': '#868a8b'}
    S['verge']['markers']['climbs'] = [{'name': 'Dalsnibba', 'fromM': 100, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 11000, 'toM': 19400, 'density': .35}]
    S['mountainRoad'].update(waterfalls=falls('dalsnibba', ((300, 9500),), R, n=20, reach=(220, 1200), gap=320), guardwalls=[{'fromM': 900, 'toM': TOLL, 'dropM': 3, 'openAtBuildingsM': 14}, {'fromM': TOLL + 60, 'toM': FIN - 90, 'dropM': 2.5}], culverts={'fromM': 900, 'toM': END, 'minDepthM': 2, 'maxCount': 50}, chevrons={'fromM': 700, 'chevronDeg': 55},
        snowbanks=[{'lat': la, 'lon': lo, 'radiusM': r, 'count': n} for (la, lo, _), r, n in ((line('dalsnibba')[1180], 500, 14), (line('dalsnibba')[1420], 500, 20), (line('dalsnibba')[1640], 450, 26), (line('dalsnibba')[1860], 420, 30))])
    S['buildingKit'] = kit([{'preset': 'fjord'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 800, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 420]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 140, 'reachM': 18, 'color': '#a9a79e', 'pattern': 'slab'}, {'fromM': FIN - 140, 'toM': END, 'reachM': 22, 'color': '#9c9d9a', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 200, .7, 2, .82, 'Geiranger'), (HOT - 50, HOT + 60, .5, 2, .85, 'Hotel Union'), (FLY - 60, FLY + 60, .5, 2, .88, 'Flydalsjuvet'), (HALF - 60, HALF + 80, .4, 2, .84, 'Halvvegs'), (DJU - 60, DJU + 60, .4, 2, .86, 'Djupvatnet'), (FIN - 700, FIN - 260, .5, 2, .92, 'Dalsnibba'), (FIN - 260, FIN - 110, 1.0, 3, .95, 'Dalsnibba'), (FIN - 110, END, 1.4, 3, .97, 'Finish')], ['FRÅ FJORDEN', 'TIL FJELLS', 'DALSNIBBA', 'GEIRANGER ♥', '1476!'], 113, [NO, SNOW, NO, KNIT, NO], kom=[(FIN - 8, 'Dalsnibba')])
    S['boards'] = [info(50, 'Frå fjord til fjell', f'Dalsnibba {END / 1000:.1f} km'), town(300, 'Geiranger'), info(HOT + 160, 'Dalsnibba', '19 km · 7.7 %'), info(FLY - 130, 'Flydalsjuvet'), info(KNU - 110, 'Knuten'), alt(HALF + 40, 'Halvvegs', 700, side='right'), info(12900, 'Djupvatnet', '3 km'), alt(DJU + 80, 'Djupvasshytta', 1038), info(TOLL - 60, 'Nibbevegen', '4 km · 10 %'), alt(FIN - 130, 'Dalsnibba', 1476)]
    P = S['place']; side = I.uphill('dalsnibba', .6); up = lambda m: side(m) or 'left'; dn = lambda m: 'left' if up(m) == 'right' else 'right'
    P += [pinned('no_cruise', 62.10440, 7.19620, 118, yAbs=-.3), pinned('no_ferje', 62.10270, 7.19660, 150, yAbs=-.2), pinned('no_skoyteb', 62.10190, 7.20330, 130, yAbs=.1)]
    P += [put('no_hotell', HOT, up(HOT), 40, clearM=24, unlessBuilt=0), pinned('no_atte', 62.09884, 7.20714, 250, clearM=12), pinned('no_hytte', 62.03045, 7.27682, 300, clearM=14), put('no_hytte', HALF + 10, up(HALF + 10), 24, clearM=14, unlessBuilt=6), put('no_bom', TOLL + 70, 'right', 5.6, clearM=3), put('no_skywalk', FIN + 10, 'left', 15, rot=180, clearM=8)]
    P += [put(a, m, sd, l, clearM=8, unlessBuilt=7) for a, m, sd, l in (('no_husb', 1500, 'left', 22), ('no_hus', 1850, 'right', 22), ('no_husc', 2250, 'left', 22), ('no_hus', 2900, 'right', 22), ('no_husb', 3300, 'left', 22), ('no_hus', 4700, 'left', 22))] + [put('no_stabbur', m, sd, 18, clearM=7, unlessBuilt=6) for m, sd in ((1560, 'left'), (2960, 'right'), (4760, 'left'), (6600, 'right'))] + [put('no_naust', m, sd, 18, clearM=6, unlessBuilt=5) for m, sd in ((60, 'left'), (74, 'left'))]
    P += [put('no_snokant', round(m, 1), sd, round(4.6 + .25 * math.sin(m / 23), 2), roadYM=-.1, lean=True) for a, b, sides in ((13700, 14060, 'u'), (16700, 17160, 'u'), (17400, 17720, 'ud'), (17900, 18420, 'u'), (18700, 19160, 'ud'), (19300, 19700, 'u')) for m in [a + 6 * k for k in range(int((b - a) / 6))] for sd in ([up(m), dn(m)] if sides == 'ud' else [up(m)])]
    P += fences(R, [(1650, 1800, 'left'), (2350, 2600, 'left'), (3000, 3200, 'right'), (4850, 5100, 'left')]) + [put('no_sau', m, sd, 17, clearM=7, unlessBuilt=6) for m, sd in ((1720, 'left'), (2450, 'left'), (3100, 'right'), (5000, 'left'), (7300, up(7300)), (9000, up(9000)), (10600, up(10600)))]
    P += [put('no_varde', m, sd, l, clearM=3, unlessBuilt=3) for m, sd, l in ((11400, 'left', 12), (13300, 'right', 12), (15200, 'left', 13), (FIN - 180, up(FIN - 180), 12), (FIN - 50, 'left', 15))] + [put('no_tind', m, up(m), 24, clearM=9, unlessBuilt=4, y=-3) for m in (8800, 12300, 17250, 18560)]
    P += [put('no_vaffel', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((100, 'right'), (FLY + 20, up(FLY + 20)), (FIN - 80, up(FIN - 80)))] + [put('no_flagg', m, sd, 8, unlessBuilt=2) for m, sd in ((22, 'right'), (HOT - 30, up(HOT)), (HALF - 20, 'right'), (DJU - 30, 'right'), (FIN - 24, 'right'), (FIN - 110, 'left'))] + [put('no_benk', m, sd, 9, unlessBuilt=2) for m, sd in ((FLY - 20, 'right'), (DJU + 40, 'right'), (FIN - 60, 'right'))] + [put('no_postkasse', m, sd, 6.6, unlessBuilt=2) for m, sd in ((1480, 'left'), (2880, 'right'), (4680, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (160, 172, 420, HOT + 90, HOT + 104, 2000, FLY - 90, FLY - 78, 7000, HALF - 90, 12000, DJU - 50, DJU - 38, DJU + 60, FIN - 200, FIN - 186)])
    S['life'].update(eagles=3, ravens=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 22, 'brakeMps2': 4, 'bearingDeg': 330, 'side': 'left', 'pushM': 26, 'liftM': 16, 'pitchDeg': -9, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 18900, 'camera': 'chase'}
    from dalsnibba import dress      # [dalsnibba treatment, 26 Dec 2026] the ship and the falls, bare rock, the lake's ice, the snow, the edge: tools/dalsnibba/
    return dress(S, {'put': put, 'pinned': pinned, 'END': END, 'FIN': FIN})


# ====================================================================================== Lofoten
def lofoten():
    END = (len(line('lofoten')) - 1) * 10; FIN = END - 60; R = random.Random(114); KAK0, KAK1, HAM, BRE, OLE, STV = 10200, 10530, 19900, 20230, 21310, 21520
    GAL = ((15980, 16160), (16330, 16660), (16900, 17040), (17320, 17610))
    S = base('lofoten', 'Lofoten', 'Nordland, Norway',
             'A February night above the Arctic Circle. The plough has been through, the moon is up on the snow, and from the beach at Ramberg the road runs out along the fjord, over the bridge to Moskenesøya and under the great black walls by the sea, through the avalanche galleries, to the red cabins at Hamnøy and Reine with every window lit. Over all of it, green and moving, the northern lights.', 11404, ['models/norge/lofoten.json'])
    S['sea'] = True; S['oceanSide'] = 'left'; S['biome'] = 'coast'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=400, trimM=5.4, powerM=0)
    S['terrainBuild'].update(coastline='w', lakeOffRoadM=24, coastlineAll=True, seaSpots=road_spots('lofoten', ((0, KAK0 - 10), (KAK1 + 10, 20060), (20370, 21380), (21660, END - 10)), step=20), padM=8000, spotHeights=road_spots('lofoten', ((0, KAK0 - 60), (KAK1 + 60, 19800), (20420, 21380), (21700, END - 10))), spotReachM=20)
    S['sound'] = {'note': 'small waves on a shingle beach, a fishing boat coming home, snow underfoot; a crowd round a fire', 'base': {'woods': 0, 'open': .5}}
    S['timeOfDay'] = 'night'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 40, 'az': 150}, 'windowM': 5000, 'night': {'elev': 23, 'az': 162, 'sun': '#c8d8f6', 'sunI': 1.75, 'hemiI': .9, 'hemiSky': '#86a8e4', 'hemiGround': '#44526e', 'top': '#0d2148', 'horizon': '#2f5274', 'exposure': 1.45}, 'tune': {'exposure': 1.0, 'top': '#3f78b4', 'horizon': '#dfe6ee', 'sun': '#ffe9cc', 'hemiSky': '#dfeaf4', 'hemiGround': '#c4ccd6', 'hemiI': 1.1, 'sunI': .9}}
    S['aurora'] = {'strength': 1.35, 'colors': ['#48ff9c', '#a05cff'], 'curtains': [{'bearingDeg': 215, 'spanDeg': 170, 'lowDeg': 7, 'highDeg': 42, 'k': 1}, {'bearingDeg': 165, 'spanDeg': 110, 'lowDeg': 17, 'highDeg': 58, 'k': .5}, {'bearingDeg': 285, 'spanDeg': 130, 'lowDeg': 14, 'highDeg': 52, 'k': .75}, {'bearingDeg': 20, 'spanDeg': 160, 'lowDeg': 12, 'highDeg': 46, 'k': .85}]}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .06, 'warm': 0, 'lift': .02, 'sun': 1.0, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#e2e9f0', 'meadow': '#eaf0f5', 'rock': '#6f7680', 'cliff': '#666d78', 'cutRock': '#7a818a', 'scree': '#b4bec8', 'sand': '#cfd6da', 'water': '#1c4258', 'shallowWater': '#3f7484', 'snow': '#f4f8fc', 'ice': '#d4e6f0', 'forest': '#b4bec4', 'canopy': '#a4aeb4', 'forestFloor': '#dfe6ec', 'shrub': '#c9d0d4', 'hay': '#e6ecf1', 'farmland': '#e4ebf1', 'village': '#dde4ea', 'villageAmount': .4, 'farTint': '#8fa6bc', 'farTintAmount': .3, 'alpineScree': .25, 'turfNeutral': 1}
    S['snowLineM'], S['treelineM'] = -330, 160; S['palette'].pop('argillite', None)   # (snow down to the tide: no summer rock formations, no green cards on the verge)
    S['vegetation'] = bush([{'mix': {'vinterbjork': 1}}], {'vinterbjork': 1}, {'vinterbjork': 1}, {'vinterbjork': 1}, ('frostgress', 'sno0', 'frostgress', 'frostgress'), [['frostgress', .9], ['sno0', 1]], snow=True, forestDensity=.45, vergeDensity=.5, coverBoost=1.0)
    S['vegetation'] = json.loads(json.dumps(S['vegetation']).replace('"sno0"', '"frostgress"').replace('"sno1"', '"frostgress"').replace('"stein0"', '"frostgress"').replace('"stein1"', '"frostgress"'))   # (the pack's snow heaps read as faceted blue stones by moonlight; the plough's banks and the bare rock take their place)
    S['suite'] = wood(.16, 'bare birches in the lee of the farms, frosted grass through the snow', .12, ['#cfd6d2', '#dbe2de', '#bfc8c2', '#e4eaea'], 0)
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .5, 'scree': .2, 'cuts': .7}, 'snow': {'gullies': 1.0, 'ledges': .9, 'blanket': .12}, 'meadow': {'mottle': .2}, 'forest': {'crowns': .2, 'boost': .6}, 'haze': {'strength': .16, 'rangeM': 16000, 'falloffM': 1200, 'blue': .5}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 300}, 'clouds': {'count': 0, 'minM': 9000, 'maxM': 18000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 8000, 'fogFarM': 70000, 'airDensity': .00005, 'airFalloff': .0012, 'haze': .1}
    S['weather'] = {'presets': ['clear', 'clouds', 'snow'], 'labels': {'clear': 'Moon and northern lights', 'clouds': 'Broken cloud', 'snow': 'A snow shower'}}
    S['farLand'] = {'file': 'routes/scenes/lofoten-far.json', 'nearM': 7600, 'holeM': 4800, 'visibilityM': 80000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': -.04, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'tint': [1.16, 1.12, 1.08], 'zones': [w(0, END, pavedM=6.6, centre=.9, patches=.12)]}
    S['groundMesh'].update(easeM=[8, 28], fineRoad=True); S['verge']['markers']['climbs'] = []
    S['bridges'] = [{'fromM': KAK0, 'toM': KAK1, 'style': 'haunch', 'piers': [10310, 10420], 'haunchM': 55}, {'fromM': 20070, 'toM': 20360, 'style': 'haunch', 'piers': [20245, 20310], 'haunchM': 38}, {'fromM': 21390, 'toM': 21650, 'style': 'haunch', 'piers': [21460, 21530, 21600], 'haunchM': 38}]; S['bridgeColors'] = {'structure': '#a4abb2', 'rail': '#c4ccd2'}
    S['mountainRoad'].update(tunnels=[{'name': 'Avalanche gallery', 'fromM': a, 'toM': b, 'valleySide': low('lofoten', (a + b) // 2), 'windows': True, 'rock': ['#aab4c4', '#b6c0ce', '#9ea9ba'], 'turf': ['#eef3fa', '#f4f8fc', '#e6eef7'], 'lining': ['#b0b2b0', '#bcbeba', '#a4a7a6']} for a, b in GAL], guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 2, 'openAtBuildingsM': 12} for a, b in ((1200, KAK0 - 6), (KAK1 + 6, 15970), (17620, 20060), (20370, 21380), (21660, END - 1200))], culverts={'fromM': 900, 'toM': 19500, 'minDepthM': 2.5, 'maxCount': 14}, chevrons={'fromM': 900, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 6.8, 'toM': 9800}
    S['buildingKit'] = kit([{'preset': 'rorbu'}], reachM=4000, dusk=1); S['placeGlow'] = 1.6
    S['raceDay'] = race(FIN, END, [(0, 120, .6, 2, .8, 'Ramberg'), (HAM - 120, HAM + 60, .5, 2, .88, 'Hamnøy'), (OLE - 60, OLE + 60, .4, 2, .86, 'Sakrisøy'), (FIN - 520, FIN - 120, .8, 2, .93, 'Reine'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['REINE ♥', 'NORDLYS', 'SKREI!', 'KALDT?', 'LOFOTEN'], 114, [NO, SNOW, NO, KNIT, ['h', '#4dff9a', '#1f2f5c', '#8a5cff']])
    S['raceDay']['noCrowd'] = [[a - 10, b + 10] for a, b in GAL]
    S['boards'] = [info(50, 'Nordlysrittet', f'Reine {END / 1000:.1f} km'), town(170, 'Ramberg'), info(KAK0 - 120, 'Kåkern bru', 'Moskenesøya'), info(15820, 'Rasfare', 'Avalanche area'), town(HAM - 160, 'Hamnøy'), info(OLE - 120, 'Sakrisøy', 'Rorbuer · tørrfisk'), town(FIN - 900, 'Reine')]
    P = S['place']; side = I.uphill('lofoten', .8); up = lambda m: side(m) or 'right'; dn = lambda m: 'left' if up(m) == 'right' else 'right'
    # the water fronts (m, side, off, kind): 46 m of cabins, quay and boats, every light broken up on the sea; Sakrisøy's are ochre
    VIK = [(3985, 'right', 46, 0), (9620, 'right', 38, 0), (11820, 'right', 38, 0), (13250, 'left', 44, 0), (19790, 'left', 38, 0), (20275, 'right', 36, 0), (20915, 'left', 38, 1), (21150, 'right', 40, 1), (22130, 'left', 48, 0), (23010, 'left', 38, 0), (23560, 'left', 50, 0), (24190, 'left', 56, 0), (24665, 'right', 64, 0), (25040, 'left', 62, 0)]
    Q = line('lofoten'); kq = math.cos(math.radians(Q[0][0])) * 111320
    def afloat(asset, m, sd, q, y, rot=0, **o):   # at a height over the sea, its front to the road (put() stands a model on the ground under it: here the sea bed)
        g = 1 if sd == 'right' else -1; (a, b), (c, d) = spot(Q, kq, m - 25, 0), spot(Q, kq, m + 25, 0); la, lo = spot(Q, kq, m, g * q); return pinned(asset, round(la, 6), round(lo, 6), round(math.degrees(math.atan2((d - b) * kq, (c - a) * 110950)) - 90 * g - rot, 1), yAbs=y, **o)
    NAUST = [(1060, 'right', 52, 1.9), (5250, 'right', 52, .9), (6580, 'right', 48, .9), (7895, 'right', 33, .9), (12492, 'left', 36, 1.7), (13960, 'left', 32, .8), (14630, 'left', 42, .8), (21080, 'right', 36, 1.8)]
    P += [afloat(('no_rorbuvik', 'no_gulvik')[k], m, sd, q, .5, clearM=20) for m, sd, q, k in VIK]; free = lambda m, q, d=62: all(abs(m - a) > d or (q > 0) != (sd == 'right') for a, sd, *_ in VIK + NAUST)
    one = [s for s in water('lofoten', ((2900, 9800), (11000, 15800), (18300, 19650), (20400, 21380), (21660, END - 60)), (24, 110), 5, 58, step=30, lo=-2.5, hi=.9, q0=8) if free(s[3], s[4])]
    P += [pinned('no_rorbub' if 20400 < m < 21400 else 'no_rorbu', a, b, c + R.uniform(-14, 14), yAbs=.4, unlessBuilt=3) for i, (a, b, c, m, q) in enumerate(one) if i % 2 == 0 or m > 19600]
    sea = water('lofoten', ((400, 9600), (11000, 15600), (19600, END - 100)), (90, 420), 22, 330, step=80); P += [pinned(('no_sjark', 'no_skoyte', 'no_sjarkb')[i % 3], a, b, R.randrange(360), yAbs=.1) for i, (a, b, *_) in enumerate(sea[:26])]
    P += [afloat(('no_sjark', 'no_sjarkb')[i % 2], m, sd, q, .05, r) for i, (m, sd, q, r) in enumerate(((640, 'right', 62, 20), (5080, 'right', 40, 200), (5420, 'right', 44, 10), (6620, 'right', 48, 190), (8230, 'right', 36, 170), (8290, 'right', 58, 20), (10290, 'left', 34, 160), (10420, 'right', 36, 15), (10880, 'left', 50, 190), (11240, 'left', 56, 10), (12440, 'left', 46, 170), (13900, 'left', 54, 10), (14420, 'left', 50, 190), (18560, 'left', 46, 20), (19230, 'left', 50, 180), (20300, 'left', 34, 160), (20330, 'left', 60, 20), (20640, 'right', 48, 10), (21500, 'left', 32, 170), (21560, 'right', 34, 15), (21590, 'left', 54, 10), (22260, 'left', 46, 190), (23380, 'left', 52, 10)))]
    # dark gneiss through the snow: skerries in the fjord, backs of rock along the marsh and over the sea
    P += [afloat('no_holmsno', m, sd, q, 0, r) for m, sd, q, r in ((5280, 'right', 76, 20), (6480, 'right', 84, -15), (8400, 'right', 78, 10), (10330, 'left', 92, 30), (10800, 'left', 74, 0), (12620, 'left', 96, 15), (13480, 'left', 84, -20), (14180, 'left', 92, 10), (15480, 'left', 88, 0), (18480, 'left', 78, 12), (19300, 'left', 80, -10), (20560, 'right', 96, 25), (21480, 'left', 88, 0), (22300, 'left', 92, 15))]
    P += [put('no_snowberg', m, sd, q, rot=r, unlessBuilt=6) for m, sd, q, r in ((980, 'left', 17, 12), (1180, 'right', 19, -20), (1660, 'left', 15, 8), (1840, 'right', 16, 30), (2280, 'left', 16, -15), (2470, 'right', 18, 10), (2960, 'right', 15, -8), (3150, 'left', 15, 5), (4360, 'left', 14, 0), (5560, 'left', 13, 6), (6900, 'left', 16, -6), (8060, 'left', 15, 8), (8600, 'left', 17, 0), (12280, 'left', 16, -10), (12960, 'right', 15, 5), (14050, 'right', 15, 12), (15000, 'left', 17, -8), (17880, 'right', 15, 10), (18130, 'left', 16, -12), (18700, 'right', 15, 4), (20470, 'right', 14, 10), (21940, 'right', 15, 0), (23730, 'left', 15, -6), (24030, 'right', 14, 8))]
    P += [put('no_snowbergb', round(m + R.uniform(-30, 30)), sd, round(R.uniform(9.5, 14), 1), rot=R.randrange(-40, 40), unlessBuilt=5, scale=round(R.uniform(.8, 1.3), 2)) for m, sd in [(a + 170 * k, ('left', 'right')[k % 2]) for a, b in ((760, 3600), (4300, 9200), (12100, 15700), (17750, 19500), (21800, 24500)) for k in range((b - a) // 170)]]
    # what the plough left
    BANK = ((640, 1230, 'left'), (640, 1190, 'right'), (1300, 1385, 'left'), (1490, 1990, 'left'), (1300, 1990, 'right'), (2090, 2640, 'left'), (2120, 3180, 'right'), (2760, 3400, 'left'), (4260, 5040, 'left'), (6560, 7000, 'left'), (8120, 9300, 'left'), (9460, 9600, 'left'), (12300, 13560, 'right'), (13740, 15700, 'right'), (17660, 18340, 'left'), (17660, 18340, 'right'), (18560, 19500, 'right'), (21780, 22180, 'right'), (22230, 22520, 'right'), (23900, 24290, 'right'))
    for a, b, sd in BANK: n = int((b - a) / 11.6); P += [put('no_broyte', round(a + 11.6 * k, 1), sd, 6.55) for k in range(n)] + [put('no_broyteb', round(m, 1), sd, 6.6) for m in (a - 6, a + 11.6 * n - 5.6)]
    P += [put('no_stikk', m, sd, 4.95, unlessBuilt=1) for a, b in ((640, 3400), (12300, 15700), (17660, 19400)) for m in range(a, b, 30) for sd in ('left', 'right')]
    # each long stretch its own thing: birches and the plough over the marsh, ice on the walls by the fjord, the light on its skerry, boathouses, the galleries' mouths
    P += [put('no_snowbjork', m, sd, q, rot=r, unlessBuilt=6) for m, sd, q, r in ((760, 'left', 16, 0), (1090, 'right', 17, 8), (1590, 'left', 14, -6), (1790, 'right', 19, 170), (2200, 'right', 15, 5), (2560, 'left', 17, -8), (3060, 'left', 15, 0), (6960, 'right', 15, 6), (8480, 'left', 15, 0), (12720, 'right', 17, 175), (13830, 'right', 15, 0), (14080, 'right', 17, 12), (22480, 'right', 15, 0), (23830, 'left', 15, 0))]
    P += [put('no_snowis', m, sd, 12.4, roadYM=-.1) for m, sd, q in ((5190, 'left', 14.5), (5470, 'left', 14.5), (5910, 'left', 14), (6230, 'left', 14), (6640, 'left', 15), (7830, 'left', 15.5), (12020, 'right', 15), (13030, 'right', 15), (14410, 'right', 14), (15230, 'right', 14), (15420, 'right', 14), (15590, 'right', 15), (18420, 'right', 14), (18640, 'right', 14), (19180, 'right', 14))]
    P += [put('no_snowplog', m, sd, q, facing='along', rot=r) for m, sd, q, r in ((1262, 'left', 7.6, 180), (13595, 'left', 7.6, 0))]
    P += [afloat('no_snownaust', m, sd, q, y, clearM=10) for m, sd, q, y in NAUST]
    P += [afloat(a, m, 'left' if m > 10000 else 'right', q, y, r) for m, q in ((5960, 92), (15060, 96)) for a, y, r in (('no_holmsno', 0, 0), ('no_fyr', 3.6, -60))]
    P += [put('no_snowport', a - .6, 'right', 0, facing='along', rot=180, roadYM=0, overRoad=True) for a, _ in GAL]
    P += [put('no_snowgard', m, sd, q, clearM=24, rot=r) for m, sd, q, r in ((1440, 'left', 30, 0), (2050, 'right', 31, 0), (2700, 'left', 30, 0), (4205, 'left', 33, 0), (7050, 'right', 32, 0), (9385, 'left', 36, 0), (13650, 'right', 32, 0))]
    P += [put('no_snowhjell', m, sd, q, clearM=12, rot=r) for m, sd, q, r in ((390, 'right', 20, 0), (3560, 'right', 24, 4), (17960, 'left', 23, 0), (21235, 'right', 22, 0), (23055, 'right', 22, 0), (23300, 'right', 23, 0))] + [put('no_kyrkje', 25110, 'right', 150, clearM=14)]
    P += [put('no_lykt', m, sd, 5.8, unlessBuilt=1) for m, sd in [(m, sd) for a, b in GAL for m in (a - 7, b + 7) for sd in ('left', 'right')] + [(30 + 38 * k, ('left', 'right')[k % 2]) for k in range(12)] + [(4010 + 38 * k, ('left', 'right')[k % 2]) for k in range(6)] + [(9560 + 38 * k, ('left', 'right')[k % 2]) for k in range(5)] + [(11640 + 38 * k, ('left', 'right')[k % 2]) for k in range(8)] + [(HAM - 280 + 38 * k, ('left', 'right')[k % 2]) for k in range(12)] + [(20400 + 38 * k, ('left', 'right')[k % 2]) for k in range(25)] + [(21680 + 60 * k, ('left', 'right')[k % 2]) for k in range(36)] + [(FIN - 1140 + 34 * k, ('left', 'right')[k % 2]) for k in range(33)]]
    P += [put('no_baal', m, sd, 13, clearM=5, unlessBuilt=3) for m, sd in ((90, 'left'), (HAM + 20, 'right'), (FIN - 130, 'left'))] + [put('no_snomann', m, sd, l, unlessBuilt=2) for m, sd, l in ((150, 'right', 8), (2010, 'right', 10), (7020, 'right', 10), (OLE - 30, 'right', 8), (FIN - 170, 'right', 8), (FIN - 420, 'left', 8))] + [put('no_spark', m, sd, 7.4, unlessBuilt=2) for m, sd in ((66, 'right'), (HAM - 40, 'left'), (FIN - 90, 'right'), (FIN - 300, 'left'))]
    P += [put('no_vaffel', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((110, 'right'), (OLE - 10, 'right'), (FIN - 60, 'left'))] + [put('no_flagg', m, sd, 8, unlessBuilt=2) for m, sd in ((22, 'right'), (HAM - 20, 'right'), (FIN - 24, 'right'), (FIN - 100, 'left'))] + [put('no_postkasse', m, sd, 6.8, unlessBuilt=2) for m, sd in ((540, 'left'), (3380, 'right'), (7080, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (180, 192, 620, 2500, 6000, HAM - 90, HAM - 78, 20700, OLE + 50, 22200, 23000, FIN - 760, FIN - 560, FIN - 546)], kinds=('no_bil', 'no_bilb'))
    S['life'].update(eagles=0, ravens=0)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 318, 'side': 'left', 'pushM': 10, 'liftM': 10, 'pitchDeg': 9, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': HAM - 200, 'camera': 'chase'}
    from lofoten import dress      # [lofoten treatment, 24 Dec 2026] winter on everything, the open galleries, Hamnøy, the light and what lives there: tools/lofoten/
    return dress(S, {'put': put, 'afloat': afloat, 'pinned': pinned, 'spot': lambda m, q: spot(Q, kq, m, q), 'info': info, 'END': END, 'FIN': FIN, 'HAM': HAM, 'GAL': GAL, 'KAK0': KAK0, 'KAK1': KAK1})


SCENES = {'atlantic': atlantic, 'trollstigen': trollstigen, 'dalsnibba': dalsnibba, 'lofoten': lofoten}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
