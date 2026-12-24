"""The Campo: the shell of brick, the palaces round it, the town hall and its tower, the fountain, people sitting all over it, flags thrown as the ride comes round (the owner's set piece); and the city as the fields see it, half as large again (his choice)."""
import finish
from siena.kit import HIGH, HUB, LOW, RING, level, near_edge, rim
from siena.square import TURN, loc, plan
import math, random
SWITCH = 17250      # from here on the city stands at its own size


def apply(S, api):
    P, END, FIN, W = S['place'], api['END'], api['FIN'], api['way']; P[:] = [q for q in P if q['asset'] not in ('it_mangia', 'it_tavolini')]
    pin = lambda a, u, f, y, rot=TURN, **o: (lambda q: {'asset': a, 'lat': q[0], 'lon': q[1], 'rot': rot, 'pinned': True, 'overRoad': True, 'keep': True, 'yAbs': round(y, 2), **o})(loc(u, f))
    P += [pin('si_palazzo', 0, 0, LOW - .05, clearM=30, rideM=[SWITCH, 99999]), pin('si_conca', 0, 0, LOW), pin('si_anello0', 0, 0, HIGH - .1), pin('si_anello1', 0, 0, HIGH - .1), pin('si_profilo_fah', 0, 0, 356, 0, scale=16, rideM=[-1, SWITCH])]
    r = float(rim(92)) - 6.5; t = math.radians(92); P.append(pin('si_gaia', HUB[0] + r * math.cos(t), HUB[1] + r * math.sin(t), float(level(r, 92)) + .1, TURN + 180, clearM=5))
    api['none'] += [[*loc(u, f), rad] for u, f, rad in ((0, 60, 92), (50, 60, 62), (-60, 40, 58), (0, 0, 36))]
    S['oldTown']['stretches'].append({'fromM': 21788, 'toM': 21874, 'sides': ['left'], 'houses': ['palazzo', 'alta', 'torre', 'bottega', 'palazzo', 'osteria', 'loggia'], 'roadM': 3.5, 'walkM': 3.4})
    S['paving'] = [q for q in S['paving'] if q.get('pattern') != 'brick']; S['paving'][-1].update(toM=21600); S['paving'].append({'fromM': 21600, 'toM': END, 'reachM': 128, 'color': '#a89a84', 'pattern': 'slab'})
    # people: they sit on the slope of the shell, stand talking, cheer at its edge
    def metres(u, f): la, lo = loc(u, f); r_, m, sd, h = W.near(la, lo); return float(m[0]), float(r_[0]), int(sd[0]), float(h[0])
    folk = []; spots = []
    for i, (t, r, n, pose) in enumerate(((20, 84, 9, 'cheer'), (30, 78, 10, 'sit'), (15, 70, 9, 'sit'), (42, 74, 9, 'mixed'), (24, 62, 10, 'sit'), (55, 68, 10, 'sit'), (40, 52, 9, 'talk'), (70, 70, 10, 'sit'), (62, 48, 9, 'sit'), (84, 60, 9, 'sit'), (18, 48, 8, 'mixed'), (98, 66, 9, 'talk'), (112, 60, 9, 'sit'), (78, 34, 8, 'mixed'), (128, 56, 8, 'sit'), (50, 30, 7, 'talk'))):
        u, f = HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t)); m, off, sd, road = metres(u, f); spots.append((u, f)); folk.append({'atM': round(min(m, END - 6), 1), 'side': 'right' if sd > 0 else 'left', 'lat': [round(off - 3.2, 1), round(off + 3.2, 1)], 'alongM': 4.5, 'count': n, 'pose': pose, 'face': 'away' if pose == 'sit' else 'road' if pose == 'cheer' else 'around', 'seatM': .05, 'roadYM': round(float(level(r, t)) - road, 2)})
    S['roadsidePeople'] = S.get('roadsidePeople', []) + folk
    R = random.Random(11); k = 0
    while k < 38:      # and all over it, in twos and tens, more of them high up where the sun is
        t = R.uniform(14, 176); r = float(rim(t)) * R.uniform(.22, .95) ** .8; u, f = HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t))
        if f < float(near_edge(u)) + 4 or any(math.hypot(u - a, f - b) < 7 for a, b in spots): continue
        spots.append((u, f)); m, off, sd, road = metres(u, f); pose = ('sit', 'sit', 'talk', 'mixed')[k % 4]; folk.append({'atM': round(min(m, END - 6), 1), 'side': 'right' if sd > 0 else 'left', 'lat': [round(off - 3, 1), round(off + 3, 1)], 'alongM': 4, 'count': 7 + k % 4, 'pose': pose, 'face': 'away' if pose == 'sit' and k % 3 else 'around', 'seatM': .05, 'roadYM': round(float(level(r, t)) - road, 2), 'cap': 430}); k += 1
    # the flags: three companies on the shell's edge, met one after the other
    S['flagToss'] = []
    for (t, n, paints) in ((36, 6, ['#c8402e', '#f2e6c8']), (17, 6, ['#24528c', '#f0c64a']), (62, 5, ['#2f7a4e', '#f4efe2'])):
        r = float(rim(t)) - 7; u, f = HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t)); la, lo = loc(u, f); S['flagToss'].append({'lat': la, 'lon': lo, 'yM': round(float(level(r, t)), 2), 'turnDeg': round((TURN * -1 - t) % 360, 1), 'count': n, 'rowM': 3.4, 'upM': 15, 'paints': paints}); m, off, sd, road = metres(u, f)
        S['roadsidePeople'].append({'atM': round(m, 1), 'side': 'right' if sd > 0 else 'left', 'lat': [round(off - 1, 1), round(off + 1, 1)], 'alongM': 1.7 * n, 'count': n, 'pose': 'cheer', 'face': 'road', 'roadYM': round(float(level(r, t)) - road, 2), 'kids': 0})
    # the last picture: back across the shell, the tower whole
    S['finishView'] = {**S['finishView'], 'bearingDeg': 104, 'side': 'right', 'pushM': -76, 'liftM': 7, 'pitchDeg': 17, 'arcM': 10, 'arcUpM': 4}
    G = lambda n, a, b, la, lo, t, d, **o: dict(name=n, fromM=a, toM=b, lat=la, lon=lo, topM=t, maxDeg=d, backM=4, wideDeg=4, easeM=80, **{'clearM': 900, **o}); T = loc(25, 5)
    finish.glances()['siena'] = [G('Siena', 2620, 2900, *T, 470, 30), G('Siena', 7760, 8000, *T, 470, 30), G('Siena', 9080, 9420, *T, 470, 26), G('Siena', 15620, 16060, *T, 470, 26), G('Torre del Mangia', 21770, 21846, *T, 400, 62, clearM=0)]
