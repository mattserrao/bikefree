"""The climbs, each one a place: the Oude Kwaremont with its white village, the Paterberg under its mill, the Koppenberg between its banks, the water mill of the Steenbeekdries, the Taaienberg."""
KW, KW1, PA, PA1, KO, KO1, MA, MA1, TA, TA1 = 10500, 12400, 13380, 13860, 18590, 19560, 22330, 23640, 24720, 25420


def split(Z, spans, **o):
    """road zones cut at the spans' ends, with other settings inside them"""
    out = []
    for z in Z:
        cuts = sorted({z['fromM'], z['toM'], *[m for q in spans for m in q if z['fromM'] < m < z['toM']]}); out += [{**z, 'fromM': a, 'toM': b, **(o if any(p <= a and b <= q for p, q in spans) else {})} for a, b in zip(cuts, cuts[1:])]
    return out


def apply(S, api):
    W, END, FIN, put, pinned, row, crowd, BE, cob = (api[k] for k in ('way', 'END', 'FIN', 'put', 'pinned', 'row', 'crowd', 'BE', 'cob')); P = S['place']
    S['place'] = P = [p for p in P if p['asset'] not in ('fr_eglise', 'fr_estaminet', 'fr_moulinnord', 'fr_cense', 'fr_champble', 'fr_champcolza', 'fr_champlabour', 'fr_betteraves', 'fr_calvaire', 'fr_ballots', 'fr_tracteur')]
    # stone where the real sectors have it
    base = {'surface': 'worn', 'tone': 1.08, 'warm': .04, 'pavedM': 5.6, 'centre': .9, 'patches': .25}; Z = [z for z in S['road']['zones'] if z['toM'] <= 2600 or z['fromM'] >= END - 2600]; lo = max(z['toM'] for z in Z if z['fromM'] < 9000); hi = min(z['fromM'] for z in Z if z['fromM'] > 9000)
    stone = [(KW, KW1, cob), (PA, PA1, cob), (KO, KO1, {**cob, 'pavedM': 4.6}), (MA, MA1, cob), (TA, TA1, cob)]; m = lo
    for a, b, q in stone: Z += [{**base, 'fromM': m, 'toM': a}, {**base, **q, 'fromM': a, 'toM': b}]; m = b
    S['road']['zones'] = sorted(Z + [{**base, 'fromM': m, 'toM': hi}], key=lambda z: z['fromM'])
    S['verge']['markers']['climbs'] = [{'name': n, 'fromM': a, 'toM': b} for n, a, b in (('Oude Kwaremont', KW, KW1), ('Paterberg', PA, PA1), ('Koppenberg', KO, KO1), ('Steenbeekdries', MA, MA1), ('Taaienberg', TA, TA1))]
    # (stone from wall to wall where houses stand close)
    S['road']['zones'] = split(S['road']['zones'], [(5205, 5805), (9555, 9745), (11085, 11290), (11335, 11930), (18340, 18565), (27185, 28075)], pavedM=8.4)
    S['road']['zones'] = split(S['road']['zones'], [(735, 800), (32234, 32299)], centre=0)      # (here the way out and the way home part by a hand's breadth: two centre lines, one beside the other)
    S['road']['zones'] = split(S['road']['zones'], [(296, 372), (32662, 32738)], centre=0, edges=False)      # (in the bend the two passes cross: no lines there)
    # the roads worn into the hills
    S['groundMesh'] = {'fineCells': 64}
    S['sunkLanes'] = [dict(fromM=18600, toM=19270, leftM=5.0, rightM=4.6, startM=4.6, slope=.79, topM=14, backM=40, easeM=90), dict(fromM=10540, toM=11060, leftM=1.9, rightM=1.6, startM=4.6, slope=.7, easeM=110), dict(fromM=13400, toM=13740, leftM=1.7, rightM=1.3, startM=4.6, slope=.75, easeM=80), dict(fromM=23440, toM=23660, leftM=2.0, rightM=2.0, startM=4.6, slope=.8, easeM=60), dict(fromM=24740, toM=25260, leftM=2.7, rightM=2.3, startM=4.4, slope=.9, easeM=90)]
    BE_, ELM, HAW, KNO, POP = ('beech0', 'beech1'), ('ash0', 'ash1'), ('hawthorn0', 'hawthorn1'), ('knotwilg0', 'knotwilg1'), ('peuplier0', 'peuplier1')
    along = lambda a, b, l, sd, sp, e, s=1.0, **o: row(a, b, l, sd, sp, e, scale=s, **{'gap': .08, **o}); S['treeRows'] = [
        along(18640, 19190, 9.2, 'left', BE_, 9.5, .95), along(18645, 19190, 9.6, 'right', BE_, 10.5, .92), along(18660, 19180, 16, 'both', ELM, 13, .9), along(18700, 19150, 24, 'both', BE_, 15, .9),      # the Koppenberg's roof
        along(19620, 20180, 8.4, 'both', BE_, 12, 1.05), along(19640, 20150, 15, 'both', BE_, 12, 1.1), along(19640, 20150, 23, 'both', BE_, 14, 1.0),      # the bluebell wood
        along(10560, 11040, 9.5, 'left', ELM, 24, .8, gap=.2), along(10600, 11000, 8.6, 'right', HAW, 13, .9, gap=.25), along(12420, 12860, 8.4, 'both', POP, 16, .85),
        along(13420, 13640, 8.8, 'left', HAW, 11, .9, gap=.3), along(23420, 23650, 9, 'both', ELM, 14, .85), along(24760, 25240, 9.4, 'left', BE_, 12, .9), along(24780, 25200, 9.6, 'right', ELM, 17, .8, gap=.2), along(11296, 11425, 9.5, 'left', ('tilleul0', 'tilleul0'), 13, .85), along(11308, 11336, 9.5, 'right', ('tilleul0', 'tilleul0'), 12, .8), along(11500, 11680, 9.5, 'left', ('tilleul0', 'tilleul0'), 15, .8, gap=.15), along(22400, 22780, 8.6, 'both', KNO, 9, .9, gap=.15)]
    # Kwaremont: the church inside the ring of the road, the inns round it
    H = lambda asset, m, sd, off, turn=0, **o: dict(asset=asset, atM=m, side=sd, offM=off, turn=turn, **o)
    S['homes'] = {'set': 'eastflanders', 'map': True, 'seed': 93, 'yardWalls': 0, 'place': [H('vl_kerk', 11452, 'left', 13, 0), H('vl_kerk', 5330, 'right', 21, 0), H('vl_kerk', 9660, 'left', 21, 0), H('vl_kerk', 27400, 'right', 21, 0), H('vl_kapel', 10455, 'right', 9.5), H('vl_kapel', 23000, 'left', 10), H('vl_kapel', 16200, 'right', 10), H('vl_kapel', 28560, 'right', 11), H('vl_herberg', 14040, 'left', 12), H('vl_herberg', 11321, 'right', 9.5), H('vl_herberg', 19330, 'right', 16), H('vl_herberg', 18579, 'left', 14.5), H('vl_kapel', 13874, 'right', 10), H('vl_kapel', 25436, 'left', 10), H('vl_duiventil', 12180, 'left', 15), H('vl_duiventil', 24420, 'right', 14),
                                                                            H('vl_hoeve', 19400, 'left', 20), H('vl_schuur', 19440, 'left', 28, 90)], 'fields': [], 'villages': []}
    S['homes']['place'] += [H(a, m, sd, off, t) for a, m, sd, off, t in (('vl_heren', 6, 'left', 34, 0), ('vl_heren', 6, 'right', 34, 0), ('vl_herberg', 22, 'left', 34, 0), ('vl_herberg', 22, 'right', 34, 0))] if 0 else []
    # the mill over the Paterberg; the water mill by the Molenbeek
    P += [put('vl_molen', 13775, 'right', 36, clearM=9, scale=1.9, rot=-12), put('vl_molen', 7760, 'right', 34, clearM=9, scale=1.5, rot=20), put('vl_molen', 21700, 'left', 30, clearM=22, scale=1.5, rot=-30), put('vl_watermolen', 22470, 'right', 21, clearM=14, rot=14)]
    P += [put('vl_wortel', m, sd, 4.9, facing=None or 'road', clearM=0, pinned=True) for m, sd in ((18740, 'left'), (18790, 'right'), (18852, 'left'), (18905, 'right'), (18960, 'left'), (19020, 'right'), (19075, 'left'), (19120, 'right'))] if 0 else []
    a, b = W.at(13060), W.at(13775, 36); S['viewLanes'] = [dict(fromM=3400, toM=3790, widthM=16)] + [dict(lat=round(a[0] + (b[0] - a[0]) * t / 12, 6), lon=round(a[1] + (b[1] - a[1]) * t / 12, 6), widthM=52) for t in range(1, 13)] + [dict(lat=q[0], lon=q[1], widthM=30) for m in range(3400, 3800, 40) for r in (24, 62, 100) for q in [W.at(m, r)]] + [dict(lat=round(t[0] + (u[0] - t[0]) * k / 90, 6), lon=round(t[1] + (u[1] - t[1]) * k / 90, 6), widthM=64) for t, u in [(W.at(30020), api['toren'])] for k in range(1, 84)]      # (the mill seen from across the valley)
    # race day: people where the race is won
    C = [crowd(20, 420, .75, 2, .9, 'Oudenaarde'), crowd(11090, 11292, .8, 1, .95, 'Kwaremont'), crowd(11500, 11700, .8, 2, .95, 'Kwaremont'), crowd(12000, 12332, .5, 2, .95, 'Oude Kwaremont'), crowd(13480, 13846, 1.0, 3, .97, 'Paterberg'),
         crowd(18740, 19240, 1.7, 4, 1.0, 'Koppenberg'), crowd(23460, 23642, .5, 2, .9, 'Stationsberg'), crowd(24960, 25344, .8, 2, .95, 'Taaienberg'), *[crowd(a, b, .05, 1, .5, 'Dorp') for a, b in ((5216, 5794), (9566, 9736), (11722, 11924), (18350, 18552), (27196, 28064))], crowd(FIN - 330, END, 1.0, 3, .96, 'Oudenaarde Markt')]
    R = BE.race(FIN, END, C, ['RONDE', 'KOPPENBERG', 'PATERBERG', 'KWAREMONT'], 30003, kom=[(12395, 'Oude Kwaremont'), (13835, 'Paterberg'), (19260, 'Koppenberg'), (25330, 'Taaienberg')])
    R.pop('startM', None); R['bankM'] = 4.4; R['tentSide'] = 'left';      # ([second round] one tent at an arch: the second stood in the finish's picture, cut by its edge)
    R['barriers'] = [{'fromM': 20, 'toM': 300}, {'fromM': END - 288, 'toM': END}]
    for c in R['crowd']:
        if c['name'] in ('Paterberg', 'Dorp', 'Koppenberg', 'Kwaremont', 'Oude Kwaremont', 'Stationsberg', 'Taaienberg'): c['barrier'] = False
        if c['name'] == 'Koppenberg': c['flags'] = .3
        if c['name'] in ('Kwaremont', 'Dorp') and c['fromM'] != 11500: c['lat'] = [4.05, 4.05]      # (at the kerb, before the benches and tables)
    S['noGantryM'] = [12600, 13980, 19850, 25700]      # (a summit has one arch)
    R['paint'] = [q for q in R['paint'] if 2000 < q['fromM'] < END - 2000]      # (the town's street is ridden both ways: words would lie upside down for one of them)
    S['raceDay'] = R
    P += [put('vl_vlaggenlijn', m, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=0) for m in (11110, 11180, 11250, 11530, 11600, 11665, 11760, 11850)]
    P += [put('vl_vaten', m, sd, l, clearM=1, rot=r) for m, sd, l, r in ((11292, 'left', 9, 20), (11496, 'left', 8, 60), (11610, 'left', 8.4, 10), (11690, 'left', 8, 40), (12130, 'right', 9, 0), (13890, 'left', 8.5, 30), (19300, 'right', 9, 20), (25380, 'left', 9, 50))]
    # [second round] the tops of the Paterberg and the Taaienberg: bunting over the road past the arch, a chapel, a terrace and barrels, a knot of people who stayed to the end
    P += [put('vl_vlaggenlijn', m, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=0) for m in (13852, 13878, 13904, 25362, 25392, 25420)] + [put('vl_terras', 13902, 'left', 11.4, clearM=1), put('vl_terras', 25404, 'right', 11.4, clearM=1), put('vl_vaten', 13866, 'right', 8.6, clearM=1, rot=40), put('vl_vaten', 25426, 'right', 8.8, clearM=1, rot=10)]
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [dict(atM=m, side=sd, lat=l, alongM=a, count=n, pose=p, face='road') for m, sd, l, a, n, p in ((13868, 'left', [5.2, 7.4], 9, 12, 'cheer'), (13866, 'right', [5.4, 7.6], 6, 8, 'cheer'), (13902, 'left', [9.6, 13], 6, 8, 'mixed'), (25388, 'left', [5.2, 7.4], 9, 12, 'cheer'), (25404, 'right', [9.6, 13], 6, 9, 'mixed'), (25426, 'right', [5.6, 7.8], 5, 7, 'cheer'))]
    S['fanSmoke'] = [dict(atM=m, right=r, color=c, highM=5.5) for m, r, c in ((18850, -7.5, '#f0c419'), (18935, 7.6, '#2b2b2d'), (19040, -7.8, '#f0c419'), (19130, 7.6, '#f0c419'), (19190, -7.4, '#2b2b2d'), (13760, 9, '#f0c419'))]
    S['groundFlocks'] = [dict(atM=19262, side='right', lat=11, count=46, spreadM=7, riseM=70, span=.62, body='#8f98a6', back='#b9c0cb', wing='#d5dae2'), dict(atM=12195, side='left', lat=14, count=30, spreadM=6, riseM=60, span=.62)]
    S['boards'] = [b for b in S['boards'] if b['atM'] not in (10650, 12880, 18280, 22180, 24280)] + [BE.info(KW - 110, 'Oude Kwaremont', '2,2 km', 'kasseien'), BE.info(PA - 90, 'Paterberg', '360 m', '13 %'), BE.info(18575, 'Koppenberg', '600 m', '22 %'), BE.info(MA - 90, 'Steenbeekdries', '700 m'), BE.info(TA - 90, 'Taaienberg', '530 m', '16 %'), BE.town(5190, 'Melden'), BE.town(9545, 'Berchem'), BE.town(11070, 'Kwaremont'), BE.town(27170, 'Etikhove')]
    for q in S['boards']: q['front'] = True
