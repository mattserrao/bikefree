#!/usr/bin/env python3
"""[colombia 2, 17 Dec 2026] Writes Colombia's second set of scenes: Chicamocha, Alto de Letras, Valle de Cocora, Cartagena (the Vuelta de los Cóndores).

Owner, 17 Dec: "Build 1-4 on a test branch … The goal: create the maps using the same process. Then spend time polishing the maps once finished. Textures,
blender .py for modeling, road curve smoothing, details along routes." Answers: Letras from Padua, a second start at Delgaditas; Chicamocha in late afternoon
light with the cable car, goats and condors, fruit and snack stalls, and a second start partway up; Letras through the clouds, the Nevado del Ruiz larger than life
near the top; Cocora ends at the hamlet, mist lifting; Cartagena at sunset, crowds in the old town; crowds in towns and at finishes only; landmark models, ordinary
buildings and windows, and textures matter most; kit themes: wax palm and misty green, canyon red and cactus.

It stands on tools/andes_scenes.py (KM 18's and Pico de Águila's tropical scenery: the "andes" pack) and the Morocco row's helpers; plants: the "cordillera" pack.

  python3 tools/build_park_routes.py <id>       the road (routes/catalog.json)
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/fetch_open_landdata.py <id>
  python3 tools/blender/colombia/colombia.py    the kits (tools/cartagena_walls.json: the city's walls and the castle's outline, from OSM)
  python3 tools/colombia_scenes.py              these scenes (all, or the ids given)
  python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id> --cellM 300
                                                (letras: --snow 4900,5300 --raise=4.8920,-75.3240,8500,2300)
  python3 tools/build_far_city.py cartagena
  npm run routes:build
Distances (atM) are metres along the built GPX; places read off OSM (17 Dec 2026).
"""
import copy, importlib, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import andes_scenes as A
import italy_scenes as I
import newzealand_scenes as N
import southafrica_scenes as ZA
import spain_scenes as E
from italy_scenes import FINISH_VIEW, kit, put
from france_scenes import pinned
from japan_scenes import line, near

CO, YEL, SAN, QUI, CTG = ['co', '#fcd116', '#003893', '#ce1126'], ['h', '#fcd116'], ['h', '#e6c12e', '#2f6b48', '#e6c12e'], ['h', '#2f7a4a', '#f2cc2e', '#2f6fb0'], ['h', '#ce1126', '#f0c01e', '#2f7a4a']
WORDS = ['¡DALE!', '¡VAMOS!', '¡HÁGALE!', 'ESCARABAJOS', '¡FUERZA!', '¡VAMOS MIJA!', 'SÍ SE PUEDE', '¡DALE PUES!', 'VAMOS JUANCHO', 'FUERZA VALEN', 'DALE MAFE', '¡ÁNIMO!', '¡BERRACA!', 'COLOMBIA ♥', '¡A FONDO!', 'SUBE, SUBE', 'PIERNAS']
CARS = ('co_renault', 'co_renaultb', 'co_camioneta', 'as_auto', 'as_moto')
SP = {'palmacera': 3, 'frailejon': 3, 'cardon': 2, 'trupillo': 2, 'cocotero': 2, 'almendro': 2}
TREES = {**A.AND['suite']['trees'], **{f'{s}{i}': s for s, n in SP.items() for i in range(n)}}
CROWNS = {**A.AND['vegetation']['zones']['crowns'], 'palmacera': [3.6, 30], 'frailejon': [.7, .6], 'cardon': [1.2, .6], 'trupillo': [2.8, 2.6], 'cocotero': [3.4, 7], 'almendro': [3.4, 2.4]}
every, sides = range, ZA.sides


def base(rid, title, region, desc, seed, kits):
    S = A.base(rid, title, region, desc, seed, kits); S['packs'] = ['cordillera', 'andes']; S['suite']['trees'] = TREES; S['trimSheet'] = True; S['placeTrim'] = True
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; S['water'] = {'lakeReachM': 1000}; S['placeLodM'] = [140, 420]
    S['farLand'].update(nearM=8200, holeM=5400, visibilityM=95000); S['groundMesh'].update(fineRoad=True); S['verge']['rails'] = False
    S['vegetation']['zones']['crowns'] = CROWNS; return S


def zones(S, pack, bands, town, woods, conifer, alpine, under, grasses, roles=None, swap=None, **veg):
    V = S['vegetation']; V.update(veg); Z = V['zones']; Z.update(pack=pack, bands=bands, town=town, broadleaf=woods, conifer=conifer, alpine=alpine, under=under, grasses={k: grasses for k in ('east', 'alpine', 'subalpine', 'valley')}); Z['roles'].update(roles or {}); Z['swap'].update(swap or {}); Z['swap'].update(outcrop0=Z['swap']['rock0'], outcrop1=Z['swap']['rock1']); Z.pop('stands', None); Z.update(maxSlope=.95, sinkM=1.2); return V


def suite(S, clouds, note, density, tint, flowers=.04): S['suite'].update(clouds=clouds, treesNote=note, vergeCards={'density': density, 'outM': 10, 'tint': list(tint), 'flowers': flowers})
def race(finish, end, crowds, words, seed, flags, **o):
    R = A.race(finish, end, crowds, words, seed, flags, **o); R['paintWords'] = WORDS + list(words); R['fanShirts'] = ['#f6c800', '#ffd21a', '#1d3f9a', '#ce1126', '#f4f2ec']; return R
town, info, col, bend = A.town, A.info, A.col, A.bend
def parked(R, spots, lat=5.9, kinds=CARS): return E.parked(R, kinds, spots, lat)
def things(name, spots, clear=5, **o): return [put(name, m, sd, l, clearM=clear, unlessBuilt=min(clear, 4), **o) for m, sd, l in spots]
def lamps(a, b, step=42, lat=5.8, name='as_torre'): return [put(name, m, ('left', 'right')[k % 2], lat, unlessBuilt=.5) for k, m in enumerate(every(a, b, step))]
def mojones(a, b): return [put('co_mojon', m + 30, 'right', 4.9, unlessBuilt=.5) for m in every(a, b, 1000)]
def run(asset, spans, R, step, lat, gap=.06, rot=90, **o): return [put(asset, round(m, 1), sd, round(lat + R.uniform(0, .3), 2), facing='along', rot=rot, lean=True, unlessBuilt=3, **o) for a, b, sd in spans for m in [a + step * k for k in range(int((b - a) / step))] if R.random() > gap]


def rows(rid, spans, kinds, width, depth, R, lat=5.2, gap=.35, **o):
    """Houses shoulder to shoulder along a street, fronts to the road: [(from, to, side)]; none where a house would reach another stretch of the route."""
    L = line(rid); k = 111320 * math.cos(math.radians(L[0][0])); xy = [(p[1] * k, p[0] * 110950) for p in L]; out = []; last = None
    for a, b, sd in spans:
        m = a
        while m < b:
            pick = [q for q in kinds if q != last]; q = R.choice(pick); w = width[q]; c = m + w
            if c + w > b: break
            i = int(c / 10); (x0, y0), (x1, y1) = xy[max(0, i - 1)], xy[min(len(xy) - 1, i + 2)]; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n; s = 1 if sd == 'right' else -1; nx, ny = dy * s, -dx * s; t = c / 10 - i; j = min(len(xy) - 1, i + 1); px, py = xy[i][0] + (xy[j][0] - xy[i][0]) * t, xy[i][1] + (xy[j][1] - xy[i][1]) * t
            ok = True
            for u in (-w, 0, w):
                for v in (lat + .4, lat + depth * .5, lat + depth):
                    X, Y = px + dx * u + nx * v, py + dy * u + ny * v
                    if min(math.hypot(X - e, Y - f) for e, f in xy) < (4.6 if v < lat + 1 else 6.5): ok = False
            # (a bend: the front would cut the road)
            if ok: out.append(put(q, round(c, 1), sd, lat, unlessBuilt=0, clearM=0, street=True, **o)); last = q; m = c + w + R.uniform(0, gap)
            else: m += 3
    return out


