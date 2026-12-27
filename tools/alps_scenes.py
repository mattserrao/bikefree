#!/usr/bin/env python3
"""[alps, 17 Dec 2026] Writes the Switzerland and Austria row's four scenes: Tremola, Furka Pass, Grossglockner, Lavaux.

Owner, 17 Dec: "proceed with Austria and Switzerland the South Africa expansions using the same format as above. Ask questions as needed." Answers:
Grossglockner in early summer with snow walls by the road, a second start at Ferleiten; crowds at each finish; riders keep right. Routes and lights
as on the "Nine more regions" page: Tremola bright and cold with patches of snow, the Furka a late-summer afternoon, Lavaux a golden evening.

It stands on tools/italy_scenes.py's Alpine base (the "alps" pack) and the Norway and New Zealand rows' helpers.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/alpen/alpen.py          the kits
  python3 tools/alps_scenes.py                  these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow a,b --cellM 300
                                                (tremola 2350,2900; furka 2500,3000; glockner 2250,2800; lavaux 2000,2600)
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (17 Dec 2026).
"""
import importlib, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import newzealand_scenes as N
import norway_scenes as NO
import spain_scenes as E
from italy_scenes import FINISH_VIEW, kit, put
from france_scenes import pinned, road_spots
from japan_scenes import line
from newzealand_scenes import falls, row

CH, AT, KREUZ, ALP, SEE = ['ch'], ['h', '#c8102e', '#f7f6f1', '#c8102e'], ['h', '#d8232a', '#f2efe6', '#d8232a'], ['h', '#3f6a44', '#f2efe6', '#c8322a'], ['h', '#2f6f9a', '#f2efe6', '#f2b52e']
# ([route QC, 20 Dec 2026] KREUZ was Austria's red-white-red and ALP Hungary's tricolour, both waved on the Swiss passes: the cantons' own flags, and the fans who
#  come over the border: Ticino red over blue, Valais white and red side by side, Vaud white over green, Italy and Germany)
TI, VS, VD, IT_, DE_FLAG = ['h', '#d8232a', '#1f5aa6'], ['v', '#f2efe6', '#d8232a'], ['h', '#f2efe6', '#3f8a44'], ['v', '#009246', '#f4f4f0', '#ce2b37'], ['h', '#1a1a1a', '#dd0000', '#ffce00']
CARS = ('al_bil', 'al_bilb', 'al_bobil', 'al_bil')
every = range


def base(rid, title, region, desc, seed, kits):
    S = I.base(rid, title, region, desc, seed); S['kits'] = kits; S['packs'] = ['alps']
    S['verge']['markers'] = {'units': 'km', 'climbs': []}; S['verge']['rails'] = False; S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['roadAlign'] = {'turns': {'minRadiusM': 10, 'maxShiftM': 4, 'marginM': 25}}; S['places'].update(trimM=5.2, footprints=['osm']); S['osm'].update(corridorM=1500); S['terrainBuild'].update(padM=8000)
    S['vegetation'].update(canopyM=20, coverBoost=2.0, sliceScatter=True, offRoad=True, windows={'everyM': 560, 'lengthM': 220, 'reachM': 340, 'downhill': True, 'downhillM': 200, 'keep': .08, 'atLengthM': 240, 'at': []})
    return S


def race(finish, end, crowds, words, seed, flags, labels, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o); R['labels'] = labels; R['paintWords'] = list(words); R['fanShirts'] = ['#d8232a', '#f2efe6', '#3f6a44', '#f2b52e', '#2f4f8a']; return R
DE = {'finish': 'ZIEL', 'flamme': 'LETZTER KM', 'km': 'NOCH {n} KM', 'start': 'START'}
IT = {'finish': 'ARRIVO', 'flamme': 'ULTIMO KM', 'km': '{n} KM', 'start': 'PARTENZA'}
FR = {'finish': 'ARRIVÉE', 'flamme': 'DERNIER KM', 'km': '{n} KM', 'start': 'DÉPART'}


def sign(style):
    info = lambda m, title, *lines, side='right': {'atM': m, 'kind': 'info', 'style': style, 'title': title, 'lines': list(lines), 'side': side}
    town = lambda m, title, *lines: {'atM': m, 'kind': 'town', 'style': style, 'title': title, 'lines': list(lines)}
    alt = lambda m, title, a, side='left': {'atM': m, 'kind': 'col', 'style': style, 'title': title, 'alt': a, 'side': side}
    return info, town, alt


def sides(rid, lo=.6): side = I.uphill(rid, lo); up = lambda m: side(m) or 'left'; return up, lambda m: 'left' if up(m) == 'right' else 'right'
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def fences(R, spans, lat=7.0, gap=.04): return [put('al_zaun', round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=3) for a, b, sd in spans for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))] if R.random() > gap]
def walls(up, dn, spans, lat=4.7): return [put('al_snokant', round(m, 1), sd, round(lat + .25 * math.sin(m / 23), 2), roadYM=-.1, lean=True) for a, b, s in spans for m in [a + 6 * k for k in range(int((b - a) / 6))] for sd in ([up(m), dn(m)] if s == 'ud' else [up(m)])]
def stones(a, b, sd, up, step=6.0): return [put('al_wehrstein', round(m, 1), (sd if sd in ('left', 'right') else sd(m)), 4.3, facing='along', rot=90, roadYM=-.12, lean=True) for m in [a + step * k for k in range(int((b - a) / step))]]
def cows(*spots): return [{'atM': m, 'radiusM': r, 'count': n, 'lateralM': 90} for m, r, n in spots]


