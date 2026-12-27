#!/usr/bin/env python3
"""[south africa, 17 Dec 2026] Writes the South Africa row's four scenes: Cape Point, Franschhoek Pass, Swartberg Pass, Chapman's Peak.

Owner, 17 Dec: "proceed with Austria and Switzerland the South Africa expansions using the same format as above. Ask questions as needed." Answers:
a second start at Hout Bay besides the full Chapman's Peak route; no Ndebele or other traditional patterns (protea pink, ocean blue, red dust,
fynbos green); crowds at each finish; riders keep right; the Swartberg is the mountain stage. Routes and lights as on the "Nine more regions" page:
Cape Point a bright, windy morning; Franschhoek late-summer harvest light; the Swartberg dry heat and deep shadows; Chapman's Peak at sunset.

It stands on tools/italy_scenes.py's base and the New Zealand and Norway rows' helpers; plants: the "kaap" pack (and Italy's pines, oaks, cypresses).

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/kaap/kaap.py            the kits
  python3 tools/southafrica_scenes.py           these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow 5000,6000 --cellM 300
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (17 Dec 2026). The sun is in the north here.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import newzealand_scenes as N
import norway_scenes as NO
import spain_scenes as E
from italy_scenes import FINISH_VIEW, ITA_CROWNS, ITA_TREES, kit, put
from france_scenes import pinned, road_spots
from japan_scenes import line

ZA, PRO, SEE, STOF = ['za'], ['h', '#e2849a', '#f7f4ea', '#2f5f4a'], ['h', '#2f6f9a', '#f7f4ea', '#f2b92e'], ['h', '#c17c56', '#f7f4ea', '#4f8f92']
# ([route QC] 'YOU BEAUTY' was Australian: 'MOOI SO!', Afrikaans for well done)
WORDS = ['GO GO GO!', 'LEKKER!', 'KOM BOET!', 'SHARP SHARP', 'MOOI SO!', 'BREK BEEN!', 'TRAP!', 'NOG ’N BERG', 'SHOSHOLOZA', 'EISH!', 'VAMOS BRU', 'HAAIBO!', 'BRAAI AFTER']
CARS = ('za_kar', 'za_karb', 'za_bakkie', 'za_kar')
TREES = {**ITA_TREES, 'bloekom0': 'bloekom', 'bloekom1': 'bloekom', 'soetdoring0': 'soetdoring', 'soetdoring1': 'soetdoring', 'silwerboom0': 'silwerboom', 'silwerboom1': 'silwerboom', 'melkhout0': 'melkhout', 'melkhout1': 'melkhout'}
CROWNS = {**ITA_CROWNS, 'bloekom': [5, 10], 'soetdoring': [3.6, 2.6], 'silwerboom': [1.8, 2], 'melkhout': [4.2, 2.2]}
ROLES = {'snag': ['bloekom1', 'melkhout1'], 'regrowth': ['melkhout1', 'soetdoring1'], 'fireweed': 'agapant', 'log': ['sandklip0', 'sandklip0'], 'stump': 'sandklip0', 'moss': 'kweek', 'branch': 'besemriet', 'stone': 'sandklip0', 'creekShrub': 'dekriet', 'dryShrub': 'renosterbos',
         'moistShrub': ['suikerbos', 'speldekussing'], 'krummholz': ['suikerbos', 'dekriet'], 'chute': ['boegoe', 'dekriet'], 'talus': ['sandklip0', 'sandklip1'], 'openPlant': ['protea', 'dekriet'], 'dryPlant': 'renosterbos', 'giants': 'bloekom|pinodom|roverella', 'broadCrowns': 'roverella|pinodom|melkhout'}
KAROO = {**ROLES, 'stone': 'rooiklip0', 'talus': ['rooiklip0', 'rooiklip1'], 'log': ['rooiklip0', 'rooiklip0'], 'stump': 'rooiklip0', 'creekShrub': 'brakbos', 'dryShrub': 'karoobos', 'moistShrub': ['spekboom', 'brakbos'], 'krummholz': ['suikerbos', 'dekriet'], 'chute': ['spekboom', 'renosterbos'], 'openPlant': ['renosterbos', 'karoobos'], 'dryPlant': 'karoobos'}
SWAP = {'alpineflowers': 'erica', 'sage': 'renosterbos', 'shrub0': 'protea', 'shrub1': 'speldekussing', 'rock0': 'sandklip0', 'rock1': 'sandklip1', 'fern': 'besemriet', 'grass': 'kweek', 'beargrass': 'dekriet', 'paintbrush': 'erica', 'glacierlily': 'varklelie', 'huckleberry': 'boegoe', 'lupine': 'agapant'}
every = range


def base(rid, title, region, desc, seed, kits):
    S = N.base(rid, title, region, desc, seed, kits); S['packs'] = ['kaap', 'italia', 'alps']; S['places'].update(powerM=0); S['biome'] = 'coast'; return S


def veld(bands, town, woods, conifer, cover, grasses, karoo=False, **o):
    """Planting: fynbos by default; `karoo`: the dry side of the mountains."""
    V = N.bush(bands, town, woods, conifer, cover, grasses, **o); Z = V['zones']
    Z.update(pack='kaap', crowns=CROWNS, alpine={'soetdoring': 1} if karoo else {'melkhout': 1}, roles=KAROO if karoo else ROLES, swap={**SWAP, 'rock0': 'rooiklip0', 'rock1': 'rooiklip1', 'shrub0': 'spekboom', 'shrub1': 'karoobos'} if karoo else SWAP, under=['karoobos', 'geelgras', 'renosterbos', 'geelgras'] if karoo else ['dekriet', 'besemriet', 'boegoe', 'kweek']); return V


def wood(clouds, note, density, tint, flowers=.04): S = N.suite(clouds, note, density, tint, flowers); S.update(note='the common suite with the Cape’s grown trees', trees=TREES); return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o); R['labels'] = {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#1f7a4c', '#f2b92e', '#e2849a', '#2f6f9a', '#f7f4ea']; return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'za', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'za', 'title': title, 'lines': list(lines)}
def alt(m, title, a=0, *lines, side='left'): return {'atM': m, 'kind': 'col', 'style': 'za', 'title': title, 'alt': a, 'lines': list(lines), 'side': side}
def sides(rid, lo=.6): side = I.uphill(rid, lo); up = lambda m: side(m) or 'left'; return up, lambda m: 'left' if up(m) == 'right' else 'right'
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def fences(R, spans, lat=7.4, gap=.03): return [put('za_heining', round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=3) for a, b, sd in spans for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))] if R.random() > gap]
def rail(a, b, sd, lat=6.6): return [put('za_reling', round(m, 1), sd, lat, facing='along', rot=90, roadYM=-.1, lean=True, unlessBuilt=3) for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))]]
def lamps(a, b, step=42, lat=5.8): return [put('za_lamp', m, ('left', 'right')[k % 2], lat, unlessBuilt=1) for k, m in enumerate(every(a, b, step))]


# ====================================================================================== Cape Point
from old_town import old_town      # [south africa finish, 20 Dec 2026]


def capepoint():
    END = (len(line('capepoint')) - 1) * 10; FIN = END - 60; R = random.Random(131); BOU, MIL, SMI, GATE, BUF = 1650, 5710, 10030, 11720, 18700
    S = base('capepoint', 'Cape Point', 'Western Cape, South Africa',
             'To the end of the Peninsula. Out of Simon’s Town past the penguins at Boulders, along the rocky edge of False Bay with whales rolling offshore, up over Smitswinkel and in at the gate of the reserve. Then nothing but wind, sky and flowers: proteas and reeds to the horizon, ostriches by the road, the Atlantic on one side and False Bay on the other, and a last climb to the lighthouse where the land runs out.', 13101, ['models/kaap/capepoint.json'])
    S['treelineM'] = 62   # (open fynbos above the shore)
    S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=320, trimM=5.4, none=[[-34.35382, 18.490252, 30], [-34.350694, 18.484679, 14]])
    S['terrainBuild'].update(coastline='e', coastlineAll=True, lakeOffRoadM=24, padM=9000, seaSpots=road_spots('capepoint', ((0, END - 10),), step=20), spotHeights=road_spots('capepoint', ((0, 3000), (4200, 4700))), spotReachM=22)
    S['sound'] = {'note': 'a south-easter in the reeds, surf, gulls; penguins braying at Boulders; a crowd under the lighthouse', 'base': {'woods': .08, 'open': .62}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 36, 'az': 58}, 'windowM': 6000, 'tune': {'exposure': 1.16, 'top': '#2c74c6', 'horizon': '#d6e6ee', 'sun': '#fff2d8', 'hemiSky': '#eaf2f8', 'hemiGround': '#a8a488', 'hemiI': 1.4, 'sunI': 1.3}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.15, 'contrast': .08, 'warm': .05, 'lift': .02, 'sun': 1.1, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#9c9560', 'meadow': '#a29a66', 'rock': '#b0a692', 'cliff': '#a89b84', 'cutRock': '#b2a68e', 'scree': '#b4aa96', 'sand': '#e2d6b8', 'water': '#1a5f86', 'shallowWater': '#3fa0ae', 'forest': '#8e8a54', 'canopy': '#7f7e4c', 'shrub': '#a3965e', 'hay': '#b0a866', 'farmland': '#98a05e', 'village': '#aaa48e', 'villageAmount': .45, 'farTint': '#94aec4', 'farTintAmount': .34, 'alpineScree': .35, 'turfNeutral': .95}
    S['vegetation'] = veld([{'mix': {'melkhout': .6, 'pinodom': .25, 'bloekom': .15}}], {'pinodom': .3, 'palmizio': .25, 'bloekom': .2, 'melkhout': .25}, {'melkhout': .8, 'bloekom': .2}, {'pinodom': 1}, ('dekriet', 'boegoe', 'besemriet', 'erica', 'renosterbos', 'dekriet', 'protea', 'besemriet', 'speldekussing', 'boegoe', 'ericawit', 'dekriet', 'kreupelhout', 'besemriet'), [['besemriet', .35], ['rooigras', .65], ['dekriet', 1]], forestDensity=.18, bareAboveM=62, bareKeep=.02, vergeDensity=.95, coverBoost=2.2, coverScale=[.6, 1.05])
    S['vegetation']['zones'].update(bareAboveM=118, bare='dekriet')
    S['vegetation']['windows'].update(at=[2400, 4800, 7000, 8800, SMI, 13600, 16000, 18200, 21000, 23200]); S['viewLanes'] = [{'fromM': GATE + 200, 'toM': END, 'widthM': 60}]
    S['suite'] = wood(.45, 'umbrella pines, gums and palms in Simon’s Town; a few milkwoods by the shore; open fynbos in the reserve', .34, ['#8f9a56', '#a0a45e', '#7f8c4a', '#b09a5a'], .14)
    S['vista'] = {'rock': {'ribs': .7, 'ledges': 1.0, 'scree': .45, 'cuts': .6}, 'meadow': {'mottle': 1.2}, 'forest': {'crowns': .3, 'boost': 1}, 'haze': {'strength': .2, 'rangeM': 24000, 'falloffM': 900, 'blue': .5}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 20, 'minM': 5000, 'maxM': 16000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 7500, 'fogFarM': 95000, 'airDensity': .00006, 'airFalloff': .0014, 'haze': .2}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A bright south-easter', 'clouds': 'Cloud on the Swartkops', 'rain': 'A Cape winter front'}}
    S['farLand'] = {'file': 'routes/scenes/capepoint-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 95000}; S['water'] = {'lakeReachM': 3000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.16, 'warm': .06, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 3000, surface='fresh', tone=1.1, pavedM=6.8, centre=1), w(3000, GATE, pavedM=6.8, centre=1, patches=.2), w(GATE, END, pavedM=6.2, centre=.7, patches=.35)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['verge']['markers']['climbs'] = [{'name': 'Smitswinkel', 'fromM': 8200, 'toM': 12700}, {'name': 'The lighthouse', 'fromM': 22700, 'toM': FIN}]
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'dropM': 2.5, 'openAtBuildingsM': 12} for a, b in ((4200, SMI + 500), (23000, FIN - 200))], culverts={'fromM': 3000, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 14}, chevrons={'fromM': 900, 'chevronDeg': 60})
    S['poles'] = {'side': 'right', 'spacingM': 46, 'lateralM': 6.8, 'toM': SMI}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#b8b0a0', 'rail': '#d8d2c2'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 3200, 'preset': 'naval'}, {'fromM': 3200, 'preset': 'kaaps'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 1400, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 900]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 16, 'color': '#bfb49c', 'pattern': 'slab'}, {'fromM': FIN - 160, 'toM': END, 'reachM': 11, 'color': '#b9ae98', 'pattern': 'slab'}]
    S['treeRows'] = [N.row(120, 900, 8.2, 'left', ('palmizio0',), 24)]
    S['raceDay'] = race(FIN, END, [(0, 160, .7, 2, .8, 'Simon’s Town'), (BOU - 90, BOU + 120, .5, 2, .84, 'Boulders'), (12500, 12680, .6, 2, .88, 'Smitswinkel'), (BUF - 60, BUF + 90, .3, 1, .8, 'Buffelsfontein'), (FIN - 420, FIN - 120, 1.0, 3, .94, 'Cape Point'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['CAPE POINT', 'WIND!', 'PENGUINS ♥', 'THE LIGHT!'], 131, [ZA, SEE, ZA, PRO, ZA], kom=[(12640, 'Smitswinkel')])
    S['boards'] = [info(50, 'Cape Doctor Classic', f'Cape Point {END / 1000:.1f} km'), town(260, 'Simon’s Town'), alt(BOU - 160, 'Boulders', 0, 'African penguins'), info(2500, 'Froggy Pond'), info(MIL - 100, 'Miller’s Point'), alt(9200, 'Baboons', 0, 'Do not feed'), info(SMI - 60, 'Smitswinkel Bay'), alt(GATE - 120, 'Cape of Good Hope', 0, 'Nature reserve'), alt(12640, 'Smitswinkel', 190), info(BUF - 160, 'Buffelsfontein'), info(FIN - 420, 'Cape Point', '0.4 km')]
    P = S['place']; up, dn = sides('capepoint')
    P += [pinned('za_vuurtoring', -34.35266, 18.48938, 320, clearM=24, scale=3, y=4), put('za_trembaan', FIN + 10, 'right', 30, rot=-25, clearM=8), put('za_hek', GATE, 'right', 10.5, facing='along', rot=0, clearM=9, unlessBuilt=0)]
    P += [put('za_winkel' if k % 2 else 'za_winkelb', m, sd, 15.5, clearM=9, unlessBuilt=6) for k, (m, sd) in enumerate(((90, 'right'), (150, 'right'), (240, 'right'), (420, 'right'), (560, 'right'), (700, 'right')))]
    P += [put('za_pikkewyn', m, 'left', l, clearM=4, unlessBuilt=4) for m, l in ((1480, 10), (1560, 13), (BOU, 9.5), (BOU + 60, 13), (1760, 10), (2420, 12), (2600, 11))]
    P += [put('za_volstruis', m, sd, l, clearM=5, unlessBuilt=5) for m, sd, l in ((13200, 'right', 14), (15400, 'left', 17), (17300, 'right', 13), (19900, 'left', 15), (21800, 'right', 16), (22900, 'right', 13))] + [put('za_bontebok', m, sd, l, clearM=6, unlessBuilt=5) for m, sd, l in ((14100, 'left', 22), (16300, 'right', 24), (18100, 'left', 20), (20700, 'right', 22))]
    P += [put('za_bobbejaan', m, sd, l, clearM=3, unlessBuilt=3) for m, sd, l in ((9360, 'right', 8), (10400, 'right', 8.5), (12300, 'left', 8), (FIN - 520, 'right', 9))] + [put('za_klip', m, sd, l, clearM=7, unlessBuilt=5) for m, sd, l in ((3600, 'left', 18), (5100, 'left', 18), (7200, 'left', 18), (8600, 'right', 18), (13700, 'right', 20), (15000, 'left', 22), (17000, 'left', 20), (19300, 'right', 22), (21200, 'left', 20), (23300, 'left', 20), (23800, 'right', 20))]
    seas = NO.water('capepoint', ((300, 10400),), (90, 900), 24, 260, step=120, q0=40)
    P += [pinned('za_walvis', a, b, (c + R.uniform(60, 120)) % 360, yAbs=-.2) for a, b, c, m, q in seas[3::5]] + [pinned('za_skuit', a, b, R.randrange(360), yAbs=-.1) for a, b, c, m, q in seas[0::4]]
    P += [put('za_wrak', 21000, 'left', 40, clearM=8, unlessBuilt=3)] + rail(1000, 1400, 'left') + lamps(40, 1500, 44)
    P += [put('za_kraam', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((70, 'left'), (BOU + 100, 'right'), (FIN - 110, 'left'))] + [put('za_vlag', m, sd, 8, unlessBuilt=2) for m, sd in ((22, 'right'), (200, 'left'), (GATE - 20, 'left'), (FIN - 26, 'right'), (FIN - 140, 'left'))] + [put('za_benk', m, sd, 9.5, unlessBuilt=2) for m, sd in ((MIL, 'left'), (12560, 'left'), (BUF + 30, 'right'), (FIN - 200, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (130, 142, 310, 480, 640, 820, BOU - 40, BOU - 28, 2700, 3900, MIL + 60, MIL + 72, 8100, SMI + 10, SMI + 22, SMI + 34, 12580, 15070, BUF + 60, BUF + 72, FIN - 250, FIN - 238, FIN - 226)])
    S['life'] = {'kit': 'wildlife', 'name': 'Cape Point', 'ravens': 2, 'eagles': 1, 'gulls': 10, 'moments': []}
    # [south africa finish, 20 Dec 2026] Simon's Town's main street under its iron lace, the morning sun off the bay
    old_town(S, [(8, 905), (3165, 3400), (3775, 3905)], region='simonstad', seed=131, sun=(27, 66), baked='morning', colours={'top': '#2c74c6', 'horizon': '#d2e0e6', 'sun': '#ffe2b4', 'hemiSky': '#e8eff4', 'hemiGround': '#a39c80'}, hemiI=1.6, sunI=3.0, exposure=1.08, saturation=.98, air=.35, lines=True, bounce=.22, strings=False,
             busy=[(8, 160)], grade={'saturation': 1.0, 'contrast': .08, 'warm': .1, 'lift': .012, 'sun': 1.12, 'sky': 1.0})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 118, 'side': 'right', 'pushM': 8, 'liftM': 12, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 16000, 'camera': 'chase'}
    # [capepoint treatment, 26 Dec 2026] each part of the ride has a file of its own (tools/capepoint/<part>.py: apply(S, api)); where everything lies: tools/capepoint/plan.py
    from capepoint import dress; return dress(S, dict(END=END, FIN=FIN, R=random.Random(1488), info=info, town=town, alt=alt))


# ====================================================================================== Franschhoek Pass
def franschhoek():
    END = (len(line('franschhoek')) - 1) * 10; FIN = END - 60; R = random.Random(132); KERK, MON, CAB, FERM, NEK, DAL = 170, 790, 2290, 2720, 7760, 14800
    S = base('franschhoek', 'Franschhoek Pass', 'Western Cape, South Africa',
             'Harvest time in the winelands. Out of Franschhoek between white gables and old oaks, past the monument at the top of the village and straight up the wall of the valley: seven kilometres at six per cent, the vineyards folding away below. Over the pass, a long swooping descent through red grass and proteas, and a fast run past the orchards to the water at Theewaterskloof.', 13202, ['models/kaap/franschhoek.json'])
    S['biome'] = 'forest'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=260, footprints=['osm', 'ms'], trimM=5.4, none=[[-33.91529, 19.123482, 45], [-33.909446, 19.119236, 16]]); S['terrainBuild'].update(padM=8000, minLakeHa=1.5)
    S['sound'] = {'note': 'cicadas, a tractor in the vines, wind over the pass; a church bell and a crowd', 'base': {'woods': .3, 'open': .35}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 27, 'az': 302}, 'windowM': 6000, 'tune': {'exposure': 1.12, 'top': '#3a74bc', 'horizon': '#f2dcb8', 'sun': '#ffdfaa', 'hemiSky': '#ecece8', 'hemiGround': '#b09a74', 'hemiI': 1.35, 'sunI': 1.4}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.13, 'contrast': .08, 'warm': .16, 'lift': .015, 'sun': 1.12, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#a09a58', 'meadow': '#a8a05e', 'rock': '#a6907a', 'cliff': '#9c846e', 'cutRock': '#b08e6e', 'scree': '#ac9a84', 'sand': '#c8b48c', 'water': '#2f6f8c', 'shallowWater': '#6fa4a6', 'forest': '#667540', 'canopy': '#5c6c3a', 'shrub': '#7f8450', 'hay': '#c2ac66', 'farmland': '#9aa052', 'village': '#b0a68c', 'villageAmount': .45, 'farTint': '#a2a8c0', 'farTintAmount': .36, 'alpineScree': .7, 'turfNeutral': .5}
    S['vegetation'] = veld([{'maxM': 420, 'mix': {'roverella': .4, 'bloekom': .25, 'pinodom': .25, 'melkhout': .1}}, {'mix': {'pinodom': .65, 'melkhout': .35}}], {'roverella': .6, 'bloekom': .15, 'cipresso': .15, 'pinodom': .1}, {'roverella': .7, 'bloekom': .3}, {'pinodom': 1}, ('rooigras', 'besemriet', 'dekriet', 'geelgras', 'protea', 'rooigras', 'boegoe', 'erica', 'suikerbos', 'geelgras', 'besemriet', 'speldekussing'), [['rooigras', .5], ['geelgras', .75], ['besemriet', 1]], forestDensity=.4, vergeDensity=.9, coverBoost=2.0, coverScale=[.6, 1.15])
    S['vegetation']['windows'].update(at=[2000, 3400, 4600, 5600, 6600, NEK, 9400, 11200, 13000, 16800, 20000, 23500]); S['viewLanes'] = [{'fromM': 3000, 'toM': 13500, 'widthM': 26}, {'fromM': 22000, 'toM': END, 'widthM': 30}]
    S['suite'] = wood(.4, 'oaks and cypresses in the village, gums on the farms, pines up the pass', .34, ['#b09a58', '#a49c58', '#c0a464', '#94944e'], .1)
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .95, 'scree': .55, 'cuts': .7}, 'meadow': {'mottle': 1.1}, 'forest': {'crowns': .6, 'boost': 1.2}, 'haze': {'strength': .26, 'rangeM': 18000, 'falloffM': 1200, 'blue': .4}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 14, 'minM': 6000, 'maxM': 17000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 6500, 'fogFarM': 85000, 'airDensity': .00008, 'airFalloff': .0012, 'haze': .3}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Harvest light', 'clouds': 'Cloud spilling over the pass', 'rain': 'The first rain of autumn'}}
    S['farLand'] = {'file': 'routes/scenes/franschhoek-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 85000}; S['water'] = {'lakeReachM': 7000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.18, 'warm': .12, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 1000, surface='fresh', tone=1.12, pavedM=7, centre=1), w(1000, NEK + 200, pavedM=6.8, centre=1, patches=.2), w(NEK + 200, END, pavedM=6.8, centre=1, patches=.3)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#a08a72', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Franschhoek Pass', 'fromM': 900, 'toM': NEK}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 1600, 'toM': 13600, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14}], culverts={'fromM': 1400, 'toM': 22000, 'minDepthM': 2.5, 'maxCount': 16}, chevrons={'fromM': 1200, 'chevronDeg': 60})
    S['poles'] = {'side': 'right', 'spacingM': 48, 'lateralM': 7, 'toM': 2600}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#b8ac96', 'rail': '#d8d0bc'}
    S['buildingKit'] = kit([{'preset': 'kaaps'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 1000, 'widthM': 1.8, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 760]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 16, 'color': '#c4b08c', 'pattern': 'slab'}, {'fromM': FIN - 140, 'toM': END, 'reachM': 20, 'color': '#bba98a', 'pattern': 'plain'}]
    S['treeRows'] = [N.row(60, 720, 8.6, 'both', ('roverella0', 'roverella1'), 15, scale=.8), N.row(1500, 2200, 9.5, 'both', ('cipresso0', 'cipresso1'), 12), N.row(17600, 18400, 10, 'both', ('bloekom0', 'bloekom1'), 13), N.row(21200, 22200, 10, 'left', ('bloekom0', 'bloekom1'), 13)]
    S['raceDay'] = race(FIN, END, [(0, 180, .8, 2, .84, 'Franschhoek'), (MON - 60, MON + 90, .4, 2, .84, 'Huguenot Monument'), (NEK - 260, NEK - 20, .8, 2, .93, 'Franschhoek Pass'), (FIN - 420, FIN - 120, .9, 2, .93, 'Theewaterskloof'), (FIN - 120, END, 1.3, 3, .97, 'Finish')], ['FRANSCHHOEK', 'PINOTAGE', 'SANTÉ!', 'OESTYD'], 132, [ZA, PRO, ZA, PRO, ZA], kom=[(NEK - 20, 'Franschhoek Pass')])
    S['boards'] = [info(50, 'Winelands Harvest Classic', f'Theewaterskloof {END / 1000:.1f} km'), town(260, 'Franschhoek'), alt(MON - 90, 'Huguenot Monument'), info(1300, 'Franschhoek Pass', 'R45 · 6.5 km'), alt(NEK, 'Franschhoek Pass', 701), info(13800, 'Villiersdorp', '16 km'), info(FIN - 420, 'Theewaterskloof', '0.4 km')]
    P = S['place']; up, dn = sides('franschhoek')
    P += [pinned('za_monument', -33.91529, 19.123482, 305, clearM=24), pinned('za_kerk', -33.909446, 19.119236, 20, clearM=12), put('za_opstal', CAB, 'left', 48, clearM=20, unlessBuilt=0), put('za_kelder', CAB + 90, 'left', 44, clearM=16, unlessBuilt=4), put('za_poort', CAB + 30, 'left', 11, clearM=4, unlessBuilt=2), put('za_opstal', 1450, 'right', 50, clearM=20, unlessBuilt=10), put('za_poort', 1450, 'right', 11, clearM=4, unlessBuilt=2)]
    for m, sd in ((17100, 'left'), (19400, 'right'), (21800, 'left'), (23600, 'right')): P += [put('za_opstal' if m in (19400, 23600) else 'za_plaashuis', m, sd, 46, clearM=20, unlessBuilt=10), put('za_poort', m, sd, 11, clearM=4, unlessBuilt=2), put('za_windpomp', m + 70, sd, 34, clearM=8, unlessBuilt=6), put('za_kelder', m - 80, sd, 48, clearM=16, unlessBuilt=8)]
    vines = [(1560, 2180), (16200, 16980), (18500, 19260), (19560, 21100), (22250, 23480), (23760, FIN - 560)]
    P += [put('za_wingerd', m, sd, 13, clearM=12, unlessBuilt=10) for a, b in vines for m in every(a, b, 25) for sd in ('left', 'right')] + [put('za_wingerdf', m, sd, l, clearM=22, unlessBuilt=18) for a, b in vines for m in every(a + 12, b, 51) for l in (30, 53, 76) for sd in ('left', 'right')]
    P += [put(a, m, sd, l, clearM=6, unlessBuilt=4, **o) for a, m, sd, l, o in (('za_trem', 380, 'left', 9.2, {'facing': 'along', 'rot': 90}), ('za_trem', CAB - 60, 'right', 9.6, {'facing': 'along', 'rot': 90}), ('za_trekker', 1900, 'left', 9, {}), ('za_trekker', 18900, 'right', 9.5, {}), ('za_trekker', 22800, 'left', 9.5, {}), ('za_vate', 100, 'right', 11, {}), ('za_vate', CAB + 60, 'left', 14, {}), ('za_vate', FIN - 70, 'left', 11, {}), ('za_skaap', 15400, 'left', 18, {}), ('za_skaap', 17800, 'right', 20, {}), ('za_bobbejaan', 6900, 'left', 8.5, {}), ('za_bobbejaan', 9900, 'right', 8.5, {}))]
    P += fences(R, [(14900, 16100, 'left'), (17200, 17580, 'right'), (21200, 21740, 'right')]) + [put('za_klip', m, up(m), 15, clearM=7, unlessBuilt=5) for m in (4100, 5200, 6300, 8400, 9700, 11000, 12400)]
    P += [put('za_kraam', m, sd, 11.5, clearM=6, unlessBuilt=3) for m, sd in ((60, 'left'), (MON + 40, 'left'), (NEK - 60, 'right'), (FIN - 120, 'right'))] + [put('za_vlag', m, sd, 7.8, unlessBuilt=2) for m, sd in ((22, 'right'), (240, 'left'), (NEK - 10, 'right'), (FIN - 26, 'right'), (FIN - 140, 'left'))] + [put('za_benk', m, sd, 9.5, unlessBuilt=2) for m, sd in ((NEK - 90, 'left'), (4700, 'right'), (11800, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (110, 122, 210, 300, 450, 520, 610, 690, 1000, 1700, CAB + 10, FERM - 10, FERM + 2, 5360, NEK - 130, NEK - 118, NEK + 30, 12900, 16060, 20400, FIN - 300, FIN - 288)])
    lake = NO.water('franschhoek', ((22500, END - 60),), (60, 900), 18, 200, step=100, lo=100, hi=309, q0=40); P += [pinned('za_skuit', a, b, R.randrange(360), yAbs=307.6) for a, b, *_ in lake[:5]]
    S['life'] = {'kit': 'wildlife', 'name': 'Franschhoek', 'ravens': 4, 'eagles': 2, 'moments': []}
    # [south africa finish, 20 Dec 2026] Huguenot Street: gables, verandas and oaks, the sun low over the vineyards
    old_town(S, [(8, 765)], region='kaap', seed=132, sun=(21, 298), baked='afternoon', colours={'top': '#3a74bc', 'horizon': '#ecdcc0', 'sun': '#ffd59c', 'hemiSky': '#ebebe8', 'hemiGround': '#a39468'}, hemiI=1.6, sunI=3.0, exposure=1.07, saturation=.98, air=.35, lines=True, bounce=.24, strings=False,
             busy=[(8, 180)], grade={'saturation': 1.0, 'contrast': .08, 'warm': .1, 'lift': .012, 'sun': 1.12, 'sky': 1.0})
    S['treeRows'] = [N.row(205, 750, 5.4, 'both', ('roverella0', 'roverella1'), 40, scale=.78)] + S['treeRows']
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 200, 'side': 'right', 'pushM': 8, 'liftM': 13, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 1800, 'camera': 'chase'}; return S


# ====================================================================================== Swartberg Pass
def swartberg():
    END = (len(line('swartberg')) - 1) * 10; FIN = END - 60; R = random.Random(133); SKO, GRA, TEE, TOL = 4340, 7210, 15890, 18760
    S = base('swartberg', 'Swartberg Pass', 'Western Cape, South Africa',
             'From the Great Karoo into the mountain. Prince Albert is whitewash, shade and cold furrows; then the tar ends and a gravel road built by hand in the 1880s walks into a gorge of red rock stood on its edge and folded like cloth. Out of the shadows it climbs in hairpins on dry-stone walls, a thousand metres up through aloes and then proteas, to Die Top, where the wind comes over from the other side.', 13303, ['models/kaap/swartberg.json'])
    S['biome'] = 'forest'; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=400, footprints=['osm', 'ms'], trimM=5.2, none=[[-33.227293, 22.030189, 18]]); S['terrainBuild'].update(padM=8000, minLakeHa=1)
    S['sound'] = {'note': 'heat: cicadas, a wind pump turning, gravel under the tyres; an echo in the gorge, wind at the top', 'base': {'woods': .12, 'open': .34}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 38, 'az': 318}, 'windowM': 5000, 'tune': {'exposure': 1.14, 'top': '#2468b8', 'horizon': '#ecdcc0', 'sun': '#ffeac2', 'hemiSky': '#e8ecf2', 'hemiGround': '#b48a68', 'hemiI': 1.25, 'sunI': 1.45}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .12, 'warm': .14, 'lift': .01, 'sun': 1.14, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#ac9464', 'meadow': '#b49c6c', 'rock': '#a67c62', 'cliff': '#9c7056', 'cutRock': '#a87e62', 'scree': '#ac8668', 'sand': '#c4a07a', 'water': '#4f7a7a', 'shallowWater': '#7f9a86', 'forest': '#7c8048', 'canopy': '#6f7440', 'shrub': '#a08e5c', 'hay': '#c0a264', 'farmland': '#a09a5a', 'village': '#b49a78', 'villageAmount': .4, 'farTint': '#b0a0a8', 'farTintAmount': .34, 'alpineScree': .9, 'turfNeutral': 1}
    S['vegetation'] = veld([{'maxM': 950, 'mix': {'soetdoring': .85, 'bloekom': .15}}, {'mix': {'soetdoring': 1}}], {'bloekom': .3, 'soetdoring': .25, 'cipresso': .25, 'olivo': .2}, {'soetdoring': .8, 'bloekom': .2}, {'soetdoring': 1}, ('karoobos', 'geelgras', 'renosterbos', 'karoobos', 'brakbos', 'geelgras', 'karoobos', 'renosterbos', 'spekboom', 'aalwyn2', 'geelgras', 'aalwyn1', 'karoobos', 'brakbos'), [['geelgras', .6], ['rooigras', 1]], karoo=True, forestDensity=.14, vergeDensity=.8, coverBoost=1.6, coverScale=[.6, 1.2])
    S['vegetation']['windows'].update(at=[2600, 5000, 8600, 10800, 12200, 13800, TEE, 17600, 19600])
    S['suite'] = wood(.28, 'sweet thorn and gums below; aloes, spekboom and grey Karoo bush; proteas and reeds at the top', .2, ['#b89e60', '#a89458', '#c4aa6c', '#989050'], .05)
    S['vista'] = {'rock': {'ribs': 1.3, 'ledges': 1.25, 'scree': .5, 'cuts': 1.0}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .25, 'boost': 1}, 'haze': {'strength': .2, 'rangeM': 22000, 'falloffM': 1200, 'blue': .25}, 'ridgeInk': {'strength': .34, 'thresh': .2, 'startM': 400}, 'clouds': {'count': 8, 'minM': 7000, 'maxM': 18000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 8000, 'fogFarM': 100000, 'airDensity': .00005, 'airFalloff': .0013, 'haze': .2}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Dry heat', 'clouds': 'Thunderheads over the Karoo', 'rain': 'A Karoo cloudburst'}}
    S['farLand'] = {'file': 'routes/scenes/swartberg-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 100000}; S['water'] = {'lakeReachM': 2000}
    g = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'tierra', 'tone': 1.22, 'warm': .1, 'pavedM': 5.6, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': 1600, 'surface': 'worn', 'tone': 1.2, 'warm': .16, 'pavedM': 6.8, 'centre': .9, 'patches': .2}, {'fromM': 1600, 'toM': GRA, 'surface': 'worn', 'tone': 1.24, 'warm': .22, 'pavedM': 6.2, 'centre': .5, 'patches': .45}, g(GRA, 10200), g(10200, 15000, tone=1.16, pavedM=5.4), g(15000, END, tone=1.28, pavedM=5.4)]}
    S['groundMesh'].update(easeM=[6.5, 24], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': .9, 'parapetM': .5, 'color': '#a4694a', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Swartberg Pass', 'fromM': 9500, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 8000, 'toM': END - 400, 'density': .35}]
    S['mountainRoad'].update(guardwalls=[], culverts={'fromM': 1800, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 16}, chevrons={'fromM': 99999, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 50, 'lateralM': 7, 'toM': 6800}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#a8785a', 'rail': '#c49a78'}
    S['buildingKit'] = kit([{'preset': 'karoo'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 900, 'widthM': 1.8, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 700]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 16, 'color': '#c8ac84', 'pattern': 'plain'}, {'fromM': FIN - 90, 'toM': END, 'reachM': 16, 'color': '#b48a66', 'pattern': 'plain'}]
    S['treeRows'] = [N.row(60, 1400, 8.4, 'both', ('bloekom1', 'cipresso0', 'olivo0'), 17, scale=.75)]
    S['raceDay'] = race(FIN, END, [(0, 160, .7, 2, .8, 'Prince Albert'), (GRA - 60, GRA + 60, .3, 1, .8, 'Grond'), (TEE - 60, TEE + 60, .35, 2, .88, 'Teeberg'), (TOL - 60, TOL + 60, .3, 2, .86, 'Ou Tol'), (FIN - 420, FIN - 120, 1.0, 3, .94, 'Die Top'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['DIE TOP!', 'STOF!', 'KAROO ♥', 'BAIN SE PAD'], 133, [ZA, STOF, ZA, STOF, ZA])
    S['boards'] = [info(50, 'Karoo to the Clouds', f'Die Top {END / 1000:.1f} km'), town(260, 'Prince Albert'), info(SKO - 80, 'Bushman Valley'), info(GRA - 140, 'Swartbergpas', 'Gravel · Grond'), alt(9500, 'Swartberg Pass', 0, 'Thomas Bain, 1888'), alt(TEE, 'Teeberg'), alt(TOL - 40, 'Ou Tol'), alt(FIN - 40, 'Die Top', 1583)]
    P = S['place']; up, dn = sides('swartberg')
    P += [pinned('za_kerk', -33.227293, 22.030189, 250, clearM=13), put('za_ruine', TOL + 70, 'right', 18, clearM=7, unlessBuilt=3), put('za_ruine', 11000, dn(11000), 16, clearM=7, unlessBuilt=3)]
    P += [put('za_karoohuis', m, sd, l, clearM=9, unlessBuilt=7) for m, sd, l in ((130, 'left', 17), (200, 'right', 17), (520, 'left', 17), (640, 'right', 17), (1060, 'left', 18), (1250, 'right', 18), (2300, 'left', 24), (3500, 'right', 26), (5600, 'left', 26))] + [put('za_windpomp', m, sd, l, clearM=8, unlessBuilt=6) for m, sd, l in ((1700, 'right', 22), (2900, 'left', 26), (SKO + 200, 'right', 24), (6300, 'left', 22))] + [put('za_plaashuis', 4700, 'left', 30, clearM=14, unlessBuilt=9)]
    P += [put('za_klipmuur', round(m, 1), dn(m), 4.4, facing='along', rot=90, roadYM=-.1, lean=True) for a, b in ((10600, 11300), (11500, 12500), (12700, 13900), (14050, 15000), (15200, 16500), (17200, 18300), (19000, FIN - 560)) for m in [a + 6.15 * k for k in range(int((b - a) / 6.15))]]
    P += [put('za_krans', m, up(m), l, clearM=8, unlessBuilt=5, rot=R.randrange(-30, 30)) for m, l in ((8700, 18), (9100, 20), (9420, 18), (9800, 19), (10250, 18), (12050, 20), (13300, 20), (14600, 20))]
    P += [put(a, m, sd, l, clearM=5, unlessBuilt=4, **o) for a, m, sd, l, o in (('za_donkiekar', 1500, 'right', 8.5, {'facing': 'along', 'rot': 90}), ('za_donkiekar', 6000, 'left', 8.5, {'facing': 'along', 'rot': 90}), ('za_skaap', 2500, 'right', 18, {}), ('za_skaap', 3900, 'left', 20, {}), ('za_skaap', 6600, 'right', 18, {}), ('za_volstruis', 3200, 'right', 16, {}), ('za_volstruis', 5200, 'right', 15, {}), ('za_koedoe', 8200, 'left', 16, {}), ('za_koedoe', 14300, up(14300), 14, {}), ('za_koedoe', 17800, up(17800), 16, {}), ('za_bobbejaan', 9950, dn(9950), 8, {}), ('za_bobbejaan', 13500, up(13500), 8.5, {}), ('za_bobbejaan', 19400, up(19400), 8.5, {}))]
    P += fences(R, [(1800, 2260, 'right'), (2560, 3440, 'right'), (3560, SKO, 'left'), (4900, 5560, 'left'), (5700, 7100, 'right')]) + [put('za_kraam', m, sd, 11.5, clearM=6, unlessBuilt=3) for m, sd in ((70, 'right'), (TEE + 30, up(TEE)), (FIN - 110, 'right'))] + [put('za_vlag', m, sd, 7.8, unlessBuilt=2) for m, sd in ((22, 'left'), (230, 'right'), (FIN - 26, 'right'), (FIN - 130, 'left'))] + [put('za_benk', m, dn(m), 8, unlessBuilt=2) for m in (TEE - 10, TEE + 14)]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (110, 170, 290, 420, 580, 760, 980, 1400, TOL + 30, TOL + 42, FIN - 230, FIN - 218, FIN - 206)], kinds=('za_bakkie', 'za_kar', 'za_bakkie', 'za_karb'))
    S['life'] = {'kit': 'wildlife', 'name': 'Swartberg', 'ravens': 5, 'eagles': 3, 'moments': []}
    # [south africa finish, 20 Dec 2026] Prince Albert's Church Street: flat roofs, vines and stoeps in the long light
    old_town(S, [(8, 795)], region='karoo', seed=133, sun=(27, 312), baked='afternoon', colours={'top': '#2468b8', 'horizon': '#e8d8be', 'sun': '#ffdcae', 'hemiSky': '#e8ecf0', 'hemiGround': '#ac8664'}, hemiI=1.55, sunI=3.0, exposure=1.07, saturation=.98, air=.35, lines=True, bounce=.28, strings=False,
             busy=[(8, 165)], grade={'saturation': 1.0, 'contrast': .08, 'warm': .08, 'lift': .012, 'sun': 1.12, 'sky': 1.0})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 20, 'side': 'right', 'pushM': 8, 'liftM': 14, 'pitchDeg': -6, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 12000, 'camera': 'chase'}
    # [swartberg treatment, 26 Dec 2026] each part of the ride has a file of its own (tools/swartberg/<part>.py: apply(S, api)); where everything lies: tools/swartberg/plan.py
    from swartberg import dress; return dress(S, dict(END=END, FIN=FIN, R=random.Random(1888), put=put, pinned=pinned, race=race, info=info, town=town, alt=alt, row=N.row, base_race=S['raceDay']))


# ====================================================================================== Chapman's Peak
def chapmans():
    END = (len(line('chapmans')) - 1) * 10; FIN = END - 60; R = random.Random(134); TOP, HOU, SUI, APO, BAK, CAM, CLI, SEA = 4380, 10400, 14400, 18980, 22250, 23300, 25300, 28000
    S = base('chapmans', 'Chapman’s Peak', 'Cape Town, South Africa',
             'One of the great coast roads, in the last hour of the day. From Noordhoek it is cut into the cliff between granite and sandstone, a hundred and sixty metres over the Atlantic, through a half-tunnel and round more than a hundred bends to Hout Bay and its boats. Over Suikerbossie, then down under the Twelve Apostles to the palms of Camps Bay, past Clifton, and flat out along the Sea Point promenade into Cape Town as the sun goes into the sea.', 13404, ['models/kaap/chapmans.json', 'models/kaap/chapdrive.json'])
    S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=1300); S['places'].update(buildingsM=230, trimM=5.6, none=[[-33.903453, 18.411144, 190], [-33.901411, 18.399901, 16], [-33.93503, 18.37804, 3], [-33.93490, 18.37795, 3], [-33.93494, 18.37847, 3], [-33.93470, 18.37838, 3], [-33.92054, 18.38480, 3]])
    S['terrainBuild'].update(coastline='w', coastlineAll=True, lakeOffRoadM=24, padM=9000, seaSpots=road_spots('chapmans', ((0, END - 10),), step=20), spotHeights=road_spots('chapmans', ((9200, 11200), (26000, END - 10))), spotReachM=24)
    S['sound'] = {'note': 'the Atlantic a long way down, then close; gulls, halyards at Hout Bay; music and a crowd on the promenade', 'base': {'woods': .06, 'open': .5}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 17, 'az': 250}, 'windowM': 6000, 'tune': {'exposure': 1.1, 'top': '#3d78c2', 'horizon': '#fbd09a', 'sun': '#ffd9a4', 'hemiSky': '#e6e4ea', 'hemiGround': '#aa9e88', 'hemiI': 1.4, 'sunI': 1.5}}   # (the sun over the sea, in the south-west: it lights the cliffs and leaves the water blue)
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .05, 'lift': .025, 'sun': 1.12, 'sky': 1.04}}
    S['palette'] = {**S['palette'], 'grass': '#8b8d66', 'meadow': '#95966c', 'rock': '#97978f', 'cliff': '#8a8b86', 'cutRock': '#989388', 'scree': '#a39c90', 'sand': '#efe2c8', 'water': '#176a86', 'shallowWater': '#4aa8ae', 'forest': '#5f6c4a', 'canopy': '#566644', 'shrub': '#777f5e', 'hay': '#b4a460', 'farmland': '#929a54', 'village': '#b4a894', 'villageAmount': .5, 'farTint': '#a2b0c0', 'farTintAmount': .22, 'alpineScree': .5, 'turfNeutral': .55}
    S['vegetation'] = veld([{'mix': {'pinodom': .4, 'melkhout': .3, 'bloekom': .2, 'silwerboom': .1}}], {'palmizio': .35, 'pinodom': .3, 'melkhout': .2, 'bloekom': .15}, {'melkhout': .6, 'bloekom': .4}, {'pinodom': 1}, ('dekriet', 'boegoe', 'besemriet', 'kreupelhout', 'renosterbos', 'dekriet', 'suikerbos', 'besemriet', 'ericawit', 'agapant'), [['besemriet', .5], ['kweek', 1]], forestDensity=.3, vergeDensity=.85, coverBoost=1.9, coverScale=[.6, 1.1])
    Z = S['vegetation']['zones']; low = ['ericawit', 'boegoe', 'botterblom', 'botterblom', 'besemriet', 'speldekussing', 'protea', 'boegoe', 'aalwyn2']; Z['flowers'] = {k: low for k in ('east', 'alpine', 'subalpine', 'valley')}; Z['swap'] = {**Z['swap'], 'shrub0': 'protea', 'shrub1': 'ericawit', 'beargrass': 'besemriet', 'alpineflowers': 'besemriet', 'paintbrush': 'botterblom', 'lupine': 'botterblom'}; Z['roles'] = {**Z['roles'], 'fireweed': 'botterblom'}; S['vegetation']['cover'] = [n for n in S['vegetation']['cover'] if n != 'agapant']; Z['under'] = ['besemriet', 'boegoe', 'besemriet', 'kweek']
    S['vegetation'].update(coverBoost=1.7, coverScale=[.5, .95], coverBands=[{'maxM': 10, 'cover': ['kweek'], 'keep': .35}, {'maxM': 30, 'cover': ['besemriet'], 'keep': .5}, {'maxM': 58, 'cover': ['dekriet'], 'keep': .65}, {'cover': ['dekriet'], 'keep': .75}])   # (low plants by the road: the sea is the view)
    Z['alpine'] = {'silwerboom': 1}   # (silver trees: Table Mountain's own)
    S['vegetation']['windows'].update(at=[2000, 3400, TOP, 5600, 7000, 8400, 12000, 15800, 17400, 19400, 21200, 24400]); S['viewLanes'] = [{'fromM': 14660, 'toM': 14860, 'widthM': 20}, {'fromM': 1250, 'toM': 2100, 'widthM': 110}, {'fromM': 1600, 'toM': 9200, 'widthM': 30}, {'fromM': 15500, 'toM': END, 'widthM': 24}]
    S['suite'] = wood(.5, 'umbrella pines and milkwoods under the mountain, palms at Camps Bay', .3, ['#949a52', '#a2a25a', '#848e48', '#b0a45c'], .08)
    S['vista'] = {'rock': {'ribs': 1.1, 'ledges': 1.2, 'scree': .5, 'cuts': .8}, 'meadow': {'mottle': 1.1}, 'forest': {'crowns': .5, 'boost': 1.1}, 'haze': {'strength': .14, 'rangeM': 26000, 'falloffM': 1000, 'blue': .5}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 18, 'minM': 6000, 'maxM': 17000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 110000, 'airDensity': .00004, 'airFalloff': .0014, 'haze': .1}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunset', 'clouds': 'The tablecloth', 'rain': 'A north-wester'}}
    S['farLand'] = {'file': 'routes/scenes/chapmans-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 85000}; S['water'] = {'lakeReachM': 3000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.16, 'warm': .1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 1500, pavedM=6.8, centre=1, patches=.15), w(1500, 9300, surface='fresh', tone=1.12, pavedM=6.4, centre=1), w(9300, BAK, pavedM=7, centre=1, patches=.15), w(BAK, END, surface='fresh', tone=1.12, pavedM=7.2, centre=1)]}
    S['groundMesh'].update(easeM=[7, 24], fineRoad=True); S['verge']['markers']['climbs'] = [{'name': 'Chapman’s Peak', 'fromM': 1500, 'toM': TOP}, {'name': 'Suikerbossie', 'fromM': 11800, 'toM': SUI}]; S['verge']['debris'] = [{'fromM': 1800, 'toM': 9000, 'density': .2}]
    SAND = ['#a49d90', '#8f897d', '#b5ad9e', '#a3937c']; S['mountainRoad'].update(guardwalls=[{'fromM': 1500, 'toM': 9300, 'dropM': 2.5, 'openAtBuildingsM': 12, 'stones': SAND}, {'fromM': 15400, 'toM': BAK, 'dropM': 2.5, 'openAtBuildingsM': 12, 'stones': SAND}, {'fromM': 24300, 'toM': 26800, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': SAND}], culverts={'fromM': 1500, 'toM': BAK, 'minDepthM': 3, 'maxCount': 14}, chevrons={'fromM': 1000, 'chevronDeg': 55})
    S['ledge'] = [{'fromM': 1950, 'toM': 2850, 'benchM': 7, 'wall': 1.5, 'wallM': 12, 'drop': 1.6, 'dropM': 26}, {'fromM': 2850, 'toM': 3180, 'benchM': 9.5, 'wall': 1.5, 'wallM': 12, 'drop': 1.6, 'dropM': 26}, {'fromM': 4350, 'toM': 4470, 'benchM': 14.5, 'wall': 1.5, 'wallM': 12, 'drop': 1.5, 'dropM': 24}, {'fromM': 3180, 'toM': 5960, 'benchM': 7, 'wall': 1.5, 'wallM': 12, 'drop': 1.6, 'dropM': 26}]   # (cut into the cliff: rock on one hand, the sea on the other)
    S['bridges'] = []; S['bridgeColors'] = {'structure': '#b8ac9a', 'rail': '#d8d0c0'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 2000, 'preset': 'kaaps'}, {'fromM': 2000, 'toM': 22700, 'preset': 'atlantic', 'maxFloors': 2, 'maxBlockFloors': 3, 'archetypes': {'village': 1, 'block': .12, 'cottage': 1.2}}, {'fromM': 22700, 'preset': 'atlantic', 'maxBlockFloors': 5}], reachM=4000, dusk=.6); S['placeGlow'] = .95
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[9700, 10900], [CAM - 700, CAM + 500], [26900, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 80, 'reachM': 14, 'color': '#c4b296', 'pattern': 'slab'}, {'fromM': FIN - 240, 'toM': END, 'reachM': 22, 'color': '#c8b8a0', 'pattern': 'slab'}, *[{'fromM': a, 'toM': b, 'reachM': 8.2 if a < 12000 else 13.5, 'color': '#c9bda6', 'pattern': 'slab'} for a, b in ((9700, 9960), (11190, 11460), (CAM - 180, CAM + 400), (28670, 28720), (29110, 29165))], *[{'fromM': a, 'toM': b, 'reachM': r, 'color': '#9a9b6c', 'mesh': False} for a, b, r in ((9640, 11460, 12), (11460, 13960, 8), (CAM - 620, CAM + 420, 16), (26960, FIN - 240, 15))]]   # (mown lawns in the towns, along the beach and the promenade)
    S['frontRow'] = {'skip': [[14900, 15600], [21700, END]]}   # (no thatched farmhouses on the Atlantic seaboard)
    S['lookouts'] = [{'atM': m, 'side': 'inland', 'widthM': w_, 'lengthM': l, 'style': 'concrete' if m == 4410 else 'asphalt'} for m, w_, l in ((4410, 10, 58), (17850, 12, 54))]   # ('inland': the rider's left)
    S['visitors'] = {'spots': [{'atM': m, 'side': -1, 'lateralM': 9, 'radiusM': r_, 'count': n} for m, r_, n in ((4400, 5, 8), (17850, 5, 7), *((m, 3.6, 7) for m in range(27080, 29800, 150)))], 'walking': .3, 'kids': .15, 'dogs': .1}
    S['raceDay'] = race(FIN, END, [(0, 150, .6, 2, .8, 'Noordhoek'), (TOP - 120, TOP + 60, .8, 2, .93, 'Chapman’s Peak'), (HOU - 160, HOU + 120, .6, 2, .88, 'Hout Bay'), (SUI - 160, SUI, .8, 2, .93, 'Suikerbossie'), (CAM - 160, CAM + 200, .8, 2, .92, 'Camps Bay'), (SEA - 60, SEA + 100, .4, 2, .88, 'Sea Point'), (FIN - 520, FIN - 120, 1.0, 3, .95, 'Green Point'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['CHAPPIES ♥', 'SUIKERBOSSIE', 'KAAPSTAD', 'SUNSET!', 'SPRINT!'], 134, [ZA, SEE, ZA, PRO, ZA], kom=[(TOP, 'Chapman’s Peak'), (SUI - 10, 'Suikerbossie')])
    S['boards'] = [info(50, 'Two Oceans Sunset Classic', f'Green Point {END / 1000:.1f} km'), info(1500, 'Chapman’s Peak Drive', 'Hout Bay 8 km'), alt(TOP + 30, 'Chapman’s Peak', 160), town(9500, 'Hout Bay'), info(11900, 'Suikerbossie', 'Camps Bay 11 km'), alt(SUI, 'Suikerbossie', 150), info(15700, 'Llandudno'), alt(APO - 260, 'Twelve Apostles'), town(BAK - 60, 'Bakoven'), town(CAM - 420, 'Camps Bay'), town(CLI - 500, 'Clifton'), town(26600, 'Bantry Bay'), town(27600, 'Sea Point'), info(FIN - 420, 'Green Point', '0.4 km')]
    P = S['place']; up, dn = sides('chapmans')
    Q = random.Random(77); GAL = ((2874, 3052), (3104, 3158)); V3 = ('za_villaa', 'za_villab', 'za_villac')
    # ---- the cliff road: layered sandstone over grey granite at the rider's right hand, the half-tunnel, the overhang
    P += [put(('za_rockgala', 'za_rockgalb')[k % 2], round(GAL[0][0] + 4.1 + 8.2 * k, 1), 'right', 0, facing='along', rot=-90, roadYM=0, lean=True, overRoad=True, clearM=0) for k in range(21)] + [put('za_rockhanga', round(GAL[1][0] + 4.1 + 8.2 * k, 1), 'right', 0, facing='along', rot=-90, roadYM=0, lean=True, overRoad=True, clearM=0) for k in range(6)]
    NETS = ((2440, 2520), (3560, 3640), (5300, 5380))
    P += [put(('za_rockkransa', 'za_rockkransb')[Q.random() < .5], round(m, 1), 'right', 7.0, roadYM=-.5, lean=True, clearM=8) for m in [1990 + 10.6 * k for k in range(374)] if up(round(m)) == 'right' and not any(u - 9 < m < v + 9 for u, v in GAL + NETS)]   # (one wall, piece into piece)
    P += [put('za_net', round(m, 1), 'right', 6.4, facing='along', rot=90, unlessBuilt=2) for a, b in NETS for m in [a + 8.1 * k for k in range(int((b - a) / 8.1))]]
    P += [pinned('za_peakrock', -34.0590, 18.3375, 205, yAbs=0, scale=1.6), pinned('za_havenpier', -34.0502, 18.3484, 90, yAbs=0)] + [pinned(('za_apostelpeaka', 'za_apostelpeakb')[k % 2], la, lo, 292 + 14 * (k % 3), yAbs=y - 10, scale=1.25) for k, (la, lo, y) in enumerate(((-34.0015, 18.3562, 440), (-33.9970, 18.3628, 440), (-33.9928, 18.3722, 490), (-33.9893, 18.3737, 440), (-33.9858, 18.3755, 440), (-33.9822, 18.3775, 450), (-33.9788, 18.3792, 460), (-33.9752, 18.3855, 460), (-33.9712, 18.3885, 500), (-33.9668, 18.3920, 500), (-33.9622, 18.3985, 490)))]   # (the Sentinel across the bay, the harbour at its foot)
    P += [put('za_rockgranietb', m, 'left', l, clearM=8, scale=k) for k, m, l in ((1, 2300, 11.5), (.6, 3700, 10), (1, 4700, 12), (.6, 5160, 10.5), (1, 6250, 13), (1, 7080, 13), (.6, 7960, 10.5), (1, 8950, 13), (1, 15640, 12.5), (.6, 16020, 10.5), (1, 16420, 12.5), (1, 16980, 13), (.6, 17320, 10.5), (1, 18210, 12), (.6, 19220, 10.5), (1, 20010, 12), (1, 20640, 12), (.6, 21290, 10.5), (1, 24420, 12))]
    P += [put('za_rockgranietb', m, 'right', 13, clearM=8) for m in (1180, 1620, 6120, 6420, 7010, 7560, 8160, 8700, 14790, 14980, 15420, 15980, 16540, 17080, 17560, 18260, 18700, 19420, 20260, 20860, 21420)] + [put('za_rockgranietb', m + Q.randrange(24), 'right', l + Q.randrange(5), scale=round(Q.uniform(.3, .75), 2), y=-.6) for m in every(15900, 21700, 150) for l in (17, 27)]   # (and rocks lying out on the bank under the Twelve Apostles)
    P += [put('za_rockstacksee', m, 'left', l, yAbs=0, overRoad=True) for m, l in ((18130, 108), (18430, 84), (18900, 60), (19180, 76), (19500, 64), (19640, 62), (20120, 54), (20300, 62), (20560, 66), (21030, 66), (21120, 56), (21420, 78), (22430, 74), (22720, 74), (25850, 84), (26140, 66), (26330, 70), (28610, 66), (29410, 66))]
    P += [put('za_tolhekarch', 7312, 'right', 0, facing='along', rot=-90, roadYM=0, lean=True, overRoad=True, clearM=12), put('za_rockfort', 8455, 'right', 13.5, clearM=20), put('za_rockluiperd', 9428, 'left', 10.5, rot=180, clearM=6), put('za_kramat', 19971, 'right', 14, clearM=9)]
    P += [put('za_rockbank', m + Q.randrange(-12, 13), 'right', (12.5, 17, 14, 21)[k % 4], scale=(1, 1.15, .85, 1.25)[k % 4], y=1.5, clearM=5) for k, m in enumerate([14752, *every(15950, 21650, 62)])]   # (ledges and tall fynbos break up the long bank)
    # ---- the towns: hotels, garden walls and gates, terraced houses over the sea, the palm strip
    P += [put('za_hotela', 9622, 'right', 22, clearM=19), put('za_hotelb', 18985, 'right', 32, clearM=28)] + [put(('za_strooka', 'za_strookb', 'za_strookc')[k % 3], m, 'right', 14.2, clearM=9) for k, m in enumerate((9748, 9764, 9780, 9850, 9866, 9882, 10128, 10144, 11215, 11231, 11262, 11340, 11356, 11372, 28682, 28698, 29122, 29138, 29154))]
    P += [put('za_perdekamp' if k % 4 == 1 else 'za_perdekampb', round(m, 1), sd, 7.6, roadYM=-.1, lean=True, unlessBuilt=3) for a, b, sd in ((165, 660, 'left'), (165, 300, 'right'), (400, 560, 'right')) for k, m in enumerate([a + 12 * q for q in range(int((b - a) / 12))])] + [put('za_hotela', 350, 'right', 25, clearM=19)]   # (Noordhoek: paddocks, the farm village)
    for a, b, p in ((680, 1180, .6), (9540, 9690, .9), (9975, 11180, .85), (11470, 13980, .88), (21800, 22860, .75), (24500, 26880, .7), (27000, 29900, 1)):   # garden fronts, wall to wall
        for sd in ('left', 'right'):
            wall = ''
            for k in range(int((b - a) / 12.2)):
                m = a + 12.2 * k
                if Q.random() > p or 10815 < m < 10865 or 770 < m < 820 or 10728 < m < 10760 or 26335 < m < 26368 or 24950 < m < 25250 or m > 26950 and sd == 'left' or any(abs(m - x) < 13 for x in (28690, 29130)): continue
                wall = Q.choice([x for x in ('za_tuinmuur', 'za_tuinmuurb', 'za_tuinmuurc') if x != wall]); P.append(put(wall, round(m, 1), sd, 7.2, roadYM=-.05, lean=True, unlessBuilt=3))
    P += [put(V3[k % 3], m, sd, l, roadYM=.05, clearM=10) for k, (m, sd, l) in enumerate([(m, 'left', 14.5) for m in (15150, 15172, 15196, 15230, 15254)] + [(m, 'right', 15) for m in (12050, 12480, 13130, 13660, 21905, 22060, 22082, 22240, 22262, 22284, 22420, 22560, 22582, 22700, 24560, 24582, 24800, 24822, 24930, 25330, 25352, 25420, 25640, 25662, 25760, 25930, 25952, 26090, 26260, 26282, 26480, 26640, 26662)] + [(m, 'left', 14.5) for m in (25300, 25322, 25480, 25560, 25582, 25700)])]
    P += [put(('za_strooka', 'za_strookb', 'za_strookc', 'za_strookb', 'za_strooka')[k % 5], round(23190 + 15.4 * k), 'right', 16, clearM=9) for k in range(32) if k % 8 != 7 and k != 4] + [put('za_speelplek', 28541, 'left', 9.5, roadYM=-.05, lean=True, clearM=5), put('za_speelplek', 29330, 'left', 9.5, roadYM=-.05, lean=True, clearM=5), put('za_paviljoen', 28075, 'left', 31, rot=0, roadYM=-.3, clearM=24)]
    P += [pinned('za_stadion', -33.903453, 18.411144, 350, clearM=150, y=-1), pinned('za_rooiwit', -33.901411, 18.399901, 60, clearM=9)]
    P += [put(('za_woonstel', 'za_woonstelb')[k % 2], m, 'right', 24, clearM=14, unlessBuilt=8) for k, m in enumerate((26950, 27200, 27480, 27760, 28080, 28420, 28760, 29100, 29420, 29700))]
    P += [put('za_palmrock', a + 17 * k, sd, 8, clearM=2) for a, sd in ((9706, 'left'), (11196, 'left'), (11204, 'right')) for k in range(15)]
    P += [put('za_palmrock', m, sd, l, clearM=2, unlessBuilt=3) for m, sd, l in [(CAM - 480 + 15 * k, 'left', (7.6, 11)[k % 2]) for k in range(56)] + [(9520 + 16 * k, 'left', 7.8) for k in range(30)] + [(18950 + 12 * k, 'right', 9) for k in range(7)] + [(27020 + 24 * k, 'left', (7.6, 12.5)[k % 2]) for k in range(140) if 27020 + 24 * k < END - 12 and abs(27020 + 24 * k - 28075) > 30]] + [put('za_sambreel', m, 'left', l, clearM=4, unlessBuilt=3) for m in every(CAM - 400, CAM + 340, 40) for l in (24, 40)]
    P += [{**q, 'roadYM': -.55} for q in rail(CAM - 500, CAM + 360, 'left', 9.4)] + [{**q, 'roadYM': -.35} for q in rail(26960, END - 10, 'left', 14)] + lamps(9600, 10900) + lamps(CAM - 600, CAM + 500) + lamps(26900, END - 20)
    far = NO.water('chapmans', ((9300, 10600),), (90, 700), 20, 150, step=60, q0=30); P += [pinned(('za_treiler', 'za_treilerb', 'za_skuit')[i % 3], a, b, R.randrange(360), yAbs=-.1) for i, (a, b, *_) in enumerate(far[:14])]
    sea = NO.water('chapmans', ((2000, 9000), (16000, 29800)), (260, 1500), 60, 900, step=200, q0=80); P += [pinned(('za_skuit', 'za_treiler')[i % 2], a, b, R.randrange(360), yAbs=-.1) for i, (a, b, *_) in enumerate(sea[::3])]
    bay = NO.water('chapmans', ((28500, END - 100),), (900, 2600), 110, 900, step=200, q0=100); P += [pinned('za_skip', a, b, (c + 80) % 360, yAbs=-.4) for a, b, c, *_ in bay[:3]]
    surf_ = NO.water('chapmans', ((CAM - 400, CAM + 400), (15800, 17600), (24300, 25400)), (110, 420), 20, 130, step=80, q0=20); P += [pinned('za_branders', a, b, (c + 180) % 360, yAbs=-.05) for a, b, c, *_ in surf_[:9]]
    P += [put('za_bobbejaan', m, 'right', 8, clearM=3, unlessBuilt=3) for m in (1700, 8600)]
    P += [put('za_kraam', m, sd, 11.5, clearM=6, unlessBuilt=3) for m, sd in ((70, 'right'), (TOP - 40, 'left'), (HOU + 40, 'left'), (SUI - 60, 'right'), (CAM + 120, 'right'), (FIN - 130, 'right'))] + [put('za_vlag', m, sd, 7.9, unlessBuilt=2) for m, sd in ((22, 'left'), (HOU, 'right'), (CAM, 'right'), (FIN - 26, 'right'), (FIN - 150, 'right'))] + [put('za_benk', m, 'left', 8.4, unlessBuilt=2) for m in (TOP + 20, 17900, 20700, SEA + 200, *every(27120, 29800, 130))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (120, 900, TOP - 100, TOP - 88, 9650, 9820, 10050, HOU + 200, 12700, 16400, 17880, 17892, 19300, 20710, BAK, CAM - 300, CAM - 288, CAM - 200, CAM + 260, CAM + 272, CLI, CLI + 12, 26700, 27300, 27900, 28600, 29200, 29800) if m != BAK])
    S['life'] = {'kit': 'wildlife', 'name': 'Cape Town', 'ravens': 1, 'eagles': 0, 'gulls': 12, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 272, 'side': 'left', 'pushM': 8, 'liftM': 10, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 4}
    S['qcAccept'] = [{'check': c, 'fromM': 1900, 'toM': 9300, 'why': 'the ledge and the half-tunnel: rock straight up from the road’s inner edge and a drop off its outer one are what this road is (scene "ledge")'} for c in ('verge-wall', 'verge-step', 'mesh-coarse')]
    S['preview'] = {'positionM': TOP - 500, 'camera': 'chase'}
    from chapmans import dress; return dress(S)      # [chapmans treatment, 24 Dec 2026] tools/chapmans/


SCENES = {'capepoint': capepoint, 'franschhoek': franschhoek, 'swartberg': swartberg, 'chapmans': chapmans}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