def keep_clear(rid, spans, r, step=9):
    """places.none circles along a stretch of the road: the mapped houses there give way to the kit's."""
    L = line(rid); return [[round(L[min(len(L) - 1, m // 10)][0], 6), round(L[min(len(L) - 1, m // 10)][1], 6), r] for a, b in spans for m in every(a, b, step)]


CALLE_W = {'co_calle0': 5.0, 'co_calle1': 4.6, 'co_calle2': 6.0, 'co_calle3': 5.4, 'co_calle4': 4.4, 'co_calle5': 6.2}
PADUA = {k: v for k, v in CALLE_W.items() if k != 'co_calle4'}
SOLAR_W = {'co_solar0': 5.4, 'co_solar1': 5.0, 'co_solar2': 4.6, 'co_solar3': 6.2, 'co_solar4': 5.8}


def crossing(rid, half=5.8):
    from citylib import sources; return sources.crossing(rid, half, lambda: _crossing(rid, half))   # (kept in tools/sources: the scene can be rebuilt without the map extracts)


def _crossing(rid, half):
    """places.none circles on the centres of mapped buildings whose outline reaches into the ridden road (the map's blocks are drawn whole: a passage, a corner)."""
    L = line(rid); k = 111320 * math.cos(math.radians(L[0][0])); P = [(p[1] * k, p[0] * 110950) for p in L]; G = {}; out = []
    for i, (x, y) in enumerate(P): G.setdefault((int(x // 60), int(y // 60)), []).append(i)
    ms = os.path.join(I.ROOT, 'tools', '.cache', f'open-{rid}', 'ms-footprints.json'); ms = json.load(open(ms)) if os.path.exists(ms) else []
    for b in json.load(open(os.path.join(I.ROOT, 'tools', '.cache', f'osm-{rid}', 'features.json')))['buildings'] + (ms if isinstance(ms, list) else ms.get('buildings') or ms.get('footprints') or []):
        r = [(q[1] * k, q[0] * 110950) for q in b['ring']]; hit = False
        for (a, c), (d, e) in zip(r, r[1:]):
            n = max(1, int(math.hypot(d - a, e - c) / 2))
            for t in range(n + 1):
                x, y = a + (d - a) * t / n, c + (e - c) * t / n
                for gx in (-1, 0, 1):
                    for gy in (-1, 0, 1):
                        for i in G.get((int(x // 60) + gx, int(y // 60) + gy), ()):
                            j = min(len(P) - 1, i + 1); vx, vy = P[j][0] - P[i][0], P[j][1] - P[i][1]; l = vx * vx + vy * vy or 1; q = max(0, min(1, ((x - P[i][0]) * vx + (y - P[i][1]) * vy) / l))
                            if math.hypot(x - P[i][0] - vx * q, y - P[i][1] - vy * q) < half: hit = True; break
                        if hit: break
                    if hit: break
                if hit: break
            if hit: break
        if hit: m = b['ring'][:-1]; out.append([round(sum(q[0] for q in m) / len(m), 6), round(sum(q[1] for q in m) / len(m), 6), 4])
    return out


# ====================================================================================== Chicamocha
def chicamocha():
    END = (len(line('chicamocha')) - 1) * 10; FIN = END - 60; R = random.Random(171); PES, PAN, MIR, PIC, POR, TER, ARA = 650, 13240, 15410, 17340, 19850, 23340, 25880
    S = base('chicamocha', 'Chicamocha', 'Aratoca, Santander, Colombia',
             'Out of the canyon. From the bridge at Pescadero, where the heat sits on the river, the road climbs the bare red wall of the Chicamocha in long loops: candelabra cactus, goats, a fruit stall at a bend, the cable car’s cabins crossing the gulf. At the rim the canyon lies open two kilometres deep behind you and the condors are level with the road. Then the plateau, rolling, to the stone church of Aratoca as the sun goes down.', 17010, ['models/colombia/chicamocha.json', 'models/ascenso/kit.json'])
    S['biome'] = 'desert'; S['treelineM'] = 4000; S['osm'].update(corridorM=1500); S['places'].update(buildingsM=420, liftsM=3500, trimM=5.4, none=crossing('chicamocha', 7.2) + [[6.69422, -73.01848, 28]] + keep_clear('chicamocha', ((ARA + 60, FIN - 150),), 17) + keep_clear('chicamocha', ((560, 880),), 15)); S['terrainBuild'].update(padM=9000, lakes=False, osmWater=True)
    S['cables'] = {'lifts': True, 'power': True, 'reachM': 9000, 'move': True}
    S['sound'] = {'note': 'cicadas and hot wind, goat bells, a lorry’s engine brake round the bend; swifts at the rim, the crowd and a band in Aratoca', 'base': {'woods': .2, 'open': .42}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 23, 'az': 252}, 'windowM': 6000, 'tune': {'exposure': 1.13, 'top': '#3a78c0', 'horizon': '#f0d9b8', 'sun': '#ffd8a4', 'hemiSky': '#e8e4de', 'hemiGround': '#b88a68', 'hemiI': 1.3, 'sunI': 1.5}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .1, 'warm': .1, 'lift': .015, 'sun': 1.14, 'sky': 1.03}}
    S['palette'].update(grass='#b8986a', meadow='#bea072', rock='#a8765a', cliff='#a06c50', cutRock='#b07c5a', scree='#a88468', sand='#c09a74', water='#8a7a58', shallowWater='#a89470', forest='#968a56', canopy='#7a7f46', shrub='#a08c5c', hay='#bca268', farmland='#b0985c', village='#b8946c', villageAmount=.6, farTint='#a88f9c', farTintAmount=.34, alpineScree=.35, turfNeutral=.95)
    V = zones(S, 'cordillera', [{'maxM': 1050, 'mix': {'trupillo': .5, 'cardon': .42, 'guayabo': .08}, 'wet': {'trupillo': .6, 'guamo': .4}, 'sunny': {'cardon': .6, 'trupillo': .4}}, {'maxM': 1480, 'mix': {'trupillo': .55, 'cardon': .2, 'guayabo': .25}, 'wet': {'guamo': .6, 'trupillo': .4}}, {'mix': {'guayabo': .36, 'guamo': .24, 'trupillo': .2, 'eucalipto': .14, 'encenillo': .06}, 'wet': {'guamo': .7, 'eucalipto': .3}}],
              {'guayabo': .2, 'mango': .25, 'guamo': .2, 'guayacan': .2, 'trupillo': .15}, {'guamo': .5, 'guayabo': .5}, {'eucalipto': 1}, {'trupillo': 1}, ['secano', 'zarza', 'palito', 'secano'], [['secano', .75], ['palito', .9], ['paja', 1]],
              roles={'snag': ['trupillo1', 'trupillo0'], 'regrowth': ['trupillo1', 'guayabo0'], 'openPlant': ['tuna0', 'zarza'], 'talus': ['arenisca0', 'arenisca1'], 'stone': 'arenisca0', 'moistShrub': ['zarza', 'chite'], 'dryShrub': 'palito', 'dryPlant': 'melon', 'krummholz': ['zarza', 'palito'], 'chute': ['zarza', 'tuna1'], 'creekShrub': 'chite', 'fireweed': 'botonoro', 'log': ['arenisca0', 'arenisca0'], 'stump': 'arenisca0', 'moss': 'secano', 'branch': 'palito', 'giants': 'eucalipto|guamo', 'broadCrowns': 'trupillo|guamo'},
              swap={'shrub0': 'zarza', 'shrub1': 'tuna0', 'rock0': 'arenisca0', 'rock1': 'arenisca1', 'grass': 'secano', 'fern': 'palito', 'huckleberry': 'zarza', 'sage': 'palito', 'beargrass': 'secano', 'alpineflowers': 'botonoro', 'paintbrush': 'botonoro'},
              canopyM=6, edge={'mownM': 5, 'shrubM': 8}, cover=['secano', 'palito', 'secano', 'zarza', 'tuna0', 'secano', 'melon', 'secano', 'chite'], coverScale=[.55, 1.1], coverBoost=1.5, vergeDensity=.65, forestDensity=.42, bareAboveM=9000, rockTint=False)
    V['zones']['flowers'] = {k: ['botonoro', 'secano', 'botonoro', 'tuna0'] for k in ('east', 'alpine', 'subalpine', 'valley', 'creek')}; V['zones']['dryBelowM'] = 1500; V['windows'].update(everyM=560, lengthM=260, reachM=380, at=[1900, 3590, 5180, 6880, 8450, 10150, 11740, PAN - 300, MIR, PIC, 18600, 21190, 25280]); S['viewLanes'] = [{'fromM': 1500, 'toM': 20400, 'widthM': 26}]
    suite(S, .25, 'acacia and candelabra cactus on the canyon wall, fruit trees and eucalyptus on the plateau', .16, ['#b8a060', '#a89456', '#c4ac6c', '#98904e'], .03)
    S['vista'] = {'rock': {'ribs': 1.2, 'ledges': 1.2, 'scree': .6, 'cuts': .8}, 'meadow': {'mottle': 1.3}, 'forest': {'crowns': .3, 'boost': 1.0}, 'haze': {'strength': .2, 'rangeM': 22000, 'falloffM': 1300, 'blue': .22}, 'ridgeInk': {'strength': .3, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 12, 'minM': 7000, 'maxM': 18000, 'spanM': 1100}}
    S['atmosphere'] = {'fogNearM': 6000, 'fogFarM': 80000, 'airDensity': .00005, 'airFalloff': .0011, 'haze': .24}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late afternoon, long shadows', 'clouds': 'Cloud over the canyon', 'rain': 'A storm off the plateau'}}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .4, 'pavedM': 7.0, 'centre': 1, 'edges': False, **o}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [w(0, 1000, patches=.3, tone=1.2, edges=True), w(1000, 1200, patches=.3, tone=1.2), w(1200, PAN - 400, patches=.15), w(PAN - 400, PAN + 500, surface='fresh', tone=1.1, edges=True), w(PAN + 500, ARA, patches=.25), w(ARA, END, edges=True, patches=.35, tone=1.24, warm=.45, pavedM=6.4)], 'coPassing': [[18110, 19500], [21690, 23090]]}
    S['groundMesh'].update(easeM=[6, 15]); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .45, 'color': '#a88060', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Subida del Chicamocha', 'fromM': 1500, 'toM': PAN}]; S['verge']['debris'] = [{'fromM': 1500, 'toM': PAN - 400, 'density': .4}, {'fromM': PAN + 500, 'toM': 19900, 'density': .2}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 1400, 'toM': 21390, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#b08a6c', '#a47e60', '#bc9878']}], culverts={'fromM': 1500, 'toM': FIN - 400, 'minDepthM': 2.5, 'maxCount': 18}, chevrons={'fromM': 1300, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 48, 'lateralM': 7.2}; S['bridges'] = []
    S['buildingKit'] = kit([{'preset': 'santander'}], reachM=4500, detailReachM=420)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.8, 'frontM': 24, 'reachM': 700, 'streetsM': 34, 'maxGrade': .3, 'zones': [[520, 900], [ARA, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 540, 'toM': 860, 'reachM': 12, 'color': '#b09880', 'pattern': 'plain'}, {'fromM': PAN - 130, 'toM': PAN + 130, 'reachM': 9, 'color': '#c0a07c', 'pattern': 'plain'}, {'fromM': FIN - 260, 'toM': END, 'reachM': 15, 'color': '#b89c7a', 'pattern': 'slab'}]
    S['treeRows'] = [N.row(FIN - 300, END, 10, 'both', ('guayacan0', 'mango0'), 12, scale=.8)] + [{**N.row(a, b, 8.5, 'both', ('cardon0', 'cardon1', 'cardon0', 'trupillo0'), e), 'latToM': t} for a, b, e, t in ((900, 8950, 13, 60), (8950, 12940, 18, 60), (13930, 19400, 26, 55))]
    S['raceDay'] = race(FIN, END, [(0, 120, .5, 2, .8, 'Salida'), (PES - 60, PES + 160, .5, 2, .85, 'Pescadero'), (PAN - 70, PAN + 90, .7, 2, .9, 'El mirador'), (ARA + 60, ARA + 220, .5, 2, .85, 'Aratoca'), (FIN - 440, FIN - 120, .9, 2, .94, 'Aratoca'), (FIN - 120, END, 1.4, 3, .98, 'La meta')], ['CHICAMOCHA!', 'SANTANDER ♥', 'CABROS ARRIBA', 'ARATOCA'], 171, [CO, CO, SAN, YEL, CO], kom=[(PAN - 20, 'Alto del Chicamocha')])
    S['boards'] = [info(60, 'Clásica del Cañón', 'Aratoca', f'{END / 1000:.1f} km'), town(480, 'Pescadero', '560 m.s.n.m.'), info(1500, 'Cañón del Chicamocha', 'Mirador 12 km'), info(8160, 'Mirador', '5 km'), info(PAN - 420, 'Parque del Cañón', 'Teleférico', '400 m'), col(PAN - 30, 'Alto del Chicamocha', 1345), info(MIR - 60, 'Mirador', 'Panorámica'), info(PIC - 80, 'Mirador', 'Cañón'), town(POR - 160, 'El Pórtico'), info(TER - 500, 'Aratoca', '4 km'), town(ARA - 60, 'Aratoca', '1 795 m.s.n.m.'), info(FIN - 420, 'Parque principal', '400 m')]
    S['boards'] += [bend(m, k) for m, k in ((2350, 'curveL'), (5080, 'curveR'), (8850, 'curveL'), (11440, 'curveR'))]
    P = S['place']; up, dn = sides('chicamocha')
    # ([route QC, 20 Dec 2026] both moved 30 to 65 m onto level ground and turned 30°: on the cut cliff edge they stood 11–12 m into the hill)
    P += [pinned('co_mirador', 6.792188, -73.004837, 335, clearM=15), pinned('co_estacion', 6.789661, -73.004253, 330, clearM=13), pinned('co_iglesiapiedra', 6.69422, -73.01848, 20, clearM=24)]
    P += [pinned('co_condor', la, lo, b, y=y, scale=2.2, clearM=0) for la, lo, b, y in ((6.7945, -73.0085, 40, 60), (6.7715, -73.0065, 200, 70), (6.8055, -73.0080, 120, 130), (6.7625, -73.0075, 300, 55))]
    P += [put('co_pena', m, sd, l, rot=R.randrange(360), clearM=9, scale=round(R.uniform(.6, 1.15), 2), unlessBuilt=8) for m, sd, l in ((2100, up(2100), 26), (3340, up(3340), 24), (4690, dn(4690), 34), (6230, up(6230), 24), (7670, dn(7670), 30), (9250, dn(9250), 36), (10800, up(10800), 24), (12240, up(12240), 26), (14530, up(14530), 24), (16420, dn(16420), 34), (18210, up(18210), 26))]
    P += [put('co_tapia', m, sd, l, rot=R.randrange(-10, 11), clearM=9, unlessBuilt=7) for m, sd, l in ((1250, up(1250), 20), (4040, up(4040), 22), (7020, up(7020), 20), (14180, up(14180), 22), (18560, up(18560), 24), (20350, 'right', 22), (21390, 'left', 26), (22590, 'right', 24), (24190, 'left', 24), (25280, 'right', 22))]
    P += [put('co_tapiab', m, sd, l, rot=R.randrange(-10, 11), clearM=8, unlessBuilt=6) for m, sd, l in ((980, 'right', 18), (5830, up(5830), 20), (11090, up(11090), 20), (16810, up(16810), 20), (19500, 'left', 22), (21940, 'left', 24), (24790, 'right', 22))] + [put('co_tapiac', m, sd, l, rot=R.randrange(-8, 9), clearM=13, unlessBuilt=9) for m, sd, l in ((20790, 'left', 34), (22940, 'left', 36), (24940, 'left', 34))]
    P += [put('co_tejar', m, sd, l, rot=R.randrange(-20, 21), clearM=9, unlessBuilt=7) for m, sd, l in ((20500, 'left', 40), (22240, 'right', 38), (24440, 'right', 40))]
    P += [put('co_parador', MIR, up(MIR), 15, clearM=11, unlessBuilt=6), put('co_fonda', POR - 40, 'left', 15, clearM=10, unlessBuilt=6), put('co_parador', 9700, up(9700), 15, clearM=11, unlessBuilt=6), put('co_fonda', TER + 260, 'right', 15, clearM=10, unlessBuilt=6), put('as_bomba', TER + 60, 'right', 20, clearM=14, unlessBuilt=8)]
    P += things('co_fruta', ((760, 'left', 10), (3000, up(3000), 8.5), (6580, up(6580), 8.5), (PAN - 60, 'left', 10.5), (PAN + 60, 'right', 10.5), (MIR + 40, up(MIR), 9), (19880, 'right', 9.5), (FIN - 90, 'left', 10.5)), 4) + things('co_obleas', ((840, 'right', 10), (PAN - 40, 'right', 10.5), (PAN + 45, 'left', 10.5), (PIC + 20, up(PIC), 8.5), (FIN - 60, 'right', 10.5), (FIN - 20, 'right', 10.5)), 4) + things('co_toro', ((8110, up(8110), 8.5), (MIR - 40, up(MIR), 9), (21140, 'right', 9.5), (FIN - 130, 'right', 10.5)), 4)
    G = random.Random(1710); P += [put('co_cabra', m + G.uniform(-14, 14), sd, round(G.uniform(7.4, l + 7), 1), rot=G.randrange(360), scale=round(G.uniform(.85, 1.15), 2), clearM=0, unlessBuilt=3) for m, sd, l in ((1750, up(1750), 14), (2800, dn(2800), 14), (4340, up(4340), 14), (5480, up(5480), 15), (7370, dn(7370), 15), (8600, up(8600), 14), (10400, up(10400), 14), (11940, dn(11940), 15), (14830, up(14830), 15), (17710, up(17710), 16), (19200, up(19200), 18), (22390, 'left', 20)) for _ in range(6)] + things('co_vacas', ((20150, 'right', 34), (23790, 'left', 36), (25580, 'right', 34)), 8)
    P += run('co_muropiedra', [(19100, 20200, 'left'), (20500, 21490, 'right'), (21790, 22790, 'left'), (23890, 25090, 'right'), (25190, 25780, 'left')], R, 6, 8.2) + run('co_cercaviva', [(20400, 21590, 'left'), (21690, 22890, 'right'), (23790, 24990, 'left')], R, 6, 10)
    P += [put('co_chiva', PAN + 24, 'left', 9.4, facing='along', clearM=5, unlessBuilt=2), put('co_chiva', 700, 'right', 9, facing='along', clearM=5, unlessBuilt=2), put('co_chiva', FIN - 180, 'left', 9.4, facing='along', clearM=5, unlessBuilt=2), put('as_gruta', 5000, up(5000), 7.4, clearM=2), put('as_gruta', 15970, up(15970), 7.4, clearM=2)]
    towns('chicamocha', P, R, ((570, 745, ('left',)), (690, 860, ('right',)), (ARA + 70, FIN - 200, ('left', 'right'))), list(SOLAR_W), SOLAR_W, 9, 6.1)
    P += [put('co_bandera', m, sd, 7.8, unlessBuilt=2) for m, sd in ((26, 'right'), (PES, 'left'), (PAN - 90, 'right'), (PAN + 100, 'left'), (FIN - 26, 'right'), (FIN - 26, 'left'))] + mojones(2000, 24890)
    P += [put('as_mesas', m, sd, 11, clearM=3, unlessBuilt=2) for m, sd in ((820, 'left'), (PAN + 80, 'left'), (FIN - 110, 'left'))] + [put('as_torre', m, sd, 6.2, unlessBuilt=.5) for m, sd in ()]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (580, 730, 790, 910, 4060, 9680, 9710, PAN - 110, PAN - 100, PAN - 88, PAN + 110, PAN + 122, PAN + 134, MIR - 20, MIR + 22, PIC, PIC + 8, POR - 60, POR - 20, TER + 90, TER + 240, 24730, ARA + 40, ARA + 120, ARA + 260, ARA + 420, ARA + 600, FIN - 320, FIN - 300)])
    S['life'].update(name='Cañón del Chicamocha', birds={'low': 'gallinazo', 'high': 'condor'}, ravens=5, eagles=3)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 22, 'bearingDeg': 250, 'side': 'right', 'pushM': 8, 'liftM': 16, 'pitchDeg': -3, 'arcM': 8, 'arcUpM': 5}
    # [colombia finish] Pescadero and Aratoca, the white and green towns of Santander, over stone
    I.old_town(S, [(540, 860), (25890, 26940)], seed=12, sun=(20, 250), baked='golden', region='santander', colours={'top': '#3a72b4', 'horizon': '#d9cdb8', 'sun': '#ffcf94', 'hemiSky': '#ebe2d4', 'hemiGround': '#a88464'}, hemiI=1.6, sunI=3.2, exposure=1.1, saturation=.94, air=.5,
               lines=True, busy=[(580, 820), (25900, 26070), (26600, 26940)], grade={'saturation': .98, 'contrast': .09, 'warm': .08, 'lift': .015, 'sun': 1.14, 'sky': 1.02})
    # [chicamocha treatment, 24 Dec 2026] each part of the ride has a file of its own (tools/chicamocha/<part>.py: apply(S, api)); the canyon's ground: tools/chicamocha/ground.py
    api = dict(END=END, FIN=FIN, put=put, pinned=pinned, row=N.row, up=up, dn=dn, rows=rows, R=random.Random(1724), PES=PES, PAN=PAN, MIR=MIR, PIC=PIC, POR=POR, TER=TER, ARA=ARA)
    for part in ('canyon', 'climb', 'towns'): importlib.import_module(f'chicamocha.{part}').apply(S, api)
    S['preview'] = {'positionM': 11940, 'camera': 'chase'}; return S


# ====================================================================================== Alto de Letras
def letras():
    END = (len(line('letras')) - 1) * 10; FIN = END - 60; R = random.Random(172); MES, OAS, REM, DEL, ALB, LIB, BRA, VIR = 10640, 14440, 15910, 19180, 20090, 25600, 30580, 30450
    S = base('letras', 'Alto de Letras', 'Herveo, Tolima, Colombia',
             'The big one. The upper half of the longest climb in the country, from the coffee town of Padua to 3,660 metres. White farmhouses with red balconies and drying lofts, then cattle and mist on the pastures of Delgaditas; the cloud closes in, the trees grow beards of moss, and the road tips up and stays up. Near the top you come out of it into a hard, cold light: silver frailejones, tussock grass, and the snow of the Nevado del Ruiz standing over the last bends.', 17202, ['models/colombia/letras.json', 'models/ascenso/kit.json'])
    S['osm'].update(corridorM=1200); S['places'].update(buildingsM=420, trimM=5.4, none=crossing('letras', 7.2) + [[5.13244, -75.14396, 24]] + keep_clear('letras', ((0, 470), (DEL - 190, DEL + 170)), 15) + keep_clear('letras', ((39000, END),), 13)); S['terrainBuild'].update(padM=9000, lakes=False, osmWater=False); S['treelineM'] = 3420; S['snowLineM'] = 4800
    S['sound'] = {'note': 'a rooster, the milk lorry changing down, water in the ditch; then the cloud: dripping moss and your own breath; wind and a crowd on the pass', 'base': {'woods': .4, 'open': .34}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 38, 'az': 118}, 'windowM': 6000, 'tune': {'exposure': 1.12, 'top': '#2a6cc0', 'horizon': '#d6e4ec', 'sun': '#fff0d6', 'hemiSky': '#e6ecf0', 'hemiGround': '#8f9470', 'hemiI': 1.35, 'sunI': 1.4}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .08, 'warm': .12, 'lift': .012, 'sun': 1.1, 'sky': 1.0}}
    S['palette'].update(grass='#6f8a44', meadow='#7f9650', rock='#77726a', cliff='#6a6a56', cutRock='#86705a', scree='#8f8272', sand='#a89272', water='#5a7a78', shallowWater='#8aa094', forest='#2f5434', canopy='#284a2e', shrub='#4a6a3a', hay='#a8a264', farmland='#7f9a4a', village='#a0917c', villageAmount=.6, farTint='#8ea2b4', farTintAmount=.2, snow='#f5f7f9', alpineScree=.25, turfNeutral=.7)
    V = zones(S, 'andes', [{'maxM': 2350, 'mix': {'guamo': .24, 'guadua': .14, 'yarumo': .16, 'platano': .14, 'eucalipto': .16, 'encenillo': .16}, 'wet': {'guadua': .5, 'yarumo': .3, 'sarro': .2}, 'sunny': {'guamo': .5, 'eucalipto': .5}}, {'maxM': 2900, 'mix': {'encenillo': .32, 'roble': .24, 'eucalipto': .16, 'yarumo': .12, 'sarro': .16}, 'wet': {'sarro': .5, 'yarumo': .2, 'encenillo': .3}}, {'maxM': 3320, 'mix': {'encenillo': .62, 'sarro': .16, 'roble': .22}, 'wet': {'sarro': .5, 'encenillo': .5}}, {'mix': {'frailejon': .92, 'encenillo': .08}}],
              {'guayacan': .2, 'guamo': .25, 'eucalipto': .2, 'platano': .2, 'gualanday': .15}, {'encenillo': .6, 'roble': .4}, {'eucalipto': 1}, {'frailejon': 1}, ['cespedon', 'helecho', 'mortino', 'pajonal'], [['cespedon', .55], ['pastocorto', .8], ['paja', 1]],
              roles={'openPlant': ['mortino', 'chite'], 'krummholz': ['mortino', 'frailejon1'], 'chute': ['mortino', 'chite'], 'talus': ['lava0', 'lava1'], 'stone': 'lava0', 'moistShrub': ['hortensia', 'helecho'], 'dryShrub': 'chite', 'dryPlant': 'cojin', 'creekShrub': 'hortensia', 'fireweed': 'lupino'},
              swap={'shrub0': 'mortino', 'shrub1': 'hortensia', 'rock0': 'lava0', 'rock1': 'lava1', 'grass': 'cespedon', 'beargrass': 'pajonal', 'alpineflowers': 'lupino', 'huckleberry': 'mortino', 'sage': 'cojin'},
              canopyM=18, edge={'mownM': 4.6, 'shrubM': 7.2}, cover=['cespedon', 'pastocorto', 'helecho', 'cespedon', 'lirio', 'hortensia', 'cespedon', 'mortino'], coverScale=[.6, 1.1], coverBoost=1.7, vergeDensity=.9, forestDensity=.72)
    V['zones']['high'] = {'aboveM': 3330, 'overM': 130, 'ground': '#b4984e', 'cards': '#c4aa66', 'cover': ['pajonal', 'pajonal', 'paja', 'pajonal', 'cojin', 'pajonal', 'lupino', 'pajonal', 'chite', 'lava0']}
    S['treeRows'] = [{**N.row(a, b, 8, 'both', ('frailejon0', 'frailejon1', 'frailejon2'), e), 'latToM': t} for a, b, e, t in ((31800, 33600, 14, 60), (33600, 36000, 4.5, 80), (36000, END, 3, 95))]
    V['zones']['grasses']['alpine'] = [['pajonal', .85], ['paja', 1]]; V['zones']['grasses']['subalpine'] = [['cespedon', .4], ['pajonal', 1]]; V['zones']['dryBelowM'] = 0
    V['windows'].update(everyM=560, lengthM=240, reachM=360, at=[1800, 4600, 7600, MES + 300, 12900, OAS, 17200, DEL + 400, 21600, 23900, 26800, 29200, 31500, 33600, 35200, 37000, 38600]); S['viewLanes'] = [{'fromM': 32500, 'toM': END, 'widthM': 40}]
    suite(S, .45, 'guadua, plantain and shade trees in the coffee; bearded oaks and tree ferns in the cloud; frailejones on the páramo', .5, ['#7a9c4a', '#88a654', '#6a8c40', '#98a65c'], .06)
    S['vista'] = {'rock': {'ribs': .7, 'ledges': .4, 'scree': .4, 'cuts': .5}, 'snow': {'gullies': .9, 'ledges': .5, 'blanket': .9}, 'meadow': {'mottle': 1.1}, 'forest': {'crowns': .9, 'boost': 1.5}, 'haze': {'strength': .34, 'rangeM': 17000, 'falloffM': 1500, 'blue': .42}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 450}, 'clouds': {'count': 30, 'minM': 4500, 'maxM': 16000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 3500, 'fogFarM': 60000, 'airDensity': .00012, 'airFalloff': .001, 'haze': .28}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Through the clouds', 'clouds': 'Grey all the way', 'rain': 'Cold rain'}, 'mist': {'fromM': 21500, 'rampM': 4200, 'toM': 32800, 'fadeM': 2600, 'amount': .9, 'closeM': 60, 'grey': .9}}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.2, 'warm': .32, 'pavedM': 6.8, 'centre': 1, 'edges': False, **o}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [w(0, 900, edges=True, patches=.4, tone=1.22, warm=.38), w(900, 9000, patches=.25), w(9000, DEL - 300, patches=.4, tone=1.2), w(DEL - 300, DEL + 300, edges=True, patches=.3), w(DEL + 300, DEL + 700, patches=.3), w(DEL + 700, 33000, tone=1.12, warm=.22, patches=.35), w(33000, FIN - 450, tone=1.18, warm=.28, patches=.2), w(FIN - 450, END, edges=True, tone=1.18, warm=.28, patches=.2)], 'coPassing': [[3200, 4400], [16400, 17600], [36200, 37200]]}
    S['groundMesh'].update(easeM=[7, 26]); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .45, 'color': '#8a857a', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Alto de Letras', 'fromM': DEL + 900, 'toM': FIN}]; S['verge']['debris'] = [{'fromM': 20500, 'toM': END - 400, 'density': .3}]
    S['mountainRoad'].update(guardwalls=[{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#8f8a80', '#847f74', '#9a958a']} for a, b in ((900, MES - 60), (MES + 70, DEL - 200), (DEL + 170, FIN - 420))], culverts={'fromM': 800, 'toM': FIN - 300, 'minDepthM': 2.5, 'maxCount': 26}, chevrons={'fromM': 700, 'chevronDeg': 60}, waterfalls=[{'name': 'Cascada', 'veil': True, 'atM': m, 'widthM': 4, 'heightM': h} for m, h in ((22400, 11), (24350, 14), (27050, 16), (28400, 12), (29750, 14))])
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 7}; S['bridges'] = []
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 900, 'preset': 'cafetero', 'shops': .5}, {'fromM': 900, 'preset': 'cafetero'}], reachM=4500, detailReachM=420)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.6, 'frontM': 24, 'reachM': 700, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 420], [DEL - 120, DEL + 140]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 260, 'reachM': 14, 'color': '#a89a88', 'pattern': 'slab'}, {'fromM': DEL - 90, 'toM': DEL + 110, 'reachM': 13, 'color': '#9c9284', 'pattern': 'plain'}, {'fromM': FIN - 130, 'toM': END, 'reachM': 16, 'color': '#94897a', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 220, .8, 2, .88, 'Padua'), (MES - 50, MES + 60, .3, 1, .82, 'Mesones'), (DEL - 120, DEL + 130, .8, 2, .9, 'Delgaditas'), (LIB - 30, LIB + 40, .25, 1, .85, 'La Libia'), (FIN - 420, FIN - 120, .9, 2, .95, 'Letras'), (FIN - 120, END, 1.4, 3, .98, 'La meta')], ['LETRAS!', 'PADUA ♥', 'TOLIMA', 'YA CASI', 'RESPIRA'], 172, [CO, CO, YEL, ['h', '#8f1f2e', '#f2cc2e'], CO], kom=[(FIN - 20, 'Alto de Letras')])
    S['boards'] = [info(60, 'Clásica de las Nubes', 'Alto de Letras', f'{END / 1000:.1f} km'), town(30, 'Padua', '2 070 m.s.n.m.'), info(1000, 'Alto de Letras', '38 km', 'Manizales 69 km'), town(MES - 120, 'Mesones'), info(17400, 'Delgaditas', '2 km'), town(DEL - 140, 'Delgaditas', '2 580 m.s.n.m.'), info(DEL + 800, 'Alto de Letras', '19 km', 'Niebla'), town(LIB - 100, 'Puerto Brasil'), info(BRA - 80, 'Cerro Bravo', 'Volcán'), info(33900, 'Páramo', '3 500 m.s.n.m.'), info(36900, 'Alto de Letras', '2,5 km'), col(FIN - 30, 'Alto de Letras', 3664)]
    S['boards'] += [bend(m, k) for m, k in ((2700, 'curveR'), (7200, 'curveL'), (13100, 'curveR'), (22900, 'curveL'), (28000, 'curveR'), (32600, 'curveL'))]
    P = S['place']; up, dn = sides('letras')
    P += [pinned('co_iglesiapadua', 5.13244, -75.14396, 45, clearM=20), put('co_letrero', FIN + 14, 'left', 11, facing='along', rot=0, clearM=4, unlessBuilt=2), put('co_antenas', FIN - 520, up(FIN - 520), 60, clearM=8), put('co_antenas', 35100, up(35100), 80, clearM=8)]
    P += [put('co_finca', m, sd, l, rot=R.randrange(-12, 13), clearM=11, unlessBuilt=8) for m, sd, l in ((1150, up(1150), 24), (3100, up(3100), 26), (6100, up(6100), 24), (9300, up(9300), 26), (12300, up(12300), 24), (16700, up(16700), 26), (21100, up(21100), 26))] + [put('co_fincab', m, sd, l, rot=R.randrange(-12, 13), clearM=10, unlessBuilt=7) for m, sd, l in ((700, dn(700), 22), (2250, up(2250), 24), (4450, up(4450), 22), (7900, up(7900), 24), (11300, up(11300), 24), (14900, up(14900), 24), (18300, up(18300), 24), (22700, up(22700), 26), (26200, up(26200), 26))] + [put('co_fincac', m, sd, l, rot=R.randrange(-12, 13), clearM=10, unlessBuilt=7) for m, sd, l in ((5200, up(5200), 24), (8650, up(8650), 24), (13550, up(13550), 24), (17500, up(17500), 24), (24300, up(24300), 26), (37450, up(37450), 24))]
    P += [put('co_elda', m, sd, l, rot=R.randrange(-15, 16), clearM=8, unlessBuilt=6) for m, sd, l in ((1180, up(1150), 46), (2290, up(2250), 44), (4490, up(4450), 42), (5240, up(5200), 44), (7940, up(7900), 44))] + [put('co_establo', m, sd, l, rot=R.randrange(-20, 21), clearM=9, unlessBuilt=7) for m, sd, l in ((11900, up(11900), 34), (15500, up(15500), 34), (17900, up(17900), 36), (20500, up(20500), 34), (23500, up(23500), 34), (36450, up(36450), 36), (38250, up(38250), 36))]
    P += [put('co_fonda', MES - 10, 'left', 14.5, clearM=10, unlessBuilt=6), put('co_parador', OAS, 'right', 15, clearM=11, unlessBuilt=6), put('co_fonda', REM, 'right', 14.5, clearM=10, unlessBuilt=6), put('co_paradorb', DEL + 10, 'left', 15.5, clearM=12, unlessBuilt=5), put('co_parador', ALB, 'left', 15, clearM=11, unlessBuilt=6), put('co_fonda', LIB, 'left', 14.5, clearM=10, unlessBuilt=6), put('co_paradorb', FIN - 40, 'right', 18, clearM=12, unlessBuilt=5), put('co_fonda', FIN - 110, 'left', 16, clearM=10, unlessBuilt=5), put('as_bomba', DEL - 50, 'right', 20, clearM=14, unlessBuilt=8), put('as_gruta', VIR, 'right', 8, clearM=2.5)]
    towns('letras', P, R, ((14, 130, ('left', 'right')), (172, 450, ('left', 'right')), (DEL - 180, DEL - 70, ('left', 'right')), (DEL + 62, DEL + 150, ('left', 'right'))), list(PADUA), PADUA, 9, 6.0)
    P += things('co_vacas', [(m, sd, 30) for m, sd in ((3700, dn(3700)), (7000, dn(7000)), (10100, up(10100)), (12900, dn(12900)), (15200, up(15200)), (16100, dn(16100)), (18000, dn(18000)), (20700, dn(20700)), (21900, dn(21900)), (23200, up(23200)), (25100, dn(25100)), (35600, dn(35600)), (36700, up(36700)), (38400, dn(38400)))], 8) + things('co_cantinas', [(m, sd, 7.2) for m, sd in ((10900, up(10900)), (13500, up(13500)), (15520, up(15500)), (17880, up(17900)), (20480, up(20500)), (22680, up(22700)), (24280, up(24300)), (26180, up(26200)), (36430, up(36450)))], 2) + things('co_portadafinca', [(m, sd, 8) for m, sd in ((1120, up(1150)), (3070, up(3100)), (6070, up(6100)), (9270, up(9300)), (12270, up(12300)), (16670, up(16700)), (21070, up(21100)))], 3)
    P += things('co_fruta', ((150, 'right', 10), (MES + 30, 'right', 9), (OAS + 34, 'right', 9), (DEL + 48, 'left', 10)), 4) + things('co_obleas', ((90, 'left', 10), (DEL - 20, 'right', 9.5), (LIB + 30, 'left', 9), (FIN - 70, 'left', 10.5), (FIN - 10, 'right', 10.5)), 4) + things('co_derrumbe', [(m, up(m), 7.6) for m in (21700, 24800, 27400, 28900, 31200, 34800)], 3)
    P += run('co_cercaviva', [(9600, 10400, 'right'), (11500, 13400, dn(12500)), (14600, 15800, dn(15200)), (16200, 18800, dn(17500)), (20200, 22200, dn(21200)), (22900, 24000, dn(23400)), (35300, 36900, dn(36000)), (37500, 38900, dn(38200))], R, 6, 8.4)
    P += [put('co_camion', m, sd, 9, facing='along', clearM=5, unlessBuilt=2) for m, sd in ((DEL + 90, 'right'), (OAS - 30, 'right'), (FIN - 190, 'right'))] + [put('co_chiva', 330, 'right', 8.8, facing='along', clearM=5, unlessBuilt=2), put('co_chiva', DEL - 100, 'left', 8.8, facing='along', clearM=5, unlessBuilt=2), put('co_chiva', FIN - 230, 'left', 9.4, facing='along', clearM=5, unlessBuilt=2)]
    P += [pinned('co_condor', la, lo, b, y=y, scale=2.2, clearM=0) for la, lo, b, y in ((5.0530, -75.3200, 40, 60), (5.0640, -75.2960, 200, 80))] + [put('co_bandera', m, sd, 7.8, unlessBuilt=2) for m, sd in ((26, 'right'), (DEL, 'right'), (FIN - 26, 'right'), (FIN - 26, 'left'))] + mojones(1000, 39000)
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (70, 110, 190, 250, 300, 390, 520, MES - 40, MES + 50, OAS + 14, REM - 20, DEL - 80, DEL - 30, DEL + 70, ALB + 20, LIB - 20, BRA, BRA + 9, FIN - 300, FIN - 288, FIN - 276, FIN - 150)])
    S['life'].update(name='Alto de Letras', birds={'low': 'gallinazo', 'high': 'condor'}, ravens=4, eagles=2, smallBirds={'fromM': 300, 'toM': 24000, 'flocks': 4, 'perFlock': 5, 'hummers': 4, 'scale': 1.7})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'bearingDeg': 178, 'side': 'left', 'pushM': 8, 'liftM': 10, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 4}
    S['qcAccept'] = [{'check': 'mesh-coarse', 'fromM': 31600, 'toM': 31900, 'why': 'a grassed cut bank 6 m from the road, a metre off the drawn ground (looked at)'}]
    # [colombia finish] Padua and Delgaditas, streets of painted doors, in the low light of the start
    I.old_town(S, [(18, 420), (19030, 19262)], seed=8, sun=(21, 112), baked='morning', region='co', colours={'top': '#2f6cb4', 'horizon': '#b9cddb', 'sun': '#ffdcaa', 'hemiSky': '#ebe6da', 'hemiGround': '#8a8a66'}, hemiI=1.75, sunI=3.1, exposure=1.1, saturation=.94, air=.5, lines=True, bounce=.24,
               busy=[(0, 220), (19015, 19265)], grade={'saturation': .98, 'contrast': .08, 'warm': .1, 'lift': .012, 'sun': 1.1, 'sky': 1.0})
    S['preview'] = {'positionM': 36000, 'camera': 'chase'}; return S


