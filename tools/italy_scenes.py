#!/usr/bin/env python3
"""[italy, 15 Dec 2026] Writes the Italy slice's four scenes: Cipressa e Poggio, Siena, Ghisallo, Tre Cime.

Owner, 15 Dec: "Prepare a plan to create these four as routes. They should go on a new Italy slice in the game … Polish level
needs to reach that of the Colombian maps." Decisions: all four roughed in, then polished; race day on all four at key spots
only (start, climb tops, finish: no camper vans); a different mood each (the Riviera's spring afternoon, Siena's dusty early
spring, the Ghisallo in autumn colour, the Tre Cime in early summer with snow patches); the line from map data; real place
names in the menu, invented race names on the banners; white roads look only (no added resistance).

Each starts from Alpe d'Huez's scene (real mountains, mapped houses and woods, the race-day kit, the European road) with
KM18's polish rules on top (eased bends, the finish's roll-out, near-only detail), and overrides what its own place needs.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json: BRouter; Siena OSRM legs)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/italy_scenes.py                 these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id>
  npm run routes:build
Distances (atM) are metres along the built GPX: the landmark lists below come from OSM's places (15 Dec 2026).
"""
import copy, json, math, os, random, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.join(ROOT, 'routes', 'scenes')
BASE = json.load(open(os.path.join(SC, 'alpedhuez.json')))
KM18 = json.load(open(os.path.join(SC, 'km18.json')))

FLAGS = [['v', '#008c45', '#f4f5f0', '#cd212a']] * 5 + [['h', '#f7d417']]   # the tricolore, a few plain yellow fan flags
INKS = ['#f4f2ea', '#f4f2ea', '#f2c418', '#f4f2ea']
WORDS = ['VAI!', 'FORZA!', 'DAI DAI DAI', 'ALÈ ALÈ', 'SU SU SU', 'GRINTA', 'MENA!', 'FORZA NINO', 'VAI CESCA', 'DAI GIGI', 'BRAVO!', 'PEDALA', 'TUTTA!', 'ULTIMO SFORZO', 'CUORE E GAMBE', 'ANDIAMO']


