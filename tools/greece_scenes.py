#!/usr/bin/env python3
"""[greece, 16 Dec 2026] Writes the Greece row's four scenes: Santorini, Meteora, Mount Olympus, Athens.

Owner, 16 Dec: "proceed with Greece using the same format as above. Ask questions as needed." Answers: Athens the full 42 km marathon; a
mood of its own for each (Santorini at sunset, Meteora in morning mist, Olympus clear with snow on top, Athens a golden evening); Meteora two
laps; crowds at Oia, Kalambaka, Olympus's last kilometres and inside the stadium. Otherwise the earlier rows' decisions: real place names in
the menu and invented race names on the banners.

It stands on tools/italy_scenes.py's, france_scenes.py's, spain_scenes.py's and japan_scenes.py's helpers.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json; Meteora: a lap loop, "raceLaps" 2)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/ellada/ellada.py        the kits
  python3 tools/far_terrain_route.py athens --snow 1600,1900 --cellM 300 --raise=38.078,23.889,3600,450     Athens's mountains (Penteli raised, on purpose)
  /tmp/x/venv/bin/python tools/blender/ellada/attiki.py     Athens's second kit
  python3 tools/greece_scenes.py                these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id>
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (16 Dec 2026).
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import spain_scenes as E
from italy_scenes import FINISH_VIEW, ITA_CROWNS, ITA_TREES, kit, med_vegetation, put
from france_scenes import pinned, road_spots
from japan_scenes import line, near
from andes_scenes import river
from citylib import dem, sources

GR, LEFKO, ELIA = ['gr'], ['h', '#2f66b0', '#f7f4ec', '#2f66b0'], ['v', '#6f8a48', '#f4ead0', '#6f8a48']
WORDS = ['ΠΑΜΕ!', 'ΠΑΜΕ, ΠΑΜΕ!', 'ΜΠΡΑΒΟ!', 'ΔΥΝΑΤΑ!', 'ΕΛΑ!', 'ΨΥΧΗ', 'OPA!', 'ΠΑΜΕ ΝΙΚΗ', 'ΕΛΑ ΣΠΥΡΟ', 'ΔΥΝΑΤΑ ΛΗΔΑ', 'ΛΙΓΟ ΑΚΟΜΑ', 'ΠΕΤΑ!', 'ΑΕΡΑ!']
CARS = ('gr_amaxi', 'gr_amaxib', 'gr_agrotiko')
every = range
GRASS = {k: [['erbasecca', .55], ['pratino', .8], ['erbaverde', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
DRY = {k: [['erbasecca', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
GREEN = {k: [['pratino', .5], ['erbaverde', .85], ['erbasecca', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}


GROUND = dem.Sampler(14, kept=True)
def ground(la, lo):
    n = 2 ** 14; x = (lo + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n; return float(GROUND.px(int(x) * 256 + int(x % 1 * 256), int(y) * 256 + int(y % 1 * 256)))


def churches(rid, reach, small, big, cut=95, skip=()):
    """The mapped churches near the road as Greek ones: (the sites to leave unbuilt, the placed models, their doors to the west)."""
    F = sources.features(rid); none, out = [], []
    if not F: return none, out
    P = line(rid)[::2]; k = math.cos(math.radians(P[0][0])) * 111320
    for b in F['buildings']:
        t = b['tags']
        if not (t.get('building') in ('church', 'chapel', 'cathedral') or t.get('amenity') == 'place_of_worship'): continue
        G = b['ring']; n = len(G) - 1; la, lo = sum(q[0] for q in G[:n]) / n, sum(q[1] for q in G[:n]) / n; X = [((q[1] - lo) * k, (q[0] - la) * 110950) for q in G]
        A = abs(sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(X, X[1:]))) / 2; d = min(math.hypot((lo - q[1]) * k, (la - q[0]) * 110950) for q in P); rad = max(math.hypot(*u) for u in X)
        if d > reach or any(math.hypot((lo - q[1]) * k, (la - q[0]) * 110950) < q[2] for q in skip): continue
        none.append([round(la, 6), round(lo, 6), round(max(4, rad * .7), 1)]); bg = A > cut
        if d > (14 if bg else 8.5) and all(math.hypot((lo - q['lon']) * k, (la - q['lat']) * 110950) > 26 for q in out): out.append(pinned(big if bg else small, round(la, 6), round(lo, 6), 270, clearM=9 if bg else 5))
    return none, out


def base(rid, title, region, desc, seed, kits):
    S = E.base(rid, title, region, desc, seed, kits); S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o)
    R['labels'] = {'finish': 'ΤΕΡΜΑ', 'flamme': 'ΤΕΛΕΥΤΑΙΟ ΧΛΜ', 'km': '{n} ΧΛΜ ΑΚΟΜΑ', 'start': 'ΕΚΚΙΝΗΣΗ'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#2f66b0', '#f7f4ec', '#7fb0de', '#ff7a1a', '#f0c23c']; return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'gr', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'gr', 'title': title, 'lines': list(lines)}
def alt(m, title, a, side='left'): return {'atM': m, 'kind': 'col', 'style': 'gr', 'title': title, 'alt': a, 'side': side}
def parked(R, spots, lat=5.9): return E.parked(R, CARS, spots, lat)
def row(a, b, l, sd='both', sp=('platane0', 'platane1'), e=11, **o): return {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .07, **({} if sd == 'both' else {'sides': sd}), **o}
def suite(S, note, clouds, density, tint, flowers): S['suite'] = {**S['suite'], 'trees': {**S['suite'].get('trees', {}), **ITA_TREES, 'platane0': 'platane', 'platane1': 'platane', 'hazel': 'hazel'}, 'treesNote': note, 'clouds': clouds, 'vergeCards': {'density': density, 'outM': 11, 'tint': tint, 'flowers': flowers}}
def sign(S, sun_note): S['weather'] = sun_note


# ====================================================================================== Santorini
def santorini():
    END = (len(line('santorini')) - 1) * 10; FIN = END - 60; R = random.Random(91); N = lambda la, lo: near('santorini', la, lo)[0]
    TOP, MES, FIR, FRO, IME, FIK = 4200, 6200, N(36.4165, 25.4325), N(36.4245, 25.4290), N(36.4329, 25.4226), N(36.4616, 25.3868)
    S = base('santorini', 'Santorini', 'Cyclades, Greece',
             'From the ferry quay at Athinios the road goes straight up the caldera wall in seven hairpins, two hundred and ninety metres of red and black lava with the sea at your elbow. Then along the rim past Fira and Imerovigli, out over the bare shoulder of the island, and down to the white houses and windmills of Oia as the sun goes into the sea.', 9101,
             ['models/ellada/thira.json', 'models/italia/kit.json'])
    S['sea'] = True; S['oceanSide'] = 'left'; S['biome'] = 'coast'
    S['bridges'] = [{'fromM': 0, 'toM': 240, 'style': 'quay'}]; S['bridgeColors'] = {'structure': '#c4b08e', 'rail': '#e9e2d2'}   # (the ferry quay: the mapped shore runs behind it)
    S['osm'].update(corridorM=1100); CH = churches('santorini', 420, 'gr_ekklisiab', 'gr_ekklisia', 80); S['places'].update(buildingsM=420, trimM=5, none=CH[0])
    S['terrainBuild'].update(coastline='w', padM=9000, spotHeights=road_spots('santorini', ((0, 700),)), spotReachM=24, lakes=False, osmWater=False, levels=[[36.387005, 25.429012, 154, 150, 26, 2.3]])
    S['sound'] = {'note': 'the ferry’s engines, gulls, halyards; wind over the rim; bells and clapping at Oia', 'base': {'woods': .05, 'open': .42}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 13, 'az': 278}, 'windowM': 6000, 'tune': {'exposure': 1.08, 'top': '#4a78bd', 'horizon': '#ffc48c', 'sun': '#ffc583', 'hemiSky': '#e3dcee', 'hemiGround': '#a8917c', 'hemiI': 1.35, 'sunI': 1.5}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .07, 'warm': .1, 'lift': .02, 'sun': 1.1, 'sky': 1.04}}
    S['palette'] = {**S['palette'], 'grass': '#c0a070', 'meadow': '#c8a97a', 'rock': '#8a6a58', 'cliff': '#8d5f4c', 'cutRock': '#94705a', 'scree': '#a88a72', 'sand': '#6a5c54', 'water': '#1c5688', 'shallowWater': '#226a94', 'forest': '#8a8a58', 'canopy': '#7a7d4e', 'shrub': '#8f8c58', 'hay': '#c9b578', 'farmland': '#b8a878', 'village': '#cfc4b0', 'villageAmount': .22, 'farTint': '#c9a89c', 'farTintAmount': .34, 'turfNeutral': 1}
    S['vegetation'] = med_vegetation([{'mix': {'olivo': .5, 'cipresso': .2, 'pinodom': .1, 'palmizio': .2}}], {'olivo': .4, 'palmizio': .3, 'cipresso': .3}, DRY, ['erbasecca', 'erbasecca', 'rosmarino', 'erbasecca', 'malva', 'erbasecca'], {'olivo': .7, 'leccio': .3}, forestDensity=.1, vergeDensity=.6, offRoad=True, bareAboveM=1, bareKeep=.05)
    S['vegetation'].update(coverBoost=1.2); S['packs'] = ['alps', 'italia', 'france', 'cordillera']; Z = S['vegetation']['zones']   # (cordillera: its prickly pears, its lava boulders)
    Z['swap'] = {**Z['swap'], 'rock0': 'lava0', 'rock1': 'lava1', 'shrub0': 'rosmarino', 'shrub1': 'tuna0'}; Z['under'] = ['rosmarino', 'erbasecca', 'pratino', 'erbasecca']
    Z['roles'] = {**Z['roles'], 'stone': 'lava0', 'log': ['lava0', 'lava1'], 'stump': 'lava1', 'branch': 'erbasecca', 'talus': ['lava0', 'lava1'], 'chute': ['rosmarino', 'tuna1'], 'openPlant': ['rosmarino', 'tuna0'], 'moistShrub': ['rosmarino', 'rosmarino'], 'krummholz': ['rosmarino', 'rosmarino']}
    suite(S, 'hardly a tree: a few olives, palms and cypresses by the houses, capers and dry grass', .2, .2, ['#b3a060', '#c2ae6c', '#a39458', '#9a9a5c'], .05)
    S['vista'] = {'rock': {'ribs': .7, 'ledges': 1.0, 'scree': .35, 'cuts': .6}, 'meadow': {'mottle': .8}, 'forest': {'crowns': .2, 'boost': 1}, 'haze': {'strength': .24, 'rangeM': 20000, 'falloffM': 900, 'blue': .25}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 16, 'minM': 5000, 'maxM': 16000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 6000, 'fogFarM': 80000, 'airDensity': .00009, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunset', 'clouds': 'Cloud on the rim', 'rain': 'A winter squall'}}
    S['water'] = {'lakeReachM': 3000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.24, 'warm': .12, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, TOP, pavedM=6.4, centre=.6, patches=.25), w(TOP, FIR - 500, pavedM=6.6, centre=.8), w(FIR - 500, IME + 300, surface='fresh', tone=1.2, pavedM=6.4, centre=.5), w(IME + 300, FIK, pavedM=6.2, centre=.7, patches=.3), w(FIK, END, pavedM=5.8, centre=0, surface='fresh', tone=1.22)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .7, 'color': '#e9e2d2'}
    S['verge']['markers']['climbs'] = [{'name': 'Athinios', 'fromM': 0, 'toM': TOP}]; S['verge']['debris'] = [{'fromM': 300, 'toM': TOP - 300, 'density': .3}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 300, 'toM': TOP, 'dropM': 2.5, 'openAtBuildingsM': 12, 'stones': ['#f1ece0', '#e6dfd0', '#f6f1e6'], 'mortar': '#d3c9b8'}, {'fromM': TOP, 'toM': FIK, 'dropM': 4, 'openAtBuildingsM': 14, 'stones': ['#f1ece0', '#e6dfd0', '#f6f1e6'], 'mortar': '#d3c9b8'}], culverts={'fromM': 500, 'toM': FIK, 'minDepthM': 3, 'maxCount': 12}, chevrons={'fromM': 300, 'chevronDeg': 60})
    S['poles'] = {'side': 'right', 'spacingM': 46, 'lateralM': 7.6, 'fromM': TOP, 'toM': IME + 500}
    W_ = lambda w, t, f='#f4f1e8', a='#ece7db': {'wall': w, 'trim': t, 'frame': f, 'accent': a}
    S['buildingKit'] = kit([{'preset': 'kyklades', 'schemes': [W_('#faf7f0', '#2f66b0', '#2f66b0'), W_('#faf7f0', '#2f66b0'), W_('#f8f5ee', '#4f8f9a', '#4f8f9a'), W_('#faf7f0', '#7a4a36', '#7a4a36'), W_('#f8f3e6', '#2f66b0')]}], reachM=4500, dusk=.45); S['placeGlow'] = .8; S['placeLodM'] = [95, 380]
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.4, 'frontM': 24, 'reachM': 800, 'streetsM': 38, 'maxGrade': .3, 'zones': [[FIR - 500, FRO + 300], [IME - 200, IME + 250], [FIK, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 240, 'reachM': 26, 'color': '#bfa988', 'pattern': 'slab'}, {'fromM': FIR - 80, 'toM': FIR + 120, 'reachM': 16, 'color': '#cfc8ba', 'pattern': 'slab'}, {'fromM': FIN - 220, 'toM': END, 'reachM': 24, 'color': '#d3ccbe', 'pattern': 'slab'}]
    S['treeRows'] = [row(FIR - 420, FIR - 90, 7.6, 'right', ('palmizio0', 'olivo0'), 13, scale=.8), row(FIK + 150, FIN - 260, 7.6, 'right', ('olivo0', 'olivo1'), 12, scale=.8)]
    S['raceDay'] = race(FIN, END, [(0, 140, .5, 2, .75, 'Athinios'), (TOP - 160, TOP + 60, .5, 2, .85, 'The rim'), (FIR - 90, FIR + 110, .4, 2, .8, 'Fira'), (IME - 60, IME + 80, .35, 2, .8, 'Imerovigli'), (FIN - 820, FIN - 360, .6, 2, .88, 'Oia'), (FIN - 360, FIN - 120, 1.0, 3, .94, 'Oia'), (FIN - 120, END, 1.4, 3, .97, 'Finish')], ['ΣΑΝΤΟΡΙΝΗ', 'OIA ♥', 'ΗΛΙΟΣ', 'ΘΗΡΑ'], 91, [GR] * 4 + [LEFKO, LEFKO], kom=[(TOP - 20, 'The Caldera')])
    S['boards'] = [info(60, 'Κύκλος της Καλντέρας|Caldera Classic', f'Oia {END / 1000:.1f} km'), info(330, 'Αθηνιός|Athinios', '3.9 km · 7.4 %'), alt(TOP, 'Καλντέρα|Caldera Rim', 289), town(FIR - 480, 'Φηρά|Fira'), town(FRO - 60, 'Φηροστεφάνι|Firostefani'), town(IME - 160, 'Ημεροβίγλι|Imerovigli'), alt(IME + 60, 'Ημεροβίγλι|Imerovigli', 294), info(14300, 'Οία|Oia', '5.3 km'), town(FIK - 120, 'Φοινικιά|Finikia'), town(FIK + 260, 'Οία|Oia'), info(FIN - 420, 'Ηλιοβασίλεμα|Sunset', '0.4 km')]
    P = S['place']; side = I.uphill('santorini', .4); up = lambda m: side(m) or 'right'
    Q = line('santorini'); T = 19620 / 19570   # (the built road is 50 m shorter than its track: metres → track points)
    def spot(m, l): i = min(len(Q) - 2, max(1, round(m * T / 10))); e, n = (Q[i + 1][1] - Q[i - 1][1]) * 89600, (Q[i + 1][0] - Q[i - 1][0]) * 110950; d = math.hypot(e, n); return Q[i][0] - e / d * l / 110950, Q[i][1] + n / d * l / 89600
    # ---- Athinios: the quay's apron, its ticket office and cafe on the right, the ferry stern to the quay on the left, its ramp down, another out on the caldera
    P += [put('gr_limani', 60, 'right', 23.5, roadYM=-.2, clearM=44, overRoad=True), pinned('gr_plio', *(round(v, 6) for v in spot(64, -14.5)), 248, yAbs=-.5), pinned('gr_plio', 36.3935, 25.4175, 250, yAbs=-.6), put('gr_simaia', 24, 'left', 7, roadYM=0), put('gr_simaia', TOP + 20, 'left', 9), put('gr_simaia', FIN - 30, 'right', 8)]
    P += [pinned('gr_kaiki', 36.38690, 25.42855, 60, yAbs=-.35), pinned('gr_kaiki', 36.38715, 25.42862, 85, yAbs=-.35), *(pinned('gr_kaiki', *(round(v, 6) for v in spot(m, -l)), b, yAbs=-.35) for m, l, b in ((92, 13, 20), (100, 12, 35)))]
    # ---- the white quarters. Where the land climbs left of the road they climb with it and look down on the rider; where it falls to the caldera
    #      they hang over the edge, their back doors to the road and their blue domes against the sea
    climb = [(9190, 15, 1, 6), (9330, 15, 0, -5), (9440, 14, 1, 0), (9800, 16, 0, 0), (10060, 15, 1, -4), (10180, 15, 0, 5), (10330, 14, 1, 0), (10440, 15, 0, -6), (10640, 15, 0, 0), (10760, 14, 1, 7), (10905, 15, 0, 0), (11150, 14, 1, -5), (11270, 15, 0, 4), (15050, 16, 1, 0), (8688, 15, 1, 0), (8632, 20, 1, 0), (8568, 22, 0, 0), (9727, 35, 0, 0)]
    hang = [(7480, 26), (8575, 46), (11700, 25), (11830, 26), (18680, 25), (18800, 25), (18925, 26), (19050, 25), (19170, 26)]
    P += [put('gr_geitoniab' if b else 'gr_geitonia', m, 'left', l, clearM=27 if m == 8632 else 17 if b else 21, rot=r, scale=round(.94 + .13 * ((m // 10) % 5) / 4, 3), **({'y': -1.7} if m == 8568 else {})) for m, l, b, r in climb]
    P += [put('gr_geitonia', 9785, 'right', 42, clearM=21, rot=180)]   # (below the upper road, facing the climb to the hairpin)
    P += [put('gr_kaldera', m, 'left', l, clearM=25, y=.8, rot=180 + (-6, 5, 0)[k % 3]) for k, (m, l) in enumerate(hang)]
    # ---- the finish: Oia climbing the last ridge straight ahead, two windmills beside it against the sunset
    ahead = lambda al, lat: (round(36.461779 + (math.cos(A) * al - math.sin(A) * lat) / 110950, 6), round(25.37627 + (math.sin(A) * al + math.cos(A) * lat) / 89600, 6)); A = math.radians(245)
    P += [pinned('gr_oia', *ahead(29, -13), 65, clearM=34, y=-2.5), pinned('gr_geitoniab', *ahead(3, -24), 88, clearM=17, y=-1), pinned('gr_mylos', *ahead(66, 17), 50, clearM=10, scale=1.25), pinned('gr_mylos', *ahead(104, 30), 60, clearM=10, scale=1.15)]
    new = [spot(q['atM'], -q['lateralM'] - 6) for q in P if 'atM' in q and q['asset'] in ('gr_geitonia', 'gr_geitoniab', 'gr_kaldera')]
    new += [ahead(52, -15), spot(FIR + 40, -24)]; kept = []   # (a mapped church stands where no quarter does, and not two big ones side by side)
    for q in CH[1]:
        if all(math.hypot((q['lat'] - a) * 110950, (q['lon'] - b) * 89600) > 32 for a, b in new + [(c['lat'], c['lon']) for c in kept]): kept.append(q)
    P += kept
    P += [put('gr_ekklisia', m, sd, l, clearM=14, rot=r) for m, sd, l, r in ((FIR + 40, 'left', 24, 0), (IME - 20, 'right', 24, 0), (FIN - 180, 'left', 25, 0))] + [put('gr_ekklisiab', m, sd, l, clearM=8, unlessBuilt=6) for m, sd, l in ((2520, 'right', 13), (TOP + 60, 'left', 16), (5440, 'left', 12.5), (6700, 'left', 16), (12120, 'left', 17), (14560, 'left', 15), (15410, 'right', 13), (16500, 'right', 14), (17800, 'left', 15))]
    P += [put('gr_kampana', m, sd, 13, clearM=5, unlessBuilt=4) for m, sd in ((FRO + 40, 'right'), (FIK + 30, 'left'))] + [put('gr_mylos', m, sd, l, clearM=9, unlessBuilt=u, rot=r) for m, sd, l, r, u in ((5800, 'right', 26, 0, 6), (7020, 'left', 24, 0, 6), (12900, 'right', 24, 10, 6), (FIK + 480, 'right', 24, 0, 6), (FIN - 140, 'right', 19, 0, 0))]
    # ---- the wine country on the rim and below Oia: basket vines in strips behind lava walls, two cave wineries
    P += [put('gr_kanava', 4660, 'right', 27, clearM=24), put('gr_kanava', 6420, 'right', 27, clearM=24, rot=-8)]
    P += [put('gr_ampeli', m, sd, l, clearM=7, unlessBuilt=4, lean=True) for a, b, sd, n in ((3540, 3720, 'right', 2), (3800, 3940, 'left', 2), (3960, 4060, 'right', 2), (4430, 4600, 'right', 2), (4860, 5000, 'left', 1), (5660, 5760, 'right', 2), (5900, 6080, 'right', 2), (6180, 6380, 'left', 1), (6520, 6660, 'right', 1), (6840, 6970, 'left', 2), (7150, 7290, 'right', 1), (12520, 12620, 'left', 2), (14360, 14500, 'right', 2), (17560, 17700, 'right', 1), (18060, 18340, 'right', 1)) for m in every(a, b, 14) for l in (13, 21)[:n]]
    P += [put('gr_pezoula', m, 'left', l, unlessBuilt=3, rot=r) for m, l, r in ((11990, 11, 180), *((m, 10.5 + (m // 14) % 3 * 1.3, (0, 5, -4)[(m // 14) % 3]) for a, b in ((12700, 12780), (12990, 13090), (13820, 13940), (15210, 15280), (15800, 15900), (16180, 16280), (16620, 16700), (17040, 17110), (17420, 17500)) for m in every(a, b, 14)))]
    # ---- things at the road: cafe terraces, garden gates, jars, shrines, hired quads at the views, donkeys, white walls
    P += [put('gr_taverna', m, sd, 11, clearM=6, unlessBuilt=3) for m, sd in ((FIR - 60, 'right'), (FRO + 80, 'right'), (IME + 60, 'left'), (FIK + 120, 'right'), (FIN - 260, 'right'))] + [put('gr_bougainvillea', m, sd, 8, unlessBuilt=2) for m, sd in ((FIR - 130, 'left'), (FIR + 150, 'right'), (FRO - 20, 'right'), (9390, 'left'), (IME - 80, 'right'), (IME + 110, 'left'), (FIK + 40, 'right'), (FIK + 320, 'right'), (FIN - 330, 'right'))]
    P += [put('gr_pithoi', m, sd, 7.2, unlessBuilt=1.5) for m, sd in ((FIR - 110, 'right'), (FIR + 130, 'left'), (FRO + 100, 'right'), (IME + 20, 'left'), (FIK + 200, 'left'), (FIN - 100, 'left'))] + [put('gr_proskynitari', m, up(m), 6.8, unlessBuilt=2) for m in (560, 1620, 2840, 7600, 11900, 13200, 14800, 16900)]
    P += [put('gr_gourounes', m, sd, 6.6, rot=180, unlessBuilt=2) for m, sd in ((2910, 'right'), (3420, 'left'), (5390, 'left'), (12070, 'left'), (14520, 'left'), (18580, 'left'))] + [put('gr_kantina', m, sd, 7.6, rot=r, unlessBuilt=3) for m, sd, r in ((12160, 'left', 0), (14660, 'left', 0))]
    P += [put('gr_gaidouri', m, sd, 12, clearM=4, unlessBuilt=4) for m, sd in ((FIR + 300, 'left'), (14600, 'right'), (FIN - 700, 'right'))] + [put('gr_toichos', round(m, 1), sd, 6.2, facing='along', rot=90, unlessBuilt=3) for a, b, sd in ((7420, 7540, 'left'), (FIR + 160, FIR + 300, 'left'), (9150, 9480, 'left'), (FRO - 180, FRO, 'left'), (10040, 10220, 'left'), (10300, 10470, 'left'), (10610, 10930, 'left'), (IME + 100, IME + 420, 'left'), (11640, 11880, 'left'), (FIK + 60, FIN - 340, 'left'), (FIN - 240, FIN - 60, 'left')) for m in every(a, b, 6)]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (250, 262, 274, TOP + 110, TOP + 122, 4880, 5900, 6350, 7100, 7900, FIR - 300, FIR - 200, FRO - 300, IME - 200, 12500, 14400, 17000, FIK - 60)])
    S['farLand'] = None; S.pop('farLand')
    S['life'].update(eagles=2, ravens=3, movers=[{'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails on the caldera', 'center': {'atM': 12100, 'side': -1, 'lateralM': 900}, 'count': 4, 'r': [150, 500], 'when': 'day'}, {'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails off Athinios', 'center': {'atM': 1700, 'side': -1, 'lateralM': 700}, 'count': 3, 'r': [120, 350], 'when': 'day'}])
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 268, 'side': 'left', 'pushM': 8, 'liftM': 12, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 5, 'clear': {'fromDeg': -50, 'toDeg': 50, 'rM': 160, 'dipDeg': 4, 'buildM': 90, 'nearDeg': [-40, 40]}}
    S['preview'] = {'positionM': IME + 400, 'camera': 'chase'}
    from santorini import dress; return dress(S, {'END': END, 'FIN': FIN})      # [santorini treatment, 25 Dec 2026] tools/santorini/


# ====================================================================================== Meteora
def crags(rid, box, n, gap=115, road=72, skip=()):
    """Bare pillars where the survey's own rock tops are: local heights that stand highest over their surroundings."""
    P = line(rid); k = math.cos(math.radians(P[0][0])) * 111320; s, w, t, e = box; C = []; st = 25
    ny, nx = int((t - s) * 110950 / st), int((e - w) * k / st); H = [[ground(s + j * st / 110950, w + i * st / k) for i in range(nx)] for j in range(ny)]
    for j in range(7, ny - 7):
        for i in range(7, nx - 7):
            h = H[j][i]
            if h < max(H[j + a][i + b] for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
            m = sum(H[j + a][i + b] for a in (-6, 0, 6) for b in (-6, 0, 6)) / 9
            if h - m > 13: C.append((h - m, h, s + j * st / 110950, w + i * st / k))
    C.sort(reverse=True); out = []
    d = lambda a, b: math.hypot((a[0] - b[0]) * 110950, (a[1] - b[1]) * k)
    for pr, h, la, lo in C:
        if any(d((la, lo), q[2:]) < gap for q in out) or any(d((la, lo), q) < g for q, g in skip) or min(d((la, lo), q) for q in P[::3]) < road: continue
        out.append((pr, h, la, lo))
        if len(out) >= n: break
    return out


# [polish, 18 Dec] the sizes (m, half the width, half the depth) and heights of the pillars' kit models, at scale 1
PILLARS = {'gr_rocka': (46, 33, 108), 'gr_rockb': (27, 24, 112), 'gr_rockc': (49, 24, 98), 'gr_rockd': (22, 18, 74), 'gr_rocke': (75, 28, 92), 'gr_mandilas': (37, 24, 64), 'gr_rousanou': (36, 18, 86), 'gr_nikolaos': (22, 19, 78)}
def pillar(LIE, P, log, asset, m, side, lat, sc=1., rot=0, dy=0., clear=None, keep=9):
    """A rock beside the road (lat: its middle): it stands on the lowest ground under its edge; left out, and said so, where it would come within `keep` m of any bend of the road."""
    g = 1 if side == 'right' else -1; hw, hd, H = PILLARS[asset]; t = math.radians(rot); L = LIE.L
    ring = [(u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)) for u in (-hw * sc, -hw * sc / 2, 0, hw * sc / 2, hw * sc) for v in (-hd * sc, 0, hd * sc)]; spots = [LIE.spot(m, g * (lat + v), u) for u, v in ring]; k = math.cos(math.radians(L[0][0])) * 111320
    gap = min(math.hypot((a - q[0]) * 111320, (b - q[1]) * k) for a, b in spots for q in L); low = min(ground(a, b) for a, b in spots); y = low - 2 * sc + dy - ground(*LIE.spot(m, 0)); top = y + H * sc
    if gap < keep: log.append(f'{asset} {m} {side} {lat}: only {gap:.0f} m from the road, left out'); return
    log.append(f'{asset} {m} {side}: {top:.0f} m over the road at {lat} m'); P.append(put(asset, m, side, lat, roadYM=round(y, 1), clearM=clear or round(min(hw, hd) * sc + 3), rot=rot, scale=sc)); return top


