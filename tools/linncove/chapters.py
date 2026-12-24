"""What stands along the way, chapter by chapter: overlooks and stone walls, the village at the crossing, the manor's meadows, the lake and its dam, a cabin, the rocks and boardwalk of Rough Ridge."""
import random
from . import US321, CONE, MANOR, US221, SIMS, POND, DAM, BOATS, BOONE, GREEN, PILOT, WILSON, BOULDER, ROUGH, RIDGE, CREEK, YONA, LINN

STONES = ['#6f6a60', '#7d776b', '#5f5b53', '#878073', '#67625a']


def run(put, asset, a, b, side, lat, step, wave=0, gap=0, seed=1, **o):      # pieces that meet, along x, facing the road
    import math
    R = random.Random(seed + a); n = int((b - a) / step); return [put(asset, round(a + step * (k + .5), 2), side, round(lat + wave * math.sin((a + step * k) / 34), 2), facing='along', rot=90, unlessBuilt=2, **o) for k in range(n) if R.random() >= gap]


def afloat(asset, m, right, turn, scale):      # on Price Lake's water, 1,031.3 m
    from .way import Way
    w = Way(); la, lo = w.at(m, right); return {'asset': asset, 'lat': la, 'lon': lo, 'pinned': True, 'rot': turn, 'scale': scale, 'yAbs': 1031.22, 'clearM': 1, 'keep': True}


