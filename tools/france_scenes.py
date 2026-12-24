#!/usr/bin/env python3
"""[france, 15 Dec 2026] Writes the France row's three new scenes: Roubaix, Mont Ventoux, Paris (Alpe d'Huez has its own).

Owner, 15 Dec: "Follow the same formula as the Italian branch, but for France … Alp is stage 3, and a flat, fast finish is stage 4";
then "1. Ventoux 2. Include Montmartre". The same decisions as the Italy row: a season and a light of its own for each, race day at
the key spots only, the line from map data, real place names in the menu and invented race names on the banners, cobbles by look.

It stands on tools/italy_scenes.py's helpers (base, race, put, at, along, walls, kit, med_vegetation).

  python3 tools/build_park_routes.py <id>       the road (Paris: "street" legs along the streets' centre lines)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/france_scenes.py                these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id>
  npm run routes:build
Distances (atM) are metres along the built GPX; sectors and streets read off OSM's ways (15 Dec 2026).
"""
import copy, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
from italy_scenes import FINISH_VIEW, ITA_CROWNS, ITA_STONE, ITA_TREES, SC, along, at, kit, med_vegetation, put, walls

FLAGS = [['v', '#22408c', '#f4f5f0', '#c8283a']] * 5 + [['h', '#f2cf1c']]
WORDS = ['ALLEZ !', 'ALLEZ ALLEZ', 'COURAGE', 'HOP HOP HOP', 'VAS-Y !', 'À FOND', 'ALLEZ LULU', 'ALLEZ MARGOT', 'PLUS VITE', 'ÇA ROULE', 'RESPIRE', 'TIENS BON', 'CHAPEAU', 'À BLOC']
CARS = ('fr_voiture', 'fr_fourgon')


def base(rid, title, region, desc, seed, kits):
    S = I.base(rid, title, region, desc, seed)
    S['kits'] = kits
    S['verge']['markers'] = {'units': 'km', 'style': 'fr', 'climbs': []}
    if rid != 'ventoux': S.pop('hairpinWalls', None); S['switchbacks'] = False   # (no parapet between a boulevard's two carriageways)
    return S


def race(finish, end, crowds, words, seed, flags=FLAGS, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o)
    R.pop('labels')                                                # (the toolkit's own words are French)
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#22408c', '#c8283a', '#f2cf1c', '#f4f5f0']
    return R


def town(atM, name, end=None):
    return [{'atM': atM, 'kind': 'town', 'title': name}] + ([{'atM': end, 'kind': 'townEnd', 'title': name, 'side': 'left'}] if end else [])


def info(atM, title, *lines, side='right'): return {'atM': atM, 'kind': 'info', 'title': title, 'lines': list(lines), 'side': side}
def col(atM, title, alt): return {'atM': atM, 'kind': 'col', 'title': title, 'alt': alt, 'side': 'left'}
def pinned(asset, lat, lon, bearing, **o): return {'asset': asset, 'lat': lat, 'lon': lon, 'rot': round(-bearing, 2), 'pinned': True, 'overRoad': True, **o}