def base(rid, title, region, desc, seed):
    S = copy.deepcopy(BASE)
    for k in ('raceDay', 'frontRow', 'boards', 'glaciers', 'dams', 'place', 'kits', 'buildingStyles', 'description', 'sound', 'qcAccept'):
        S.pop(k, None)
    S.update(title=title, region=region, description=desc, seed=seed)
    S['roadAlign'] = {'turns': {'minRadiusM': 10, 'maxShiftM': 4, 'marginM': 25}}   # (real hairpins: a bigger radius can't be reached and its search stalls the load)
    S['terrainGridFile'] = f'routes/scenes/{rid}-terrain.grid.bin.gz'
    S['placesFile'] = f'routes/scenes/{rid}-places.bin.gz'
    S['osm'] = {'corridorM': 1500, 'tileDeg': 0.02, 'buildingRelations': True}
    S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 300, 'landcoverCellM': 20, 'footprints': ['osm'], 'landcover': 'worldcover', 'streets': True}
    S['terrainBuild'] = {'lakes': True, 'padM': 8000, 'coarseM': 40, 'fineM': 900, 'fineCellM': 10, 'minLakeHa': 3, 'osmWater': True}
    S['cables'] = {'lifts': False, 'power': True, 'reachM': 4000}
    S['mountainRoad'] = {'tunnels': [], 'waterfalls': []}
    S['buildings'] = {'reachM': 6000, 'chunkM': 1500}
    S['kits'] = ['models/italia/kit.json']
    S['placeLodM'] = [140, 420]
    S['verge'] = {'markers': {'units': 'km', 'locale': 'it', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300}
    S['coastRocks'] = False
    S['bridges'] = []; S['signs'] = []; S['lookouts'] = []; S['place'] = []
    S['groundMesh'] = {'fineCells': 32}
    S['life'] = {'kit': 'wildlife', 'name': region, 'ravens': 4, 'eagles': 0, 'moments': []}
    return S


def kit(styles, **o):
    return {'detailM': 120, 'dressingM': 70, 'chunkM': 400, 'detailBudgetMs': 2, 'lowKeepM': 220, 'reachM': 5000, 'detailReachM': 400, **o, 'styles': styles}


def race(finish, end, crowds, flags=FLAGS, kom=(), words=(), paint=None, seed=1, heli=True, start=30):
    """Race day at the key spots only: [(fromM, toM, perM, rows, cheer, name)]."""
    return {
        'crowd': [{'fromM': a, 'toM': b, 'perM': p, 'rows': r, 'flags': 0.1, 'orange': 0.12, 'cheer': c, 'name': n} for a, b, p, r, c, n in crowds],
        'noCrowd': [], 'barriers': [{'fromM': 0, 'toM': 260}, {'fromM': finish - 500, 'toM': end}],
        'kom': [{'atM': m, 'title': t} for m, t in kom], 'startM': start, 'kmToGo': [10, 5, 4, 3, 2], 'flammeRouge': True, 'finishM': finish, 'helicopter': heli,
        'labels': {'finish': 'ARRIVO', 'flamme': 'ULTIMO KM', 'km': '{n} KM ALL’ARRIVO', 'start': 'PARTENZA'},
        'flags': flags, 'spray': True, 'paintSeed': seed, 'paintInks': INKS, 'paintLogos': ['heart', 'star', 'bike', 'hearts'], 'paintClean': True,
        'fanShirts': ['#1f5fa8', '#2a6fc0', '#f3b6c4', '#f7d417'], 'paintWords': WORDS + list(words),
        'paint': paint or [{'fromM': a, 'toM': b, 'perKm': 28, 'words': .85} for a, b, *_ in crowds],
    }


def town(atM, name, end=None, **o):
    out = [{'atM': atM, 'kind': 'town', 'style': 'it', 'title': name, **o}]
    if end: out.append({'atM': end, 'kind': 'townEnd', 'style': 'it', 'title': name, 'side': 'left'})
    return out


def info(atM, title, *lines, side='right'): return {'atM': atM, 'kind': 'info', 'style': 'it', 'title': title, 'lines': list(lines), 'side': side}
def uphill(rid, lo=.8):
    """side_of(atM): 'right' / 'left' where the ground 13 m off rises at least `lo` m above the road, None on the flat or where both sides fall."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from citylib import dem
    D = dem.Sampler(14, nodata_fallback=True, kept=True)
    P = [tuple(map(float, m)) for m in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', open(os.path.join(ROOT, 'routes', 'parks', f'{rid}.gpx')).read())]
    def side(m):
        i = min(len(P) - 2, max(1, int(m / 10)))
        (a, b, e), (c, d, _) = P[i - 1], P[i + 1]
        k = math.cos(math.radians(a)); dx, dy = (d - b) * k, c - a; L = math.hypot(dx, dy) or 1
        rx, ry = dy / L * 13 / 111320, -dx / L * 13 / 111320      # to the right of the way
        la, lo_, e = P[i]
        hr, hl = D(la + ry, lo_ + rx / k) - e, D(la - ry, lo_ - rx / k) - e
        return ('right' if hr > hl else 'left') if max(hr, hl) > lo else None
    return side


def walls(rid, spans, rnd, lat=5.6):
    """Dry-stone terrace walls on the uphill side only (the drop side has the road's own parapet)."""
    side, out = uphill(rid), []
    for a, b in spans:
        m = a
        while m < b:
            s = side(m)
            if s and rnd.random() > .05: out.append(put('it_muretto', round(m, 1), s, lat, facing='along', rot=90, unlessBuilt=3))
            m += 6.0
    return out


def put(asset, atM, side, lat, **o): return {'asset': asset, 'atM': atM, 'side': side, 'lateralM': lat, **o}
def at(asset, lat, lon, front, clear, **o): return {'asset': asset, 'lat': lat, 'lon': lon, 'faceRoad': True, 'frontM': front, 'clearM': clear, **o}
def along(asset, a, b, side, lat, step, rnd, gap=.05, jit=.4, rot=90, **o):
    out, m = [], a
    while m < b:
        if rnd.random() > gap: out.append(put(asset, round(m, 1), side, round(lat + rnd.random() * jit, 2), facing='along', rot=rot, unlessBuilt=3, **o))
        m += step
    return out


FINISH_VIEW = {k: v for k, v in KM18['finishView'].items() if k != 'clear'}
ITA_STONE = ['#a59d8c', '#b3aa97', '#978f7f', '#bdb4a2', '#a39678']   # (the road walls: grey and buff limestone)
ITA_TREES = {'olivo0': 'olivo', 'olivo1': 'olivo', 'leccio0': 'leccio', 'leccio1': 'leccio', 'roverella0': 'roverella', 'roverella1': 'roverella', 'castagno0': 'castagno', 'castagno1': 'castagno',
             'mimosa0': 'mimosa', 'cipresso0': 'cipresso', 'cipresso1': 'cipresso', 'cipresso2': 'cipresso', 'pinodom0': 'pinodom', 'pinodom1': 'pinodom', 'palmizio0': 'palm'}
ITA_ROLES = {'snag': ['leccio0', 'leccio1'], 'regrowth': ['leccio0', 'roverella0'], 'fireweed': 'malva', 'log': ['itronco0', 'itronco1'], 'stump': 'iceppo', 'moss': 'pratino', 'branch': 'iramo', 'stone': 'tufo0',
             'creekShrub': 'oleandro', 'dryShrub': 'rosmarino', 'moistShrub': ['macchia', 'macchia'], 'krummholz': ['macchia', 'rosmarino'], 'chute': ['ginestra', 'macchia'], 'talus': ['tufo0', 'tufo1'],
             'openPlant': ['ginestra', 'rosmarino'], 'dryPlant': 'rosmarino', 'giants': 'leccio|castagno|pinodom|roverella', 'broadCrowns': 'leccio|castagno|pinodom'}
ITA_SWAP = {'alpineflowers': 'margherita', 'sage': 'rosmarino', 'shrub0': 'macchia', 'shrub1': 'ginestra', 'rock0': 'tufo0', 'rock1': 'tufo0', 'fern': 'erbaverde', 'grass': 'erbaverde', 'beargrass': 'erbasecca',
            'paintbrush': 'papavero', 'glacierlily': 'margherita', 'huckleberry': 'rosmarino', 'lupine': 'malva'}
ITA_CROWNS = {'olivo': [3.2, 1.5], 'leccio': [5, 3.2], 'roverella': [5.5, 4.6], 'castagno': [7.5, 6], 'cipresso': [1.3, .6], 'pinodom': [6.2, 10.5], 'palmizio': [3.6, 8.5], 'mimosa': [3.2, 1.8]}


def med_vegetation(bands, town_mix, grasses, cover, woods, **o):
    return {
        'layout': 'forest-edge', 'canopyM': 12, 'edge': {'mownM': 5.5, 'shrubM': 8}, 'treeScale': [0.85, 1.15], 'cover': cover, 'coverScale': [0.6, 1.1], 'vergeDensity': 0.8, 'forestDensity': 0.8,
        'rich': True, 'coverBoost': 1.7, 'sliceScatter': True, 'tierKeep': [1, 0.66, 0.5],
        'windows': {'everyM': 700, 'lengthM': 220, 'reachM': 300, 'downhill': True, 'downhillM': 180, 'keep': 0.12, 'atLengthM': 220}, **o,
        'zones': {'pack': 'italia', 'dryBelowM': 9000, 'bands': bands, 'town': town_mix, 'crowns': ITA_CROWNS, 'broadleaf': woods, 'conifer': {'pinodom': .6, 'cipresso': .4},
                  'roles': ITA_ROLES, 'swap': ITA_SWAP, 'grasses': grasses, 'under': ['erbaverde', 'macchia', 'pratino', 'erbasecca']},
    }


def old_town(S, stretches, *, seed, sun, baked, colours, hemiI=1.95, sunI=3.5, exposure=1.12, saturation=.9, air=.3, strings=True, walls=None, busy=(), slabs=False, walkM=2.9):
    """[finish pilot, 19 Dec 2026] The old street and its low light, as on Siena: stretches [(fromM, toM)] closed on both sides by the town houses; the scene's own things, pavements and trees there give way."""
    inside = lambda m: any(a - 4 <= m <= b + 4 for a, b in stretches); elev, az = sun
    S['timeOfDay'] = baked; S['lighting'] = {**{k: v for k, v in S['lighting'].items() if k == 'windowM'}, 'baked': baked, 'sun': {'elev': elev, 'az': az}, 'shade': [1, .62], 'fine': {'spanM': 170, 'aheadM': 45, 'zones': [[max(0, a - 40), b + 40] for a, b in stretches]},
                                             'tune': {'elev': elev, 'az': az, **colours, 'hemiI': hemiI, 'sunI': sunI, 'exposure': exposure}}
    S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': saturation, 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1, 'flare': 2}
    S['effects']['grade'] = {'saturation': .92, 'contrast': .07, 'warm': .2, 'lift': .02, 'sun': 1.14, 'sky': .95}
    S['effects']['sky'] = {'clouds': .22, 'glow': .42, 'burst': 1}; S['atmosphere']['air'] = air
    S['oldTown'] = {'kit': 'models/town/town-it.json', 'seed': seed, 'stretches': [{'fromM': a, 'toM': b, 'roadM': 3.5, 'walkM': walkM, **({} if slabs else {'slabs': False})} for a, b in stretches], 'busy': [list(q) for q in busy], 'bounce': {'color': '#d0ab86', 'k': .36}, **({'walls': walls} if walls else {})}
    if strings: S['oldTown']['strings'] = [[a + 30, b - 20, 28] for a, b in stretches if b - a > 90]
    S['place'] = [p for p in S['place'] if not ('atM' in p and inside(p['atM']) and abs(p.get('lateralM', 0)) < 18 and not p.get('overRoad'))]
    S['mountainRoad']['guardwalls'] = [{**g, 'fromM': a, 'toM': b} for g in S['mountainRoad'].get('guardwalls', []) for a, b in cut(g['fromM'], g['toM'], stretches)]
    S['andenes']['zones'] = [[a, b] for q in S['andenes']['zones'] for a, b in cut(*q, stretches, 6)]
    Z = []
    for z in S['road']['zones']:      # (in the old street: the whole width, darker, no repairs)
        for a, b in cut(z['fromM'], z['toM'], stretches): Z.append({**z, 'fromM': a, 'toM': b})
        for a, b in stretches:
            lo, hi = max(a, z['fromM']), min(b, z['toM'])
            if hi > lo: Z.append({**{k: v for k, v in z.items() if k not in ('pavedM', 'centre', 'patches')}, 'fromM': lo, 'toM': hi, 'surface': 'fresh', 'tone': .92, 'warm': .1})
    S['road']['zones'] = sorted(Z, key=lambda z: z['fromM'])


def cut(a, b, holes, pad=0):
    out = [(a, b)]
    for c, d in holes: out = [q for x, y in out for q in ((x, min(y, c - pad)), (max(x, d + pad), y)) if q[1] - q[0] > 1]
    return out


# ====================================================================================== Cipressa e Poggio
def cipressapoggio():
    END = 26850; FIN = END - 60; CIPRESSA, POGGIO = 5715, 21303
    R = random.Random(41)
    S = base('cipressapoggio', 'Cipressa e Poggio', 'Riviera dei Fiori, Liguria, Italy',
             'The spring classic’s last hour: from San Lorenzo up through the olive terraces to Cipressa, down to the sea, along the Aurelia by Arma di Taggia, '
             'over the Poggio between the flower growers’ glasshouses and down into Sanremo for the sprint. A clear March afternoon, the sea on your left.', 4101)
    S['sea'] = True; S['oceanSide'] = 'left'
    S['terrainBuild'].update(coastline='s', padM=7000, lakes=True)
    S['sound'] = {'note': 'the surf along the Aurelia, gulls, the towns’ church bells, the race-day crowd and the finish’s loudspeaker', 'base': {'woods': 0.2, 'open': 0.3}}
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 36, 'az': 226}, 'windowM': 6000}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': 0.08, 'warm': 0.34, 'lift': 0.015, 'sun': 1.12, 'sky': 0.96}}
    S['biome'] = 'coast'
    S['palette'] = {'grass': '#76874b', 'meadow': '#98965a', 'rock': '#a99f8a', 'cliff': '#a3957b', 'snow': '#f1f4f5', 'water': '#1f7396', 'shallowWater': '#58aeb4', 'forest': '#4a5f3c', 'canopy': '#3e5434', 'sand': '#cfc0a0',
                    'farTint': '#8fa3b0', 'farTintAmount': 0.3, 'ice': '#dfe9ef', 'scree': '#b8ab92', 'cutRock': '#a6967a', 'burn': '#a6a196', 'fireweed': '#b97cc0', 'shrub': '#4c6339', 'hay': '#b3a870', 'farmland': '#9a9563', 'village': '#a89c88', 'villageAmount': 0.7}
    S['snowLineM'] = 9000; S['treelineM'] = 4000; S['packs'] = ['italia']
    S['vegetation'] = med_vegetation(
        [{'maxM': 60, 'mix': {'olivo': .34, 'palmizio': .12, 'pinodom': .2, 'leccio': .2, 'cipresso': .08, 'mimosa': .06}, 'wet': {'leccio': .6, 'olivo': .4}},
         {'maxM': 9000, 'mix': {'olivo': .66, 'leccio': .14, 'pinodom': .07, 'cipresso': .07, 'mimosa': .06}, 'sunny': {'olivo': .82, 'cipresso': .08, 'mimosa': .1}, 'shady': {'leccio': .4, 'olivo': .45, 'pinodom': .15}}],
        {'palmizio': .3, 'olivo': .22, 'pinodom': .18, 'leccio': .12, 'cipresso': .08, 'mimosa': .1},
        {k: [['erbaverde', .5], ['pratino', .85], ['erbasecca', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')},
        ['pratino', 'erbaverde', 'tarassaco', 'erbaverde', 'margherita', 'pratino'], {'olivo': .72, 'leccio': .1, 'cipresso': .07, 'pinodom': .06, 'mimosa': .05})
    S['vista'] = {'rock': {'ribs': .4, 'ledges': .75, 'scree': .2, 'cuts': .4}, 'meadow': {'mottle': .8}, 'forest': {'crowns': .9, 'boost': 1.6}, 'haze': {'strength': .5, 'rangeM': 7000, 'falloffM': 700, 'blue': .4},
                  'ridgeInk': {'strength': .25, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 18, 'minM': 6000, 'maxM': 15000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 2200, 'fogFarM': 26000, 'airDensity': 0.00034, 'airFalloff': 0.0016}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Spring sun', 'clouds': 'Clouds off the sea', 'rain': 'A wet classic'}}
    S['water'] = {'lakeReachM': 3000}
    S['suite'] = {'kit': 'common', 'note': 'the common suite with the Italian grown trees', 'trees': ITA_TREES, 'clouds': .3, 'vergeCards': {'density': .16, 'outM': 14, 'tint': ['#8a9a52', '#97a45c', '#7c8d48', '#a7a565'], 'flowers': .03}}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [
        {'fromM': 0, 'toM': 900, 'surface': 'fresh', 'tone': 1.15, 'warm': .12}, {'fromM': 900, 'toM': CIPRESSA + 200, 'surface': 'worn', 'patches': .5, 'tone': 1.32, 'warm': .22, 'pavedM': 6.2, 'centre': .7},
        {'fromM': CIPRESSA + 200, 'toM': 9300, 'surface': 'worn', 'patches': .7, 'tone': 1.36, 'warm': .25, 'pavedM': 6.0, 'centre': .6}, {'fromM': 9300, 'toM': 17600, 'surface': 'worn', 'tone': 1.22, 'warm': .15},
        {'fromM': 17600, 'toM': POGGIO + 100, 'surface': 'worn', 'patches': .6, 'tone': 1.3, 'warm': .2, 'pavedM': 6.4, 'centre': .7}, {'fromM': POGGIO + 100, 'toM': 23400, 'surface': 'patched', 'tone': 1.28, 'warm': .18, 'pavedM': 6.2, 'centre': .7},
        {'fromM': 23400, 'toM': END, 'surface': 'fresh', 'tone': 1.15, 'warm': .1}]}
    S['verge']['markers']['climbs'] = [{'name': 'Cipressa', 'fromM': 300, 'toM': CIPRESSA}, {'name': 'Poggio', 'fromM': 17600, 'toM': POGGIO}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 700, 'toM': 9200, 'dropM': 3, 'openAtBuildingsM': 14, 'stones': ITA_STONE}, {'fromM': 12600, 'toM': 14300, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14, 'stones': ITA_STONE}, {'fromM': 15400, 'toM': 17500, 'dropM': 3, 'openAtBuildingsM': 14, 'stones': ITA_STONE},
                                         {'fromM': 17700, 'toM': 23000, 'dropM': 3, 'openAtBuildingsM': 14, 'stones': ITA_STONE}], culverts={'fromM': 0, 'toM': 23000, 'minDepthM': 3.5, 'maxCount': 30})
    S['poles'] = {'side': 'left', 'spacingM': 45, 'lateralM': 6.2}
    S['buildingKit'] = kit([{'preset': 'ligure'}])
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.5, 'frontM': 30, 'reachM': 1400, 'streetsM': 45, 'maxGrade': .3, 'zones': [[0, 400], [4500, 5000], [5600, 5950], [9600, 12500], [14400, 16300], [21100, 21500], [23300, END]], 'forecourts': []}
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': r, 'color': c} for a, b, r, c in ((0, 520, 22, '#b3a792'), (4550, 4950, 16, '#aca08b'), (5600, 5950, 18, '#aca08b'), (9800, 11300, 20, '#bdb19b'), (14450, 15450, 22, '#bdb19b'), (21130, 21480, 16, '#aca08b'), (23500, END, 24, '#b5aa97'))]
    # the race: the spring classic, an invented one
    S['raceDay'] = race(FIN, END, [(0, 260, .5, 2, .6, 'San Lorenzo al Mare'), (CIPRESSA - 320, CIPRESSA + 160, .7, 2, .85, 'Cipressa'), (POGGIO - 520, POGGIO + 120, .9, 3, .9, 'Il Poggio'), (FIN - 1200, FIN - 300, .5, 2, .75, 'Corso Cavallotti'), (FIN - 300, END, 1.1, 3, .9, 'Via Roma')],
                        kom=[(CIPRESSA - 30, 'Cipressa'), (POGGIO - 30, 'Poggio di Sanremo')], words=['CIPRESSA', 'POGGIO!', 'ORA O MAI PIÙ', 'SANREMO ♥'], seed=41)
    S['boards'] = [info(60, 'Classica dei Fiori', 'Cipressa e Poggio', '26,8 km all’arrivo'), *town(230, 'San Lorenzo al Mare', 700), info(560, 'Cipressa', '5 km', 'Strada provinciale'), *town(4480, 'Costarainera', 5050), *town(5560, 'Cipressa', 6250),
                   *town(8300, 'Aregai'), *town(9750, 'Santo Stefano al Mare', 11350), *town(11420, 'Riva Ligure', 12600), *town(14350, 'Arma di Taggia', 15500), *town(15900, 'Bussana', 16700), info(17350, 'Poggio di Sanremo', '4 km', 'a destra'),
                   *town(21060, 'Poggio di Sanremo', 21560), *town(23250, 'Sanremo'), {'atM': CIPRESSA - 10, 'kind': 'col', 'style': 'it', 'title': 'Cipressa', 'alt': 240, 'side': 'left'}, {'atM': POGGIO - 8, 'kind': 'col', 'style': 'it', 'title': 'Poggio di Sanremo', 'alt': 160, 'side': 'left'}]
    P = S['place']
    P += [at('it_chiesa', 43.85499, 7.94102, 15, 20), at('it_chiesa', 43.85147, 7.93148, 15, 20, scale=.8), at('it_chiesa', 43.83222, 7.84902, 15, 22), at('it_chiesa', 43.8290, 7.8155, 15, 18, scale=.85)]
    # the flower growers' glasshouses on the terraces either side of the Poggio, and a few below Cipressa
    for m, sd, l in ((18350, 'right', 26), (18700, 'left', 30), (19080, 'right', 24), (19230, 'right', 36), (19800, 'left', 28), (20150, 'right', 26), (20320, 'left', 40), (20620, 'right', 28), (20900, 'left', 26), (22050, 'right', 30), (3350, 'right', 34), (7300, 'left', 30)):
        P.append(put('it_serra', m, sd, l, facing='along', rot=R.choice((0, 6, -6)), clearM=14, unlessBuilt=14))
    # dry-stone terrace walls along the olive groves
    P += walls('cipressapoggio', ((1500, 2500), (3000, 4350), (6500, 7500), (18000, 18900), (20000, 20800)), R)
    # the shore: boats drawn up, beach huts and umbrellas, benches and lamps on the promenades, bars
    for m in (10180, 10192, 10204, 15210, 15222, 15234, 15246): P.append(put('it_gozzo', m, 'left', 15 + R.random() * 5, rot=R.choice((60, 75, 100)), unlessBuilt=4))
    for m in (10700, 14700, 14760, 14950): P.append(put('it_ombrelloni', m, 'left', 34, facing='along', rot=90, unlessBuilt=8, clearM=10))
    P += [put('it_cabine', 14820, 'left', 22, clearM=5, unlessBuilt=6), put('it_cabine', 10650, 'left', 22, clearM=5, unlessBuilt=6)]
    for a, b in ((9800, 11300), (14450, 15450), (24200, 25200), (25800, FIN - 120)):
        for k, m in enumerate(range(a, b, 45)): P.append(put('it_lampione', m, 'left', 5.1)); P += [put('it_panchina', m + 22, 'left', 5.3, rot=180)] if k % 2 == 0 else [put('it_vaso', m + 22, 'left', 5.4)]
    for m, sd in ((330, 'right'), (4880, 'right'), (5780, 'right'), (10950, 'right'), (15120, 'right'), (21340, 'right'), (25900, 'right'), (26350, 'right')): P += [put('it_tavolini', m, sd, 7.2, clearM=4, unlessBuilt=2), put('it_vespa', m + 8, sd, 5.5, facing='along', rot=20), put('it_vespa', m + 9.6, sd, 5.5, facing='along', rot=24)]
    for m, sd in ((1250, 'left'), (6900, 'left'), (19500, 'right'), (20700, 'left')): P += [put('it_ape', m, sd, 5.4, facing='along', clearM=2)]
    for m, sd in ((2650, 'right'), (4600, 'left'), (8420, 'right'), (12350, 'right'), (16250, 'right'), (22600, 'right')): P += [put('it_utilitaria', m, sd, 5.7, facing='along', clearM=2)]
    P += [put('it_edicola', m, sd, 6, clearM=2) for m, sd in ((2050, 'right'), (7100, 'right'), (19000, 'left'))]
    S['life'] = {'kit': 'coast', 'name': 'Riviera dei Fiori', 'movers': [
        {'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails off Santo Stefano', 'center': {'atM': 10500, 'side': -1, 'lateralM': 900}, 'count': 5, 'r': [200, 600], 'when': 'day'}]}
    S['finishView'] = {**FINISH_VIEW, 'bearingDeg': 165, 'side': 'left', 'pushM': 8, 'liftM': 30, 'pitchDeg': -9, 'arcUpM': 8}   # (up over the roofs of Via Roma: the sea)
    S['roadStub'] = {'lengthM': 80, 'markings': 'it'}
    S['places']['trimM'] = 5.2
    S['preview'] = {'positionM': 21000, 'camera': 'chase'}
    # [finish pilot] the old streets of San Lorenzo, Cipressa, Poggio and Sanremo's finish, in the low sun of a March afternoon, ahead on the way west
    old_town(S, [(16, 300), (5620, 5940), (21180, 21480), (26040, 26838)], seed=7, sun=(16, 248), baked='afternoon', colours={'top': '#4a76aa', 'horizon': '#a6bacb', 'sun': '#ffcb92', 'hemiSky': '#eadfcc', 'hemiGround': '#8f7c66'}, saturation=.94,
             walls=['#d8b795', '#e0cba2', '#cf9f8a', '#e6d8b8', '#c9a084', '#dfc4ae', '#d8c08c', '#cbaea0', '#e8dcc6', '#cfae88', '#c8b99f', '#d8ad9a'], busy=[(16, 260), (CIPRESSA - 95, CIPRESSA + 160), (POGGIO - 123, POGGIO + 120), (FIN - 300, END)], walkM=3.2)
    for c in S['raceDay']['crowd']:
        if c['name'] in ('Cipressa', 'Il Poggio', 'Via Roma'): c['rows'] = 2
        if c['name'] == 'Cipressa': c['perM'] = .5
    return S


