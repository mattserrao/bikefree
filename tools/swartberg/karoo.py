"""The plain before the mountain: grey scrub, stones, and every few hundred metres one thing people brought there: a wind pump and its white dam, a farm under gums, a sheepfold, a line of agaves; then the mouth of the gorge, the stream of its pocket."""
import math
from . import plan as P, way as W
from .village import folk, tool, sg


def apply(S, api):
    R, row, put = api['R'], api['row'], api['put']; it, big = tool(S, api)
    clump = lambda what, m, s, lat, n, wide, deep, lo=.8, hi=1.2: [it(what[R.randrange(len(what))], m + R.uniform(-wide, wide), s, lat + R.uniform(0, deep), scale=round(R.uniform(lo, hi), 2), rot=R.randrange(360)) for _ in range(n)]
    # farms: white house, dam, wind pump, trees at the water, a fold
    def farm(m, s, house, k=0):
        big('hek', m - 38, s, 9.5, foot=False);         big(house, m, s, 21, foot=False, rot=(-5, 4, 0)[k % 3]); big('dam', m + 26, s, 19); S['treeRows'].append(row(m - 34, m - 12, 14, s, ('bloekom1', 'bloekom0'), 9, scale=.72)); S['treeRows'].append(row(m + 10, m + 50, 32, s, ('cipresso0', 'cipresso1'), 7, scale=.8)); [it(f'klip{j % 2}', m - 30 + 4 * j, s, 9, foot=False) for j in range(6)]; folk(S, m - 5, s, [11, 14], 3, 4); it('garing2', m + 9, s, 11)
    S['place'][:] = [q for q in S['place'] if q['asset'] != 'za_windpomp'] + [put('za_windpomp', m, s, l, clearM=6, unlessBuilt=0) for m, s, l in ((1700, 'right', 18), (2354, 'left', 27), (3478, 'right', 28), (4800, 'left', 34), (6352, 'left', 26))]
    big('dam', 1716, 'right', 20); farm(2310, 'left', 'huis2', 0); farm(4730, 'left', 'huis0', 1); farm(6300, 'left', 'huis4', 2); big('huis3', 3440, 'right', 18, foot=False); big('dam', 3500, 'right', 22); big('huis1', 5860, 'left', 17, foot=False); big('kraal', 2930, 'left', 14, foot=False); big('kraal', 5120, 'right', 26, foot=False)
    # agaves in lines along the road, as they were planted for fences; prickly pears in thickets
    for a, b, s, l in ((1490, 1640, 'left', 9.5), (2560, 2760, 'right', 9.5), (3640, 3860, 'left', 9.5), (3960, 4120, 'right', 9.2), (5620, 5800, 'left', 9.5), (5960, 6180, 'right', 9.5), (6560, 6700, 'left', 9.2)):
        m = a
        while m < b: big(f'garing{(0, 1, 2, 0, 2, 1, 2)[R.randrange(7)]}', m, s, l + R.uniform(-.6, 1.2), rot=R.randrange(360), scale=round(R.uniform(.85, 1.15), 2)); m += R.uniform(11, 19)
    for m, s, l in ((1580, 'right', 13), (1880, 'left', 11), (2110, 'right', 12), (2480, 'left', 11), (2700, 'left', 13), (3180, 'right', 11), (3300, 'left', 12), (3750, 'right', 12), (4040, 'left', 11), (4380, 'right', 12), (4540, 'left', 12), (5010, 'left', 11), (5480, 'left', 12), (5700, 'right', 34), (6060, 'left', 12), (6460, 'right', 11), (6880, 'right', 12), (7010, 'left', 12), (7340, 'right', 11), (7480, 'left', 13)): [big(f'turksvy{(j + int(m)) % 2}', m + 5.5 * j, s, l + 2.5 * (j % 2), rot=70 * j, scale=round(R.uniform(.9, 1.35), 2)) for j in range(2 + int(m) // 10 % 2)]
    # low heads of red rock near the road, thorn trees whose shade lies on it
    for a, m, s, l, k in (('klipd', 1960, 'left', 17, .8), ('klipa', 2070, 'right', 14, .9), ('klipb', 2990, 'right', 19, .8), ('klipc', 3090, 'left', 13, .8), ('klipd', 3290, 'right', 17, .9), ('klipa', 3910, 'right', 15, 1.), ('klipb', 4330, 'left', 19, .8), ('klipe', 4470, 'right', 12, 1.), ('klipa', 5030, 'right', 15, .8), ('klipd', 6030, 'left', 17, .85), ('klipc', 6110, 'right', 13, .8), ('klipb', 6620, 'right', 19, .9), ('klipa', 6930, 'left', 15, 1.), ('klipd', 7290, 'left', 17, .9), ('klipb', 7600, 'left', 19, .8), ('klipa', 7650, 'right', 15, .9)):
        S['place'].append(put(f'sb_{a}_vrachosfold', m, s, l, rot=R.randrange(-14, 15), scale=k, clearM=4, unlessBuilt=0, y=-.4)); [it(f'rots{j}', m + (-1) ** j * (6 + 3 * j), s, 8 + 1.5 * j, scale=(1.2, .8, .6)[j], rot=70 * j + int(m), up=-.3) for j in range(3)]
    S['treeRows'] += [row(a, b, 8.4, s, ('soetdoring0', 'soetdoring1'), 15, scale=1.1) for a, b, s in ((1800, 1862, 'right'), (2590, 2660, 'left'), (3140, 3210, 'left'), (3560, 3610, 'right'), (4170, 4240, 'left'), (4560, 4640, 'right'), (5000, 5050, 'left'), (5970, 6020, 'right'), (6600, 6690, 'left'), (6760, 6810, 'right'), (7060, 7130, 'left'))]
    for m in range(1450, 7750, 24):      # stones lie about everywhere, some as large as a cart
        s = R.choice(('left', 'right')); k = R.uniform(.25, .9) if R.random() < .85 else R.uniform(1.2, 2.2); it(f'rots{R.randrange(3)}', m, s, 6.4 + k + R.random() ** 1.6 * 22, scale=round(k, 2), rot=R.randrange(360), up=round(-.28 * k, 2))
    # chapters of the plain: an orchard behind a hedge of cypresses, a gate of red koppies, an avenue of blue gums whose shade lies over the road
    S['treeRows'] += [row(1250, 1450, l, 'right', ('olivo0', 'olivo1'), 11, scale=.8) for l in (13, 21, 29)] + [row(4090, 4330, 9.5, s, ('bloekom0', 'bloekom1'), 15, scale=1.05) for s in ('left', 'right')] + [row(1990, 2050, 9, 'left', ('soetdoring0', 'soetdoring1'), 14, scale=1.2)]
    S['place'] += [put(f'sb_{a}_vrachosfold', m, s, l, rot=r, scale=k, clearM=4, unlessBuilt=0, y=-.8) for a, m, s, l, r, k in (('toringd', 2835, 'left', 34, 8, .55), ('toringb', 2842, 'right', 27, -10, .7), ('toringa', 2885, 'right', 30, 20, .55), ('toringb', 3630, 'left', 34, 6, .6), ('toringa', 3680, 'left', 32, -14, .6))]
    it('rooster', 7216, 'right', 0, face='along', y=round(W.ele(7216) + .115, 3), foot=False)
    S['place'].append(put('za_donkiekar', 5930, 'left', 8.5, facing='along', rot=90, clearM=4)); folk(S, 5938, 'left', [7.6, 9], 2, 2)
    # ---- the gorge: what fell from its walls, a leopard on a ledge, the stream with its reeds, a stone table under the olives
    for i, N in enumerate(P.NARROWS):
        for s in ('left', 'right'):
            t = N[s]
            for m in range(t[0][0] + 50, t[-1][0] - 40, 8):
                f = float(P.side(m, t, 1)); k = R.uniform(.25, .8 if f > 9 else .5)
                if R.random() < .6 and f - .9 - k > 4.9: it(f'rots{R.randrange(3)}', m, s, f - .6 - k * .8, scale=round(k, 2), rot=R.randrange(360), up=-.12)
    r = P.stream(); mm = W.near(r[:, 0], r[:, 1])[1]
    for k in range(2, len(r) - 3):
        x, y, half, lev = r[k]; dx, dy = r[k + 1, 0] - r[k - 1, 0], r[k + 1, 1] - r[k - 1, 1]; n = math.hypot(dx, dy) or 1; nx, ny = dy / n, -dx / n
        for e in (-1, 1):
            if R.random() < .62: d = e * (half + R.uniform(.1, 1.1)); X, Y = x + nx * d, y + ny * d; float(W.near(X, Y)[0]) > 7.5 and it('riet' if R.random() < .6 else f'rots{R.randrange(3)}', mm[k], 'right', 20, ll=W.ll7(X, Y), yaw=R.randrange(360), scale=round(R.uniform(.6, 1.05), 2), up=-.1)
    S['treeRows'] += [row(9060, 9210, 10.5, 'left', ('olivo0', 'olivo1', 'roverella0'), 15, scale=.95), row(9110, 9390, 33, 'right', ('olivo0', 'olivo1'), 13, scale=1.), row(8700, 8880, 11, 'right', ('olivo0', 'olivo1'), 26, scale=.8)]
    it('piekniek', 9150, 'left', 9.2, rot=10); folk(S, 9150, 'left', [7.8, 11.5], 6, 6, 'talk'); it('bobbejaan0', 9240, 'left', 8.4, rot=30); it('bobbejaan1', 9246, 'left', 9.4, rot=80)