def road_spots(rid, spans, step=40):
    """The road's own heights as spot heights for the terrain bake."""
    import re
    P = [tuple(map(float, m)) for m in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', open(os.path.join(I.ROOT, 'routes', 'parks', f'{rid}.gpx')).read())]
    return [list(P[m // 10]) for a, b in spans for m in range(a, b + 1, step)]


def summit_spots():
    """The Ventoux's finish: open ground level with the road ahead of the line and to its right (the model left the line in a bowl
    15 m deep), rising to the observatory's own shelf on the left."""
    import math
    k = math.cos(math.radians(44.17)); la, lo = 44.173525, 5.279049; out = []
    for along, right in ((30, 0), (70, 0), (115, 0), (-10, 40), (35, 45), (80, 45)):
        a = math.radians(63); e, n = along * math.sin(a) + right * math.cos(a), along * math.cos(a) - right * math.sin(a)
        out.append([round(la + n / 111320, 6), round(lo + e / 111320 / k, 6), 1886])
    return out + [[44.17394, 5.27848, 1896]]


FLAT = {}


def field(asset, m, side, lat, cols, rows, step=24.4):
    """A block of 24 m crop tiles beside the road: `cols` along it, `rows` away from it; none where the ground tilts over a metre under one."""
    import math, re
    if not FLAT: FLAT['P'] = [tuple(map(float, q)) for q in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(os.path.join(I.ROOT, 'routes', 'parks', 'roubaix.gpx')).read())]; from citylib import dem; FLAT['D'] = dem.Sampler(14, nodata_fallback=True, kept=True)
    P, D = FLAT['P'], FLAT['D']; out = []
    for c in range(cols):
        s = m + c * step; i = int(s / 10); (a, b), (e, g) = P[i - 2], P[i + 2]; k = math.cos(math.radians(a)); dx, dy = (g - b) * k, e - a; n = math.hypot(dx, dy); sg = 1 if side == 'right' else -1; rx, ry = dy / n * sg, -dx / n * sg
        for r in range(rows):
            w = lat + 12 + r * step; at_ = lambda u, v: D(P[i][0] + (ry * (w + v) + dy / n * u) / 111320, P[i][1] + (rx * (w + v) + dx / n * u) / 111320 / k)
            H = [at_(u, v) for u in (-13, 13) for v in (-13, 13)]
            if max(H) - min(H) < 1.1: out.append(put(asset, round(s, 1), side, round(w, 1), facing='along', unlessBuilt=14, clearM=14))
    return out


def cars(R, spots): return [put(R.choice(CARS), m, sd, 5.9, facing='along', rot=0 if sd == 'right' else 180, clearM=2, unlessBuilt=2) for m, sd in spots]


# ====================================================================================== Roubaix
def roubaix():
    END = 22530; FIN = END - 30; TRACK = 22040
    CAMPHIN, ARBRE, HEM = (2360, 4160), (5100, 8240), (14620, 16040)
    R = random.Random(81)
    S = base('roubaix', 'Roubaix', 'Pévèle, Nord, France',
             'The cobbled classic’s last hour: out of Bachy between beet and rape fields to the cobbles of Camphin, the Carrefour de l’Arbre and Hem, then the long avenues into Roubaix and one lap of the old open-air velodrome. '
             'A bright, hazy April Sunday, dust over the stones.', 5101, ['models/france/nord.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 4, 'marginM': 25}}
    S['osm'].update(corridorM=900); S['places']['buildingsM'] = 210; S['terrainBuild'].update(padM=7000, lakes=False)
    S['sound'] = {'note': 'skylarks over the fields, church bells, the race-day crowd at the Carrefour and the velodrome', 'base': {'woods': .2, 'open': .35}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 33, 'az': 238}, 'windowM': 6000}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.0, 'contrast': .06, 'warm': .42, 'lift': .03, 'sun': 1.1, 'sky': .92}}
    S['biome'] = 'forest'
    S['palette'] = {**S['palette'], 'turfNeutral': .5, 'grass': '#7f9a4c', 'meadow': '#93a256', 'rock': '#a8a08e', 'cliff': '#a39a86', 'water': '#5f7f84', 'shallowWater': '#84a09a', 'forest': '#6f8a48', 'canopy': '#627c40', 'farTint': '#a9b2b4', 'farTintAmount': .36,
                    'shrub': '#6a8544', 'hay': '#b3b06c', 'farmland': '#8f9a56', 'village': '#a59a88', 'villageAmount': .7}
    S['snowLineM'] = 9000; S['treelineM'] = 4000; S['packs'] = ['alps', 'france', 'italia']
    V = S['vegetation']
    V.update(canopyM=15, edge={'mownM': 4.5, 'shrubM': 7}, cover=['shortgrass', 'haygrass', 'shortgrass', 'marguerite', 'pratino', 'tarassaco'], coverBoost=1.8, coverScale=[.4, .8], sliceScatter=True, forestDensity=.7,
             windows={'everyM': 700, 'lengthM': 200, 'reachM': 300, 'downhill': False, 'downhillM': 150, 'keep': .1, 'atLengthM': 170})
    Z = V['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'mix': {'ash': .3, 'beech': .2, 'fieldmaple': .18, 'oak': .12, 'peuplier': .14, 'saule': .06}, 'wet': {'saule': .5, 'peuplier': .3, 'ash': .2}}]
    Z['town'] = {'tilleul': .35, 'fieldmaple': .2, 'beech': .2, 'ash': .15, 'platane': .1}; Z['broadleaf'] = {'ash': .4, 'beech': .25, 'fieldmaple': .2, 'peuplier': .15}; Z['conifer'] = {'ash': .6, 'beech': .4}
    Z['grasses'] = {k: [['haygrass', .35], ['shortgrass', .8], ['pratino', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
    Z['crowns'] = {'peuplier': [1.8, 2], 'saule': [1.6, .9], 'ash': [5, 4.6], 'beech': [4.2, 3], 'fieldmaple': [4.5, 4], 'oak': [5, 4.5], 'tilleul': [4.6, 4], 'platane': [6, 5]}
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], 'ash0': 'avril', 'ash1': 'avril', 'beech0': 'cerisier', 'beech1': 'avril', 'fieldmaple0': 'avril', 'oak0': 'avril', 'walnut0': 'avril', 'peuplier0': 'peuplier', 'peuplier1': 'peuplier',
                  'saule0': 'saule', 'saule1': 'saule', 'tilleul0': 'avril', 'platane0': 'platane', 'platane1': 'platane'}, 'treesNote': 'April: fresh leaf and blossom, poplars and pollard willows', 'clouds': .4,
                  'vergeCards': {'density': .3, 'outM': 10, 'tint': ['#86a052', '#95aa5c', '#7a9648', '#a2aa60'], 'flowers': .06}}
    S['vista'] = {'rock': {'ribs': .1, 'ledges': .1, 'scree': 0, 'cuts': .2}, 'meadow': {'mottle': .9}, 'forest': {'crowns': .8, 'boost': 1.4}, 'haze': {'strength': .8, 'rangeM': 3600, 'falloffM': 400, 'blue': .15},
                  'ridgeInk': {'strength': .18, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 30, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 1300, 'fogFarM': 16000, 'airDensity': .00055, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'April dust', 'clouds': 'Low northern sky', 'rain': 'Mud on the stones'}}
    asphalt = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.25, 'warm': .12, **o}
    pave = lambda s: {'fromM': s[0], 'toM': s[1], 'surface': 'cobble', 'tone': 1.0, 'warm': .12, 'pavedM': 4.6, 'edges': False, 'gravel': .4}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [asphalt(0, 2360, patches=.5, pavedM=5.6, centre=0), pave(CAMPHIN), asphalt(4160, 5100, pavedM=6, centre=.6), pave(ARBRE), asphalt(8240, 11300, patches=.4, pavedM=6, centre=.7), asphalt(11300, 14620), pave(HEM),
                 asphalt(16040, 17400), asphalt(17400, 21700, surface='fresh', tone=1.15), asphalt(21700, TRACK, patches=.4), {'fromM': TRACK, 'toM': END, 'surface': 'worn', 'tone': 1.5, 'warm': .1, 'centre': 0, 'edges': False}]}
    S['mountainRoad'].update(culverts={'fromM': 0, 'toM': 16000, 'minDepthM': 3, 'maxCount': 10})
    S['poles'] = {'side': 'left', 'spacingM': 48, 'lateralM': 6.4, 'toM': 17000}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 17000, 'preset': 'pevele'}, {'fromM': 17000, 'preset': 'pevele', 'attached': True, 'archetypes': {'village': 1, 'cottage': .5, 'block': .4, 'farmhouse': 0, 'shed': .1}, 'shops': .4, 'garage': .05, 'leanTo': 0}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': TRACK - 60, 'widthM': 1.5, 'frontM': 28, 'reachM': 900, 'streetsM': 40, 'maxGrade': .3, 'zones': [[300, 900], [4250, 5000], [8800, 10400], [11000, 12300], [17000, TRACK - 60]], 'forecourts': []}
    S['paving'] = [{'fromM': 11560, 'toM': 11760, 'reachM': 18, 'color': '#a8a092', 'pattern': 'sett'}, {'fromM': 17430, 'toM': 17660, 'reachM': 20, 'color': '#a8a092', 'pattern': 'sett'}, {'fromM': TRACK + 60, 'toM': END, 'reachM': 13, 'color': '#c9c5ba', 'mesh': False}]   # (the kit's concrete floor covers it)
    S['treeRows'] = [{'fromM': 1000, 'toM': 1800, 'everyM': 9, 'lateralM': 11, 'sides': 'right', 'species': ['peuplier0', 'peuplier1'], 'gap': .06}, {'fromM': 6250, 'toM': 6950, 'everyM': 16, 'lateralM': 8, 'sides': 'left', 'species': ['saule0', 'saule1'], 'gap': .1},
                     {'fromM': 12500, 'toM': 13500, 'everyM': 13, 'lateralM': 8.5, 'species': ['platane0', 'tilleul0'], 'gap': .08}, {'fromM': 15050, 'toM': 15800, 'everyM': 9, 'lateralM': 14, 'sides': 'right', 'species': ['peuplier0', 'peuplier1'], 'gap': .06},
                     {'fromM': 18300, 'toM': 21350, 'everyM': 12, 'lateralM': 8.6, 'species': ['platane0', 'platane1'], 'gap': .06, 'scale': .8}, {'fromM': 21750, 'toM': TRACK - 140, 'everyM': 12, 'lateralM': 8.5, 'sides': 'right', 'species': ['tilleul0']}]
    S['raceDay'] = race(FIN, END, [(0, 240, .5, 2, .6, 'Bachy'), (CAMPHIN[0] + 60, CAMPHIN[0] + 520, .7, 2, .85, 'Secteur de Camphin'), (ARBRE[0] + 1500, ARBRE[0] + 2260, 1.0, 3, .95, 'Carrefour de l’Arbre'), (9250, 9560, .4, 2, .7, 'Gruson'), (HEM[0] + 80, HEM[0] + 420, .6, 2, .8, 'Secteur de Hem'), (21380, TRACK - 60, .7, 2, .85, 'Avenue du Parc des Sports')],
                        ['L’ENFER', 'PAVÉS ♥', 'LE CARREFOUR', 'PLEIN NORD', 'ROUBAIX !'], 81, kom=[])
    S['raceDay'].update(barriers=[{'fromM': 0, 'toM': 260}, {'fromM': 21400, 'toM': TRACK - 40}], noCrowd=[{'fromM': TRACK - 40, 'toM': END}], paint=[{'fromM': 0, 'toM': 240, 'perKm': 26, 'words': .85}, {'fromM': 4200, 'toM': 4500, 'perKm': 20, 'words': .85}, {'fromM': 21400, 'toM': TRACK - 60, 'perKm': 26, 'words': .85}],
                        flags=FLAGS + [['h', '#f2cf1c', '#1b1b1d'], ['v', '#1b1b1d', '#f2cf1c', '#c8283a']],
                        perches=[{'atM': FIN, 'line': [[18.6 + r * 1.1, 15, 2.25 + r * .62], [18.6 + r * 1.1, 88, 2.25 + r * .62]], 'n': 34, 'face': 'riders'} for r in (0, 1, 2, 3, 5, 6)])
    S['boards'] = [info(60, 'Classique des Pavés', 'Roubaix, vélodrome', '22,5 km · 3 secteurs'), *town(300, 'Bachy', 900), info(CAMPHIN[0] - 50, 'Secteur 3', 'Camphin-en-Pévèle', '1 800 m · ★★★★'), *town(4240, 'Camphin-en-Pévèle', 5040), info(ARBRE[0] - 40, 'Secteur 2', 'Carrefour de l’Arbre', '3 100 m · ★★★★★'),
                   *town(8780, 'Gruson', 10420), *town(11020, 'Chéreng', 12320), info(HEM[0] - 50, 'Secteur 1', 'Hem', '1 400 m · ★★'), *town(17020, 'Hem', 18150), *town(19300, 'Roubaix'), info(21420, 'Vélodrome', 'Arrivée', '600 m')]
    P = S['place']
    # the velodrome: the banked bowl round the ridden lap, its stand along the home straight (tools/blender/france/france.py)
    import math
    ax = math.radians(43.28); kx = 111320 * math.cos(math.radians(50.678))
    def vel(u, w): x = u * math.sin(ax) - w * math.cos(ax); y = u * math.cos(ax) + w * math.sin(ax); return 50.6779963 + y / 111320, 3.20528174 + x / kx
    c, t = vel(4.2, -3.4), vel(9.2, -64.4)
    P += [pinned('fr_velodrome', *c, 43.28 - 90, yAbs=32.75, clearM=112, boxM=[230, 130]), pinned('fr_tribune', *t, 43.28 - 90, yAbs=32.6, clearM=40, boxM=[84, 14])]
    S['sites'] = [{'name': 'Vélodrome', 'lat': c[0], 'lon': c[1], 'widthM': 136, 'lengthM': 236, 'angle': 43.28, 'levelM': 32.45}]
    P += [put('fr_paveor', ARBRE[0] + 1960, 'left', 9, clearM=4), put('fr_estaminet', 7075, 'left', 17, clearM=14)]
    # the fields: rape in flower, young wheat, ploughland; farms, beet clamps, straw, tractors
    for a, m, sd, l, c_, r in (('fr_champcolza', 1120, 'left', 9, 6, 4), ('fr_champble', 1900, 'left', 9, 5, 3), ('fr_champlabour', 2480, 'right', 8, 6, 3), ('fr_champcolza', 2900, 'left', 8, 6, 4), ('fr_champble', 3480, 'right', 8, 6, 3), ('fr_champlabour', 3500, 'left', 8, 5, 3),
                               ('fr_champble', 5180, 'left', 8, 6, 3), ('fr_champcolza', 5420, 'right', 8, 7, 4), ('fr_champlabour', 6240, 'right', 8, 6, 3), ('fr_champcolza', 6560, 'left', 13, 6, 3), ('fr_champble', 7330, 'left', 8, 6, 4), ('fr_champlabour', 7360, 'right', 8, 5, 3), ('fr_champcolza', 7700, 'right', 8, 6, 4),
                               ('fr_champble', 12600, 'left', 14, 6, 3), ('fr_champcolza', 13020, 'right', 14, 6, 4), ('fr_champlabour', 14700, 'left', 8, 6, 3), ('fr_champcolza', 14980, 'right', 22, 6, 3), ('fr_champble', 15300, 'left', 8, 8, 3)):
        P += field(a, m, sd, l, c_, r)
    P += [put('fr_cense', 2150, 'right', 48, clearM=28, unlessBuilt=20), put('fr_cense', 6120, 'left', 60, clearM=28, unlessBuilt=20), put('fr_cense', 14480, 'right', 46, clearM=28, unlessBuilt=20), put('fr_moulinnord', 5060, 'right', 52, clearM=12, unlessBuilt=10), put('fr_moulinnord', 13560, 'left', 60, clearM=12, unlessBuilt=10)]
    P += [put('fr_eglise', m, sd, l, clearM=20, rot=rt) for m, sd, l, rt in ((560, 'left', 34, 0), (4560, 'right', 46, 0), (9420, 'right', 30, 0), (11660, 'right', 34, 0), (17560, 'left', 36, 0))]
    P += [put('fr_betteraves', m, sd, 8.4, facing='along', rot=90, clearM=8, unlessBuilt=4) for m, sd in ((2320, 'left'), (4080, 'right'), (8180, 'left'), (14560, 'left'))] + [put('fr_ballots', m, sd, 9, facing='along', rot=90, clearM=5, unlessBuilt=4) for m, sd in ((2280, 'right'), (6180, 'right'), (13480, 'right'), (16020, 'left'))]
    P += [put('fr_tracteur', m, sd, l, facing='along', rot=rt, clearM=3) for m, sd, l, rt in ((2440, 'left', 7.5, 20), (5380, 'left', 34, 80), (7240, 'right', 8, -30), (15000, 'left', 30, 60))] + [put('fr_calvaire', m, sd, 6.6, clearM=2.5, unlessBuilt=2) for m, sd in ((1860, 'left'), (5080, 'right'), (8300, 'left'), (14600, 'right'))]
    P += cars(R, [(m, R.choice(('left', 'right'))) for m in (420, 480, 760, 4350, 4480, 4720, 8900, 9100, 9700, 10100, 11200, 11420, 11900, 12100, 17150, 17300, 17800, 18100, 18700, 19000, 19400, 19900, 20300, 20700, 21100, 21600)])
    S['life'] = {'kit': 'wildlife', 'name': 'Pévèle', 'ravens': 6, 'eagles': 0, 'moments': [], 'cows': [{'atM': 10500, 'radiusM': 200, 'count': 12, 'lateralM': 90}, {'atM': 13800, 'radiusM': 240, 'count': 10, 'lateralM': 100}]}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 4.5, 'bearingDeg': 320, 'side': 'left', 'pushM': -26, 'liftM': 4, 'pitchDeg': -2, 'arcM': 8, 'arcUpM': 4}   # (across the infield to the far banking)
    S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['places']['trimM'] = 5.2
    S['preview'] = {'positionM': 6900, 'camera': 'chase'}
    # [france finish, 19 Dec 2026] the villages of the Pévèle and Roubaix's own streets in brick, the sun low behind the race
    old_town(S, [(215, 385), (520, 610), (1300, 1450), (4290, 4920), (8640, 9680), (10420, 12520), (17350, 18250), (20950, TRACK - 185)], region='nord', seed=59, sun=(21, 232), baked='golden', colours={'top': '#4a86c8', 'horizon': '#dcd8cc', 'sun': '#ffd8a4', 'hemiSky': '#e8e8e6', 'hemiGround': '#929070'}, hemiI=1.6, sunI=3.1, exposure=1.08, saturation=.98, air=.4, lines=True, bounce=.2, strings=False,
             busy=[(8800, 9700), (11300, 11800), (17400, 17700), (20950, TRACK)], grade={'saturation': 1.0, 'contrast': .08, 'warm': .1, 'lift': .014, 'sun': 1.14, 'sky': 1.0})
    return S


