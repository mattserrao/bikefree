#!/usr/bin/env python3
"""[morocco, 17 Dec 2026] Writes the Morocco row's four scenes: Merzouga, the Dadès Gorge, the Tizi n'Tichka, Marrakech.

Owner, 17 Dec: "Australia and Morocco. Ask questions to define them out." Answers: the whole road to Merzouga, with a second start at the edge of the
desert; kit from tilework geometry (an invented star pattern in blue, green and saffron); snow on the peaks only and a dry road over the Tichka, with
a second start at Imouzzer; two laps of Marrakech's walls, busy at the gates and the finish, quieter between; no crowds at Merzouga but at the finish;
riders keep right. Lights as on the "Nine more regions" page: late sun and long shadows; a warm mid-morning; cool and clear; sunset and lanterns.

It stands on tools/italy_scenes.py's base and the New Zealand, Norway and South Africa rows' helpers; plants: the "maghreb" pack.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/maghreb/maghreb.py      the kits
  python3 tools/morocco_scenes.py               these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --snow 5000,6000 --cellM 300   (tichka: 2300,3000; dades: 3000,3800; merzouga: 400,90000, --cellM 500: bare rock all over)
  python3 tools/morocco_ground.py               Merzouga's ground colours and dunes (after build_places)
  python3 tools/build_far_city.py marrakech
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (17 Dec 2026); tools/morocco_walls.json: the city's walls, from OSM.
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import newzealand_scenes as N
import southafrica_scenes as ZA
import spain_scenes as E
from italy_scenes import FINISH_VIEW, ITA_CROWNS, ITA_TREES, kit, put
from france_scenes import pinned
from japan_scenes import line, near

MA, ZEL, SAF, NUIT = ['ma'], ['h', '#2456a8', '#f4eee0', '#2f7a52'], ['h', '#eaa62c', '#f4eee0', '#b8322a'], ['h', '#2f7a52', '#f4eee0', '#eaa62c']
WORDS = ['ALLEZ ALLEZ', 'YALLAH!', 'ZID ZID!', 'BRAVO', 'COURAGE', 'TBARKALLAH', 'DIMA MAGHRIB', 'SIR SIR!', 'ON Y VA', 'THÉ À L’ARRIVÉE', 'VAS-Y!']
CARS = ('ma_kar', 'ma_taxi', 'ma_karb', 'ma_kar')
SP = ('dattier', 'oranger', 'amandier', 'noyer', 'tamaris', 'genevrier')
TREES = {**ITA_TREES, **{f'{s}{i}': s for s in SP for i in (0, 1)}}
CROWNS = {**ITA_CROWNS, 'dattier': [3.4, 4], 'oranger': [1.5, 1.6], 'amandier': [2.1, 1.8], 'noyer': [4.8, 4.2], 'tamaris': [1.9, 1.6], 'genevrier': [1.7, 1.9]}
ROLES = {'snag': ['genevrier1', 'amandier1'], 'regrowth': ['amandier1', 'genevrier1'], 'fireweed': 'souci', 'log': ['schiste0', 'schiste0'], 'stump': 'schiste0', 'moss': 'herbe', 'branch': 'alfa', 'stone': 'schiste0', 'creekShrub': 'laurier', 'dryShrub': 'buisson',
         'moistShrub': ['laurier', 'genet'], 'krummholz': ['genevrier1', 'coussin'], 'chute': ['coussin', 'alfa'], 'talus': ['schiste0', 'schiste1'], 'openPlant': ['genet', 'coussin'], 'dryPlant': 'coussin', 'giants': 'noyer|cipresso|dattier', 'broadCrowns': 'noyer|olivo'}
GORGE = {**ROLES, 'log': ['gres0', 'gres0'], 'stump': 'gres0', 'stone': 'gres0', 'talus': ['gres0', 'gres1'], 'moistShrub': ['laurier', 'rosier'], 'openPlant': ['buisson', 'jujubier'], 'dryPlant': 'buisson'}
REG = {**ROLES, 'log': ['hamada0', 'hamada0'], 'stump': 'hamada0', 'stone': 'hamada0', 'talus': ['hamada0', 'hamada1'], 'snag': ['tamaris1', 'tamaris0'], 'regrowth': ['tamaris1', 'tamaris0'], 'creekShrub': 'jujubier', 'moistShrub': ['jujubier', 'buisson'], 'krummholz': ['buisson', 'jujubier'], 'chute': ['buisson', 'alfa'], 'openPlant': ['buisson', 'alfa'], 'dryPlant': 'buisson', 'moss': 'seche', 'branch': 'alfa'}
SWAP = {'alpineflowers': 'souci', 'sage': 'buisson', 'shrub0': 'genet', 'shrub1': 'coussin', 'rock0': 'schiste0', 'rock1': 'schiste1', 'fern': 'alfa', 'grass': 'herbe', 'beargrass': 'alfa', 'paintbrush': 'coquelicot', 'glacierlily': 'asphodele', 'huckleberry': 'coussin', 'lupine': 'asphodele'}
SET = {'atlas': (ROLES, {}, {'genevrier': 1}, ['alfa', 'coussin', 'herbe', 'alfa']), 'gorge': (GORGE, {'rock0': 'gres0', 'rock1': 'gres1', 'shrub0': 'rosier', 'shrub1': 'buisson', 'huckleberry': 'buisson'}, {'amandier': 1}, ['buisson', 'alfa', 'herbe', 'seche']),
       'reg': (REG, {'rock0': 'hamada0', 'rock1': 'hamada1', 'shrub0': 'jujubier', 'shrub1': 'buisson', 'grass': 'seche', 'fern': 'alfa', 'huckleberry': 'buisson'}, {'tamaris': 1}, ['buisson', 'seche', 'alfa', 'seche'])}
SET['sahara'] = ({**REG, 'creekShrub': 'buisson', 'fireweed': 'seche', 'branch': 'seche', **{k: ['buisson', 'seche'] for k in ('moistShrub', 'krummholz', 'chute', 'openPlant')}}, {**SET['reg'][1], 'shrub0': 'buisson', 'fern': 'seche', 'alpineflowers': 'seche', 'paintbrush': 'seche', 'glacierlily': 'seche', 'lupine': 'buisson', 'beargrass': 'seche'}, {'tamaris': 1}, ['buisson', 'seche', 'buisson', 'seche'])   # ([route polish] no poppies and lilies in the sand)
every, sides = range, ZA.sides


def base(rid, title, region, desc, seed, kits):
    S = N.base(rid, title, region, desc, seed, kits); S['packs'] = ['maghreb', 'italia', 'alps']; S['places'].update(powerM=0); S['biome'] = 'desert'; S['terrainBuild'].update(lakes=False, osmWater=False, inland=True); return S


def plants(land, bands, town, woods, conifer, cover, grasses, **o):
    V = N.bush(bands, town, woods, conifer, cover, grasses, **o); r, s, a, u = SET[land]
    V['zones'].update(pack='maghreb', crowns=CROWNS, alpine=a, roles=r, swap={**SWAP, **s}, under=u); return V


def wood(clouds, note, density, tint, flowers=.04): S = N.suite(clouds, note, density, tint, flowers); S.update(note='the common suite with Morocco’s grown trees', trees=TREES); return S


def race(finish, end, crowds, words, seed, flags, **o):
    R = I.race(finish, end, crowds, flags=flags, seed=seed, **o); R['labels'] = {'finish': 'ARRIVÉE', 'flamme': 'DERNIER KM', 'km': '{n} KM', 'start': 'DÉPART'}
    R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#c1272d', '#2f7a52', '#eaa62c', '#2456a8', '#f4eee0']; return R


def info(m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': 'ma', 'title': title, 'lines': list(lines), 'side': side}
def town(m, title, *lines): return {'atM': m, 'kind': 'town', 'style': 'ma', 'title': title, 'lines': list(lines)}
def alt(m, title, a=0, *lines, side='left'): return {'atM': m, 'kind': 'col', 'style': 'ma', 'title': title, 'alt': a, 'lines': list(lines), 'side': side}
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def things(name, spots, clear=5, **o): return [put(name, m, sd, l, clearM=clear, unlessBuilt=min(clear, 4), **o) for m, sd, l in spots]
def lamps(a, b, step=42, lat=5.8): return [put('ma_lantern', m, ('left', 'right')[k % 2], lat, unlessBuilt=.5) for k, m in enumerate(every(a, b, step))]
def bornes(a, b): return [put('ma_borne', m + 40, 'right', 4.9, unlessBuilt=.5) for m in every(a, b, 2000)]
def pise(R, spans, lat=8, gap=.12): return [put('ma_pise', round(m, 1), sd, lat, facing='along', rot=90, roadYM=-.1, lean=True, unlessBuilt=3) for a, b, sd in spans for m in [a + 6.1 * k for k in range(int((b - a) / 6.1))] if R.random() > gap]


def douar(R, spots):
    """Earth houses in loose groups where the map has a village but few footprints: [(m, side, how many, first row's distance)]."""
    return [put(R.choice(('ma_maison', 'ma_maisonb', 'ma_maisonc', 'ma_maison')), m + (i // 2) * 21 + R.randrange(-3, 4), sd, l + (i % 2) * 19 + R.randrange(0, 6), rot=R.randrange(-12, 13), clearM=7, unlessBuilt=5) for m, sd, n, l in spots for i in range(n)]


# ====================================================================================== Merzouga
def settle(P, rules):
    """Things that lie flat on uneven desert, moved a little along or out to where the ground is even under them, and left out where it is not (rules: model -> (half length, half depth, the unevenness it
    bears, m, how far it may move along, out, may be dropped)). The ground: tools/sources/merzouga-ground.bin.gz (tools/morocco_ground.py)."""
    import gzip, numpy as np
    G = np.frombuffer(gzip.open(os.path.join(I.ROOT, 'tools', 'sources', 'merzouga-ground.bin.gz')).read(), '<i2').reshape(-1, 47) / 100; out = []; U, V = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 4))
    def h(m, o): u, v = np.clip(m / 10, 0, G.shape[0] - 1.01), np.clip((o + 92) / 4, 0, 45.99); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; return (G[i, j] * (1 - a) + G[i + 1, j] * a) * (1 - b) + (G[i, j + 1] * (1 - a) + G[i + 1, j + 1] * a) * b
    for p in P:
        r = rules.get(p['asset'])
        if not r or p.get('atM') is None: out.append(p); continue
        L, W, tol, along_, out_, drop = r; s = p.get('scale', 1); sg = 1 if p['side'] == 'right' else -1; best = None
        for dm in sorted({k * along_ / 4 for k in range(-4, 5)}, key=abs):
            for dl in (0, out_ / 2, out_):
                for dr in (0, -12, 12, -24, 24) if drop and W < L * .8 else (0,):
                    t = math.radians(p.get('rot', 0) + dr - (90 if p.get('facing') == 'along' else 0)); l = p['lateralM'] + dl; a = U * L * s; b = V * W * s; 
                    if (l + a * math.sin(t) * sg + b * math.cos(t)).min() < 5.2: continue
                    y = h(p['atM'] + dm + a * math.cos(t) - b * math.sin(t), sg * (l + a * math.sin(t) * sg + b * math.cos(t))); c = float(h(np.array(p['atM'] + dm), np.array(sg * l))); e = float(max(y.max() - c, c - y.min())) + .02 * (abs(dm) / along_ + dl / max(out_, 1) + abs(dr) / 24)
                    if best is None or e < best[0]: best = (e, dm, dl, dr)
        if best is None: best = (0, 0, 0, 0)
        if best[0] > tol * max(1, s) and drop: continue
        q = {**p, 'atM': round(p['atM'] + best[1], 1), 'lateralM': round(p['lateralM'] + best[2], 1)}
        if p.get('rot') is not None or best[3]: q['rot'] = round(p.get('rot', 0) + best[3], 1)
        if p['asset'] in ('ma_pierres', 'ma_dalle'): q['y'] = round(-best[0] * .3, 2)
        out.append(q)
    return out


def merzouga():
    """[route polish, 18 Dec 2026] Six chapters: Rissani's arcades; the walls, ksour and palms of the Tafilalet (to km 6.5); ochre gravel and table hills; the tamarisks of a dry
    river (km 13.6); the black hammada (to km 21); sand, first in streaks, then in dunes, to the foot of the Great Dune. The light goes with them, from a clear afternoon to a low
    sun. The ground's colours and the dunes' places: tools/morocco_ground.py; their models: tools/blender/maghreb/sahara.py."""
    END = (len(line('merzouga')) - 1) * 10; FIN = END - 60; R = random.Random(151); TRE, VIEW, REG_, AFR, HAS = 8130, 19530, 14700, 31140, 32600
    S = base('merzouga', 'Merzouga', 'Drâa-Tafilalet, Morocco',
             'To the sand. Out of the date market and the great gate of Rissani, past earth walls and palms, and into the open: ochre gravel, black stones, a road like a ruled line. A thin pink thread lies on the horizon and never stops growing. On the way a caravan drinks at the great well, a lone doorway stands on the plain, and a wall of blown sand closes over the road and lets go again beside a lake full of flamingos. Then the dunes of Erg Chebbi are beside you, and over you: the road bends round the foot of the Great Dune into the last sun, to white tents, drums and a sky of paper lanterns.', 15101, ['models/maghreb/merzouga.json', 'models/maghreb/sahara.json', 'models/fronts/ma.json'])
    S['treelineM'] = 4000; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=420, footprints=['osm', 'ms'], trimM=5.4); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'wind over gravel, a moped a long way off; drums and a crowd at the dunes', 'base': {'woods': .05, 'open': .5}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'tune': {'elev': 36, 'az': 214, 'top': '#3f84cc', 'horizon': '#dce6e8', 'sun': '#fff0d4', 'hemiSky': '#eaf0f4', 'hemiGround': '#cbab86', 'sunI': 1.8, 'hemiI': 1.05, 'exposure': 1.1}}
    S['rideLight'] = [{'fromM': 13500, 'toM': 25500, 'to': {'elev': 30, 'az': 220, 'top': '#4480c4', 'horizon': '#e9dece', 'sun': '#ffe6bc', 'sunI': 1.8, 'exposure': 1.14, 'hemiSky': '#e8eaf0', 'hemiGround': '#cca884', 'hemiI': 1.08}}, {'fromM': 27000, 'toM': END - 1500, 'to': {'elev': 24, 'az': 224, 'top': '#4a7cc0', 'horizon': '#f1d7bc', 'sun': '#ffd6a0', 'sunI': 1.95, 'exposure': 1.14, 'hemiSky': '#e0e2f0', 'hemiGround': '#c89c74', 'hemiI': 1.12}}]
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.04, 'contrast': .09, 'warm': 0, 'lift': .015, 'sun': 1.1, 'sky': 1.02}}
    S['palette'] = {**S['palette'], 'desert': 1, 'grass': '#dcb294', 'meadow': '#e6bc9e', 'rock': '#8c5f48', 'cliff': '#84624a', 'cutRock': '#a0764e', 'scree': '#40352f', 'sand': '#d9965a', 'water': '#4f7a7c', 'shallowWater': '#8a9a84', 'forest': '#c0a07c', 'canopy': '#8f7f50', 'shrub': '#d4ab88', 'hay': '#ffc8a0', 'farmland': '#86a04e', 'village': '#f8cdaa', 'villageAmount': .8, 'farTint': '#c9aeb0', 'farTintAmount': .3, 'alpineScree': 0, 'turfNeutral': 1}
    S['vegetation'] = plants('sahara', [{'mix': {'tamaris': .8, 'dattier': .2}}], {'dattier': .7, 'tamaris': .2, 'olivo': .1}, {'dattier': .85, 'tamaris': .15}, {'tamaris': 1}, ('buisson', 'seche', 'buisson', 'seche'), [['seche', 1]], forestDensity=.3, vergeDensity=.2, coverBoost=.8, coverScale=[.45, .95], rockTint=False); S['vegetation']['zones']['flowers'] = {z: ['buisson', 'seche', 'buisson'] for z in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    S['vegetation']['windows'].update(at=[9600, 16800, 20400, 24000, 27600, 30600, 33600, 35200]); S['viewLanes'] = [{'fromM': 26000, 'toM': END, 'widthM': 80}]
    S['suite'] = wood(.16, 'date palms and tamarisks in the Tafilalet, then gravel and thorn', .05, ['#c8a878', '#bc9a6c', '#d0b084', '#b09a70'], 0)
    S['vista'] = {'rock': {'ribs': .6, 'ledges': .6, 'scree': .5, 'cuts': .5}, 'meadow': {'mottle': .35}, 'forest': {'crowns': .2, 'boost': 1}, 'haze': {'strength': .16, 'rangeM': 26000, 'falloffM': 700, 'blue': .2}, 'clouds': {'count': 7, 'minM': 8000, 'maxM': 19000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 80000, 'airDensity': .00004, 'airFalloff': .0018, 'haze': .12}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late sun, long shadows', 'clouds': 'High cloud from the Atlas', 'rain': 'One shower a year'}}
    S['farLand'] = {'file': 'routes/scenes/merzouga-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 70000}; S['water'] = {'lakeReachM': 1000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .16, 'pavedM': 6.6, 'centre': .9, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 2400, tone=1.14, pavedM=7, centre=1, patches=.2), w(2400, 30000, patches=.25), w(30000, END, surface='fresh', tone=1.14, warm=.12, centre=1)]}
    S['groundMesh'].update(easeM=[7, 26], fineRoad=True); S['mountainRoad'].update(guardwalls=[], culverts={'fromM': 2600, 'toM': FIN - 300, 'minDepthM': 1.8, 'maxCount': 14}, chevrons={'fromM': 99999, 'chevronDeg': 60})
    S['poles'] = {'side': 'right', 'spacingM': 64, 'lateralM': 14, 'fromM': 1300, 'toM': 13000}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#c09468', 'rail': '#dcb88c'}
    S['buildingKit'] = kit([{'preset': 'ksour'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 1200]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 1150, 'reachM': 16, 'color': '#c39c78', 'pattern': 'plain'}, {'fromM': FIN - 420, 'toM': END, 'reachM': 20, 'color': '#cfa274', 'pattern': 'plain'}]
    S['lookouts'] = [{'atM': VIEW, 'side': 'left', 'widthM': 13, 'lengthM': 54, 'style': 'asphalt'}, {'atM': 16050, 'side': 'right', 'widthM': 14, 'lengthM': 70, 'style': 'asphalt'}]
    PA, TA = ('dattier0', 'dattier1'), ('tamaris0', 'tamaris1', 'tamaris0')
    grove = lambda a, b, sd, e=4, l=10, to=75, **o: N.row(a, b, l, sd, PA, e, latToM=to, scale=o.pop('scale', 1), **o)
    S['treeRows'] = [N.row(60, 1150, 27, 'both', PA, 17, rows=2, rowM=9), grove(1180, 2350, 'right'), grove(1180, 1600, 'left', 6), grove(2050, 2760, 'left'), grove(3150, 3900, 'right', 6), grove(3350, 4000, 'left', 6), grove(4350, 4990, 'both', 5), grove(5250, 6100, 'left', 12, 14, 110), grove(5500, 6500, 'right', 17, 16, 130),
                     N.row(4900, 5160, 9, 'both', TA, 7, latToM=60), N.row(13360, 13960, 9, 'both', TA, 5, latToM=80), N.row(20230, 20480, 9, 'both', TA, 8, latToM=90), N.row(27080, 27330, 9, 'both', TA, 8, latToM=70), N.row(8000, 8300, 12, 'left', PA, 14, latToM=40),
                     grove(32150, 33150, 'left', 8, 24, 80), grove(FIN - 900, END, 'left', 9, 17, 70), N.row(FIN - 700, END, 12, 'right', PA, 16)]
    S['raceDay'] = race(FIN, END, [(FIN - 460, FIN - 120, .9, 2, .93, 'Merzouga'), (FIN - 120, END, 1.4, 3, .97, 'Arrivée')], ['ERG CHEBBI', 'LES DUNES!', 'SABLE'], 151, [MA, SAF, MA, ZEL, MA])
    S['boards'] = [info(120, 'قوافل الجنوب|Classique des Caravanes', f'{END / 1000:.1f} km'), town(60, 'الريصاني|Rissani'), info(2500, 'مرزوكة|Merzouga', '34 km'), info(TRE - 100, 'تافيلالت|Tafilalet'), alt(REG_, 'الحمادة|Hamada', 742), info(26000, 'مرزوكة|Merzouga', '10 km'), town(HAS - 300, 'حاسي لبيض|Hassilabied'), alt(34200, 'عرق الشبي|Erg Chebbi', 0, 'Dunes'), town(35300, 'مرزوكة|Merzouga'), info(FIN - 400, 'Arrivée', '0,4 km')]
    P = S['place']; P += [put('ma_bab', 260, 'right', 0, facing='along', rot=0, overRoad=True, clearM=8, roadYM=0, unlessBuilt=0)]
    # Rissani: arcades with shops on both sides, houses between them, a minaret over the roofs; the last ones stand apart
    for sd, row in (('left', (34, 'souk', 64, 'darh', 86, 'souk', 112, 'souk', 141, 'darh', 168, 'souk', 198, 'darh', 222, 'dar', 300, 'souk', 326, 'souk', 355, 'darh', 384, 'souk', 412, 'darh', 450, 'souk', 478, 'dar', 580, 'souk', 610, 'darh', 640, 'dar', 690, 'souk', 730, 'darh', 790, 'darh', 850, 'dar', 930, 'souk', 1010, 'darh', 1080, 'dar')),
                    ('right', (40, 'souk', 68, 'darh', 96, 'souk', 124, 'dar', 150, 'souk', 176, 'souk', 205, 'darh', 230, 'darh', 296, 'dar', 322, 'souk', 350, 'souk', 380, 'darh', 408, 'souk', 440, 'darh', 462, 'souk', 494, 'dar', 590, 'souk', 620, 'souk', 655, 'darh', 710, 'darh', 760, 'souk', 820, 'dar', 880, 'dar', 960, 'darh', 1040, 'dar', 1110, 'dar'))):
        P += [put(n if n[:3] == 'fr_' else 'ma_' + n, m, sd, 11.6 if n == 'souk' else 13.2, clearM=9) for m, n in zip(row[::2], row[1::2])]
    P += [put(R.choice(('ma_dar', 'ma_darh', 'ma_darh')), m + R.randrange(-6, 7), sd, l + R.randrange(0, 9), rot=R.randrange(-20, 21), unlessBuilt=7) for sd in ('left', 'right') for m in every(60, 1100, 34) for l in (38, 64) if R.random() < .72 and not 480 < m < 570]
    P += [put('ma_mosque', 520, 'left', 34, clearM=14), put('ma_kasbah', 1180, 'right', 46, clearM=14, rot=12)]
    # the Tafilalet: old walls close to the road, the ksour behind them, gardens
    walls_ = lambda spans: [put('ma_mur', round(m, 1), sd, round(l + .5 * math.sin(m / 31), 1), facing='along', rot=90, roadYM=-.1, lean=True, scale=round(R.uniform(.85, 1.15), 2), unlessBuilt=3) for a, b, sd, l in spans for m in [a + 12 * k for k in range(int((b - a) / 12))] if R.random() > .1]
    P += walls_([(1230, 1640, 'left', 8), (1500, 2340, 'right', 8.6), (2060, 2420, 'left', 8.2), (2500, 2780, 'left', 10), (3060, 3560, 'right', 8.2), (3420, 3960, 'left', 8.4), (4400, 4860, 'right', 9), (4460, 4760, 'left', 8.4), (5320, 5640, 'left', 11)])
    P += [put('ma_ksar', 1840, 'left', 52, clearM=40), put('ma_ksar', 2900, 'left', 60, clearM=40, rot=-8), put('ma_ksar', 4180, 'right', 58, clearM=40, rot=6), put('ma_kasbah', 3000, 'right', 30, clearM=14, rot=-10), put('ma_kasbah', 4140, 'left', 34, clearM=14, rot=15), put('ma_mosque', 5800, 'left', 58, clearM=12)]
    P += [put(R.choice(('ma_dar', 'ma_darh', 'ma_darh')), m + R.randrange(-8, 9), sd, l + R.randrange(0, 12), rot=R.randrange(-25, 26), clearM=6, unlessBuilt=5) for sd, ms, ls in (('right', (2420, 2460, 2500, 2560), (22, 46)), ('left', (3140, 3180, 3230), (20, 42)), ('right', (3640, 3700, 5180, 5230), (20, 44)), ('left', (5690, 5740, 5800, 5860, 5920), (24, 92)), ('right', (6050, 6110), (26, 48))) for m in ms for l in ls]
    # gravel: the spoil rings of the old water galleries, table hills, ledges, and the stone pavement that closes up into the black hammada
    P += [put('ma_khettara', m, sd, l, facing='along', rot=90 + t, unlessBuilt=2) for m, sd, l, t in ((6760, 'right', 20, 8), (6848, 'right', 26, 8), (6936, 'right', 33, 8), (7024, 'right', 40, 8), (7160, 'left', 34, -9), (7248, 'left', 26, -9), (7336, 'left', 19, -9), (33300, 'right', 26, 0), (33386, 'right', 26, 0), (33472, 'right', 27, 0))]
    P += [put('ma_gara', m, sd, l, rot=t, scale=s, y=-1) for m, sd, l, t, s in ((7900, 'left', 520, 20, 1.5), (9700, 'left', 900, -10, 2.2), (9900, 'right', 330, 30, 1.1), (11400, 'left', 240, 70, .8), (12300, 'right', 640, 10, 1.9), (15600, 'right', 300, -30, 1.2), (16500, 'left', 700, 15, 1.8), (17900, 'right', 190, 80, .75), (18500, 'right', 900, 25, 2.4), (21800, 'right', 520, -15, 1.6), (25400, 'right', 1100, 0, 2.3), (29500, 'right', 1300, 20, 2.6))]
    P += [put('ma_dalle', m, sd, l, rot=t, scale=s, unlessBuilt=3) for m, sd, l, t, s in ((8600, 'right', 26, 10, 1), (10350, 'left', 22, -8, 1.1), (10392, 'left', 27, 14, .9), (11000, 'right', 24, 0, 1.2), (12050, 'right', 19, 8, 1), (12090, 'right', 22, -12, 1.2), (12900, 'left', 24, 12, 1.2), (15300, 'left', 18, 10, 1), (15342, 'left', 24, -10, 1.3), (16150, 'right', 17, 6, 1), (16900, 'left', 22, 0, 1.4), (17300, 'left', 18, 14, 1), (18200, 'left', 20, -14, 1.3), (18240, 'left', 27, 8, 1.2), (19050, 'right', 18, 0, 1.2), (20800, 'right', 22, 10, 1.3), (21500, 'left', 26, -6, 1), (22300, 'right', 24, 12, 1))]
    q = lambda m: next((v for a, b, v in ((7300, 8700, .45), (8700, 10100, .08), (10100, 11700, .85), (11700, 13000, .35), (14400, 16500, .9), (16500, 17700, .12), (17700, 19200, .6), (19200, 20100, .45), (20900, 22300, .5), (22300, 23700, .08), (24900, 25900, .6)) if a <= m < b), 0)
    P += [put('ma_pierres', m + R.randrange(-14, 15), sd, round(14 + R.random() ** 1.8 * 30, 1), rot=R.randrange(-9, 10) + 180 * (R.random() < .5), scale=round(R.uniform(.9, 1.6), 2), unlessBuilt=2) for sd in ('left', 'right') for m in every(7300, 26000, 35) if R.random() < q(m) and not (VIEW - 60 < m < VIEW + 60)]
    P += [put('ma_pierres', m + R.randrange(-8, 9), sd, 10.6, rot=R.randrange(-2, 3) + 180 * (R.random() < .5), scale=round(R.uniform(.85, 1.0), 2), unlessBuilt=2) for sd in ('left', 'right') for m in every(7400, 25500, 31) if R.random() < q(m) and not (VIEW - 60 < m < VIEW + 60)]   # (and close by the road)
    # the Erg Chebbi (tools/morocco_erg.json)
    P += [pinned(a, la, lo, -rot, scale=sc, **({'yAbs': y} if y is not None else {'y': round(-.3 * sc, 2)}), **({'clearM': 26 * sc} if a == 'ma_dunebarkhan' and sc > .5 else {})) for a, la, lo, rot, sc, y in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'morocco_erg.json')))]
    # people of the road: an inn and its palms at km 8, nomad camps, herds, a lay-by with the first real view of the dunes, Hassilabied and Merzouga under them
    P += [put('ma_auberge', TRE, 'left', 34, clearM=18), put('ma_dar', TRE + 60, 'left', 24, clearM=8), put('ma_darh', TRE + 95, 'left', 30, clearM=8)]
    P += [put('ma_tent', m, sd, l, rot=t, unlessBuilt=4) for m, sd, l, t in ((13480, 'right', 30, 10), (13510, 'right', 44, -20), (13800, 'left', 34, 15), (17560, 'left', 30, 0), (9880, 'left', 24, 12), (18110, 'right', 24, -10), (20250, 'right', 24, 10), (23380, 'left', 22, 10), (23410, 'left', 34, -25), (23440, 'left', 24, 30), (28300, 'left', 30, 0), (30300, 'left', 36, 12), (30330, 'left', 46, -18))]
    P += things('ma_caravan', ((10250, 'right', 11), (11150, 'right', 12), (18330, 'left', 11), (15850, 'left', 13), (22650, 'right', 12), (25250, 'left', 12), (27900, 'left', 14), (29600, 'right', 13), (31500, 'left', 14), (33500, 'left', 14), (35050, 'left', 15), (FIN - 150, 'left', 30)), 12, facing='along', rot=90) + things('ma_camels', ((7620, 'right', 12), (20980, 'right', 12), (VIEW + 46, 'left', 18), (17600, 'left', 20), (23350, 'left', 15), (30270, 'left', 20), (31700, 'left', 24), (34600, 'left', 24), (FIN - 40, 'left', 26)), 6) + things('ma_well', ((9820, 'left', 11), (20180, 'right', 11), (6300, 'right', 16), (13760, 'right', 15), (12420, 'left', 11), (16900, 'right', 13), (18900, 'left', 13), (21350, 'right', 18), (23470, 'left', 14), (28340, 'left', 17)), 4)
    P += things('ma_fossils', ((11620, 'left', 12), (5220, 'right', 12), (9300, 'right', 13), (VIEW - 14, 'left', 18), (16080, 'right', 12), (20600, 'left', 12), (26700, 'left', 12)), 5) + things('ma_stall', ((VIEW + 8, 'left', 18),), 4) + things('ma_goats', ((7080, 'left', 12), (9850, 'left', 14), (18060, 'right', 13), (20215, 'right', 14), (4900, 'left', 18), (12440, 'left', 19), (13560, 'left', 16), (17530, 'left', 17), (23500, 'left', 20), (16930, 'right', 20), (18930, 'left', 20), (25900, 'right', 16)), 6) + things('ma_donkey', ((900, 'right', 8.6), (2440, 'left', 8.5), (3600, 'right', 7.4), (32300, 'right', 8.6)), 3, facing='along', rot=90)
    P += [put('ma_ruine', m, sd, l, rot=t, clearM=20) for m, sd, l, t in ((10750, 'left', 30, 8), (14950, 'right', 32, -10), (22000, 'left', 34, 14))] + [put('ma_chateau', m, sd, l, clearM=5) for m, sd, l in ((8310, 'left', 18), (16150, 'left', 20), (21380, 'left', 22), (32380, 'left', 24))]
    P += [put('ma_lorry', 16020, 'right', 11, facing='along', rot=90, clearM=3), put('ma_lorry', 16036, 'right', 15, facing='along', rot=270, clearM=3), put('ma_dar', 16062, 'right', 24, clearM=8), put('ma_stall', 16096, 'right', 11, clearM=3), put('ma_lorry', 24300, 'left', 9.5, facing='along', rot=90, clearM=3)]   # a truck stop on the black plain
    P += [put('ma_auberge', m, sd, l, clearM=18, unlessBuilt=12) for m, sd, l in ((32080, 'left', 36), (32720, 'left', 40), (33100, 'left', 44), (35300, 'left', 40), (35500, 'left', 40), (35760, 'right', 38), (36150, 'left', 42))] + [put('ma_kasbah', m, sd, l, clearM=14, rot=t) for m, sd, l, t in ((32480, 'left', 46, 10), (35960, 'left', 46, 8))] + [put('ma_haima', m, sd, l, clearM=10, unlessBuilt=6) for m, sd, l in ((31750, 'left', 34), (33450, 'left', 34), (34950, 'left', 36))]
    P += [put(R.choice(('ma_dar', 'ma_darh', 'ma_darh')), m + R.randrange(-6, 7), sd, l + R.randrange(0, 10), rot=R.randrange(-18, 19), clearM=7, unlessBuilt=5) for sd, a, b, st, ls in (('right', 31060, 31300, 60, (26,)), ('right', 32400, 32960, 40, (20, 46)), ('left', 32400, 32680, 52, (22,)), ('right', 34260, 34480, 44, (22, 46)), ('right', 35240, 35700, 34, (18, 42, 66)), ('right', 35840, FIN - 130, 30, (16, 40)), ('left', 35600, 35900, 52, (18,)), ('left', FIN - 420, FIN - 200, 44, (20,))) for m in every(a, b, st) for l in ls]
    P += [put('ma_mosque', 32860, 'right', 66, clearM=12), put('ma_souk', FIN - 250, 'right', 13, clearM=10), put('ma_souk', FIN - 222, 'right', 13, clearM=10), put('ma_souk', FIN - 290, 'left', 13, clearM=10)]
    P += [put('ma_lorry', 1500, 'right', 9, facing='along', rot=90, clearM=5, unlessBuilt=2), put('ma_lorry', VIEW - 18, 'left', 9, facing='along', rot=90, clearM=3, unlessBuilt=0)] + [put('ma_borne', m + 40, 'right', 4.9, unlessBuilt=.5) for m in every(2000, 36000, 1000)]
    P += [put('ma_stall', m, sd, 8.8, clearM=3) for m, sd in ((76, 'left'), (136, 'right'), (152, 'left'), (340, 'left'), (366, 'right'), (424, 'right'), (626, 'left'), (FIN - 100, 'right'), (FIN - 30, 'right'))] + [put('ma_pottery', m, sd, 8.8, clearM=3) for m, sd in ((FIN - 65, 'right'),)] + [put('ma_flag', m, sd, 8, unlessBuilt=2) for m, sd in ((22, 'right'), (238, 'left'), (FIN - 26, 'left'), (FIN - 26, 'right'), (FIN - 160, 'right'))]
    P += lamps(52, 1200, 44) + lamps(35400, END - 20, 44) + parked(R, [(m, R.choice(('left', 'right'))) for m in (100, 186, 330, 420, 640, 800, 980, 1120, TRE + 40, 9330, 31150, 32560, 33060, 35640, 35700, 35900, FIN - 340, FIN - 328, FIN - 316)], kinds=CARS + ('ma_quatre', 'ma_quatre')) + [put('ma_quatre', VIEW + k, 'left', 8.5, facing='along', rot=r, clearM=2) for k, r in ((-4, 4), (4, 176), (20, -5))]
    S['place'] = settle(P, {'ma_pierres': (12, 5, .6, 16, 8, True), 'ma_dalle': (19, 5, .8, 60, 12, False), 'ma_khettara': (40, 6, .8, 60, 16, False), 'ma_tent': (6, 4, .4, 24, 10, False), 'ma_haima': (11, 6, .6, 24, 10, False), 'ma_camels': (4, 2.5, .3, 24, 8, False), 'ma_caravan': (9, 1, .4, 60, 3, False), 'ma_goats': (5, 2.5, .3, 24, 8, False)})
    S['life'] = {'kit': 'wildlife', 'name': 'Erg Chebbi', 'ravens': 3, 'eagles': 1, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 62, 'side': 'left', 'pushM': 10, 'liftM': 9, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 33200, 'camera': 'chase'}
    import merzouga as MZ; return MZ.dress(S, dict(END=END, FIN=FIN, row=N.row))      # [merzouga treatment, 26 Dec 2026] its own parts: tools/merzouga/