def meteora():
    END = (len(line('meteora')) - 1) * 10; FIN = 60; R = random.Random(92); N = lambda la, lo: near('meteora', la, lo)[0]
    KAS, NIK, MEG, VAR, ROU, TRI, DOWN = N(39.7121, 21.6178), N(39.7235, 21.6247), N(39.7263, 21.6260), N(39.7250, 21.6299), N(39.7230, 21.6325), N(39.7165, 21.6412), 11000
    S = base('meteora', 'Meteora', 'Thessaly, Greece',
             'Two laps beneath the hanging monasteries. Out of Kalambaka through Kastraki, in among the pillars, and up past Saint Nicholas, Varlaam and Roussanou on their rocks to the high road, the Thessalian plain white with mist below. Round under Holy Trinity and down the long bends to the town square. An October morning.', 9202,
             ['models/ellada/meteora.json', 'models/italia/kit.json'])
    LIE = Lie('meteora'); CH = churches('meteora', 200, 'gr_xoklisi', 'gr_naos', skip=[(*LIE.spot(4905, 40), 60)])
    S['osm'].update(corridorM=1300); S['places'].update(buildingsM=200, trimM=5.4, none=CH[0] + [[39.7263, 21.6260, 90], [39.7250, 21.6299, 70], [39.7230, 21.6325, 50], [39.7235, 21.6247, 40], [39.7127, 21.6368, 70], [39.7094, 21.6397, 90]])
    S['terrainBuild'].update(padM=8000, lakes=True)
    S['sound'] = {'note': 'a monastery bell a long way up, doves, swifts round the pillars; the plateia in Kalambaka', 'base': {'woods': .35, 'open': .25}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 27, 'az': 128}, 'windowM': 6000, 'tune': {'exposure': 1.08, 'top': '#4f8fd2', 'horizon': '#efe3d6', 'sun': '#ffe6bd', 'hemiSky': '#f4eef0', 'hemiGround': '#a89c88', 'hemiI': 1.25}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .16, 'lift': .02, 'sun': 1.14, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#c0a963', 'meadow': '#cbb26e', 'forestFloor': '#9a8452', 'rock': '#aa9d8c', 'cliff': '#a39584', 'cutRock': '#ad9f8c', 'scree': '#a89f8e', 'forest': '#80794a', 'canopy': '#636d3c', 'shrub': '#8f884e', 'water': '#5f8a8c', 'shallowWater': '#8aa8a0', 'hay': '#b8ac6a', 'farmland': '#a8a864', 'village': '#a59a86', 'villageAmount': .65, 'farTint': '#a9b4c0', 'farTintAmount': .36, 'turfNeutral': 1}
    S['vegetation'] = med_vegetation([{'maxM': 330, 'mix': {'roverella': .34, 'leccio': .22, 'platane': .2, 'cipresso': .12, 'ash': .12}, 'wet': {'platane': .8, 'ash': .2}}, {'mix': {'roverella': .56, 'leccio': .24, 'fieldmaple': .2}}], {'platane': .4, 'cipresso': .22, 'olivo': .16, 'leccio': .22}, {k: [['erbasecca', .88], ['pratino', 1]] for k in GRASS}, ['erbasecca', 'erbasecca', 'pratino', 'erbasecca'], {'roverella': .6, 'leccio': .25, 'fieldmaple': .15}, forestDensity=.36, offRoad=True, treeScale=[.6, .95], vergeDensity=.5, coverBoost=1.25)
    Z = S['vegetation']['zones']; Z['crowns'] = {**ITA_CROWNS, 'platane': [6.6, 5.8], 'ash': [5, 4.6], 'fieldmaple': [4.5, 4]}; Z['dryBelowM'] = 0; Z['sinkM'], Z['maxSlope'] = 1.2, .8; Z['under'] = ['erbasecca', 'macchia', 'erbasecca', 'erbasecca']; Z['flowers'] = {k: ['erbasecca', 'erbasecca', 'malva', 'erbasecca'] for k in ('valley', 'subalpine', 'alpine', 'east', 'creek')}      # (October: straw, hardly a flower)
    # the ride's chapters: planes and oaks under the rocks, low evergreen oak on the climb, open turf on the high road, the gold oak wood of the way down, ash and plum orchards, cypress and olive before the town
    W = {'gorge': (2420, 4420), 'holm': (4420, 6560), 'oak': (7780, 9400), 'orchard': (9400, 11050), 'plain': (11050, 12300)}
    Z['stands'] = [{'fromM': W[k][0], 'toM': W[k][1], 'reachM': 60, 'share': 1, 'mix': mix} for k, mix in (('gorge', {'platane': .45, 'roverella': .3, 'leccio': .25}), ('holm', {'leccio': .7, 'cipresso': .3}), ('oak', {'roverella': .75, 'fieldmaple': .25}), ('orchard', {'ash': .6, 'platane': .4}), ('plain', {'cipresso': .5, 'olivo': .5}))]
    S['viewLanes'] = [{'fromM': 2200, 'toM': 7780, 'widthM': 24}]
    S['vegetation']['windows'].update(everyM=420, lengthM=260, reachM=520, downhillM=420, keep=.05, atLengthM=320, at=[KAS + 700, NIK, MEG + 100, VAR + 120, ROU, ROU + 600, 6600, TRI, 8300])
    suite(S, 'oak and holm oak on the slopes, planes along the stream, half of them turned; cypress at the monasteries', .3, .3, ['#b5a458', '#bca95e', '#a39a50', '#c2ad66'], .05)
    S['suite']['trees'].update(platane1='frassinoF', roverella1='castagnoF', ash0='frassinoF', fieldmaple0='frassinoF')
    S['vista'] = {'rock': {'ribs': .95, 'ledges': .35, 'scree': .1, 'cuts': .7}, 'meadow': {'mottle': .9}, 'forest': {'crowns': .9, 'boost': 1.4}, 'haze': {'strength': .1, 'rangeM': 16000, 'falloffM': 600, 'blue': .55}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 18, 'minM': 4500, 'maxM': 15000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 2600, 'fogFarM': 42000, 'airDensity': .00012, 'airFalloff': .0016}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Morning mist', 'clouds': 'In the cloud', 'rain': 'Autumn rain'}, 'bankBaseM': 250, 'bankTop': 110, 'bank': .8, 'bankIn': ['clear', 'clouds'], 'bankFadeM': 120, 'fogInM': 900, 'fogMinM': 900, 'bankSky': True, 'bankBurnM': 2200}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.22, 'warm': .1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 1300, surface='fresh', tone=1.16), w(1300, KAS + 500, pavedM=6.2, centre=.6), w(KAS + 500, DOWN, pavedM=6.4, centre=.8, patches=.25), w(DOWN, END, surface='fresh', tone=1.16)]}
    S['groundMesh'].update(easeM=[8, 30], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .6, 'color': '#b0a590'}
    S['verge']['markers']['climbs'] = [{'name': 'Meteora', 'fromM': 2400, 'toM': 6700}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 2400, 'toM': DOWN, 'dropM': 3.5, 'openAtBuildingsM': 14, 'footFlush': True, 'stones': ['#b0a590', '#a2977f', '#beb39c']}], culverts={'fromM': 1800, 'toM': DOWN, 'minDepthM': 3, 'maxCount': 16}, chevrons={'fromM': 2000, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 42, 'lateralM': 6.2, 'toM': KAS + 600}
    S['buildingKit'] = kit([{'preset': 'thessalia'}], reachM=4200)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.7, 'frontM': 26, 'reachM': 800, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 1280], [KAS - 320, KAS + 420], [12100, END]], 'forecourts': []}
    pave = lambda a, b, r, c='#b9ae9a', p='slab': {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p}
    S['paving'] = [pave(0, 700, 14), pave(700, 1000, 9), pave(END - 820, END - 170, 14), pave(END - 170, END, 30), pave(KAS - 120, KAS + 160, 11, '#b3a48a', 'sett')]
    scrub = []                                                                                                                        # head-high holm oak strewn over the open banks of the climb and the high road
    for sd, g in (('left', -1), ('right', 1)):
        run = None
        for m in range(2440, 7401, 20):
            ok = m < 7400 and (abs(LIE.rise(m, g * 13)) < 7.5 and abs(LIE.rise(m, g * 22)) < 14 or 3440 < m < 3700 or 4440 < m < 4700)
            if ok and run is None: run = m
            if not ok and run is not None: (scrub.append({**row(run, m, 9.5, sd, ('leccio0',), 18, gap=.12, scale=.36), 'latToM': 34}) if m - run >= 40 else None); run = None
    S['treeRows'] = [row(200, 640, 8, scale=.8), row(KAS - 260, KAS + 200, 7.8, 'left', scale=.8), row(12300, END - 700, 8.6, 'left', scale=.8), *scrub, {**row(W['oak'][0] + 60, W['oak'][1], 9.5, sp=('roverella0', 'roverella1', 'fieldmaple0'), e=12, scale=.8), 'latToM': 26}, *[{**row(a, b, 9, sd, ('fieldmaple0', 'fieldmaple1'), 6.5, scale=.42), 'rows': 5, 'rowM': 5.2} for a, b, sd in ((9440, 9640, 'right'), (9700, 9880, 'left'), (9960, 10160, 'right'), (10330, 10520, 'left'), (10640, 10820, 'right'), (10880, 11040, 'left'))], row(10180, 10330, 8.6, 'right', ('ash0', 'ash1'), 12, scale=.8), row(W['plain'][0], 11900, 8.8, 'left', ('cipresso0', 'cipresso1'), 9)]
    pad = lambda m, side, w, n: {'atM': m, 'side': side, 'widthM': w, 'lengthM': n, 'style': 'asphalt'}
    S['lookouts'] = [pad(3161, 'right', 9, 34), pad(4985, 'inland', 8, 30), pad(6680, 'right', 9, 48)]      # (the car parks the map has)
    S['raceDay'] = race(FIN, END, [(0, 120, 1.3, 3, .96, 'Kalambaka'), (120, 420, .7, 2, .88, 'Kalambaka'), (KAS - 80, KAS + 80, .4, 2, .8, 'Kastraki'), (MEG - 60, MEG + 80, .35, 2, .8, 'Great Meteoron'), (6560, 6760, .5, 2, .85, 'The high road'), (END - 620, END - 200, .7, 2, .9, 'Kalambaka'), (END - 200, END, 1.3, 3, .96, 'The plateia')], ['ΜΕΤΕΩΡΑ', 'METEORA ♥', 'ΚΑΛΑΜΠΑΚΑ', 'ΨΗΛΑ'], 92, [GR] * 4 + [LEFKO, ELIA], kom=[(6660, 'Meteora')], start=None)
    S['raceDay'].update(kmToGo=[], barriers=[{'fromM': 0, 'toM': 420}, {'fromM': END - 560, 'toM': END}]); S['raceDay']['labels'].update(finish='ΕΚΚΙΝΗΣΗ · ΤΕΡΜΑ')
    S['boards'] = [info(110, 'Γύρος των Μετεώρων|Meteora Loop', '2 laps · 13.6 km'), town(KAS - 330, 'Καστράκι|Kastraki'), info(KAS + 560, 'Μετέωρα|Meteora', '3.9 km · 6.6 %'), info(NIK - 110, 'Άγιος Νικόλαος|Saint Nicholas'), info(MEG + 30, 'Μεγάλο Μετέωρο|Great Meteoron'), info(VAR + 60, 'Βαρλαάμ|Varlaam'), info(ROU - 60, 'Ρουσάνου|Roussanou'), alt(6660, 'Μετέωρα|Meteora', 536), info(TRI - 60, 'Αγία Τριάδα|Holy Trinity'), info(TRI + 300, 'Άγιος Στέφανος|Saint Stephen'), town(12050, 'Καλαμπάκα|Kalambaka')]
    P = S['place']; log = []; rk = lambda *q, **o: pillar(LIE, P, log, *q, **o)
    M = {'megalo': (39.7263, 21.6260, 187, 625, 150), 'varlaam': (39.7250, 21.6299, 263, 580, 150), 'triada': (39.7147, 21.6377, 308, 592, 60), 'stefanos': (39.7094, 21.6397, 276, 612, 60)}
    for k, (la, lo, h, top, b) in M.items(): P.append(pinned(f'gr_{k}', la, lo, b, yAbs=top - h, clearM=10, scale={'triada': 2.2, 'varlaam': 2.1, 'megalo': 1.7, 'stefanos': 2.3}[k]))
    # ---- the pillars, one after another, close over the road: the map's own rocks at their metres, drawn in toward the road where it lets them
    for q in (('gr_rocka', 1180, 'right', 135, 1.15, 20), ('gr_rockc', 1500, 'right', 110, 1.1, 10), ('gr_rockb', 1800, 'left', 120, 1.1, 0), ('gr_rocka', 1962, 'right', 112, 1.0, 190), ('gr_rockd', 2190, 'right', 78, 1.5, 0), ('gr_rocka', 2560, 'left', 130, 1.25, 30), ('gr_rockc', 2300, 'left', 105, .95, 180),
              ('gr_mandilas', 2700, 'right', 40, .8, 0), ('gr_rocka', 2925, 'left', 62, .8, 0), ('gr_nikolaos', 3330, 'left', 50, 1.6, 0), ('gr_rocke', 3470, 'right', 58, .72, 0), ('gr_rocka', 3600, 'left', 70, .85, 120),
              ('gr_rockb', 3800, 'left', 50, .8, 90), ('gr_rockb', 3990, 'right', 48, .9, 200), ('gr_rockc', 4150, 'left', 46, .6, 0), ('gr_rocka', 4420, 'right', 78, 1.0, 60), ('gr_rousanou', 4880, 'left', 40, 1.5, 0), ('gr_rockb', 5120, 'left', 52, 1.0, 130), ('gr_rockc', 5260, 'right', 55, .7, 0),
              ('gr_rockb', 5860, 'left', 52, .75, 0), ('gr_rockb', 6075, 'right', 44, .9, 0), ('gr_rockc', 6290, 'right', 60, .95, 0), ('gr_rockd', 6480, 'right', 58, 1.45, 0), ('gr_rockb', 6830, 'right', 105, 1.15, 70), ('gr_rocka', 6930, 'left', 62, .62, 0), ('gr_rockb', 7120, 'right', 70, .95, 0),
              ('gr_rocka', 7640, 'right', 110, 1.0, 0), ('gr_rocke', 7930, 'left', 62, .6, 0), ('gr_rocka', 8640, 'left', 52, .5, 0), ('gr_rockc', 8960, 'right', 62, .8, 180)): rk(*q[:4], sc=q[4], rot=q[5], clear=52 if 'mandilas' in q[0] else None, dy={'gr_nikolaos': -18, 'gr_rousanou': -15}.get(q[0], 0))
    for a, b, to in ((2460, 2690, LIE.spot(2700, 30)), (2880, 3300, LIE.spot(3330, -44)), (3160, 3560, LIE.spot(4880, -40)), (4480, 4780, LIE.spot(4880, -40)), (5920, 6100, LIE.spot(4880, -40)), (5680, 5960, M['varlaam'][:2]), (6690, 7010, M['triada'][:2]), (7440, 7700, M['triada'][:2])): LIE.toward(a, b, to, 150)      # (the trees stand back from the way to each monastery)
    S['viewLanes'] += LIE.out
    for la, lo, a, sc, rot in ((39.7225, 21.6190, 'gr_rocke', 1.8, 15), (39.7219, 21.6172, 'gr_rocka', 2.1, 40), (39.7212, 21.6155, 'gr_rocke', 1.9, 320), (39.7187, 21.6224, 'gr_rocke', 1.8, 60), (39.7171, 21.6214, 'gr_rocka', 1.7, 0), (39.7196, 21.6246, 'gr_rocke', 1.7, 30)): P.append(pinned(a, la, lo, rot, yAbs=round(ground(la, lo) - 24 * sc, 1), clearM=14, scale=sc))      # behind Kastraki's roofs
    # ---- the rock wall over Kalambaka: what stands at the end of the finish street
    for la, lo, a, sc, rot in ((39.7092, 21.6232, 'gr_rockc', 1.75, 20), (39.7097, 21.6258, 'gr_rocke', 1.9, 10), (39.7094, 21.6283, 'gr_rockb', 2.0, 0), (39.7092, 21.6307, 'gr_rockc', 1.9, 190), (39.7089, 21.6338, 'gr_rocke', 1.7, 8), (39.7085, 21.6432, 'gr_rockc', 1.5, 170)): P.append(pinned(a, la, lo, rot, yAbs=round(ground(la, lo) - 22 * sc, 1), clearM=20, scale=sc))
    own = [LIE.spot(q['atM'], q['lateralM'] * (1 if q['side'] == 'right' else -1)) if 'atM' in q else (q['lat'], q['lon']) for q in P]
    for i, (pr, h, la, lo) in enumerate(crags('meteora', (39.7040, 21.6120, 39.7320, 21.6560), 16, 150, 120, skip=[(q, 130) for q in own])): a = ('gr_rocka', 'gr_rockb', 'gr_rockc')[i % 3]; P.append(pinned(a, round(la, 6), round(lo, 6), (i * 67) % 360, yAbs=round(h + 52 - PILLARS[a][2], 1), clearM=8))
    P += CH[1]
    # ---- the same rock at the road's edge: streaked faces in the cut banks, whalebacks in the turf
    busy = [(q['atM'], q['side'], 8 + (PILLARS[q['asset']][0] * q['scale'] if q['lateralM'] - PILLARS[q['asset']][1] * q['scale'] < 24 else 0)) for q in P if q.get('atM')] + [(v['atM'], {'inland': 'left'}.get(v['side'], 'right'), v['lengthM'] / 2) for v in S['lookouts']]
    room = lambda m, sd, r: not any(sd == t and abs(m - a) < c + r for a, t, c in busy)
    def add(asset, m, sd, l, r, front=5, y=-.6, **q):      # (it stands on the ground at its front: the hill runs up behind it)
        if room(m, sd, r) and LIE.apart(m, (l + 8) * (1 if sd == 'right' else -1), 20): P.append(put(asset, m, sd, l, clearM=q.pop('clearM', round(r * .7)), unlessBuilt=q.pop('unlessBuilt', 7), roadYM=round(min(LIE.rise(m + u, (l - front) * (1 if sd == 'right' else -1)) for u in (-8, 0, 8)) + y, 1), **q)); busy.append((m, sd, r)); return True
        log.append(f'no room: {asset} {m} {sd}')
    P.append(put('gr_skalia', 4872, 'right', 15.5, scale=.85, roadYM=round(LIE.rise(4872, 11) - .3, 1), clearM=12)); busy.append((4872, 'right', 18))
    for m, sd in ((2850, 'left'), (3030, 'left'), (3425, 'left'), (3555, 'left'), (3590, 'left'), (3630, 'left'), (3700, 'left'), (4590, 'right'), (3880, 'left'), (4060, 'left'), (4290, 'left'), (4650, 'right'), (4730, 'right'), (5285, 'right'), (5330, 'right'), (5560, 'right'), (5960, 'left'), (6130, 'left'), (6400, 'left'), (6600, 'left'), (6800, 'left'), (7010, 'left'), (8060, 'left'), (8190, 'left'), (8500, 'left'), (8760, 'left'), (9120, 'left')): add('gr_rockg', m, sd, 15.5, 15, rot=(0, 8, -8)[m // 10 % 3], scale=(.8, .95, .7)[m // 10 % 3])
    for m, sd in ((1241, 'right'), (2560, 'right'), (3110, 'left'), (3560, 'right'), (3745, 'right'), (4060, 'right'), (4345, 'right'), (5268, 'left'), (5380, 'left'), (6010, 'right'), (6900, 'right'), (7980, 'right'), (8380, 'right'), (8830, 'right'), (9700, 'left')): add('gr_rockf', m, sd, 14, 12, rot=(-8, 6, 0)[m // 10 % 3], scale=(1, .8, .9)[m // 10 % 3])
    # ---- car parks: coaches, stalls
    on = lambda asset, m, sd, l, **q: put(asset, m, sd, l, roadYM=.1, **q)
    P += [on('gr_pagkoi', m, sd, l, clearM=5) for m, sd, l in ((3168, 'right', 13.5), (4992, 'left', 12.5), (6666, 'right', 13.5))] + [on('gr_poulman', m, sd, l, facing='along', rot=r, clearM=3) for m, sd, l, r in ((6676, 'right', 8.6, 180), (12840, 'left', 8.6, 0))]
    P += [put('gr_xoklisi', m, sd, 15, clearM=7, unlessBuilt=6) for m, sd in ((KAS + 420, 'right'), (9900, 'left'))] + [put('gr_dichty', MEG + 50, 'left', 9, clearM=3)] + [put('gr_proskynitari', m, sd, 6.8, unlessBuilt=2) for m, sd in ((900, 'right'), (KAS + 300, 'left'), (NIK + 60, 'right'), (5700, 'right'), (TRI + 80, 'left'), (10300, 'right'), (11600, 'left'))]
    # ---- the towns: Kalambaka's streets in and out, the square at the line, Kastraki
    H = {'x': ('gr_xenodochio', 12.2, 12), 's': ('gr_spititown', 10.8, 8), 'm': ('gr_magazia', 11, 13)}; used = []
    def houses(a, sd, order, gap=.6):
        m = a
        for c in order:
            if c == ' ': m += 11; continue
            n, l, hw = H[c]; hw = {'x': 10.6, 's': 6.2, 'm': 11.6}[c]; P.append(put(n, round(m + hw), sd, l, roadYM=.12, clearM=hw + 3)); m += 2 * hw + gap
        used.append((a, m, sd))
    houses(END - 560, 'right', 'smxm xmsx'); houses(END - 560, 'left', 'mxs xms'); houses(END - 236, 'right', 'xsms x'); houses(END - 330, 'left', 'smsx sm'); houses(END - 78, 'right', 'sm'); houses(END - 60, 'left', 'sm'); houses(660, 'left', 'smsx sm'); houses(680, 'right', 'xsms s'); houses(KAS - 60, 'right', 'sm s'); houses(KAS + 60, 'left', 'sms'); houses(12640, 'left', 'x sx'); houses(12690, 'right', 'smx s'); houses(2468, 'left', 'sxs'); houses(12900, 'right', 'xs x')
    P += [on('gr_plateia', END - 88, 'left', 24, clearM=26), put('gr_xenodochio', 12800, 'right', 62, clearM=75, scale=1.35), put('gr_xenodochio', 12590, 'right', 40, clearM=40, scale=1.2)]
    P += [put('gr_taverna', m, sd, 11, clearM=6, unlessBuilt=3) for m, sd in ((150, 'right'), (330, 'left'), (KAS - 90, 'right'), (KAS + 30, 'left'))] + [on('gr_taverna', END - 64, 'left', 12)] + [put('gr_simaia', m, sd, 8, unlessBuilt=2) for m, sd in ((30, 'right'), (6708, 'right'), (END - 112, 'left'))] + [put('gr_pithoi', m, sd, 7.2, unlessBuilt=1.5) for m, sd in ((100, 'left'), (240, 'right'), (KAS, 'left'))]
    # ---- the fields below the wood: olives (the plum orchards are planted as tree rows, above)
    P += [put('gr_elies', m, sd, l, clearM=13, unlessBuilt=11) for m, sd, l in ((11260, 'right', 22), (11420, 'left', 24), (11700, 'left', 24), (11860, 'right', 22))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (460, 520, 1050, KAS - 200, KAS + 190, VAR + 20, 12400)]) + [on(R.choice(CARS), m, sd, l, rot=R.choice((0, 180)), clearM=2) for m, sd, l in ((3150.4, 'right', 9.4), (3155.6, 'right', 9.4), (4976, 'left', 7.4), (6693.6, 'right', 9.4), (6698.8, 'right', 9.4))]
    S['placeLodM'] = [150, 320]      # (the rocks have two levels: the far one from 320 m)
    if os.environ.get('POLISH_LOG'): print('\n'.join(log))
    S['life'].update(eagles=6, ravens=6)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 30, 'bearingDeg': 12, 'side': 'left', 'pushM': 8, 'liftM': 14, 'pitchDeg': 9, 'arcM': 8, 'arcUpM': 5}
    S.pop('roadStub', None); S['preview'] = {'positionM': ROU - 200, 'camera': 'chase'}
    # [meteora treatment, 25 Dec 2026] towers cut anew, sunrise over the mist, the rock gate, the square: tools/meteora/, on top of the scene above
    import meteora as own
    return own.dress(S, dict(END=END, FIN=FIN, put=put, pinned=pinned, row=row, R=random.Random(921), KAS=KAS))


# ====================================================================================== Mount Olympus
class Lie:
    """How the ground lies beside a route: heights over the road, spots by metre and side, and ground kept free of trees (viewLanes points)."""
    def __init__(self, rid): self.L, self.out, self.seen = line(rid), [], set()
    def spot(self, m, lat, ahead=0):
        """lat metres to the right (negative: left) and `ahead` metres on from metre m."""
        L = self.L; i = min(len(L) - 3, max(2, int(m // 10))); (a, b, _), (c, d, _) = L[i - 2], L[i + 2]; la, lo, _ = L[i]; k = math.cos(math.radians(la)) * 111320; dx, dy = (d - b) * k, (c - a) * 111320; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
        return round(la + (dy * ahead - dx * lat) / 111320, 6), round(lo + (dx * ahead + dy * lat) / k, 6)
    def apart(self, m, lat, far=17):
        """Is that spot `far` metres from every other bend of the road?"""
        a, b = self.spot(m, lat); k = math.cos(math.radians(a)) * 111320; return all(abs(i * 10 - m) < 60 or math.hypot((q[1] - b) * k, (q[0] - a) * 111320) > far for i, q in enumerate(self.L))
    def toward(self, a, b, to, reach=190):
        """From every 30 m of the road a..b: free out to `reach` m in the direction of a far place (the summits)."""
        k = math.cos(math.radians(to[0]))
        for m in range(a, b + 1, 30):
            la, lo = self.spot(m, 0); dy, dx = to[0] - la, (to[1] - lo) * k; n = math.hypot(dx, dy)
            for d in range(18, reach, 20):
                q = (round(la + dy / n * d / 111320, 6), round(lo + dx / n * d / 111320 / k, 6)); g = (round(q[0] * 111320 / 15), round(q[1] * 85000 / 15))
                if g not in self.seen: self.seen.add(g); self.out.append({'lat': q[0], 'lon': q[1], 'widthM': 14})
    def rise(self, m, lat): return ground(*self.spot(m, lat)) - ground(*self.spot(m, 0))
    def glade(self, m, lat, r, ahead=0, grid=0):
        q = self.spot(m, lat, ahead)
        if grid:
            g = (round(q[0] * 111320 / grid), round(q[1] * 85000 / grid))
            if g in self.seen: return
            self.seen.add(g)
        self.out.append({'lat': q[0], 'lon': q[1], 'widthM': r})
    def fan(self, a, b, side, reach=130):
        """From every 20 m of the road a..b: free out to `reach` m, 10 to 60 degrees to that side of the way."""
        for m in range(a, b + 1, 20):
            for t in (12, 27, 42, 58):
                for d in (18, 34, 52, 72, 94, reach - 12): self.glade(m, side * d * math.sin(math.radians(t)), 13, d * math.cos(math.radians(t)), grid=14)


def olympus():
    END = (len(line('olympus')) - 1) * 10; FIN = END - 60; R = random.Random(93); N = lambda la, lo: near('olympus', la, lo)[0]
    STA, HIGH, DIO = 9590, 13230, 15800                                  # (the refuge at Stavros and the old monastery where they really stand)
    # [polish, 18 Dec] the climb's woods, one after the other, each different from the last: what stands within 60 m of the road
    W = {'maquis': (720, 2650), 'olives': (2650, 3360), 'holm': (3360, 4300), 'oak': (4300, 5950), 'pine': (5950, 8050), 'open': (8050, 9420), 'beech': (9700, 11250), 'bosnian': (11250, 13600), 'fir': (13600, 15430), 'clearing': (15430, 16100), 'gorge': (16100, 17250), 'prionia': (17250, END)}
    LIE = Lie('olympus')
    S = base('olympus', 'Mount Olympus', 'Litochoro, Macedonia, Greece',
             'To the roof of the gods. From the stone streets of Litochoro the park road climbs the shoulder of Mount Olympus in long loops, the Aegean behind you, black pine then beech, then silver fir, and the pale summits of Mytikas and Stefani standing over the Enipeas gorge. Over the high bend at eleven hundred metres, down past the old monastery, and a last kick to Prionia, where the road stops and the path to Zeus begins.', 9303,
             ['models/ellada/olympos.json', 'models/italia/kit.json'])
    CH = churches('olympus', 230, 'gr_xoklisi', 'gr_naos'); S['osm'].update(corridorM=1300); S['places'].update(buildingsM=230, none=CH[0] + [[40.104242, 22.500584, 5], [40.104299, 22.500769, 5], [40.10434, 22.500962, 5], [40.104256, 22.50097, 5], [40.104494, 22.500791, 6]])
    S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'wind in black pines, the Enipeas a long way down, goat bells; shouting at Prionia', 'base': {'woods': .45, 'open': .3}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 40, 'az': 132}, 'windowM': 6000, 'tune': {'exposure': 1.12, 'hemiI': 1.25, 'top': '#3f80cf', 'horizon': '#dde8ee', 'sun': '#fff2dc'}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .08, 'warm': .14, 'lift': .015, 'sun': 1.12, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#8d944d', 'meadow': '#a39e5a', 'rock': '#b7b2a7', 'cliff': '#b0a99a', 'cutRock': '#a59c89', 'scree': '#d8d5cf', 'forestFloor': '#8d7a4d', 'forest': '#3f5c36', 'canopy': '#34502e', 'shrub': '#6f7f44', 'water': '#4f8f9a', 'shallowWater': '#7fb0ac', 'hay': '#b0a868', 'farmland': '#a0a45c', 'village': '#a59a86', 'villageAmount': .6, 'farTint': '#9ab0c6', 'farTintAmount': .3, 'alpineScree': 1.15, 'turfNeutral': .3}
    S['snowLineM'], S['treelineM'] = 2620, 1560   # (late May: the limestone bare below the tops, snow in the gullies)
    S['vegetation'] = med_vegetation([{'maxM': 520, 'mix': {'leccio': .34, 'roverella': .26, 'blackpine': .2, 'fieldmaple': .1, 'cipresso': .1}, 'wet': {'platane': .8, 'ash': .2}}, {'maxM': 900, 'mix': {'blackpine': .6, 'roverella': .2, 'beech': .2}, 'shady': {'beech': .5, 'blackpine': .5}}, {'maxM': 1500, 'mix': {'blackpine': .56, 'beech': .3, 'afir': .14}, 'shady': {'beech': .6, 'afir': .2, 'blackpine': .2}}, {'mix': {'blackpine': 1}}],
                                     {'platane': .4, 'leccio': .2, 'cipresso': .2, 'fieldmaple': .2}, GREEN, ['pratino', 'erbaverde', 'pratino', 'malva', 'erbasecca', 'erbaverde'], {'beech': .5, 'roverella': .3, 'leccio': .2}, forestDensity=.7, offRoad=True, vergeDensity=.85, treeScale=[.7, 1.0])
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': 24} for a, b in ((STA - 190, STA + 90), (W['bosnian'][0], W['bosnian'][1]))] + [{'fromM': W['maquis'][0], 'toM': W['olives'][1], 'widthM': 34}]
    Z = S['vegetation']['zones']; Z['dryBelowM'] = 0; Z['conifer'] = {'blackpine': .85, 'afir': .15}; Z['alpine'] = {'blackpine': 1}; Z['crowns'] = {**ITA_CROWNS, 'platane': [6.6, 5.8], 'ash': [5, 4.6], 'beech': [4.2, 3], 'fieldmaple': [4.5, 4]}
    S['vegetation']['windows'].update(everyM=520, lengthM=260, reachM=460, downhillM=320, keep=.06, atLengthM=300, at=[1500, 2300, 4000, 5100, 6983, 8800, STA, 11326, 12500, HIGH, 14300, DIO, 17181])
    Z['stands'] = [{'fromM': W[k][0], 'toM': W[k][1], 'reachM': 60, 'share': 1, 'mix': mix} for k, mix in (('maquis', {'leccio': .6, 'cipresso': .4}), ('olives', {'olivo': .8, 'cipresso': .2}), ('holm', {'leccio': 1}), ('oak', {'roverella': .66, 'fieldmaple': .34}), ('pine', {'blackpine': 1}), ('open', {'scots': 1}), ('beech', {'beech': 1}), ('bosnian', {'scots': .8, 'blackpine': .2}),
                   ('fir', {'afir': .85, 'beech': .15}), ('clearing', {'beech': .6, 'fieldmaple': .4}), ('gorge', {'beech': .5, 'platane': .25, 'ash': .25}), ('prionia', {'blackpine': .6, 'beech': .4}))]
    Z['crowns'] = {**Z['crowns'], 'scots': [3.4, 8], 'afir': [2.8, 4]}; Z['under'] = ['erbasecca', 'macchia', 'erbaverde', 'erbasecca']; Z['sinkM'], Z['maxSlope'] = 1.2, .75   # (no trunk hanging in the air on a cut bank)
    Z['flowers'] = {'valley': ['margherita', 'tarassaco', 'papavero', 'erbasecca'], 'subalpine': ['margherita', 'tarassaco', 'erbasecca'], 'alpine': ['margherita', 'tarassaco'], 'east': ['papavero', 'margherita', 'erbasecca'], 'creek': ['margherita', 'tarassaco']}
    Z['high'] = {'aboveM': 912, 'overM': 14, 'cover': ['erbasecca', 'pratino', 'erbasecca', 'erbaverde'], 'ground': '#8a7a48', 'cards': '#a39a5e'}      # (from Stavros up: beech leaves and needles on the ground, little grass)
    suite(S, 'maquis and wild olive above the town, holm oak, downy oak and maple, black pine, beech, pines on the bare limestone, silver fir, beech and plane in the gorge', .3, .32, ['#86994a', '#95a656', '#788e42', '#a2aa5c'], .08)
    S['suite']['trees'].update(scots0='furu', scots1='furu', afir0='alpspruce', afir1='alpspruce')
    S['vista'] = {'rock': {'ribs': 1, 'ledges': .7, 'scree': .7, 'cuts': .6}, 'snow': {'gullies': 1, 'ledges': .45, 'blanket': .5}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': 1.0, 'boost': 1.5}, 'haze': {'strength': .2, 'rangeM': 20000, 'falloffM': 1600, 'blue': .6}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 20, 'minM': 4500, 'maxM': 16000, 'spanM': 1300}}
    S['atmosphere'] = {'fogNearM': 6000, 'fogFarM': 80000, 'airDensity': .00009, 'airFalloff': .0012}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear May morning', 'clouds': 'Cloud on the summits', 'rain': 'Zeus’s weather'}}
    S['farLand'] = {'file': 'routes/scenes/olympus-far.json', 'nearM': 8000, 'holeM': 5000, 'visibilityM': 110000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.24, 'warm': .1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 700, surface='fresh', tone=1.16), w(700, HIGH, pavedM=6.4, centre=.8, patches=.2), w(HIGH, FIN - 200, pavedM=6, centre=.5, patches=.35), w(FIN - 200, END, pavedM=6, centre=0, edges=False)]}
    S['groundMesh'].update(easeM=[9, 34], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#b5ae9f'}
    S['verge']['markers']['climbs'] = [{'name': 'Mount Olympus', 'fromM': 900, 'toM': HIGH}]; S['verge']['debris'] = [{'fromM': 6500, 'toM': END - 400, 'density': .3}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 900, 'toM': HIGH, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}, {'fromM': HIGH, 'toM': FIN - 100, 'dropM': 4, 'openAtBuildingsM': 14, 'stones': ['#b5ae9f', '#a69f90', '#c2bbac']}], culverts={'fromM': 800, 'toM': END, 'minDepthM': 3, 'maxCount': 26}, chevrons={'fromM': 900, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 44, 'lateralM': 6.2, 'toM': 1500}
    S['buildingKit'] = kit([{'preset': 'olympos'}], reachM=4200)
    S['andenes'] = {'fromM': 0, 'toM': 900, 'widthM': 1.6, 'frontM': 26, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 700]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 500, 'reachM': 17, 'color': '#c9b48e', 'pattern': 'sett'}, {'fromM': FIN - 110, 'toM': END, 'reachM': 20, 'color': '#b8a684', 'pattern': 'plain'}]
    SEE = ((720, 900), (9180, 9340), (9540, 9860), (10900, 11180), (11960, 12060), (12380, 13640), (14180, 14340))    # (where the crest stands clear of the nearer ridges: the trees between keep back)
    def scat(k, sp, e, l0, l1, sc, b=0):
        """Trees strewn l0 to l1 m from the road along a wood, on the side or sides where the ground lies near the road's height (none on a cut bank, none in a view of the summits)."""
        out = []
        for sd, g in (('left', -1), ('right', 1)):
            run = None
            for m in range(W[k][0], W[k][1] - b + 1, 20):
                ok = m < W[k][1] - b and abs(LIE.rise(m, g * 13)) < 4.6 and abs(LIE.rise(m, g * 22)) < 8.5 and not any(u - 20 < m < v for u, v in SEE[1:])
                if ok and run is None: run = m
                if not ok and run is not None: (out.append({**row(run, m, l0, sd, sp, e, gap=.05, scale=sc), 'latToM': l1}) if m - run >= 40 else None); run = None
        return out
    S['treeRows'] = [row(264, 330, 8.4, 'left', e=13, scale=.75), row(420, 560, 8, 'right', e=13, scale=.7)]
    S['treeRows'] += scat('maquis', ('leccio0', 'olivo0', 'leccio1', 'olivo1'), 6.5, 10, 38, .38) + scat('maquis', ('cipresso0', 'cipresso1', 'leccio0'), 38, 11, 34, .85)       # (the maquis: clipped holm oak and wild olive, head high, a cypress standing up out of it)
    S['treeRows'] += scat('olives', ('olivo0', 'olivo1'), 7.5, 12, 36, .95)
    S['treeRows'] += scat('beech', ('beech0',), 12, 11, 28, .95) + scat('fir', ('afir0',), 6, 9.5, 26, .9) + scat('bosnian', ('scots0', 'scots1'), 24, 11, 30, .85) + scat('prionia', ('blackpine0',), 18, 11, 24, .9, b=180)
    for a, b in SEE[1:]: LIE.toward(a, b, (40.0862, 22.3600))
    for m in range(W['oak'][0] + 70, W['oak'][1] - 60, 125): LIE.glade(m, (-1, 1)[m // 125 % 2] * 24, 21)                                                                        # the oak wood's sunlit glades, left and right in turn
    for m in range(W['open'][0] + 40, W['open'][1], 95): LIE.glade(m, (-1, 1)[m // 95 % 2] * 25, 23)                                                                             # the pines stand apart over dry grass
    for m in range(W['gorge'][0] + 60, W['gorge'][1], 170): LIE.glade(m, (-1, 1)[m // 170 % 2] * 22, 17)
    for a, b, sd in ((1830, 1960, 1), (2980, 3130, -1), (3480, 3620, -1), (4780, 4860, -1), (4940, 5080, -1), (6940, 7050, -1), (7880, 7960, 1), (8720, 8860, -1), (STA - 130, STA - 20, -1), (10330, 10480, -1), (11290, 11420, -1), (12380, 12560, -1), (13080, 13240, -1), (14160, 14330, -1), (DIO - 190, DIO + 50, -1), (17130, 17260, -1)): LIE.fan(a, b, sd)      # over the gorge
    LIE.glade(DIO, -78, 44); S['viewLanes'] += LIE.out
    # the Enipeas: out of its gorge under the town's bridge, and again beside the last kilometres
    S['streams'] = [q for q in river('olympus', ['Ενιπέας'], 8, reach=420, belowRoadM=6, color='#7fb0b4') if q['path'][-1][1] > 22.49] + river('olympus', ['Ενιπέας'], 7, reach=170, belowRoadM=5, color='#7fb0b4')
    S['bridges'] = [{'fromM': 572, 'toM': 624, 'name': 'Γέφυρα Ενιπέα'}]; S['bridgeColors'] = {'structure': '#b9ad96', 'rail': '#c9bfa8'}
    S['sites'] = [{'name': 'Agios Dionysios', 'lat': LIE.spot(DIO, -78)[0], 'lon': LIE.spot(DIO, -78)[1], 'widthM': 62, 'lengthM': 56, 'angle': 0, 'levelM': round(ground(*LIE.spot(DIO, -78)) + .5, 1)}]
    pad = lambda m, side, w, n: {'atM': m, 'side': 'right' if side == 'right' else 'inland', 'widthM': w, 'lengthM': n, 'style': 'asphalt'}
    S['lookouts'] = [pad(6990, 'left', 7, 20), pad(13493, 'right', 13, 46)]
    S['raceDay'] = race(FIN, END, [(0, 240, .7, 2, .8, 'Litochoro'), (STA - 90, STA + 70, .5, 2, .85, 'Stavros'), (HIGH - 160, HIGH + 60, .5, 2, .88, 'The high bend'), (FIN - 2300, FIN - 1200, .35, 2, .88, 'The last wall'), (FIN - 1200, FIN - 420, .6, 2, .92, 'The last kilometre'), (FIN - 420, FIN - 130, 1.0, 3, .95, 'Prionia'), (FIN - 130, END, 1.3, 3, .97, 'Finish')], ['ΟΛΥΜΠΟΣ', 'ΔΙΑΣ', 'ZEUS ♥', 'ΜΥΤΙΚΑΣ', 'ΟΙ ΘΕΟΙ ΒΛΕΠΟΥΝ'], 93, [GR] * 4 + [LEFKO, ['h', '#f4f5f0', '#8fb0d0']], kom=[(HIGH, 'Mount Olympus')])
    S['boards'] = [info(60, 'Ανάβαση των Θεών|Climb of the Gods', f'Prionia {END / 1000:.1f} km'), town(90, 'Λιτόχωρο|Litochoro'), info(900, 'Εθνικός Δρυμός Ολύμπου|Olympus National Park', '12.6 km · 6.6 %'), info(STA - 80, 'Σταυρός|Stavros', '930 m'), info(9000, 'Μύτικας|Mytikas', '2,918 m'), alt(HIGH, 'Όλυμπος|Olympus', 1134), info(DIO - 210, 'Άγιος Διονύσιος|Saint Dionysios'), info(FIN - 900, 'Πριόνια|Prionia', '0.9 km')]
    P = S['place']; P += CH[1]; side = I.uphill('olympus', .5); up = lambda m: side(m) or 'right'
    dn = lambda m: {'right': 'left', 'left': 'right'}[up(m)]; on = lambda asset, m, sd, l, **q: put(asset, m, sd, l, roadYM=.1, **q)
    # ---- Litochoro: stone and timber houses shoulder to shoulder on both sides of the street, their balconies over the sidewalk
    for m, sd, b in ((284, 'right', 1), (299, 'right', 0), (74, 'left', 0), (88, 'left', 1), (103, 'left', 0), (118, 'left', 1), (146, 'left', 0), (162, 'left', 1), (178, 'left', 0), (70, 'right', 1), (85, 'right', 0), (112, 'right', 0), (128, 'right', 1), (144, 'right', 0), (170, 'right', 1), (186, 'right', 0), (204, 'right', 1), (222, 'right', 0), (250, 'right', 1), (266, 'right', 0), (350, 'right', 1), (366, 'right', 0), (392, 'right', 1), (384, 'left', 0), (400, 'left', 1), (416, 'left', 0)):
        P.append(put('gr_archontikob' if b else 'gr_archontiko', m, sd, 10.4, roadYM=.1, clearM=10, rot=(0, 2, -2)[m % 3]))
    P += [put('gr_taverna', 132, 'left', 10.5, clearM=6), put('gr_taverna', 98, 'right', 11, clearM=6), put('gr_taverna', 296, 'left', 11, clearM=8), put('gr_pigi', 316, 'left', 8, clearM=4), put('gr_pigi', 236, 'right', 8, clearM=4), put('gr_taverna', 320, 'right', 11, clearM=6)]
    P += [put('gr_pithoi', m, sd, 6.6) for m, sd in ((60, 'left'), (95, 'left'), (110, 'left'), (77, 'right'), (119, 'right'), (170, 'left'), (178, 'right'), (214, 'right'), (358, 'right'), (408, 'left'))]
    # ---- the open slopes over the town: olive plots, a fold with its goats
    P += [put('gr_pylon', 960, 'right', 0, facing='along', overRoad=True, clearM=5)] + [put('gr_elies', m, sd, 25, clearM=15, unlessBuilt=12, lean=True) for m, sd in ((690, 'right'), (800, 'left'), (1040, 'right'), (1420, 'left'))]
    P += [put('gr_mantri', 2400, 'right', 18, clearM=11)]
    # ---- the refuge at Stavros, the old monastery, the log house at the road's end with its mules
    P += [put('gr_katafygio', STA, 'right', 20, clearM=17), put('gr_monidion', DIO, 'left', 78, clearM=36, rot=-12), on('gr_prionia', FIN + 6, 'left', 14, clearM=15), put('gr_moularia', FIN - 44, 'left', 12, clearM=6), pinned('gr_koryfes', 40.0862, 22.3618, 72, yAbs=2400, clearM=1, scale=3)]
    # ---- the picnic places and lookouts the park has, at their metres
    P += [on('gr_ypostego', m, sd, l, clearM=10, rot=q) for m, sd, l, q in ((3629, 'left', 13.5, 0), (4717, 'right', 14, 8), (7900, 'right', 13, 0), (11500, 'right', 14, 0), (13343, 'left', 14, 0))] + [on('gr_ypostego', 6986, 'left', 14.5, clearM=10)]
    P += [put('gr_xoklisi', m, sd, l, clearM=8) for m, sd, l in ((1890, 'right', 15), (7010, 'left', 15), (12640, 'left', 16))] + [put('gr_pigi', m, sd, 8, clearM=5) for m, sd in ((3300, up(3300)), (9440, 'right'), (15713, 'right'), (FIN - 160, 'right'))]
    # ---- torrents off the white rock, at the gullies the road crosses
    P += [put('gr_rema', m, 'right', 10.5, clearM=10, unlessBuilt=7) for m in (13830, 15054, 16731, 17550)]
    busy = [(q['atM'], q['side'], q.get('clearM', 0)) for q in P if q.get('atM') and q.get('clearM', 0) >= 4] + [(v['atM'], {'inland': 'left'}.get(v['side'], 'right'), v['lengthM'] / 2) for v in S['lookouts']]
    room = lambda m, sd, r=9: not any(sd == t and abs(m - a) < c + r for a, t, c in busy)
    def add(asset, m, sd, l, c=6, **q):
        if room(m, sd): P.append(put(asset, m, sd, l, clearM=c, unlessBuilt=6, **q)); busy.append((m, sd, c)); return True
    # ---- where the road is cut into the mountain: limestone banks, two or three together
    # ([route QC, 20 Dec 2026] off: the hand-made limestone banks read as green-and-white striped ramps leaning out of the slope (km 6.3, 7.3);
    #  the shared crags (scene "rocks") stand on the cut banks now)
    n = 0
    for m in range(4760, 4760 if True else END - 420, 10):
        sd = 'right' if LIE.rise(m, 14) > LIE.rise(m, -14) else 'left'; g = 1 if sd == 'right' else -1
        if min(LIE.rise(q, g * 14) for q in (m - 6, m, m + 22)) < 4.6 or W['clearing'][0] < m < W['clearing'][1] or n > m - 10 or 6880 < m < 7060: continue
        for k in range(R.choice((1, 2, 2))):
            b = R.random() < .4; add('gr_asvestib' if b else 'gr_asvesti', m + 18 * k, sd, round(R.uniform(9.2, 9.9), 1), 5, y=-.35, rot=R.choice((-4, 0, 3)), scale=round(R.uniform(.82, 1.12), 2)) if room(m + 17 * k, sd, 4) and LIE.apart(m + 17 * k, g * 13, 21) and LIE.rise(m + 17 * k, g * 14) > 3.6 else None
        n = m + R.choice((150, 210, 290))
    # ---- the old fields: terrace walls along the road, under the olives and on into the holm oaks
    for a, k, sd in ((1180, 4, 'left'), (1980, 5, 'left'), (2700, 6, 'left'), (2860, 5, 'right'), (3150, 7, 'right'), (3430, 5, 'right'), (3760, 4, 'left'), (3990, 5, 'left'), (4330, 6, 'left')):
        P += [put('gr_xerolithia', a + 14.2 * i, sd, 7.4, clearM=4, lean=True, unlessBuilt=5) for i in range(k) if room(a + 14.2 * i, sd, 5)]
    # ---- what lies in the woods: boulders on the open slopes, fallen trunks under the beeches and firs, log stacks among the pines
    for a, b, e, asset, l0, l1 in ((1000, 3300, 88, 'gr_lithoi', 10.5, 19), (800, 3340, 58, 'gr_sparta', 9, 17), (3400, 5900, 130, 'gr_sparta', 9, 12), (3400, 5900, 210, 'gr_lithoi', 10.5, 16), (*W['open'], 120, 'gr_lithoi', 10.5, 18), (*W['bosnian'], 105, 'gr_lithoi', 10.5, 19), (*W['beech'], 190, 'gr_kormoi', 11, 16), (*W['fir'], 170, 'gr_kormoi', 11, 15), (*W['gorge'], 230, 'gr_lithoi', 10.5, 16), (6100, 8000, 330, 'gr_xyla', 10, 12), (17300, FIN - 500, 260, 'gr_xyla', 10, 12)):
        for m in range(a + 60, b - 20, e): q = m + R.randrange(-20, 21, 5); sd = min(('left', 'right'), key=lambda t: abs(LIE.rise(q, 14 if t == 'right' else -14))); l = round(R.uniform(l0, l1), 1); g = 1 if sd == 'right' else -1; abs(LIE.rise(q, g * l)) < 3.4 and LIE.apart(q, g * l) and add(asset, q, sd, l, 5, rot=R.randrange(-30, 31, 10) + R.choice((0, 180)) * (asset != 'gr_xyla'), lean=True, scale=round(R.uniform(.85, 1.3), 2) if asset in ('gr_lithoi', 'gr_sparta') else 1)
    for m, sd, l in ((1760, 'left', 12), (3050, 'left', 11), (2436, 'right', 13), (2370, 'right', 14), (5300, dn(5300), 12), (12700, 'left', 13), (12950, 'left', 12), ): add('gr_agriogida', m, sd, l, 5)
    P += [put('gr_simaia', m, sd, 8, unlessBuilt=2) for m, sd in ((24, 'right'), (STA - 26, 'right'), (FIN - 16, 'left'))] + [put('gr_proskynitari', m, up(m), 6.8, unlessBuilt=2) for m in (1400, 2801, 5100, 6950, 10200, 14063, 16052)]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (440, 470, 640, 652, STA - 60, STA - 48, DIO - 30, DIO - 18, FIN - 260, FIN - 248, FIN - 236, FIN - 180)]) + [on(R.choice(CARS), m, sd, l, rot=R.choice((0, 180)), clearM=2) for m, sd, l in ((6985, 'left', 7.6), (13480, 'right', 12.6), (13490.4, 'right', 12.6), (13505, 'right', 12.6))]
    S['life'].update(eagles=6, ravens=6)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 330, 'side': 'left', 'pushM': 8, 'liftM': 13, 'pitchDeg': 0, 'arcM': 8, 'arcUpM': 5, 'clear': {'fromDeg': 130, 'toDeg': 260, 'rM': 130, 'dipDeg': 2}}
    S['preview'] = {'positionM': 8800, 'camera': 'chase'}; return S


# ====================================================================================== Athens
def athens():
    L = line('athens'); END = (len(L) - 1) * 10; N = lambda la, lo: near('athens', la, lo)[0]; MOUTH = N(37.96922, 23.74035); FIN = END - 50; R = random.Random(94)
    TOM, NEA, RAF, PIK, PAL, STV, AGP, CHO, AMP, HIL, IRO = N(38.1181, 23.9784), N(38.0870, 23.9760), N(38.0215, 23.9823), 21700, N(38.0046, 23.8850), N(38.0110, 23.8390), N(38.0138, 23.8230), N(38.0015, 23.7885), N(37.9870, 23.7610), N(37.9760, 23.7500), N(37.9757, 23.7406)
    S = base('athens', 'Athens', 'Marathon to Athens, Greece',
             'The road the messenger ran, all forty-two kilometres. From the start at Marathon round the soldiers’ tomb, down the coast through olive groves to Rafina, then the long drag up between the hills to the pass at Stavros, and the fall into Athens: Mesogeion, the embassies, the palace guards, and through the marble gates of the Panathenaic Stadium. A gold November evening.', 9404,
             ['models/ellada/athina.json', 'models/ellada/attiki.json', 'models/italia/kit.json'])
    CH = churches('athens', 90, 'gr_ekklisiab', 'gr_naos', 120, [(37.96835, 23.74103, 130)]); S['osm'].update(corridorM=420, tileDeg=.01); S['places'].update(buildingsM=80, footprints=['osm', 'ms'], trimM=8.2, powerM=0, none=CH[0] + [[37.982229, 23.759846, 5], [37.982239, 23.7592, 5], [37.982223, 23.760551, 5], [37.96835, 23.74103, 130], [38.11815, 23.97850, 40]])
    S['sea'] = True; S['oceanSide'] = 'left'
    S['terrainBuild'].update(padM=5000, coastline='e', lakes=False, osmWater=False, levels=[[37.96922, 23.74035, 148, 262, 60, round(L[MOUTH // 10][2] - .25, 1)]], spotHeights=road_spots('athens', ((MOUTH - 200, END),)), spotReachM=40)
    S['sound'] = {'note': 'cicadas and sea wind on the coast; the city closed to cars; then sixty thousand on marble', 'base': {'woods': .15, 'open': .25}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 18, 'az': 238}, 'windowM': 5000, 'tune': {'exposure': 1.06, 'top': '#4f86cf', 'horizon': '#f6d9b4', 'sun': '#ffd296', 'hemiSky': '#f1e9e6', 'hemiGround': '#a89680', 'hemiI': 1.15}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .07, 'warm': .14, 'lift': .02, 'sun': 1.18, 'sky': 1.05}}
    S['palette'] = {**S['palette'], 'grass': '#a3a05c', 'meadow': '#b0a866', 'rock': '#bfb098', 'cliff': '#bfae92', 'cutRock': '#b8a688', 'scree': '#c9bca2', 'water': '#2f7090', 'shallowWater': '#5f9fa8', 'forest': '#6a7a42', 'canopy': '#5c6e3a', 'shrub': '#86884e', 'hay': '#bfae70', 'farmland': '#b3a266', 'village': '#b5aa98', 'villageAmount': .8, 'farTint': '#bda99c', 'farTintAmount': .36, 'turfNeutral': .4}
    S['vegetation'] = med_vegetation([{'mix': {'olivo': .34, 'pinodom': .3, 'cipresso': .16, 'leccio': .2}}], {'olivo': .26, 'pinodom': .22, 'cipresso': .18, 'platane': .14, 'palmizio': .1, 'leccio': .1}, GRASS, ['erbasecca', 'pratino', 'erbasecca', 'malva', 'rosmarino'], {'olivo': .6, 'leccio': .4}, forestDensity=.55, vergeDensity=.45, offRoad=True, offPaving=True)
    S['vegetation']['zones']['crowns'] = {**ITA_CROWNS, 'platane': [6.6, 5.8]}
    suite(S, 'olives, stone pines and cypress along the road, planes and bitter oranges in the streets', .28, .2, ['#a89c58', '#b5a864', '#98924e', '#8f9850'], .04)
    S['vista'] = {'rock': {'ribs': .3, 'ledges': .5, 'scree': .2, 'cuts': .3}, 'meadow': {'mottle': .8}, 'forest': {'crowns': .7, 'boost': 1.2}, 'haze': {'strength': .12, 'rangeM': 26000, 'falloffM': 1200, 'blue': .25}, 'ridgeInk': {'strength': .22, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 18, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 110000, 'airDensity': .00004, 'airFalloff': .0014}
    S['farLand'] = {'file': 'routes/scenes/athens-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 120000}      # (Penteli, Hymettus and Parnitha: the ride goes between them)
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold evening', 'clouds': 'Cloud over Hymettus', 'rain': 'November rain'}}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.16, 'warm': .08, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [w(0, TOM - 700), w(TOM - 700, TOM + 900, surface='worn', tone=1.22, pavedM=6.4), w(TOM + 900, AGP), w(AGP, MOUTH - 30, tone=1.12), w(MOUTH - 30, END, tone=.72, warm=.3, centre=0, edges=False)]}
    S['groundMesh'].update(fineRoad=True)
    S['verge']['markers']['climbs'] = [{'name': 'Stavros', 'fromM': 17300, 'toM': STV}]
    S['mountainRoad'].update(guardwalls=[{'fromM': NEA + 2000, 'toM': RAF + 4000, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14}], culverts={'fromM': 1000, 'toM': PAL, 'minDepthM': 3, 'maxCount': 14})
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 7.4, 'toM': PIK}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': STV - 1500, 'preset': 'attiki'}, {'fromM': STV - 1500, 'toM': AGP + 1500, 'preset': 'attiki', 'minFloors': {'n': 3, 'withinM': 90}, 'maxFloors': 6, 'shops': .7}, {'fromM': AGP + 1500, 'preset': 'athina'}], reachM=2600, detailReachM=320, lowKeepM=130)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2, 'frontM': 28, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[NEA - 600, NEA + 900], [PIK - 500, PIK + 500], [PAL - 700, PAL + 900], [STV - 1200, MOUTH - 40]], 'forecourts': []}
    pv = lambda a, b, r, c='#b5ab99', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, **o}
    S['paving'] = [pv(0, 220, 26, '#c9bfa8'), pv(TOM - 60, TOM + 60, 9), pv(STV, AMP, 12, '#b0a696'), pv(AMP, MOUTH - 120, 14, '#b5ab99'), pv(MOUTH - 120, MOUTH - 4, 46, '#d6ccb6'), pv(MOUTH - 4, END, 18, '#6a625c', 'plain')]
    S['treeRows'] = [row(230, 900, 9, sp=('olivo0', 'olivo1'), e=12), row(TOM + 900, NEA - 700, 9.4, 'left', ('pinodom0', 'cipresso0', 'olivo0'), 16), row(NEA + 1000, NEA + 2400, 9.4, sp=('pinodom0', 'olivo1'), e=16), row(13200, 15800, 9.4, sp=('pinodom0', 'pinodom1', 'cipresso1'), e=17), row(RAF + 600, PIK - 700, 9.4, sp=('olivo0', 'pinodom0', 'olivo1'), e=15), row(PIK + 700, PAL - 800, 9.4, 'left', ('cipresso0', 'olivo0'), 15),
                     row(STV + 200, AMP, 8.6, 'right', ('olivo0', 'platane0'), 14, scale=.75), row(AMP + 300, HIL - 130, 8.6, scale=.85), row(HIL - 110, IRO - 60, 10.5, scale=.42), row(IRO + 40, MOUTH - 130, 8.2, scale=.95)]
    S['viewLanes'] = [{'fromM': HIL - 150, 'toM': IRO - 40, 'widthM': 30}]      # (Vasilissis Sofias runs straight at the Acropolis: low bitter oranges, no canopy)
    S['raceDay'] = race(FIN, END, [(0, 240, .9, 2, .85, 'Marathon'), (TOM - 80, TOM + 80, .35, 2, .8, 'The Tomb'), (NEA - 80, NEA + 80, .35, 2, .8, 'Nea Makri'), (RAF - 70, RAF + 70, .3, 2, .8, 'Rafina'), (PAL - 70, PAL + 70, .3, 2, .8, 'Pallini'), (STV - 120, STV + 120, .5, 2, .85, 'Stavros'), (HIL - 100, HIL + 100, .4, 2, .85, 'Vasilissis Sofias'), (MOUTH - 420, MOUTH - 20, .9, 3, .93, 'Irodou Attikou'), (MOUTH + 6, FIN - 4, .5, 1, .97, 'The Stadium')], ['ΝΕΝΙΚΗΚΑΜΕΝ', '42,195', 'ΑΘΗΝΑ ♥', 'ΜΑΡΑΘΩΝΑΣ', 'ΦΕΙΔΙΠΠΙΔΗΣ', 'ΤΟ ΣΤΑΔΙΟ'], 94, [GR] * 4 + [LEFKO, ELIA], kom=[(STV - 20, 'Stavros')])
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 240}, {'fromM': MOUTH - 520, 'toM': MOUTH - 14}]
    S['boards'] = [info(60, 'Δρόμος του Αγγελιοφόρου|The Messenger’s Road', 'Athens 42.195 km'), info(TOM - 90, 'Τύμβος Μαραθώνος|Tomb of Marathon'), town(NEA - 620, 'Νέα Μάκρη|Nea Makri'), town(RAF - 300, 'Ραφήνα|Rafina'), town(PIK - 420, 'Πικέρμι|Pikermi'), info(21100, 'Ημιμαραθώνιος|Half way', '21.1 km'), town(PAL - 700, 'Παλλήνη|Pallini'), alt(STV - 10, 'Σταυρός|Stavros', 247), town(AGP - 300, 'Αγία Παρασκευή|Agia Paraskevi'), town(CHO, 'Χολαργός|Cholargos'), town(AMP - 200, 'Αθήνα|Athens'), info(HIL - 300, 'Κέντρο|Centre', 'Stadium 1.8 km'), info(MOUTH - 360, 'Παναθηναϊκό Στάδιο|Panathenaic Stadium')] + [info(m * 1000, f'{m}|km', side='left') for m in (5, 10, 15, 25, 30, 35, 40)]
    P = S['place']; lev = round(L[MOUTH // 10][2] + .02, 2)
    # (the Acropolis three times and Lycabettus twice their size, on purpose: life-size they are a few pixels at the end of the avenue)
    P += [pinned('gr_stadio', 37.96922, 23.74035, 328, yAbs=lev, clearM=4), pinned('gr_akropoli', 37.97155, 23.72620, 0, yAbs=round(ground(37.97155, 23.72670) + 62, 1), clearM=60, scale=3.3), pinned('gr_lykavittos', 37.98195, 23.74310, 190, yAbs=round(ground(37.98195, 23.74310) - 4, 1), clearM=40, scale=2.1), pinned('gr_tymvos', 38.11815, 23.97850, near('athens', 38.1181, 23.9784)[1] and 180, clearM=28)]
    P += CH[1]
    P += [put('gr_afetiria', 60, 'right', 22, clearM=16), put('gr_floga', 110, 'left', 12, clearM=6), put('gr_floga', MOUTH - 70, 'left', 19, clearM=6), put('gr_simaia', 24, 'left', 9), put('gr_simaia', 40, 'left', 9), put('gr_simaia', MOUTH - 46, 'right', 17), put('gr_simaia', MOUTH - 46, 'left', 17)]
    P += [put('gr_megaro', m, sd, 25, clearM=15) for m, sd in ((AMP + 900, 'left'), (HIL + 420, 'right'), (IRO - 520, 'left'), (IRO - 260, 'left'), (IRO + 160, 'left'), (IRO + 330, 'left'))] + [put('gr_evzonos', m, 'left', 7.4, unlessBuilt=1) for m in (IRO + 120, IRO + 132, IRO + 300)] + [put('gr_evzonos', MOUTH - 130, 'right', 9)]
    P += [put('gr_elies', m, sd, l, clearM=13, unlessBuilt=11) for m, sd, l in ((1200, 'left', 27), (1700, 'right', 27), (2300, 'left', 28), (3100, 'right', 27), (TOM + 1500, 'right', 27), (6600, 'left', 28), (7400, 'right', 27), (8200, 'left', 28), (13600, 'right', 28), (15200, 'left', 28), (18500, 'right', 27), (19400, 'left', 28), (20300, 'right', 28), (21600, 'left', 27), (24300, 'right', 28), (25500, 'left', 28), (28300, 'right', 28))]
    P += [put('gr_stili', m, sd, 15, clearM=6, unlessBuilt=5) for m, sd in ((300, 'right'), (TOM - 260, 'left'), (10400, 'left'), (19900, 'left'), (28700, 'left'))] + [put('gr_ekklisiab', m, sd, 18, clearM=8, unlessBuilt=7) for m, sd in ((5600, 'left'), (12100, 'right'), (16400, 'left'), (22400, 'right'), (27900, 'left'))] + [put('gr_proskynitari', m, sd, 8.6, unlessBuilt=2) for m, sd in ((900, 'right'), (3600, 'left'), (7900, 'right'), (11300, 'left'), (14400, 'right'), (18000, 'left'), (20800, 'right'), (25100, 'left'))]
    P += [put('gr_taverna', m, sd, 13, clearM=6, unlessBuilt=3) for m, sd in ((170, 'left'), (TOM + 160, 'right'), (NEA + 40, 'left'), (NEA + 300, 'right'), (RAF + 60, 'right'), (PIK, 'left'), (PAL + 40, 'right'))]
    for k, m in enumerate(every(STV, AMP, 620)): P += [put('gr_periptero', m, ('right', 'left')[k % 2], 9.4, clearM=2, unlessBuilt=1), put('gr_metro', m + 300, ('left', 'right')[k % 2], 9.8, clearM=2, unlessBuilt=2)]
    P += [put('gr_periptero', m, sd, 9.4, unlessBuilt=1, clearM=2) for m, sd in ((HIL + 60, 'right'), (IRO - 420, 'right'), (MOUTH - 210, 'right'))] + [put('gr_fanari', m, sd, 7.2, unlessBuilt=.5) for m in every(AMP, MOUTH - 130, 40) for sd in ('right',)] + [put('gr_taxi', m, 'right', 8.6, facing='along', clearM=2, unlessBuilt=1.5) for m in (AGP + 400, AGP + 407, CHO + 200, CHO + 207, AMP + 600, AMP + 607, AMP + 614, HIL + 200, HIL + 207)] + [put('gr_leoforeio', m, 'right', 9.2, facing='along', clearM=3, unlessBuilt=2) for m in (AGP - 600, CHO + 800, AMP + 1100)]
    P += E.parked(R, CARS, [(m, R.choice(('left', 'right'))) for m in (700, 2000, 5900, NEA - 300, NEA + 420, NEA + 700, 12700, 16900, RAF + 240, PIK - 200, PIK + 240, PAL - 300, PAL + 300, 29000, STV - 700, STV + 500, AGP + 900, CHO - 400, AMP - 500)], 7.6)
    # [numbers-first polish, 18 Dec] what the map has beside the road, at its own metre: petrol stations, fountains, memorials, hospitals; the Mesogeia's bush vines from Pikermi to Gerakas; the runners
    far = lambda m, l=13: dict(clearM=l, unlessBuilt=0)
    P += [put('gr_venzinadiko', m, sd, 21, **far(m)) for m, sd in ((1331, 'right'), (6456, 'left'), (7597, 'right'), (10180, 'right'), (11582, 'left'), (15875, 'right'), (18377, 'right'), (20566, 'left'), (22515, 'left'), (25413, 'right'), (28640, 'left'), (30019, 'right'), (33556, 'right'), (34786, 'right'), (37005, 'right'))]
    P += [put('gr_ampelia', m, sd, 21, clearM=13, unlessBuilt=9) for m, sd in ((5200, 'right'), (9950, 'right'), (16900, 'left'), (19100, 'right'))] + [put('gr_ampelia', m, ('left', 'right')[k % 2], 20 + k % 3, clearM=13, unlessBuilt=8) for k, m in enumerate(every(22700, 29900, 190))]
    P += [put('gr_ktima', m, sd, 22, **far(m, 16)) for m, sd in ((10900, 'right'), (24650, 'left'), (28150, 'right'))] + [put('gr_elaiotriveio', m, sd, 20, **far(m)) for m, sd in ((3350, 'right'), (14050, 'right'), (19050, 'left'), (26350, 'left'))] + [put('gr_kentro', m, sd, 18, **far(m, 12)) for m, sd in ((2650, 'right'), (13250, 'left'), (17700, 'left'), (23650, 'right'), (27650, 'left'), (29400, 'right'))]
    P += [put('gr_laiki', m, sd, 12.5, clearM=8, unlessBuilt=0) for m, sd in ((NEA - 180, 'right'), (PIK - 60, 'right'), (PAL + 330, 'left'), (AGP + 250, 'left'), (CHO + 450, 'right'))] + [put('gr_mnimeio', m, sd, 15, clearM=7, unlessBuilt=0) for m, sd in ((12332, 'right'), (28460, 'left'), (32707, 'left'), (36415, 'left'), (41062, 'left'))] + [put('gr_sintrivani', m, sd, 17, clearM=9, unlessBuilt=0) for m, sd in ((35425, 'left'), (36585, 'left'), (40443, 'left'))]
    P += [put('gr_xenia', HIL - 60, 'right', 46, clearM=44, unlessBuilt=0), put('gr_pyrgos', 39060, 'left', 40, clearM=26, unlessBuilt=0)] + [put('gr_nosokomeio', m, 'right', 27, clearM=24, unlessBuilt=0) for m in (39664, 40690)]
    P += [put('gr_dromeis', m, sd, 6.3, facing='along', rot=90, clearM=0, unlessBuilt=0, keep=True) for m, sd in ((420, 'right'), (1900, 'right'), (3900, 'right'), (6050, 'right'), (8650, 'right'), (11050, 'right'), (13700, 'right'), (16350, 'right'), (19600, 'right'), (23000, 'right'), (25900, 'right'), (28900, 'right'), (31500, 'right'), (34300, 'right'), (37700, 'right'))]
    S['farCity'] = {'box': [23.700, 37.945, 23.835, 38.022], 'cellM': 104, 'clearM': 130, 'file': 'routes/scenes/athens-farcity.json', 'storeys': [4, 7], 'mansard': False, 'floorM': 2, 'maxBlocks': 8000, 'tiers': ['balanced', 'high'], 'lowBlocks': 2200, 'walls': ['#f1ece0', '#e9dfcc', '#e3d5ba', '#f4f1e6', '#dcd6c8', '#e8cdb4'],
                    'keepOut': [[37.9716, 23.7262, 700], [37.9820, 23.7431, 420], [37.9690, 23.7395, 300], [37.9730, 23.7370, 330], [37.9675, 23.7235, 350], [37.9700, 23.7330, 220], [37.9900, 23.8000, 10]]}
    S['life'].update(eagles=1, ravens=4)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4, 'bearingDeg': 298, 'side': 'left', 'pushM': 4, 'liftM': 44, 'pitchDeg': -5, 'arcM': 10, 'arcUpM': 14, 'clear': {'fromDeg': 120, 'toDeg': 240, 'rM': 340, 'dipDeg': -1}}
    S['sights'] = [{'name': 'The Acropolis', 'lat': 37.97155, 'lon': 23.72620, 'asset': 'gr_akropoli', 'wideM': 800, 'minDeg': 6}, {'name': 'Lycabettus', 'lat': 37.98195, 'lon': 23.74310, 'asset': 'gr_lykavittos', 'wideM': 360}, {'name': 'The marble stadium', 'lat': 37.9686, 'lon': 23.7408, 'heightM': 20, 'wideM': 130, 'minDeg': 8, 'share': .004},
                   {'name': 'The soldiers’ tomb', 'lat': 38.11815, 'lon': 23.97850, 'heightM': 10, 'wideM': 50, 'minDeg': 5, 'share': .004}, {'name': 'Mount Penteli', 'lat': 38.0780, 'lon': 23.8890, 'topM': 1500, 'wideM': 5000}, {'name': 'Mount Hymettus', 'lat': 37.9450, 'lon': 23.8150, 'topM': 1020, 'wideM': 6000}]
    S['preview'] = {'positionM': MOUTH - 60, 'camera': 'chase'}
    # [run 2, 20 Dec 2026] the road between its houses: Marathon, Nea Makri and Pikermi lower and older, the city's avenues in polykatoikia rows
    from old_town import old_town, REGIONS as OT
    V = OT['attiki']; old_town(S, [(8840, 10340, ['spiti', 'kafeneio', 'neoklassiko', 'stenokatoikia', 'spiti', 'kafeneio', 'archontiko'], {'walls': ['#f4f1ea', '#efe9dc', '#f6f3ec', '#e9e2d2', '#f0e6d2'], 'walkM': 2.8})], seed=94, sun=(18, 238), baked='afternoon', region='athens', trims=[['#2f6a9e', '#2f6a9e'], ['#3f86a8', '#e9e2d0'], ['#2a5a8a', '#5a4030'], ['#e9e2d0', '#2f6a9e']],
             colours={'top': '#4f86cf', 'horizon': '#f0d8b8', 'sun': '#ffd296', 'hemiSky': '#f1e9e6', 'hemiGround': '#a89680'}, hemiI=1.6, sunI=3.2, exposure=1.08, saturation=.94, air=.4, strings=False, lines=True, bounce=.3, reachM=650)
    # [athens treatment, 24 Dec 2026] each part of the ride has a file of its own (tools/athens/<part>.py: apply(S, api)), the light last
    import athens
    return athens.dress(S, dict(END=END, FIN=FIN, MOUTH=MOUTH, ROOT=I.ROOT, put=put, pinned=pinned, R=random.Random(490)))
    return S


SCENES = {'santorini': santorini, 'meteora': meteora, 'olympus': olympus, 'athens': athens}


def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