# ====================================================================================== Tremola
def tremola():
    END = (len(line('tremola')) - 1) * 10; FIN = END - 60; R = random.Random(121); BAR, PON, SETT, HOS = 5420, 7050, 7000, 11750
    S = base('tremola', 'Tremola', 'Ticino, Switzerland',
             'The old Gotthard road. From Airolo’s granite houses up through the larches, the motorway humming somewhere under the mountain, to the mouth of the Val Tremola, the trembling valley. There the asphalt stops. Twenty-four hairpins of hand-laid granite setts, stacked like a staircase one above another, every one of them held up by a wall, to the lakes and the old hospice on the pass.', 12101, ['models/alpen/gotthard.json'])
    S['places'].update(powerM=0, none=[[46.55553, 8.56800, 34], [46.5552, 8.5669, 22], [46.5568, 8.56835, 40], [46.52857, 8.58604, 30], [46.5281, 8.5845, 40], [46.53377, 8.58761, 30], [46.55191, 8.57076, 30]])
    S['sound'] = {'note': 'cowbells, a stream under the road, wind on the pass; tyres drumming on the setts; a crowd by the lake', 'base': {'woods': .4, 'open': .35}, 'rules': {'cowbells': True}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 46, 'az': 150}, 'windowM': 5000, 'tune': {'exposure': 1.22, 'top': '#2a72c4', 'horizon': '#d4e4f0', 'sun': '#fff1da', 'hemiSky': '#eef4f8', 'hemiGround': '#a8a898', 'hemiI': 1.45, 'sunI': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.13, 'contrast': .09, 'warm': .04, 'lift': .015, 'sun': 1.1, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'grass': '#8ca058', 'meadow': '#a4aa68', 'rock': '#a09e98', 'cliff': '#96948e', 'cutRock': '#94918a', 'scree': '#a09d96', 'sand': '#aaa698', 'water': '#1f5f7a', 'shallowWater': '#4f94a0', 'snow': '#f6f9fc', 'shrub': '#6f7a44', 'hay': '#b0ac68', 'farmland': '#8a9a54', 'village': '#98968a', 'villageAmount': .45, 'farTint': '#9db2ca', 'farTintAmount': .34, 'alpineScree': 1.15, 'turfNeutral': .7}
    S['snowLineM'], S['treelineM'] = 2420, 1880
    V = S['vegetation']; V['zones']['bands'] = [{'maxM': 1400, 'mix': {'ash': .2, 'beech': .25, 'aspruce': .3, 'alarch': .25}}, {'mix': {'alarch': .55, 'aspruce': .4, 'arolle': .05}}]; V['zones']['town'] = {'ash': .4, 'walnut': .3, 'alarch': .3}; V['zones'].update(bareAboveM=2150, bare='astone')
    V.update(cover=['shortgrass', 'grass', 'gentian', 'shortgrass', 'marguerite', 'shortgrass'], coverScale=[.45, .9], vergeDensity=.75, forestDensity=.75); V['windows'].update(at=[2000, 3600, 5200, PON, 7600]); S['viewLanes'] = [{'fromM': PON - 200, 'toM': END, 'widthM': 18}]
    S['suite'] = {**S['suite'], 'vergeCards': {'density': .22, 'outM': 11, 'tint': ['#8f9c58', '#a0a464', '#82924e', '#aea870'], 'flowers': .05}}
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .6, 'scree': .6, 'cuts': .7}, 'snow': {'gullies': .95, 'ledges': .6, 'blanket': .4}, 'meadow': {'mottle': .9}, 'forest': {'crowns': .85, 'boost': 1.5}, 'haze': {'strength': .14, 'rangeM': 20000, 'falloffM': 1500, 'blue': .6}, 'ridgeInk': {'strength': .32, 'thresh': .2, 'startM': 500}, 'clouds': {'count': 9, 'minM': 8000, 'maxM': 17000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 110000, 'airDensity': .00004, 'airFalloff': .0014, 'haze': .1}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Bright and cold', 'clouds': 'Cloud on the pass', 'rain': 'Sleet from the north'}}
    S['farLand'] = {'file': 'routes/scenes/tremola-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 110000}; S['water'] = {'lakeReachM': 5000}; S['terrainBuild'].update(minLakeHa=.8)
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.16, 'warm': .03, **o}; c = lambda a, b: {'fromM': a, 'toM': b, 'surface': 'cobble', 'tone': 1.5, 'warm': .3, 'pavedM': 6.2, 'edges': False}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, BAR, pavedM=6.6, centre=.85, patches=.25), w(BAR, SETT, pavedM=6.2, centre=0, patches=.4), c(SETT, END)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': .8, 'parapetM': .45, 'color': '#86847e'}
    S['verge']['markers']['climbs'] = [{'name': 'Tremola', 'fromM': PON, 'toM': FIN}]
    S['mountainRoad'].update(waterfalls=falls('tremola', ((5600, 10800),), R, n=7, reach=(160, 1000), gap=360, wide=(6, 12)), guardwalls=[{'fromM': 1900, 'toM': SETT - 40, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}], culverts={'fromM': 1200, 'toM': PON - 60, 'minDepthM': 2, 'maxCount': 26}, chevrons={'fromM': 900, 'chevronDeg': 55, 'toM': PON},
        snowbanks=[{'lat': la, 'lon': lo, 'radiusM': r, 'count': n} for (la, lo, _), r, n in ((line('tremola')[960], 380, 14), (line('tremola')[1120], 380, 20))])
    S['bridges'] = [{'fromM': 7040, 'toM': 7075}]; S['bridgeColors'] = {'structure': '#94918a', 'rail': '#9a978e'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 3000, 'preset': 'leventina'}, {'fromM': 3000, 'preset': 'leventina'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 900, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 420]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 16, 'color': '#a9a69c', 'pattern': 'slab'}, {'fromM': HOS - 110, 'toM': END, 'reachM': 20, 'color': '#a3a096', 'pattern': 'slab'}]
    info, town, alt = sign('ch')
    S['raceDay'] = race(FIN, END, [(0, 170, .7, 2, .8, 'Airolo'), (BAR - 60, BAR + 60, .4, 2, .82, 'Motto Bartola'), (8600, 8860, .5, 2, .9, 'Val Tremola'), (10300, 10620, .6, 2, .92, 'Gli ultimi tornanti'), (HOS - 200, FIN - 110, 1.0, 3, .95, 'San Gottardo'), (FIN - 110, END, 1.4, 3, .97, 'Arrivo')], ['HOPP SCHWIIZ!', 'FORZA!', 'HOPP HOPP', 'DAI DAI DAI', 'TREMOLA', 'SAN GOTTARDO', 'GRANITO', 'SU SU SU', 'ALLEZ!', '24 TORNANTI', 'VAI!'], 121, [CH, TI, CH, IT_, TI], IT, kom=[(FIN - 8, 'San Gottardo')])
    S['boards'] = [info(50, 'La Tremola', f'San Gottardo {END / 1000:.1f} km'), town(260, 'Airolo'), info(1200, 'Passo del San Gottardo', 'Strada vecchia'), info(BAR - 80, 'Motto Bartola', '1527 m'), info(PON - 120, 'Val Tremola', 'Pavé · 5 km'), alt(10280, 'Tremola', 1955), alt(HOS - 60, 'Passo del San Gottardo', 2106)]
    P = S['place']; up, dn = sides('tremola')
    P += [pinned('al_ospizio', 46.55560, 8.56802, 250, clearM=16), put('al_kapelle', 11980, 'left', 26, clearM=8, unlessBuilt=7), put('al_kutsche', HOS + 60, 'left', 11, facing='along', rot=90, clearM=8, unlessBuilt=4), put('al_kutsche', 110, 'right', 10, facing='along', rot=90, clearM=8, unlessBuilt=5), put('al_alphorn', HOS + 130, 'right', 12, clearM=4, unlessBuilt=3)]
    P += [put(a, m, sd, l, clearM=8, unlessBuilt=7) for a, m, sd, l in (('al_rustico', 700, 'right', 17), ('al_rustico', 2050, 'left', 18), ('al_rustico', 3900, 'right', 18), ('al_stadel', 1300, 'right', 18), ('al_stadel', 3300, 'left', 18), ('al_rustico', BAR + 140, 'left', 18), ('al_stadel', 6000, up(6000), 18))] + [put('al_madonna', m, sd, 6.4, clearM=2, unlessBuilt=2) for m, sd in ((820, 'right'), (3000, up(3000)), (PON - 60, up(PON - 60)), (HOS - 150, 'right'))]
    P += stones(7090, HOS - 130, dn, up) + fences(R, [(1350, 1800, 'left'), (2300, 2800, 'right'), (3950, 4350, 'left')])
    P += [put('al_holz', m, sd, 9, facing='along', rot=90, clearM=4, unlessBuilt=3) for m, sd in ((2900, 'right'), (4600, up(4600)))] + [put('al_geroell', m, up(m), 17 + k % 3 * 4, clearM=8, unlessBuilt=5) for k, m in enumerate((7500, 8300, 9200, 10100, 10900, 11350))] + [put('al_marmot', m, up(m), 8.5, clearM=2, unlessBuilt=2) for m in (7900, 9500, 10800)] + [put('al_steinmann', m, sd, 12, clearM=3, unlessBuilt=3) for m, sd in ((11300, 'left'), (11480, 'right'), (FIN - 30, 'left'))]
    P += [put('al_stand', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((90, 'left'), (BAR + 20, 'right'), (FIN - 70, 'right'))] + [put('al_flaggch', m, sd, 7.6, unlessBuilt=2) for m, sd in ((22, 'right'), (BAR - 10, 'right'), (HOS - 90, 'left'), (FIN - 24, 'right'), (FIN - 110, 'left'))] + [put('al_benk', m, sd, 8.8, unlessBuilt=2) for m, sd in ((BAR + 60, 'right'), (HOS + 20, 'right'), (FIN - 40, 'right'))] + [put('al_brunnen', m, sd, 6.6, clearM=2, unlessBuilt=2) for m, sd in ((300, 'left'), (BAR - 40, 'left'))]
    P += [put('al_bus', HOS + 10, 'left', 8.5, facing='along', rot=90, clearM=7, unlessBuilt=3), put('al_motorrad', HOS - 60, 'right', 7.5, facing='along', rot=0, clearM=3, unlessBuilt=2)] + parked(R, [(m, R.choice(('left', 'right'))) for m in (150, 162, 340, 1000, 2600, BAR - 110, BAR - 98, BAR + 100, HOS - 30, HOS - 18, FIN - 190)])
    S['life'] = {'kit': 'wildlife', 'name': 'Gotthard', 'ravens': 6, 'eagles': 2, 'moments': [{'kind': 'marmot', 'atM': 9800, 'count': 2, 'where': 'uphill', 'lateralM': [10, 20], 'spacingM': 7}], 'cows': cows((1500, 200, 8), (2500, 200, 8), (4150, 220, 9), (5900, 220, 8)), 'marmots': [{'atM': 8900, 'radiusM': 160, 'count': 3}]}
    S['finishView'] = {**FINISH_VIEW, 'brakeMps2': 4, 'bearingDeg': 150, 'side': 'right', 'pushM': 6, 'liftM': 13, 'pitchDeg': -5, 'arcM': 8, 'arcUpM': 5}
    S['qcAccept'] = [{'check': c, 'fromM': 10400, 'toM': 14400, 'why': 'the two smallest hairpins of the old road, eight metres in radius, as surveyed'} for c in ('heading-sharp', 'heading-jitter')]
    S['preview'] = {'positionM': 7560, 'camera': 'chase'}
    from tremola import dress      # [tremola treatment, 26 Dec 2026] the granite street, the staircase of walls, the lakes and the hospice under Pizzo Lucendro: tools/tremola/
    return dress(S, sys.modules[__name__])


# ====================================================================================== Furka Pass
def furka():
    END = (len(line('furka')) - 1) * 10; FIN = END - 60; R = random.Random(122); NIK, GLE, BEL = 1480, 6410, 13920
    S = base('furka', 'Furka Pass', 'Valais, Switzerland',
             'To the source of the Rhône. Out of Oberwald’s sun-black timber houses, up through the spruce with the steam train for company, to Gletsch, where a grand hotel stands alone in an empty valley at the foot of where the glacier used to be. Then the famous bends, the Belvédère hanging in the last of them beside what is left of the ice, and a long bare ramp to 2,429 metres. A late-summer afternoon.', 12202, ['models/alpen/furka.json'])
    S['places'].update(none=[[46.57678, 8.38824, 18], [46.56256, 8.36181, 34], [46.56211, 8.36091, 14]])
    S['sound'] = {'note': 'cowbells, the young Rhône, a steam whistle in the valley; meltwater under the ice; a crowd at the pass', 'base': {'woods': .4, 'open': .35}, 'rules': {'cowbells': True}}
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 30, 'az': 246}, 'windowM': 5000, 'tune': {'exposure': 1.1, 'top': '#3a7ac6', 'horizon': '#e6dfd0', 'sun': '#ffe4ba', 'hemiSky': '#e8eff5', 'hemiGround': '#a09a80', 'hemiI': 1.3, 'sunI': 1.15}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .08, 'warm': .14, 'lift': .015, 'sun': 1.12, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#87954c', 'meadow': '#a09a58', 'rock': '#8f8a80', 'cliff': '#868178', 'cutRock': '#98928a', 'scree': '#a8a198', 'sand': '#b0a998', 'water': '#4f8f9a', 'shallowWater': '#86b8b8', 'snow': '#f7f7f6', 'ice': '#b9dcea', 'shrub': '#8a7a40', 'hay': '#bdae66', 'farmland': '#96994f', 'village': '#9a9484', 'villageAmount': .45, 'farTint': '#aab4c4', 'farTintAmount': .33, 'alpineScree': 1.1, 'turfNeutral': .6}
    S['snowLineM'], S['treelineM'] = 2620, 1980
    V = S['vegetation']; V['zones']['bands'] = [{'maxM': 1600, 'mix': {'aspruce': .55, 'alarch': .3, 'ash': .15}}, {'mix': {'alarch': .5, 'aspruce': .3, 'arolle': .2}}]; V['zones']['town'] = {'alarch': .4, 'ash': .4, 'aspruce': .2}; V['zones'].update(bareAboveM=2420, bare='astone')
    V.update(cover=['shortgrass', 'grass', 'campanula', 'shortgrass', 'marguerite', 'haygrass'], coverScale=[.5, .95], vergeDensity=.8, forestDensity=.8); V['windows'].update(at=[2200, 4000, 5400, GLE, 8000]); S['viewLanes'] = [{'fromM': GLE - 300, 'toM': END, 'widthM': 20}]
    S['suite'] = {**S['suite'], 'vergeCards': {'density': .26, 'outM': 11, 'tint': ['#a09c56', '#b0a660', '#8f924c', '#bcae6c'], 'flowers': .05}}
    S['glaciers'] = [{'name': 'Rhonegletscher', 'lat': 46.5915, 'lon': 8.3868, 'radiusM': 1500, 'aspect': .42, 'angle': 92, 'dropM': 330}, {'name': 'Rhonegletscher (firn)', 'lat': 46.618, 'lon': 8.3905, 'radiusM': 2300, 'aspect': .7, 'angle': 85, 'dropM': 320}]
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .55, 'scree': .7, 'cuts': .7}, 'snow': {'gullies': .9, 'ledges': .5, 'blanket': .4}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .85, 'boost': 1.5}, 'haze': {'strength': .18, 'rangeM': 18000, 'falloffM': 1500, 'blue': .45}, 'ridgeInk': {'strength': .32, 'thresh': .2, 'startM': 500}, 'clouds': {'count': 14, 'minM': 7000, 'maxM': 17000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 8000, 'fogFarM': 100000, 'airDensity': .00005, 'airFalloff': .0013, 'haze': .14}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late-summer afternoon', 'clouds': 'Cloud over the Grimsel', 'rain': 'A mountain shower'}}
    S['farLand'] = {'file': 'routes/scenes/furka-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 110000}; S['water'] = {'lakeReachM': 5000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .06, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 500, pavedM=6.0, centre=0, patches=.3), w(500, GLE, surface='fresh', tone=1.14, pavedM=6.8, centre=1), w(GLE, END, pavedM=6.4, centre=.85, patches=.25)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': 1, 'parapetM': .5, 'color': '#96918a'}
    S['verge']['markers']['climbs'] = [{'name': 'Furka', 'fromM': GLE, 'toM': FIN}]
    S['mountainRoad'].update(waterfalls=falls('furka', ((3000, 13600),), R, n=9, reach=(200, 1300), gap=420, wide=(6, 13)), guardwalls=[{'fromM': 1100, 'toM': 13180, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, {'fromM': 15920, 'toM': FIN - 120, 'dropM': 3, 'openAtBuildingsM': 14}], culverts={'fromM': 1100, 'toM': 13600, 'minDepthM': 2, 'maxCount': 34}, chevrons={'fromM': 700, 'chevronDeg': 55})
    S['bridges'] = [{'fromM': a, 'toM': b, 'style': 'haunch'} for a, b in ((4255, 4300), (4880, 4945))]; S['bridgeColors'] = {'structure': '#9c978c', 'rail': '#a8a49a'}   # ([route QC, 21 Dec] the open balustrade read as a flat slab on the pass: a steel-railed girder, as the Swiss build them)
    S['buildingKit'] = kit([{'preset': 'goms'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 600, 'widthM': 1.5, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 260]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 14, 'color': '#aca698', 'pattern': 'slab'}, {'fromM': GLE - 70, 'toM': GLE + 60, 'reachM': 16, 'color': '#aca698', 'pattern': 'plain'}, {'fromM': BEL - 60, 'toM': BEL + 70, 'reachM': 16, 'color': '#aca698', 'pattern': 'plain'}, {'fromM': FIN - 90, 'toM': END, 'reachM': 20, 'color': '#aca698', 'pattern': 'plain'}]
    info, town, alt = sign('ch')
    S['raceDay'] = race(FIN, END, [(0, 170, .7, 2, .8, 'Oberwald'), (GLE - 110, GLE + 70, .7, 2, .88, 'Gletsch'), (13700, 13830, .8, 2, .93, 'Belvédère'), (13915, 14050, .8, 2, .93, 'Belvédère'), (FIN - 420, FIN - 120, .9, 2, .94, 'Furkapass'), (FIN - 120, END, 1.4, 3, .97, 'Ziel')], ['HOPP SCHWIIZ!', 'HOPP HOPP', 'ALLEZ ALLEZ', 'FURKA', 'GLETSCH', 'GIB GAS!', 'SCHNÄLLER!', 'COURAGE', 'RHÔNE', 'ZIEH!', 'BELVÉDÈRE'], 122, [CH, VS, CH, VS, CH], DE, kom=[(GLE - 30, 'Gletsch'), (FIN - 8, 'Furkapass')])
    S['boards'] = [info(50, 'Furka-Klassiker', f'Furkapass {END / 1000:.1f} km'), town(230, 'Oberwald'), info(700, 'Furkapass', 'Grimselpass'), info(NIK - 70, 'St. Niklaus'), town(GLE - 150, 'Gletsch'), info(GLE + 110, 'Furkapass', '10 km · 6.7 %'), info(BEL - 150, 'Rhonegletscher', '2,280 m'), alt(FIN - 150, 'Furkapass', 2429)]
    P = S['place']; up, dn = sides('furka')
    P += [pinned('al_belvedere', 46.576667, 8.388364, 50, clearM=12), pinned('al_grandhotel', 46.56256, 8.36181, 135, clearM=26), pinned('al_eistor', 46.57800, 8.38650, 150, clearM=5), put('al_dampfbahn', 6230, 'right', 30, facing='along', rot=90, clearM=12, unlessBuilt=5), put('al_kapelle', NIK, 'right', 30, clearM=9, unlessBuilt=7), put('al_kapelle', GLE + 130, 'left', 34, clearM=9, unlessBuilt=7), put('al_alphorn', GLE + 30, 'right', 12, clearM=4, unlessBuilt=3)]
    P += [put(a, m, sd, l, clearM=8, unlessBuilt=7) for a, m, sd, l in (('al_chalet', 560, 'right', 19), ('al_chaletb', 760, 'left', 20), ('al_stadel', 660, 'left', 17), ('al_stadel', 1050, 'right', 17), ('al_stadel', 1900, 'left', 18), ('al_chalet', 2100, 'right', 20), ('al_stadel', 3400, up(3400), 18), ('al_stadel', 5300, up(5300), 18), ('al_stadel', 7300, up(7300), 19))]
    P += fences(R, [(800, 1250, 'right'), (1650, 2050, 'left'), (2200, 2500, 'right'), (6700, 7250, 'left')]) + [put('al_holz', m, up(m), 9, facing='along', rot=90, clearM=4, unlessBuilt=3) for m in (2700, 4700)] + stones(13200, BEL - 30, dn, up) + stones(BEL + 60, 15900, dn, up)
    P += [put('al_geroell', m, up(m), 18 + k % 3 * 4, clearM=8, unlessBuilt=5) for k, m in enumerate((9200, 10600, 11800, 12800, 14600, 15500, 16200))] + [put('al_marmot', m, up(m), 8.5, clearM=2, unlessBuilt=2) for m in (8800, 11200, 15100)] + [put('al_steinmann', m, sd, 12, clearM=3, unlessBuilt=3) for m, sd in ((15900, 'left'), (FIN - 40, 'left'), (FIN - 170, 'right'))]
    P += [put('al_stand', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((110, 'left'), (GLE - 50, 'right'), (BEL + 70, up(BEL + 70)), (FIN - 80, 'left'))] + [put('al_flaggch', m, sd, 7.6, unlessBuilt=2) for m, sd in ((22, 'right'), (GLE - 90, 'right'), (BEL - 40, 'left'), (FIN - 24, 'right'), (FIN - 110, 'left'))] + [put('al_benk', m, sd, 8.8, unlessBuilt=2) for m, sd in ((GLE + 60, 'right'), (BEL + 100, 'right'), (FIN - 50, 'right'))] + [put('al_brunnen', m, sd, 6.6, clearM=2, unlessBuilt=2) for m, sd in ((180, 'left'), (GLE - 20, 'right'))]
    P += [put('al_bus', GLE - 120, 'right', 8.5, facing='along', rot=90, clearM=7, unlessBuilt=3), put('al_motorrad', BEL - 70, up(BEL - 70), 7.5, facing='along', rot=0, clearM=3, unlessBuilt=2), put('al_motorrad', FIN - 190, 'right', 7.5, facing='along', rot=0, clearM=3, unlessBuilt=2)] + parked(R, [(m, R.choice(('left', 'right'))) for m in (200, 340, 900, 2350, GLE - 170, GLE + 90, GLE + 102, 9800, 12200, BEL - 110, BEL + 130, FIN - 230, FIN - 216)])
    S['life'] = {'kit': 'wildlife', 'name': 'Furka', 'ravens': 5, 'eagles': 2, 'moments': [{'kind': 'marmot', 'atM': 10300, 'count': 2, 'where': 'uphill', 'lateralM': [10, 20], 'spacingM': 7}], 'cows': cows((1050, 200, 8), (1850, 220, 9), (2350, 200, 7), (6950, 260, 12), (8200, 260, 8)), 'marmots': [{'atM': 11900, 'radiusM': 160, 'count': 3}]}
    S['finishView'] = {**FINISH_VIEW, 'brakeMps2': 4, 'bearingDeg': 262, 'side': 'left', 'pushM': 8, 'liftM': 13, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 13450, 'camera': 'chase'}
    from furka import dress      # [furka treatment, 26 Dec 2026] the glacier over its cliff, the walled bends, Gletsch, the train, the pass: tools/furka/
    return dress(S, sys.modules[__name__])


# ====================================================================================== Grossglockner
KEHREN = (9410, 9800, 10160, 10690, 13320, 13560, 14900, 15080, 16410, 16850, 17290, 19020, 19170, 19540)
def glockner():
    END = (len(line('glockner')) - 1) * 10; FIN = END - 60; R = random.Random(123); MAU, HEX, HAU, TOR, EDE = 7070, 17110, 18210, 19980, 20060
    S = base('glockner', 'Grossglockner', 'Salzburg, Austria',
             'The high road. Seven easy kilometres up the valley from Fusch, then the toll gate at Ferleiten and no more mercy: fourteen numbered bends at ten per cent, out of the forest, past the Witches’ Kitchen and into June’s last snow, cut through by the ploughs and higher than your head. At the Fuscher Törl the peaks come out, thirty of them, and there’s a last cobbled corkscrew to the tower on the Edelweiss-Spitze, 2,571 metres up. Too much in one go? Start at Ferleiten.', 12303, ['models/alpen/glockner.json'])
    S['places'].update(none=[[47.16904, 12.81465, 14], [47.16824, 12.81391, 14], [47.12394, 12.83054, 16], [47.14406, 12.81573, 12], [47.11809, 12.82928, 14]])
    S['sound'] = {'note': 'cowbells in the valley, a marmot’s whistle, meltwater under the snow; motorbikes a long way down; a crowd at the top', 'base': {'woods': .4, 'open': .35}, 'rules': {'cowbells': True}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 44, 'az': 122}, 'windowM': 5000, 'tune': {'exposure': 1.08, 'top': '#1f6cc4', 'horizon': '#cfe2f0', 'sun': '#fff6e4', 'hemiSky': '#e4f0fa', 'hemiGround': '#94a088', 'hemiI': 1.3, 'sunI': 1.12}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.15, 'contrast': .09, 'warm': .04, 'lift': .015, 'sun': 1.1, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#71964a', 'meadow': '#86a654', 'rock': '#85888a', 'cliff': '#7c7f80', 'cutRock': '#8e9090', 'scree': '#989a98', 'sand': '#a8a69a', 'water': '#3a8290', 'shallowWater': '#78b0b0', 'snow': '#f7fafd', 'ice': '#c4e0ec', 'shrub': '#6a7f42', 'hay': '#a4ae5c', 'farmland': '#80a04c', 'village': '#92967f', 'villageAmount': .45, 'farTint': '#9ab2cc', 'farTintAmount': .33, 'alpineScree': 1.1, 'turfNeutral': .6}
    S['snowLineM'], S['treelineM'] = 2180, 1780
    V = S['vegetation']; V['zones']['bands'] = [{'maxM': 1150, 'mix': {'aspruce': .4, 'ash': .25, 'fieldmaple': .2, 'beech': .15}}, {'mix': {'aspruce': .55, 'alarch': .35, 'arolle': .1}}]; V['zones']['town'] = {'ash': .4, 'walnut': .25, 'fieldmaple': .35}; V['zones'].update(bareAboveM=2150, bare='astone')
    V.update(cover=['shortgrass', 'haygrass', 'marguerite', 'gentian', 'shortgrass', 'campanula'], coverScale=[.55, 1.05], vergeDensity=.85, forestDensity=.85); V['windows'].update(at=[2000, 4200, MAU, 9600, 11400, 13400]); S['viewLanes'] = [{'fromM': 13000, 'toM': END, 'widthM': 20}]
    S['suite'] = {**S['suite'], 'vergeCards': {'density': .3, 'outM': 11, 'tint': ['#86a24e', '#94ae58', '#78964a', '#a2ac60'], 'flowers': .08}}
    S['glaciers'] = [{'name': 'Grosses Wiesbachhorn', 'lat': 47.1560, 'lon': 12.7430, 'radiusM': 1700, 'aspect': .6, 'angle': 80, 'dropM': 420}, {'name': 'Bockkarkees', 'lat': 47.1160, 'lon': 12.7420, 'radiusM': 1800, 'aspect': .6, 'angle': 30, 'dropM': 420}]
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .6, 'scree': .6, 'cuts': .7}, 'snow': {'gullies': 1.0, 'ledges': .75, 'blanket': .7}, 'meadow': {'mottle': .9}, 'forest': {'crowns': .9, 'boost': 1.6}, 'haze': {'strength': .1, 'rangeM': 24000, 'falloffM': 1500, 'blue': .7}, 'ridgeInk': {'strength': .32, 'thresh': .2, 'startM': 500}, 'clouds': {'count': 8, 'minM': 9000, 'maxM': 18000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 12000, 'fogFarM': 140000, 'airDensity': .00003, 'airFalloff': .0015, 'haze': .08}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Early summer, high snow', 'clouds': 'Cloud on the Tauern', 'rain': 'Sleet at the Törl'}}
    S['farLand'] = {'file': 'routes/scenes/glockner-far.json', 'nearM': 8600, 'holeM': 5800, 'visibilityM': 120000}; S['water'] = {'lakeReachM': 5000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.16, 'warm': .02, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, MAU, surface='fresh', tone=1.12, pavedM=6.8, centre=1), w(MAU, EDE, pavedM=6.8, centre=.9, patches=.2), {'fromM': EDE, 'toM': END, 'surface': 'cobble', 'tone': 1.45, 'warm': .12, 'pavedM': 5.6, 'edges': False}]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': 1, 'parapetM': .55, 'color': '#8f9090'}
    S['verge']['markers']['climbs'] = [{'name': 'Edelweiss-Spitze', 'fromM': MAU, 'toM': FIN}]; S['verge'].update(poles=[{'fromM': 14500, 'toM': END - 250, 'spacingM': 40}])
    S['mountainRoad'].update(waterfalls=falls('glockner', ((4500, 13500),), R, n=14, reach=(220, 1400), gap=420, wide=(6, 14)), guardwalls=[{'fromM': 900, 'toM': MAU - 100, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, *({'fromM': a, 'toM': b, 'dropM': 3, 'openAtBuildingsM': 14} for a, b in ((MAU + 200, 16460), (16820, 17380), (18080, 19220), (19500, 20000)))], culverts={'fromM': 900, 'toM': 19800, 'minDepthM': 2, 'maxCount': 44}, chevrons={'fromM': 700, 'chevronDeg': 55},
        snowbanks=[{'lat': la, 'lon': lo, 'radiusM': r, 'count': n} for (la, lo, _), r, n in ((line('glockner')[1500], 480, 16), (line('glockner')[1680], 480, 24), (line('glockner')[1850], 450, 28), (line('glockner')[1980], 420, 30))])
    S['bridges'] = []; S['bridgeColors'] = {'structure': '#96968f', 'rail': '#a2a29a'}
    S['buildingKit'] = kit([{'preset': 'pinzgau'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': 900, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 460]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 16, 'color': '#aeaa9c', 'pattern': 'slab'}, {'fromM': MAU - 60, 'toM': MAU + 60, 'reachM': 18, 'color': '#a8a69c', 'pattern': 'plain'}, {'fromM': TOR - 60, 'toM': TOR + 30, 'reachM': 18, 'color': '#a8a69c', 'pattern': 'plain'}, {'fromM': FIN - 60, 'toM': END, 'reachM': 20, 'color': '#a3a199', 'pattern': 'slab'}]
    info, town, alt = sign('at')
    S['raceDay'] = race(FIN, END, [(0, 190, .7, 2, .8, 'Fusch'), (MAU - 120, MAU + 90, .6, 2, .85, 'Ferleiten'), (10600, 10780, .4, 2, .87, 'Kehre 4'), (13260, 13620, .4, 2, .88, 'Kehren 5 und 6'), (HEX - 60, HEX + 90, .4, 2, .9, 'Hexenküche'), (TOR - 160, TOR + 40, .9, 2, .94, 'Fuscher Törl'), (FIN - 420, FIN - 110, .9, 2, .95, 'Edelweiss-Spitze'), (FIN - 110, END, 1.4, 3, .97, 'Ziel')], ['HOPP HOPP', 'AUF GEHT’S!', 'GEMMA!', 'SERVUS', 'GLOCKNER', 'DURCHHALTEN', 'SUPER!', 'KETTE RECHTS', 'WEITER!', 'PACK MA’S', '2571!', 'EDELWEISS'], 123, [AT, AT, DE_FLAG, AT, AT], DE, kom=[(TOR - 30, 'Fuscher Törl'), (FIN - 8, 'Edelweiss-Spitze')])
    S['boards'] = [info(50, 'Der hohe Weg', f'Edelweiss-Spitze {END / 1000:.1f} km'), town(300, 'Fusch'), info(2640, 'Embachkapelle'), town(MAU - 230, 'Ferleiten'), info(MAU + 120, 'Hochalpenstrasse', '14 Kehren · 10 %')] + [info(m - 24, f'Kehre {i + 1}', f'{round(line("glockner")[m // 10][2])} m', side=('right', 'left')[i % 2]) for i, m in enumerate(KEHREN)] + [info(HEX - 70, 'Hexenküche', 'The Witches’ Kitchen'), alt(TOR - 90, 'Fuscher Törl', 2428), alt(FIN - 130, 'Edelweiss-Spitze', 2571)]
    P = S['place']; up, dn = sides('glockner')
    P += [pinned('al_edelweiss', 47.12394, 12.83054, 200, clearM=12), put('al_maut', MAU + 6, 'right', 7, clearM=4, unlessBuilt=0), pinned('al_gasthof', 47.16904, 12.81465, 290, clearM=14), pinned('al_gasthof', 47.14406, 12.81573, 265, clearM=14), pinned('al_gasthof', 47.11809, 12.82928, 250, clearM=14), put('al_fraese', HAU - 40, 'left', 10, facing='along', rot=0, clearM=5, unlessBuilt=3), put('al_fraese', TOR - 120, 'right', 9.5, facing='along', rot=0, clearM=5, unlessBuilt=3), put('al_kapelle', 2720, 'right', 16, clearM=7, unlessBuilt=6), put('al_alphorn', TOR + 20, 'left', 11, clearM=4, unlessBuilt=3)]
    P += [put(a, m, sd, l, clearM=8, unlessBuilt=7) for a, m, sd, l in (('al_chalet', 700, 'right', 20), ('al_chaletb', 1250, 'left', 22), ('al_stadel', 900, 'left', 18), ('al_stadel', 2100, 'right', 18), ('al_chalet', 3100, 'left', 22), ('al_stadel', 3900, 'right', 18), ('al_chaletb', 4700, 'left', 22), ('al_stadel', 5600, 'right', 18), ('al_stadel', 6400, 'left', 18), ('al_stadel', 11300, up(11300), 18))] + [put('al_kehre', m, dn(m), 6.2, clearM=2) for m in KEHREN]
    P += walls(up, dn, ((16000, 16350, 'u'), (16480, 16800, 'ud'), (17400, 18060, 'ud'), (18350, 18960, 'u'), (19240, 19480, 'ud'), (19620, 19840, 'u'), (20150, 20420, 'u'), (20560, 20820, 'u')))
    P += fences(R, [(1000, 1700, 'right'), (1900, 2500, 'left'), (3200, 3800, 'right'), (4100, 4600, 'left'), (5700, 6300, 'left')]) + [put('al_holz', m, sd, 9, facing='along', rot=90, clearM=4, unlessBuilt=3) for m, sd in ((3400, 'left'), (5000, 'right'), (8300, up(8300)), (12500, up(12500)))]
    P += [put('al_geroell', m, up(m), 18 + k % 3 * 4, clearM=8, unlessBuilt=5) for k, m in enumerate((14200, HEX - 30, HEX + 60, HEX + 130, 18150))] + [put('al_marmot', m, up(m), 8.5, clearM=2, unlessBuilt=2) for m in (12800, 14400, 15900, 19000)] + [put('al_steinmann', m, sd, 12, clearM=3, unlessBuilt=3) for m, sd in ((HEX + 20, 'left'), (TOR - 40, 'left'), (FIN - 40, 'right'))]
    P += [put('al_stand', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((110, 'left'), (MAU - 60, 'right'), (TOR - 70, 'left'), (FIN - 80, 'left'))] + [put('al_flaggat', m, sd, 7.6, unlessBuilt=2) for m, sd in ((22, 'right'), (MAU - 30, 'left'), (MAU + 40, 'left'), (TOR - 20, 'right'), (FIN - 24, 'right'), (FIN - 100, 'left'))] + [put('al_benk', m, sd, 8.8, unlessBuilt=2) for m, sd in ((MAU - 90, 'right'), (10220, 'right'), (TOR + 30, 'right'), (FIN - 50, 'right'))] + [put('al_brunnen', m, sd, 6.6, clearM=2, unlessBuilt=2) for m, sd in ((240, 'left'), (MAU - 140, 'right'))]
    P += [put('al_motorrad', m, sd, 7.5, facing='along', rot=0, clearM=3, unlessBuilt=2) for m, sd in ((MAU + 70, 'right'), (TOR - 150, 'left'), (FIN - 130, 'right'))] + parked(R, [(m, R.choice(('left', 'right'))) for m in (150, 162, 420, 1800, 3600, MAU - 180, MAU - 168, MAU - 150, 10280, 11830, 13700, HEX - 90, HAU + 60, TOR - 190, TOR - 60)])
    S['life'] = {'kit': 'wildlife', 'name': 'Hohe Tauern', 'ravens': 6, 'eagles': 3, 'moments': [{'kind': 'marmot', 'atM': 14000, 'count': 2, 'where': 'uphill', 'lateralM': [10, 20], 'spacingM': 7}, {'kind': 'cow', 'atM': 8600, 'count': 3, 'where': 'valley', 'lateralM': [14, 28], 'spacingM': 12}], 'cows': cows((1350, 220, 9), (2200, 220, 9), (3500, 240, 10), (4350, 200, 8), (6000, 220, 9), (10400, 260, 10)), 'marmots': [{'atM': 13900, 'radiusM': 160, 'count': 3}]}
    S['finishView'] = {**FINISH_VIEW, 'brakeMps2': 4, 'bearingDeg': 205, 'side': 'left', 'pushM': 10, 'liftM': 18, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 17700, 'camera': 'chase'}
    from glockner import dress      # [glockner treatment, 24 Dec 2026] the snow walls, Ferleiten's toll gate, the fourteen bends: tools/glockner/
    return dress(S, sys.modules[__name__])


# ====================================================================================== Lavaux
def lavaux():
    END = (len(line('lavaux')) - 1) * 10; FIN = END - 60; R = random.Random(124); MON, VEV, RIV, SAP, CUL, LUT = 2900, 9900, 13500, 14140, 19950, 24300
    S = base('lavaux', 'Lavaux', 'Vaud, Switzerland',
             'Down from the mountains to the lake. Past the castle of Chillon standing in the water, along the flowered quays of Montreux and Vevey, and under the Lavaux vineyards, eight hundred years of stone terraces that catch the sun three times: from the sky, off the lake and out of their own walls. Flat, fast and golden, with the Alps across the water and a sprint on the lakefront at Ouchy.', 12404, ['models/alpen/lavaux.json'])
    S['places'].update(buildingsM=170, trimM=5.6, powerM=0, none=[[46.41424, 6.92762, 55], [46.4150, 6.9271, 75], [46.43839, 6.90734, 48], [46.42606, 6.92346, 5], [46.42597, 6.92356, 5]]); S['osm'].update(corridorM=900); S['oceanSide'] = 'left'
    S['terrainBuild'].update(minLakeHa=40, lakeLevels=[{'lat': 46.455, 'lon': 6.80, 'level': 371, 'belowM': 6, 'aboveM': 1.2}], spotHeights=road_spots('lavaux', ((21900, 22240), (23340, 23640), (24200, 25000), (26600, END - 10))), spotReachM=22)
    S['sound'] = {'note': 'small waves on the stones, a steamer’s whistle, halyards, swifts over the quays; a crowd at Ouchy', 'base': {'woods': .05, 'open': .4}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 15, 'az': 268}, 'windowM': 6000, 'tune': {'exposure': 1.1, 'top': '#4a7fc4', 'horizon': '#ffd3a0', 'sun': '#ffcf92', 'hemiSky': '#eceef4', 'hemiGround': '#b0a080', 'hemiI': 1.35, 'sunI': 1.4}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.13, 'contrast': .07, 'warm': .16, 'lift': .02, 'sun': 1.1, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#8a9c50', 'meadow': '#9aa658', 'rock': '#a09684', 'cliff': '#988e7c', 'cutRock': '#a89c86', 'scree': '#aaa08e', 'sand': '#beb29a', 'water': '#2f74a0', 'shallowWater': '#74b0c0', 'snow': '#fdf0e6', 'shrub': '#76844a', 'hay': '#b4ac5e', 'farmland': '#8fa04a', 'village': '#aaa08a', 'villageAmount': .5, 'farTint': '#a8aecb', 'farTintAmount': .36, 'alpineScree': .6, 'turfNeutral': .4}
    S['snowLineM'], S['treelineM'] = 2300, 1800
    V = S['vegetation']; V['zones']['bands'] = [{'mix': {'walnut': .25, 'ash': .25, 'fieldmaple': .2, 'oak': .15, 'beech': .15}}]; V['zones']['town'] = {'walnut': .25, 'ash': .35, 'fieldmaple': .4}
    V.update(canopyM=14, cover=['shortgrass', 'haygrass', 'marguerite', 'shortgrass', 'campanula', 'shortgrass'], coverScale=[.55, 1], vergeDensity=.8, forestDensity=.45); V['windows'].update(at=[600, 5200, 8000, 12000, RIV, 15600, 17000, 18400, 21500]); S['viewLanes'] = [{'fromM': 0, 'toM': 2000, 'widthM': 12}, {'fromM': 11200, 'toM': 24000, 'widthM': 16}]
    S['suite'] = {**S['suite'], 'vergeCards': {'density': .24, 'outM': 10, 'tint': ['#94a052', '#a2aa5c', '#86964a', '#b0ac62'], 'flowers': .06}}
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .5, 'scree': .5, 'cuts': .4}, 'snow': {'gullies': .9, 'ledges': .5, 'blanket': .4}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .26, 'rangeM': 17000, 'falloffM': 1300, 'blue': .4}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 16, 'minM': 6000, 'maxM': 17000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 6000, 'fogFarM': 80000, 'airDensity': .00008, 'airFalloff': .001, 'haze': .3}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A golden evening', 'clouds': 'Cloud on the Dents du Midi', 'rain': 'Summer rain on the lake'}}
    S['farLand'] = {'file': 'routes/scenes/lavaux-far.json', 'nearM': 8600, 'holeM': 5800, 'visibilityM': 110000}; S['water'] = {'lakeReachM': 9000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.18, 'warm': .06, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 8800, surface='fresh', tone=1.14, pavedM=7, centre=1), w(8800, 10900, pavedM=6.6, centre=.6, patches=.15), w(10900, 24400, pavedM=7, centre=1, patches=.12), w(24400, END, surface='fresh', tone=1.14, pavedM=6.8, centre=.8)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True)
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'dropM': 2.5, 'openAtBuildingsM': 12} for a, b in ((200, 1700), (11200, 23900))], culverts={'fromM': 11000, 'toM': 23800, 'minDepthM': 3, 'maxCount': 8}, chevrons={'fromM': 900, 'chevronDeg': 60})
    S['bridges'] = []; S['bridgeColors'] = {'structure': '#b5ab94', 'rail': '#c6bda8'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 11200, 'preset': 'riviera'}, {'fromM': 11200, 'toM': 24000, 'preset': 'lavaux'}, {'fromM': 24000, 'preset': 'riviera'}], reachM=4000, dusk=.4); S['placeGlow'] = .85
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.8, 'frontM': 24, 'reachM': 700, 'streetsM': 34, 'maxGrade': .3, 'zones': [[1500, 11100], [CUL - 400, CUL + 500], [LUT, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 80, 'reachM': 14, 'color': '#bcae92', 'pattern': 'slab'}, {'fromM': FIN - 320, 'toM': END, 'reachM': 22, 'color': '#bfb298', 'pattern': 'slab'}]
    info, town, alt = sign('ch')
    S['raceDay'] = race(FIN, END, [(0, 150, .6, 2, .8, 'Chillon'), (MON - 160, MON + 160, .6, 2, .86, 'Montreux'), (VEV - 120, VEV + 160, .6, 2, .86, 'Vevey'), (SAP - 60, SAP + 90, .4, 2, .84, 'Saint-Saphorin'), (CUL - 80, CUL + 80, .5, 2, .86, 'Cully'), (FIN - 760, FIN - 340, .6, 2, .9, 'Ouchy'), (FIN - 340, FIN - 110, 1.1, 3, .95, 'Ouchy'), (FIN - 110, END, 1.4, 3, .97, 'Arrivée')], ['ALLEZ ALLEZ!', 'HOP SUISSE!', 'ALLEZ LES GARS', 'COURAGE', 'SANTÉ!', 'LAVAUX ♥', 'CHASSELAS', 'PLUS VITE!', 'AU LAC!', 'SPRINT!', 'OUCHY'], 124, [CH, VD, CH, VD, CH], FR)
    S['boards'] = [info(50, 'Grand Prix du Lac', f'Ouchy {END / 1000:.1f} km'), town(1500, 'Montreux'), town(5300, 'Clarens'), town(7900, 'La Tour-de-Peilz'), town(9300, 'Vevey'), info(11300, 'Route de Lavaux', 'Lausanne 17 km'), town(SAP - 130, 'Saint-Saphorin'), info(16700, 'Lavaux', 'Vignoble en terrasses'), town(CUL - 420, 'Cully'), town(22100, 'Villette'), town(LUT, 'Lutry'), town(25900, 'Pully'), info(FIN - 420, 'Ouchy', '0.4 km')]
    P = S['place']; up, dn = sides('lavaux')
    P += [pinned('al_chillon', 46.41424, 6.92757, 60, yAbs=371.2, clearM=40)]
    lake = NO.water('lavaux', ((0, END - 100),), (120, 700), 45, 900, step=160, lo=-50, hi=371.6, q0=40); near_ = NO.water('lavaux', ((1500, 11000), (24500, END - 100)), (60, 260), 18, 420, step=80, lo=-50, hi=371.6, q0=20)
    P += [pinned('al_dampfer', a, b, (c + 180 + R.uniform(-14, 14)) % 360, yAbs=371.1) for a, b, c, m, q in lake[1::5]] + [pinned('al_segel', a, b, R.randrange(360), yAbs=371.1) for a, b, *_ in lake[0::2]] + [pinned('al_pedalo', a, b, (c + 180) % 360, yAbs=371.2) for a, b, c, *_ in near_[1::4]]
    P += [put('al_rebe', round(m), 'right', l, clearM=13, unlessBuilt=9) for a, b in ((11400, SAP - 250), (SAP + 260, CUL - 480), (CUL + 620, 23800)) for m in [a + 25 * k for k in range(int((b - a) / 25))] for l in (9.5, 20.5)]
    P += [put('al_rebef', round(m), 'right', l, clearM=20, unlessBuilt=16) for a, b in ((11400, SAP - 250), (SAP + 260, CUL - 480), (CUL + 620, 23800)) for m in [a + 51 * k for k in range(int((b - a) / 51))] for l in (33, 44, 56, 68, 81)]
    P += [put('al_rebhaus', m, 'right', 20, clearM=8, unlessBuilt=7) for m in (12500, 16000, 17700, 19100, 21400, 23000)] + [put('al_kirche', SAP + 20, 'right', 30, clearM=14, unlessBuilt=8), put('al_kirche', CUL + 60, 'right', 34, clearM=14, unlessBuilt=8)]
    P += [put('al_palace', m, 'right', l, clearM=34, unlessBuilt=0) for m, l in ((3670, 34), (FIN - 190, 40))] + [put('al_zug', m, 'right', 46, facing='along', rot=90, clearM=8, unlessBuilt=6, boxM=[58, 8]) for m in (13000, 18000, 21900)]
    q = lambda a, b: [put('al_quai', round(m, 1), 'left', 6.9, facing='along', rot=90, roadYM=-.1, lean=True, unlessBuilt=3) for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))]]
    P += q(FIN - 900, END - 6) + q(MON + 250, MON + 700) + q(300, 900) + [put('al_palme', m, 'left', 9.2, clearM=2, unlessBuilt=3) for m in [*every(MON + 260, MON + 700, 22), *every(FIN - 880, END - 10, 24)]] + [put('al_lampe', m, sd, 5.7, unlessBuilt=1) for m, sd in [(1560 + 40 * k, ('left', 'right')[k % 2]) for k in range(90)] + [(8900 + 38 * k, ('left', 'right')[k % 2]) for k in range(48)] + [(CUL - 380 + 40 * k, ('left', 'right')[k % 2]) for k in range(20)] + [(25500 + 40 * k, ('left', 'right')[k % 2]) for k in range(int((END - 25520) / 40))]]
    P += [put('al_stand', m, sd, 11.5, clearM=6, unlessBuilt=3) for m, sd in ((90, 'right'), (MON + 60, 'left'), (VEV + 60, 'left'), (CUL + 20, 'left'), (FIN - 120, 'right'))] + [put('al_flaggch', m, sd, 7.8, unlessBuilt=2) for m, sd in ((22, 'left'), (MON, 'left'), (VEV, 'left'), (CUL - 30, 'left'), (FIN - 26, 'right'), (FIN - 160, 'right'))] + [put('al_benk', m, 'left', 9.4, unlessBuilt=2) for m in (700, 5600, 12200, 15400, 18600, FIN - 60)] + [put('al_brunnen', m, sd, 7, clearM=2, unlessBuilt=2) for m, sd in ((SAP - 10, 'right'), (CUL - 60, 'right'))] + [put('al_alphorn', FIN - 220, 'left', 10, clearM=4, unlessBuilt=3)]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (140, 1700, 2300, 3600, 4400, 5100, 6100, 6900, 7700, 8500, 9200, 10500, 11900, SAP - 200, SAP + 160, 17300, CUL - 300, CUL + 260, 22400, 24600, 25400, 26200, 26900)], kinds=('al_bil', 'al_bilb'))
    S['life'] = {'kit': 'wildlife', 'name': 'Léman', 'ravens': 2, 'eagles': 0, 'gulls': 8, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 165, 'side': 'left', 'pushM': 8, 'liftM': 9, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': 17000, 'camera': 'chase'}
    from lavaux import LEN, life as LV; LV.street(S); api = {'END': int(LEN), 'FIN': FIN, 'ROOT': os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}      # [lavaux treatment, 24 Dec 2026] tools/lavaux/
    for part in ('light', 'towns', 'vines', 'sights', 'life'): importlib.import_module(f'lavaux.{part}').apply(S, api)
    return S


SCENES = {'tremola': tremola, 'furka': furka, 'glockner': glockner, 'lavaux': lavaux}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