# ====================================================================================== the Dadès Gorge
def dades():
    END = (len(line('dades')) - 1) * 10; FIN = END - 60; R = random.Random(152); YOU, IBR, SIN, ARB, OUD, HAI = 7870, 10290, 17250, 18090, 25050, 28100
    S = base('dades', 'Dadès Gorge', 'Drâa-Tafilalet, Morocco',
             'The road of a thousand kasbahs. Up the Dadès from Boumalne, with a ribbon of green below — barley, almonds in flower, hedges of roses — and red rock over it. Earth towers stand at every bend; at Tamellalt the cliff itself turns into a wall of giant fingers. Then the valley shuts, the road rears up, and the last two kilometres are the ones on every postcard: hairpin on hairpin, stacked up the side of the gorge to the terrace at the top.', 15202, ['models/maghreb/dades.json'])
    S['treelineM'] = 4000; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=320, footprints=['osm', 'ms'], trimM=5.4); S['terrainBuild'].update(padM=8000)
    S['sound'] = {'note': 'the Dadès over its stones, bulbuls in the almonds, a donkey; the crowd’s echo off the walls', 'base': {'woods': .3, 'open': .34}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 36, 'az': 128}, 'windowM': 6000, 'tune': {'exposure': 1.14, 'top': '#2f74c4', 'horizon': '#f0dcc0', 'sun': '#ffe6b8', 'hemiSky': '#ece8e2', 'hemiGround': '#b89478', 'hemiI': 1.4, 'sunI': 1.25}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.03, 'contrast': .08, 'warm': .03, 'lift': .02, 'sun': 1.08, 'sky': 1.04}}
    S['palette'] = {**S['palette'], 'grass': '#b48258', 'meadow': '#ac8a58', 'rock': '#a8735a', 'cliff': '#9c6a52', 'cutRock': '#ac7a60', 'scree': '#ac8066', 'sand': '#c09878', 'water': '#5a8a80', 'shallowWater': '#8fae94', 'forest': '#8a9454', 'canopy': '#7c8a4c', 'shrub': '#a08a58', 'hay': '#b8a060', 'farmland': '#86a050', 'village': '#bc8660', 'villageAmount': .5, 'farTint': '#b898a0', 'farTintAmount': .34, 'alpineScree': .6, 'snow': '#f6f3ee', 'turfNeutral': .95}
    S['snowLineM'] = 3300
    S['vegetation'] = plants('gorge', [{'mix': {'amandier': .45, 'noyer': .3, 'olivo': .1, 'tamaris': .15}}], {'amandier': .4, 'noyer': .3, 'olivo': .15, 'cipresso': .15}, {'amandier': .5, 'noyer': .5}, {'tamaris': 1}, ('buisson', 'alfa', 'rosier', 'seche', 'buisson', 'herbe', 'laurier', 'alfa', 'coquelicot', 'seche'), [['seche', .45], ['alfa', .75], ['herbe', 1]], forestDensity=.5, vergeDensity=.6, coverBoost=1.5, coverScale=[.6, 1.1])
    S['vegetation']['windows'].update(at=[2000, 4400, 6600, YOU, 12600, 14600, 16200, SIN, ARB, 21000, 23400, 26600, HAI, 28900]); S['viewLanes'] = [{'fromM': 6500, 'toM': END, 'widthM': 26}]
    S['suite'] = wood(.22, 'almonds in flower, walnuts and figs by the river, rose hedges along the fields', .24, ['#b89a5c', '#a89a54', '#c4a868', '#98984e'], .08)
    S['vista'] = {'rock': {'ribs': 1.1, 'ledges': 1.4, 'scree': .6, 'cuts': .8}, 'meadow': {'mottle': 1.2}, 'forest': {'crowns': .4, 'boost': 1.1}, 'haze': {'strength': .2, 'rangeM': 20000, 'falloffM': 1200, 'blue': .25}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 9, 'minM': 7000, 'maxM': 18000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 7000, 'fogFarM': 90000, 'airDensity': .00006, 'airFalloff': .0012, 'haze': .22}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Warm mid-morning', 'clouds': 'Cloud off the Atlas', 'rain': 'Spring rain'}}
    S['farLand'] = {'file': 'routes/scenes/dades-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 90000}; S['water'] = {'lakeReachM': 1000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .16, 'pavedM': 5.8, 'centre': .7, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 1400, pavedM=6.8, centre=1, tone=1.14), w(1400, SIN, patches=.35), w(SIN, HAI, patches=.45, pavedM=5.6, centre=.5), w(HAI, END, surface='fresh', tone=1.14, pavedM=5.8, centre=1)]}
    S['groundMesh'].update(easeM=[6.5, 24], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': .9, 'parapetM': .5, 'color': '#a47a64', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Les lacets du Dadès', 'fromM': 26700, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': SIN, 'toM': END - 400, 'density': .3}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 1600, 'toM': 27900, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#a88470', '#9c7862', '#b4927c']}], culverts={'fromM': 1600, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 14}, chevrons={'fromM': 1500, 'chevronDeg': 70})
    S['poles'] = {'side': 'right', 'spacingM': 50, 'lateralM': 6.8, 'toM': 25500}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#b47a54', 'rail': '#cc9870'}
    S['buildingKit'] = kit([{'preset': 'ksour'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.8, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 700]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 110, 'reachM': 15, 'color': '#c4946c', 'pattern': 'slab'}, {'fromM': FIN - 70, 'toM': END, 'reachM': 13, 'color': '#bc7c54', 'pattern': 'plain'}]
    S['treeRows'] = [N.row(60, 800, 8.4, 'both', ('olivo0', 'oranger0'), 18, scale=.9)]
    S['raceDay'] = race(FIN, END, [(0, 140, .5, 2, .8, 'Boumalne Dadès'), (SIN - 40, SIN + 40, .3, 1, .82, 'Doigts de singe'), (OUD - 40, OUD + 50, .3, 2, .84, 'Aït Oudinar'), (28380, 28520, .8, 2, .92, 'Les lacets'), (FIN - 420, FIN - 120, 1.0, 2, .94, 'Les lacets'), (FIN - 120, END, 1.3, 3, .97, 'Arrivée')], ['LES LACETS', 'DADÈS ♥', 'LES ROSES', 'TIMZZILLITE'], 152, [MA, ZEL, MA, NUIT, MA], kom=[(FIN - 20, 'Les lacets du Dadès')])
    S['boards'] = [info(60, 'وادي الورود|Course des Roses', f'{END / 1000:.1f} km'), town(260, 'بومالن دادس|Boumalne Dadès'), info(1500, 'مضايق دادس|Gorges du Dadès', '27 km'), town(YOU - 150, 'آيت يول|Aït Youl'), alt(SIN - 60, 'أصابع القرد|Doigts de singe'), alt(ARB - 80, 'قصبة آيت أربي|Kasbah Aït Arbi'), town(OUD - 160, 'آيت أودينار|Aït Oudinar'), alt(HAI - 200, 'منعرجات دادس|Les lacets', 0, 'Virages'), alt(FIN - 40, 'تيمزيليت|Timzzillite', 1804)]
    P = S['place']; up, dn = sides('dades'); near_ = lambda m, l: ('right' if l > 0 else 'left', abs(l))
    P += [pinned('ma_fingers', la, lo, b, clearM=34, scale=s) for la, lo, b, s in ((31.44935, -5.96700, 262, 1.5), (31.4508, -5.9664, 250, 1.3), (31.4478, -5.9676, 275, 1.25), (31.4522, -5.9652, 245, 1.1))]
    P += [put('ma_kasbah', m, sd, l, clearM=12, unlessBuilt=7) for m, sd, l in ((2200, up(2200), 34), (YOU + 120, 'right', 40), (IBR, 'right', 46), (13060, up(13060), 32), (ARB, 'right', 44), (18400, 'right', 60), (22860, 'left', 34), (25300, up(25300), 32))] + [put('ma_kasbahb', m, sd, l, clearM=11, unlessBuilt=7) for m, sd, l in ((5600, up(5600), 36), (12000, up(12000), 34), (ARB + 130, 'right', 78), (20800, up(20800), 32))]
    P += douar(R, [(700, 'left', 6, 20), (1700, 'right', 6, 20), (YOU - 60, 'right', 10, 20), (9300, 'right', 8, 24), (IBR - 100, 'right', 8, 22), (12300, 'right', 8, 24), (15640, 'right', 10, 20), (17760, 'left', 6, 18), (18500, 'right', 8, 18), (19600, 'left', 8, 20), (21300, 'right', 8, 20), (22780, 'left', 10, 20), (24500, 'left', 6, 18), (25500, 'left', 8, 22), (26100, 'right', 6, 18)])
    P += [put('ma_ksar', 3600, dn(3600), 150, clearM=42, unlessBuilt=18), put('ma_ksar', 15000, dn(15000), 130, clearM=42, unlessBuilt=18), put('ma_mosque', 620, 'right', 28, clearM=12, unlessBuilt=7), put('ma_mosque', 22700, 'left', 40, clearM=12, unlessBuilt=7), put('ma_inn', FIN + 30, 'right', 19, clearM=12, unlessBuilt=6), put('ma_inn', OUD + 120, up(OUD + 120), 18, clearM=12, unlessBuilt=7)]
    P += things('ma_rugs', ((340, 'left', 9.5), (ARB - 130, 'left', 9.5), (SIN + 30, 'right', 10), (25900, up(25900), 9.5), (FIN - 50, 'left', 9.5)), 5) + things('ma_goats', ((4700, up(4700), 16), (11600, up(11600), 16), (19500, up(19500), 16), (27000, up(27000), 14)), 6) + things('ma_donkey', ((1100, 'right', 8), (8600, 'right', 8), (16300, 'left', 8), (23900, 'right', 8)), 3, facing='along') + things('ma_tent', ((9600, dn(9600), 40),), 7)
    P += [put('ma_lorry', 6200, 'right', 9, facing='along', clearM=5, unlessBuilt=2)] + pise(R, [(900, 1400, 'left'), (YOU + 200, YOU + 700, dn(YOU + 400)), (15100, 15600, dn(15300)), (23000, 23500, dn(23200)), (24500, 24950, dn(24700))], 7.6) + bornes(2000, 28000)
    P += [put('ma_stall', m, sd, 11.5, clearM=4, unlessBuilt=2) for m, sd in ((80, 'left'), (430, 'right'), (OUD, up(OUD)), (FIN - 30, 'left'))] + [put('ma_pottery', m, sd, 11.5, clearM=4, unlessBuilt=2) for m, sd in ((120, 'right'), (ARB - 100, 'left'), (SIN, 'right'))] + [put('ma_flag', m, sd, 7.6, unlessBuilt=2) for m, sd in ((26, 'right'), (200, 'left'), (FIN - 24, 'right'), (FIN + 10, 'left'))]
    P += lamps(30, 700, 44) + parked(R, [(m, R.choice(('left', 'right'))) for m in (150, 210, 300, 390, 520, 660, 7900, 11050, 15740, 16900, SIN - 20, SIN - 8, 18180, 24520, 25010, 26060)], kinds=CARS + ('ma_quatre',))
    S['life'] = {'kit': 'wildlife', 'name': 'Vallée du Dadès', 'ravens': 4, 'eagles': 2, 'moments': []}
    # [morocco finish, 19 Dec 2026] the villages of the gorge in their own earth, the morning sun low on the red walls
    old_town(S, [(10, 190), (15222, 15405), (17555, 17690)], region='atlas', seed=152, sun=(27, 124), baked='morning', colours={'top': '#2f74c4', 'horizon': '#ecdcc4', 'sun': '#ffddae', 'hemiSky': '#ece8e2', 'hemiGround': '#b08c70'}, hemiI=1.5, sunI=2.9, exposure=1.06, saturation=.96, air=.35, lines=True, bounce=.3, busy=[(10, 190)],
             grade={'saturation': .98, 'contrast': .08, 'warm': .06, 'lift': .012, 'sun': 1.12, 'sky': 1.0})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 200, 'side': 'right', 'pushM': 12, 'liftM': 20, 'pitchDeg': -16, 'arcM': 8, 'arcUpM': 5}
    S['qcAccept'] = [{'check': 'path-jog', 'fromM': 28480, 'toM': 28680, 'why': 'the tightest of the Dadès hairpins, as tight as they are'}]
    S['preview'] = {'positionM': 17100, 'camera': 'chase'}
    # [dades treatment, 26 Dec 2026] each part of the ride has a file of its own (tools/dades/<part>.py: apply(S, api)); where everything lies: tools/dades/plan.py
    import importlib; api = dict(END=END, FIN=FIN, put=put, pinned=pinned, up=up, dn=dn, row=N.row, R=random.Random(2612))
    S['roadKit'] = {'kit': 'models/tichka/street.json', 'kits': ['models/dades/street.json'], 'items': []}
    S['oldTown']['stretches'][-1]['sides'] = ['left']      # (the street at Tamellalt stands open to the fingers)
    for part in ('light', 'land', 'villages', 'gorge', 'hairpins'): importlib.import_module(f'dades.{part}').apply(S, api)
    return S


# ====================================================================================== the Tizi n'Tichka
def tichka():
    END = (len(line('tichka')) - 1) * 10; FIN = END - 60; R = random.Random(153); TAD, IMO, MIR = 15740, 22300, 25650
    S = base('tichka', 'Tizi n’Tichka', 'High Atlas, Morocco',
             'The mountain stage: over the High Atlas. From Zerkten the road climbs gently through walnuts and almond blossom, past villages the colour of the ground they stand on, to the last tea at Taddert. Then it gets serious. Fifteen kilometres of bends up a bare brown wall, potters and crystal sellers on the corners, the snow peaks turning round you, to the highest paved pass in the Atlas.', 15303, ['models/maghreb/tichka.json'])
    S['biome'] = 'forest'; S['treelineM'] = 2100; S['snowLineM'] = 2430; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=320, footprints=['osm', 'ms'], trimM=5.4); S['terrainBuild'].update(padM=9000)
    S['sound'] = {'note': 'a stream in the walnuts, goat bells, a lorry’s horn round the bend; wind and a crowd on the pass', 'base': {'woods': .34, 'open': .42}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 39, 'az': 142}, 'windowM': 6000, 'tune': {'exposure': 1.15, 'top': '#2468bc', 'horizon': '#d4e4ee', 'sun': '#fff2dc', 'hemiSky': '#eceef0', 'hemiGround': '#c4a484', 'hemiI': 1.4, 'sunI': 1.5}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.14, 'contrast': .09, 'warm': .12, 'lift': .015, 'sun': 1.1, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#b48e68', 'meadow': '#b69470', 'rock': '#8c7a6a', 'cliff': '#847060', 'cutRock': '#a07c60', 'scree': '#94806c', 'sand': '#b89c7c', 'water': '#4f8290', 'shallowWater': '#86a8a4', 'snow': '#f7f8f8', 'forest': '#8e7e5a', 'canopy': '#7f7450', 'shrub': '#9a8664', 'hay': '#a8946c', 'farmland': '#86a052', 'village': '#a88a68', 'villageAmount': .5, 'farTint': '#8aa4c4', 'farTintAmount': .36, 'alpineScree': .9, 'turfNeutral': 1}
    S['vegetation'] = plants('atlas', [{'maxM': 1500, 'mix': {'noyer': .4, 'amandier': .35, 'olivo': .1, 'genevrier': .15}}, {'maxM': 1800, 'mix': {'noyer': .25, 'amandier': .25, 'genevrier': .5}}, {'mix': {'genevrier': 1}}], {'noyer': .5, 'amandier': .4, 'cipresso': .1}, {'noyer': .6, 'amandier': .4}, {'genevrier': 1}, ('alfa', 'coussin', 'buisson', 'herbe', 'genet', 'coussin', 'asphodele', 'alfa', 'laurier', 'coussin'), [['alfa', .4], ['herbe', .7], ['seche', 1]], forestDensity=.42, vergeDensity=.7, coverBoost=1.6, coverScale=[.6, 1.1])
    S['vegetation']['windows'].update(at=[3000, 6000, 9000, 12400, 17400, 19600, 21200, 23400, MIR, 27500, 29200, 30300]); S['viewLanes'] = [{'fromM': 16500, 'toM': END, 'widthM': 34}]
    S['suite'] = wood(.4, 'walnuts and almond blossom by the streams, junipers on the slopes, then bare rock and thorn cushions', .26, ['#b09a66', '#a4905c', '#bca674', '#968a56'], .06)
    S['vista'] = {'rock': {'ribs': 1.2, 'ledges': .7, 'scree': .8, 'cuts': .8}, 'snow': {'gullies': .95, 'ledges': .6, 'blanket': .6}, 'meadow': {'mottle': 1.2}, 'forest': {'crowns': .45, 'boost': 1.1}, 'haze': {'strength': .2, 'rangeM': 20000, 'falloffM': 1600, 'blue': .55}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 12, 'minM': 6000, 'maxM': 17000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 7000, 'fogFarM': 95000, 'airDensity': .00006, 'airFalloff': .001, 'haze': .2}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Cool and clear', 'clouds': 'Cloud on the pass', 'rain': 'Mountain rain'}}
    S['farLand'] = {'file': 'routes/scenes/tichka-far.json', 'nearM': 8200, 'holeM': 5400, 'visibilityM': 95000}; S['water'] = {'lakeReachM': 1000}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.16, 'warm': .08, 'pavedM': 6.8, 'centre': 1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [w(0, 11000, surface='fresh', tone=1.12), w(11000, TAD + 600, patches=.25), w(TAD + 600, END, patches=.3, pavedM=6.4)]}
    S['groundMesh'].update(easeM=[7, 24], fineRoad=True); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .5, 'color': '#94806c', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Tizi n’Tichka', 'fromM': TAD, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': TAD + 800, 'toM': END - 400, 'density': .4}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 1500, 'toM': FIN - 260, 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#a08c78', '#94806c', '#ac9a86']}], culverts={'fromM': 1500, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 16}, chevrons={'fromM': 1500, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 50, 'lateralM': 7.2, 'toM': TAD + 400}; S['bridges'] = []; S['bridgeColors'] = {'structure': '#a0907c', 'rail': '#c0b09a'}
    S['buildingKit'] = kit([{'preset': 'atlas'}], reachM=4000)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.6, 'frontM': 24, 'reachM': 600, 'streetsM': 34, 'maxGrade': .3, 'zones': [[TAD - 120, TAD + 160]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 14, 'color': '#b09a80', 'pattern': 'plain'}, {'fromM': FIN - 120, 'toM': END, 'reachM': 16, 'color': '#a8927a', 'pattern': 'plain'}]
    S['treeRows'] = [N.row(TAD - 300, TAD + 260, 8.6, 'both', ('noyer1', 'noyer0'), 22, scale=.8)]
    S['raceDay'] = race(FIN, END, [(0, 130, .5, 2, .8, 'Zerkten'), (TAD - 80, TAD + 90, .6, 2, .88, 'Taddert'), (IMO - 40, IMO + 60, .3, 1, .85, 'Imouzzer'), (MIR - 50, MIR + 60, .4, 2, .88, 'Le belvédère'), (FIN - 440, FIN - 120, 1.0, 2, .94, 'Tizi n’Tichka'), (FIN - 120, END, 1.4, 3, .98, 'Arrivée')], ['TICHKA!', 'ATLAS ♥', 'PLUS HAUT', 'LE COL'], 153, [MA, NUIT, MA, ZEL, MA], kom=[(FIN - 20, 'Tizi n’Tichka')])
    S['boards'] = [info(60, 'طواف الأطلس|Ronde des Neiges', f'{END / 1000:.1f} km'), town(200, 'زرقطن|Zerkten'), info(1600, 'تيزي ن تيشكا|Tizi n’Tichka', '29 km'), info(13700, 'تادارت|Taddert', '2 km'), town(TAD - 260, 'تادارت|Taddert'), alt(TAD + 500, 'تيزي ن تيشكا|Tizi n’Tichka', 0, 'Début du col'), alt(IMO - 30, 'إيموزار|Imouzzer', 1813), alt(MIR - 40, 'منظر|Belvédère', 2000), alt(FIN - 30, 'تيزي ن تيشكا|Tizi n’Tichka', 2205)]
    P = S['place']; up, dn = sides('tichka')
    P += [put('ma_summit', FIN + 20, 'left', 24, clearM=12, unlessBuilt=6), put('ma_marabout', FIN - 330, up(FIN - 330), 18, clearM=5, unlessBuilt=3), put('ma_marabout', 8200, up(8200), 20, clearM=5, unlessBuilt=4), put('ma_mosque', TAD + 210, up(TAD + 210), 24, clearM=12, unlessBuilt=7), put('ma_mosque', 340, up(340), 26, clearM=12, unlessBuilt=7)]
    P += [put('ma_hut', m, sd, l, clearM=7, unlessBuilt=5) for m, sd, l in ((700, up(700), 20), (2500, up(2500), 22), (4100, up(4100), 20), (4140, up(4100), 38), (6700, up(6700), 22), (9500, up(9500), 20), (9540, up(9500), 36), (11800, up(11800), 20), (14400, up(14400), 20), (TAD - 180, up(TAD), 16), (17900, up(17900), 18), (20280, up(20280), 18), (IMO + 20, up(IMO), 18), (MIR - 20, up(MIR), 16), (27480, up(27480), 18))] + [put('ma_ksar', m, dn(m), 150, clearM=40, unlessBuilt=16) for m in (5200, 13000)] + [put('ma_kasbah', 10400, up(10400), 34, clearM=12, unlessBuilt=7)]
    P += things('ma_minerals', [(m, dn(m), 7.4) for m in (18800, 20900, 23600, MIR + 30, 28300, FIN - 210)], 3) + things('ma_pottery', [(m, sd, 11) for m, sd in ((3300, 'right'), (TAD + 60, 'left'), (IMO - 10, up(IMO)), (FIN - 80, 'right'))], 4) + things('ma_stall', ((90, 'left', 11.5), (TAD - 30, 'right', 11.5), (FIN - 120, 'right', 11.5)), 4) + things('ma_rugs', [(m, up(m), 9) for m in (12760, 19560, 25560)] + [(FIN - 160, 'right', 10)], 5)
    P += things('ma_goats', [(m, up(m), 14) for m in (1900, 7400, 16900, 22000, 24600, 29000)], 6) + things('ma_donkey', [(m, 'right', 8) for m in (1200, 5800, 11300, 15200)], 3, facing='along') + [put('ma_lorry', 12780, 'right', 9.5, facing='along', clearM=5, unlessBuilt=2), put('ma_coach', TAD + 110, 'right', 9.5, facing='along', clearM=6, unlessBuilt=2), put('ma_coach', FIN - 290, 'right', 10, facing='along', clearM=6, unlessBuilt=2)] + bornes(2000, 30000)
    P += [put('ma_flag', m, sd, 7.8, unlessBuilt=2) for m, sd in ((24, 'right'), (TAD, 'left'), (FIN - 26, 'right'), (FIN - 26, 'left'))] + lamps(TAD - 120, TAD + 180, 40) + parked(R, [(m, R.choice(('left', 'right'))) for m in (110, 180, 11450, 11462, TAD - 60, TAD - 20, TAD + 40, TAD + 150, 20240, MIR + 10, MIR - 8, 27470, FIN - 260, FIN - 248, FIN - 236)], kinds=CARS + ('ma_lorry',))
    S['life'] = {'kit': 'wildlife', 'name': 'Haut Atlas', 'ravens': 5, 'eagles': 2, 'moments': []}
    # [morocco finish, 19 Dec 2026] Zerkten, Taddert and the hamlets under the pass
    old_town(S, [(10, 190), (11385, 11490), (15530, 15940), (17275, 17490)], region='atlas', seed=153, sun=(29, 138), baked='morning', colours={'top': '#2468bc', 'horizon': '#d4e2ea', 'sun': '#ffe6c0', 'hemiSky': '#eceef0', 'hemiGround': '#b59a7c'}, hemiI=1.55, sunI=2.9, exposure=1.07, saturation=.98, air=.35, lines=True, bounce=.26, busy=[(10, 190), (15640, 15860)],
             grade={'saturation': 1.0, 'contrast': .08, 'warm': .08, 'lift': .012, 'sun': 1.12, 'sky': 1.0})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 26, 'bearingDeg': 20, 'side': 'left', 'pushM': 8, 'liftM': 14, 'pitchDeg': -4, 'arcM': 8, 'arcUpM': 5}
    S['preview'] = {'positionM': 23000, 'camera': 'chase'}
    # [tichka treatment, 24 Dec 2026] each part of the ride has a file of its own (tools/tichka/<part>.py: apply(S, api)); its models: tools/tichka/street_kit.py, its ground: tools/tichka/ground.py
    import importlib; from tichka import Road; api = dict(END=END, FIN=FIN, put=put, pinned=pinned, up=up, dn=dn, row=N.row, W=Road(), R=random.Random(524))
    S['roadKit'] = {'kit': 'models/tichka/street.json', 'items': []}
    for part in ('land', 'village', 'summit'): importlib.import_module(f'tichka.{part}').apply(S, api)
    return S


