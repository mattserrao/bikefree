"""What moves: penguins that cross the road, baboons along the sea wall, ostriches that race the rider, a ghost ship out of the fog; grazing herds, the people of the day."""
import math
from . import plan as P, way as W


GRAZE = [(m, sd, l, k, n, sp, z) for m, sd, l, k, n, sp, z in ((10560, 'right', 13, 'springbok', 6, 6, 1.15), (13290, 'left', 13.5, 'bontebok', 8, 6.5, 1.2), (14020, 'right', 14, 'plainszebra', 6, 7, 1.15), (14830, 'right', 13, 'bontebok', 6, 6, 1.2), (15590, 'left', 13, 'ostrich', 5, 5.5, 1.25), (16585, 'left', 14, 'springbok', 9, 7, 1.15), (17860, 'left', 14, 'bontebok', 9, 7, 1.2), (19700, 'right', 13.5, 'plainszebra', 7, 7, 1.15), (20800, 'right', 13, 'ostrich', 6, 6.5, 1.25), (21330, 'left', 13.5, 'bontebok', 8, 6.5, 1.2), (22120, 'right', 13, 'springbok', 8, 6.5, 1.15), (23690, 'left', 10.5, 'chacma', 5, 4, 1.35), (10870, 'right', 13, 'bontebok', 7, 6.5, 1.2), (12200, 'left', 13, 'plainszebra', 6, 6.5, 1.15), (20350, 'right', 13, 'bontebok', 7, 6.5, 1.2))]


def off(m, bearing, d): x, y = W.pos(m); return W.ll7(x + math.sin(math.radians(bearing)) * d, y + math.cos(math.radians(bearing)) * d)