def apply(S, api):
    put, END, FIN, BR, R = (api[k] for k in ('put', 'END', 'FIN', 'BR', 'R')); P = S['place']
    fence = lambda *a, **o: P.extend(run(put, 'lc_worm', *a, 7.2, **o)); white = lambda *a, **o: P.extend(run(put, 'lc_pastrail', *a, 6.0, **o))
    wall = lambda a, b, side, **o: S['mountainRoad']['guardwalls'].append({'fromM': a, 'toM': b, 'dropM': -99, 'openingM': .02, 'stones': STONES, 'gaps': [{'fromM': a - 9, 'toM': b + 9, 'side': 1 if side == 'left' else -1}], **o}) if side != 'both' else S['mountainRoad']['guardwalls'].append({'fromM': a, 'toM': b, 'dropM': -99, 'openingM': .02, 'stones': STONES, **o})
    look = lambda m, side, w=9, l=54: S['lookouts'].append({'atM': m, 'side': 'inland' if side == 'left' else 'sea', 'widthM': w, 'lengthM': l, 'style': 'asphalt'})
    S['kits'] += ['models/linncove/linncove.json', 'models/vehicles/style.json']; S['homes']['kit'] = [f'models/homes/homes-{k}.json' for k in ('ne', 'yd', 'fm')]
    # 1 Thunder Hill
    look(250, 'left', 10, 70); fence(330, 700, 'left', 8.4, wave=.5); fence(130, 520, 'right', 8.0, wave=.4); fence(1180, 1680, 'left', 8.6, wave=.5)
    P.append(put('lc_wornrockb', 760, 'right', 13, clearM=5)); P.append(put('lc_wornrockc', 1010, 'left', 9, clearM=3))
    # 2 the crossing and the village's edge
    wall(US321[0] - 26, US321[1] + 26, 'both'); S['homes']['place'] = [{'asset': a, 'atM': m, 'side': sd, 'offM': o, 'turn': t} for a, m, sd, o, t in (      # Blowing Rock's main street, shoulder to shoulder round a small green
        ('ne_farmhouse', 2822, 'left', 11, 0), ('ne_colonial', 2852, 'left', 10, 0), ('ne_store', 2880, 'left', 9, 0), ('ne_victorian', 2908, 'left', 10, 0), ('ne_church', 2946, 'left', 15, 0), ('ne_colonial', 2982, 'left', 10, 0), ('ne_store', 3010, 'left', 9, 0), ('ne_capecod', 3038, 'left', 10, 0), ('ne_victorian', 3066, 'left', 10, 0),
        ('ne_capecod', 2866, 'right', 11, 0), ('ne_victorian', 2894, 'right', 10, 0), ('ne_store', 2921, 'right', 9, 0), ('ne_colonial', 2993, 'right', 10, 0), ('ne_store', 3021, 'right', 9, 0), ('ne_farmhouse', 3050, 'right', 10, 0), ('ne_capecod', 3080, 'right', 11, 0))]
    P += [put('lc_gazebo', 2957, 'right', 14.5, clearM=6, keep=True, scale=1.15), put('lc_haywagon', 2940, 'right', 9.4, rot=8, clearM=3, keep=True)]
    white(3420, 3900, 'left', 8.4); fence(3500, 4180, 'right', 8.6, wave=.5)
    # 3 the manor's meadows
    look(CONE, 'left', 9, 56); white(4420, 4860, 'left', 9); white(4990, 6060, 'left', 9.5); white(5060, 5230, 'right', 9); white(5660, 6060, 'right', 9)
    P.append(put('lc_manor', 5830, 'left', 74, rot=-46, scale=1.7, clearM=48, keep=True)); P.append(put('lc_barn', 5150, 'right', 36, rot=38, clearM=16, keep=True)); P.append(put('lc_beartree', 5243, 'right', 11, overRoad=True, clearM=8, scale=1.55, keep=True, rot=24)); P += [put('lc_baskets', m, 'right', l, rot=o, clearM=2, keep=True) for m, l, o in ((5345, 11.4, 20), (5520, 12, -30), (5610, 11.2, 60))]
    S['herdSpots'] = [{'atM': 5480, 'side': 'left', 'lat': 21, 'kind': ['horseChestnut', 'horseBay', 'horseGrey'], 'count': 6, 'spreadM': 9, 'walk': .2, 'scale': 1.15}, {'atM': 4640, 'side': 'left', 'lat': 22, 'kind': ['holstein', 'jersey', 'brownSwiss'], 'count': 9, 'spreadM': 20, 'walk': .15}, {'atM': 7300, 'side': 'left', 'lat': 15, 'kind': ['muleDeer', 'muleDeerBuck'], 'count': 4, 'spreadM': 7, 'walk': 0},
                      {'atM': 14650, 'side': 'right', 'lat': 14, 'kind': ['muleDeerBuck', 'muleDeer'], 'count': 3, 'spreadM': 6, 'walk': 0}, {'atM': POND, 'side': 'left', 'lat': 24, 'kind': ['gooseGrey', 'goose'], 'count': 9, 'spreadM': 9, 'walk': .3}, {'atM': 1420, 'side': 'left', 'lat': 18, 'kind': ['brownSwiss', 'jersey'], 'count': 7, 'spreadM': 15, 'walk': .15}]
    P.append(put('lc_chapel', 7690, 'left', 24, rot=-34, clearM=12, keep=True, scale=1.15))
    # 3b a hill farm in the open at km 6.7: a tobacco barn, pumpkins in rows, a wagon
    P.append(put('lc_tobacco', 6770, 'left', 36, rot=-38, clearM=20, keep=True, scale=1.25)); P.append(put('lc_haywagon', 6722, 'left', 12.5, rot=-20, clearM=5, keep=True, scale=1.25)); fence(6860, 6960, 'left', 8.2)
    P += [put('lc_pumpkins', 6610 + k * 9.2, 'left', l, facing='along', rot=90, clearM=2, keep=True, scale=1.15) for l, a, b in ((12.2, 0, 10), (16.6, 0, 14), (21, 0, 14), (25.4, 1, 13)) for k in range(a, b) if not (l < 14 and k > 9)]
    wall(US221[0] - 16, US221[1] + 16, 'right'); wall(US221[0] - 5, US221[1] + 5, 'left')
    # 4 Price Lake
    wall(SIMS[0] - 18, SIMS[1] + 18, 'both'); wall(8660, 8790, 'left'); wall(8500, 8596, 'left'); P.append(put('lc_mill', 8632, 'left', 23, rot=-24, clearM=16, keep=True, scale=1.15)); wall(9965, 10130, 'both'); fence(10700, 10860, 'left', 7.6, wave=.3); fence(9200, 9860, 'right', 8.6, wave=.5)
    P += [{'asset': 'lc_canoe', 'lat': 36.138411, 'lon': -81.735212, 'pinned': True, 'rot': 150, 'scale': 3, 'yAbs': 1031.22, 'clearM': 1, 'keep': True}, afloat('lc_canoeb', 10560, -120, -20, 1.2), afloat('lc_canoeb', 10770, -88, 100, 1.2)]
    P.append(afloat('lc_dock', BOATS - 20, -37, 60, 1.25)); look(BOATS + 40, 'left', 8, 44)
    # 5 the forest climb
    fence(11200, 11640, 'right', 8.0, wave=.4); fence(12470, 12900, 'left', 8.0, wave=.4); P += [put(a, 12400, 'left', 12.5, clearM=9, keep=True) for a in ('lc_wornrockf', 'lc_veil')]; wall(BOONE[0] - 16, BOONE[1] + 16, 'both'); P.append(put('lc_cabin', 13560, 'right', 17, rot=30, clearM=24, keep=True, scale=1.15)); fence(13380, 13500, 'right', 8.2); fence(13800, 14300, 'right', 8.2, wave=.4)
    P += [put('lc_haywagon', 13628, 'right', 11.5, rot=20, clearM=4, keep=True, scale=1.2), put('lc_tobacco', 13716, 'right', 27, rot=34, clearM=16, keep=True, scale=1.15), put('lc_baskets', 13462, 'right', 12, clearM=2, keep=True)] + [put('lc_pumpkins', 13650 + k * 9.2, 'right', l, facing='along', rot=90, clearM=2, keep=True) for l in (13, 18) for k in range(5)]; fence(14900, 15560, 'left', 8.2, wave=.4)
    P.append(put('lc_band', 13535, 'right', 9.6, rot=28, clearM=7, keep=True, scale=1.15))
    wall(15590, 15690, 'both'); wall(16232, 16380, 'both')
    # 6 the long views
    look(GREEN, 'left', 9, 60); look(PILOT, 'left', 8, 46); look(WILSON, 'left', 9, 56); look(BOULDER, 'left', 8, 44)
    for a, b in ((16430, 16560), (16640, 16900), (17240, 17620), (18540, 18755), (18820, 19020), (19300, 19420), (19492, 19655), (19716, 19990)): wall(a, b, 'left')
    B = ('lc_wornrocka', 'lc_wornrockb', 'lc_wornrockc')
    P += [put(B[k % 3], m, sd, l, rot=(k * 77) % 360 - 180, clearM=4, scale=s, keep=True) for k, (m, sd, l, s) in enumerate(((16080, 'right', 12, .9), (16740, 'right', 12, 1), (17120, 'right', 13, .9), (17900, 'right', 12, 1), (18380, 'right', 12, .8), (18700, 'right', 13, 1.1), (19180, 'right', 12, .9), (19600, 'right', 12, 1), (19830, 'right', 12, .9)))]
    P.append(put('lc_firetower', 18235, 'right', 25, clearM=8, keep=True)); P += [put('lc_firs', 1306 + q * 9.1, 'right', l, facing='along', rot=90, clearM=1, keep=True, scale=1.05) for l in (10.4, 13.6, 16.8, 20, 23.2) for q in range(24)] + [put('vx_pickup', 1262, 'right', 9.5, facing='along', clearM=2, keep=True), put('lc_haywagon', 1284, 'right', 11, rot=12, clearM=3, keep=True)]
    for a, b in ((20033, 20038), (20132, 20144), (20286, 20293), (20438, 20450), (21094, 21105), (21231, 21243), (21880, 21887), (22024, 22034), (22126, 22133), (22294, 22306), (22892, 22899)): wall(a, b, 'right')      # stone ends to the bridge rails
    # 7 Rough Ridge
    look(ROUGH, 'right', 9, 50); look(CREEK[0] - 40, 'left', 8, 36); look(YONA, 'left', 9, 50)
    for a, b in ((20139, 20288), (20441, 21108), (21228, 21890), (22021, 22078), (22118, 22136), (22291, 22582), (22638, 22902)): wall(a, b, 'left')
    P += run(put, 'lc_boardwalk', 20716, 20842, 'right', 14.5, 6.0, keep=True, clearM=2, y=.9)
    P += [put(B[k % 3], m, sd, l, rot=(k * 77) % 360 - 180, clearM=4, scale=s, keep=True) for k, (m, sd, l, s) in enumerate(((20130, 'right', 11, 1.1), (20320, 'right', 12, 1), (20560, 'right', 12, 1.2), (20868, 'right', 12, 1.1), (20960, 'right', 11, 1.2), (21060, 'right', 12, 1.2), (21470, 'right', 11, 1.2), (21560, 'right', 12, 1), (21700, 'right', 11, 1.2), (21840, 'right', 12, 1), (22050, 'right', 11, 1.1), (22330, 'right', 12, 1.2), (22480, 'right', 11, 1), (22660, 'right', 12, 1.3), (22780, 'right', 11, 1.1), (22860, 'right', 12, 1.4), (23330, 'right', 12, 1.3), (23440, 'right', 12, 1.1)))]
    # 8 past the viaduct
    wall(23300, 23432, 'left')
    S['boards'] = [{**b, 'front': True} for b in (
        BR.info(120, 'Thunder Hill', 'Elevation 3,795 ft', side='right'), BR.info(1180, 'Blue Ridge Classic', 'Linn Cove 14 mi'), BR.info(1235, 'Fir farm', 'Choose and cut'), BR.info(2310, 'Blowing Rock', 'US 321'), BR.info(4870, 'Moses Cone', 'Memorial meadows'), BR.info(7880, 'Sims Creek', 'Elevation 3,570 ft'), BR.info(9900, 'Price Lake'), BR.info(BOATS - 90, 'Boat dock'),
        BR.info(13090, 'Boone Fork'), BR.info(GREEN - 60, 'Green Mountain', 'Elevation 4,134 ft'), BR.info(PILOT - 50, 'Pilot Ridge', 'Elevation 4,380 ft'), BR.info(WILSON - 60, 'Wilson Creek Valley', 'Elevation 4,356 ft'), BR.info(ROUGH - 60, 'Rough Ridge', 'Elevation 4,293 ft'), BR.info(YONA - 60, 'Yonahlossee', 'Elevation 4,412 ft'), BR.info(LINN[0] - 70, 'Linn Cove Viaduct', '1,243 ft long'))]