# ====================================================================================== Siena
def siena():
    END = 21895; FIN = END - 45; PINZUTO, TOLFE, PORTA = 4534, 11143, 20930
    R = random.Random(52)
    S = base('siena', 'Siena', 'Crete Senesi, Tuscany, Italy',
             'The white roads’ finale: from Vico d’Arbia over the gravel walls of Colle Pinzuto and Le Tolfe, between cypresses, vines and bare clay hills, then in through the Fontebranda gate and up Via Santa Caterina to '
             'the Piazza del Campo. An early summer morning: dust, the sun low at the end of the street.', 4202)
    S['roadAlign'] = {'turns': {'minRadiusM': 12, 'maxShiftM': 5, 'marginM': 25}}
    S['sound'] = {'note': 'skylarks over the Crete, the city’s bells, the race-day crowd in the Campo', 'base': {'woods': 0.25, 'open': 0.3}}
    S['timeOfDay'] = 'morning'
    # [finish pilot, 19 Dec 2026] (owner's picture: an Italian street at low sun) the sun up over the roofs at the street's end, warm against a lit, cool shade; its shadows drawn finely in the old town
    OT = (20950, 21782)
    S['lighting'] = {'baked': 'morning', 'sun': {'elev': 14, 'az': 71}, 'windowM': 6000, 'shade': [1, .62], 'fine': {'spanM': 170, 'aheadM': 45, 'zones': [[20900, END]]},
                     'tune': {'elev': 14, 'az': 71, 'top': '#3d6ea8', 'horizon': '#93adc6', 'sun': '#ffc98c', 'hemiSky': '#eadcc6', 'hemiGround': '#8f7c66', 'hemiI': 1.95, 'sunI': 3.5, 'exposure': 1.12}}
    S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': .84, 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1.0, 'flare': 2}
    S['oldTown'] = {'kit': 'models/town/town-it.json', 'seed': 4, 'stretches': [{'fromM': OT[0], 'toM': OT[1], 'roadM': 3.5, 'walkM': 2.7, 'gaps': [[21690, 21694, 'left']]}], 'strings': [[21040, 21230, 30], [21300, 21480, 27], [21600, 21770, 25]], 'busy': [[21010, 21060], [21330, 21400], [21620, 21670]], 'bounce': {'color': '#d0ab86', 'k': .36}}
    S['effects'] = {'canopyShade': {}, 'sky': {'clouds': .22, 'glow': .42, 'burst': 1}, 'grade': {'saturation': 0.9, 'contrast': 0.07, 'warm': 0.85, 'lift': 0.025, 'sun': 1.16, 'sky': 0.9}}
    S['biome'] = 'forest'
    S['palette'] = {'turfNeutral': 1, 'grass': '#8f9452', 'meadow': '#b3a768', 'rock': '#b9a988', 'cliff': '#b8a785', 'snow': '#f1f4f5', 'water': '#5f8f8f', 'shallowWater': '#8fb0a0', 'forest': '#54663c', 'canopy': '#465733', 'sand': '#cdb993',
                    'farTint': '#a5a79c', 'farTintAmount': 0.34, 'ice': '#dfe9ef', 'scree': '#c9b996', 'cutRock': '#bca884', 'burn': '#a6a196', 'fireweed': '#b97cc0', 'shrub': '#5d6d3c', 'hay': '#bfae74', 'farmland': '#a8915f', 'village': '#a8957a', 'villageAmount': 0.7}
    S['snowLineM'] = 9000; S['treelineM'] = 4000; S['packs'] = ['italia']
    S['vegetation'] = med_vegetation(
        [{'maxM': 9000, 'mix': {'roverella': .36, 'olivo': .24, 'cipresso': .22, 'leccio': .12, 'pinodom': .06}, 'sunny': {'olivo': .5, 'cipresso': .3, 'roverella': .2}, 'shady': {'roverella': .55, 'leccio': .35, 'cipresso': .1}, 'wet': {'roverella': .8, 'leccio': .2}}],
        {'cipresso': .4, 'olivo': .25, 'pinodom': .2, 'leccio': .15},
        {k: [['erbasecca', .4], ['erbaverde', .8], ['pratino', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')},
        ['erbaverde', 'erbasecca', 'margherita', 'pratino', 'tarassaco', 'erbasecca'], {'roverella': .42, 'cipresso': .26, 'olivo': .22, 'leccio': .1})
    S['vista'] = {'rock': {'ribs': .25, 'ledges': .3, 'scree': .15, 'cuts': .45}, 'meadow': {'mottle': .95}, 'forest': {'crowns': .85, 'boost': 1.4}, 'haze': {'strength': .72, 'rangeM': 4200, 'falloffM': 600, 'blue': .12},
                  'ridgeInk': {'strength': .22, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 16, 'minM': 6000, 'maxM': 15000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 19000, 'air': 0.22, 'airDensity': 0.0005, 'airFalloff': 0.0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Dust and low sun', 'clouds': 'March clouds', 'rain': 'Mud'}}
    S['suite'] = {'kit': 'common', 'note': 'the common suite with the Italian grown trees', 'trees': ITA_TREES, 'clouds': .3, 'vergeCards': {'density': .16, 'outM': 14, 'tint': ['#a3a35a', '#b0a864', '#8f9a50', '#bdb075'], 'flowers': .03}}
    # the two gravel sectors (strada bianca), the lanes of the old town in stone
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [
        {'fromM': 0, 'toM': 3960, 'surface': 'worn', 'patches': .6, 'tone': 1.36, 'warm': .3, 'pavedM': 5.8, 'centre': 0}, {'fromM': 3960, 'toM': 6420, 'surface': 'sterrato', 'pavedM': 5.2}, {'fromM': 6420, 'toM': 7600, 'surface': 'worn', 'patches': .5, 'tone': 1.36, 'warm': .3, 'pavedM': 5.8, 'centre': 0},
        {'fromM': 7600, 'toM': 9960, 'surface': 'worn', 'tone': 1.25, 'warm': .2}, {'fromM': 9960, 'toM': TOLFE + 60, 'surface': 'sterrato', 'pavedM': 5.0}, {'fromM': TOLFE + 60, 'toM': 13400, 'surface': 'worn', 'patches': .7, 'tone': 1.36, 'warm': .3, 'pavedM': 5.4, 'centre': 0},
        {'fromM': 13400, 'toM': PORTA - 900, 'surface': 'worn', 'tone': 1.2, 'warm': .15}, {'fromM': PORTA - 900, 'toM': PORTA, 'surface': 'worn', 'patches': .5, 'tone': 1.3, 'warm': .2, 'pavedM': 6, 'centre': .6}, {'fromM': PORTA, 'toM': END, 'surface': 'cobble', 'tone': 1.12, 'warm': .25, 'edges': False}]}
    S['verge']['markers']['climbs'] = []
    S['mountainRoad'].update(guardwalls=[{'fromM': 12000, 'toM': PORTA - 60, 'dropM': 4, 'openAtBuildingsM': 14, 'stones': ITA_STONE}], culverts={'fromM': 0, 'toM': 20000, 'minDepthM': 3.5, 'maxCount': 24})
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 13500, 'preset': 'crete'}, {'fromM': 13500, 'toM': PORTA - 120, 'preset': 'ligure', 'schemes': [{'wall': '#d9b88c', 'trim': '#5b4a38', 'frame': '#efe8da', 'accent': '#b97b58'}, {'wall': '#c98f67', 'trim': '#3f5a46', 'frame': '#efe8da', 'accent': '#e6d6b6'}, {'wall': '#e2cda6', 'trim': '#6b4a33', 'frame': '#efe8da', 'accent': '#c08a64'}], 'walls': {'render': .55, 'brick': .45}, 'roofs': {'canal': 1}, 'flowerBoxes': .15},
                            {'fromM': PORTA - 120, 'preset': 'siena-centro'}], reachM=4000)
    S['andenes'] = {'fromM': 13500, 'toM': END, 'widthM': 1.4, 'frontM': 30, 'reachM': 900, 'streetsM': 45, 'maxGrade': .3, 'zones': [[13600, PORTA - 700], [OT[1] + 6, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 14000, 'toM': PORTA - 900, 'reachM': 14, 'color': '#a99c88'}, {'fromM': PORTA - 40, 'toM': 21700, 'reachM': 45, 'color': '#a3937d'}, {'fromM': 21700, 'toM': END, 'reachM': 85, 'color': '#b98566', 'pattern': 'brick'}]
    S['raceDay'] = race(FIN, END, [(0, 220, .5, 2, .6, "Vico d'Arbia"), (PINZUTO - 330, PINZUTO + 120, .9, 3, .9, 'Colle Pinzuto'), (TOLFE - 420, TOLFE + 120, 1.0, 3, .95, 'Le Tolfe'), (PORTA - 160, PORTA - 6, .9, 2, .9, 'Porta Fontebranda'), (21010, 21060, .4, 1, .8, 'Fontebranda'), (21330, 21400, .4, 1, .8, 'Via Santa Caterina'), (21620, 21670, .4, 1, .8, 'Via Santa Caterina'), (OT[1], END, 1.1, 3, .9, 'Piazza del Campo')],
                        kom=[(PINZUTO, 'Colle Pinzuto'), (TOLFE, 'Le Tolfe')], words=['LE TOLFE', 'POLVERE', 'PINZUTO', 'SIENA ♥'], seed=52,
                        paint=[{'fromM': 0, 'toM': 220, 'perKm': 26, 'words': .85}, {'fromM': TOLFE + 80, 'toM': TOLFE + 300, 'perKm': 24, 'words': .85}, {'fromM': PORTA - 900, 'toM': PORTA - 40, 'perKm': 24, 'words': .85}])
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 260}, {'fromM': OT[1], 'toM': END}]   # (none in the old street: people on its pavement)
    S['raceDay']['flags'] = FLAGS + [['v', '#f4f5f0', '#1a1a1c'], ['h', '#1f7a4a', '#e8a53a'], ['h', '#2a5fa8', '#f4f5f0']]   # (the black and white of the city, two invented neighbourhood banners)
    S['boards'] = [info(60, 'Classica del Tufo', 'Settori bianchi · Siena', '21,9 km all’arrivo'), *town(120, "Vico d'Arbia", 420), *town(3060, 'Pieve a Bozzone', 3500), info(3930, 'Settore 1', 'Colle Pinzuto · 2,4 km', '★★★★'), *town(7380, 'Monteliscai', 7700),
                   info(9930, 'Settore 2', 'Le Tolfe · 1,2 km', '★★★★'), *town(TOLFE + 90, 'Le Tolfe'), *town(13700, 'Siena'), info(17750, 'Centro', 'Porta Fontebranda', '3 km')]
    P = S['place']
    P += [{'asset': 'it_mangia', 'lat': 43.318082, 'lon': 11.332053, 'rot': 50.6, 'clearM': 26, 'pinned': True, 'overRoad': True, 'boxM': [58.6, 18.6]}, put('it_porta', PORTA, 'right', 0, facing='along', clearM=12, overRoad=True)]
    # the country: cypress rows come from the plan below; vines, walls, shrines, carts
    for m, sd, l in ((1500, 'right', 20), (1514, 'right', 20), (1528, 'right', 20), (1500, 'right', 33), (1514, 'right', 33), (1528, 'right', 33), (4900, 'left', 18), (4914, 'left', 18), (4928, 'left', 18), (4942, 'left', 18), (4900, 'left', 31), (4914, 'left', 31), (4928, 'left', 31), (4942, 'left', 31),
                     (8700, 'right', 22), (8714, 'right', 22), (8728, 'right', 22), (8742, 'right', 22), (8700, 'right', 35), (8714, 'right', 35), (8728, 'right', 35), (8742, 'right', 35), (12050, 'left', 18), (12064, 'left', 18), (12078, 'left', 18), (12050, 'left', 31), (12064, 'left', 31), (12078, 'left', 31)):
        P.append(put('it_vigna', m, sd, l, facing='along', clearM=8, unlessBuilt=8))
    P += walls('siena', ((2350, 2700), (5200, 5500), (11250, 11600), (20250, 20800)), R, 5.4)
    P += [put('it_edicola', m, sd, 5.8, clearM=2) for m, sd in ((3230, 'left'), (7650, 'right'), (12700, 'left'))]
    P += [put('it_ape', 4420, 'right', 6.2, facing='along', clearM=2), put('it_ape', 11210, 'left', 5.8, facing='along', clearM=2), put('it_utilitaria', 2250, 'left', 6, facing='along', clearM=2), put('it_utilitaria', 12360, 'right', 5.8, facing='along', clearM=2)]
    for m in (21130, 21400, 21700): P += [put('it_vaso', m, 'left', 4.6, unlessBuilt=1), put('it_lampione', m + 20, 'right', 4.5, unlessBuilt=1)]
    P += [put('it_tavolini', END - 22, 'left', 14, clearM=4), put('it_tavolini', END - 36, 'left', 15, clearM=4)]
    S['routeTrees'] = []
    S['life'] = {'kit': 'wildlife', 'name': 'Crete Senesi', 'ravens': 4, 'eagles': 1, 'moments': [], 'sheep': [{'atM': 2700, 'radiusM': 300, 'count': 20, 'lateralM': 140}, {'atM': 5700, 'radiusM': 260, 'count': 16, 'lateralM': 130}, {'atM': 9000, 'radiusM': 260, 'count': 14, 'lateralM': 150}]}
    S['finishView'] = {**FINISH_VIEW, 'coastM': 42, 'brakeMps2': 3.4, 'bearingDeg': 140, 'side': 'left', 'pushM': -50, 'liftM': 4, 'pitchDeg': 24, 'arcM': 8, 'arcUpM': 3}   # (back across the Campo: the palace and its tower)
    S['places']['trimM'] = 5.0
    S['preview'] = {'positionM': 10900, 'camera': 'chase'}
    return S


