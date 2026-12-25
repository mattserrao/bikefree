"""Who is about: a band concert in the park, families on the lawns, swimmers, riders, cows and horses; the old mail boat that keeps the rider company between racing sails; at the finish fires round the shore and fireworks over the lake."""
from . import LAKE, shore, way
from .layout import VIEW
from .village import kit

LOOK = {'jackets': 0, 'sleeves': .15, 'skirts': .3, 'caps': .35, 'packs': .05, 'kids': .2, 'shirts': ['#f4f0e4', '#c8433a', '#3f78b0', '#e6bd55', '#6d9a72', '#e2a3a8', '#24405e', '#8fb8d0'], 'pants': ['#3f5878', '#d8cdb0', '#54657a', '#c9b48a']}


def folk(m, side, lat, n, pose='mixed', along=5, **o): return {'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'look': LOOK, **o}


def apply(S, api):
    END, FIN = api['END'], api['FIN']; W = way(); at = W.at
    S['roadsidePeople'] = [folk(142, 'right', [9.2, 11.2], 14, 'talk', along=16, face='away', kids=.3), folk(262, 'right', [8.0, 9.6], 7, 'talk', along=5, face='away', kids=.4), folk(60, 'right', [12, 22], 8, 'sit', along=22, face='away'), folk(205, 'right', [9.5, 13], 6, 'mixed', along=14, face='away'), folk(108, 'left', [9.4, 10.6], 7, 'cheer', along=20),
                           *[folk(m, 'left', [5.6, 7.4], 4, 'talk', along=8, face='around') for m in (238, 262, 291, 322, 352, 384, 412)], *[folk(m, 'right', [5.6, 7.4], 4, 'talk', along=8, face='around') for m in (330, 398, 424)], folk(505, 'right', [11, 16], 7, 'sit', along=24, face='away'),
                           folk(690, 'left', [6.6, 7.4], 3, 'cheer', along=6), folk(1010, 'left', [6.6, 7.4], 3, 'cheer', along=6), folk(1290, 'left', [6.6, 7.4], 3, 'cheer', along=6), folk(1912, 'left', [7.0, 7.8], 4, 'cheer', along=7), folk(2576, 'left', [7.0, 7.8], 4, 'cheer', along=7), folk(3662, 'left', [7.0, 7.8], 3, along=6),
                           folk(4644, 'left', [6.6, 7.4], 5, 'cheer', along=9, kids=.5), folk(5154, 'right', [6.6, 7.4], 5, 'cheer', along=9, kids=.4), folk(5430, 'right', [10, 14], 6, 'sit', along=20, face='away'), folk(5640, 'right', [11, 15], 5, 'sit', along=14, face='away'), folk(5783, 'right', [6.6, 7.4], 5, 'cheer', along=8, kids=.4), folk(6172, 'right', [6.6, 7.4], 3, 'cheer', along=6),
                           folk(7058, 'left', [8.2, 11], 9, 'talk', along=16, face='around', kids=0), folk(7105, 'left', [6.8, 7.6], 4, 'cheer', along=8), folk(8346, 'left', [7.0, 8.0], 3, along=6), folk(9306, 'left', [6.8, 7.6], 3, 'cheer', along=6), folk(9785, 'right', [6.0, 6.9], 5, along=10, kids=.3),
                           folk(10946, 'left', [7.0, 7.8], 4, 'cheer', along=8, kids=.4), folk(11290, 'right', [6.8, 8.2], 5, 'talk', along=8, face='around'), folk(12100, 'right', [7.0, 7.8], 4, along=8), folk(13224, 'left', [6.4, 7.2], 6, 'cheer', along=12), folk(13258, 'right', [8.4, 10], 7, 'talk', along=12, face='around'), folk(13150, 'right', [6.2, 6.9], 4, along=8),
                           folk(16990, 'right', [6.8, 8.4], 6, 'talk', along=10, face='around', kids=.4), folk(17182, 'right', [6.8, 7.6], 3, along=6), folk(17760, 'right', [6.6, 7.6], 5, 'mixed', along=9, kids=.4), folk(18918, 'left', [7.4, 10], 7, 'talk', along=12, face='around'), folk(20244, 'left', [7.0, 7.8], 4, 'cheer', along=8, kids=.4)]
    cow = ['holstein', 'holstein', 'jersey', 'brownSwiss']; horse = ['horseChestnut', 'horseBay', 'horseGrey']
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': s, 'walk': .15, 'scale': 1.1} for m, sd, l, k, n, s in ((3480, 'left', 22, horse, 5, 12), (3950, 'right', 24, horse, 6, 14), (4260, 'left', 20, horse, 3, 9), (10480, 'left', 22, cow, 9, 18), (11120, 'right', 22, cow, 10, 20), (11900, 'left', 20, cow, 8, 16), (12300, 'left', 24, ['jersey'], 7, 15), (13960, 'left', 22, ['sheep', 'sheepSuffolk'], 12, 14), (14620, 'left', 24, cow, 8, 18), (15300, 'right', 26, ['brownSwiss', 'jersey'], 7, 16), (20420, 'left', 22, cow, 9, 18), (150, 'right', 25, ['goose', 'gooseGrey'], 6, 6), (5560, 'right', 17, ['goose', 'gooseGrey'], 7, 6))]
    S['noHerds'] = True; S['life'] = {'kit': 'wildlife', 'name': 'Skaneateles Lake', 'ravens': 0, 'eagles': 2, 'moments': [], 'cows': []}
    # the mail boat and the evening race
    fleet = lambda m, r, n, len_, head, **o: {'lat': at(m, r)[0], 'lon': at(m, r)[1], 'count': n, 'longM': len_, 'headDeg': head, **o}
    S['kits'] = [k for k in S['kits'] if 'fingerlakes' not in k] + ['models/skaneateles/boats.json']
    S['lakeFleet'] = {'waterM': LAKE, 'pace': [{'asset': 'sk_mailboat', 'fromM': 4560, 'toM': 6620, 'side': 'right', 'lat': 185, 'clearM': 52, 'shore': [int(shore(m)) for m in range(4500, 6701, 50)], 'shoreFromM': 4500, 'shoreStepM': 50, 'leadM': 46, 'scale': 1.5}],
                      'sails': [fleet(60, 330, 9, 620, 100, assets=['sk_sloopa', 'sk_sloopb', 'sk_sloopc', 'sk_sloopd'], scale=1.7), fleet(2500, 620, 10, 900, 158, assets=['sk_sloopb', 'sk_sloopa', 'sk_sloopc', 'sk_sloopd'], scale=2), fleet(5700, 390, 12, 900, 160, assets=['sk_sloopc', 'sk_sloopb', 'sk_sloopa', 'sk_sloopd'], scale=1.8), fleet(8200, 520, 9, 800, 152, assets=['sk_sloopa', 'sk_sloopc', 'sk_sloopb', 'sk_sloopd'], scale=1.9)]}
    import json, math, os
    fires = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fires.json'))); S['shoreFires'] = {'points': fires, 'waterM': LAKE, 'fromM': 19700, 'fullM': 20700, 'sizeM': 6, 'farK': .0065, 'smokeM': 52, 'smoke': .26, 'windDeg': 250}
    e = at(END - 2); raft = lambda b, d: [round(e[0] + d * math.cos(math.radians(b)) / 111195, 6), round(e[1] + d * math.sin(math.radians(b)) / 111195 / math.cos(math.radians(e[0])), 6), LAKE + 1]
    S['fireworks'] = {'atM': END - 40, 'side': 'right', 'lat': 300, 'seconds': 32, 'from': [raft(b, d) for b, d in ((306, 1900), (312, 2100), (318, 1950), (324, 2150), (330, 2000))], 'high': [230, 420], 'sizeK': 8.5, 'salvo': 2, 'sparkK': 2.2, 'waterM': LAKE}
    # race day: the village, the overlook, the top of Nunnery Road, the finish
    C = api['crowd']; S['raceDay']['crowd'] = [q for q in api['race']([C(0, 206, .45, 2, .85, 'Skaneateles'), C(10252, 10350, .6, 2, .9, 'The top of Nunnery Road'), C(FIN - 250, END, 1.0, 3, .95, 'Bacon Hill')])['crowd']]; S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 60}, {'fromM': END - 320, 'toM': END}]; S['raceDay'].update(bankM=.7, camps=[])
    S['finishView'].update(bearingDeg=319, side='right', liftM=17, pushM=14, pitchDeg=1, clearM=300)
    pier, inn = at(66, shore(66) + 40), at(112, -23); far = at(20600, 1700)
    S['sights'] = [{'name': 'The long pier', 'lat': pier[0], 'lon': pier[1], 'heightM': 9, 'wideM': 72, 'minDeg': 3, 'footM': LAKE}, {'name': 'The inn by the lake', 'lat': inn[0], 'lon': inn[1], 'heightM': 19, 'wideM': 31, 'minDeg': 4}, {'name': 'Skaneateles Lake', 'lat': 42.8650, 'lon': -76.3900, 'topM': 400, 'wideM': 3000, 'minDeg': 1}]
    S['boards'] = [{**b, 'front': True} for b in api['boards'](('info', 300, 'Finger Lakes Evening Classic', (f'Bacon Hill {END / 1000:.1f} km',)), ('info', 1500, 'East Lake Road', ('Lake shore',)), ('info', 6620, 'Lakeside Vineyard', ('Tasting barn 400 m',)), ('info', 9560, 'Nunnery Road', ('Summit 800 m',)), ('town', 13080, 'Borodino', ()), ('info', VIEW - 160, 'Lake view', ('150 m',)), ('info', 16430, 'Ridge Orchard', ('Pick your own',)), ('info', 18900, 'Sugarhouse', ('Maple syrup',)), ('info', 19680, 'Bacon Hill', (f'Finish {(END - 19680) / 1000:.1f} km',)))]
    keep = lambda p: not (str(p.get('asset', '')).startswith(('sk_', 'mv_'))); S['place'] = [p for p in S['place'] if keep(p) and not str(p.get('asset', '')).startswith('vx_')]
    S['place'] += api['parked']([(236, 'right'), (292, 'right'), (300, 'right'), (3650, 'left'), (7040, 'left'), (7110, 'left'), (8362, 'left'), (10952, 'left'), (VIEW - 14, 'right'), (VIEW + 4, 'right'), (16975, 'right'), (18950, 'left')])
