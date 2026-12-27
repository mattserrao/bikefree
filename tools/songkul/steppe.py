"""The valley's groves, crags along the climb, and the pasture between the pass and the lake: a flock over the road, the great camp with its smoke, standing stones, horsemen at the gallop, a tarn with cranes."""
import random
from . import plan, way
KIT = 'models/songkul/street.json'
SHORE = 28000


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'walls': True, 'items': [], 'lie': {'sv_wimpel': 6, 'tf_gard': 4}})['items']
def adder(S):
    T = kit(S)
    def it(a, m, sd, lat, **o):
        if a.startswith('ks_kesek'): S['place'].append({'asset': f'ks_tor{a[-1]}_stack', 'atM': round(m, 1), 'side': sd, 'lateralM': round(lat, 1), 'rot': o.get('rot', 0) % 360, 'scale': o.get('scale', 1), 'clearM': 3, 'keep': True}); return
        T.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), 'll': [round(float(v), 7) for v in way.at(m, lat if sd == 'right' else -lat)], **o})
    return it
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'look': {'shorts': 0, 'caps': .35, 'packs': .05}} for m, sd, l, a, n, p, f in Q)
def herd(S, m, sd, lat, kind, n, spread, **o): S.setdefault('herdSpots', []).append({'atM': m, 'side': sd, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': .15, 'scale': 1.12, **o})
def horses(S, m, sd, lat, n, spread, foals=0, **o):
    herd(S, m, sd, lat, ['atBay', 'atChestnut', 'atDun', 'atGrey', 'atBlack'], n, spread, **o)
    if foals: herd(S, m + 7, sd, max(9, lat - 5), ['atChestnut', 'atBay'], foals, spread * .7, scale=.62)
def yurt(S, api, m, sd, lat, kind='sk_boz', smoke=0, rot=0):
    S['place'].append(api['put'](kind, m, sd, lat, clearM=5, rot=rot))
    if smoke: S.setdefault('groundSteam', {'vents': [], 'windDeg': 250, 'color': '#d9d6cf'})['vents'].append({'atM': m, 'side': sd, 'lat': lat, 'highM': 20, 'wideM': 4.2, 'thick': .40, 'puffs': 30, 'upM': 3.2})
def thing(S, api, a, m, sd, lat, **o): S['place'].append(api['put'](a, m, sd, lat, **{'clearM': 3, **o}))


def apply(S, api):
    S['kits'].append('models/songkul/rocks.json'); it = adder(S); A, B = plan.WALLS; R = random.Random(3016)
    # what the first build stood along the steppe and the shore goes: camps alike, posts in the walls, stones in the bay
    S['place'] = [q for q in S['place'] if not (q.get('atM', 0) > 17900 and not q['asset'].startswith('sk_koprue')) and not q['asset'].startswith('sk_shagyl') and not (q['asset'] == 'sk_kazyk' and A - 30 < q['atM'] < B + 30) and not q['asset'].startswith('sk_tash') and not (q['asset'].startswith(('sk_tash2', 'sk_at', 'sk_cairn', 'sk_boz', 'sk_dasturkon', 'sk_vagon', 'sk_ural')) and A < q.get('atM', 0) < B) and not (q['asset'], round(q.get('atM', 0), -1)) in (('sk_at1', 2520), ('sk_bak', 3580), ('sk_cairn', 5040), ('sk_at1', 6730))]
    S['place'] += [api['put']('sk_kazyk', m, sd, 5.2, unlessBuilt=.5) for m in range(17900, 27600, 100) for sd in ('left',)]
    S['noHerds'] = True; S['herdSpots'] = []

    # the valley: groves of spruce with meadow between them, poplars by the cottages; open where the wall of bends stands ahead
    SP, BR = ('molid0', 'molid1'), ('ash0', 'paltin0', 'ash1'); G = []
    for k, (a, b, sd) in enumerate(((560, 700, 'right'), (820, 930, 'left'), (1080, 1230, 'right'), (1300, 1400, 'left'), (2080, 2200, 'right'), (2330, 2470, 'left'), (2560, 2690, 'right'), (2900, 3040, 'left'), (3160, 3290, 'right'), (3420, 3560, 'left'), (3650, 3780, 'right'), (4020, 4160, 'left'), (4260, 4390, 'right'), (4520, 4660, 'left'), (4800, 4930, 'right'), (5060, 5200, 'left'), (5330, 5470, 'right'), (5620, 5740, 'left'),
                                     (7420, 7560, 'h'), (7760, 7900, 'h'), (8180, 8330, 'h'), (8620, 8730, 'h'), (8900, 9040, 'h'), (9240, 9360, 'h'), (9620, 9760, 'h'), (9900, 10040, 'h'), (10320, 10450, 'h'), (10620, 10760, 'h'), (11300, 11420, 'h'), (11640, 11760, 'h'))):
        s = way.uphill((a + b) / 2) if sd == 'h' else sd
        for i, (lat, every) in enumerate(((9.5, 9), (14, 10), (20, 9))): G.append({'fromM': a + 7 * i, 'toM': b - 5 * i, 'lateralM': lat, 'everyM': every, 'species': list(SP), 'gap': .18, 'sides': s})
    S['treeRows'] = [*S['treeRows'], *G, {'fromM': 1980, 'toM': 2080, 'lateralM': 9, 'everyM': 11, 'species': list(BR), 'gap': .1, 'sides': 'both'}]
    for m, sd, l in ((980, 'left', 17), (1560, 'left', 20), (2780, 'right', 15), (3880, 'left', 19), (4440, 'left', 15), (5540, 'left', 16)): herd(S, m, sd, l, ['brownSwiss', 'sheep', 'goatBrown'][len(S['herdSpots']) % 3], 6, 9)
    [it('ks_kesek1', m, sd, l, rot=q, up=-.9) for m, sd, l, q in ((760, 'left', 14, 20), (1450, 'right', 14, 200))]

    # the valley's floor: hay in ricks behind a rail, horses let out; the herders' own low white houses only, not the map's large ones
    for m, sd, l in ((180, 'right', 14), (205, 'right', 19), (232, 'right', 15), (330, 'left', 24), (900, 'right', 15), (925, 'right', 20), (1130, 'left', 15), (1156, 'left', 20), (1182, 'left', 16), (2850, 'left', 24)): it('tf_capita', m, sd, l, rot=m % 360, scale=1.1)
    [it('tf_gard', m, 'right', 9.5, foot=False) for m in range(150, 262, 4)]; [it('tf_gard', m, 'left', 10, foot=False) for m in range(1104, 1208, 4)]
    horses(S, 480, 'left', 18, 7, 12, 2); horses(S, 1010, 'right', 17, 6, 11)
    S['places'].update(none=[[41.6306, 75.0407, 260]], lanes=False); S['homes']['villages'].append({'fromM': 2700, 'toM': 2880, 'setbackM': 14, 'everyM': 60})

    # the climb: crags on the hill's side between the groves, boulders at the bends
    k = 0
    for m in range(7340, 17500, 95):
        sd = way.uphill(m); near = any(a - 12 < m < b + 12 for a, b in ((g['fromM'], g['toM']) for g in G if g['fromM'] > 7300)); k += 1
        for l in (13, 11, 16, 19):
            up, off = way.rise(m, l if sd == 'right' else -l, 3.2)
            if off > 9.6 and up < 2.9 and not near and abs(m - plan.VIEW) > 70: it(f'ks_kesek{k % 4}', m, sd, l, rot=R.randrange(360), scale=round(R.uniform(.8, 1.15), 2), up=-.9); break
        else:
            if not near and abs(m - plan.VIEW) > 70 and way.rise(m, 11.5 if sd == 'right' else -11.5, 2)[1] > 9: it('ks_tash2', m, sd, 11.5, rot=R.randrange(360), scale=round(R.uniform(1.6, 2.1), 2), up=-.5)      # (steep ground: a fallen block)

    for m, k in ((12930, 1), (13130, 0), (13330, 3), (13980, 2), (16330, 1), (16500, 0), (16950, 2), (17120, 3)):
        sd = way.uphill(m)
        for l in (12, 14, 16, 18, 21):
            if (q := way.rise(m, l if sd == 'right' else -l, 3.6))[1] > 11 and q[0] < 3.6: it(f'ks_kesek{k}', m, sd, l, rot=m % 360, scale=1.35, up=-1.6); break

    # who else is on the climb: goats above the bends, a herder's camp on a shelf, riders looking down, a few people at two bends
    for m, n, k in ((7900, 7, ['goatBrown', 'goatWhite']), (9080, 6, ['goatWhite', 'goatBrown']), (10860, 8, ['goatBrown', 'goatWhite']), (11520, 7, ['sheep', 'goatBrown']), (12080, 9, ['goatWhite', 'goatBrown']), (12700, 6, ['atBay', 'atGrey', 'atDun']), (13500, 10, ['sheep', 'sheepSuffolk']), (14120, 6, ['atChestnut', 'atBay', 'atBlack']), (15080, 7, ['atBay', 'atDun', 'atGrey']), (15860, 9, ['goatBrown', 'sheep']), (17220, 7, ['atGrey', 'atBay'])): herd(S, m, way.uphill(m), 13, k, n, 9)
    for m in (12420, 13620, 16080): herd(S, m, way.uphill(m), 8.5, ['chabanBay', 'chabanDun'], 2, 4, walk=0)
    for m, n in ((11110, 7), (12180, 8), (13780, 7)): people(S, (m, way.uphill(m), [6, 8.5], 14, n, 'cheer', 'road'))
    for m, l in ((12960, 17), (13060, 16), (14060, 17)):
        sd = way.uphill(m)
        if way.rise(m, l if sd == 'right' else -l, 3.4)[0] < 2.6: yurt(S, api, m, sd, l, smoke=1)

    # the pass and the first pasture
    for dm, sd, l, k, sm in ((0, 'left', 23, 'sk_boz', 1), (20, 'left', 31, 'sk_boz', 0), (64, 'left', 22, 'sk_boz2', 1), (92, 'left', 30, 'sk_boz', 1), (-120, 'left', 24, 'sk_boz', 1)): yurt(S, api, 18230 + dm, sd, l, k, sm)
    it('ks_kilem', 18262, 'left', 14); it('ks_kazan', 18206, 'left', 13); people(S, (18250, 'left', [9, 13], 26, 8, 'mixed', 'road'), (18300, 'left', [10, 13], 8, 5, 'sit', 'around')); thing(S, api, 'sk_at', 18330, 'left', 15, clearM=5); thing(S, api, 'sk_dasturkon', 18300, 'left', 11.5, clearM=3)
    horses(S, 17850, 'left', 15, 9, 12, 2); horses(S, 18330, 'right', 22, 8, 14, 3); horses(S, 18760, 'right', 20, 7, 12)
    for m, sd, l, q in ((18560, 'left', 15, 1), (18930, 'right', 13, 0), (19230, 'left', 14, 2), (19480, 'right', 14, 3), (20280, 'left', 14, 1), (20500, 'right', 13, 0), (21420, 'left', 15, 3), (21640, 'right', 13, 2), (22760, 'left', 13, 0), (24640, 'right', 14, 1), (24820, 'left', 13, 2), (25180, 'right', 13, 3), (26120, 'right', 14, 0), (26420, 'left', 15, 1), (26660, 'right', 13, 2), (26900, 'left', 14, 3), (27420, 'right', 14, 1), (27600, 'right', 13, 0)): it(f'ks_kesek{q}', m, sd, l, rot=(q * 71 + m) % 360, up=-.8); it('ks_tash1', m + 11, sd, l + 3, rot=m % 360, up=-.35); it('ks_tash2', m - 13, sd, l + 5, rot=m % 170, up=-.4)
    it('ks_berkutchi', 18690, 'left', 11, scale=1.45, up=-.3)
    yurt(S, api, 19060, 'left', 26, smoke=1); yurt(S, api, 19074, 'left', 31, 'sk_boz2'); thing(S, api, 'sk_at', 19038, 'left', 17, clearM=5); thing(S, api, 'sk_kashaa', 19105, 'left', 30, clearM=9)

    # the flock: three files, one after the other, well ahead of the rider
    F = plan.FLOCK; sd = 'left'
    S['herdCrossing'] = [{'atM': F + d, 'from': sd, 'kind': ['sheep', 'sheep', 'sheepSuffolk'], 'count': 42, 'flock': True, 'fromLat': 14 + 3 * i, 'toLat': 11 + 2 * i, 'leadM': 160 - 16 * i, 'clearM': 45 - 4 * i, 'fileM': 58, 'slantM': 20, 'scale': 1.15} for i, d in enumerate((-20, -6, 8))]
    herd(S, F - 96, 'left', 18, ['sheep', 'sheepSuffolk'], 26, 15, flock=True); herd(S, F + 40, 'right', 22, ['sheep', 'goatBrown'], 22, 14, flock=True); herd(S, F - 44, 'left', 11, ['chabanGrey'], 1, 2, walk=0); herd(S, F + 22, 'right', 12, ['chabanBay'], 1, 2, walk=0); herd(S, F - 60, 'right', 9, ['mountainDog'], 2, 5, scale=1.25)

    # the great summer camp
    C = plan.CAMP[0]
    for dm, sd, l, a, smoke, rot in ((14, 'left', 22, 'sk_boz', 1, 0), (32, 'left', 28, 'sk_boz2', 0, 12), (74, 'left', 21, 'sk_boz', 1, -8), (150, 'left', 24, 'sk_boz', 0, 5), (170, 'left', 33, 'sk_boz', 1, 10), (238, 'left', 21, 'sk_boz2', 1, 0), (330, 'left', 23, 'sk_boz', 1, -10), (350, 'left', 34, 'sk_kerege', 0, 0),
                                  (46, 'right', 21, 'sk_boz', 1, 0), (64, 'right', 31, 'sk_boz', 0, 9), (120, 'right', 22, 'sk_boz', 1, -6), (206, 'right', 23, 'sk_boz2', 0, 8), (224, 'right', 34, 'sk_boz', 1, 0), (300, 'right', 21, 'sk_boz', 1, 6), (392, 'right', 24, 'sk_boz', 0, 0)): yurt(S, api, C + dm, sd, l, a, smoke, rot)
    it('ks_altybakan', C + 112, 'left', 17); it('ks_kilem', C + 196, 'left', 13, face='road'); it('ks_kilem', C + 268, 'right', 14); it('ks_kiyiz', C + 166, 'right', 12); it('ks_kazan', C + 84, 'right', 11.5); it('ks_kazan', C + 292, 'left', 12)
    [thing(S, api, a, C + dm, sd, l, clearM=q) for a, dm, sd, l, q in (('sk_at', 4, 'right', 13, 5), ('sk_dasturkon', 52, 'left', 11, 3), ('sk_dasturkon', 246, 'right', 11, 3), ('sk_bak', 96, 'right', 17, 3), ('sk_tezek', 210, 'left', 17, 3), ('sk_gaz', 372, 'left', 13, 4), ('sk_kashaa', 440, 'right', 28, 9), ('sk_at', 410, 'left', 15, 5), ('sk_ural', 340, 'right', 11, 2), ('sk_vagon', -50, 'left', 17, 5))]
    people(S, (C + 54, 'left', [9, 13], 8, 6, 'sit', 'around'), (C + 112, 'left', [10, 13], 14, 8, 'cheer', 'away'), (C + 128, 'right', [9, 12], 20, 7, 'mixed', 'road'), (C + 248, 'right', [9, 13], 9, 6, 'sit', 'around'), (C + 330, 'left', [9, 12], 18, 7, 'mixed', 'road'))
    for dm, sd, l, k, sm in ((104, 'left', 40, 'sk_boz', 1), (128, 'left', 47, 'sk_boz', 0), (208, 'left', 44, 'sk_boz', 0), (268, 'left', 40, 'sk_boz', 1), (292, 'left', 48, 'sk_boz2', 0), (312, 'left', 21, 'sk_boz', 0), (378, 'left', 42, 'sk_boz', 1), (20, 'right', 40, 'sk_boz', 0), (86, 'right', 44, 'sk_boz', 1), (146, 'right', 40, 'sk_boz', 0), (176, 'right', 24, 'sk_boz', 1), (258, 'right', 42, 'sk_boz', 1), (322, 'right', 38, 'sk_boz2', 0), (346, 'right', 23, 'sk_boz', 1)): yurt(S, api, C + dm, sd, l, k, sm)
    for dm, sd in ((20, 'right'), (150, 'left'), (236, 'left'), (308, 'right'), (366, 'left')): people(S, (C + dm, sd, [9, 15], 12, 5, 'mixed', 'around'))
    horses(S, C + 160, 'left', 32, 5, 9, walk=0); horses(S, C + 210, 'right', 32, 5, 9, 1, walk=0); herd(S, C + 362, 'left', 30, ['sheep', 'goatBrown', 'goatWhite'], 14, 8, flock=True)
    herd(S, C + 440, 'right', 27, ['goatBrown', 'goatWhite', 'sheep'], 12, 6); herd(S, C + 24, 'left', 12, ['collie'], 2, 5)
    it('sv_wimpel', C - 20, 'left', 8.5); it('sv_wimpel', C - 20, 'right', 8.5); it('sv_wimpel', C + 420, 'left', 8.5); it('sv_wimpel', C + 420, 'right', 8.5)

    # mares and foals, milking
    horses(S, 22200, 'left', 19, 16, 22); horses(S, 22130, 'right', 20, 10, 16, 3); it('ks_jele', 22330, 'left', 13); herd(S, 22330, 'left', 14.5, ['atChestnut', 'atBay'], 6, 7, scale=.62, walk=0); it('ks_saan', 22370, 'left', 12, rot=90); it('ks_saan', 22386, 'left', 16, rot=70); horses(S, 22380, 'left', 15, 6, 10, walk=0); yurt(S, api, 22460, 'left', 26, smoke=1); yurt(S, api, 22478, 'left', 33, 'sk_boz2')
    herd(S, 21840, 'right', 10.5, ['esekBoy'], 1, 1, walk=0, scale=1.35, faceDeg=round(way.head(21840) + 215) % 360)
    # the standing stones, along both sides
    for i in range(22): it(f'ks_balbal{i % 3}', 22680 + 21 * (i // 2), ('left', 'right')[i % 2], 9.5 + 1.3 * ((i * 5) % 4), rot=(i * 37) % 50 - 25, scale=round(1.45 + .16 * (i % 5), 2), up=-.15)
    # a family on the move: loaded camels and riders in one file, at a walk
    file_ = {'fromM': 21250, 'toM': 22080, 'side': 'left', 'kind': ['tooKoch', 'chabanChestnut', 'tooKoch', 'chabanGrey', 'tooKoch', 'atBay'], 'count': 11, 'lat': 8.8, 'wideM': 1.6, 'longM': 52, 'fileM': 5.2, 'gait': 0, 'leadM': 10, 'awayM': 60, 'dust': '#c9b48a', 'scale': 1.14, 'stays': True}
    # loose horses that run along a little way
    S['herdRun'] = [{'fromM': 24560 + 6 * i, 'toM': 25060, 'side': 'left', 'lat': 10 + 3 * i, 'outLat': 60, 'kind': k, 'count': n, 'leadM': 16 + 5 * i, 'spreadM': 13, 'scale': 1.16} for i, (k, n) in enumerate((('atBay', 8), ('atChestnut', 6), ('atGrey', 4)))]
    # tors: rock in the open grass, as high as a house
    for m, sd, l, k, z in ((21330, 'right', 17, 0, 1.7), (21352, 'right', 22, 2, 1.8), (22020, 'right', 17, 1, 1.5), (24480, 'left', 18, 2, 1.7), (24500, 'left', 23, 1, 1.6), (25235, 'left', 16, 0, 1.6), (26230, 'right', 17, 2, 2.0), (26252, 'right', 21, 1, 2.0), (26276, 'right', 17, 3, 1.6), (26790, 'left', 17, 2, 1.7), (26812, 'left', 21, 0, 1.6), (27480, 'right', 17, 1, 1.8), (27890, 'right', 17, 2, 1.6), (6960, 'left', 15, 3, 1.4), (17960, 'right', 16, 2, 1.7), (18270, 'right', 16, 0, 1.6), (19620, 'right', 16, 1, 1.7), (20060, 'right', 17, 2, 1.6), (20340, 'left', 17, 0, 1.7), (23370, 'left', 16, 2, 1.7), (23760, 'left', 17, 0, 1.8), (24140, 'left', 16, 3, 1.7), (25110, 'left', 17, 2, 1.7), (25620, 'right', 17, 1, 1.8), (25960, 'right', 17, 0, 1.6), (30160, 'right', 17, 2, 1.7)): it(f'ks_kesek{k}', m, sd, l, rot=(m * 13) % 360, scale=z, up=-1.0)
    # herds near the road, never far apart
    for i, (m, sd, n) in enumerate(((18480, 'left', 9), (19360, 'left', 8), (20420, 'left', 10), (21480, 'right', 10), (21960, 'right', 9), (22620, 'right', 10), (23160, 'left', 9), (23560, 'left', 12), (23980, 'left', 10), (25280, 'left', 9), (26060, 'right', 11), (26380, 'left', 9), (27040, 'left', 12), (27380, 'left', 10), (28220, 'right', 9))):
        if i % 3 != 2: horses(S, m, sd, 14, n, 13, (0, 2, 0, 3)[i % 4])
        else: herd(S, m, sd, 13, ['sheep', 'sheepSuffolk', 'goatBrown'], 16, 11, flock=True)

    # the gallop
    # a small camp between the foals and the stones; riders waiting below the pass
    for m, sd, l, k, sm in ((22556, 'right', 21, 'sk_boz', 1), (22574, 'right', 28, 'sk_boz', 0), (22592, 'right', 20, 'sk_boz2', 1)): yurt(S, api, m, sd, l, k, sm)
    it('ks_kilem', 22616, 'right', 13); it('ks_kazan', 22540, 'right', 12); people(S, (22566, 'right', [9, 12], 14, 6, 'mixed', 'road'))
    herd(S, 17900, 'right', 13, ['chabanDun', 'chabanBay', 'chabanBlack'], 5, 7, walk=0); yurt(S, api, 18020, 'right', 21, smoke=1); thing(S, api, 'sk_at', 18046, 'right', 14, clearM=5)
    a, b = plan.GALLOP; K = ['chabanGrey', 'chabanBay', 'chabanDun', 'chabanBlack', 'chabanChestnut']; run = {'toM': b, 'side': 'right', 'wideM': 3, 'awayM': 170, 'dust': '#c9b48a', 'scale': 1.18, 'stays': True}
    S['stampede'] = [file_] + [{'fromM': a + 8 * i, 'kind': K[i:] + K[:i], 'count': 4, 'lat': 8.2 + 2.6 * i, 'longM': 34 + 3 * i, 'leadM': 12 + (i * 3) % 7, **run} for i in range(5)]
    horses(S, 24260, 'left', 26, 12, 22)

    # the tarn: cranes, reeds' stones, horses drinking
    m, r = plan.POND[:2]; it('ks_turna', m - 95, 'left', 46, rot=20); it('ks_turna', m - 30, 'left', 47, rot=-60); horses(S, m + 95, 'left', 42, 9, 14, 2, walk=0); horses(S, 25420, 'right', 18, 18, 24, 4); horses(S, 25020, 'left', 18, 12, 18, 3); horses(S, 21560, 'left', 18, 12, 18, 3); herd(S, 26560, 'left', 22, ['sheep', 'sheepSuffolk'], 24, 15, flock=True); herd(S, 26590, 'left', 13, ['chabanDun'], 1, 1, walk=0)
    [it(f'ks_tash{i % 3}', m - 120 + 21 * i, 'left', 55 + 4 * (i % 3), rot=47 * i, scale=1.3) for i in range(12)]
    yurt(S, api, 27160, 'right', 24, smoke=1); yurt(S, api, 27178, 'right', 30); yurt(S, api, 27196, 'right', 23, 'sk_boz2'); thing(S, api, 'sk_at', 27138, 'right', 15, clearM=5); it('ks_kilem', 27214, 'right', 14)