# ====================================================================================== Marrakech
def walls(P, R):
    """The red walls where OSM has them: twelve-metre lengths set end to end with a square tower every sixty, clear of the ridden road and of the gates."""
    W = json.load(open(os.path.join(I.ROOT, 'tools', 'morocco_walls.json')))['walls']; L = line('marrakech'); k = 111320 * math.cos(math.radians(31.62)); seen = []
    for g in W:
        run = 0
        for (a, b), (c, d) in zip(g, g[1:]):
            dx, dy = (d - b) * k, (c - a) * 110950; l = math.hypot(dx, dy); n = round(l / 12)
            if n < 1: continue
            ux, uy = dx / l, dy / l; nx, ny = uy, -ux; out = 1 if ((b * 1 + d) / 2 + 7.985) * k * nx + ((a + c) / 2 - 31.628) * 110950 * ny > 0 else -1; brg = math.degrees(math.atan2(nx * out, ny * out))
            for i in range(n):
                q = (i + .5) / n; la, lo = a + (c - a) * q, b + (d - b) * q; x, y = lo * k, la * 110950; D = min(math.hypot(x - p[1] * k, y - p[0] * 110950) for p in L)
                if D < 12 or D > 480 or any(abs(x - u) + abs(y - v) < 7 for u, v in seen): continue
                seen.append((x, y)); P.append(pinned('ma_rampart', round(la, 6), round(lo, 6), round(brg, 1), clearM=3)); run += 1
                if run % 5 == 0 and D > 15: P.append(pinned('ma_tower', round(la + ny * out * 1.5 / 110950, 6), round(lo + nx * out * 1.5 / k, 6), round(brg, 1), clearM=4))
                if run % 34 == 7: P.append(pinned('ma_storks', round(la, 6), round(lo, 6), R.randrange(360), y=8.6, clearM=0))


