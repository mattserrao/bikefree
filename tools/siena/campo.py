"""The Campo: the shell of brick, the palaces round it, the town hall and its tower, the fountain, people sitting all over it, flags thrown as the ride comes round (the owner's set piece); and the city as the fields see it, half as large again (his choice)."""
import finish
from siena.kit import HIGH, HUB, LOW, RING, level, near_edge, rim
from siena.square import TURN, loc, plan
import math, random
S_GATE = 20930      # (the last climb's banner hung before the old gate's arch)
SWITCH = 17250      # from here on the city stands at its own size


def apply(S, api):
    P, END, FIN, W = S['place'], api['END'], api['FIN'], api['way']; P[:] = [q for q in P if q['asset'] not in ('it_mangia', 'it_tavolini')]
    pin = lambda a, u, f, y, rot=TURN, **o: (lambda q: {'asset': a, 'lat': q[0], 'lon': q[1], 'rot': rot, 'pinned': True, 'overRoad': True, 'keep': True, 'yAbs': round(y, 2), **o})(loc(u, f))
    P += [pin('si_palazzo', 0, 0, LOW - .05, clearM=30, rideM=[SWITCH, 99999]), pin('si_conca', 0, 0, LOW), pin('si_anello0', 0, 0, HIGH - .1), pin('si_anello1', 0, 0, HIGH - .1), pin('si_profilo_fah', 0, 0, 356, 0, scale=16, rideM=[-1, SWITCH])]
    P.append({'asset': 'si_domenico_tower', 'lat': 43.319723, 'lon': 11.32696, 'rot': 18, 'pinned': True, 'overRoad': True, 'keep': True, 'clearM': 34, 'rideM': [SWITCH, 99999]})
    r = float(rim(92)) - 6.5; t = math.radians(92); P.append(pin('si_gaia', HUB[0] + r * math.cos(t), HUB[1] + r * math.sin(t), float(level(r, 92)) + .1, TURN + 180, clearM=5))
    api['none'] += [[*loc(u, f), rad] for u, f, rad in ((0, 60, 92), (50, 60, 62), (-60, 40, 58), (0, 0, 36))]
    S['oldTown']['stretches'].append({'fromM': 21782, 'toM': 21874, 'sides': ['left'], 'houses': ['palazzo', 'alta', 'torre', 'bottega', 'palazzo', 'osteria', 'loggia'], 'roadM': 3.5, 'walkM': 3.4})
    S['paving'] = [q for q in S['paving'] if q.get('pattern') != 'brick']; S['paving'][-1].update(toM=21600); S['paving'].append({'fromM': 21600, 'toM': END, 'reachM': 128, 'color': '#a89a84', 'pattern': 'slab'})
    # people all over it: they sit on the slope, stand talking, cheer at its edge
    folk, spots, rnd = [], [(HUB[0] + (float(rim(t)) - 7) * math.cos(math.radians(t)) + d * .6, HUB[1] + (float(rim(t)) - 7) * math.sin(math.radians(t)) + d) for t in (12, 34, 62) for d in (-8, 0, 8)], random.Random(11)
    def group(t, r, n, pose, face, across=3.): u, f = HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t)); spots.append((u, f)); folk.append({'at': list(loc(u, f)), 'yM': round(float(level(r, t)), 2), 'faceDeg': round((39.4 - t + (180 if face == 'down' else 0)) % 360, 1), 'lat': [round(12 - across, 1), round(12 + across, 1)], 'alongM': 4, 'count': n, 'pose': pose, 'face': 'around' if face == 'around' else 'road', 'seatM': .05, 'cap': 800})
    for t in (24, 46, 53, *range(76, 172, 9)): group(t, float(rim(t)) - 4, 8, 'cheer' if t < 80 else 'mixed', 'up' if t < 80 else 'down', 1.6)
    while len(spots) < 104:
        t = rnd.uniform(14, 176); r = float(rim(t)) * rnd.uniform(.16, .93) ** .75; u, f = HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t))
        if f < float(near_edge(u)) + 4 or any(math.hypot(u - a, f - b) < 6.4 for a, b in spots): continue
        k = len(spots); group(t, r, 7 + k % 3, ('sit', 'sit', 'talk', 'mixed')[k % 4], 'down' if k % 4 < 2 else 'around')
    for u in range(-44, 56, 9):   # (and along the shell's foot, before the town hall: the right of the last picture)
        for d in (2.5, 9.5):
            v = u + rnd.uniform(-2, 2) + d * .4; f = float(near_edge(v)) + d; r, t = math.hypot(v - HUB[0], f - HUB[1]), math.degrees(math.atan2(f - HUB[1], v - HUB[0]))
            if r < float(rim(t)) - 3 and not any(math.hypot(v - a, f - b) < 5.5 for a, b in spots): group(t, r, 7, ('talk', 'mixed', 'sit')[len(spots) % 3], 'around', 2.4)
    S['roadsidePeople'] = S.get('roadsidePeople', []) + folk
    # the flags: three companies on the shell's edge, met one after the other
    S['flagToss'] = []
    for (t, n, paints) in ((34, 6, ['#c8402e', '#f2e6c8']), (12, 6, ['#24528c', '#f0c64a']), (62, 5, ['#2f7a4e', '#f4efe2'])):
        r = float(rim(t)) - 7; u, f = HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t)); la, lo = loc(u, f); S['flagToss'].append({'lat': la, 'lon': lo, 'yM': round(float(level(r, t)), 2), 'turnDeg': round((TURN * -1 - t) % 360, 1), 'count': n, 'rowM': 3.4, 'upM': 17, 'sizeM': 2.4, 'paints': paints})
        folk.append({'at': [la, lo], 'yM': round(float(level(r, t)), 2), 'faceDeg': round((39.4 - t) % 360, 1), 'lat': [11.6, 12.4], 'alongM': 1.7 * n, 'count': n, 'pose': 'cheer', 'face': 'road', 'kids': 0})
    S['roadsidePeople'] = [q for q in S['roadsidePeople'] if q not in folk] + folk
    # cafés under the palaces; the line's right side kept low, so that the flags show over it
    for i, t in enumerate((56, 64, 72, 82, 100, 109, 118, 128, 138, 148, 158, 168)):
        for d in (-3.6, 0, 3.6): r = float(RING(t)) - 4.4; a = t + math.degrees(d / r); P.append(pin('si_ombrellone', HUB[0] + r * math.cos(math.radians(a)), HUB[1] + r * math.sin(math.radians(a)), HIGH - .08, TURN - a))
    C = next(c for c in S['raceDay']['crowd'] if c['name'] == 'Piazza del Campo'); C.update(sides='left'); S['raceDay']['crowd'] += [{**C, 'sides': 'right', 'perM': .75, 'rows': 1, 'toM': 21846}, {**C, 'sides': 'right', 'fromM': 21846}]; S['noStartGantryM'] = [S_GATE]
    # the last picture: back across the shell, the tower whole
    S['finishView'] = {**S['finishView'], 'bearingDeg': 104, 'side': 'right', 'pushM': -92, 'liftM': 6, 'pitchDeg': 16, 'arcM': 10, 'arcUpM': 4}
    G = lambda n, a, b, la, lo, t, d, **o: dict(name=n, fromM=a, toM=b, lat=la, lon=lo, topM=t, maxDeg=d, backM=4, wideDeg=4, easeM=80, **{'clearM': 900, **o}); T = loc(25, 5)
    finish.glances()['siena'] = [G('Siena', 2620, 2900, *T, 470, 30), G('Siena', 7760, 8000, *T, 470, 30), G('Siena', 9080, 9420, *T, 470, 26), G('Siena', 15620, 16060, *T, 470, 26), G('Torre del Mangia', 21770, 21846, *T, 400, 62, clearM=0)]
