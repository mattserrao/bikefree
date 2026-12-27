#!/usr/bin/env python3
"""[grid replacements, 24 Dec 2026] The routes that take the free-ride map Out West's place, a first pass each (the polish comes later: claude/pittsburgh-treatment-guide.md).

  kanab         Kanab Canyon   Utah, United States   Kanab's Center Street, US 89 over the range, the arches, the canyon's walls, Hoodoo Rim, the tunnel
  buttevalley   Butte Valley   Utah, United States   the highway east, the Three Sisters, gravel round the Mittens, Merrick Butte, Totem Spire, Johnson Canyon, the movie street

An invented country round a real town: that map had the empty miles cut out and the parks' rocks brought beside the road. Ground, far land and houses: tools/kanab_source.py. The rocks: js/world/toolbox/landscape/red-rock.js,
its list routes/scenes/rocks/<id>.json is written here. Names of races and ranches are invented.
  python3 tools/kanab_source.py kanab; BIKEFREE_RECORD=1 python3 tools/kanab_scenes.py kanab; python3 tools/build_places.py kanab; then the settling of tools/new_region.py build"""
from nextregions_scenes import *
from nextregions_scenes import land, region, crowd, boards, climbs, zones
from wave2b_scenes import side_of
from andes_scenes import pinned
import json, math, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(HERE, 'tools', 'sources', 'outwest')      # (the old free-ride map's landmarks and range pieces)
UT = region('us', ['GO GO GO!', 'YEE-HAW', 'YOU GOT THIS', 'DIG DEEP', 'ALMOST THERE', 'RIDE ON'], ['#a8432a', '#1f4f7a', '#f2efe6', '#e0a03a', '#3d6b5c'], [['us'], ['h', '#a8432a', '#f0d9a8', '#2f6f8a']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('vx_pickup', 'vx_suv', 'vx_sedan'), 'sonora')
GOLD = {'top': '#3a74b8', 'horizon': '#f0d2ac', 'sun': '#ffcf94', 'hemiSky': '#eee6dc', 'hemiGround': '#b07c58', 'hemiI': 1.55, 'sunI': 3.1, 'exposure': 1.08}
GLOW = {'top': '#3d62a8', 'horizon': '#ecc9ac', 'sun': '#ffc894', 'hemiSky': '#ecdcd8', 'hemiGround': '#b06f50', 'hemiI': 1.5, 'sunI': 3.1, 'exposure': 1.1}      # (the last hour of a June day)
DESERT = {'grass': '#a08a58', 'meadow': '#ab9560', 'rock': '#a86444', 'cliff': '#a4583a', 'cutRock': '#ad6446', 'scree': '#a8694a', 'sand': '#c08a62', 'forest': '#5d6240', 'canopy': '#59603c', 'shrub': '#8c8a62', 'village': '#b28a68', 'farmland': '#9aa058', 'hay': '#c4a468', 'farTint': '#b8a0a0'}


def km(a, b): return math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 88800)
def near(L, p):
    """metre along the road, side, metres off it"""
    i = min(range(len(L)), key=lambda k: km(L[k], p)); a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; s = (b[1] - a[1]) * 88800 * (p[0] - L[i][0]) * 111320 - (b[0] - a[0]) * 111320 * (p[1] - L[i][1]) * 88800
    return i * 10, 'left' if s > 0 else 'right', km(L[i], p)


