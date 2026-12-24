#!/usr/bin/env python3
"""[grid replacements, 24 Dec 2026] The routes that take the free-ride map Out West's place, a first pass each (the polish comes later: claude/pittsburgh-treatment-guide.md).

  kanab   Kanab Canyon   Utah, United States   Kanab's Center Street, US 89 over the range, the arches, the canyon's walls, Hoodoo Rim, the tunnel

An invented country round a real town: that map had the empty miles cut out and the parks' rocks brought beside the road. Ground, far land and houses: tools/kanab_source.py. The rocks: js/world/toolbox/landscape/red-rock.js,
its list routes/scenes/rocks/<id>.json is written here. Names of races and ranches are invented.
  python3 tools/kanab_source.py kanab; BIKEFREE_RECORD=1 python3 tools/kanab_scenes.py kanab; python3 tools/build_places.py kanab; then the settling of tools/new_region.py build"""
from nextregions_scenes import *
from nextregions_scenes import land, region, crowd, boards, climbs, zones
from wave2b_scenes import side_of
from andes_scenes import pinned
import json, math, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(HERE, 'routes', 'cities')
UT = region('us', ['GO GO GO!', 'YEE-HAW', 'YOU GOT THIS', 'DIG DEEP', 'ALMOST THERE', 'RIDE ON'], ['#a8432a', '#1f4f7a', '#f2efe6', '#e0a03a', '#3d6b5c'], [['us'], ['h', '#a8432a', '#f0d9a8', '#2f6f8a']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('vx_pickup', 'vx_suv', 'vx_sedan'), 'sonora')
GOLD = {'top': '#3a74b8', 'horizon': '#f0d2ac', 'sun': '#ffcf94', 'hemiSky': '#eee6dc', 'hemiGround': '#b07c58', 'hemiI': 1.55, 'sunI': 3.1, 'exposure': 1.08}
DESERT = {'grass': '#a08a58', 'meadow': '#ab9560', 'rock': '#a86444', 'cliff': '#a4583a', 'cutRock': '#ad6446', 'scree': '#a8694a', 'sand': '#c08a62', 'forest': '#5d6240', 'canopy': '#59603c', 'shrub': '#8c8a62', 'village': '#b28a68', 'farmland': '#9aa058', 'hay': '#c4a468', 'farTint': '#b8a0a0'}


def km(a, b): return math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 88800)
def near(L, p):
    """metre along the road, side, metres off it"""
    i = min(range(len(L)), key=lambda k: km(L[k], p)); a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; s = (b[1] - a[1]) * 88800 * (p[0] - L[i][0]) * 111320 - (b[0] - a[0]) * 111320 * (p[1] - L[i][1]) * 88800
    return i * 10, 'left' if s > 0 else 'right', km(L[i], p)


def rocks(rid, L, arches=(), reach=2600, far=9000, skip=()):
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
            l['cliffs'] = [c for c in l['cliffs'] if min(d(p) for p in c['path'][::3]) < far]; l['dunes'] = []; l['spouts'] = []; l['devils'] = [p for p in l['devils'] if d(p) < 4000]; out.append(l); keep += [[*p, 60] for c in l['cliffs'] for p in c['path'][::2] if d(p) < 1500]
        elif m == 'ow_buttes': l['buttes'] = [b for b in l['buttes'] if d(b['center']) < far]; out += [l] if l['buttes'] else []; keep += [[*b['center'], 2.2 * b['R']] for b in l['buttes'] if d(b['center']) < 1800]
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


def desert(S):
    """October on the Colorado Plateau: pinyon and juniper on the benches, sagebrush and rabbitbrush between them, cottonwoods in gold by the washes and in town"""
    S['season'] = 'fall'; S['packs'] = ['sonora', 'kaap', 'italia', 'alps']; V = S['vegetation']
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


SCENES = {'kanab': kanab}
if __name__ == '__main__': IT.main(SCENES)
