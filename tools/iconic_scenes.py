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
from france_scenes import pinned
from japan_scenes import line, near
from newzealand_scenes import falls

ITA, TIR, SOLE = ['v', '#008c45', '#f4f5f0', '#cd212a'], ['h', '#f2efe6', '#c8322a', '#f2efe6'], ['h', '#f0a0b8', '#f2efe6', '#f0a0b8']
every = range


def facing(rid, lat, lon):
    """The bearing a placed model's front needs to look at the nearest point of the road."""
    P = line(rid); k = math.cos(math.radians(lat)); p = min(P, key=lambda q: ((q[1] - lon) * k) ** 2 + (q[0] - lat) ** 2)
    return math.degrees(math.atan2((p[1] - lon) * k, p[0] - lat)) % 360
def flat(rid, m, lat, r=6, reach=140, step=20, sides_=('left', 'right'), off=(0, 4, 8)):
    """(atM, side, lateralM) of the flattest ground within `reach` m along the road for a footprint of radius r, `lat` m out or a little farther."""
    from citylib import dem
    D = _DEM.setdefault(rid, dem.Sampler(14, nodata_fallback=True)); P = line(rid); best = None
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
    D = _DEM.setdefault(rid, dem.Sampler(14, nodata_fallback=True)); P = line(rid); i = min(len(P) - 2, max(1, int(m / 10))); (a, b, _), (c, d, _) = P[i - 1], P[i + 1]; k = math.cos(math.radians(a)); dx, dy = (d - b) * k, c - a; L = math.hypot(dx, dy) or 1; s = 1 if sd == 'right' else -1
    return D(P[i][0] - dx / L * off * s / 111320, P[i][1] + dy / L * off * s / 111320 / k) - P[i][2]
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
BENDS = (8360, 8510, 10430, 10630, 11910, 12060, 12650, 12850, 13000, 13160, 13350, 13490, 13710, 14100, 14350, 15390, 15600, 16070, 16270, 16790, 17000, 17240, 17400, 17780, 17920, 18050, 18220, 18870, 19000, 19130, 19260, 19720, 19880, 20010, 20660, 20800, 21240, 21580, 22010, 22430, 22810, 23030, 23390, 23540, 23690, 23910, 24210, 24440)   # 48 … 1
def stelvio():
    rid = 'stelvio'; L = line(rid); END = (len(L) - 1) * 10; FIN = END - 60; R = random.Random(161); BRU, GOM, TRA, WEI, FRA = 4540, 6620, 10410, 14650, 18110
    S = AL.base(rid, 'Stelvio', 'South Tyrol, Italy',
                'The one everybody knows. Out of Prato beside the stream, up through the larches to Gomagoi and its grey fort, and into Trafoi with the Ortler’s ice hanging over the roofs. Then the bends begin, forty-eight of them, each with its number on a stone. At Franzenshöhe the trees give up and you see all of it at once: the whole wall, folded up on itself to the skyline, with June’s last snow cut through at the top. A clear early-summer morning, 2,757 metres.', 16101, ['models/icone/stelvio.json'])
    pins = [('ic_franzen', 46.53203, 10.48023, 12, 24), ('ic_passhotel', 46.52836, 10.45332, 10, 20), ('ic_passhotelb', 46.52857, 10.45250, 9, 17), ('ic_passhotelc', 46.52912, 10.45282, 8, 15), ('ic_passhotelb', 46.52812, 10.45180, 9, 18), ('ic_passhotelc', 46.52899, 10.45130, 8, 16), ('ic_turm', 46.61789, 10.58903, 14, 20), ('ic_turm', 46.54944, 10.50840, 12, 16)]
    S['places'].update(powerM=0, none=[[la, lo, r] for _, la, lo, _, r in pins] + [[46.5784, 10.54219, 24], [46.53713, 10.50042, 16]])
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
    S['placeGlow'] = .45; S['groundMesh'].update(easeM=[6.5, 24], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'courses': True, 'minDropM': .9, 'parapetM': .5, 'color': '#918c82'}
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
    P = S['place']; up, dn = sides(rid)
    P += [house(rid, a, la, lo, c, unlessBuilt=0) for a, la, lo, c, _ in pins] + [house(rid, 'ic_forte', 46.5784, 10.54235, 13), house(rid, 'al_gasthof', 46.53713, 10.50060, 12), put('ic_tibet', 24330, up(24330), 24, clearM=11, unlessBuilt=0), put('ic_stele', FIN - 20, 'left', 12, clearM=4, unlessBuilt=0), put('ic_stele', 14690, dn(14690), 8, clearM=3, unlessBuilt=2)]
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
SUN, USA, SEA, MAILE = ['h', '#f2c24a', '#e8862c', '#c8445a'], ['h', '#b22234', '#f3efe4', '#2f3f78'], ['h', '#2f6f9a', '#f3efe4', '#f2c24a'], ['h', '#4a7a5a', '#f3efe4', '#4a7a5a']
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
    S['palette'] = {**S['palette'], 'grass': '#8c8250', 'meadow': '#95875a', 'rock': '#7a6050', 'cliff': '#6c5446', 'cutRock': '#76594b', 'scree': '#94684f', 'sand': '#a3745a', 'water': '#3f6f86', 'shallowWater': '#7fa4a8', 'forest': '#69733f', 'canopy': '#5f6a3a', 'shrub': '#7c7a4a', 'hay': '#a8985c', 'farmland': '#8a8a50', 'village': '#8a7060', 'villageAmount': .3, 'farTint': '#9a98b8', 'farTintAmount': .3, 'alpineScree': 1.5, 'snow': '#f6f3ee', 'turfNeutral': .95, 'cut': '#7a5648'}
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
    S['bridges'] = []; S['buildingKit'] = kit([{'preset': 'karoo'}], reachM=3000)
    S['paving'] = [{'fromM': 0, 'toM': 120, 'reachM': 15, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': HQ - 70, 'toM': HQ + 50, 'reachM': 14, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': HAL - 50, 'toM': HAL + 60, 'reachM': 13, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': LEL - 40, 'toM': LEL + 60, 'reachM': 11, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': KAL - 50, 'toM': KAL + 50, 'reachM': 13, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': VIS - 100, 'toM': VIS + 60, 'reachM': 14, 'color': '#94806c', 'pattern': 'plain'}, {'fromM': FIN - 110, 'toM': END, 'reachM': 14, 'color': '#94806c', 'pattern': 'plain'}]
    info, town, alt = sign('us')
    S['raceDay'] = AL.race(FIN, END, [(0, 110, .5, 2, .84, 'Park gate'), (HQ - 50, HQ + 50, .4, 2, .84, 'Park Headquarters'), (HAL - 50, HAL + 50, .4, 2, .86, 'Halemauʻu'), (LEL - 40, LEL + 50, .4, 2, .9, 'Leleiwi'), (KAL - 50, KAL + 50, .5, 2, .92, 'Kalahaku'), (VIS - 110, VIS + 60, .8, 2, .95, 'Crater rim'), (FIN - 300, FIN - 100, .9, 2, .97, 'The last ramp'), (FIN - 100, END, 1.3, 3, .99, 'Summit')],
                           ['10,023 FT', 'HALEAKALĀ', 'HOUSE OF THE SUN', 'GO GO GO', 'HANA HOU!', 'IMUA!', 'KEEP CLIMBING', 'SUNRISE CLUB', 'CHEEE HOO', 'BREATHE', 'ABOVE THE CLOUDS'], 171, [SUN, USA, SEA, MAILE, SUN], EN, kom=[(LEL, 'Leleiwi'), (FIN - 8, 'Haleakalā summit')])
    S['raceDay']['fanShirts'] = ['#c8445a', '#f3efe4', '#2f6f9a', '#e8862c', '#4a7a5a']
    S['boards'] = [info(40, 'Haleakalā Summit', f'{END / 1000:.1f} km · 11 mi'), alt(HQ - 120, 'Park Headquarters', 2134), info(2600, 'Nēnē crossing', 'Slow down, please'), alt(HAL - 130, 'Halemauʻu Trailhead', 2436), info(9000, '9,000 ft soon', 'The air is thinner here'), alt(LEL - 130, 'Leleiwi Overlook', 2694), alt(KAL - 130, 'Kalahaku Overlook', 2842), info(14600, 'Silverswords', 'Found nowhere else on Earth'), alt(VIS - 160, 'Haleakalā Visitor Center', 2969), alt(FIN - 150, 'Puʻu ʻUlaʻula Summit', 3055)]
    P = S['place']; up, dn = sides(rid)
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


SCENES = {'stelvio': stelvio, 'haleakala': haleakala}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