# ====================================================================================== Valle de Cocora
def towns(rid, P, R, spans, kinds, width, depth, lat): P += [q for a, b, sds in spans for q in rows(rid, [(a, b, sd) for sd in sds], kinds, width, depth, R, lat=lat)]
def cocora():
    END = (len(line('cocora')) - 1) * 10; FIN = END - 60; R = random.Random(173); PLY, POR, FON, CAS, HEB = 2350, 5590, 6980, 8300, 10850
    S = base('cocora', 'Valle de Cocora', 'Salento, Quindío, Colombia',
             'A short one, and the prettiest. Out of Salento’s square between painted doors and flower boxes, down through the bamboo to the Quindío river, then up a green valley that closes in as it climbs. The mist is lifting. First one palm, then a dozen, then hillsides of them, sixty metres tall and thin as pencil lines, with the jeeps parked underneath to give you the scale.', 17303, ['models/colombia/cocora.json', 'models/ascenso/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 9, 'maxShiftM': 5, 'marginM': 25}}; S['osm'].update(corridorM=1400); S['places'].update(buildingsM=380, trimM=5.0, none=crossing('cocora', 6.8) + [[4.63730, -75.56985, 34], [4.63752, -75.56918, 20]] + keep_clear('cocora', ((0, 610),), 15)); S['terrainBuild'].update(padM=8000, lakes=False, osmWater=False); S['treelineM'] = 3600
    S['sound'] = {'note': 'parrots over the square, a jeep starting; the river, cattle, the palms rattling high up in the wind; a crowd at the hamlet', 'base': {'woods': .38, 'open': .3}}
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 30, 'az': 112}, 'windowM': 6000, 'tune': {'exposure': 1.13, 'top': '#4a86c8', 'horizon': '#e6ece4', 'sun': '#fff0cc', 'hemiSky': '#e8eeec', 'hemiGround': '#94a070', 'hemiI': 1.4, 'sunI': 1.35}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.05, 'contrast': .07, 'warm': .05, 'lift': .016, 'sun': 1.1, 'sky': 1.0}}
    S['palette'].update(grass='#6f9a42', meadow='#7ea64c', rock='#7c7a6c', cliff='#5f7248', cutRock='#8a6a50', scree='#8f8670', sand='#a89674', water='#5f8a84', shallowWater='#92aa98', forest='#2e5a32', canopy='#28502c', shrub='#4a7038', hay='#a4a860', farmland='#86a64e', village='#a89880', villageAmount=.6, farTint='#93aab0', farTintAmount=.36, turfNeutral=.3)
    V = zones(S, 'andes', [{'maxM': 1960, 'mix': {'guadua': .3, 'guamo': .24, 'yarumo': .18, 'platano': .12, 'eucalipto': .08, 'palmacera': .08}, 'wet': {'guadua': .7, 'yarumo': .3}}, {'maxM': 2350, 'mix': {'palmacera': .34, 'guamo': .16, 'yarumo': .16, 'encenillo': .16, 'eucalipto': .1, 'sarro': .08}, 'wet': {'guadua': .3, 'sarro': .35, 'yarumo': .35}, 'sunny': {'palmacera': .7, 'guamo': .3}}, {'mix': {'palmacera': .3, 'encenillo': .3, 'roble': .24, 'sarro': .16}, 'sunny': {'palmacera': .7, 'encenillo': .3}}],
              {'guayacan': .22, 'guamo': .24, 'platano': .2, 'gualanday': .18, 'palma': .16}, {'guamo': .4, 'encenillo': .6}, {'palmacera': 1}, {'palmacera': 1}, ['cespedon', 'helecho', 'pastocorto', 'hortensia'], [['cespedon', .7], ['pastocorto', 1]],
              roles={'openPlant': ['helecho', 'hortensia'], 'moistShrub': ['heliconia', 'hortensia'], 'creekShrub': 'heliconia', 'fireweed': 'lirio', 'giants': 'palmacera|eucalipto|roble'}, swap={'shrub0': 'hortensia', 'shrub1': 'heliconia', 'grass': 'cespedon', 'alpineflowers': 'margarita'},
              canopyM=18, edge={'mownM': 4.6, 'shrubM': 7.5}, cover=['cespedon', 'pastocorto', 'cespedon', 'helecho', 'lirio', 'cespedon', 'margarita', 'besito'], coverScale=[.6, 1.05], coverBoost=1.8, vergeDensity=.95, forestDensity=.6)
    V['zones']['dryBelowM'] = 0; V['windows'].update(everyM=480, lengthM=280, reachM=420, at=[3300, 4300, 5500, 6500, 7500, 8500, 9300, 10100, 10800]); S['viewLanes'] = [{'fromM': 7000, 'toM': END, 'widthM': 24}]
    suite(S, .5, 'guadua by the river, wax palms over the pastures, cloud forest on the ridges', .6, ['#7fa648', '#8db252', '#6f963e', '#9ab45c'], .08)
    S['vista'] = {'rock': {'ribs': .4, 'ledges': .3, 'scree': .1, 'cuts': .4}, 'meadow': {'mottle': .9}, 'forest': {'crowns': 1, 'boost': 1.6}, 'haze': {'strength': .6, 'rangeM': 5200, 'falloffM': 900, 'blue': .26}, 'ridgeInk': {'strength': .26, 'thresh': .22, 'startM': 400}, 'clouds': {'count': 32, 'minM': 2600, 'maxM': 13000, 'spanM': 1500}}
    S['atmosphere'] = {'fogNearM': 1600, 'fogFarM': 26000, 'airDensity': .0003, 'airFalloff': .0012}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Mist lifting', 'clouds': 'Cloud in the palms', 'rain': 'Afternoon rain'}, 'mist': {'fromM': 900, 'rampM': 900, 'toM': 8600, 'fadeM': 7400, 'amount': .8, 'closeM': 620, 'grey': .5}}
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.22, 'warm': .3, 'pavedM': 6.6, 'centre': .8, 'edges': False, **o}
    S['road'] = {'markings': 'co', 'surface': 'worn', 'zones': [w(0, 640, tone=1.3, warm=.35, centre=0, pavedM=6.6), w(640, 2500, patches=.3), w(2500, 8200, patches=.4), w(8200, END, patches=.3, centre=.7)]}
    S['groundMesh'].update(easeM=[6, 24]); S['switchbacks'] = True; S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .4, 'color': '#8a8676', 'courses': True}
    S['verge']['markers']['climbs'] = [{'name': 'Valle de Cocora', 'fromM': PLY + 100, 'toM': FIN}]
    S['mountainRoad'].update(guardwalls=[{'fromM': 800, 'toM': 2300, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12, 'stones': ['#8f8a80', '#847f74']}], culverts={'fromM': 700, 'toM': FIN - 200, 'minDepthM': 2, 'maxCount': 16}, chevrons={'fromM': 700, 'chevronDeg': 60})
    S['poles'] = {'side': 'left', 'spacingM': 42, 'lateralM': 6.4, 'toM': 9000}; S['bridges'] = []
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 1400, 'preset': 'salento'}, {'fromM': 1400, 'preset': 'cafetero'}], reachM=4500, detailReachM=420)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 1.4, 'frontM': 24, 'reachM': 700, 'streetsM': 34, 'maxGrade': .3, 'zones': [[0, 640], [HEB, END]], 'forecourts': []}
    S['paving'] = [{'fromM': 0, 'toM': 60, 'reachM': 52, 'color': '#a89884', 'pattern': 'slab'}, {'fromM': 60, 'toM': 620, 'reachM': 6, 'color': '#a09080', 'pattern': 'slab'}, {'fromM': HEB + 120, 'toM': END, 'reachM': 15, 'color': '#a08a6c', 'pattern': 'plain'}]
    S['raceDay'] = race(FIN, END, [(0, 160, 1.0, 2, .94, 'Salento'), (160, 520, .35, 1, .88, 'Calle Real'), (FIN - 360, FIN - 120, .9, 2, .94, 'Cocora'), (FIN - 120, END, 1.4, 3, .98, 'La meta')], ['COCORA ♥', 'SALENTO', 'PALMAS!', 'QUINDÍO'], 173, [CO, CO, QUI, YEL, CO], kom=[(FIN - 20, 'Valle de Cocora')])
    S['boards'] = [info(660, 'Clásica de las Palmas', 'Valle de Cocora', '10,5 km'), info(2500, 'Río Quindío', '1 890 m.s.n.m.'), info(POR - 120, 'Valle de Cocora', '5,5 km'), info(CAS - 80, 'Cascadas', 'Sendero'), town(HEB, 'Cocora', '2 400 m.s.n.m.'), col(FIN - 30, 'Valle de Cocora', 2410)]
    P = S['place']; up, dn = sides('cocora')
    P += rows('cocora', [(a, b, sd) for a, b in ((36, 600),) for sd in ('left', 'right')], list(CALLE_W), CALLE_W, 9, R, lat=5.35)
    P += [pinned('co_iglesiasalento', 4.63752, -75.56918, 250, clearM=16), pinned('co_plaza', 4.63730, -75.56985, 0, clearM=5)]
    # the palms: the hillsides OSM and the survey don't count, thicker and thicker up the valley (each stands on real ground beside the road)
    PA = ('palmacera0', 'palmacera1', 'palmacera2'); S['treeRows'] = [{**N.row(a, b, 13, 'both', PA, e), 'latToM': t} for a, b, e, t in ((2700, 5400, 34, 170), (5400, 7600, 15, 200), (7600, 9600, 7.5, 240), (9600, END, 4.6, 230))]
    P += [put('co_finca', m, sd, l, rot=R.randrange(-12, 13), clearM=11, unlessBuilt=8) for m, sd, l in ((1650, up(1650), 26), (4100, up(4100), 28), (POR, 'left', 40), (9000, up(9000), 40))] + [put('co_fincab', m, sd, l, rot=R.randrange(-12, 13), clearM=10, unlessBuilt=7) for m, sd, l in ((2700, up(2700), 26), (4900, up(4900), 30), (7500, up(7500), 34))] + [put('co_fincac', m, sd, l, rot=R.randrange(-12, 13), clearM=10, unlessBuilt=7) for m, sd, l in ((3500, up(3500), 28), (6300, up(6300), 32), (9900, up(9900), 40))]
    P += [put('co_fonda', FON, 'left', 15, clearM=10, unlessBuilt=5), put('co_truchera', HEB + 20, 'right', 16, clearM=12, unlessBuilt=4), put('co_truchera', HEB + 130, 'left', 16, clearM=12, unlessBuilt=4), put('co_guadual', FIN - 70, 'right', 15, clearM=7, unlessBuilt=4), put('co_fonda', FIN - 30, 'left', 17, clearM=10, unlessBuilt=4), put('co_guadual', FIN + 20, 'left', 16, clearM=7, unlessBuilt=4)]
    P += [put(n, m, sd, l, facing='along', rot=r, clearM=2, unlessBuilt=1) for n, m, sd, l, r in [(('co_willys', 'co_willysb', 'co_willysc')[k % 3], 8 + 7 * k, 'left' if k < 4 else 'right', 7.6, 0) for k in range(0, 4)] + [(('co_willysb', 'co_willysc', 'co_willys')[k % 3], FIN - 210 + 6.4 * k, 'left', 8.2, 70) for k in range(9)] + [(('co_willysc', 'co_willys', 'co_willysb')[k % 3], FIN - 120 + 6.4 * k, 'right', 8.2, 110) for k in range(4)] + [('co_willys', 4700, up(4700), 7, 0), ('co_willysb', FON + 16, 'left', 7.4, 0), ('co_willysc', 8320, 'left', 7, 0)]]
    P += things('co_caballos', ((HEB + 60, 'left', 12), (HEB + 200, 'right', 12), (FIN + 10, 'right', 13), (6920, 'left', 12)), 5) + things('co_vacas', [(m, sd, l) for m, sd, l in ((3200, dn(3200), 34), (4500, dn(4500), 40), (5300, dn(5300), 36), (6100, dn(6100), 34), (7200, dn(7200), 40), (8000, up(8000), 44), (9500, dn(9500), 36), (10200, up(10200), 44))], 8)
    P += run('co_cercaviva', [(2900, 5200, 'right'), (3100, 5300, 'left'), (5700, 8100, 'right'), (5800, 6800, 'left'), (7100, 8900, 'left'), (8500, 10700, 'right'), (9100, 10700, 'left')], R, 6, 7.4) + things('co_portadafinca', ((POR - 20, 'left', 8), (9000, up(9000), 8), (4080, up(4100), 8), (6280, up(6300), 8)), 3) + things('co_cantinas', ((4930, up(4900), 7), (7530, up(7500), 7), (9930, up(9900), 7)), 2)
    P += things('co_fruta', ((20, 'right', 10), (HEB + 100, 'right', 10), (FIN - 150, 'right', 10.5)), 4) + things('co_obleas', ((44, 'left', 12), (HEB + 170, 'left', 10.5), (FIN - 100, 'left', 10.5)), 4) + [put('co_bandera', m, sd, 7.8, unlessBuilt=1) for m, sd in ((10, 'right'), (FIN - 26, 'right'), (FIN - 26, 'left'))] + mojones(1000, 11000) + [put('as_mesas', m, sd, l, clearM=3, unlessBuilt=2) for m, sd, l in ((HEB + 44, 'right', 11), (FIN - 50, 'left', 12))]
    P += parked(R, [(m, R.choice(('left', 'right'))) for m in (700, 960, 1330, 2380, 4110, 6990, 8290, 8306, HEB - 20, HEB - 8)], 6.4)
    S['life'].update(name='Valle de Cocora', birds={'low': 'gallinazo', 'high': 'gallinazo'}, ravens=3, eagles=1, smallBirds={'fromM': 600, 'toM': 11000, 'flocks': 5, 'perFlock': 6, 'hummers': 5, 'scale': 1.8})
    S['finishView'] = {**FINISH_VIEW, 'coastM': 22, 'bearingDeg': 75, 'side': 'left', 'pushM': 8, 'liftM': 8, 'pitchDeg': 6, 'arcM': 8, 'arcUpM': 4}
    # [colombia finish, 19 Dec 2026] Salento as a closed street of painted houses (the owner's finish); the sun low over the valley's head on the way up
    I.old_town(S, [(40, 606)], seed=5, sun=(17, 106), baked='morning', region='co', colours={'top': '#4a80b8', 'horizon': '#b4c6cc', 'sun': '#ffd9a4', 'hemiSky': '#ece6d8', 'hemiGround': '#8a8a66'}, hemiI=1.75, sunI=3.2, exposure=1.1, saturation=.92, air=.4, lines=True, bounce=.24,
               busy=[(0, 160)], grade={'saturation': .96, 'contrast': .07, 'warm': .1, 'lift': .016, 'sun': 1.12, 'sky': 1.0})
    from cocora import dress      # [cocora treatment, 23 Dec 2026] the valley opened, small scenes by the road: tools/cocora/
    dress(S, dict(L=line('cocora'), put=put, N=N, FIN=FIN, HEB=HEB, FON=FON))
    S['preview'] = {'positionM': 9400, 'camera': 'chase'}; return S


