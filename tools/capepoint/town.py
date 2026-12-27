"""Simon's Town past its main street: naval cottages under iron roofs above the bay, low stone walls, gardens; the map's grey blocks go."""
from . import plan as P, way as W


def apply(S, api):
    t, R = api['tool'], api['R']; none = [[-34.35382, 18.490252, 30], [-34.350694, 18.484679, 14]]; S['homes'] = {'set': 'cape', 'map': True, 'seed': 963, 'dropM': 260, 'wear': .03, 'earth': 'lime'}; S['oldTown'].update(wear=.05, dressed=True, walls=['#f1ece0', '#e6d3a8', '#d3dcd6', '#efdcc0', '#e8e4d8', '#dcbba0', '#c6d3d8'])
    WIDE = (10.5, 8.4, 12.5, 9.4, 11.4); k = 0
    def row(a, b, side, lat, gap, wall=True):
        nonlocal k
        m = a
        while m < b:
            w = WIDE[k % 5]; m += w / 2 + 1; l = lat + R.uniform(-.4, 1.0); t.it(f'huis{k % 5}', m, side, l, rot=round(R.uniform(-2, 2), 1), y=round(W.ele(m) + .1, 2)); t.take(m, side, l + 4, w * .62); none.append([*W.at(m, (1 if side == 'right' else -1) * (l + 4)), 21])
            if wall: [t.it('muur', q, side, 6.9, face='road', foot=False, y=round(W.ele(q) + .02, 2)) for q in [m - w / 2 + 2 + 4 * i for i in range(int(w // 4) + 1)] if abs(q - m) > 2.4]
            [t.it('aronskelk' if (k + j) % 3 else 'protea1', m + q, side, 8.3 + R.random(), rot=R.randrange(360)) for j, q in enumerate((-w * .36, w * .3, w * .44))]; m += w / 2 + gap * R.uniform(.7, 1.4); k += 1
    row(930, 1500, 'right', 12.2, 7); row(1560, 2400, 'right', 12.0, 13); row(3425, 3745, 'right', 12.0, 12); row(3930, 4060, 'right', 12.0, 14)
    for a, b in ((905, 1420), (1420, 2440), (2440, 3170), (3170, 4120), (18500, 18860), (5930, 6090), (11690, 11790), (24300, 24420)): none += [[*W.at(m, s * 17), 19] for m in range(a, b, 22) for s in (1, -1)] + [[*W.at(m, s * 34), 17] for m in range(a, b, 26) for s in (1, -1) if a > 1400]
    S['places']['none'] = none
    for sd in ('left', 'right'):      # (gardens before the bare ends of the second street)
        for i, (m, l, k, z) in enumerate(((3141, 9.6, 'silwer0', 1.0), (3143, 17.5, 'silwer1', 1.25), (3158.5, 8.6, 'silwer2', .95), (3144, 7.6, 'protea0', 1.2), (3143, 12.5, 'aalwyn0', 1.2), (3142, 14.5, 'protea1', 1.3))): t.it(k, m, sd, l, r=1, scale=z, rot=40 * i)
    for m, s in ((3151, 'left'), (3151, 'right')): t.it('huis3' if s == 'left' else 'huis0', m, s, 12.4, y=round(W.ele(m) + .1, 2))      # (a cottage before each bare end wall)
    for m, d in ((906.5, 1), (3163.5, -1), (3401.5, 1), (3773.5, -1), (3906.5, 1)):      # (where a pavement ends: a low wall across it, a bed of flowers before it)
        for s in ('left', 'right'):
            W.beside(m, -8 if s == 'left' else 8) < -2.5 or t.it('muur', m, s, 7.1, face='along', foot=False, scale=.8, y=round(W.ele(m) + .02, 2))
            for j, (q, l, k) in enumerate(((1.1, 5.7, 'protea1'), (1.4, 7.0, 'aalwyn1'), (1.2, 8.2, 'protea0'), (2.4, 6.3, 'aronskelk'))): t.it(k, m + d * q, s, l, scale=.8, rot=70 * j)
    for m in range(915, 1420, 44): t.big('za_lamp', m, 'left', 5.6, clearM=0, unlessBuilt=0)
    for m in range(930, 1400, 4): W.beside(m, -12) < -1.2 and t.it('muur', m, 'left', 5.3, rot=180, foot=False, y=round(W.ele(m) + .0, 2))      # (over the bay)
    for m, s in ((60, 'right'), (110, 'left'), (205, 'left'), (640, 'left')): t.big('za_vlag', m, s, 7.0, clearM=0, unlessBuilt=0)
    CAR = ('za_kar', 'za_karb', 'za_bakkie'); [t.big(CAR[i % 3], m, 'right', 5.75, facing='along', rot=0, clearM=0, unlessBuilt=0) for i, m in enumerate((985, 1120, 1266, 1700, 1912, 2106, 2330))]
    t.folk(1500, 'left', [5.6, 8], 6, 8, 'talk', 'around'); t.folk(1040, 'right', [5.0, 6.2], 4, 5, 'cheer', 'road'); t.folk(1980, 'right', [5.0, 6.2], 5, 6, 'cheer', 'road')
