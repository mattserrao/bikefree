"""What stands beside the road between the villages: boats and landing stages on Attabad, orchards and walls, the ice's own blocks over Borith, a game of cricket, yaks on the river's grass, the owl in the rock."""
import math


def apply(S, api):
    R, put, row, W, FIN = api['R'], api['put'], api['row'], api['W'], api['FIN']; items = S['roadKit']['items']; P = S['place']; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o})
    # ---- the lake (its water stands at 2,417 m): landing stages where the shore comes near the road, boats at them and out on the water; metres along, side, metres to the shore
    for n, (m, sd, r) in enumerate(((360, 'left', 76), (1380, 'left', 76), (3060, 'left', 68), (4990, 'left', 38), (7140, 'right', 24))):
        it('ghat', m, sd, r - 3, rot=180, y=2417.05, foot=False, scale=1.3)
        for k, (d, o) in enumerate(((-7, 11), (8, 14), (24, 34), (-32, 52))): it(f'kashti{(k + n) % 3}', m + d, sd, r + o, y=2417.0, rot=(86, 94, 30, -24)[k], foot=False, scale=1.5)
        it('charpai', m + 5, sd, 8.6); it('pathar1', m - 9, sd, 10, up=-.2)
    for k, (m, sd, l) in enumerate(((760, 'left', 260), (1050, 'left', 170), (1700, 'left', 190), (2100, 'left', 170), (2950, 'left', 140), (3200, 'left', 150), (5560, 'left', 46), (6430, 'left', 40), (6560, 'right', 46), (6700, 'left', 62), (6790, 'right', 34), (7000, 'right', 90), (8130, 'right', 90))): it(f'kashti{k % 3}', m, sd, l, y=2417.0, rot=40 * k + 20, foot=False, scale=1.6)
    for m in range(180, 3400, 46):
        if R.random() < .55: it(f'pathar{R.randrange(3)}', m + R.uniform(-9, 9), 'right', R.uniform(9, 24), scale=round(R.uniform(.6, 1.5), 2), rot=R.randrange(360), up=-.25)
    # ---- fields and orchards: dry-stone walls along the road, goats, a donkey, trays of apricots, a woman with a basket
    for a, b, sd in ((3560, 4180, 'left'), (4490, 5100, 'right'), (7000, 7880, 'left'), (9080, 9700, 'right'), (9900, 10480, 'left'), (11160, 11600, 'right'), (13900, 14480, 'left'), (22020, 22180, 'right'), (22560, 22690, 'left'), (22860, 23140, 'right'), (24080, 24900, 'left'), (25660, 26280, 'left')):
        m = a
        while m < b:
            if (int(m) // 60) % 5 != 3: it('deewar', m, sd, 7.6, foot=False)
            m += 4.02
    for m, sd, l, a in ((3700, 'left', 13, 'bakri'), (4900, 'right', 14, 'gadha'), (7180, 'left', 13, 'khubani'), (7420, 'right', 12, 'bakri'), (9250, 'left', 9.5, 'khubani'), (9480, 'right', 13, 'bakri'), (10180, 'left', 13, 'gadha'), (11350, 'right', 12.5, 'khubani'), (14060, 'right', 10, 'khubani'), (14300, 'left', 13, 'bakri'), (22100, 'left', 10, 'khubani'), (22980, 'left', 10, 'khubani'), (24420, 'right', 12, 'bakri'), (26000, 'right', 12, 'gadha')):
        it(a, m, sd, l, rot=R.randrange(-40, 40)); it('log_woman' if a == 'khubani' else 'log_herder', m + 3.4, sd, l + .6, rot=R.randrange(-50, 50))
    S['treeRows'] += [row(3600, 4160, 24, 'left', ('maplegold0', 'maplered0'), 15), row(9920, 10480, 22, 'left', ('maplegold0', 'maplered0', 'maplegold0'), 14), row(10560, 10980, 11, 'left', ('poplar0', 'poplar1'), 9), row(11180, 11600, 20, 'right', ('maplegold0', 'maplered0'), 14), row(13900, 14480, 27, 'left', ('maplegold0', 'maplered0'), 15), row(20420, 20780, 10, 'left', ('poplar0', 'poplar1'), 9), row(23300, 23900, 10.5, 'right', ('poplar0', 'poplar1'), 8), row(25060, 25600, 15, 'left', ('maplegold0', 'poplar0'), 26), row(27420, 27900, 13, 'left', ('poplar0', 'poplar1'), 8), row(27440, 27880, 24, 'left', ('maplegold0', 'maplered0'), 15)]
    # ---- the ice's work: blocks as large as a house beside the road, strings of stones, from Hussaini to the first houses of Passu and on the flats
    for m in range(14620, 21440, 23):
        for sd in ('left', 'right'):
            if R.random() < .42:
                l = R.uniform(9, 34); k = R.choice((.6, .8, 1., 1.3, 1.6, 1.9)); it(f'pathar{R.randrange(3)}', m + R.uniform(-9, 9), sd, l + k * 1.6, scale=k, rot=R.randrange(360), up=round(-.3 * k, 2))
    for k, m in enumerate((14780, 15240, 15530, 15950, 16380, 16640, 17480, 17900, 18420, 18760, 19120, 19520, 20120, 20640, 21080, 23420, 23760, 26560, 26760, 27160, 27980, 28300, 28560)):
        sd = ('left', 'right')[(k * 5 // 3) % 2]; s = (1., .7, 1.35, .85)[k % 4]; it(f'chattan{k % 3}', m, sd, 8 + s * 4.9, scale=s, rot=k * 77, up=round(-.5 * s, 2))
        for q in range(4): it(f'pathar{(k + q) % 3}', m + R.uniform(-13, 13), sd, 8 + R.uniform(1, 13), scale=round(R.uniform(.5, 1.2), 2), rot=R.randrange(360), up=-.2)
    # ---- small finds. A game of cricket on the gravel, km 26.7; yaks and their herder, km 26.9 and 28.1; the owl in the rock, km 28.7
    m = 26690; pitch = (('log_bat', 0, 21, 0), ('log_bowl', 12.5, 21, 180), ('log_field', 4, 30, 160), ('log_field2', -6, 25, 60), ('log_field', 17, 29, 200), ('log_field2', 9, 14, -20), ('log_field', -3, 15, 20))
    for a, d, l, r in pitch: it(a, m + d * 1.2, 'right', l - 5, face='along', rot=r, scale=1.35)
    for d, l in ((-13, 10), (-10, 11.5)): it('charpai', m + d, 'right', l)
    for c, sd, n in ((27060, 'right', 6), (28130, 'right', 8), (15700, 'right', 4), (19180, 'right', 5), (17560, 'left', 4)):
        for k in range(n): it(('yak', 'yak2', 'yak3', 'yak2')[k % 4], c + R.uniform(-26, 26), sd, 11 + 5 * (k % 4) + R.uniform(0, 5), rot=R.randrange(360), scale=round(R.uniform(.95, 1.2), 2))
        it('log_herder', c + 8, sd, 9.6, rot=30)
    it('ullu', 28726, 'left', 19, rot=-62, scale=1.7, up=-.6, foot=False)
    for q in range(9): it(f'pathar{q % 3}', 28726 + R.uniform(-15, 15), 'left', 15 + R.uniform(0, 15), scale=round(R.uniform(.7, 1.9), 2), rot=q * 50, up=-.3)
    # the shapeless beast of the old meadow, stones and cairns that hung in the air, goods on the roadside filled in by rote
    P[:] = [p for p in P if not (p['asset'] in ('kk_khubani', 'kk_drishya', 'kk_chai') and 'atM' in p) and not (p['asset'] in ('kk_truckb', 'kk_cairn') and p.get('atM') in (12650, 14580))]
    P[:] = [p for p in P if not (p['asset'] == 'kk_gabion' and p.get('atM', 0) > 14000) and not (p['asset'] in ('kk_cairn', 'kk_jeep') and any(abs(p.get('atM', 0) - m) < 9 for m in (14580, 17450, 19810, 27410)))]
    P += [put(a, m, sd, l, facing='along', rot=r, clearM=3) for a, m, sd, l, r in (('kk_truck', 18060, 'right', 8.4, 180), ('kk_jeep', 16950, 'left', 8, 4), ('kk_jeep', 1120, 'right', 8, 170), ('kk_truck', 5650, 'right', 8.6, 180), ('kk_jeep', 15165, 'right', 8, 172), ('kk_truckb', 26620, 'left', 8.6, 2))]
    for m, n in ((16900, 5), (17120, 4), (19060, 5)): [it('pathar2', m + 1.6 * q, 'right', 8.5 + (q % 2), scale=.5 + .1 * (q % 3), rot=q * 60) for q in range(n)]
    # poplars where a house stands alone: somebody has led water there
    S['treeRows'] += [row(a, b, l, sd, ('poplar0', 'poplar1'), 6) for a, b, l, sd in ((1076, 1130, 21, 'right'), (1956, 2010, 21, 'right'), (5586, 5650, 21, 'right'), (6030, 6090, 21, 'left'), (10556, 10620, 21, 'right'), (11950, 12000, 21, 'left'), (15110, 15170, 21, 'right'), (15970, 16030, 21, 'left'), (16840, 17100, 21, 'left'), (18070, 18170, 21, 'right'), (19410, 19470, 21, 'left'), (23390, 23460, 21, 'right'), (26550, 26620, 21, 'left'), (27000, 27060, 21, 'left'), (28250, 28310, 21, 'left'), (9770, 9840, 21, 'left'), (12780, 12840, 21, 'left'), (13260, 13320, 21, 'left'), (16280, 16330, 21, 'right'), (17680, 17740, 21, 'right'), (19280, 19330, 21, 'left'), (20280, 20340, 21, 'left'))]
    # what the last picture looks over: beasts on the grass before the river
    for q in range(9): it(('yak', 'yak2', 'yak3')[q % 3], 29468, 'right', 26 + 7 * q, ll=[round(float(v), 7) for v in W.ll(W.pos(29468)[0] + 14 + 15 * (q % 5) - 20, W.pos(29468)[1] + 62 + 13 * (q % 4) + 5 * q)], yaw=q * 57, scale=1.15)
    for p in P:
        if p['asset'] == 'kk_gilas': p['scale'] = 13
    P[:] = [p for p in P if not (p['asset'] == 'kk_gilas' and p['lat'] < 36.43)]      # (from Ghulkin only its bare end showed, a grey dome over the trees)