# ====================================================================================== Cartagena
COL_W = {'co_colonial0': 5.2, 'co_colonial1': 4.4, 'co_colonial2': 4.8, 'co_colonial3': 6.2, 'co_colonial4': 5.0, 'co_colonial5': 7.2}
WALLS = json.load(open(os.path.join(I.ROOT, 'tools', 'cartagena_walls.json')))
def walls(P, R):
    """The walls where OSM has them: twelve-metre lengths set end to end, their battered face outward, a sentry box every hundred metres, clear of the ridden road."""
    L = line('cartagena'); k = 111320 * math.cos(math.radians(10.42)); seen = []
    for g in WALLS['walls']:
        acc = 0; cla, clo = (10.4262, -75.5497) if min(q[1] for q in g) < -75.5475 or max(q[0] for q in g) > 10.4255 else (10.4205, -75.5462)
        pts = []; d0 = 0
        for (a, b), (c, d) in zip(g, g[1:]):
            dx, dy = (d - b) * k, (c - a) * 110950; l = math.hypot(dx, dy)
            while d0 < l: q = d0 / l if l else 0; pts.append((a + (c - a) * q, b + (d - b) * q)); d0 += 2
            d0 -= l
        for i in range(3, len(pts) - 3, 6):
            (a, b), (c, d) = pts[i - 3], pts[i + 3]; la, lo = pts[i]; dx, dy = (d - b) * k, (c - a) * 110950; l = math.hypot(dx, dy) or 1; nx, ny = dy / l, -dx / l; out = 1 if (lo - clo) * k * nx + (la - cla) * 110950 * ny > 0 else -1; brg = math.degrees(math.atan2(nx * out, ny * out)); x, y = lo * k, la * 110950; D = min(math.hypot(x - p[1] * k, y - p[0] * 110950) for p in L)
            if D < 9.5 or any(abs(x - u) + abs(y - v) < 8 for u, v in seen): continue
            seen.append((x, y)); P.append(pinned('co_muralla', round(la, 6), round(lo, 6), round(brg, 1), clearM=4)); acc += 1
            if acc % 9 == 4: P.append(pinned('co_garita', round(la + ny * out * 2.6 / 110950, 6), round(lo + nx * out * 2.6 / k, 6), round(brg, 1), y=5.4, clearM=0))
            if acc % 9 == 8: P.append(pinned('co_canon', round(la + ny * out * .2 / 110950, 6), round(lo + nx * out * .2 / k, 6), round(brg, 1), y=5.6, clearM=0))