# ====================================================================================== Ghisallo
def ghisallo():
    END = 13440; FIN = END - 60; BELLAGIO, CLIMB, GUELLO, CIVENNA = 4180, 4750, 9000, 11150
    R = random.Random(63)
    S = base('ghisallo', 'Ghisallo', 'Lago di Como, Lombardy, Italy',
             'The autumn classic’s climb: along the Lario to Bellagio, then up the hairpins through chestnut woods in October colour, over the shelf at Civenna and up the last ramp to the cyclists’ chapel of the Madonna del Ghisallo (754 m).', 4303)
    S['terrainBuild'].update(lakeNames=[['Lago di Como', 45.99, 9.25]], nameRadiusM=9000, minLakeHa=20, lakeLevels=[{'lat': 45.975, 'lon': 9.225, 'level': 189, 'belowM': 60, 'aboveM': 1.5}])   # (the tiles' own level; the real one is 198 m)
    S['sound'] = {'note': 'water on the lake wall, the chapel’s bells, dry leaves, the race-day crowd', 'base': {'woods': 0.4, 'open': 0.2}}
    S['season'] = 'fall'
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 30, 'az': 214}, 'windowM': 6000}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': 0.08, 'warm': 0.5, 'lift': 0.015, 'sun': 1.12, 'sky': 0.92}}
    S['palette'] = {**S['palette'], 'turfNeutral': .6, 'grass': '#748347', 'meadow': '#92945a', 'rock': '#a49d90', 'cliff': '#9d9483', 'water': '#2f6a7c', 'shallowWater': '#6f9d9a', 'forest': '#8a6a38', 'canopy': '#7d6534', 'farTint': '#93a0a6', 'shrub': '#6d6a35', 'village': '#a09584'}
    S['snowLineM'] = 2600; S['treelineM'] = 1900; S['packs'] = ['alps', 'italia']
    V = S['vegetation']
    V.update(canopyM=19, edge={'mownM': 5, 'shrubM': 7.5}, cover=['pratino', 'shortgrass', 'haygrass', 'shortgrass', 'margherita', 'erbasecca'], coverBoost=1.8, sliceScatter=True,
             windows={'everyM': 520, 'lengthM': 200, 'reachM': 320, 'downhill': True, 'downhillM': 200, 'keep': .08, 'atLengthM': 420, 'at': list(range(200, 4400, 400))})
    Z = V['zones']
    Z['dryBelowM'] = 300
    Z['bands'] = [{'maxM': 270, 'mix': {'cipresso': .2, 'leccio': .24, 'palmizio': .06, 'castagno': .2, 'ash': .14, 'olivo': .16}, 'shady': {'castagno': .5, 'ash': .3, 'leccio': .2}},
                  {'maxM': 620, 'mix': {'castagno': .46, 'ash': .14, 'beech': .18, 'fieldmaple': .18, 'cipresso': .04}, 'sunny': {'castagno': .6, 'roverella': .25, 'fieldmaple': .15}, 'shady': {'castagno': .4, 'beech': .35, 'ash': .25}},
                  {'maxM': 9000, 'mix': {'beech': .45, 'castagno': .2, 'ash': .12, 'fieldmaple': .1, 'aspruce': .08, 'alarch': .05}}]
    Z['town'] = {'cipresso': .3, 'palmizio': .12, 'leccio': .2, 'olivo': .16, 'fieldmaple': .22}
    Z['broadleaf'] = {'castagno': .5, 'beech': .25, 'ash': .15, 'fieldmaple': .1}
    Z['crowns'] = {**ITA_CROWNS, 'beech': [6.5, 5.5], 'ash': [5.5, 6], 'fieldmaple': [4.5, 3.5]}
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], **ITA_TREES, 'castagno0': 'castagnoF', 'castagno1': 'castagnoF', 'beech0': 'faggioF', 'beech1': 'castagnoF', 'fieldmaple0': 'aceroF', 'ash0': 'frassinoF', 'ash1': 'castagno', 'alarch0': 'larch', 'alarch1': 'larch'}, 'treesNote': 'October: chestnuts half turned, beech and maple in colour; the lake shore’s evergreens',
                  'vergeCards': {'density': .16, 'outM': 14, 'tint': ['#8d9850', '#a09a56', '#7c8a48', '#b09a5a'], 'flowers': .02}}
    S['litter'] = .5
    S['vista'] = {'rock': {'ribs': .8, 'ledges': .7, 'scree': .4, 'cuts': .6}, 'snow': {'gullies': .2, 'ledges': .1}, 'meadow': {'mottle': .7}, 'forest': {'crowns': .9, 'boost': 1.5}, 'haze': {'strength': .68, 'rangeM': 4800, 'falloffM': 800, 'blue': .35},
                  'ridgeInk': {'strength': .34, 'thresh': .22, 'startM': 450}, 'clouds': {'count': 22, 'minM': 6000, 'maxM': 15000, 'spanM': 1200}}
    S['atmosphere'] = {'fogNearM': 1600, 'fogFarM': 21000, 'airDensity': 0.0004, 'airFalloff': 0.0012, 'lakeMist': .5}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'October light', 'clouds': 'Mist on the Grigne', 'rain': 'Autumn rain'}, 'bankTop': 60, 'bank': .5}
    S['water'] = {'lakeReachM': 7500, 'style': 'lake'}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': BELLAGIO, 'surface': 'worn', 'tone': 1.25, 'warm': .2, 'pavedM': 5.8, 'centre': .6}, {'fromM': BELLAGIO, 'toM': CLIMB + 600, 'surface': 'worn', 'patches': .5, 'tone': 1.25, 'warm': .2, 'pavedM': 6.2},
        {'fromM': CLIMB + 600, 'toM': GUELLO, 'surface': 'worn', 'patches': .5, 'tone': 1.3, 'warm': .22, 'pavedM': 6.2, 'centre': .8}, {'fromM': GUELLO, 'toM': 12100, 'surface': 'fresh', 'tone': 1.18, 'warm': .12}, {'fromM': 12100, 'toM': END, 'surface': 'worn', 'tone': 1.28, 'warm': .2, 'pavedM': 6.4}]}
    S['verge']['markers']['climbs'] = [{'name': 'Ghisallo', 'fromM': CLIMB, 'toM': END}]
    S['verge']['debris'] = [{'fromM': CLIMB + 800, 'toM': GUELLO, 'density': .3}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 0, 'toM': BELLAGIO, 'dropM': 2, 'openAtBuildingsM': 12, 'stones': ITA_STONE}, {'fromM': CLIMB + 300, 'toM': END - 80, 'dropM': 3.5, 'openAtBuildingsM': 14, 'stones': ITA_STONE}], culverts={'fromM': 0, 'toM': END, 'minDepthM': 3.5, 'maxCount': 20}, chevrons={'fromM': CLIMB, 'chevronDeg': 55})
    S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .6, 'color': '#a39b8c'}
    S['buildingKit'] = kit([{'preset': 'lariana'}])
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.3, 'frontM': 26, 'reachM': 1200, 'streetsM': 45, 'maxGrade': .3, 'zones': [[3500, 5400], [8750, 9300], [10900, 11500], [12900, END]], 'forecourts': []}
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#a89e8d'} for a, b, r in ((3550, 4700, 16), (8800, 9250, 12), (10950, 11450, 12), (FIN - 70, END, 20))]
    S['raceDay'] = race(FIN, END, [(0, 220, .5, 2, .6, 'Lungolago'), (BELLAGIO - 150, BELLAGIO + 260, .6, 2, .7, 'Bellagio'), (6300, 6900, .5, 2, .85, 'I tornanti'), (CIVENNA - 130, CIVENNA + 150, .5, 2, .75, 'Civenna'), (FIN - 900, FIN - 250, .6, 2, .85, 'Ultimo chilometro'), (FIN - 250, END, 1.1, 3, .9, 'Madonna del Ghisallo')],
                        kom=[(FIN - 90, 'Madonna del Ghisallo')], words=['GHISALLO ♥', 'SUONA LE CAMPANE', 'FOGLIE MORTE'], seed=63)
    S['boards'] = [info(60, 'Classica delle Foglie', 'Il Ghisallo', '13,4 km all’arrivo'), *town(3480, 'Bellagio', 5500), info(CLIMB - 60, 'Madonna del Ghisallo', '8,7 km', 'm 754 s.l.m.'), *town(8760, 'Guello', 9350), *town(10850, 'Civenna', 11600), *town(12950, 'Magreglio'),
                   {'atM': FIN + 12, 'kind': 'col', 'style': 'it', 'title': 'Colle del Ghisallo', 'alt': 754, 'side': 'left'}]
    P = S['place']
    P += [{'asset': 'it_ghisallo', 'lat': 45.92422, 'lon': 9.26776, 'faceRoad': True, 'frontM': 12, 'clearM': 14}, put('it_ciclista', FIN - 24, 'right', 10, clearM=5), put('it_villa', 1650, 'right', 26, clearM=18), put('it_villa', 2900, 'left', 25, clearM=18, unlessBuilt=12), put('it_villa', 5050, 'right', 30, clearM=18, unlessBuilt=12)]
    for m in range(250, 4100, 62): P.append(put('it_lampione', m, 'left', 4.7, unlessBuilt=1)) if 1400 < m else None
    for m in (3700, 3960, 4260, 4420): P += [put('it_tavolini', m, 'left', 7, clearM=4, unlessBuilt=2), put('it_vaso', m + 9, 'left', 5.2, unlessBuilt=1)]
    for m in (3500, 3512, 3524): P.append(put('it_gozzo', m, 'left', 11, rot=80, unlessBuilt=3))
    P += walls('ghisallo', ((6950, 7600), (9300, 10400), (11650, 12500)), R, 5.3)
    P += [put('it_edicola', m, sd, 5.8, clearM=2) for m, sd in ((5750, 'right'), (8100, 'right'), (12250, 'left'))] + [put('it_fontana', 9080, 'right', 5.8, clearM=2), put('it_fontana', 11220, 'left', 5.8, clearM=2)]
    P += [put('it_vespa', 4268, 'left', 5.3, facing='along', rot=20), put('it_utilitaria', 5480, 'right', 5.6, facing='along', clearM=2), put('it_utilitaria', 9010, 'left', 5.6, facing='along', clearM=2), put('it_utilitaria', 11100, 'right', 5.6, facing='along', clearM=2), put('it_ape', 10500, 'left', 5.6, facing='along', clearM=2)]
    P += [put('it_panchina', FIN - 40 - k * 7, 'left', 5.6, rot=180) for k in range(3)]
    S['life'] = {'kit': 'wildlife', 'name': 'Triangolo Lariano', 'ravens': 5, 'eagles': 1, 'moments': [{'kind': 'cow', 'atM': 10250, 'count': 3, 'where': 'valley', 'lateralM': [14, 28], 'spacingM': 12}], 'cows': [{'atM': 12000, 'radiusM': 220, 'count': 6, 'lateralM': 90}],
                 'movers': [{'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails on the Lario', 'center': {'atM': 2200, 'side': -1, 'lateralM': 600}, 'count': 4, 'r': [150, 420], 'when': 'day'}]}
    S['finishView'] = {**FINISH_VIEW, 'bearingDeg': 28, 'side': 'left', 'pushM': 22, 'liftM': 12, 'pitchDeg': -5}   # (north over the lake's arm to the Grigne)
    S['sites'] = [{'name': 'Piazzale del Ghisallo', 'lat': 45.92392, 'lon': 9.26738, 'widthM': 84, 'lengthM': 130, 'angle': 0, 'levelM': 750.35}]
    S['roadStub'] = {'lengthM': 80, 'markings': 'it', 'path': [[45.924172, 9.267553], [45.924109, 9.267515], [45.923939, 9.267372], [45.923759, 9.267217]]}
    S['places']['trimM'] = 5.2
    S['preview'] = {'positionM': 7000, 'camera': 'chase'}
    # [finish pilot] Bellagio, Guello and Civenna as old streets, in the low sun of an October afternoon
    old_town(S, [(3880, 4420), (8790, 9050), (11290, 11650)], seed=11, sun=(18, 234), baked='afternoon', colours={'top': '#3d6ea8', 'horizon': '#9ab0c4', 'sun': '#ffc88e', 'hemiSky': '#eadcc6', 'hemiGround': '#8f7c66'}, saturation=.92, air=.35, busy=[(BELLAGIO - 150, BELLAGIO + 240)])
    return S