# ====================================================================================== Mont Ventoux
def ventoux():
    END = 21340; FIN = END - 60; SAINTE, ESTEVE, REYNARD, TEMPETES = 3890, 5700, 15160, 20580
    R = random.Random(92)
    S = base('ventoux', 'Mont Ventoux', 'Vaucluse, Provence, France',
             'The Giant of Provence from Bédoin: vineyards and cherry orchards to Saint-Estève, ten relentless kilometres through oak and cedar to Chalet Reynard, then six across bare white stone to the tower at 1,909 m. High July: lavender, cicadas, and the wind at the top.', 5202,
             ['models/france/ventoux.json', 'models/italia/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 12, 'maxShiftM': 5, 'marginM': 25}}
    S['terrainBuild'].update(padM=9000, spotHeights=road_spots('ventoux', ((17040, 17160), (19300, 19440), (20500, 20660), (21120, 21330))) + summit_spots(), spotReachM=85)   # (the model has the summit's shoulders up to 20 m low: the ground comes up to the road)
    S['sound'] = {'note': 'cicadas to the treeline, then only the wind; the race-day crowd', 'base': {'woods': .35, 'open': .4}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 58, 'az': 205}, 'windowM': 6000}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.08, 'contrast': .09, 'warm': .5, 'lift': .01, 'sun': 1.16, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'alpineScree': 2, 'turfNeutral': .9, 'grass': '#9a9a5c', 'meadow': '#b3a768', 'rock': '#dcd4c8', 'cliff': '#ded6ca', 'scree': '#f3ede6', 'cutRock': '#d2c8b2', 'water': '#4f8a92', 'shallowWater': '#8fb8ae', 'forest': '#4c6238', 'canopy': '#405430', 'farTint': '#9fb0c0', 'farTintAmount': .34,
                    'shrub': '#66733f', 'hay': '#c9b676', 'farmland': '#b3a268', 'village': '#b7a78c', 'villageAmount': .7}
    S['snowLineM'] = 9000; S['treelineM'] = 1460; S['packs'] = ['alps', 'italia', 'france']
    V = S['vegetation']
    V.update(bareAboveM=1430, bareKeep=.07, canopyM=13, edge={'mownM': 4.5, 'shrubM': 7.5}, cover=['adrygrass', 'erbasecca', 'thym', 'adrygrass', 'rosmarino', 'shortgrass'], coverScale=[.5, .95], coverBoost=1.7, sliceScatter=True, vergeDensity=.7,
             windows={'everyM': 620, 'lengthM': 180, 'reachM': 320, 'downhill': True, 'downhillM': 180, 'keep': .1, 'atLengthM': 220, 'at': [1200, 4700, 5900]})
    Z = V['zones']; Z['dryBelowM'] = 1400
    Z['bands'] = [{'maxM': 560, 'mix': {'roverella': .3, 'leccio': .26, 'cipresso': .18, 'olivo': .18, 'pinodom': .08}, 'wet': {'roverella': .5, 'peuplier': .3, 'platane': .2}},
                  {'maxM': 950, 'mix': {'leccio': .3, 'roverella': .36, 'blackpine': .14, 'scots': .1, 'fieldmaple': .1}, 'sunny': {'leccio': .55, 'roverella': .3, 'blackpine': .15}, 'shady': {'roverella': .4, 'beech': .3, 'afir': .1, 'scots': .2}},
                  {'maxM': 1300, 'mix': {'blackpine': .34, 'beech': .22, 'roverella': .14, 'scots': .2, 'afir': .1}}, {'mix': {'blackpine': .5, 'scots': .3, 'arolle': .2}}]
    Z['town'] = {'cipresso': .22, 'platane': .3, 'olivo': .22, 'leccio': .14, 'pinodom': .12}; Z['broadleaf'] = {'roverella': .5, 'leccio': .35, 'beech': .15}; Z['conifer'] = {'blackpine': .6, 'scots': .25, 'afir': .15}; Z['alpine'] = {'blackpine': .6, 'arolle': .4}
    Z['crowns'] = {**ITA_CROWNS, 'platane': [6.6, 5.8], 'peuplier': [1.8, 2]}
    Z['roles'] = {**Z['roles'], 'openPlant': ['ginestra', 'lavandin'], 'dryPlant': 'thym', 'dryShrub': 'rosmarino', 'krummholz': ['ajuniper', 'pinmugo0'], 'moistShrub': ['macchia', 'hazel'], 'stone': 'tufo0'}
    Z['grasses'] = {'east': [['adrygrass', .5], ['erbasecca', .9], ['thym', 1]], 'alpine': [['adrygrass', .8], ['thym', 1]], 'subalpine': [['adrygrass', .6], ['erbasecca', .85], ['thym', 1]], 'valley': [['erbasecca', .6], ['adrygrass', 1]]}
    Z['under'] = ['erbasecca', 'macchia', 'adrygrass', 'rosmarino']
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], **ITA_TREES, 'platane0': 'platane', 'platane1': 'platane', 'peuplier0': 'peuplier', 'peuplier1': 'peuplier'}, 'treesNote': 'holm and downy oak, cypress, olive; black pine and beech above', 'clouds': .2,
                  'vergeCards': {'density': .14, 'outM': 12, 'tint': ['#b3ad6a', '#a5a35c', '#c2b878', '#94995a'], 'flowers': .05}}
    S['vista'] = {'rock': {'ribs': .7, 'ledges': .45, 'scree': 1.0, 'cuts': .7}, 'snow': {'gullies': 0, 'ledges': 0}, 'meadow': {'mottle': .8}, 'forest': {'crowns': .9, 'boost': 1.5}, 'haze': {'strength': .58, 'rangeM': 7000, 'falloffM': 1100, 'blue': .4},
                  'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 10, 'minM': 7000, 'maxM': 15000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 2400, 'fogFarM': 30000, 'airDensity': .00026, 'airFalloff': .0010}
    S['weather'] = {'presets': ['clear', 'clouds'], 'labels': {'clear': 'July heat', 'clouds': 'Mistral clouds'}}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': ESTEVE, 'surface': 'worn', 'tone': 1.3, 'warm': .22, 'pavedM': 6.4}, {'fromM': ESTEVE, 'toM': REYNARD - 200, 'surface': 'worn', 'patches': .4, 'tone': 1.36, 'warm': .25, 'pavedM': 6.2, 'centre': .6},
                 {'fromM': REYNARD - 200, 'toM': REYNARD + 500, 'surface': 'fresh', 'tone': 1.25, 'warm': .15}, {'fromM': REYNARD + 500, 'toM': END, 'surface': 'alpine', 'tone': 1.5, 'warm': .2, 'pavedM': 6.2, 'centre': .5, 'gravel': .15}]}
    S['verge']['markers']['climbs'] = [{'name': 'Mont Ventoux', 'fromM': 0, 'toM': END}]; S['verge']['markers']['caps'] = [{'fromM': 0, 'color': '#e8c21e'}]
    S['verge'].update(poles=[{'fromM': REYNARD + 300, 'toM': END - 200, 'spacingM': 45}], debris=[{'fromM': REYNARD + 400, 'toM': END - 250, 'density': .7}])
    S['mountainRoad'].update(guardwalls=[{'fromM': 5900, 'toM': REYNARD - 200, 'dropM': 4, 'openAtBuildingsM': 14, 'stones': ITA_STONE}, {'fromM': TEMPETES - 500, 'toM': END - 80, 'dropM': 4, 'openAtBuildingsM': 14, 'stones': ['#d6cfbe', '#c9c1ae', '#e0d9c8']}], culverts={'fromM': 0, 'toM': END, 'minDepthM': 3.5, 'maxCount': 24}, chevrons={'fromM': ESTEVE - 200, 'chevronDeg': 60})
    S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .6, 'color': '#c9c0ac'}
    S['buildingKit'] = kit([{'preset': 'provence', 'stone': '#cdbb98', 'archetypes': {'village': 1, 'cottage': .7, 'farmhouse': .7, 'shed': .4, 'block': 0, 'chalet': 0, 'mazot': 0}, 'blockBalconies': .05, 'balconies': .05, 'signLocale': 'fr'}])
    S['andenes'] = {'fromM': 0, 'toM': 6000, 'widthM': 1.4, 'frontM': 28, 'reachM': 900, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 520], [3700, 4100]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 300, 'reachM': 16, 'color': '#b5a78c', 'pattern': 'slab'}, {'fromM': REYNARD - 60, 'toM': REYNARD + 130, 'reachM': 26, 'color': '#a7a295', 'pattern': 'plain'}, {'fromM': FIN - 70, 'toM': END, 'reachM': 22, 'color': '#b7b1a3', 'pattern': 'plain'}]
    S['treeRows'] = [{'fromM': 40, 'toM': 700, 'everyM': 12, 'lateralM': 7.6, 'species': ['platane0', 'platane1'], 'gap': .06}, {'fromM': 2650, 'toM': 2900, 'everyM': 5, 'lateralM': 12, 'sides': 'left', 'species': ['cipresso0', 'cipresso1', 'cipresso2']}, {'fromM': 4350, 'toM': 4560, 'everyM': 5, 'lateralM': 11, 'sides': 'right', 'species': ['cipresso0', 'cipresso1']}]
    S['raceDay'] = race(FIN, END, [(0, 260, .6, 2, .65, 'Bédoin'), (ESTEVE - 160, ESTEVE + 260, .5, 2, .85, 'Virage de Saint-Estève'), (REYNARD - 350, REYNARD + 200, .7, 2, .9, 'Chalet Reynard'), (TEMPETES - 120, TEMPETES + 100, .5, 2, .85, 'Col des Tempêtes'), (FIN - 600, FIN - 200, .6, 2, .9, 'Dernier kilomètre'), (FIN - 200, END, 1.1, 3, .95, 'Sommet du Ventoux')],
                        ['VENTOUX ♥', 'LE GÉANT', 'SANS PITIÉ', 'LA LUNE', 'MISTRAL GAGNANT'], 92, kom=[(FIN - 90, 'Mont Ventoux')])
    S['boards'] = [info(60, 'Classique du Géant', 'Mont Ventoux', '21,3 km · 1 580 m'), *town(90, 'Bédoin', 800), *town(3720, 'Sainte-Colombe', 4120), *town(4980, 'Les Bruns'), info(ESTEVE - 90, 'Saint-Estève', 'Mont Ventoux 15,6 km', 'Pente moyenne 8,8 %'), info(REYNARD - 120, 'Chalet Reynard', 'alt. 1 417 m', 'Sommet 6 km'),
                   col(TEMPETES, 'Col des Tempêtes', 1841), col(FIN + 10, 'Mont Ventoux', 1909)]
    P = S['place']
    P += [pinned('fr_observatoire', 44.17394, 5.27848, 170, clearM=120, boxM=[54, 16]), put('fr_reynard', REYNARD + 10, 'right', 22, clearM=24), put('fr_stele', 19880, 'right', 11, clearM=6), put('fr_mas', 1750, 'left', 34, clearM=18, unlessBuilt=12), put('fr_mas', 2980, 'right', 36, clearM=18, unlessBuilt=12), put('fr_mas', 4780, 'left', 32, clearM=18, unlessBuilt=12)]
    for m, sd, l, c_, r in ((1050, 'right', 8, 8, 4), (2240, 'left', 9, 8, 4), (3150, 'right', 8, 8, 3), (4180, 'left', 8, 7, 4), (5180, 'right', 9, 6, 3)):
        P += [put('fr_lavande', round(m + c * 12.2, 1), sd, round(l + 6 + k * 12.2, 1), facing='along', clearM=8, unlessBuilt=8) for c in range(c_) for k in range(r)]
    for m, sd, l, c_, r in ((1400, 'left', 9, 7, 3), (2050, 'right', 9, 8, 3), (2620, 'right', 9, 8, 3), (3420, 'left', 9, 7, 3), (4650, 'right', 9, 6, 3)):
        P += [put('it_vigna', round(m + c * 12.6, 1), sd, round(l + 6 + k * 13, 1), facing='along', clearM=8, unlessBuilt=8) for c in range(c_) for k in range(r)]
    P += walls('ventoux', ((800, 1040), (1900, 2040), (3560, 3700), (4900, 5100), (5300, 5650)), R, 5.5)
    P += [put('fr_borie', m, sd, l, clearM=5, unlessBuilt=5) for m, sd, l in ((1330, 'right', 15), (2560, 'left', 16), (4560, 'left', 18), (5520, 'left', 14))] + [put('fr_ruches', m, sd, l, clearM=6, unlessBuilt=5) for m, sd, l in ((1200, 'right', 62), (2300, 'left', 64), (4250, 'left', 62))]
    P += [put('it_edicola', m, sd, 5.9, clearM=2) for m, sd in ((1880, 'left'), (5150, 'left'))] + [put('fr_terrasse', m, sd, 7.6, clearM=5, unlessBuilt=2) for m, sd in ((180, 'left'), (330, 'right'), (3880, 'left'))]
    P += [put('fr_jalon', m, sd, 4.9) for m in range(REYNARD + 320, END - 220, 40) for sd in (('right',) if m // 40 % 2 else ('left',))]
    P += cars(R, [(m, R.choice(('left', 'right'))) for m in (240, 420, 560, 3760, 3980, 5560, REYNARD - 40, REYNARD - 30, REYNARD + 60, REYNARD + 72, 9800, 12400)])
    S['life'] = {'kit': 'wildlife', 'name': 'Mont Ventoux', 'ravens': 5, 'eagles': 2, 'moments': [], 'sheep': [{'atM': 16600, 'radiusM': 260, 'count': 26, 'lateralM': 90}, {'atM': 18600, 'radiusM': 220, 'count': 18, 'lateralM': 80}]}
    S['finishView'] = {**FINISH_VIEW, 'bearingDeg': 316, 'side': 'left', 'pushM': -24, 'liftM': 3, 'pitchDeg': 16, 'arcM': 8, 'arcUpM': 4}   # (up at the white tower)
    S['sites'] = [{'name': 'Chalet Reynard', 'lat': 44.15240, 'lon': 5.31871, 'widthM': 52, 'lengthM': 70, 'angle': -71, 'levelM': 1429.0}]
    S['roadStub'] = {'lengthM': 1, 'markings': 'it'}
    S['places']['trimM'] = 5.2
    S['preview'] = {'positionM': 18200, 'camera': 'chase'}
    # [france finish, 19 Dec 2026] Bédoin, Sainte-Colombe and Saint-Estève in ochre under a morning sun
    old_town(S, [(10, 232), (3775, 3965), (5030, 5110), (5570, 5780)], region='provence', seed=21, sun=(27, 96), baked='morning', colours={'top': '#3578cc', 'horizon': '#cfdde2', 'sun': '#ffe0b0', 'hemiSky': '#e8ebec', 'hemiGround': '#a39a72'}, hemiI=1.6, sunI=3.1, exposure=1.08, saturation=1.0, air=.35, lines=True, bounce=.26,
             busy=[(10, 232), (3850, 3965)], grade={'saturation': 1.02, 'contrast': .08, 'warm': .12, 'lift': .012, 'sun': 1.14, 'sky': 1.02})
    # [ventoux treatment, 23 Dec 2026] four woods, white stone, the tower: tools/ventoux/<part>.py
    import ventoux as treatment
    treatment.dress(S, dict(END=END, FIN=FIN, ESTEVE=ESTEVE, REYNARD=REYNARD, TEMPETES=TEMPETES, SAINTE=SAINTE, put=put, pinned=pinned, info=info, R=random.Random(1909), ROOT=I.ROOT))
    return S


# ====================================================================================== Paris
def paris():
    END = 16190; FIN = END - 60; LEPIC, TERTRE, DUBOIS, LAMARCK = 3640, 4760, 5170, 5240
    R = random.Random(13)
    S = base('paris', 'Paris', 'Paris, France',
             'The last stage: one lap of the finishing circuit. Up the Champs-Élysées and out along the boulevards, the cobbled climb of the Rue Lepic to the Sacré-Cœur, back round the Arc de Triomphe, past the Concorde, the Seine and the Louvre, and up the Champs again for the sprint. A gold July evening.', 5303,
             ['models/france/paris.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 4, 'marginM': 25}}
    S['osm'].update(corridorM=420, tileDeg=.008); S['places'].update(buildingsM=170, trimM=6.2, powerM=0)
    cat = next(r for r in json.load(open(os.path.join(I.ROOT, 'routes', 'catalog.json'))) if r['id'] == 'paris')['routing']
    S['terrainBuild'].update(padM=5000, bareEarthM=cat['bareEarthM'], spotHeights=cat['spotHeights'], walledRiver=cat['walledRiver'], minLakeHa=1, flatM=.35)
    S['terrainBuild'].pop('flatM')
    S['sound'] = {'note': 'the city hushed for the race, church bells from Montmartre, the crowds on the Champs and the Butte', 'base': {'woods': .12, 'open': .2}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 28, 'az': 262}, 'windowM': 5000}   # (a low western sun; the baked golden hour turned the stone orange)
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.06, 'contrast': .06, 'warm': .2, 'lift': .02, 'sun': 1.16, 'sky': 1.12}}
    S['biome'] = 'forest'
    S['palette'] = {**S['palette'], 'turfNeutral': .6, 'grass': '#7f9350', 'meadow': '#8f9a5c', 'rock': '#b3aa98', 'cliff': '#b3aa98', 'water': '#5c7a70', 'shallowWater': '#7f9a88', 'forest': '#56703c', 'canopy': '#4a6234', 'farTint': '#b0aca4', 'farTintAmount': .36, 'village': '#a8a196', 'villageAmount': .85, 'farmland': '#8f9a5c', 'hay': '#8f9a5c'}
    S['snowLineM'] = 9000; S['treelineM'] = 4000; S['packs'] = ['alps', 'france']
    V = S['vegetation']
    V.update(canopyM=14, edge={'mownM': 6, 'shrubM': 9}, cover=['shortgrass', 'shortgrass', 'marguerite'], coverBoost=1.2, sliceScatter=True, forestDensity=.5, windows={'everyM': 500, 'lengthM': 200, 'reachM': 260, 'downhill': False, 'downhillM': 150, 'keep': .15, 'atLengthM': 170})
    Z = V['zones']; Z['dryBelowM'] = 0
    Z['bands'] = [{'mix': {'platane': .4, 'marronnier': .36, 'tilleul': .24}}]; Z['town'] = {'platane': .45, 'marronnier': .25, 'tilleul': .3}; Z['broadleaf'] = {'platane': .4, 'marronnier': .4, 'tilleul': .2}; Z['conifer'] = {'tilleul': 1}
    Z['grasses'] = {k: [['shortgrass', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}; Z['crowns'] = {'platane': [6.6, 5.8], 'marronnier': [5.6, 3.6], 'tilleul': [4.6, 4]}
    S['suite'] = {**S['suite'], 'trees': {'platane0': 'platane', 'platane1': 'platane', 'marronnier0': 'marronnier', 'tilleul0': 'tilleul', 'hazel': 'hazel'}, 'treesNote': 'the avenues’ planes, horse chestnuts and limes', 'clouds': .35, 'vergeCards': {'density': .1, 'outM': 8, 'tint': ['#86a052', '#95aa5c'], 'flowers': .02}}
    S['vista'] = {'rock': {'ribs': 0, 'ledges': 0, 'scree': 0, 'cuts': 0}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .8, 'boost': 1.2}, 'haze': {'strength': .55, 'rangeM': 5200, 'falloffM': 500, 'blue': .3}, 'ridgeInk': {'strength': .15, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 20, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 15000, 'airDensity': .0005, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold evening', 'clouds': 'Clouds over the roofs', 'rain': 'Wet cobbles'}}
    Zn = lambda a, b, s, **o: {'fromM': a, 'toM': b, 'surface': s, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [Zn(0, 540, 'cobble', tone=1.0, warm=.1, edges=False), Zn(540, LEPIC, 'fresh', tone=1.15, warm=.06), Zn(LEPIC, LAMARCK, 'cobble', tone=.98, warm=.12, edges=False), Zn(LAMARCK, 6880, 'worn', tone=1.2, warm=.1, patches=.3), Zn(6880, 9780, 'fresh', tone=1.15, warm=.06),
                 Zn(9780, 12260, 'cobble', tone=1.0, warm=.1, edges=False), Zn(12260, 13160, 'fresh', tone=1.15, warm=.06), Zn(13160, 13560, 'cobble', tone=1.0, warm=.12, edges=False), Zn(13560, 14560, 'fresh', tone=1.15, warm=.06), Zn(14560, END, 'cobble', tone=1.0, warm=.1, edges=False)]}
    S['verge'] = {'markers': {'units': 'km', 'style': 'fr', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['mountainRoad'].update(guardwalls=[{'fromM': 4870, 'toM': LAMARCK + 250, 'dropM': 3, 'openAtBuildingsM': 8, 'stones': ['#cfc4ab', '#c4b89d', '#d8cdb5']}])
    butte = {'preset': 'montmartre'}; hauss = {'preset': 'haussmann'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 3220, **hauss}, {'fromM': 3220, 'toM': LEPIC, **hauss, 'shops': .95}, {'fromM': LEPIC, 'toM': LAMARCK + 400, **butte}, {'fromM': LAMARCK + 400, **hauss}], reachM=2500, detailReachM=320, lowKeepM=120)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.2, 'frontM': 30, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[LEPIC, 6900]], 'forecourts': []}
    pv = lambda a, b, r, c, p='plain', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, 'cellM': 5, **o}
    S['paving'] = [pv(0, 440, 42, '#b7b0a2', 'slab'), pv(440, 560, 90, '#a39c8f', 'sett'), pv(560, LEPIC, 34, '#aaa598'), pv(LEPIC, LAMARCK, 26, '#a39a8a', 'sett'), pv(LAMARCK, 6920, 22, '#aaa598'), pv(6920, 9780, 34, '#aaa598'), pv(9780, 10080, 90, '#a39c8f', 'sett'), pv(10080, 11180, 42, '#b7b0a2', 'slab'), pv(11180, 11900, 16, '#c2b496'),
                   pv(11900, 12260, 95, '#b0a898', 'sett'), pv(12260, 13120, 13, '#aaa598'), pv(13120, 13560, 80, '#c2b79f', 'slab'), pv(13560, 14520, 20, '#b3ab9b', 'slab'), pv(14520, 14880, 95, '#b0a898', 'sett'), pv(14880, 15420, 16, '#c2b496'), pv(15420, END, 42, '#b7b0a2', 'slab')]
    row = lambda a, b, l, sp=('platane0', 'platane1'), e=11, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), **o}
    S['treeRows'] = [row(0, 400, 14, rows=2, rowM=7, scale=.8), row(680, 3170, 8.6, gap=.05, scale=.9), row(3240, 3600, 8.4), row(5870, 6770, 7.6, ('tilleul0', 'platane0'), 14, scale=.75), row(7120, 9720, 8.6, gap=.05, scale=.9), row(10120, 11120, 14, rows=2, rowM=7, scale=.8), row(11170, 11920, 13, ('marronnier0', 'platane0'), 10, rows=3, rowM=8),
                     row(9800, 10080, 74, sides='right', rows=2, rowM=9, scale=.9), row(11920, 12260, 24, ('marronnier0', 'platane0'), 10, sides='right', rows=4, rowM=9),   # ([visual review, 21 Dec] the avenues' planes round the Étoile; the Champs-Élysées gardens beside Concorde)
                     row(12340, 13100, 9, rows=1), row(13680, 14480, 11, ('tilleul0', 'marronnier0'), 10, sides='left', rows=2, rowM=8), row(14880, 15480, 13, ('marronnier0', 'platane0'), 10, rows=3, rowM=8), row(15480, END, 14, rows=2, rowM=7, scale=.8)]
    S['raceDay'] = race(FIN, END, [(0, 420, .6, 2, .75, 'Champs-Élysées'), (LEPIC, LEPIC + 520, .9, 2, .95, 'Rue Lepic'), (4480, LAMARCK + 60, .9, 3, .95, 'Butte Montmartre'), (9800, 10080, .6, 2, .8, 'Place de l’Étoile'), (13150, 13520, .5, 2, .7, 'Carrousel du Louvre'), (14620, 15220, .5, 2, .8, 'Concorde'), (FIN - 620, FIN - 260, .9, 3, .9, 'Champs-Élysées'), (FIN - 260, END, 1.2, 3, .95, 'Arrivée')],
                        ['PARIS ♥', 'LA BUTTE', 'DERNIER TOUR', 'MERCI !', 'SPRINT !', 'MONTMARTRE'], 13, kom=[(TERTRE, 'Butte Montmartre')], start=40)
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 420}, {'fromM': LEPIC, 'toM': LAMARCK + 100}, {'fromM': 14620, 'toM': END}]
    S['raceDay']['paint'] = [{'fromM': 620, 'toM': 820, 'perKm': 20, 'words': .85}, {'fromM': LAMARCK + 40, 'toM': LAMARCK + 260, 'perKm': 26, 'words': .85}]
    S['boards'] = [info(60, 'Critérium du Soir', 'Circuit de Paris', '16,3 km · Butte Montmartre'), info(LEPIC - 60, 'Rue Lepic', 'Butte Montmartre', '1,1 km · 5,5 %'), info(TERTRE - 30, 'Sacré-Cœur', 'alt. 128 m'), info(9620, 'Arc de Triomphe', 'à gauche'), info(13100, 'Louvre', 'Place du Carrousel'), info(14820, 'Champs-Élysées', 'Arrivée 1,4 km')]
    P = S['place']
    P += [pinned('fr_arc', 48.87378, 2.29504, 116.2, yAbs=58, clearM=40), pinned('fr_eiffel', 48.85837, 2.29448, 45, yAbs=33), pinned('fr_sacrecoeur', 48.88671, 2.34302, 188, yAbs=127, clearM=44, boxM=[54, 98]), pinned('fr_pyramide', 48.86103, 2.33585, 296, yAbs=33.5, clearM=90),
          pinned('fr_carrousel', 48.86173, 2.33290, 116, yAbs=33.5, clearM=75), pinned('fr_obelisque', 48.86547, 2.32113, 26, yAbs=34, clearM=12), pinned('fr_fontaine', 48.86600, 2.32152, 0, yAbs=34, clearM=12), pinned('fr_fontaine', 48.86495, 2.32075, 0, yAbs=34, clearM=12),
          at('fr_moulin', 48.88739, 2.33722, 5, 10), at('fr_moulinrouge', 48.88412, 2.33232, 9, 18)]
    # the Louvre: its two long wings from the Tuileries end, the arched passages where the ride goes under them, the pavilion behind the pyramid
    import math
    kx = 111320 * math.cos(math.radians(48.861)); B = math.radians(115.7)
    def along_wing(o, d): return o[0] + d * math.cos(B) / 111320, o[1] + d * math.sin(B) / kx
    for o, front, parts in (((48.862278, 2.3349), 205.7, (('fr_guichet', 0), *(('fr_louvre', d) for d in (-53, -101, -149, -197, 53, 101, 149, 197, 245, 293)), ('fr_pavillon', -232), ('fr_pavillon', 328))),
                            ((48.860406, 2.333565), 25.7, (('fr_guichet', 0), *(('fr_louvre', d) for d in (-53, -101, -149, 53, 101, 149, 197, 245, 293)), ('fr_pavillon', -184), ('fr_pavillon', 328)))):
        P += [pinned(a, *(round(v, 7) for v in along_wing(o, d)), front, clearM=30, boxM=[58 if a == 'fr_guichet' else 48, 20], yAbs=33.4 if a != 'fr_guichet' else 33.6) for a, d in parts]
    e0 = along_wing((48.861342, 2.334232), 262); q = math.radians(25.7)
    P += [pinned(a, round(e0[0] + d * math.cos(q) / 111320, 7), round(e0[1] + d * math.sin(q) / kx, 7), 295.7, clearM=30, yAbs=33.4) for a, d in (('fr_pavillon', 0), ('fr_louvre', 34.4), ('fr_louvre', -34.4), ('fr_louvre', 82.4), ('fr_louvre', -82.4))]
    P += [pinned('fr_grandpalais', 48.86605, 2.31255, 93, clearM=100, yAbs=33.5)]
    for a, b, l in ((20, 430, 6.2), (620, 3570, 5.6), (6970, 9740, 5.6), (10100, 11970, 6.2), (12320, 13070, 5.8), (14820, FIN - 10, 6.2)):
        for m in range(a, b, 38): P.append(put('fr_reverbere', m, 'right', l, unlessBuilt=.5))
    for m in range(LEPIC + 20, 6820, 42): P.append(put('fr_reverbere', m, R.choice(('left', 'right')), 4.9, unlessBuilt=.2))
    for m in range(13580, 14520, 38): P.append(put('fr_reverbere', m, 'right', 5.6, unlessBuilt=.5))
    street = lambda a, b, step: range(a, b, step)
    for k, m in enumerate([*street(90, 400, 95), *street(740, 3520, 150), *street(7070, 9620, 150), *street(10170, 11120, 95), *street(15480, FIN - 60, 95)]):
        P.append(put(('fr_colonne', 'fr_kiosque', 'fr_wallace', 'fr_metro')[k % 4], m, 'right', (9.4, 10, 8.6, 10.5)[k % 4], unlessBuilt=1.5, clearM=2.5))
    for m, sd in ((780, 'right'), (1400, 'right'), (2180, 'right'), (3100, 'right'), (3480, 'right'), (3720, 'left'), (3850, 'right'), (4040, 'left'), (4340, 'right'), (4620, 'left'), (4720, 'right'), (5340, 'left'), (5900, 'right'), (6220, 'left'), (6540, 'right'), (7220, 'right'), (8220, 'right'), (9220, 'right'), (10420, 'right'), (10820, 'right'), (15720, 'right'), (15970, 'right')):
        P.append(put('fr_terrasse', m, sd, 11 if m < LEPIC or m > 7000 else 7.4, unlessBuilt=.6))
    for m in (*range(12340, 13100, 6),): P.append(put('fr_balustrade', m, 'right', 11.5, facing='along', rot=90))
    for m in range(5020, 5220, 6): P.append(put('fr_balustrade', m, 'right', 5.6, facing='along', rot=90, unlessBuilt=2))
    P += [put('fr_reverbere', m, 'right', 5.6, clearM=12) for m in (7876, 14538)]   # (a kiosk's footprint in the street at each: cleared)
    P += cars(R, [(m, R.choice(('left', 'right'))) for m in (5400, 5450, 5560, 5710, 5940, 6000, 6120, 6340, 6440, 6660)])
    S['farCity'] = {'box': [2.268, 48.848, 2.366, 48.901], 'cellM': 84, 'clearM': 178, 'file': 'routes/scenes/paris-farcity.json', 'storeys': [5, 7], 'mansard': True, 'floorM': 20, 'maxBlocks': 6000, 'tiers': ['balanced', 'high'], 'lowBlocks': 1500,
                    'walls': ['#e6dece', '#ddd4c2', '#ebe5d8', '#d6ccb9', '#e2d8c6'], 'keepOut': [[48.88671, 2.34302, 130], [48.86605, 2.31255, 150], [48.85837, 2.29448, 260], [48.8611, 2.3358, 330], [48.8595, 2.3385, 260], [48.8565, 2.2985, 250]]}   # (the roofs beyond the streets that are ridden)
    S['life'] = {'kit': 'wildlife', 'name': 'Paris', 'ravens': 5, 'eagles': 0, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 50, 'bearingDeg': 296, 'side': 'left', 'pushM': 6, 'liftM': 8, 'pitchDeg': 4, 'arcM': 8, 'arcUpM': 4}   # (up the avenue: the Arc against the evening)
    S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['preview'] = {'positionM': 11070, 'camera': 'chase'}
    # [france finish, 19 Dec 2026] the real city from the map (cityBlocks), the avenues' lanes (avenue), Montmartre's and the boulevard's own fronts where they stand at your elbow (old_town)
    S.pop('buildingKit'); S['andenes']['zones'] = []; S['streetFurniture'] = False; S['vista']['haze'].update(strength=.22, rangeM=9000); S['atmosphere']['airDensity'] = .00016; S['road']['tint'] = [1.08, 1.05, .98]
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'dusk': .25, 'streetLight': 0, 'reliefM': 34, 'chunkM': 260, 'sky': {'top': '#4a84c8', 'horizon': '#e4d4bc'}, 'zones': [Q(0, LEPIC, 'haussmann'), Q(LEPIC, LAMARCK + 100, 'castizo', minM=9, maxM=17), Q(LAMARCK + 100, END + 1, 'haussmann')],
                       'far': {'file': 'routes/scenes/paris-farcity.json', 'kind': 'haussmann', 'storeys': [5, 7], 'floorM': 20, 'maxBlocks': 1800, 'tallM': 12}}
    av = lambda a, b, l, r_, wl=4, wr=8, bl='stone', br='stone': {'fromM': a, 'toM': b, 'left': l, 'right': r_, 'walkL': wl, 'walkR': wr, 'beyondL': bl, 'beyondR': br}
    S['avenue'] = {'asphalt': '#85817d', 'walk': '#aaa294', 'kerb': '#b9b1a3', 'stone': '#b0a795', 'stretches': [av(0, 430, 9, 5), av(700, 1600, 6.8, 4.4), av(2010, 3180, 6.8, 4.4), av(3260, 3600, 6.8, 4.4), av(7120, 9740, 6.8, 4.4), av(10120, 11900, 9, 5), av(15480, END, 9, 5)], 'junctions': [], 'crossings': [220, 760, 1100, 1420, 2100, 2500, 2860, 3140, 3420, 7260, 7700, 8200, 8700, 9200, 9640, 10300, 10700, 11100, 15700, 15900]}
    BC = REGIONS['paris']['houses']
    old_town(S, [(LEPIC + 14, 4600), (4960, 5130), (5400, 6520, BC, {'walkM': 4})], region='montmartre', seed=13, sun=(19, 262), baked='golden', colours={'top': '#4a84c8', 'horizon': '#e4d4bc', 'sun': '#ffd09a', 'hemiSky': '#e9e6e0', 'hemiGround': '#a3978a'}, hemiI=1.5, sunI=3.1, exposure=1.04, saturation=.97, air=.35, lines=True, bounce=.24,
             busy=[(LEPIC, 4200), (4480, 5300)], grade={'saturation': .98, 'contrast': .08, 'warm': .08, 'lift': .015, 'sun': 1.12, 'sky': 1.0}, open=[[48.88739, 2.33722, 9], [48.88671, 2.34302, 30]])
    # [paris treatment, 23 Dec 2026] each part of the lap has a file of its own (tools/paris/<area>.py: apply(S, api)); the road first, the light last
    import importlib
    S['street'] = {'kit': 'models/paris/street.json', 'kits': [], 'signals': False, 'roofs': {'nearM': 90, 'maxH': 60}, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'items': [], 'movers': []}
    S['streetPeople'] = {'seed': 75, 'zones': []}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, **o}; it = lambda asset, m, sd='right', **o: {'asset': asset, 'atM': m, 'side': sd, **o}
    api = dict(END=END, FIN=FIN, z=z, it=it, put=put, at=at, pinned=pinned, R=random.Random(1975), ROOT=I.ROOT)
    for area in ('road', 'montmartre', 'champs', 'seine', 'light'): importlib.import_module(f'paris.{area}').apply(S, api)
    if not S['place']: S['kits'] = []      # (its old landmarks are all built anew: that file need not be fetched)
    return S


from old_town import REGIONS, old_town      # [france finish, 19 Dec 2026]


SCENES = {'roubaix': roubaix, 'ventoux': ventoux, 'paris': paris}


def main():
    I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