def cartagena():
    END = (len(line('cartagena')) - 1) * 10; FIN = END - 60; R = random.Random(174); CEN, SFE, MAN, BAY, ROM, TRI, MUE, PAL, BOC, LAG, CHI, MUR, TEN, DIE, BOL = 250, 1070, 2310, 3700, 4990, 5400, 6070, 6700, 7320, 9390, 10810, 12900, 14750, 15380, 16360
    S = base('cartagena', 'Cartagena', 'Cartagena de Indias, Bolívar, Colombia',
             'The last stage, into the sunset. Out from the clock tower through Getsemaní, round the foot of San Felipe, and along the villas and the bay front of Manga; over the Román bridge and through the lanes by Trinidad church; then the long flat blast down the beach at Bocagrande under the towers, round El Laguito, and home with the sea wall on one side and the Caribbean on the other. Through the wall at San Diego, balconies and bougainvillea close enough to touch, past the cathedral, and sprint for the square behind the clock.', 17404, ['models/colombia/cartagena.json', 'models/ascenso/kit.json'])
    S['roadAlign'] = {'turns': {'minRadiusM': 8, 'maxShiftM': 3, 'marginM': 20}}
    S['treelineM'] = 4000; S['sea'] = True; S['oceanSide'] = 'left'; S['biome'] = 'coast'; OLD = ((490, 590), (5070, 5840), (DIE - 60, END)); S['osm'].update(corridorM=560, tileDeg=.006); S['places'].update(buildingsM=260, liftsM=0, powerM=0, trimM=6.4, footprints=['osm'], none=crossing('cartagena') + keep_clear('cartagena', OLD, 16) + [[10.42305, -75.54922, 34], [10.42255, -75.53905, 120], [10.42178, -75.55121, 34], [10.42366, -75.55072, 34], [10.42034, -75.54553, 22]])
    S['terrainBuild'].update(coastline='w', lakes=False, osmWater=True, minLakeHa=2, lagoonsAtSea=True, inland=True, lowLandM=2.4, padM=6000, caps=[{'box': [10.38, -75.60, 10.4335, -75.5315], 'm': 2.6}], spotHeights=N.road_spots('cartagena', ((0, END - 10),), step=30), spotReachM=40, seaSpots=N.road_spots('cartagena', ((0, END - 10),), step=20))
    S['sound'] = {'note': 'the sea on the breakwater, champeta from a doorway, pigeons off the square; the crowd at every gate', 'base': {'woods': .1, 'open': .3}}
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 9, 'az': 258}, 'windowM': 5000, 'tune': {'top': '#4a72b8', 'horizon': '#ffc08c', 'sun': '#ffc890', 'hemiSky': '#e0dce4', 'hemiGround': '#b0907a', 'hemiI': 1.45, 'sunI': 1.4, 'exposure': 1.12}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': .98, 'contrast': .08, 'warm': .02, 'lift': .022, 'sun': 1.12, 'sky': 1.04}}
    S['palette'].update(grass='#7f9a4e', meadow='#8ca056', rock='#b0a080', cliff='#a8987a', cutRock='#b0a080', sand='#d8c090', water='#2f7a8a', shallowWater='#6fb4ac', forest='#4f7a3e', canopy='#466c36', farTint='#b09cae', farTintAmount=.36, village='#b8a084', villageAmount=.9, farmland='#8a9c56', hay='#a8a060', turfNeutral=.4)
    zones(S, 'cordillera', [{'mix': {'cocotero': .4, 'almendro': .36, 'mango': .14, 'palma': .1}}], {'cocotero': .34, 'almendro': .34, 'mango': .16, 'palma': .16}, {'almendro': .6, 'mango': .4}, {'cocotero': 1}, {'cocotero': 1}, ['cespedon', 'geranio', 'cespedon', 'bugambil0'], [['cespedon', .85], ['paja', 1]],
          roles={'openPlant': ['bugambil0', 'bugambil1'], 'moistShrub': ['heliconia', 'bugambil0'], 'creekShrub': 'heliconia', 'talus': ['caliza0', 'caliza0'], 'stone': 'caliza0', 'dryShrub': 'bugambil1', 'fireweed': 'geranio'}, swap={'shrub0': 'bugambil0', 'shrub1': 'bugambil1', 'rock0': 'caliza0', 'rock1': 'caliza0', 'grass': 'cespedon', 'fern': 'cespedon'},
          canopyM=10, edge={'mownM': 5, 'shrubM': 8}, cover=['cespedon', 'geranio', 'cespedon', 'cespedon'], coverScale=[.5, .9], coverBoost=1.0, vergeDensity=.25, forestDensity=.5, offPaving=True)
    S['vegetation']['zones']['flowers'] = {k: ['geranio', 'bugambil0', 'geranio', 'botonoro'] for k in ('east', 'alpine', 'subalpine', 'valley', 'creek')}; S['vegetation']['windows'].pop('at', None); suite(S, .35, 'coconut palms along the front, tropical almonds, mangos and bougainvillea in the squares', .08, ['#8fa454', '#9cae5e', '#7f9648'], .04)
    S['vista'] = {'rock': {'ribs': .2, 'ledges': .4, 'scree': 0, 'cuts': .2}, 'meadow': {'mottle': .5}, 'forest': {'crowns': .6, 'boost': 1.1}, 'haze': {'strength': .5, 'rangeM': 9000, 'falloffM': 500, 'blue': .16}, 'ridgeInk': {'strength': .15, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 18, 'minM': 6000, 'maxM': 17000, 'spanM': 1000}}
    S['atmosphere'] = {'fogNearM': 2600, 'fogFarM': 40000, 'airDensity': .00018, 'airFalloff': .0015}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunset over the sea', 'clouds': 'Trade-wind cloud', 'rain': 'A Caribbean downpour'}}
    S['farLand'].update(visibilityM=60000, holeM=5200); S['water'] = {'lakeReachM': 3000}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.26, 'warm': .35, **o}
    S['road'] = {'markings': 'co', 'surface': 'fresh', 'zones': [z(0, 5070), z(5070, 5840, centre=0, edges=False, tone=1.36, warm=.45), z(5840, MUR), z(MUR, DIE - 60, tone=1.1), z(DIE - 60, END, centre=0, edges=False, tone=1.36, warm=.45)]}
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300, 'rails': False}; S['placeGlow'] = .95; S['bridges'] = []; S['mountainRoad'].update(guardwalls=[], culverts={'fromM': 0, 'toM': 10, 'minDepthM': 9, 'maxCount': 0}); S['mountainRoad'].pop('chevrons', None)
    S['poles'] = {'side': 'left', 'spacingM': 60, 'lateralM': 9, 'toM': 10, 'where': 'all'}; S['coastRocks'] = False
    S['buildingKit'] = kit([{'fromM': 0, 'toM': 900, 'preset': 'heroica'}, {'fromM': 900, 'toM': ROM, 'preset': 'manga'}, {'fromM': ROM, 'toM': MUE + 500, 'preset': 'heroica'}, {'fromM': MUE + 500, 'toM': MUR - 300, 'preset': 'bocagrande'}, {'fromM': MUR - 300, 'preset': 'heroica'}], reachM=2600, detailReachM=320, lowKeepM=130, dusk=.45)
    S['andenes'] = {'fromM': 0, 'toM': END, 'widthM': 2.2, 'frontM': 30, 'reachM': 700, 'streetsM': 40, 'maxGrade': .3, 'zones': [[0, 5070], [5840, MUR], [MUR, DIE - 60]], 'forecourts': []}
    pv = lambda a, b, r, c='#b8a68c', p='slab', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': p, 'cellM': 4, **o}
    S['paving'] = [pv(0, 60, 110), pv(60, 200, 18), pv(200, 830, 10), pv(5070, 5840, 26, '#a89680'), pv(5840, 6030, 14), pv(6030, 6170, 95), pv(6170, MUE + 300, 14), pv(PAL, BOC, 10), pv(BOC, LAG, 12, '#c4b496'), pv(DIE - 60, FIN - 80, 30, '#ac9a82'), pv(FIN - 80, END, 48, '#b4a288')]
    S['treeRows'] = [N.row(CEN - 60, 470, 9, 'left', ('almendro0', 'almendro1'), 9, scale=.8), N.row(560, 830, 10, 'both', ('almendro0', 'cocotero1', 'mango0'), 11), N.row(SFE + 130, 1440, 10, 'both', ('cocotero0', 'almendro1'), 12), N.row(MUR + 200, TEN - 100, 13, 'right', ('cocotero1', 'almendro0'), 16), N.row(1570, MAN, 10, 'both', ('almendro0', 'mango0'), 11, scale=.8), N.row(BAY + 80, 4500, 9, 'left', ('cocotero0', 'cocotero1', 'almendro0'), 10), N.row(BOC - 400, LAG - 60, 8.6, 'right', ('cocotero0', 'cocotero1'), 10), N.row(CHI + 200, 12200, 9, 'right', ('almendro0', 'cocotero1'), 12), N.row(MUR + 200, TEN - 100, 9.5, 'left', ('cocotero0', 'cocotero1'), 22)]
    S['raceDay'] = race(FIN, END, [(0, 200, 1.0, 2, .92, 'La Torre del Reloj'), (300, 550, .5, 1, .88, 'La Media Luna'), (SFE - 90, SFE + 120, .5, 2, .88, 'San Felipe'), (TRI - 110, TRI + 90, .9, 1, .94, 'La Trinidad'), (DIE - 40, DIE + 260, .9, 1, .94, 'San Diego'), (DIE + 260, FIN - 260, .6, 1, .92, 'El Centro'), (FIN - 260, END, 1.5, 2, .98, 'La meta')], ['CARTAGENA ♥', 'LA HEROICA', 'SPRINT!', 'GETSEMANÍ', 'AJÁ, ¡DALE!'], 174, [CO, CO, CTG, YEL, CO], heli=True)
    S['raceDay'].update(kmToGo=[10, 5, 3, 2], barriers=[{'fromM': a, 'toM': b} for a, b in ((0, 220), (SFE - 100, SFE + 130), (FIN - 120, END))]); S['raceDay']['paint'] = [{'fromM': a, 'toM': b, 'perKm': 20, 'words': .85} for a, b in ((40, 530), (SFE - 80, SFE + 120), (TRI - 100, TRI + 80), (MUR + 200, TEN), (DIE, FIN - 30))]
    S['boards'] = [info(70, 'Gran Premio Heroica', 'Plaza de los Coches', f'{END / 1000:.1f} km'), info(SFE - 220, 'Castillo de San Felipe'), info(MAN - 60, 'Manga'), info(ROM + 120, 'Getsemaní'), info(PAL - 60, 'Bocagrande', 'Playas'), info(LAG - 120, 'El Laguito'), info(MUR + 60, 'Centro Histórico', 'Murallas'), info(TEN - 200, 'Las Bóvedas', 'San Diego')]
    P = S['place']; P += [pinned('co_reloj', 10.42304, -75.54922, 126, clearM=0), pinned('co_castillo', 10.42255, -75.53905, 0, clearM=0), pinned('co_claver', 10.42190, -75.55108, 40, clearM=0), pinned('co_catedral', 10.42354, -75.55070, 120, clearM=0), pinned('co_trinidad', 10.420466, -75.545422, 25, clearM=0), pinned('co_bovedas', 10.43012, -75.54628, 225, clearM=14)]; walls(P, R)
    P += rows('cartagena', [(500, 590, sd) for sd in ('left', 'right')] + [(5080, 5830, sd) for sd in ('left', 'right')] + [(DIE - 50, FIN - 40, sd) for sd in ('left', 'right')], list(COL_W), COL_W, 11, R, lat=5.7, gap=.12)
    # Bocagrande: the front's towers stand where the map has one, taller and drawn close to; the villas of Manga on its bay front
    P += [put(f'co_torre{k}', m, sd, l, clearM=17, unlessBuilt=10) for k, m, sd, l in ((0, 7220, 'left', 46), (2, 7480, 'left', 44), (1, 7880, 'left', 44), (3, 8080, 'left', 60), (4, 8420, 'left', 44), (0, 8640, 'left', 50), (2, 8900, 'left', 44), (1, 9140, 'left', 48), (4, 9660, 'right', 44), (3, 9930, 'left', 52), (2, 10310, 'right', 44), (1, 10660, 'left', 46), (0, 11110, 'left', 52), (4, 11500, 'left', 44), (2, 11950, 'left', 44))]
    P += [put(f'co_manga{k % 2}', m, sd, l, clearM=12, unlessBuilt=8) for k, (m, sd, l) in enumerate(((1670, 'right', 22), (1970, 'left', 22), (2240, 'right', 22), (2560, 'left', 22), (3060, 'right', 22), (3460, 'left', 22), (3880, 'right', 20), (3980, 'right', 20), (4200, 'right', 20), (4320, 'right', 20), (4440, 'right', 20)))]
    P += [put('co_farol', m, sd, 5.6, unlessBuilt=.4) for a, b, st in ((20, 450, 30), (830, 1420, 36), (BAY, 4550, 34), (5860, PAL, 34), (BOC - 300, LAG, 40), (MUR, TEN, 44)) for m in every(a, b, st) for sd in ('left', 'right')] + [put('co_farol', m, ('left', 'right')[k % 2], 3.9, unlessBuilt=.2) for a, b in ((5090, 5820), (DIE, FIN - 30)) for k, m in enumerate(every(a, b, 26))]
    P += [put('co_macetas', m, sd, l, facing='along', rot=90, clearM=1.5, unlessBuilt=.8) for m, sd, l in ((60, 'right', 9), (130, 'left', 9), (TRI - 20, 'left', 7), (TRI + 10, 'left', 7), (5990, 'right', 8), (FIN - 20, 'right', 9), (FIN + 10, 'left', 9), (FIN + 40, 'right', 9))] + [put('co_mesas', m, sd, l, facing='along', clearM=3, unlessBuilt=1.5) for m, sd, l in ((150, 'left', 11), (TRI + 4, 'left', 10), (FIN + 26, 'left', 12), (FIN - 4, 'right', 12))]
    P += [put('co_frutera', m, sd, l, clearM=1.5, unlessBuilt=.8) for m, sd, l in ((90, 'left', 7.5), (100, 'right', 7.5), (SFE - 40, 'right', 7.5), (TRI - 6, 'left', 7), (PAL + 30, 'left', 8), (7820, 'right', 8), (MUR + 600, 'right', 8), (TEN - 60, 'right', 8), (FIN - 12, 'left', 7.5), (FIN + 14, 'right', 7.5))] + [put('co_coche', m, 'right', 7.6, facing='along', clearM=2, unlessBuilt=1) for m in (30, 38, 46, 6130, 6140, MUR + 500, TEN - 160, FIN + 30)]
    P += things('co_fruta', ((170, 'right', 11), (SFE + 60, 'left', 11), (4600, 'right', 10), (6820, 'right', 11), (8320, 'right', 12), (13800, 'left', 13)), 4) + [put('co_carpas', m, 'right', l, facing='along', clearM=4, unlessBuilt=3) for m in (7420, 7520, 7640, 7780, 7940, 8080, 8260, 8400, 8560, 8720, 8860, 9000, 9120) for l in (24,)]
    P += [put('co_bandera', m, sd, 7.6, unlessBuilt=1) for m, sd in ((14, 'right'), (200, 'left'), (SFE - 20, 'right'), (ROM, 'right'), (TEN - 20, 'right'), (FIN - 30, 'left'))] + parked(R, [(m, R.choice(('left', 'right'))) for m in (1420, 1450, 1640, 1800, 2100, 2220, 2470, 2670, 2890, 3200, 3380, 3600, 4650, 4750, 7160, 7700, 8200, 8820, 9280, 9710, 10010, 10410, 10750, 11210, 11600, 12100)], 6.4, ('co_taxi', 'co_taxi', 'co_renaultb', 'as_auto', 'as_moto'))
    # the water: launches and yachts off Manga and the Pegasus quay, at the sea's level
    L = line('cartagena'); k_ = 111320 * math.cos(math.radians(10.42)); W = [(10.4118, -75.5418), (10.4126, -75.5426), (10.4112, -75.5432), (10.4134, -75.5436), (10.4105, -75.5422), (10.4142, -75.5452), (10.4128, -75.5450), (10.4206, -75.5489), (10.4199, -75.5499), (10.4191, -75.5494), (10.4182, -75.5490), (10.4086, -75.5460), (10.4062, -75.5446), (10.4040, -75.5466), (10.4012, -75.5484), (10.3990, -75.5470), (10.4098, -75.5440)]
    P += [pinned(('co_velero', 'co_lancha', 'co_velero')[i % 3], la, lo, R.randrange(360), yAbs=.1, clearM=0) for i, (la, lo) in enumerate(W)] + [pinned('co_muelle', 10.42200, -75.54905, 200, yAbs=.6, clearM=0), pinned('co_muelle', 10.4112, -75.5403, 225, yAbs=.6, clearM=0)]
    S['farCity'] = {'box': [-75.575, 10.385, -75.500, 10.445], 'cellM': 92, 'clearM': 280, 'file': 'routes/scenes/cartagena-farcity.json', 'storeys': [1, 4], 'mansard': False, 'floorM': 3.2, 'maxBlocks': 4200, 'tiers': ['balanced', 'high'], 'lowBlocks': 1200, 'dusk': .35, 'walls': ['#e6dccb', '#e0b86a', '#d08a64', '#c8d0cc', '#e8e4da', '#cfa27c'], 'keepOut': [[10.4226, -75.5390, 260], [10.4196, -75.5250, 420]]}
    S['life'].update(name='Cartagena', birds={'low': 'gallinazo', 'high': 'gallinazo'}, ravens=0, eagles=0, gulls=10, cows=[]); S['life'].pop('smallBirds', None)
    S['finishView'] = {**FINISH_VIEW, 'coastM': 20, 'bearingDeg': 126, 'side': 'right', 'pushM': 4, 'liftM': 7, 'pitchDeg': 12, 'arcM': 7, 'arcUpM': 4}
    # [colombia finish] Getsemaní and the walled town: houses with stone portals, roofed balconies and barred windows, close on both sides; a clear sunset, not a pink one
    I.old_town(S, [(496, 592), (5096, 5828), (DIE - 48, FIN - 40)], seed=21, sun=(11, 258), baked='golden', region='cartagena', colours={'top': '#3f6cae', 'horizon': '#d9b49a', 'sun': '#ffd9ad', 'hemiSky': '#e6dcd2', 'hemiGround': '#a08a74'}, hemiI=1.8, sunI=3.2, exposure=1.12, saturation=.9, air=.35,
               lines=True, tone=1.0, busy=[(5290, 5490), (DIE - 40, DIE + 260), (FIN - 260, FIN)], open=[[10.420466, -75.545422, 9], [10.42190, -75.55108, 20], [10.42354, -75.55070, 20], [10.42012, -75.54520, 4]], grade={'saturation': .94, 'contrast': .08, 'warm': .04, 'lift': .02, 'sun': 1.12, 'sky': 1.04})
    S['preview'] = {'positionM': 14400, 'camera': 'chase'}; return S


