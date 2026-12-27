#!/usr/bin/env python3
"""[iconic, 17 Dec 2026] Writes the World Classics row's four scenes: Stelvio, Haleakalā, Wuling Pass, Snaefell Mountain.

Owner, 17 Dec: "Routes may be shorter. Pick the four highest quality routes and build these on a test branch." Answers: Stelvio whole, the others their
best part (the park gate to Haleakalā's summit; Guanyuan to Wuling; Ramsey over Snaefell to Douglas); fewer routes, fully polished, before all four roughed in;
Stelvio a clear early-summer morning with snow banks, Haleakalā sunrise above the clouds, Wuling late sun over a sea of cloud, the Isle of Man a bright, breezy
day; Snaefell dressed as a cycling race day (bales, painted kerbs, fans at the corners), without the motorcycle race's name or marks; each route in its own
place in the menu, one tour across the four; segments, achievements, a race on each, kit.

It stands on tools/alps_scenes.py's, italy_scenes.py's and newzealand_scenes.py's helpers.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/icone/icone.py          the kits
  python3 tools/iconic_scenes.py                these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow a,b --cellM 300
                                                (stelvio 2350,2900; haleakala 5000,6000; wuling 5000,6000; snaefell 5000,6000)
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (17 Dec 2026).
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alps_scenes as AL
import italy_scenes as I
import newzealand_scenes as N
from alps_scenes import ALP, IT, cows, fences, parked, sides, sign, stones, walls
from italy_scenes import FINISH_VIEW, kit, put
from france_scenes import pinned, road_spots
from japan_scenes import line as file_line
from newzealand_scenes import falls

ITA, TIR, SOLE = ['v', '#008c45', '#f4f5f0', '#cd212a'], ['h', '#f2efe6', '#c8322a', '#f2efe6'], ['h', '#f0a0b8', '#f2efe6', '#f0a0b8']
every = range


# The Stelvio's distances below were read off its first road file; its bends were rounded at the source afterwards (17 Dec: the app spent 17 s easing
# them at every load), which made the road 180 m shorter. STELVIO_AT[k]: the point of today's file where the first one's point 10k was.
STELVIO_AT = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250, 260, 270, 280, 290, 300, 310, 320, 330, 340, 350, 360, 370, 380, 390, 400, 410, 420, 430, 440, 450, 460, 470, 480, 490, 500, 510, 520, 530, 540, 550, 560, 570, 580, 590, 600, 610, 620, 630, 640, 650, 660, 670, 680, 690, 700, 710, 720, 730, 740, 750, 760, 770, 780, 790, 800, 810, 820, 830, 840, 849, 859, 869, 879, 889, 899, 909, 919, 929, 939, 949, 959, 969, 979, 989, 999, 1009, 1019, 1029, 1039, 1049, 1058, 1068, 1078, 1088, 1098, 1108, 1118, 1128, 1138, 1148, 1158, 1168, 1178, 1188, 1198, 1208, 1217, 1227, 1237, 1247, 1257, 1267, 1277, 1287, 1297, 1307, 1316, 1325, 1335, 1345, 1355, 1365, 1375, 1385, 1395, 1405, 1414, 1424, 1434, 1444, 1454, 1464, 1474, 1484, 1494, 1504, 1514, 1524, 1534, 1544, 1553, 1563, 1573, 1583, 1593, 1602, 1612, 1622, 1632, 1642, 1652, 1662, 1672, 1682, 1692, 1702, 1712, 1721, 1731, 1741, 1751, 1761, 1771, 1781, 1790, 1800, 1809, 1819, 1829, 1839, 1849, 1859, 1869, 1879, 1889, 1898, 1908, 1918, 1928, 1938, 1948, 1958, 1968, 1978, 1987, 1997, 2007, 2017, 2027, 2037, 2047, 2057, 2067, 2076, 2086, 2096, 2106, 2116, 2126, 2136, 2146, 2156, 2166, 2176, 2186, 2195, 2205, 2215, 2225, 2235, 2245, 2255, 2265, 2275, 2285, 2295, 2304, 2314, 2323, 2333, 2343, 2353, 2363, 2372, 2382, 2392, 2401, 2411, 2422, 2432, 2442]
def line(rid):
    P = file_line(rid)
    if rid != 'stelvio': return P
    A, out = STELVIO_AT, []
    for i in range(2462): j = min(len(A) - 2, i // 10); q = min(len(P) - 1.0, A[j] + (A[j + 1] - A[j]) * (i - 10 * j) / 10); n = min(len(P) - 2, int(q)); f = q - n; out.append(tuple(u + (v - u) * f for u, v in zip(P[n], P[n + 1])))
    return out
def facing(rid, lat, lon):
    """The bearing a placed model's front needs to look at the nearest point of the road."""
    P = line(rid); k = math.cos(math.radians(lat)); p = min(P, key=lambda q: ((q[1] - lon) * k) ** 2 + (q[0] - lat) ** 2)
    return math.degrees(math.atan2((p[1] - lon) * k, p[0] - lat)) % 360
def flat(rid, m, lat, r=6, reach=140, step=20, sides_=('left', 'right'), off=(0, 4, 8)):
    """(atM, side, lateralM) of the flattest ground within `reach` m along the road for a footprint of radius r, `lat` m out or a little farther."""
    from citylib import dem
    D = _DEM.setdefault(rid, dem.Sampler(14, nodata_fallback=True, kept=True)); P = line(rid); best = None
    for q in every(max(60, m - reach), min(len(P) * 10 - 60, m + reach) + 1, step):
        i = q // 10; (a, b, e), (c, d, _) = P[i - 1], P[i + 1]; k = math.cos(math.radians(a)); dx, dy = (d - b) * k, c - a; L = math.hypot(dx, dy) or 1
        for sd in sides_:
            s = 1 if sd == 'right' else -1
            for o in off:
                x, y = P[i][1] * k * 111320 + dy / L * (lat + o) * s, P[i][0] * 111320 - dx / L * (lat + o) * s; h = [D((y + v) / 111320, (x + u) / 111320 / k) for u, v in ((0, 0), (r, r), (r, -r), (-r, r), (-r, -r))]
                cost = max(h) - min(h) + .35 * abs(h[0] - P[i][2]) + o * .05 + abs(q - m) * .002
                if best is None or cost < best[0]: best = (cost, q, sd, lat + o)
    return best[1:]
_DEM = {}
def stand(rid, asset, m, lat, r=6, clear=8, **o):
    """A house beside the road on the flattest ground near m."""
    k = {a: o.pop(a) for a in ('reach', 'sides_', 'off') if a in o}; q, sd, l = flat(rid, m, lat, r, **k); return put(asset, q, sd, l, clearM=clear, unlessBuilt=7, **o)
def beside(rid, m, sd, off):
    """How far the ground `off` m to that side stands over the road at m."""
    from citylib import dem
    D = _DEM.setdefault(rid, dem.Sampler(14, nodata_fallback=True, kept=True)); P = line(rid); i = min(len(P) - 2, max(1, int(m / 10))); (a, b, _), (c, d, _) = P[i - 1], P[i + 1]; k = math.cos(math.radians(a)); dx, dy = (d - b) * k, c - a; L = math.hypot(dx, dy) or 1; s = 1 if sd == 'right' else -1
    return D(P[i][0] - dx / L * off * s / 111320, P[i][1] + dy / L * off * s / 111320 / k) - P[i][2]
def hill(rid):
    """(the hill's side, the valley's side) of the road at m, off the ground itself."""
    dn = lambda m: min(('left', 'right'), key=lambda sd: beside(rid, m, sd, 9) + beside(rid, m, sd, 18)); return (lambda m: 'left' if dn(m) == 'right' else 'right'), dn
def snow(rid, spans, lat=4.5):
    """Cut snow banks along the spans [(from, to)], on the hill's side: three heights, run out at both ends."""
    out = []
    for a, b in spans:
        n = int((b - a) / 6); W = {sd: sum(beside(rid, q, sd, 14) for q in every(a, b, 20)) for sd in ('left', 'right')}; side = max(W, key=W.get)   # (one side a span: the hill's)
        for k in range(n):
            m = a + 6 * k
            for sd in (side,):
                if beside(rid, m, sd, 9) < -1.5: continue
                end = min(k, n - 1 - k); kind = 'ic_nevec' if end < 2 else ('ic_neve', 'ic_neveb', 'ic_neve', 'ic_neveb', 'ic_nevec')[int(2.5 + 2.4 * math.sin(m / 37))]
                out.append(put(kind, round(m, 1), sd, round(lat + .22 * math.sin(m / 23), 2), roadYM=-.9 if end == 0 else -.1, lean=True))
    return out
def house(rid, asset, lat, lon, clear, turn=0, **o): return pinned(asset, lat, lon, round(facing(rid, lat, lon) + turn, 1), clearM=clear, **o)