def marrakech():
    END = (len(line('marrakech')) - 1) * 10; FIN = 60; R = random.Random(154); NKO, DOU, KHE, DEB, AYL, HMA, AGN, SID = 860, 1600, 3350, 5020, 5740, 7690, 9510, 10010
    S = base('marrakech', 'Marrakech', 'Marrakech, Morocco',
             'The last stage: twice round the red walls as the sun goes down. From the foot of the Koutoubia out through Bab Nkob, then ten kilometres of ramparts with the palms black against the sky: Bab Doukkala, Bab el Khemis, the tanners’ gate, the long curve by the royal gardens, and back in under Bab Agnaou. The crowd is at the gates and round the great square, where the lamps are lit and the grills are smoking. Flat, fast, and over before the tea is cold.', 15404, ['models/maghreb/marrakech.json'])
    S['osm'].update(corridorM=560, tileDeg=.006); S['places'].update(buildingsM=230, trimM=7); S['terrainBuild'].update(padM=6000); S['treelineM'] = 4000
    S['sound'] = {'note': 'swifts round the minaret, drums and grills on the square, mopeds, orange sellers; the crowd at every gate', 'base': {'woods': .14, 'open': .26}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 7, 'az': 258}, 'windowM': 5000, 'tune': {'top': '#4a70b8', 'horizon': '#ffc594', 'sun': '#ffca98', 'hemiSky': '#dfe0e6', 'hemiGround': '#b08c78', 'hemiI': 1.5, 'sunI': 1.3, 'exposure': 1.12}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.02, 'contrast': .08, 'warm': .0, 'lift': .025, 'sun': 1.1, 'sky': 1.03}}
    S['palette'] = {**S['palette'], 'grass': '#b08a62', 'meadow': '#a8905e', 'rock': '#b07a5c', 'cliff': '#a87258', 'sand': '#c8946c', 'water': '#4f7a80', 'shallowWater': '#7f9c94', 'snow': '#f4ded4', 'forest': '#7e8a50', 'canopy': '#727f48', 'farTint': '#b896a8', 'farTintAmount': .36, 'village': '#c08a6c', 'villageAmount': .9, 'farmland': '#8f9a56', 'hay': '#a8985c', 'turfNeutral': .95}
    S['snowLineM'] = 2600
    S['vegetation'] = plants('reg', [{'mix': {'dattier': .55, 'olivo': .25, 'oranger': .2}}], {'dattier': .5, 'oranger': .3, 'olivo': .1, 'cipresso': .1}, {'dattier': .5, 'olivo': .5}, {'cipresso': 1}, ('herbe', 'seche', 'souci', 'herbe', 'rosier', 'seche'), [['herbe', .5], ['seche', 1]], forestDensity=.6, vergeDensity=.3, coverBoost=1.1, offPaving=True)
    S['suite'] = wood(.25, 'date palms along the walls, clipped orange trees and olives in the gardens', .1, ['#a8985a', '#98904e', '#b4a464', '#8c8c4a'], .05)
    S['vista'] = {'rock': {'ribs': .8, 'ledges': .5, 'scree': .5, 'cuts': .3}, 'snow': {'gullies': .95, 'ledges': .6, 'blanket': .7}, 'meadow': {'mottle': .8}, 'forest': {'crowns': .4, 'boost': 1}, 'haze': {'strength': .5, 'rangeM': 12000, 'falloffM': 500, 'blue': .12}, 'ridgeInk': {'strength': .2, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 10, 'minM': 6000, 'maxM': 16000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 2600, 'fogFarM': 70000, 'airDensity': .00016, 'airFalloff': .0016}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunset on the walls', 'clouds': 'Red dust in the air', 'rain': 'Rain on the lanterns'}}
    S['farLand'] = {'file': 'routes/scenes/marrakech-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 80000}; S['water'] = {'lakeReachM': 1000}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.2, 'warm': .1, **o}
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'zones': [z(0, END)]}; S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['groundMesh'].update(fineRoad=True); S['placeGlow'] = .9; S['bridges'] = []; S['bridgeColors'] = {'structure': '#c08468', 'rail': '#d8a488'}
    S['buildingKit'] = kit([{'fromM': 0, 'toM': NKO - 60, 'preset': 'medina', 'minFloors': {'n': 2, 'withinM': 60}}, {'fromM': NKO - 60, 'toM': 3000, 'preset': 'gueliz', 'minFloors': {'n': 3, 'withinM': 70}}, {'fromM': 3000, 'preset': 'medina'}], reachM=2600, detailReachM=320, lowKeepM=130, dusk=.6)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.4, 'frontM': 30, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 2400], [3100, 3600], [DEB - 200, AYL + 200], [AGN - 300, END]], 'forecourts': []}
    pv = lambda a, b, r, c='#c08e70', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, 'cellM': 5, **o}
    S['paving'] = [pv(0, 260, 20), pv(260, NKO, 13), pv(NKO, 2300, 13), pv(KHE - 120, KHE + 160, 14), pv(DEB - 80, DEB + 100, 13), pv(AYL - 80, AYL + 100, 13), pv(AGN - 160, AGN + 160, 15), pv(SID, END, 20)]
    S['treeRows'] = [N.row(80, NKO - 80, 8.4, 'both', ('oranger0', 'oranger1'), 9), N.row(NKO + 260, DOU - 60, 8.8, 'right', ('dattier0', 'dattier1'), 15), N.row(DOU + 160, 3100, 9, 'both', ('dattier0', 'dattier1'), 17), N.row(KHE + 220, DEB - 140, 9, 'left', ('dattier0', 'olivo0', 'dattier1'), 14), N.row(AYL + 160, 7500, 9, 'both', ('dattier0', 'dattier1', 'olivo0'), 16), N.row(HMA + 100, 9200, 8.8, 'both', ('oranger0', 'oranger1'), 10), N.row(AGN + 140, END - 120, 8.6, 'both', ('oranger0', 'dattier0', 'oranger1'), 11)]
    S['raceDay'] = race(FIN, END, [(0, 180, 1.4, 3, .97, 'La Koutoubia'), (NKO - 60, NKO + 60, .7, 2, .9, 'Bab Nkob'), (DOU - 70, DOU + 130, .8, 2, .92, 'Bab Doukkala'), (KHE - 60, KHE + 120, .7, 2, .9, 'Bab el Khemis'), (DEB - 50, DEB + 70, .7, 2, .9, 'Bab Debbagh'), (AYL - 60, AYL + 70, .6, 2, .9, 'Bab Aylan'), (HMA - 60, HMA + 60, .6, 2, .9, 'Bab Ahmar'), (AGN - 120, AGN + 130, .9, 3, .94, 'Bab Agnaou'), (10180, END, 1.3, 3, .97, 'Jemaa el-Fna')], ['MARRAKECH ♥', 'KOUTOUBIA', 'DERNIER TOUR', 'SPRINT!', 'L’BAHJA'], 154, [MA] * 4 + [ZEL, SAF], start=None)
    S['raceDay'].update(kmToGo=[], flammeRouge=True, barriers=[{'fromM': a, 'toM': b} for a, b in ((0, 320), (NKO - 70, NKO + 70), (DOU - 80, DOU + 140), (KHE - 70, KHE + 130), (DEB - 60, DEB + 80), (AYL - 70, AYL + 80), (HMA - 70, HMA + 70), (AGN - 130, AGN + 140), (10060, END))]); S['raceDay']['labels'].update(finish='DÉPART · ARRIVÉE')
    S['raceDay']['paint'] = [{'fromM': a, 'toM': b, 'perKm': 22, 'words': .85} for a, b in ((90, 320), (DOU - 60, DOU + 160), (KHE - 60, KHE + 120), (DEB - 60, DEB + 80), (AGN - 120, AGN + 130), (10100, END - 20))]
    S['boards'] = [info(110, 'أسوار مراكش|Critérium des Remparts', f'2 tours · {END / 1000:.1f} km'), info(NKO - 120, 'باب النقب|Bab Nkob'), info(DOU - 130, 'باب دكالة|Bab Doukkala'), info(KHE - 130, 'باب الخميس|Bab el Khemis'), info(DEB - 120, 'باب الدباغ|Bab Debbagh'), info(AYL - 120, 'باب أيلان|Bab Aylan'), info(HMA - 130, 'باب أحمر|Bab Ahmar'), info(AGN - 180, 'باب أكناو|Bab Agnaou'), info(10140, 'جامع الفنا|Jemaa el-Fna')]
    P = S['place']; P += [pinned('ma_koutoubia', 31.62412, -7.99352, 107, clearM=64)]; walls(P, R)
    for la, lo, b in ((31.63145, -8.00035, 290), (31.64325, -7.98985, 10), (31.6341, -7.97862, 60), (31.62993, -7.97350, 60)):
        P.append(pinned('ma_babmar', la, lo, b, clearM=13))
    P += [put('ma_babmar', NKO - 30, 'right', 25, clearM=13, unlessBuilt=0), put('ma_babmar', HMA - 10, 'right', 25, clearM=13, unlessBuilt=0)]
    P += [pinned('ma_babmar', 31.61754, -7.99068, 225, clearM=10, scale=.7), pinned('ma_menara', 31.6133, -8.0217, 180, clearM=60), put('ma_mosque', 5800, 'right', 130, clearM=12, unlessBuilt=5), put('ma_palace', 8350, 'left', 60, clearM=28, unlessBuilt=10), put('ma_palace', 9850, 'left', 62, clearM=28, unlessBuilt=12), put('ma_marabout', 7250, 'right', 40, clearM=5, unlessBuilt=3), put('ma_marabout', 1830, 'left', 30, clearM=5, unlessBuilt=3)]
    P += [put('ma_foodstall', m, 'right', l, clearM=4, unlessBuilt=1) for m, l in ((10210, 15), (10224, 24), (10240, 15), (10256, 24), (10272, 15), (10290, 24), (10306, 15), (10330, 16), (10350, 24))] + [put('ma_stall' if k % 2 else 'ma_pottery', m, sd, 11.5, clearM=3, unlessBuilt=1) for k, (m, sd) in enumerate(((130, 'right'), (150, 'left'), (NKO + 40, 'left'), (DOU - 30, 'left'), (DOU + 30, 'left'), (DOU + 50, 'right'), (KHE - 20, 'right'), (KHE + 10, 'right'), (KHE + 40, 'left'), (DEB + 30, 'left'), (AYL + 40, 'left'), (HMA + 30, 'left'), (AGN - 60, 'right'), (AGN + 60, 'left'), (AGN + 90, 'right')))]
    P += [put('ma_rugs', m, sd, 11, clearM=4, unlessBuilt=1.5) for m, sd in ((DOU + 90, 'left'), (KHE + 80, 'right'), (DEB - 30, 'left'), (AGN - 100, 'left'), (10120, 'right'))] + [put('ma_caleche', m, 'right', 8.8, facing='along', clearM=2, unlessBuilt=1) for m in (210, 222, 234, 2060, 4400, 6900, 8800, 10080)] + [put('ma_donkey', m, 'right', 8.6, facing='along', clearM=2, unlessBuilt=1) for m in (3600, 4900, 6300)] + [put('ma_taxi', m, 'right', 8.4, facing='along', clearM=2, unlessBuilt=1) for m in (1720, 1727, 1734, 2240, 3480, 5860, 7780, 9620)] + [put('ma_fountain', 300, 'left', 20, clearM=4, unlessBuilt=2), put('ma_fountain', 10050, 'left', 24, clearM=4, unlessBuilt=2)]
    P += [put('ma_lantern', m, sd, 5.9, unlessBuilt=.4) for a, b, st in ((16, NKO - 20, 28), (NKO + 60, 3000, 40), (KHE - 120, KHE + 160, 28), (3600, DEB - 100, 44), (DEB - 80, AYL + 120, 32), (AYL + 160, 9300, 46), (9330, END - 10, 28)) for m in every(a, b, st) for sd in ('left', 'right') if abs(m - 2440) > 9 and abs(m - 5100) > 9] + [put('ma_flag', m, sd, 7.6, unlessBuilt=1) for m, sd in ((30, 'right'), (30, 'left'), (DOU + 10, 'right'), (KHE + 20, 'left'), (AGN, 'left'), (10300, 'left'), (10400, 'right'))]
    S['farCity'] = {'box': [-8.045, 31.590, -7.945, 31.665], 'cellM': 88, 'clearM': 260, 'file': 'routes/scenes/marrakech-farcity.json', 'storeys': [1, 4], 'mansard': False, 'floorM': 3.2, 'maxBlocks': 4600, 'tiers': ['balanced', 'high'], 'lowBlocks': 1300, 'dusk': .4, 'walls': ['#c97c5e', '#d68e6c', '#bf6f54', '#dca284', '#b8664c', '#cf8a68'], 'keepOut': [[31.6238, -7.9940, 190], [31.6133, -8.0217, 420], [31.6060, -7.9830, 900]]}
    # [morocco finish, 19 Dec 2026] the red walls at your right hand where the road runs beside them, the medina's lanes closed by its houses, the new town from the map (cityBlocks)
    S.pop('buildingKit'); S['andenes']['zones'] = []; S['streetFurniture'] = False; S['vista']['haze'].update(strength=.3)
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'dusk': .45, 'streetLight': 0, 'reliefM': 50, 'chunkM': 320, 'sky': {'top': '#4a74bc', 'horizon': '#efcba4'}, 'zones': [Q(0, NKO - 60, 'medina'), Q(NKO - 60, 3000, 'gueliz'), Q(3000, END + 1, 'medina')],
                       'far': {'file': 'routes/scenes/marrakech-farcity.json', 'kind': 'medina', 'storeys': [1, 4], 'floorM': 3.2, 'maxBlocks': 3000, 'tallM': 6}}
    S['cityBlocks']['infill'] = [{'fromM': 5000, 'toM': 5600, 'side': 'left', 'kind': 'medina'}, {'fromM': 1000, 'toM': 2950, 'side': 'left', 'kind': 'gueliz', 'lat': 14}, {'fromM': 1000, 'toM': 2950, 'side': 'right', 'kind': 'gueliz', 'lat': 14}]   # ([route QC, 21 Dec] outside Bab Doukkala the map had nothing: the quarter's low houses)
    RED, ALLEY = ['rempart', 'rempart', 'bastion'], ['riad', 'souk', 'dar', 'riad', 'jnane', 'dar', 'souk']; wall = {'sides': ['right'], 'walkM': 8.5, 'walls': ['#b98d74', '#b4866e', '#bf947b']}; BY = ((905, 1530), (3040, 3290), (4165, 4960), (5080, 5680), (5800, 6390))
    L_ = line('marrakech'); K = 111320 * math.cos(math.radians(31.62))
    def beside(q):      # (the map's own lengths of wall behind the ones at the road)
        n = min(range(0, len(L_)), key=lambda i: (L_[i][0] - q['lat']) ** 2 * 111000 ** 2 + ((L_[i][1] - q['lon']) * K) ** 2); d = math.hypot((L_[n][0] - q['lat']) * 111000, (L_[n][1] - q['lon']) * K); return d < 75 and any(a - 20 < n * 10 < b + 20 for a, b in BY)
    S['place'] = [q for q in S['place'] if not (q['asset'] in ('ma_rampart', 'ma_tower', 'ma_storks') and 'lat' in q and beside(q))]; rows = S['treeRows']
    old_town(S, [(a, b, RED, wall) for a, b in BY] + [(8395, 8520, ALLEY), (8620, 9010, ALLEY), (9160, 9400, ALLEY), (9600, 10070, ALLEY)], region='medina', seed=154, sun=(12, 256), baked='golden', colours={'top': '#4a74bc', 'horizon': '#efcba4', 'sun': '#ffc88e', 'hemiSky': '#e6e0dc', 'hemiGround': '#ad8468'}, hemiI=1.6, sunI=2.8, exposure=1.08, saturation=.92, air=.4, lines=True, bounce=.3, strings=False,
             busy=[(5000, 5200), (8395, 8460)], grade={'saturation': .92, 'contrast': .07, 'warm': .0, 'lift': .018, 'sun': 1.1, 'sky': 1.0})
    S['oldTown']['strings'] = [[8640, 8990, 24], [9620, 10050, 24]]
    S['treeRows'] = S['treeRows'] + [N.row(a + 12, b - 10, 8.6, 'right', ('dattier0', 'dattier1', 'oranger0'), 17, scale=.9) for a, b in BY] + [N.row(a, b, 9, 'left', ('dattier0', 'olivo0', 'dattier1', 'oranger1'), 13) for a, b in BY]
    S['life'] = {'kit': 'wildlife', 'name': 'Marrakech', 'ravens': 0, 'eagles': 0, 'gulls': 0, 'moments': []}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 40, 'bearingDeg': 222, 'side': 'left', 'pushM': 8, 'liftM': 6, 'pitchDeg': 9, 'arcM': 8, 'arcUpM': 4}
    S.pop('roadStub', None); S['preview'] = {'positionM': 4700, 'camera': 'chase'}
    import marrakech as MK; return MK.dress(S)      # [marrakech treatment, 25 Dec 2026] its own parts: tools/marrakech/


from old_town import old_town      # [morocco finish, 19 Dec 2026]


SCENES = {'merzouga': merzouga, 'dades': dades, 'tichka': tichka, 'marrakech': marrakech}
def main(): I.SCENES = SCENES; I.main()


if __name__ == '__main__': main()