SCENES = {'chicamocha': chicamocha, 'letras': letras, 'cocora': cocora, 'cartagena': cartagena}
def true_metres(rid, S):
    """The road file's points were laid 10 m apart before its bends were smoothed, so a point's number × 10 runs ahead of the road (60 m at the top of Letras: its finish line
    stood past the road's end). The distances above count points; here they become metres ridden, which is what the app reads. (As tools/iconic_scenes.py does.)"""
    F = line(rid); k = math.cos(math.radians(F[0][0])); t = [0.0]
    for a, b in zip(F, F[1:]): t.append(t[-1] + math.hypot(b[0] - a[0], (b[1] - a[1]) * k) * 111195)
    def fix(m):
        if m <= 0: return m
        if m >= (len(t) - 1) * 10: return round(t[-1] + m - (len(t) - 1) * 10, 1)
        i = int(m / 10); return round(t[i] + (t[i + 1] - t[i]) * (m / 10 - i), 1)
    def walk(o):
        if isinstance(o, dict):
            for q, v in o.items():
                if q in ('atM', 'fromM', 'toM', 'finishM', 'positionM') and isinstance(v, (int, float)): o[q] = fix(v)
                else: walk(v)
        elif isinstance(o, list): [walk(v) for v in o]
    walk(S); W = S['vegetation']['windows']
    if W.get('at'): W['at'] = [fix(m) for m in W['at']]
    S['andenes']['zones'] = [[fix(a), fix(b)] for a, b in S['andenes']['zones']]
    for b in S['boards']:
        if b.get('lines'): b['lines'] = [x.replace(f'{(len(F) - 1) / 100:.1f} km', f'{t[-1] / 1000:.1f} km') for x in b['lines']]
    return S
def own(rid, S):
    """[cartagena treatment, 23 Dec 2026] a route's own parts (tools/<id>/), last, in the metres the app reads"""
    if rid == 'cartagena': import cartagena as C; C.apply(S)
    return S
def dressed(rid, S):
    if rid == 'letras':      # [letras treatment, 23 Dec 2026] its cloud, its forest and moor, what stands beside the road: tools/letras/
        from letras import dress, way; return dress(S, dict(put=put, info=info, END=way.END, FIN=way.END - 60))
    return S
def main(): I.SCENES = {k: (lambda k=k, f=f: own(k, dressed(k, true_metres(k, f())))) for k, f in SCENES.items()}; I.main()


if __name__ == '__main__': main()