def rocks(rid, L, arches=(), reach=2600, far=9000, skip=(), buttes=None, street=None):
    """The map's landmarks that this road can see, as the route's own list; the arches where the route wants them. → the land its rocks stand on, [lat, lon, metres], for viewLanes"""
    H = json.load(open(f'{C}/outwest-heroes.json')); d = lambda p: min(km(q, p) for q in L[::8]); out, keep = [], []
    for l in H['landmarks']:
        m = l['model']; l = dict(l); l.pop('note', 0)
        if m in skip: continue
        if m == 'ow_tunnel' and d(l['center']) < reach: a, b = sorted(near(L, l['path'][k])[0] // 10 for k in (0, -1)); l['path'] = [[round(L[i][0] + (L[i + 1][0] - L[i][0]) * t, 7), round(L[i][1] + (L[i + 1][1] - L[i][1]) * t, 7)] for i in range(b, a - 1, -1) for t in (.8, .4, 0)]; l.update(film=False, hill=-1, galleryM=20); out.append(l); keep += [[*p, 26] for p in l['path'][::7]]
        elif m == 'ow_hoodoos' and d(l['center']) < reach: l['points'] = [p for p in l['points'] if d(p[:2]) < reach]; out.append(l); keep += [[*p[:2], 13] for p in l['points']]
        elif m == 'ow_arches' and arches:
            l['arches'] = []
            for kind, at_, side, off, deg in arches:
                p = side_of(rid, at_, off if side == 'right' else -off); a, b = L[at_ // 10 - 3], L[at_ // 10 + 3]; l['arches'].append({'kind': kind, 'center': list(p), 'faceDeg': round(math.degrees(math.atan2((b[1] - a[1]) * 88800, (b[0] - a[0]) * 111320)) + deg, 1)}); keep.append([*p, 46])
            l['center'] = l['arches'][0]['center']; out.append(l)
        elif m == 'ow_adobe': l['sites'] = [s for s in l['sites'] if d(s['center']) < 700]; out += [l] if l['sites'] else []; keep += [[*s['center'], 14] for s in l['sites']]
        elif m == 'ow_landforms':
            l['cliffs'] = [c for c in l['cliffs'] if min(d(p) for p in c['path'][::3]) < far]
            for c in l['cliffs']:      # (a wall's cut end keeps 130 m off the road)
                k = [i for i, p in enumerate(c['path']) if d(p) > 130]; c.update({q: c[q][k[0]:k[-1] + 1] for q in ('path', 'back', 'base')})
            l['dunes'] = []; l['spouts'] = []; l['devils'] = [p for p in l['devils'] if d(p) < 4000]; out.append(l); keep += [[*p, 60] for c in l['cliffs'] for p in c['path'][::2] if d(p) < 1500]
        elif m == 'ow_buttes' and buttes: l['buttes'] = [{**b, 'center': list(side_of(rid, q[0], q[1]))} for b in l['buttes'] if (q := buttes.get(b['name']))]; out.append(l); keep += [[*b['center'], (3 if b['kind'] in ('spire', 'sisters') else 2) * b['R']] for b in l['buttes']]      # (stood where the road sees them: metre, metres to the right)
        elif m == 'ow_buttes': l['buttes'] = [b for b in l['buttes'] if d(b['center']) < far]; out += [l] if l['buttes'] else []; keep += [[*b['center'], 2.2 * b['R']] for b in l['buttes'] if d(b['center']) < 1800]
        elif m == 'ow_frontier' and street:      # (the route's own street of false fronts runs through; the set's church, water tower and wagon stand by it)
            a, b = L[street // 10 - 3], L[street // 10 + 3]; l.update(center=list(L[street // 10][:2]), axisDeg=round(math.degrees(math.atan2((b[1] - a[1]) * 88800, (b[0] - a[0]) * 111320)) + 180, 1), drive=True, church=[-42, 19], tower=[-22, -17], wagon=[-60, -10]); out.append(l); keep += [[*side_of(rid, street + 42, -19), 14], [*side_of(rid, street + 22, 17), 8]]
        elif m == 'ow_frontier' and d(l['center']) < reach: out.append(l); keep.append([*l['center'], 80])
    json.dump({'format': 'bikefree-red-rock-1', 'landmarks': out}, open(os.path.join(HERE, 'routes', 'scenes', 'rocks', f'{rid}.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    return [{'lat': round(a, 6), 'lon': round(b, 6), 'widthM': round(r)} for a, b, r in keep]


def mill(la, lo, at_):
    """A windmill and its wheel, facing the road"""
    f = math.degrees(math.atan2((at_[1] - lo) * 88800, (at_[0] - la) * 111320)); r = math.radians(f); return [pinned('ow_windmill', la, lo, f + 180, clearM=6), {**pinned('ow_windmill_wheel', round(la + .95 * math.cos(r) / 111320, 7), round(lo + .95 * math.sin(r) / 88800, 7), f + 180, clearM=1), 'y': 10.4}]


def ranch(rid, L, m, side):
    """A small ranch close to the road, on its own bench (tools/kanab_source.py BENCH): line shack, windmill, tank, corral, a trailer and bales"""
    k = 1 if side == 'right' else -1; P = lambda a, o: side_of(rid, m + a, k * o); f = lambda p: math.degrees(math.atan2((L[m // 10][1] - p[1]) * 88800, (L[m // 10][0] - p[0]) * 111320)) + 180; one = lambda a, d, o, turn=0: pinned(a, *P(d, o), f(P(d, o)) + turn, clearM=5)
    return [one('ow_lineshack', 20, 36, 12), one('ow_corral', -10, 52), one('ow_stocktank', 0, 30), one('ow_trailer', 30, 52, 70), one('ow_bales', -20, 32, 25), *mill(*P(0, 40), L[m // 10])]


def ranges(L, a, b, clear=()):
    """The map's range pieces along this road (windmills, stock tanks, corrals, ranch gates, fences): each at its own metre, facing the road"""
    I = next(l for l in json.load(open(f'{C}/outwest-heroes.json'))['landmarks'] if l['model'] == 'ow_country')['items']; out = []
    for x in I:
        m, sd, off = near(L, x['p'][0])
        if not a <= m <= b or not 5 < off < 170 or any(u - 60 < m < v + 60 for u, v in clear): continue
        if x['a'] == 'ow_windmill': out += mill(*x['p'][0], L[m // 10]); continue
        fence = x['a'] == 'ow_fence'; out.append({'asset': x['a'], 'atM': m, 'side': sd, 'lateralM': round(max(off, 8.5 if fence else 11), 1), 'clearM': 1 if fence else 6, 'unlessBuilt': 1 if fence else 5, **({'facing': 'along'} if fence or x['a'] == 'ow_wreck' else {})})
    return out


def desert(S, fall=True):
    """October on the Colorado Plateau: pinyon and juniper on the benches, sagebrush and rabbitbrush between them, cottonwoods in gold by the washes and in town"""
    if fall: S['season'] = 'fall'
    S['packs'] = ['sonora', 'kaap', 'italia', 'alps']; V = S['vegetation']
    V.update(cover=['karoobos', 'geelgras', 'renosterbos', 'karoobos', 'brakbos', 'geelgras', 'karoobos', 'renosterbos'], coverScale=[.6, 1.2], forestDensity=.34, coverBoost=1.5, canopyM=6)
    PJ = {'scots': .42, 'oak': .58}; Z = V['zones']; Z.update(pack='sonora', dryBelowM=0, bands=[{'maxM': 1560, 'mix': {'oak': .8, 'scots': .2}, 'wet': {'paloverde': 1}}, {'mix': PJ, 'wet': {'paloverde': .6, 'oak': .4}}], town={'paloverde': .8, 'oak': .2}, broadleaf={'paloverde': 1}, conifer=PJ, alpine=PJ); Z['crowns'].update(paloverde=[6, 5], oak=[2.4, 1], scots=[2.8, 1.6])
    Z['roles'].update(snag=['oak0', 'scots0'], regrowth=['oak0', 'scots0'], giants='paloverde')
    S['suite']['trees'] = {**S['suite'].get('trees', {}), **{f'{a}{k}': b for a, b in (('oak', 'juniper'), ('scots', 'pinyon'), ('paloverde', 'cottonwood')) for k in (0, 1)}}; S['suite']['treesNote'] = 'October on the Colorado Plateau: Utah juniper, pinyon, Fremont cottonwood in gold'
    S['suite']['vergeCards'] = {'density': .22, 'outM': 11, 'tint': ['#b89e60', '#a89458', '#c4aa6c', '#a08c52'], 'flowers': .05}
    S['scrub'] = {'kinds': {'sage': 5, 'karoo': 2, 'tussock': 1}, 'perHa': 170, 'stones': .7, 'tufts': .45, 'tuftTint': [.92, .76, .44]}


def kanab():
    US89, RANGE, CAN, TOP1, TOP2, TUN1, TUN2, WIN, ARCH, SPAN = 1240, 1500, 8280, 11200, 12500, 15450, 15870, 2790, 4150, 9000; RANCH = ((6000, 'left'), (7450, 'left'), (10050, 'right'), (13400, 'right')); rid = 'kanab'; L = line(rid)
    S, END, FIN, R = land(rid, 'swartberg', 'Kanab Canyon', 'Utah, United States',
        'Late October sun on red rock. Out of Kanab, where they shot a hundred westerns, and up US 89 over the sage: past stone arches and turning windmills, in between the canyon’s walls, and up among the orange spires of Hoodoo Rim. '
        'Then down to the cliff at the end of the road, and straight through it: a tunnel with three windows cut in the rock. A country put together from the best of southern Utah.', 34003,
        [sight('The great arch', *side_of(rid, ARCH, 58), heightM=18, wideM=16, minDeg=4), sight('Hoodoo Rim', 37.12883, -112.58848, heightM=30, wideM=500, minDeg=2), sight('The Kanab Creek Tunnel', 37.144521, -112.623041, heightM=34, wideM=60, minDeg=4)],
        UT, 'sonora', [], 'tucson', [{'mix': {'oak': 1}}], {'oak': 1}, (18, 236), 'kanab-western', light='golden', tune=GOLD, forest=.34, rocks='bedded', markings='us', palette=DESERT, preview=11650, paved=7)
    S['kits'] = ['models/outwest/country.json', 'models/outwest/country-props.json', 'models/outwest/country-sites.json', 'models/vehicles/style.json']; desert(S)
    S['sound'] = {'note': 'a windmill creaking, a raven, cattle a long way off, wind in the sage, then your own tyres echoing in the tunnel', 'base': {'woods': .1, 'open': .45}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late October sun', 'clouds': 'High cloud over the plateau', 'rain': 'Desert rain'}}
    S['homes'] = {'set': 'tucson', 'map': [[END - 10, END]], 'seed': 73}; S['buildingKit']['styles'] = [{'preset': 'kanab-western', 'fromM': 0, 'toM': RANGE}, {'preset': 'kanab-adobe-ranch', 'fromM': RANGE}]
    S['places'].update(buildingsM=500, trimM=5.4, powerM=0); S['terrainBuild'] = {'given': True}; S['places']['landcover'] = 'osm'; S['places']['footprints'] = ['osm']; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}
    S['atmosphere'].update(fogNearM=8000, fogFarM=90000, airDensity=5e-5, haze=.15); S['vista']['haze'] = {'strength': .22, 'rangeM': 16000, 'falloffM': 1400, 'blue': .3}
    ST = {'surface': 'worn', 'edges': True, 'centre': 1, 'pavedM': 7}
    zones(S, (0, US89, {**ST, 'surface': 'fresh', 'tone': 1.08, 'pavedM': 9, 'patches': .1}), (US89, CAN, {**ST, 'tone': 1.16, 'warm': .1, 'patches': .2}), (CAN, TUN1, {**ST, 'tone': 1.14, 'warm': .14, 'patches': .15}), (TUN1, END, {**ST, 'surface': 'fresh', 'tone': 1.05, 'patches': 0}))
    climbs(S, ('Kanab Creek Canyon', CAN, 11950))
    views = rocks(rid, L, arches=[('window', WIN, 'right', 72, 0), ('delicate', ARCH, 'right', 58, 0), ('landscape', SPAN, 'right', 78, 0)]); S['redRock'] = {'file': f'routes/scenes/rocks/{rid}.json'}
    S['raceDay'] = UT.race(FIN, END, [crowd(0, 260, .6, 2, .88, 'Kanab'), crowd(ARCH - 70, ARCH + 70, .5, 2, .88, 'The great arch'), crowd(11850, 12050, .7, 2, .92, 'Hoodoo Rim'), crowd(FIN - 180, END, 1.0, 3, .95, 'The tunnel')], ['KANAB', 'RED ROCK', 'HOODOO RIM', 'US 89'], 34003, kom=[(11950, 'Hoodoo Rim')]); S['raceDay']['noCrowd'] = [{'fromM': TUN1 - 30, 'toM': TUN2 + 20}]
    S['boards'] = [{**b, 'front': True} for b in boards(UT, ('info', 60, 'Red Rock Classic', (f'The tunnel {END / 1000:.1f} km',)), ('town', 110, 'Kanab', ()), ('info', US89 + 160, 'US 89 north', ('Kanab Creek Canyon',)), ('info', WIN - 220, 'The windows', ()), ('info', ARCH - 220, 'The great arch', ()), ('info', SPAN - 220, 'The long arch', ()), ('info', CAN - 100, 'Kanab Creek Canyon', ('Climb 3.7 km',)), ('col', 11950, 'Hoodoo Rim', 1805), ('info', TUN1 - 260, 'Tunnel', ('420 m',)))]
    S['place'] += ranges(L, RANGE, TUN1 - 200, clear=((11150, 12550), (WIN - 60, WIN + 60), (ARCH - 40, ARCH + 40), (SPAN - 60, SPAN + 60), *((m - 200, m + 200) for m, _ in RANCH))) + [q for m, sd in RANCH for q in ranch(rid, L, m, sd)] + UT.parked(R, [(90, 'left'), (120, 'right'), (330, 'left'), (420, 'right'), (700, 'left'), (980, 'right'), (WIN - 90, 'right'), (WIN - 98, 'right'), (ARCH - 80, 'right'), (ARCH - 72, 'right'), (SPAN - 90, 'right'), (11930, 'right'), (11940, 'right'), (11950, 'right'), (6050, 'left'), (7480, 'left'), (10010, 'right'), (13440, 'right')], 7.4)
    S['treeRows'] = [row(560, US89 - 40, 10, 'both', ('paloverde0', 'paloverde1'), 27)]
    S['viewLanes'] = open_view((WIN - 220, WIN + 60, 100), (ARCH - 240, ARCH + 60, 90), (SPAN - 260, SPAN + 60, 110), (TOP1, TOP2, 60), *((m - 120, m + 40, 60) for m, _ in RANCH), (TUN1 - 170, TUN1 + 10, 34), (END - 200, END, 60)) + views
    S['places']['none'] = [[*side_of(rid, m, o), 60] for m, o in ((WIN, 72), (ARCH, 58), (SPAN, 78))]
    S['paving'] = [pave(0, 540, 9, '#b8a894'), pave(TUN1 + 10, TUN2 - 10, 6.4, '#8a5a44'), pave(FIN - 60, END, 12, '#b08e74')]
    old_town(S, [(20, 535)], region='western', seed=83, sun=(18, 236), baked='golden', colours=GOLD, light=False)
    S['poles'] = {'side': 'left', 'spacingM': 52, 'lateralM': 9, 'gaps': [[0, 560], [TOP1 - 100, TOP2 + 100], [TUN1 - 160, END]]}; S['finishView'].update(bearingDeg=93, liftM=16, pushM=10, side='right', clearM=200)
    return S


def buttevalley():
    US89, GRAVEL, NORTH, PAVED = 800, 6590, 9010, 16860; rid = 'buttevalley'; L = line(rid); RANCH = ((2500, 'right'), (5750, 'left'), (11500, 'right'), (15650, 'left'))
    S, END, FIN, R = land(rid, 'swartberg', 'Butte Valley', 'Utah, United States',
        'The last hour of a June day, with the sun on your back and a storm standing black in the east. From Kanab past the Three Sisters, then off onto the gravel under the two great Mittens. Wild horses run beside you in their dust, a freight train keeps you company over the plain, and Johnson Canyon closes in. Round the last bend, one huge butte burns red at the end of the street where the westerns were made. An invented country, put together from the best of southern Utah.', 34004,
        [sight('West Mitten Butte', *side_of(rid, 7970, 430), heightM=160, wideM=190, minDeg=8), sight('East Mitten Butte', *side_of(rid, 9700, 400), heightM=150, wideM=180, minDeg=8), sight('Merrick Butte', *side_of(rid, 12510, -500), heightM=120, wideM=240, minDeg=8)],
        UT, 'sonora', [], 'tucson', [{'mix': {'oak': 1}}], {'oak': 1}, (11, 288), 'kanab-western', light='golden', tune=GLOW, forest=.12, rocks='bedded', markings='us', palette=DESERT, preview=9200, paved=7)
    S['kits'] = ['models/outwest/country.json', 'models/outwest/country-props.json', 'models/outwest/country-sites.json', 'models/vehicles/style.json']; desert(S, fall=False)
    S['vegetation']['forestDensity'] = .12; S['suite']['treesNote'] = 'June in the red-rock country: juniper and pinyon, green cottonwoods by the washes'
    S['sound'] = {'note': 'gravel under the tyres, a meadowlark on a fence post, cattle, wind round the foot of the buttes', 'base': {'woods': .08, 'open': .5}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'June sunset', 'clouds': 'High cloud at sunset', 'rain': 'A summer storm'}}
    S['homes'] = {'set': 'tucson', 'map': [[END - 10, END]], 'seed': 74}; S['buildingKit']['styles'] = [{'preset': 'kanab-western', 'fromM': 0, 'toM': 1500}, {'preset': 'kanab-adobe-ranch', 'fromM': 1500}]
    S['places'].update(buildingsM=500, trimM=5.4, powerM=0, landcover='osm', footprints=['osm']); S['terrainBuild'] = {'given': True}; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}
    S['atmosphere'].update(fogNearM=8000, fogFarM=90000, airDensity=5e-5, haze=.15); S['vista']['haze'] = {'strength': .24, 'rangeM': 16000, 'falloffM': 1400, 'blue': .25}
    ST = {'surface': 'worn', 'edges': True, 'centre': 1, 'pavedM': 7}; DIRT = {'surface': 'gravel', 'tone': 1.12, 'warm': .5, 'pavedM': 5.6, 'centre': 0, 'patches': 0, 'edges': False}
    zones(S, (0, US89, {**ST, 'surface': 'fresh', 'tone': 1.08, 'pavedM': 9, 'patches': .1}), (US89, GRAVEL, {**ST, 'tone': 1.16, 'warm': .1, 'patches': .2}), (GRAVEL, PAVED, DIRT), (PAVED, END, {**ST, 'tone': 1.18, 'warm': .12, 'pavedM': 6.2, 'patches': .3, 'edges': False}))
    climbs(S)
    views = rocks(rid, L, far=15000, buttes={'Three Sisters': (4650, -132), 'West Mitten': (7970, 430), 'East Mitten': (9700, 400), 'Merrick Butte': (12510, -500), 'Totem Spire': (13610, 270), 'Sentinel Mesa': (10900, 2100)}, street=END - 60); S['redRock'] = {'file': f'routes/scenes/rocks/{rid}.json'}
    S['raceDay'] = UT.race(FIN, END, [crowd(0, 260, .6, 2, .88, 'Kanab'), crowd(4580, 4740, .5, 2, .88, 'The Three Sisters'), crowd(NORTH - 60, NORTH + 120, .6, 2, .9, 'The Mittens'), crowd(11420, 11580, .5, 2, .9, 'Merrick Butte'), crowd(FIN - 240, END, 1.0, 3, .95, 'The movie set')], ['BUTTE VALLEY', 'GRAVEL', 'JOHNSON CANYON', 'KANAB'], 34004, kom=[])
    S['boards'] = [{**b, 'front': True} for b in boards(UT, ('info', 60, 'Sundown Gravel Classic', (f'The movie set {END / 1000:.1f} km',)), ('town', 110, 'Kanab', ()), ('info', US89 + 160, 'US 89 east', ('Butte Valley',)), ('info', 4400, 'The Three Sisters', ()), ('info', GRAVEL - 180, 'Butte Valley', ('Gravel 10.2 km',)), ('info', 12200, 'Merrick Butte', ()), ('info', 13350, 'Totem Spire', ()), ('info', PAVED + 120, 'Johnson Canyon', ('The movie set 3 km',)), ('info', END - 330, 'Movie set', ('Western street',)))]
    S['place'] += ranges(L, 1500, END - 260, clear=((4500, 4800), *((m - 200, m + 200) for m, _ in RANCH))) + [q for m, sd in RANCH for q in ranch(rid, L, m, sd)] + UT.parked(R, [(90, 'left'), (120, 'right'), (330, 'left'), (420, 'right'), (650, 'left'), (4530, 'left'), (4540, 'left'), (2550, 'right'), (5700, 'left'), (8980, 'right'), (8990, 'right'), (9000, 'right'), (11540, 'right'), (11860, 'left'), (15600, 'left')], 7.4)
    S['place'] += [put(k, m, sd, o, clearM=6, unlessBuilt=4, **q) for k, m, sd, o, q in (('ow_petroglyph', 13050, 'left', 24, {}), ('ow_headframe', 14480, 'right', 30, {}), ('ow_lineshack', 14440, 'right', 24, {}), ('ow_wreck', 14950, 'left', 14, {'facing': 'along'}), ('ow_hogan', 16280, 'right', 27, {}), ('ow_corral', 16330, 'right', 38, {}), ('ow_wreck', 10800, 'right', 13, {'facing': 'along'}), ('ow_kiosk', 8960, 'left', 11, {}))]
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': o - 15, 'kind': ['horseBay', 'horseChestnut', 'horseGrey'] if m == 8450 else ['jersey', 'brownSwiss'], 'count': n, 'spreadM': 24} for m, sd, o, n in ((3150, 'left', 40, 9), (6350, 'right', 38, 8), (8450, 'left', 34, 8), (10450, 'left', 40, 10), (14350, 'right', 36, 9), (16500, 'left', 40, 8), (17950, 'right', 38, 7))]
    S['treeRows'] = [row(470, US89 - 20, 10, 'both', ('paloverde0', 'paloverde1'), 27)]
    S['viewLanes'] = open_view((4300, 4750, 120), (GRAVEL, 12900, 260), (13100, 13800, 200), *((m - 120, m + 40, 60) for m, _ in RANCH), (END - 220, END, 40)) + views
    S['places']['none'] = [[*side_of(rid, END - m, o), 40] for m in (30, 90, 150, 210) for o in (-26, 26)] + [[*side_of(rid, 4650, -132), 130]]
    S['paving'] = [pave(0, 470, 9, '#b8a894'), pave(FIN - 60, END, 9, '#b08e74')]
    old_town(S, [(20, 465, None, {}), (END - 205, END - 48, ['falsefront', 'falsefront', 'cottage'], {})], region='western', seed=84, sun=(11, 288), baked='golden', colours=GLOW, light=False)
    S['poles'] = {'side': 'left', 'spacingM': 52, 'lateralM': 9, 'gaps': [[0, 480], [4350, 4950], [GRAVEL, PAVED], [END - 260, END]]}; S['finishView'].update(bearingDeg=230, liftM=15, pushM=8, side='left', clearM=200)
    # [buttevalley treatment, 26 Dec 2026] each part of the ride has a file of its own (tools/buttevalley/<part>.py: apply(S, api)); where everything lies: tools/buttevalley/plan.py
    import importlib; api = {'END': END, 'FIN': FIN, 'UT': UT, 'R': R, 'L': L, 'rid': rid, 'row': row, 'pave': pave, 'crowd': crowd, 'pinned': pinned, 'zones': zones, 'old_town': old_town, 'open_view': open_view}
    for part in ('light', 'land', 'road', 'life', 'finish'): importlib.import_module(f'buttevalley.{part}').apply(S, api)
    return S


SCENES = {'kanab': kanab, 'buttevalley': buttevalley}
if __name__ == '__main__': IT.main(SCENES)
