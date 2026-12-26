"""Up the mountain: outcrops of red rock over the road, aloes in flower as far as Teeberg, then the high valley with one large thing about every 500 m (towers of rock, the ruins of the road's builders, beacons), then proteas to the top."""
import math
import numpy as np
from . import plan as P, way as W
from .outcrop_kit import SHAPES
from .village import folk, tool, sg
#        what, metre, side, metres off, scale, turned
TOWERS = [('toringb', 15690, 'right', 30, .8, 12), ('toringd', 17800, 'right', 34, .8, -14), ('toringb', 10680, 'right', 34, .9, 10), ('toringa', 11330, 'right', 38, .9, -20), ('toringc', 13700, 'right', 34, .8, 30), ('toringd', 14060, 'right', 48, .9, -8), ('toringa', 14620, 'right', 40, .9, 15), ('toringb', 15280, 'left', 46, .8, 20), ('toringd', 16240, 'right', 40, 1.0, 6), ('toringc', 16330, 'right', 62, 1.0, 40), ('toringa', 16760, 'left', 42, 1.0, -14), ('toringb', 16860, 'right', 34, .9, 24), ('toringa', 17230, 'right', 36, 1.05, 32), ('toringc', 17280, 'right', 54, 1.1, -10),
          ('toringb', 17420, 'left', 34, .9, 12), ('toringd', 17860, 'right', 42, .95, -16), ('toringc', 18060, 'left', 40, .9, 22), ('toringa', 18260, 'right', 38, 1.0, -24), ('toringb', 18560, 'right', 36, .85, 8), ('toringd', 18990, 'left', 44, .85, 14), ('toringa', 19330, 'right', 40, .9, -12), ('toringc', 19660, 'right', 38, .75, 26)]