# ====================================================================================== Stelvio
BENDS = (8424, 8510, 10509, 10615, 11886, 12105, 12728, 12818, 12915, 12997, 13151, 13273, 13361, 13425, 13665, 14164, 14414, 15455, 15561, 16035, 16342, 16752, 17036, 17307, 17462, 17844, 17950, 18115, 18287, 18832, 18973, 19104, 19232, 19779, 19955, 20722, 20841, 21197, 21532, 22019, 22388, 22880, 23098, 23346, 23504, 23784, 23873, 24166)   # 48 … 1: every place the road turns back on itself, read off its own line (44 and 22 stand where OSM has them)
def stelvio():
    rid = 'stelvio'; L = line(rid); END = (len(L) - 1) * 10; FIN = END - 60; R = random.Random(161); BRU, GOM, TRA, WEI, FRA = 4540, 6620, 10410, 14650, 18110
    S = AL.base(rid, 'Stelvio', 'South Tyrol, Italy',
                'The one everybody knows. Out of Prato beside the stream, up through the larches to Gomagoi and its grey fort, and into Trafoi with the Ortler’s ice hanging over the roofs. Then the bends begin, forty-eight of them, each with its number on a stone. At Franzenshöhe the trees give up and you see all of it at once: the whole wall, folded up on itself to the skyline, with June’s last snow cut through at the top. A clear early-summer morning, 2,757 metres.', 16101, ['models/icone/stelvio.json'])
    pins = [('ic_franzen', 46.53203, 10.48023, 12, 24), ('ic_passhotel', 46.52836, 10.45332, 10, 20), ('ic_passhotelb', 46.52857, 10.45250, 9, 17), ('ic_passhotelc', 46.52912, 10.45282, 8, 15), ('ic_passhotelb', 46.52812, 10.45180, 9, 18), ('ic_passhotelc', 46.52899, 10.45130, 8, 16), ('ic_turm', 46.61789, 10.58903, 14, 20), ('ic_turm', 46.54944, 10.50840, 12, 16)]
    S['places'].update(powerM=0, none=[[la, lo, r] for _, la, lo, _, r in pins] + [[46.5784, 10.54219, 24], [46.552416, 10.509446, 5], [46.53713, 10.50042, 16]])
    S['sound'] = {'note': 'the Trafoi stream, cowbells, a marmot’s whistle; wind on the bends; a brass band and a crowd at the pass', 'base': {'woods': .4, 'open': .35}, 'rules': {'cowbells': True}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 45, 'az': 118}, 'windowM': 5000, 'tune': {'exposure': 1.1, 'top': '#1c66c0', 'horizon': '#cfe3f2', 'sun': '#fff4de', 'hemiSky': '#e6f0fa', 'hemiGround': '#9aa088', 'hemiI': 1.3, 'sunI': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.15, 'contrast': .1, 'warm': .06, 'lift': .015, 'sun': 1.12, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#7c984a', 'meadow': '#94a856', 'rock': '#8e8a84', 'cliff': '#85817b', 'cutRock': '#98938a', 'scree': '#a09b92', 'sand': '#aca698', 'water': '#3f8796', 'shallowWater': '#7cb2b4', 'snow': '#f7fafd', 'ice': '#bfdfee', 'shrub': '#6f8044', 'hay': '#aeb262', 'farmland': '#8aa450', 'village': '#989684', 'villageAmount': .45, 'farTint': '#9ab2cc', 'farTintAmount': .33, 'alpineScree': 1.15, 'turfNeutral': .6}
    S['snowLineM'], S['treelineM'] = 2400, 2150
    V = S['vegetation']; V['zones']['bands'] = [{'maxM': 1250, 'mix': {'aspruce': .34, 'ash': .34, 'fieldmaple': .22, 'alarch': .1}}, {'maxM': 1750, 'mix': {'aspruce': .55, 'alarch': .35, 'scots': .1}}, {'mix': {'alarch': .5, 'arolle': .28, 'aspruce': .22}}]; V['zones']['town'] = {'ash': .35, 'walnut': .3, 'fieldmaple': .35}; V['zones'].update(bareAboveM=2380, bare='astone')
    V.update(maxSlope=1.05, cover=['shortgrass', 'haygrass', 'marguerite', 'gentian', 'shortgrass', 'campanula', 'grass'], coverScale=[.5, 1.0], vergeDensity=.85, forestDensity=.85)
    V['windows'].update(at=[2300, 5300, 7700, 9900, 11500, 12400, 13850, WEI, 15800, 16500, 17600]); S['viewLanes'] = [{'fromM': WEI - 150, 'toM': WEI + 250, 'widthM': 60}, {'fromM': 17100, 'toM': END, 'widthM': 24}]
    S['suite'] = {**S['suite'], 'vergeCards': {'density': .3, 'outM': 11, 'tint': ['#8aa250', '#98ae5a', '#7c964a', '#a8ae62'], 'flowers': .08}}
    S['glaciers'] = [{'name': 'Ortler', 'lat': 46.5135, 'lon': 10.5400, 'radiusM': 1500, 'aspect': .62, 'angle': 60, 'dropM': 420}, {'name': 'Trafoier Ferner', 'lat': 46.5035, 'lon': 10.5060, 'radiusM': 1700, 'aspect': .6, 'angle': 85, 'dropM': 420}, {'name': 'Madatschferner', 'lat': 46.5070, 'lon': 10.4830, 'radiusM': 1600, 'aspect': .55, 'angle': 95, 'dropM': 380}]
    S['vista'] = {'rock': {'ribs': 1.1, 'ledges': .65, 'scree': .7, 'cuts': .7}, 'snow': {'gullies': 1.0, 'ledges': .7, 'blanket': .62}, 'meadow': {'mottle': .9}, 'forest': {'crowns': .9, 'boost': 1.6}, 'haze': {'strength': .12, 'rangeM': 24000, 'falloffM': 1500, 'blue': .65}, 'ridgeInk': {'strength': .32, 'thresh': .2, 'startM': 500}, 'clouds': {'count': 8, 'minM': 9000, 'maxM': 18000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 11000, 'fogFarM': 130000, 'airDensity': .00003, 'airFalloff': .0015, 'haze': .1}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Early summer, snow at the top', 'clouds': 'Cloud on the Ortler', 'rain': 'Sleet on the bends'}}
    S['farLand'] = {'file': 'routes/scenes/stelvio-far.json', 'nearM': 8600, 'holeM': 5800, 'visibilityM': 120000}; S['water'] = {'lakeReachM': 5000}
    # (owner's road rule, 17 Dec: the middle line alone in the country, the region's edge lines in the villages)
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.75, 'warm': .55, 'edges': False, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 1300, surface='fresh', tone=1.6, pavedM=7, centre=1, edges=True), w(1300, GOM - 400, pavedM=6.6, centre=1, patches=.15), w(GOM - 400, GOM + 250, pavedM=6.4, centre=1, edges=True), w(GOM + 250, 9600, pavedM=6.4, centre=.95, patches=.2), w(9600, 11000, surface='fresh', tone=1.6, pavedM=6.2, centre=.9, edges=True), w(11000, FRA, pavedM=5.8, centre=.8, patches=.35), w(FRA, FIN - 200, pavedM=5.6, centre=.6, patches=.5, tone=1.8), w(FIN - 200, END, pavedM=6.2, centre=.8, patches=.2)]}
    S['placeGlow'] = .45; S['groundMesh'].update(easeM=[7.5, 24], fineCells=48); S['roadAlign']['turns'].update(minRadiusM=8, maxSteps=3000, maxShiftM=6, marginM=40); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': .9, 'parapetM': .5, 'color': '#918c82'}
    S['verge']['markers']['climbs'] = [{'name': 'Stelvio', 'fromM': GOM, 'toM': FIN}]; S['verge'].update(poles=[{'fromM': 19500, 'toM': END - 250, 'spacingM': 40}], debris=[{'fromM': 18300, 'toM': 23600, 'density': .25}])
    bank = lambda m, r, n: {'lat': L[m // 10][0], 'lon': L[m // 10][1], 'radiusM': r, 'count': n}
    S['mountainRoad'].update(waterfalls=falls(rid, ((7200, 23000),), R, n=15, reach=(200, 1500), gap=420, wide=(6, 14)), guardwalls=[{'fromM': 1500, 'toM': GOM - 250, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, {'fromM': GOM + 300, 'toM': 9600, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, {'fromM': 11000, 'toM': FIN - 160, 'dropM': 2.6, 'openAtBuildingsM': 12, 'stones': ['#a39d92', '#8f8a80', '#b4aea2', '#989287']}], culverts={'fromM': 900, 'toM': 23800, 'minDepthM': 2, 'maxCount': 50}, chevrons={'fromM': 700, 'chevronDeg': 60, 'toM': 11000},
                             snowbanks=[bank(20000, 420, 14), bank(21200, 420, 22), bank(22400, 420, 28), bank(23500, 400, 32), bank(24300, 380, 30)])
    S['bridges'] = [{'fromM': 4515, 'toM': 4560}]; S['bridgeColors'] = {'structure': '#96928a', 'rail': '#a6a298'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 23500, 'preset': 'vinschgau'}, {'fromM': 23500, 'preset': 'passo'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 1000], [GOM - 200, GOM + 120], [10050, 10850]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 320, 'reachM': 16, 'color': '#aca698', 'pattern': 'slab'}, {'fromM': GOM - 60, 'toM': GOM + 80, 'reachM': 14, 'color': '#a8a294', 'pattern': 'plain'}, {'fromM': WEI - 50, 'toM': WEI + 50, 'reachM': 14, 'color': '#a8a294', 'pattern': 'plain'}, {'fromM': FRA - 60, 'toM': FRA + 60, 'reachM': 16, 'color': '#a8a294', 'pattern': 'plain'}, {'fromM': FIN - 220, 'toM': END, 'reachM': 26, 'color': '#a5a095', 'pattern': 'plain'}]
    info, town, alt = sign('it'); b = lambda n: BENDS[48 - n]
    S['raceDay'] = AL.race(FIN, END, [(0, 190, .8, 2, .82, 'Prato allo Stelvio'), (GOM - 80, GOM + 80, .5, 2, .84, 'Gomagoi'), (TRA - 120, TRA + 120, .7, 2, .87, 'Trafoi'), (WEI - 50, WEI + 60, .5, 2, .88, 'Weisser Knott'), (b(23) - 60, b(22) + 60, .7, 2, .92, 'Franzenshöhe'), (b(14) - 60, b(13) + 60, .6, 2, .93, 'Tornante 14'), (b(8) - 60, b(7) + 60, .6, 2, .94, 'Tornante 8'), (FIN - 520, FIN - 120, 1.0, 2, .96, 'Gli ultimi tornanti'), (FIN - 120, END, 1.5, 3, .98, 'Arrivo')],
                           ['STELVIO', '48!', 'SU SU SU', 'DAI DAI DAI', 'HOPP HOPP', 'FORZA!', 'VAI!', 'GRINTA', 'ORTLER', 'NON MOLLARE', 'ALÈ ALÈ', 'CIMA!', 'GEMMA!'], 161, [ITA, TIR, ITA, SOLE, ALP], IT, kom=[(TRA - 40, 'Trafoi'), (FIN - 8, 'Passo dello Stelvio')])
    S['boards'] = [info(50, 'Cima Classica', f'Passo dello Stelvio {END / 1000:.1f} km'), town(230, 'Prato allo Stelvio'), info(1900, 'Passo dello Stelvio', '48 tornanti'), town(BRU - 90, 'Ponte Stelvio'), town(GOM - 260, 'Gomagoi'), town(9680, 'Trafoi'), info(WEI - 90, 'Weisser Knott', '1.863 m'), info(FRA - 130, 'Franzenshöhe', '2.188 m'), alt(FIN - 170, 'Passo dello Stelvio', 2757)]
    S['boards'] += [info(m - 22, f'Tornante {48 - k}', f'{round(L[m // 10][2]):,} m'.replace(',', '.'), side=('right', 'left')[k % 2]) for k, m in enumerate(BENDS)]
    P = S['place']; up, dn = hill(rid)
    P += [house(rid, a, la, lo, c, unlessBuilt=0) for a, la, lo, c, _ in pins] + [put('ic_forte', 6362, 'right', 18, clearM=13, unlessBuilt=0), house(rid, 'al_gasthof', 46.53713, 10.50060, 12), put('ic_tibet', *flat(rid, 24330, 22, 9, 60, sides_=(up(24330),)), clearM=11, unlessBuilt=0), put('ic_stele', FIN - 20, 'left', 12, clearM=4, unlessBuilt=0), put('ic_stele', 14690, dn(14690), 8, clearM=3, unlessBuilt=2)]
    P += [put('ic_tornante', m, dn(m), 5.6, clearM=2, unlessBuilt=0) for m in BENDS]
    P += [stand(rid, a, m, l, r) for a, m, l, r in (('al_chalet', 1150, 20, 5), ('al_stadel', 1900, 18, 3), ('al_stadel', 2700, 18, 3), ('al_chaletb', 3000, 22, 6), ('al_stadel', 3600, 18, 3), ('al_chalet', 5400, 21, 5), ('al_stadel', 5900, 18, 3), ('al_stadel', 7350, 18, 3), ('al_chalet', 9250, 20, 5), ('al_stadel', 9450, 18, 3), ('al_chaletb', 10950, 20, 6), ('al_stadel', 11300, 18, 3), ('al_stadel', 12400, 18, 3), ('al_stadel', 17500, 18, 3))]
    P += snow(rid, ((20100, 20560), (20900, 21160), (21680, 21940), (22100, 22350), (22520, 22740), (22860, 22980), (23090, 23330), (23430, 23510), (23740, 23860), (23960, 24160), (24250, 24400)))
    P += fences(R, [(1350, 1850, 'left'), (2000, 2600, 'right'), (3100, 3550, 'left'), (4900, 5300, up(5000)), (5500, 5850, up(5600)), (9300, 9600, up(9400)), (11100, 11280, up(11150))]) + [put('al_holz', m, up(m), 9, facing='along', rot=90, clearM=4, unlessBuilt=3) for m in (3850, 7700, 8900, 11500, 13850, 15100)]
    P += [put('al_geroell', m, up(m), 17 + k % 3 * 4, clearM=8, unlessBuilt=5) for k, m in enumerate((18600, 19500, 20300, 21050, 21850, 22600, 23200))] + [put('al_marmot', m, up(m), 8.5, clearM=2, unlessBuilt=2) for m in (16500, 18700, 19550, 20450, 21700)] + [put('al_steinmann', m, sd, 12, clearM=3, unlessBuilt=3) for m, sd in ((19600, dn(19600)), (22250, dn(22250)), (FIN - 260, dn(FIN - 260)))] + [put('al_madonna', m, sd, 6.4, clearM=2, unlessBuilt=2) for m, sd in ((610, 'right'), (4180, up(4180)), (11420, up(11420)), (WEI + 30, up(WEI + 30)))]
    P += [put('al_stand', m, sd, 12, clearM=6, unlessBuilt=3) for m, sd in ((90, 'left'), (GOM + 30, 'right'), (TRA + 40, 'left'), (FRA + 40, dn(FRA + 40)), (FIN - 210, 'left'))] + [put('ic_maglie', m, sd, 11, clearM=5, unlessBuilt=0) for m, sd in ((FIN - 130, 'left'), (FIN - 100, 'right'), (FIN - 76, 'left'), (FRA - 20, dn(FRA - 20)), (140, 'right'))] + [put('al_alphorn', FIN - 34, 'right', 11, clearM=4, unlessBuilt=0)]
    P += [put('al_flaggat', m, sd, 7.6, unlessBuilt=2) for m, sd in ((22, 'right'), (GOM + 60, 'left'), (TRA - 60, 'right'), (FRA + 10, 'left'), (FIN - 24, 'right'), (FIN - 150, 'left'))] + [put('al_benk', m, sd, 8.8, unlessBuilt=2) for m, sd in ((TRA - 90, 'right'), (WEI - 30, dn(WEI - 30)), (b(18) + 20, dn(b(18) + 20)), (b(12) + 20, dn(b(12) + 20)))] + [put('al_brunnen', m, sd, 6.6, clearM=2, unlessBuilt=2) for m, sd in ((260, 'left'), (GOM - 20, 'right'), (TRA + 10, 'right'))]
    P += [put('al_bus', TRA + 150, 'right', 8.5, facing='along', rot=90, clearM=7, unlessBuilt=3), put('al_bus', FIN - 180, 'right', 9, facing='along', rot=90, clearM=7, unlessBuilt=0), put('al_fraese', FRA + 100, up(FRA + 100), 9.5, facing='along', rot=0, clearM=5, unlessBuilt=3)] + [put('al_motorrad', m, sd, 7.4, facing='along', rot=0, clearM=3, unlessBuilt=2) for m, sd in ((WEI - 60, dn(WEI - 60)), (FRA - 80, dn(FRA - 80)), (b(10) + 30, dn(b(10) + 30)), (FIN - 240, 'left'), (FIN - 60, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (120, 180, 420, 780, 1060, 2350, BRU + 60, GOM - 150, GOM + 110, 8000, 9800, TRA - 200, TRA - 188, TRA + 220, 11950, WEI + 70, 16120, FRA - 150, FRA - 138, FRA + 70, FIN - 300, FIN - 288, FIN - 276)])
    S['life'] = {'kit': 'wildlife', 'name': 'Stelvio', 'ravens': 6, 'eagles': 3, 'moments': [{'kind': 'marmot', 'atM': 19400, 'count': 2, 'where': 'uphill', 'lateralM': [10, 20], 'spacingM': 7}, {'kind': 'cow', 'atM': 11250, 'count': 3, 'where': 'valley', 'lateralM': [14, 28], 'spacingM': 12}], 'cows': cows((1600, 220, 9), (2500, 220, 8), (5650, 200, 7), (9350, 200, 8), (11200, 220, 9), (17700, 240, 8)), 'marmots': [{'atM': 18900, 'radiusM': 160, 'count': 3}, {'atM': 21300, 'radiusM': 160, 'count': 3}]}
    # (the finish looks back down the wall it has climbed)
    S['finishView'] = {**FINISH_VIEW, 'brakeMps2': 4, 'bearingDeg': 72, 'side': 'left', 'pushM': 10, 'liftM': 18, 'pitchDeg': -10, 'arcM': 8, 'arcUpM': 5}
    S['qcAccept'] = [{'check': 'road-buried', 'fromM': 17000, 'toM': 17080, 'why': 'eight centimetres at one point of bend 27, under the drawn road’s own lift (looked at: nothing shows)'}]
    S['preview'] = {'positionM': 19050, 'camera': 'chase'}; return S


# ====================================================================================== shared by the three islands
def bushes(pack, bands, town, conifer, cover, grasses, roles, swap, under, alpine, rid_seed=0, **o):
    """Planting from one of the small packs (packs/iconic.js) with the Alps' trees: bands by height, cover along the verge, grasses as cumulative shares."""
    Z = AL.base('x', '', '', '', 1, [])['vegetation']['zones']
    V = {'layout': 'forest-edge', 'canopyM': 14, 'edge': {'mownM': 4, 'shrubM': 7}, 'treeScale': [.8, 1.15], 'cover': list(cover), 'coverScale': [.6, 1.15], 'vergeDensity': .85, 'forestDensity': .8, 'rich': True, 'coverBoost': 1.8, 'sliceScatter': True, 'tierKeep': [1, .66, .5], 'offRoad': True,
         'windows': {'everyM': 560, 'lengthM': 230, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .1, 'atLengthM': 240, 'at': []}, **o}
    V['zones'] = {**Z, 'pack': pack, 'dryBelowM': 0, 'bands': bands, 'town': town, 'conifer': conifer, 'alpine': alpine, 'roles': {**Z.get('roles', {}), **roles}, 'swap': {**Z.get('swap', {}), **swap}, 'grasses': {k: grasses for k in ('east', 'alpine', 'subalpine', 'valley')}, 'under': under}
    return V
def island(rid, title, region, desc, seed, pack, style):
    S = AL.base(rid, title, region, desc, seed, [f'models/icone/{rid}.json']); S['packs'] = [pack, 'alps']; S.pop('roadStub', None); S['places'].update(powerM=0); S['snowLineM'] = 9000; return S
def things(spots, **o): return [put(a, m, sd, l, clearM=c, unlessBuilt=min(c, 4), **o) for a, m, sd, l, c in spots]
EN = {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}


# ====================================================================================== Haleakalā
SUN, USA, SEA, MAILE = ['h', '#f2c24a', '#e8862c', '#c8445a'], ['us'], ['h', '#2f6f9a', '#f3efe4', '#f2c24a'], ['h', '#4a7a5a', '#f3efe4', '#4a7a5a']
def haleakala():
    rid = 'haleakala'; L = line(rid); END = (len(L) - 1) * 10; FIN = END - 60; R = random.Random(171); HQ, HAL, LEL, KAL, VIS = 1470, 7030, 11440, 13120, 16600
    S = island(rid, 'Haleakalā', 'Maui, Hawaii, United States',
               'House of the Sun. Out of the park gate in the last of the dark green, through māmane and silver-leaved shrubs, with the whole Pacific hidden under a floor of cloud. The road swings back and forth across the open mountain and the plants thin out, then stop. Leleiwi, Kalahaku: each bend redder and barer than the one before. Then cinder, silverswords, the white domes on the next hill, and the sun coming up over the rim at ten thousand feet.', 17102, 'pacific', 'co')
    pins = [('ha_hq', 20.75947, -156.24672, 12), ('ha_visitor', 20.71511, -156.24990, 15), ('ha_kalahaku', 20.73480, -156.23960, 9), ('ha_obs', 20.70810, -156.25640, 46), ('ha_ulaula', 20.70989, -156.25345, 11)]
    S['places'].update(footprints=['osm'], none=[[la, lo, r + 14] for _, la, lo, r in pins] + [[20.7079, -156.2566, 260], [20.71, -156.2532, 170]]); S['terrainBuild'].update(padM=9000, lakes=False, osmWater=False, inland=True)
    S['sound'] = {'note': 'wind over cinder, a nēnē’s low call, skylarks in the scrub; then nothing at all but the tyres; people cheering the sun at the top', 'base': {'woods': .1, 'open': .5}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 11, 'az': 82}, 'windowM': 6000, 'tune': {'exposure': 1.24, 'top': '#3a74c0', 'horizon': '#ffcfa4', 'sun': '#ffcf9a', 'hemiSky': '#e6e8ee', 'hemiGround': '#b8927a', 'hemiI': 1.5, 'sunI': 1.6}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .09, 'warm': .08, 'lift': .02, 'sun': 1.1, 'sky': 1.04}}
    S['cloudSea'] = {'topM': 1760, 'reliefM': 430, 'cover': 1, 'windMps': 7, 'windDeg': 250, 'lit': '#ffe9cf', 'shade': '#6a78aa', 'rim': '#ff9c50', 'power': .62, 'visibilityM': 150000, 'reachM': 110000}
    S['palette'] = {**S['palette'], 'grass': '#8c7650', 'meadow': '#947c58', 'rock': '#7a6050', 'cliff': '#6c5446', 'cutRock': '#76594b', 'scree': '#94684f', 'sand': '#a3745a', 'water': '#3f6f86', 'shallowWater': '#7fa4a8', 'forest': '#69733f', 'canopy': '#5f6a3a', 'shrub': '#84754e', 'hay': '#a8985c', 'farmland': '#8a8a50', 'village': '#8a7060', 'villageAmount': .3, 'farTint': '#9a98b8', 'farTintAmount': .3, 'alpineScree': 1.5, 'snow': '#f6f3ee', 'turfNeutral': .95}
    S['treelineM'] = 2090
    S['vegetation'] = bushes('pacific', [{'mix': {'scots': .6, 'blackpine': .4}}], {'scots': 1}, {'scots': 1}, ['pukiawe', 'pili', 'hairgrass', 'mamane', 'pukiawe', 'ohelo', 'pili', 'kupaoa'], [['pili', .6], ['hairgrass', 1]],
                             {'snag': ['mamane', 'pukiawe'], 'regrowth': ['mamane', 'pukiawe'], 'fireweed': 'kupaoa', 'log': ['aa0', 'aa0'], 'stump': 'aa0', 'moss': 'ohelo', 'branch': 'pili', 'stone': 'cinder0', 'creekShrub': 'mamane', 'dryShrub': 'pukiawe', 'moistShrub': ['mamane', 'ohelo'], 'krummholz': ['pukiawe', 'mamane'], 'chute': ['pukiawe', 'kupaoa'], 'talus': ['cinder0', 'aa1'], 'openPlant': ['mamane', 'pukiawe'], 'dryPlant': 'pukiawe'},
                             {'alpineflowers': 'cinderbits', 'sage': 'pukiawe', 'shrub0': 'mamane', 'shrub1': 'pukiawe', 'rock0': 'cinder0', 'rock1': 'aa1', 'fern': 'ohelo', 'grass': 'hairgrass', 'beargrass': 'pili', 'paintbrush': 'kupaoa', 'glacierlily': 'cinderbits', 'huckleberry': 'ohelo', 'lupine': 'kupaoa'}, ['pukiawe', 'pili', 'ohelo', 'hairgrass'], {'scots': 1}, forestDensity=.02, vergeDensity=.95, coverBoost=2.1, maxSlope=1.0)
    S['vegetation']['coverBands'] = [{'maxM': 2330, 'cover': ['pukiawe', 'pili', 'hairgrass', 'mamane', 'pukiawe', 'ohelo', 'pili', 'kupaoa'], 'keep': .85}, {'maxM': 2560, 'cover': ['pukiawe', 'hairgrass', 'pili', 'kupaoa', 'ohelo', 'cinder0', 'cinderbits'], 'keep': .6}, {'maxM': 2760, 'cover': ['hairgrass', 'cinderbits', 'cinder0', 'kupaoa', 'aa0'], 'keep': .34}, {'cover': ['cinderbits', 'cinder0', 'cinderbits', 'aa0', 'ahinahina'], 'keep': .2}]; S['vegetation']['zones'].update(bareAboveM=2560, bare='cinder0'); S['vegetation']['windows'].update(at=[600, 3300, 4700, 7600, 9900, LEL, 12400, KAL, 14200, 15600, VIS]); S['viewLanes'] = [{'fromM': 400, 'toM': END, 'widthM': 34}]
    S['suite'] = {**S['suite'], 'clouds': .2, 'vergeCards': {'density': .2, 'outM': 11, 'tint': ['#9a9458', '#a89c62', '#86864c', '#b0a068'], 'flowers': 0}}
    S['vista'] = {'rock': {'ribs': .8, 'ledges': .8, 'scree': .5, 'cuts': .5}, 'meadow': {'mottle': 1.2}, 'forest': {'crowns': .3, 'boost': 1}, 'haze': {'strength': .1, 'rangeM': 40000, 'falloffM': 1800, 'blue': .5}, 'ridgeInk': {'strength': .26, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 0, 'minM': 12000, 'maxM': 24000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 16000, 'fogFarM': 190000, 'airDensity': .000012, 'airFalloff': .0012, 'haze': .06}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunrise above the clouds', 'clouds': 'High cloud, red sun', 'rain': 'Cloud over the rim'}}
    S['farLand'] = {'file': 'routes/scenes/haleakala-far.json', 'nearM': 9000, 'holeM': 6200, 'visibilityM': 140000}; S['water'] = {'lakeReachM': 500}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.6, 'warm': .9, 'pavedM': 6.6, 'centre': 1, 'edges': False, **o}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [w(0, 1700, surface='fresh', tone=1.5), w(1700, HAL, patches=.15), w(HAL, LEL, patches=.2), w(LEL, VIS - 200, patches=.1), w(VIS - 200, END, surface='fresh', tone=1.5)]}
    S['placeGlow'] = .6; S['groundMesh'].update(easeM=[6.5, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': 1.2, 'parapetM': .5, 'color': '#63554d'}
    S['verge']['markers']['climbs'] = [{'name': 'Haleakalā', 'fromM': 0, 'toM': FIN}]; S['verge'].update(debris=[{'fromM': 9000, 'toM': END - 900, 'density': .25}])
    S['mountainRoad'].update(guardwalls=[{'fromM': 1800, 'toM': FIN - 260, 'dropM': 3.2, 'openAtBuildingsM': 14, 'stones': ['#5f534c', '#4c433f', '#74655b', '#6a5046']}], culverts={'fromM': 1600, 'toM': FIN - 500, 'minDepthM': 2.2, 'maxCount': 22}, chevrons={'fromM': 1700, 'chevronDeg': 80, 'style': 'tape'})
    S['bridges'] = []; S['buildingKit'] = kit([{'preset': 'hehuan'}], reachM=3000)
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 15, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': HQ - 70, 'toM': HQ + 50, 'reachM': 14, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': HAL - 50, 'toM': HAL + 60, 'reachM': 13, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': LEL - 40, 'toM': LEL + 60, 'reachM': 11, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': KAL - 50, 'toM': KAL + 50, 'reachM': 13, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': VIS - 100, 'toM': VIS + 60, 'reachM': 14, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': FIN - 110, 'toM': END, 'reachM': 14, 'color': '#94806c', 'pattern': 'plain'}]
    info, town, alt = sign('us')
    S['raceDay'] = AL.race(FIN, END, [(0, 110, .5, 2, .84, 'Park gate'), (HQ - 50, HQ + 50, .4, 2, .84, 'Park Headquarters'), (HAL - 50, HAL + 50, .4, 2, .86, 'Halemauʻu'), (LEL - 40, LEL + 50, .4, 2, .9, 'Leleiwi'), (KAL - 50, KAL + 50, .5, 2, .92, 'Kalahaku'), (VIS - 110, VIS + 60, .8, 2, .95, 'Crater rim'), (FIN - 300, FIN - 100, .9, 2, .97, 'The last ramp'), (FIN - 100, END, 1.3, 3, .99, 'Summit')],
                           ['10,023 FT', 'HALEAKALĀ', 'HOUSE OF THE SUN', 'GO GO GO', 'HANA HOU!', 'IMUA!', 'KEEP CLIMBING', 'SUNRISE CLUB', 'CHEEE HOO', 'BREATHE', 'ABOVE THE CLOUDS'], 171, [SUN, USA, SEA, MAILE, SUN], EN, kom=[(LEL, 'Leleiwi'), (FIN - 8, 'Haleakalā summit')])
    S['raceDay']['fanShirts'] = ['#c8445a', '#f3efe4', '#2f6f9a', '#e8862c', '#4a7a5a']
    S['boards'] = [info(40, 'Haleakalā Summit', f'{END / 1000:.1f} km · 11 mi'), alt(HQ - 120, 'Park Headquarters', 2134), info(2600, 'Nēnē crossing', 'Slow down, please'), alt(HAL - 130, 'Halemauʻu Trailhead', 2436), info(9000, '9,000 ft soon', 'The air is thinner here'), alt(LEL - 130, 'Leleiwi Overlook', 2694), alt(KAL - 130, 'Kalahaku Overlook', 2842), info(14600, 'Silverswords', 'Found nowhere else on Earth'), alt(VIS - 160, 'Haleakalā Visitor Center', 2969), alt(FIN - 150, 'Puʻu ʻUlaʻula Summit', 3055)]
    P = S['place']; up, dn = hill(rid)
    P += [house(rid, a, la, lo, c, unlessBuilt=0) for a, la, lo, c in pins] + [put('ha_gate', 34, 'right', 9.6, clearM=6, unlessBuilt=0), put('ha_sign', 12, 'left', 12, clearM=5, unlessBuilt=0), put('ha_sign', VIS - 180, 'left', 11, clearM=5, unlessBuilt=2)]
    P += [put('ha_watch', m, sd, l, facing='away', clearM=5, unlessBuilt=3) for m, sd, l in ((LEL + 20, dn(LEL + 20), 12), (KAL, 'right', 14), (VIS - 60, 'right', 15), (VIS - 20, 'right', 15), (FIN - 70, 'left', 12))]
    P += [put('ha_aid', m, sd, 11.5, clearM=4, unlessBuilt=2) for m, sd in ((90, 'right'), (HQ - 40, 'right'), (HAL + 30, 'left'), (VIS + 30, 'left'), (FIN - 60, 'right'))] + [put('ha_feather', m, sd, 7.4, unlessBuilt=2) for m, sd in ((20, 'right'), (60, 'left'), (HQ - 60, 'right'), (HAL - 30, 'left'), (LEL - 20, 'left'), (KAL - 40, 'right'), (VIS - 90, 'left'), (VIS - 70, 'right'), (FIN - 120, 'left'), (FIN - 110, 'right'), (FIN - 40, 'left'), (FIN - 30, 'right'))]
    # silverswords: rare below, in their hundreds on the cinder at the top
    for a, b, n in ((10600, 12600, 10), (12700, 14400, 34), (14400, 16400, 34), (16700, FIN - 40, 30)):
        for _ in every(n): m, sd = R.uniform(a, b), R.choice(('left', 'right')); P.append(put(R.choice(('ha_silver', 'ha_silver', 'ha_silverb')), round(m), sd, round(R.uniform(7.5, 20), 1), rot=R.randrange(360), clearM=2, unlessBuilt=3))
    P += [put(R.choice(('ha_aacrag', 'ha_aacragb', 'ha_aacragb')), round(m), up(m), round(R.uniform(14, 34), 1), rot=R.randrange(360), clearM=6, unlessBuilt=6) for m in every(5200, 16300, 420)]
    P += [put('ha_nene', m, sd, 7.8, rot=R.randrange(360), clearM=2, unlessBuilt=2) for m, sd in ((380, 'left'), (1250, 'right'), (2640, 'left'), (2700, 'right'), (4100, up(4100)), (HAL + 80, 'right'), (8300, up(8300)))]
    P += [put('ha_bench', m, sd, 8.6, unlessBuilt=2) for m, sd in ((HAL - 10, 'right'), (LEL + 5, dn(LEL)), (KAL + 25, 'right'), (VIS - 40, 'right'))] + [put('ha_bus', m, sd, 9, facing='along', clearM=6, unlessBuilt=2) for m, sd in ((HQ + 30, 'left'), (VIS - 90, 'left'), (KAL - 20, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (70, 150, HQ - 12, HQ, HQ + 12, HAL - 40, HAL - 28, HAL - 16, HAL + 4, LEL - 26, LEL + 40, LEL + 52, 12600, KAL + 12, KAL + 40, 14900, VIS - 120, VIS - 108, VIS - 8, VIS + 44, 17000, FIN - 150)], 6.2, ('ha_car', 'ha_suv', 'ha_carb', 'ha_suvb'))
    S['life'] = {'kit': 'wildlife', 'name': 'Haleakalā', 'ravens': 0, 'eagles': 1, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'brakeMps2': 4, 'bearingDeg': 75, 'side': 'left', 'pushM': 10, 'liftM': 20, 'pitchDeg': -8, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 15900, 'camera': 'chase'}; return S


# ====================================================================================== Wuling Pass
DAWN, AZUL, MEI, BAM = ['h', '#2f7a74', '#f3efe4', '#2f7a74'], ['h', '#3f7fae', '#f3efe4', '#d8432f'], ['h', '#e88fb0', '#f3efe4', '#b5342a'], ['h', '#e88fb0', '#f3efe4', '#8fa04c']
def wuling():
    rid = 'wuling'; L = line(rid); END = (len(L) - 1) * 10; FIN = END - 60; R = random.Random(181); DAY, RED, NOR, XIA, KEN, SHI, HEH = 4070, 7080, 8720, 9220, 11470, 12400, 12820
    S = island(rid, 'Wuling Pass', 'Taroko, Taiwan',
               'The end of the climb they call the hardest in Asia: from the sea, through the marble gorge, to the highest road in Taiwan. This is the part above the clouds. Dark hemlocks at Guanyuan, the old tunnel and the road junction at Dayuling, then left and up, in ramps that go past one in six, out of the trees and on to bare green ridges of knee-high bamboo. Rhododendrons in flower, slate towers, the whole Central Range standing in a white sea, gold on one side. At 3,275 metres there is a stone, a queue of scooters and nothing left above you but the peaks.', 18103, 'formosa', 'co')
    pins = [('wu_station', 24.16232, 121.28694, 13), ('wu_lodge', 24.14081, 121.28592, 20), ('wu_cafe', 24.14262, 121.28418, 12), ('wu_mast', 24.14300, 121.28470, 6)]
    S['places'].update(footprints=['osm'], none=[[la, lo, r + 8] for _, la, lo, r in pins]); S['terrainBuild'].update(padM=9000, lakes=False, osmWater=False, inland=True)
    S['sound'] = {'note': 'wind in the cane, a yuhina chattering in the firs, scooters far below; drums and a crowd at the pass', 'base': {'woods': .35, 'open': .45}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 17, 'az': 262}, 'windowM': 6000, 'tune': {'exposure': 1.24, 'top': '#3c74c0', 'horizon': '#ffd6a6', 'sun': '#ffd69c', 'hemiSky': '#e6ebf2', 'hemiGround': '#b4ac88', 'hemiI': 1.75, 'sunI': 1.5}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .09, 'warm': .07, 'lift': .02, 'sun': 1.1, 'sky': 1.03}}
    S['cloudSea'] = {'topM': 2320, 'reliefM': 360, 'cover': 1, 'windMps': 6, 'windDeg': 60, 'lit': '#fff0da', 'shade': '#7488b2', 'rim': '#ffb06a', 'power': .66, 'visibilityM': 90000, 'reachM': 100000}
    S['palette'] = {**S['palette'], 'grass': '#94a050', 'meadow': '#a2aa5a', 'rock': '#7d7f80', 'cliff': '#6f7274', 'cutRock': '#7a7c7c', 'scree': '#8a8986', 'sand': '#9c9886', 'water': '#4f8a96', 'shallowWater': '#86aeb0', 'forest': '#55703f', 'canopy': '#4d683c', 'shrub': '#84944a', 'hay': '#b4b064', 'farmland': '#8fa052', 'village': '#93917f', 'villageAmount': .35, 'farTint': '#8fa4c4', 'farTintAmount': .32, 'alpineScree': .25, 'snow': '#f6f3ee', 'turfNeutral': .55}
    S['treelineM'] = 3300
    S['vegetation'] = bushes('formosa', [{'maxM': 2700, 'mix': {'aspruce': .45, 'scots': .3, 'afir': .25}}, {'mix': {'afir': .75, 'scots': .15, 'aspruce': .1}}], {'scots': .5, 'afir': .5}, {'afir': 1}, ['jianzhu', 'jianzhu', 'gaoshancao', 'dujuan', 'jianzhu1', 'jinmei', 'mangcao', 'jianzhu'], [['jianzhu', .62], ['gaoshancao', .86], ['jianzhu1', 1]],
                             {'snag': ['scots1', 'afir1'], 'regrowth': ['afir1', 'scots1'], 'fireweed': 'baihe', 'log': ['banyan0', 'banyan0'], 'stump': 'banyan0', 'moss': 'jianzhu', 'branch': 'jianzhu', 'stone': 'shale0', 'creekShrub': 'gaoliang', 'dryShrub': 'yuanbai', 'moistShrub': ['dujuan', 'jianzhu1'], 'krummholz': ['yuanbai', 'dujuan'], 'chute': ['jianzhu1', 'dujuan'], 'talus': ['banyan0', 'banyan1'], 'openPlant': ['jianzhu', 'dujuan'], 'dryPlant': 'jianzhu', 'giants': 'aspruce|afir'},
                             {'alpineflowers': 'longdan', 'sage': 'yuanbai', 'shrub0': 'dujuan', 'shrub1': 'jianzhu1', 'rock0': 'banyan0', 'rock1': 'banyan1', 'fern': 'jianzhu', 'grass': 'gaoshancao', 'beargrass': 'jianzhu', 'paintbrush': 'jinmei', 'glacierlily': 'baihe', 'huckleberry': 'yuanbai', 'lupine': 'longdan'}, ['jianzhu', 'jianzhu1', 'dujuan', 'jianzhu'], {'afir': 1}, forestDensity=.8, vergeDensity=1.1, coverBoost=2.3, maxSlope=1.1, coverScale=[.6, 1.2])
    S['vegetation']['zones']['broadleaf'] = {'beech': .4, 'ash': .15, 'afir': .2, 'aspruce': .25}; S['vegetation']['coverBands'] = [{'maxM': 2620, 'cover': ['jianzhu1', 'jianzhu', 'gaoshancao', 'mangcao', 'jianzhu1', 'baihe', 'gaoliang', 'jianzhu']}, {'maxM': 2960, 'cover': ['jianzhu', 'jianzhu1', 'gaoshancao', 'dujuan', 'jianzhu', 'jinmei', 'jianzhu', 'xiaobo']}, {'cover': ['jianzhu', 'jianzhu', 'gaoshancao', 'dujuan', 'jianzhu', 'jinmei', 'longdan', 'yuanbai', 'jianzhu', 'shale0']}]
    S['vegetation']['windows'].update(at=[300, 1300, 2500, 3230, 4900, 5900, RED, 8680, XIA, 10030, KEN, SHI, HEH, 13500]); S['viewLanes'] = [{'fromM': 3000, 'toM': 3400, 'widthM': 40}, {'fromM': RED - 100, 'toM': END, 'widthM': 26}]
    S['suite'] = {**S['suite'], 'clouds': .25, 'vergeCards': {'density': .34, 'outM': 11, 'tint': ['#98a650', '#a8b25c', '#869444', '#b4b264'], 'flowers': 0}}
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .7, 'scree': .55, 'cuts': .7}, 'meadow': {'mottle': 1.1}, 'forest': {'crowns': .95, 'boost': 1.7}, 'haze': {'strength': .12, 'rangeM': 26000, 'falloffM': 1500, 'blue': .6}, 'ridgeInk': {'strength': .32, 'thresh': .2, 'startM': 450}, 'clouds': {'count': 3, 'minM': 12000, 'maxM': 22000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 12000, 'fogFarM': 140000, 'airDensity': .00002, 'airFalloff': .0012, 'haze': .08}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late sun over a sea of cloud', 'clouds': 'Mist on the ridge', 'rain': 'Afternoon rain'}}
    S['farLand'] = {'file': 'routes/scenes/wuling-far.json', 'nearM': 9000, 'holeM': 6200, 'visibilityM': 80000}; S['water'] = {'lakeReachM': 500}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.6, 'warm': .5, 'pavedM': 6, 'centre': 1, 'edges': False, **o}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [w(0, 500, edges=True), w(500, DAY - 150, patches=.3), w(DAY - 150, DAY + 200, surface='fresh', tone=1.45, pavedM=6.4, edges=True), w(DAY + 200, XIA - 150, pavedM=5.6, patches=.35), w(XIA - 150, XIA + 150, surface='fresh', tone=1.45, pavedM=6.2, edges=True), w(XIA + 150, HEH - 150, pavedM=5.8, patches=.2), w(HEH - 150, HEH + 150, pavedM=6.2, edges=True), w(HEH + 150, END, surface='fresh', tone=1.45, pavedM=6)]}
    S['placeGlow'] = .8; S['groundMesh'].update(easeM=[6.5, 24], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': .9, 'parapetM': .5, 'color': '#85868a'}
    S['verge']['markers']['climbs'] = [{'name': 'Wuling', 'fromM': 0, 'toM': FIN}]; S['verge'].update(debris=[{'fromM': 1000, 'toM': XIA, 'density': .3}])
    S['mountainRoad'].update(guardwalls=[{'fromM': 500, 'toM': DAY - 250, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12}, {'fromM': DAY + 250, 'toM': FIN - 200, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12}], culverts={'fromM': 300, 'toM': FIN - 300, 'minDepthM': 2.2, 'maxCount': 20}, chevrons={'fromM': 400, 'chevronDeg': 75}, waterfalls=falls(rid, ((600, 8000),), R, n=6, reach=(120, 900), gap=400, wide=(4, 8)))
    S['poles'] = {'side': 'left', 'spacingM': 52, 'lateralM': 6.6, 'toM': DAY + 500}; S['bridges'] = []; S['buildingKit'] = kit([{'preset': 'hehuan'}], reachM=3000)
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#9c9888', 'pattern': 'plain'} for a, b, r in ((0, 140, 13), (3190, 3270, 10), (DAY - 60, DAY + 90, 14), (RED - 50, RED + 40, 12), (NOR - 60, NOR + 40, 10), (XIA - 110, XIA + 80, 14), (SHI - 40, SHI + 40, 10), (HEH - 60, HEH + 80, 13), (FIN - 120, END, 18))]
    info, town, alt = sign('tw')
    S['raceDay'] = AL.race(FIN, END, [(0, 130, .5, 2, .84, 'Guanyuan'), (DAY - 70, DAY + 80, .7, 2, .86, 'Dayuling'), (RED - 50, RED + 50, .4, 2, .88, 'Hongdoupo'), (XIA - 100, XIA + 80, .7, 2, .92, 'Xiaofengkou'), (KEN - 40, KEN + 40, .4, 2, .93, 'Kenan Pass'), (HEH - 60, HEH + 80, .6, 2, .95, 'Hehuan Lodge'), (FIN - 420, FIN - 110, 1.0, 2, .97, 'The last ramp'), (FIN - 110, END, 1.35, 3, .99, 'Wuling')],
                           ['加油', '加油！', '武嶺', '3275', '衝啊', 'GO GO GO', '撐住', '快到了', 'WULING', '加油加油', '最後一公里', 'JIA YOU!'], 181, [DAWN, AZUL, MEI, BAM, DAWN], {'finish': '終點 FINISH', 'flamme': '最後 1 公里', 'km': '剩 {n} 公里', 'start': '起點 START'}, kom=[(DAY - 20, '大禹嶺 Dayuling'), (FIN - 8, '武嶺 Wuling 3,275 m')])
    S['raceDay']['fanShirts'] = ['#2f7a74', '#f3efe4', '#d8432f', '#f0c23a', '#e88fb0']
    S['boards'] = [town(60, '關原|Guanyuan'), info(330, '武嶺|Wuling', f'{END / 1000:.1f} km'), alt(3190 - 90, '屏風山|Mt. Pingfeng', 3250), town(DAY - 150, '大禹嶺|Dayuling', '2,565 m'), info(DAY + 120, '合歡山|Hehuanshan', '台14甲'), alt(NOR - 100, '合歡北峰|Hehuan North Peak', 3422), alt(XIA - 130, '小風口|Xiaofengkou', 3002), alt(KEN - 110, '克難關|Kenan Pass', 3186), alt(SHI - 80, '石門山|Mt. Shimen', 3237), town(HEH - 110, '合歡山|Hehuan Lodge', '3,150 m'), alt(FIN - 150, '武嶺|Wuling', 3275, side='right')]
    P = S['place']; up, dn = hill(rid)
    P += [house(rid, a, la, lo, c, unlessBuilt=0) for a, la, lo, c in pins] + [put('wu_stone', FIN + 26, 'right', 10.5, clearM=4, unlessBuilt=0), put('wu_deck', FIN - 40, dn(FIN - 40), 17, facing='away', clearM=8, unlessBuilt=0), put('wu_portal', DAY + 10, 'right', 19, clearM=9, unlessBuilt=0), put('wu_shrine', DAY - 40, 'left', 11, clearM=4, unlessBuilt=0), put('wu_memo', DAY + 160, up(DAY + 160), 14, clearM=5, unlessBuilt=0), put('wu_shrine', 1700, up(1700), 9.5, clearM=4, unlessBuilt=2)]
    P += [put('wu_deck', m, dn(m), 11.5, facing='away', clearM=7, unlessBuilt=2) for m in (3230, 8690, SHI + 5)]
    P += [put('wu_tea', m, sd, 10, facing='road', clearM=5, unlessBuilt=2) for m, sd in ((90, 'left'), (DAY + 50, 'left'), (XIA - 40, 'left'), (HEH + 40, 'left'), (FIN - 90, up(FIN - 90)))] + [put('wu_truck', m, sd, 8, facing='along', rot=90, clearM=4, unlessBuilt=2) for m, sd in ((40, 'right'), (2300, up(2300)), (DAY + 70, 'left'), (RED + 20, up(RED)), (10400, up(10400)))]
    P += [put('wu_scooters', m, sd, 8.4, rot=R.randrange(-12, 13), clearM=3, unlessBuilt=2) for m, sd in ((120, 'right'), (DAY - 20, 'left'), (RED - 10, up(RED)), (NOR - 10, up(NOR)), (XIA - 62, 'right'), (XIA + 40, 'left'), (KEN + 20, up(KEN)), (SHI - 22, up(SHI)), (HEH - 30, 'left'), (FIN - 66, up(FIN - 66)), (FIN - 60, up(FIN - 60)), (FIN - 54, up(FIN - 54)), (FIN + 8, 'left'))]
    P += [put('wu_coach', m, sd, 9, facing='along', clearM=6, unlessBuilt=2) for m, sd in ((DAY - 60, 'left'), (XIA + 60, 'right'), (HEH + 70, 'left'))] + [put('wu_bannr', m, sd, 7, unlessBuilt=2) for m, sd in ((16, 'right'), (30, 'left'), (DAY - 50, 'right'), (DAY - 30, 'right'), (XIA - 90, 'left'), (XIA - 70, 'left'), (HEH - 50, 'left'), (FIN - 130, 'left'), (FIN - 120, 'right'), (FIN - 24, 'left'), (FIN - 16, 'right'))]
    P += [put('wu_block', round(m, 1), dn((a + b) / 2), 4.5, facing='along', rot=90, roadYM=-.1, lean=True, unlessBuilt=1) for a, b in ((4600, 4760), (5520, 5680), (6300, 6480), (7000, 7200), (8500, 8620), (9880, 10120), (10760, 10900), (11380, 11460), (12330, 12460), (13900, 14060)) for m in every(a, b, 6)]
    P += [put(R.choice(('wu_shimen', 'wu_shimenb', 'wu_shimenb')), round(m), up(m), round(R.uniform(16, 36), 1), rot=R.randrange(360), clearM=6, unlessBuilt=6) for m in (1100, 1900, 2900, 3500, 4600, 5300, 6100, 6700, 7900, 8300, 9700, 10300, 10900, 11300, 11560, 11620, 11700, 12000, 12250, 13100, 13600, 13900)]
    P += [put('wu_bencht', m, sd, 8.2, unlessBuilt=2) for m, sd in ((3250, dn(3230)), (NOR + 10, dn(NOR)), (SHI + 25, dn(SHI)), (FIN - 20, 'right'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (70, 150, 3200, DAY - 100, DAY + 88, DAY + 100, RED - 30, NOR - 40, NOR - 28, XIA - 100, XIA - 88, XIA + 20, XIA + 78, SHI - 34, HEH - 50, HEH + 10, HEH + 22, 13050, FIN - 160, FIN - 148)], 6.0, ('wu_kar', 'wu_karb', 'wu_taxi', 'wu_kar'))
    S['life'] = {'kit': 'wildlife', 'name': 'Hehuanshan', 'ravens': 3, 'eagles': 2, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'brakeMps2': 4, 'bearingDeg': 95, 'side': 'left', 'pushM': 10, 'liftM': 18, 'pitchDeg': -9, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 10050, 'camera': 'chase'}
    import wuling as W; return W.dress(S, put, random.Random(1812))      # [wuling treatment, 24 Dec 2026] the route's own parts (tools/wuling/)


# ====================================================================================== Snaefell Mountain
MAN, FELL, GORSE = ['im'], ['h', '#a8569a', '#f4f2ea', '#4a7a5a'], ['h', '#f2c81e', '#2f5f44', '#f2c81e']
def turn(rid, m, w=40):
    """Which way the road bends at m: 'left' or 'right' (the inside of the corner)."""
    P = line(rid); n = len(P) - 1; k = math.cos(math.radians(P[0][0])); h = lambda i: math.atan2((P[i + 1][1] - P[i][1]) * k, P[i + 1][0] - P[i][0]); d = sum((h(i) - h(i - 1) + math.pi) % math.tau - math.pi for i in every(max(1, (m - w) // 10), min(n - 1, (m + w) // 10) + 1)); return 'right' if d > 0 else 'left'   # (summed along: a hairpin turns past half a circle)
other = lambda sd: 'left' if sd == 'right' else 'right'
def snaefell():
    rid = 'snaefell'; L = line(rid); END = (len(L) - 1) * 10; FIN = END - 60; R = random.Random(191); HAIR, GOO, GUT, BOX, HUT, VER, BUN, TOP, WIN, KEP, KAT, CREG, BRA, HIL, CRO, SIG, BED, GOV = 1140, 2720, 4790, 7950, 9250, 10620, 11410, 12600, 13940, 16040, 16360, 17160, 18700, 19570, 20080, 20650, 20900, 21610
    S = island(rid, 'Snaefell Mountain', 'Isle of Man',
               'The most famous mountain road in racing, closed for the day and given to the bicycles. Out of Ramsey and straight up: the hairpin, the Gooseneck, and then the whole island falls open, gorse and heather and the Irish Sea on three sides. Over the top by the Bungalow, where the little electric tram crosses the road, and then down, very fast, past Windy Corner and Kate’s Cottage to the white inn at Creg-ny-Baa, with straw bales on every corner and half of Douglas on the bank. They say that from the top you can see six kingdoms.', 19104, 'manx', 'it')
    pins = [('sn_inn', 54.20735, -4.46591, 14), ('sn_tower', 54.31297, -4.37969, 8), ('sn_masts', 54.26330, -4.46170, 34), ('sn_stands', None, None, 0)]
    S['sea'] = True; S['oceanSide'] = 'left'; S['osm'].update(corridorM=1300); S['places'].update(buildingsM=260, trimM=5.6, footprints=['osm'], none=[[la, lo, r + 6] for _, la, lo, r in pins if la] + [[54.25132, -4.46373, 26], [54.253, -4.46235, 24], [54.25758, -4.45851, 10], [54.21136, -4.47729, 16]])
    S['terrainBuild'].update(coastline='e', coastlineAll=True, lakeOffRoadM=24, padM=9000, seaSpots=road_spots(rid, ((0, 900),), step=20))
    S['sound'] = {'note': 'a stiff breeze in the heather, skylarks, sheep; the hum of the tram; church bells in Ramsey, a loudspeaker and a very big crowd in Douglas', 'base': {'woods': .2, 'open': .5}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 47, 'az': 205}, 'windowM': 6000, 'tune': {'exposure': 1.12, 'top': '#1f6cc4', 'horizon': '#d0e4f2', 'sun': '#fff6e4', 'hemiSky': '#e8f1fa', 'hemiGround': '#a4aa88', 'hemiI': 1.3, 'sunI': 1.2}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.08, 'contrast': .08, 'warm': .07, 'lift': .015, 'sun': 1.1, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#8b9654', 'meadow': '#989c5c', 'rock': '#82878a', 'cliff': '#767b7e', 'cutRock': '#85898a', 'scree': '#8c8f8e', 'sand': '#c9bc9c', 'water': '#1f6490', 'shallowWater': '#4f98ac', 'forest': '#5c7a3e', 'canopy': '#527038', 'shrub': '#8a6c62', 'hay': '#b2a862', 'farmland': '#8aa054', 'village': '#a09c8c', 'villageAmount': .4, 'farTint': '#9ab4cc', 'farTintAmount': .33, 'alpineScree': .15, 'snow': '#f6f3ee', 'turfNeutral': .5}
    S['treelineM'] = 260
    S['vegetation'] = bushes('manx', [{'mix': {'beech': .4, 'ash': .6}}], {'ash': .55, 'beech': .45}, {'scots': .6, 'aspruce': .4}, ['faiyr', 'rennagh', 'noinyn', 'aittin', 'faiyr', 'jialg', 'meinn', 'moor'], [['faiyr', .55], ['moor', 1]],
                             {'snag': ['ash1', 'jialg'], 'regrowth': ['ash1', 'jialg'], 'fireweed': 'meinn', 'log': ['slate0', 'slate0'], 'stump': 'slate0', 'moss': 'faiyr', 'branch': 'rennagh', 'stone': 'slate0', 'creekShrub': 'jialg', 'dryShrub': 'aittin', 'moistShrub': ['jialg', 'rennagh'], 'krummholz': ['aittin', 'freoagh'], 'chute': ['rennagh', 'aittin'], 'talus': ['slate0', 'slate1'], 'openPlant': ['aittin', 'rennagh'], 'dryPlant': 'freoagh', 'giants': 'beech|ash'},
                             {'alpineflowers': 'thrift', 'sage': 'freoagh', 'shrub0': 'aittin', 'shrub1': 'freoagh', 'rock0': 'slate0', 'rock1': 'slate1', 'fern': 'rennagh', 'grass': 'faiyr', 'beargrass': 'moor', 'paintbrush': 'meinn', 'glacierlily': 'noinyn', 'huckleberry': 'freoaghglas', 'lupine': 'thrift'}, ['faiyr', 'rennagh', 'freoagh', 'moor'], {'ash': 1}, forestDensity=.5, vergeDensity=1.05, coverBoost=2.2, coverScale=[.6, 1.15], maxSlope=1.1)
    S['vegetation']['zones']['broadleaf'] = {'ash': .5, 'beech': .5}
    S['vegetation']['coverBands'] = [{'maxM': 150, 'cover': ['faiyr', 'noinyn', 'faiyr', 'rennagh', 'faiyr', 'jialg', 'meinn', 'aittin']}, {'maxM': 300, 'cover': ['faiyr', 'aittin', 'rennagh', 'moor', 'freoagh', 'aittin', 'faiyr', 'noinyn', 'rennagh', 'thrift']}, {'cover': ['moor', 'freoagh', 'freoaghglas', 'moor', 'faiyr', 'freoagh', 'leaghyr', 'moor', 'aittin', 'thrift']}]
    S['vegetation']['windows'].update(at=[1300, 2100, 2500, GOO, 3800, 16500, 17800, 18800]); S['viewLanes'] = [{'fromM': 1100, 'toM': 3400, 'widthM': 40}, {'fromM': 16000, 'toM': 19800, 'widthM': 30}]
    S['suite'] = {**S['suite'], 'clouds': .55, 'vergeCards': {'density': .32, 'outM': 11, 'tint': ['#8aa450', '#a0ac5c', '#7c9446', '#b4ae68'], 'flowers': .05}}
    S['vista'] = {'rock': {'ribs': .5, 'ledges': .3, 'scree': .2, 'cuts': .5}, 'meadow': {'mottle': 1.3}, 'forest': {'crowns': .8, 'boost': 1.3}, 'haze': {'strength': .16, 'rangeM': 22000, 'falloffM': 900, 'blue': .6}, 'ridgeInk': {'strength': .26, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 26, 'minM': 5000, 'maxM': 17000, 'spanM': 1300}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 110000, 'airDensity': .00005, 'airFalloff': .0012, 'haze': .14}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Bright and breezy', 'clouds': 'Manannán’s cloak', 'rain': 'Rain off the Irish Sea'}}
    S['farLand'] = {'file': 'routes/scenes/snaefell-far.json', 'nearM': 8600, 'holeM': 5800, 'visibilityM': 70000}; S['water'] = {'lakeReachM': 3000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.5, 'warm': .35, 'pavedM': 7, 'centre': 1, 'edges': False, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [w(0, 1000, surface='worn', edges=True, patches=.2), w(1000, 16000), w(16000, 20100, pavedM=7.2), w(20100, END, pavedM=7.2, edges=True)]}
    S['placeGlow'] = .35; S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = False; S.pop('hairpinWalls', None)
    S['verge']['markers'].update(units='mi', climbs=[{'name': 'Snaefell', 'fromM': 300, 'toM': TOP}])
    S['mountainRoad'].update(guardwalls=[{'fromM': 1250, 'toM': 2400, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#7f8384', '#6a6e70', '#94958c']}], culverts={'fromM': 1600, 'toM': 18500, 'minDepthM': 2.4, 'maxCount': 14})
    S['poles'] = {'side': 'left', 'spacingM': 50, 'lateralM': 6.8, 'toM': 1000}; S['bridges'] = []; S['buildingKit'] = kit([{'preset': 'manx'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.8, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 900], [20250, END]], 'forecourts': []}
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#a39e90', 'pattern': 'plain'} for a, b, r in ((0, 120, 14), (BUN - 70, BUN + 90, 14), (CREG - 10, CREG + 110, 15), (FIN - 260, END, 16))]
    S['treeRows'] = [{'fromM': a, 'toM': b, 'lateralM': 9.5, 'everyM': 17, 'species': ['ash0', 'beech0'], 'gap': .2, **({} if sd == 'both' else {'sides': sd})} for a, b, sd in ((420, 1050, 'both'), (20200, 20590, 'left'), (20950, 21800, 'both'))]
    info, town, alt = sign('im')
    C = ((HAIR, 34), (2500, 22), (GOO, 34), (8400, 20), (VER, 20), (BUN - 90, 22), (WIN, 34), (15600, 20), (KEP, 34), (KAT, 20), (CREG, 40), (BRA, 28), (HIL, 30), (CRO, 22), (SIG, 30), (BED, 24), (GOV, 26))
    S['raceDay'] = AL.race(FIN, END, [(0, 160, .9, 2, .84, 'Ramsey'), (HAIR - 70, HAIR + 70, 1.0, 2, .9, 'Ramsey Hairpin'), (GOO - 70, GOO + 70, .9, 2, .9, 'The Gooseneck'), (GUT - 30, GUT + 40, .3, 1, .88, 'Guthrie’s'), (BOX - 30, BOX + 40, .4, 2, .88, 'Mountain Box'), (BUN - 120, BUN + 120, 1.0, 2, .93, 'The Bungalow'), (TOP - 40, TOP + 40, .4, 2, .92, 'The top'), (WIN - 50, WIN + 50, .5, 2, .88, 'Windy Corner'), (KEP - 40, KEP + 40, .5, 2, .88, 'Keppel Gate'), (CREG - 130, CREG + 110, 1.2, 3, .95, 'Creg-ny-Baa'), (BRA - 40, BRA + 40, .4, 2, .88, 'Brandish'), (HIL - 60, HIL + 60, .7, 2, .9, 'Hillberry'), (SIG - 50, SIG + 50, .7, 2, .9, 'Signpost Corner'), (GOV - 60, GOV + 60, .8, 2, .92, 'Governor’s Bridge'), (FIN - 420, FIN - 120, 1.2, 3, .96, 'Glencrutchery Road'), (FIN - 120, END, 1.5, 3, .99, 'The Grandstand')],
                           ['CREG-NY-BAA', 'GO ON LAD', 'GO ON LASS', 'ELLAN VANNIN', 'WATCH THE SHEEP', 'DIG IN', 'THREE LEGS!', 'ALLEZ ALLEZ', 'HOLD ON TIGHT', 'TRAA DY LIOOAR', 'FLAT OUT', 'HELLO FAIRIES', 'YESSIR'], 191, [GORSE, FELL, SEA], EN, kom=[(GOO, 'The Gooseneck'), (TOP, 'Snaefell Mountain')])
    S['raceDay']['fanShirts'] = ['#cf142b', '#f4f2ea', '#2f5f44', '#f2c81e', '#a8569a']
    S['boards'] = [info(60, 'The Mountain Road', 'Douglas 14 miles'), town(HAIR - 110, 'Ramsey Hairpin'), town(GOO - 110, 'The Gooseneck'), town(GUT - 90, 'Guthrie’s'), town(BOX - 90, 'Mountain Box'), town(HUT - 80, 'The Black Hut'), town(VER - 100, 'The Verandah'), alt(BUN - 140, 'The Bungalow', 414, side='right'), alt(TOP - 60, 'The top of the road', 424), town(WIN - 110, 'Windy Corner'), town(KEP - 100, 'Keppel Gate'), town(KAT - 60, 'Kate’s Cottage'), town(CREG - 180, 'Creg-ny-Baa'), town(BRA - 110, 'Brandish'), town(HIL - 110, 'Hillberry'), town(CRO - 80, 'Cronk-ny-Mona'), town(SIG - 100, 'Signpost Corner'), town(BED - 70, 'Bedstead'), town(GOV - 100, 'Governor’s Bridge'), info(FIN - 440, 'Grandstand', '¼ mile')]
    P = S['place']; up, dn = hill(rid); T = {m: turn(rid, m) for m, _ in C}
    P += [house(rid, a, la, lo, c, unlessBuilt=0) for a, la, lo, c in pins[:3]] + [pinned('sn_tram', 54.25128, -4.46372, 196, clearM=16, unlessBuilt=0), house(rid, 'sn_halt', 54.25140, -4.46392, 8, unlessBuilt=0), put('sn_stands', FIN - 34, 'right', 21, clearM=24, unlessBuilt=0), put('sn_cottage', KAT + 10, 'left', 12, clearM=7, unlessBuilt=0)]
    for m, r in C:   # every corner dressed for the race: painted kerbs on the inside (owner, 21 Dec: no straw bales as barriers)
        P += [put('sn_kerb', q, T[m], 3.75, facing='along', rot=90, roadYM=.12, lean=True, unlessBuilt=0) for q in every(m - r // 2, m + r // 2 + 1, 6)]
        P += [put('sn_marshal', m - r - 14, other(T[m]), 8.6, clearM=3, unlessBuilt=2)]
    for a, b in ((3000, 4700), (5000, 6600), (6900, 7900), (9500, 10500), (12800, 13800), (14400, 15900), (16600, 17100), (17400, 18540), (18850, 19450)):
        P += [put('sn_dry', round(m, 1), sd, l, facing='along', rot=90, lean=True, unlessBuilt=3) for sd, l in (('left', 9.2), ('right', 9.6)) for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))] if R.random() > .05 and (sd == 'left' or int(m / 700) % 3)]
    P += [put(R.choice(('sn_sheep', 'sn_sheep', 'sn_loaghtan')), round(m), R.choice(('left', 'right')), round(R.uniform(16, 42), 1), rot=R.randrange(360), clearM=2, unlessBuilt=4) for m in every(3100, 19400, 330)] + [put('sn_crag', round(m), up(m), round(R.uniform(14, 26), 1), rot=R.randrange(360), clearM=5, unlessBuilt=5) for m in (2300, 3350, 5200, 6800, 8700, 10400, 10800, 13700, 15200)]
    P += [put('sn_marquee', m, sd, 17, clearM=8, unlessBuilt=4) for m, sd in ((130, 'right'), (BUN + 70, 'left'), (CREG + 70, 'left'), (HIL - 70, 'right'), (FIN - 200, 'left'), (FIN - 90, 'left'))] + [put('sn_ices', m, sd, 11.5, facing='along', clearM=5, unlessBuilt=2) for m, sd in ((90, 'left'), (GOO + 50, dn(GOO + 50)), (BUN + 40, 'left'), (CREG + 45, 'left'), (FIN - 150, 'left'))]
    P += [put('sn_flagm', m, sd, 8, unlessBuilt=2) for m, sd in ((20, 'right'), (HAIR + 40, 'left'), (GOO + 20, dn(GOO)), (BUN - 40, 'right'), (BUN + 20, 'right'), (TOP, 'left'), (WIN + 40, 'left'), (CREG + 30, 'left'), (SIG + 40, 'right'), (FIN - 140, 'left'), (FIN - 60, 'left'), (FIN - 26, 'left'))] + [put('sn_phone', m, sd, 6.8, clearM=2, unlessBuilt=1) for m, sd in ((170, 'right'), (CREG + 20, 'right'), (SIG + 60, 'left'))]
    P += [put('sn_mile', round(1609.34 * k + 300), 'left', 5.6, unlessBuilt=1) for k in range(1, 14)] + [put('sn_gatem', m, sd, 9.2, facing='along', rot=90, clearM=2, unlessBuilt=2) for m, sd in ((4760, 'left'), (6750, 'right'), (9420, 'left'), (14200, 'left'), (KEP - 10, 'left'), (18800, 'left'))] + [put('sn_benchm', m, sd, 9.5, unlessBuilt=2) for m, sd in ((GOO + 30, dn(GOO)), (BUN + 60, 'left'), (CREG + 90, 'left'))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (140, 240, 420, 640, GUT + 50, BOX + 50, HUT, BUN + 100, BUN + 112, BUN + 124, BUN + 136, TOP + 60, WIN + 70, WIN + 82, CREG + 130, CREG + 142, CREG + 154, HIL + 90, 20400, 20600, 20950, 21300, 21420, 21880, 22000)], 6.6, ('sn_carm', 'sn_carn', 'sn_carr', 'sn_camperm'))
    S['life'] = {'kit': 'wildlife', 'name': 'Isle of Man', 'ravens': 3, 'eagles': 0, 'gulls': 10, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 20, 'side': 'left', 'pushM': 10, 'liftM': 12, 'pitchDeg': -4, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': GOO + 900, 'camera': 'chase'}; return S


SCENES = {'stelvio': stelvio, 'haleakala': haleakala, 'wuling': wuling, 'snaefell': snaefell}
def true_metres(rid, S):
    """The road file's points were laid 10 m apart before its bends were smoothed, so a point's number × 10 runs ahead of the road (by 190 m at the top of the
    Stelvio): every distance written above counts points; this turns them into metres ridden, which is what the app reads."""
    P = line(rid); k = math.cos(math.radians(P[0][0])); t = [0.0]; F = file_line(rid)
    for (a, b, _), (c, d, _) in zip(F, F[1:]): t.append(t[-1] + math.hypot(c - a, (d - b) * k) * 111195)
    if rid == 'stelvio': A = STELVIO_AT; at = [min(len(F) - 1.0, A[j] + (A[j + 1] - A[j]) * (i - 10 * j) / 10) for i in range(len(P)) for j in (min(len(A) - 2, i // 10),)]; t = [t[int(q)] + (t[min(len(t) - 1, int(q) + 1)] - t[int(q)]) * (q - int(q)) for q in at]
    def fix(m):
        i = max(0.0, min(len(t) - 1.0, m / 10)); j = min(len(t) - 2, int(i)); return round(t[j] + (t[j + 1] - t[j]) * (i - j), 1) if m <= (len(t) - 1) * 10 else round(t[-1] + m - (len(t) - 1) * 10, 1)
    def walk(o):
        if isinstance(o, dict):
            for q, v in o.items():
                if q in ('atM', 'fromM', 'toM', 'finishM', 'positionM') and isinstance(v, (int, float)): o[q] = fix(v)
                else: walk(v)
        elif isinstance(o, list): [walk(v) for v in o]
    walk(S); S['vegetation']['windows']['at'] = [fix(m) for m in S['vegetation']['windows'].get('at', [])]
    if S.get('andenes', {}).get('zones'): S['andenes']['zones'] = [[fix(a), fix(b)] for a, b in S['andenes']['zones']]
    for b in S['boards']: b['lines'] = [x.replace(f'{(len(P) - 1) / 100:.1f} km', f'{t[-1] / 1000:.1f} km') for x in b.get('lines', [])] if 'lines' in b else None
    for b in S['boards']:
        if b.get('lines') is None: b.pop('lines', None)
    return S
def treated(rid, S):
    """[haleakala treatment, 24 Dec 2026] A route's own parts, in metres ridden (tools/haleakala/)."""
    if rid == 'stelvio':      # [stelvio treatment, 25 Dec 2026] (tools/stelvio/)
        import stelvio as V
        return V.dress(S, dict(put=put, R=random.Random(2757)))
    if rid == 'snaefell':      # [snaefell treatment, 26 Dec 2026] (tools/snaefell/)
        import snaefell as N
        return N.dress(S, dict(put=put))
    if rid != 'haleakala': return S
    import haleakala as H
    from polish.banks import Banks
    B = Banks(rid); up = lambda m: B.up(m); W = H.way(); level = lambda m, sd, lat, r: (lambda h: max(h) - min(h))([B.h(*W.at(m + a * r, (lat + b * r) * (1 if sd == 'right' else -1))) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]); return H.apply(S, dict(level=level, put=put, up=up, dn=lambda m: 'left' if up(m) == 'right' else 'right', R=random.Random(1724), END=S['road']['zones'][-1]['toM'], FIN=S['raceDay']['finishM']))
def main(): I.SCENES = {k: (lambda k=k, f=f: treated(k, true_metres(k, f()))) for k, f in SCENES.items()}; I.main()


if __name__ == '__main__': main()
