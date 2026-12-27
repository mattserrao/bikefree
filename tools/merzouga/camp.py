"""The end (km 34.96–36.47): round the foot of the erg into the sun, the camp under the Great Dune: white tents lit from within, carpets, fires, drummers at the line, camels lying in rows, a thread of lanterns up the sand; the caravan comes down the long crest against the last light, and paper lanterns rise."""
import math, random
import numpy as np
from merzouga import plan as P, way as W, ground as G
from merzouga.put import Put, trees

top = lambda x, z: float(G.floor(np.array([x]), np.array([z]))[0] + P.dunes(np.array([x]), np.array([z]))[0])


def apply(S, api):
    put = Put(S); R = random.Random(3647); END, FIN = api['END'], api['FIN']; C = P.CAMP
    # ---- fires show the way round the bend
    for m in range(P.TURN + 40, C - 240, 46): [put('mk_torch', m, sd * 6.4) for sd in (-1, 1)]
    for i, m in enumerate(range(35420, C - 260, 105)): sd = 1 if i % 2 else -1; put(('mz_khaima0', 'mz_khaima1')[i % 2], m, sd * 21, rot=R.uniform(-12, 12)); put('ds_fire', m + 13, sd * 11.5); put.folk(m + 13, sd * 8.6, 6, 8, ('talk', 'cheer')[i % 2], ('around', 'road')[i % 2])
    # ---- the tents in two bows, open to the road, a carpet and a lantern before each
    for sd in (-1, 1):
        for j, lat in enumerate((21, 33)):
            for m in np.arange(C - 170 + 11 * j, END + 34, 15.5): put('mz_white', m, sd * (lat + 1.6 * math.sin(m / 31)), rot=R.uniform(-8, 8), scale=round(R.uniform(.95, 1.12), 2))
        for m in np.arange(C - 176, END + 30, 7.4): put('mz_lampe', m, sd * (13.6 + R.uniform(-.5, .5)), foot=False)
        for m in np.arange(C - 130, END + 10, 52): put('ds_fire', m, sd * 15.6); put('mk_rugs', m + 17, sd * 14.8)
    put('mk_tent', END + 6, 22, scale=1.25, rot=-14); [put('mz_carpet', END + 10 + 6.1 * i, .01, 'along', y=round(W.ele(END) + .06, 2), foot=False) for i in range(0)]
    # ---- the drummers, either side of the line and at the camp's gate; camels lying in a row to look at them
    for m, l in ((FIN - 6, 11.4), (FIN - 6, -11.4), (FIN + 44, -10.5), (C - 190, 10)): put('mz_drum', m, l, scale=1.12)
    for i in range(12): put(f'mz_camel{i % 3}', C - 160 + 8.2 * i, 11.2 + 1.8 * (i % 2), rot=R.uniform(-30, 30), scale=1.15)
    for i in range(9): put(f'mz_camel{i % 3}', C + 60 + 8.4 * i, -(17.4 + 1.6 * (i % 2)), rot=R.uniform(-30, 30), scale=1.15)
    # ---- the caravan: down the long crest that falls away to the right, out of the sun; and one that is already here, coming in beside the road
    q = P.crests()[0][0]; pts = q[(q[:, 2] < 212) & (q[:, 2] > 5)][::3]; line = [[*W.latlon(x, z), round(top(x, z) - .1, 2)] for x, z, _ in pts]
    S['camelTrain'] += [{'line': line, 'count': 26, 'gapM': 3.5, 'atM': .74, 'mps': .6, 'riders': 0, 'kind': 'camelLoad', 'scale': 4.4, 'farM': 1400}, {'path': [[C - 560, 120], [C - 430, 62], [C - 330, 32], [C - 250, 19], [C - 170, 15.5], [C - 60, 16], [C + 90, 17]], 'count': 18, 'gapM': 4.5, 'atM': .60, 'mps': .8, 'riders': .5, 'scale': 1.25}]
    # ---- a thread of lanterns from the camp up the dune's near arm to its top
    q = P.crests()[2][0]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
    for u in np.arange(150, d[-1] - 8, 9.): x, z = np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1]); put.at('mz_lampe', x, z, 0., y=round(top(x, z) - .02, 2), scale=round(1.6 + 2.6 * (1 - u / d[-1]), 2), foot=False)
    # ---- paper lanterns, let go from behind the tents
    import re; g = [tuple(map(float, v)) for v in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(W.ROOT + '/routes/parks/merzouga.gpx').read())]; la0, lo0 = (min(v) + max(v) for v in zip(*g)); la0, lo0 = la0 / 2, lo0 / 2; kx = W.K * math.cos(math.radians(la0))
    def spot(m, lat, r): la, lo = W.at(m, lat); return {'x': round((lo - lo0) * kx, 1), 'z': round((la0 - la) * W.K, 1), 'r': r}
    S['skyLanterns'] = {'fromM': C - 260, 'toM': END + 500, 'areas': [spot(END + 90, 60, 46), spot(END + 60, -70, 50), spot(C + 120, 74, 40)], 'y': round(W.ele(END), 1), 'count': 420, 'highM': 170, 'mps': 2.4, 'size': 1.5, 'wind': [.7, .25], 'colors': ['#ffb45a', '#ff9a48', '#ffd08a']}
    # ---- what the finish view looks at: a great fire on the sand with camels lying round it, drummers, dark tents, and a way of lamps on to the foot of the dune
    F = lambda b, d: P.from_finish(b, d); fx, fz = F(270, 27); put.at('ds_fire', fx, fz, 0., scale=2.2)
    for i in range(11): a = math.radians(i * 32.7 + 60); x, z = fx + 10 * math.cos(a), fz + 10 * math.sin(a); put.at(f'mz_camel{i % 3}', x, z, (fx, fz), scale=1.25) if i % 11 not in (1, 2) else None
    for b, d in ((248, 25), (296, 27)): put.at('mz_drum', *F(b, d), F(270, 6), scale=1.25)
    for b, d, k in ((250, 56, 0), (262, 64, 1), (276, 62, 0), (289, 54, 1)): put.at(f'mz_khaima{k}', *F(b, d), (fx, fz), scale=1.2)
    for b, d in ((262, 15.5), (282, 15.5)): put.at('mz_carpet', *F(b, d), F(266, 10), scale=1.2, foot=False)
    for i in range(34):
        for s in (-1, 1): d = 60 + 8. * i; x, z = F(266 + 5 * math.sin(i / 6) + s * math.degrees(3.4 / d), d); put.at('mz_lampe', x, z, 0., y=round(top(x, z) - .02, 2), scale=round(1.2 + i / 22, 2), foot=False)
    # ---- who has come
    RD = S['raceDay']; base = {k: v for k, v in RD['crowd'][-1].items()}; RD['crowd'] = [q for q in RD['crowd'] if q['toM'] < 1000] + [{**base, 'fromM': C - 208, 'toM': C + 100, 'perM': .85, 'rows': 2, 'orange': 0, 'name': 'Merzouga'}, {**base, 'fromM': C + 100, 'toM': W.END, 'perM': 1.4, 'rows': 3, 'orange': 0, 'name': 'Arrivée'}]
    RD['paint'] = [{'fromM': C - 100, 'toM': C + 300, 'perKm': 24, 'words': .85}]; RD['flammeRouge'] = True
    for m, l, n in ((C + 40, 24, 9), (C + 160, -25, 9), (C + 250, 26, 10), (END + 8, -19, 9)): put.folk(m, l, n, 16, 'talk', 'around')
    for i in range(5): put(('mk_lampsell', 'mk_rugs', 'mk_tagines')[i % 3], C - 226 - 11 * i, (8.6, -8.6)[i % 2])
    trees(S, C - 200, END, 34, 48, 74, 'both')