def apply(S, api):
    R, put = api['R'], api['put']; it, big = tool(S, api); busy = []
    free = lambda x, y, r: float(W.near(x, y)[0]) > r + 5.6 and all(math.hypot(x - a, y - b) > r + c for a, b, c in busy)
    def rock(a, m, s, l, k, rot):
        L = {'a': 8.5, 'b': 12, 'c': 5.2, 'd': 14, 'e': 4.4}[a[-1]] * (1 if a.startswith('klip') else .8) * k; x, y = W.pos(m, sg(s) * l)
        if not free(x, y, L * .62): return False
        half, deep, h0 = SHAPES[a][0] * 1.2 * k, SHAPES[a][2] * 1.3 * k, math.radians(W.head(m)); fx, fy = math.sin(h0), math.cos(h0); lean = SHAPES[a][5] * SHAPES[a][1] * k      # (every corner of it keeps out of the lane, in a bend too)
        if any(float(W.near(x + fx * u + fy * v, y + fy * u - fx * v)[0]) < 6.4 for u in (-half - lean, -half / 2, 0, half / 2, half + lean) for v in (-deep, deep)): return False
        h = [float(W.ground(x + p, y + q)) for p, q in ((L * .7, 0), (-L * .7, 0), (0, L * .7), (0, -L * .7))]; busy.append((x, y, L)); S['place'].append(put(f'sb_{a}_vrachosfold', m, s, round(l, 1), rot=rot, scale=k, clearM=4, unlessBuilt=0, y=-round(min(3.5, (max(h) - min(h)) * (.22 if a.startswith('toring') else .16)), 1))); return True
    for m, s, l in ((18790, 'right', 15), (17606, 'right', 15)): busy.append((*W.pos(m, l), 14))
    n = sum(rock(*q) for q in TOWERS); print('  towers:', n, 'of', len(TOWERS))
    big('tolhuis', 18810, 'right', 13, foot=False); big('barak', 17610, 'right', 13, foot=False, rot=6); folk(S, 17596, 'right', [8, 10.5], 4, 5); folk(S, 18800, 'right', [8, 11], 5, 8); folk(S, 13040, 'right', [6.6, 9], 5, 7, 'photo'); [it(f'bobbejaan{k}', m, 'left', 4.32, y=round(W.ele(m) + .60, 2), rot=r, foot=False) for m, k, r in ((12096, 0, 20), (12098.4, 2, -30), (12103, 0, 160))]; big('baken', 16510, 'right', 13); big('baken', 19450, 'left', 11, scale=.85); it('messelaar', 13776, 'right', 8.2, rot=8, scale=1.4); big('luiperd', 14506, 'right', 10.5, rot=0, scale=1.25)
    for m, s, l in ((13776, 'right', 8.4), (14506, 'right', 10.5), (16510, 'right', 13)): busy.append((*W.pos(m, sg(s) * l), 7))
    for m, s, l, k in ((11054, 'right', 9.6, 0), (11060, 'right', 11, 1), (16505, 'right', 8.6, 1), (19950, 'left', 8.8, 0), (19956, 'left', 9.6, 2)): it(f'bobbejaan{k}', m, s, l, rot=R.randrange(-60, 60))
    S['place'].append(put('sb_klipl_vrachosfold', 14506, 'right', 10.5, rot=0, scale=1.25, clearM=4, unlessBuilt=0, y=0))      # (the leopard's ledge)
    for j, m in enumerate(np.arange(13008, 13064, 3.9)): it(f'klip{j % 2}', float(m), 'right', 4.75, foot=False, y=round(W.ele(float(m)) - .12, 2))      # (the lookout: its edge has no wall of its own)
    folk(S, 7216, 'right', [7.5, 9.5], 5, 6, 'cheer'); folk(S, 15880, 'left', [7, 8.5], 4, 5, 'photo')
    # outcrops on the hill's side, a few stones at the foot of each
    i = 0
    for m in range(10640, 20440, 92):
        up = W.uphill(m); k = round(R.uniform(.7, 1.15), 2); a = 'klip' + 'abcedabce'[i % 9]
        if any(p - 16 < m < q + 16 and s == up for p, q, s, *_ in P.BENCHES): continue
        if any(rock(a, m, up, l, k, R.randrange(-10, 11)) for l in (R.uniform(11.5, 15), 17, 20)): i += 1; [it(f'rots{j}', m + (-1) ** j * (4 + 3 * j), up, 7.4 + j, scale=(1.1, .7, .5)[j], rot=70 * j + 31 * i, up=-.25) for j in range(3)]
    print('  outcrops:', i)
    # ---- what flowers: aloes from the walls to Teeberg, proteas from the high valley to the top, both where they overlap
    def plants(what, a, b, step, share, near=6.6, deep=20, lo=.85, hi=1.3):
        c = 0
        for m in range(a, b, step):
            if R.random() > share(m): continue
            s = R.choice(('left', 'right')); n = R.randrange(3, 8); u = near + R.random() ** 1.5 * deep
            for _ in range(n):
                q, l = m + R.uniform(-9, 9), u + R.uniform(0, 7); x, y = W.pos(q, sg(s) * l)
                if float(W.near(x, y)[0]) < 6.2 or not free(x, y, .6): continue
                if s != W.uphill(m) and l < 9.5: continue      # (below the wall's foot, not in the air behind it)
                it(what[R.randrange(len(what))], q, s, l, scale=round(R.uniform(lo, hi), 2), rot=R.randrange(360)); c += 1
        return c
    A, B = ('aalwyn0', 'aalwyn1', 'aalwyn2', 'aalwyn0'), ('suikerbos0', 'suikerbos1', 'suikerbos2', 'suikerbos0')
    ramp = lambda m, a, b, c, d: max(0., min(1., (m - a) / (b - a), (d - m) / (d - c)))
    busy += [(*W.pos(q['atM'], sg(q['side']) * sum(q['lat']) / 2), 5) for q in S['roadsidePeople'] if q['atM'] > 10000]; print('  aloes', plants(A, 10560, 16200, 17, lambda m: .85 * ramp(m, 10500, 10900, 15600, 16300)), 'by the gorge', plants(A, 7300, 7900, 26, lambda m: .5) + plants(A, 8980, 9460, 26, lambda m: .4), 'proteas', plants(B, 15900, 20560, 11, lambda m: .4 + .55 * ramp(m, 15900, 18400, 21000, 22000), near=6.4, deep=16, lo=.7, hi=1.05))
    from .walls import inner, tips
    T = tips()
    for s in ('left', 'right'):      # round the inside of a bend, where no wall can stand, a row of rough blocks keeps the wheels off the slope
        for a, b in inner(T, s):
            for m in np.arange(a - 1, b + 1.1, 1.5): k = R.uniform(.34, .52); it(f'rots{R.randrange(3)}', m, s, 4.75, scale=round(k, 2), rot=R.randrange(360), up=round(-.16 * k, 2))
    big('baken', 20548, 'right', 13.5)
    for m in range(10600, 20500, 31): s = W.uphill(m); k = R.uniform(.25, .8); it(f'rots{R.randrange(3)}', m, s, 6.2 + k + R.random() * 5, scale=round(k, 2), rot=R.randrange(360), up=round(-.28 * k, 2))