# ====================================================================================== Tre Cime
def trecime():
    END = 7583; FIN = END - 60; ANTORNO, RAMP = 2260, 3960
    R = random.Random(74)
    S = base('trecime', 'Tre Cime', 'Dolomites, Veneto, Italy',
             'The summit finish under the three towers: from Lake Misurina past the little Lago d’Antorno, a breather through the larches, then four kilometres of steep bends up bare rock to the Rifugio Auronzo (2,304 m). Early June: the last snow in the gullies.', 4404)
    S['roadAlign'] = {'turns': {'minRadiusM': 12, 'maxShiftM': 5, 'marginM': 25}}
    S['places']['liftsM'] = 1500; S['cables'] = {'lifts': True, 'power': True, 'reachM': 4000}
    S['terrainBuild'].update(lakeNames=[['Lago di Misurina', 46.5822, 12.2537], ["Lago d'Antorno", 46.5950, 12.2652]], minLakeHa=.5, nameRadiusM=700, padM=8000,
                             lakeLevels=[{'lat': 46.5816, 'lon': 12.2535, 'level': 1741, 'belowM': 4, 'aboveM': 1.2}, {'lat': 46.5947, 'lon': 12.2651, 'level': 1866.5, 'belowM': 3, 'aboveM': .9}])
    S['sound'] = {'note': 'cowbells below the bends, ravens, wind on the rock, the race-day crowd at the refuge', 'base': {'woods': 0.3, 'open': 0.35}, 'rules': {'cowbells': True}}
    S['lighting'] = {'baked': 'midday', 'sun': {'elev': 52, 'az': 205}, 'windowM': 6000}
    S['palette'] = {**S['palette'], 'alpineScree': .9, 'turfNeutral': .9, 'grass': '#7f9358', 'meadow': '#a09f70', 'rock': '#c0b09a', 'cliff': '#cbb79c', 'scree': '#d3c6b0', 'cutRock': '#c4b39a', 'water': '#2f8a8e', 'shallowWater': '#7fc0ae', 'farTint': '#93a3b4'}
    S['snowLineM'] = 2520; S['treelineM'] = 2060
    V = S['vegetation']
    V.update(canopyM=21, coverBoost=2.0, sliceScatter=True, windows={'everyM': 600, 'lengthM': 180, 'reachM': 300, 'downhill': True, 'downhillM': 160, 'keep': .1, 'atLengthM': 200, 'at': [400, 2300]})
    V['zones']['bands'] = [{'maxM': 1850, 'mix': {'aspruce': .55, 'alarch': .35, 'arolle': .1}}, {'mix': {'alarch': .5, 'aspruce': .22, 'arolle': .28}}]
    V['zones']['broadleaf'] = {'alarch': .6, 'aspruce': .4}; V['zones']['town'] = {'alarch': .5, 'aspruce': .5}
    V['zones']['conifer'] = {'aspruce': .5, 'alarch': .35, 'arolle': .15}
    S['vista'] = {'rock': {'ribs': 1.0, 'ledges': 1.0, 'scree': .9, 'cuts': .8}, 'snow': {'gullies': .95, 'ledges': .7}, 'meadow': {'mottle': .7}, 'forest': {'crowns': .85, 'boost': 1.6}, 'haze': {'strength': .5, 'rangeM': 7000, 'falloffM': 1000, 'blue': .42},
                  'ridgeInk': {'strength': .38, 'thresh': .2, 'startM': 500}, 'clouds': {'count': 26, 'minM': 5500, 'maxM': 15000, 'spanM': 1200}}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': 900, 'surface': 'worn', 'tone': 1.3, 'warm': .2}, {'fromM': 900, 'toM': RAMP, 'surface': 'worn', 'patches': .6, 'tone': 1.38, 'warm': .25, 'pavedM': 6.2, 'centre': .5}, {'fromM': RAMP, 'toM': END, 'surface': 'alpine', 'tone': 1.45, 'warm': .22, 'pavedM': 6.4, 'centre': .4, 'gravel': .12}]}
    S['verge']['markers']['climbs'] = [{'name': 'Tre Cime', 'fromM': 900, 'toM': END}]
    S['verge'].update(poles=[{'fromM': RAMP, 'toM': END - 250, 'spacingM': 40}], debris=[{'fromM': RAMP, 'toM': END - 300, 'density': .6}])
    S['mountainRoad'].update(guardwalls=[{'fromM': 1100, 'toM': 2200, 'dropM': 3.5, 'openAtBuildingsM': 14, 'stones': ITA_STONE}, {'fromM': RAMP, 'toM': END - 120, 'dropM': 3.5, 'openAtBuildingsM': 14, 'stones': ITA_STONE}], culverts={'fromM': 0, 'toM': END, 'minDepthM': 3.5, 'maxCount': 14},
                             snowbanks=[{'lat': 46.6080, 'lon': 12.2885, 'radiusM': 420, 'count': 34}, {'lat': 46.6145, 'lon': 12.2985, 'radiusM': 380, 'count': 40}])
    S['suite'] = {**S['suite'], 'vergeCards': {'density': .12, 'outM': 14, 'tint': ['#8f9f5a', '#a3a866', '#869452', '#b3ad74'], 'flowers': .05}}
    S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .6, 'color': '#bfae96'}
    V.update(cover=['shortgrass', 'grass', 'gentian', 'shortgrass', 'marguerite', 'shortgrass'], coverScale=[.45, .8], vergeDensity=.6)
    V['zones']['grasses'] = {k: [['shortgrass', .8], ['grass', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}
    S['buildingKit'] = kit([{'preset': 'cadore'}])
    S['raceDay'] = race(FIN, END, [(0, 260, .6, 2, .65, 'Lago di Misurina'), (ANTORNO - 160, ANTORNO + 120, .45, 2, .75, "Lago d'Antorno"), (RAMP + 100, RAMP + 420, .4, 2, .85, 'Il casello'), (FIN - 2000, FIN - 400, .5, 2, .9, 'Gli ultimi tornanti'), (FIN - 400, END, 1.1, 3, .95, 'Rifugio Auronzo')],
                        kom=[(FIN - 110, 'Cima Tre Cime')], words=['TRE CIME', '18% !!', 'CIELO!', 'NEVE E FATICA'], seed=74)
    S['boards'] = [info(60, 'Arrivo in quota', 'Tre Cime di Lavaredo', '7,5 km · m 2304'), *town(140, 'Misurina', 1150), info(1000, 'Tre Cime di Lavaredo', 'Rifugio Auronzo 6,6 km'), info(ANTORNO - 70, "Lago d'Antorno", 'm 1866 s.l.m.'), info(RAMP + 60, 'Strada panoramica', 'Pendenza max 18 %'),
                   {'atM': FIN + 8, 'kind': 'col', 'style': 'it', 'title': 'Rifugio Auronzo', 'alt': 2304, 'side': 'left'}]
    P = S['place']
    P += [{'asset': 'it_cime', 'lat': 46.6179, 'lon': 12.3016, 'rot': 0, 'scale': 1.15, 'yAbs': 2370, 'pinned': True, 'overRoad': True}]
    P += [{'asset': 'it_rifugio', 'lat': 46.61225, 'lon': 12.29545, 'faceRoad': True, 'frontM': 9, 'clearM': 26}]
    for a, b, sd in ((60, 200, 'right'), (1250, 1750, 'right'), (2350, 2750, 'left'), (3000, 3500, 'right'), (3500, 3850, 'left')): P += along('it_staccionata', a, b, sd, 5.8, 6.0, R, .08, .3)
    P += [put('it_malga', 3300, 'left', 34, clearM=9), put('it_malga', 2950, 'right', 42, clearM=9), put('it_croce', 2480, 'right', 5.8, clearM=2), put('it_croce', RAMP + 40, 'left', 6, clearM=2), put('it_croce', FIN - 160, 'right', 7, clearM=2), put('it_fontana', 560, 'right', 6, clearM=2)]
    P += [put('it_panchina', m, sd, 5.6, rot=180) for m, sd in ((250, 'left'), (300, 'left'), (420, 'left'), (2290, 'left'), (2310, 'left'))] + [put('it_tavolini', 600, 'left', 7.5, clearM=4, unlessBuilt=2), put('it_vaso', 611, 'left', 5.6)]
    P += [put('it_utilitaria', m, sd, 5.9, facing='along', clearM=2) for m, sd in ((690, 'left'), (700, 'left'), (2215, 'right'), (2224, 'right'))]
    S['life'] = {'kit': 'wildlife', 'name': 'Dolomiti', 'ravens': 7, 'eagles': 2, 'moments': [{'kind': 'marmot', 'atM': 4700, 'count': 2, 'where': 'uphill', 'lateralM': [10, 20], 'spacingM': 7}, {'kind': 'marmot', 'atM': 5750, 'count': 2, 'where': 'uphill', 'lateralM': [9, 18], 'spacingM': 6}, {'kind': 'cow', 'atM': 3150, 'count': 3, 'where': 'valley', 'lateralM': [14, 28], 'spacingM': 12}],
                 'cows': [{'atM': 3400, 'radiusM': 260, 'count': 10, 'lateralM': 90}, {'atM': 2900, 'radiusM': 200, 'count': 6, 'lateralM': 90}], 'marmots': [{'atM': 5200, 'radiusM': 160, 'count': 4}, {'atM': 6900, 'radiusM': 140, 'count': 3}]}
    S['finishView'] = {**FINISH_VIEW, 'bearingDeg': 36, 'side': 'right', 'pushM': -20, 'liftM': 8, 'pitchDeg': 20}   # (up at the three towers)
    S['roadStub'] = {'lengthM': 24, 'markings': 'it'}
    S['preview'] = {'positionM': 6300, 'camera': 'chase'}
    return S


SCENES = {'cipressapoggio': cipressapoggio, 'siena': siena, 'ghisallo': ghisallo, 'trecime': trecime}


def main():
    for rid in (sys.argv[1:] or SCENES):
        from settle import apply; S = apply(rid, SCENES[rid]())      # [region toolbox] the exact spots tools/settle.py found
        items = list(S.items())
        out = ['{'] + [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' + (',' if i < len(items) - 1 else '') for i, (k, v) in enumerate(items)] + ['}']
        path = os.path.join(SC, f'{rid}.json')
        open(path, 'w').write('\n'.join(out) + '\n')
        print(f'wrote routes/scenes/{rid}.json ({len(S)} keys, {len(S["place"])} placed models)')


if __name__ == '__main__': main()