def apply(S, api):
    END, FIN, t, R = api['END'], api['FIN'], api['tool'], api['R']; S['noHerds'] = True
    herd = lambda m, sd, l, k, n, sp, **o: {'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': sp, **o}
    # ---- the colony, then grazers of the heath, near the road
    S['herdSpots'] = []
    for i, m in enumerate(range(2478, 3130, 21)):      # (nobody can miss them: a group every twenty metres on the sea side, every third one across the road)
        if 2664 < m < 2708: continue
        S['herdSpots'].append(herd(m, 'left', (7.6, 8.8, 7.2)[i % 3], 'capepenguin', (13, 17, 11, 15)[i % 4], (5.6, 6.2, 5)[i % 3], scale=(1.12, 1.0, 1.2)[i % 3], faceDeg=round(W.head(m) + (120, 165, 205, 80)[i % 4]) % 360))
        if i % 2: S['herdSpots'].append(herd(m + 8, 'right', 8.2, 'capepenguin', 13, 5.4, scale=1.1, faceDeg=round(W.head(m) + 215) % 360))
    S['herdSpots'] += [herd(m, 'left', l, 'capepenguin', n, 14, scale=1.15, flock=True) for m, l, n in ((2530, 47, 24), (2650, 47, 26), (2800, 49, 28), (2925, 49, 24), (3040, 48, 24))]
    S['herdSpots'] += [herd(m, sd, l, k, n, sp, scale=z) for m, sd, l, k, n, sp, z in GRAZE]
    S['herdCrossing'] = [{'atM': m, 'from': f, 'kind': 'capepenguin', 'count': n, 'fromLat': 8.5, 'toLat': 14, 'leadM': 105, 'clearM': 26, 'fileM': 9, 'slantM': 2, 'scale': 1.1} for m, f, n in ((2575, 'left', 9), (2776, 'right', 11), (2972, 'left', 12))]
    S['roadKit']['bare'] = [[m, l if sd == 'right' else -l, sp + 2.5] for m, sd, l, k, n, sp, z in GRAZE]      # (a trodden clearing under each herd, so that nothing hides it)
    # ---- the set pieces
    a, b = P.WALL; S['stampede'] = [{'fromM': a, 'toM': b, 'side': 'left', 'kind': ['chacma', 'chacma', 'chacmaYoung'], 'count': 11, 'lat': 4.62, 'wideM': .25, 'fileM': 2.9, 'looseM': 2.2, 'longM': 35, 'leadM': 7, 'awayM': 26, 'dust': False, 'scale': 1.4, 'stays': True, 'gait': .8, 'onM': .57, 'smooth': True},
                                {'fromM': P.RACE[0], 'toM': P.RACE[1], 'side': 'right', 'kind': ['ostrich'], 'count': 20, 'lat': 7.4, 'wideM': 9, 'longM': 26, 'leadM': 6, 'awayM': 110, 'dust': False, 'scale': 1.4, 'stays': True, 'smooth': True}]
    for m, k, r in ((9368, 0, 15), (9371, 2, -20), (9376, 1, 40), (9382, 0, -35)): t.it(f'bobbejaan{k}', m, 'right', 7.0 + .5 * k, rot=r, scale=1.35)
    for m, k in ((9012, 0), (9016, 2), (9745, 1), (12604, 0), (24180, 2)): t.it(f'bobbejaan{k}', m, 'left' if m < 24000 else 'right', 4.62, y=round(W.ele(m) + (.57 if m < 12000 or m > 22000 else .0), 2), rot=180 if m < 9500 else 0, scale=1.35, foot=False)
    for m in (9165, 9235, 9310, 9455, 9530, 9612):      # (others sit in the grass opposite and look at who comes)
        for j, (d, l, r) in enumerate(((0, 6.6, 150), (2.6, 7.4, 200), (5.4, 6.8, 120))): t.it(f'bobbejaan{(j + m) % 3}', m + d, 'right', l, rot=r, scale=1.4)
    q = 22750; way = ((22480, 214, 860), (22690, 204, 760), (22800, 193, 690), (22950, 179, 650), (23080, 167, 720), (23220, 157, 900))
    S['phantomShip'] = {'asset': 'kp_spook', 'path': [[m, *off(q, h, d)] for m, h, d in way], 'keys': [[22600, 0], [22690, .2], [22745, 1], [22985, 1], [23080, 0]], 'scale': 3.7, 'glow': 2.1, 'fog': {'banks': [[*off(q, 212, 850), 560, 135], [*off(q, 157, 850), 520, 130], [*off(q, 184, 1150), 900, 75]], 'count': 230, 'skirtM': 230}}
    # ---- people: a crowd at the start, the cove, the pass, the farm and the line; a few by themselves
    C = S['raceDay']['crowd']; base = {**C[-1]}; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    S['raceDay']['crowd'] = [mk(0, 158, .7, 2, .8, 'Simon’s Town'), mk(12590, 12670, .6, 1, .9, 'Smitswinkel'), mk(FIN - 260, FIN - 122, .9, 2, .94, 'Cape Point'), mk(FIN - 120, END, 1.3, 3, .97, 'Finish')]; S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 158}, {'fromM': 12590, 'toM': 12670}, {'fromM': FIN - 260, 'toM': END}]; S['raceDay']['settle'] = True; S['raceDay'].pop('settle')
    for m, s, l, n, al, pose, face in ((2686, 'left', [6.6, 7.6], 9, 30, 'photo', 'away'), (2560, 'right', [5.2, 6.4], 4, 6, 'photo', 'road'), (9345, 'right', [7, 9.5], 5, 9, 'photo', 'road'), (11768, 'right', [7, 9], 5, 6, 'cheer', 'road'), (12566, 'left', [6, 8.5], 6, 9, 'photo', 'away'), (14486, 'left', [7, 9], 4, 5, 'talk', 'around'), (16040, 'right', [8, 10], 5, 6, 'photo', 'away'), (18712, 'right', [7, 10], 7, 12, 'cheer', 'road'), (20196, 'right', [9, 12], 5, 7, 'talk', 'around'), (21740, 'right', [6.6, 8.4], 5, 8, 'photo', 'away'), (22610, 'right', [6, 8.4], 7, 10, 'photo', 'away')): t.folk(m, s, l, n, al, pose, face)
    for m, s in ((12560, 'left'), (14494, 'left'), (18760, 'right'), (22600, 'right')): t.it('tafel', m, s, 9.4 if m != 22600 else 7.8)
    for m, s in ((P.GATE - 24, 'left'), (P.GATE + 24, 'right'), (FIN - 20, 'right'), (FIN - 150, 'left')): t.big('za_vlag', m, s, 8, clearM=0, unlessBuilt=0)
    for m, s in ((12640, 'right'), (FIN - 105, 'right')): t.big('za_kraam', m, s, 11.5, clearM=5, unlessBuilt=0)
    S['groundFlocks'] = [{'atM': 21640, 'side': 'right', 'lat': 30, 'count': 34, 'spreadM': 16, 'riseM': 26, 'span': 1.5, 'body': '#f0b9b4', 'back': '#f0c3bd', 'wing': '#e0607a'}, {'atM': 6900, 'side': 'left', 'lat': 13, 'count': 26, 'spreadM': 9, 'riseM': 18, 'span': 1.2, 'body': '#f4f4f0', 'back': '#8f979c', 'wing': '#30343a'}]
