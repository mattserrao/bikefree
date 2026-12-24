"""Small finds and who lives here: a troll the sun turned to stone, hay on its racks, the summer farm's goats and its smoke, an angler on the Istra."""


def apply(S, api):
    P, put, R = S['place'], api['put'], api['R']
    P[:] = [q for q in P if not (q['asset'] == 'no_troll' and q.get('atM') in (13786, api['FIN'] - 168) or q['asset'] == 'no_sau' and q.get('atM') == 11240 or q['asset'] in ('no_urb', 'no_ur') and abs(q.get('atM', 0) - 12520) < 34)]
    sd = 'left'; P.append(put('tr_fallshode_crag', 12524, sd, 12.4, rot=(50 if sd == 'right' else -50), scale=1.5, clearM=3, keep=True, overRoad=True, y=-3.5))
    for m0, sd, n, l in ((5330, 'left', 3, 13), (5690, 'right', 3, 15), (6850, 'right', 4, 14), (7180, 'right', 3, 14), (8480, 'left', 3, 14), (9215, 'right', 4, 15), (10240, 'right', 4, 14), (10905, 'right', 3, 14)):
        P += [put('tr_hesje', m0 + k * 13.5, sd, l + r * 8, facing='along', rot=90 + (k * 37 + r * 11) % 9 - 4, unlessBuilt=5, clearM=4) for k in range(n) for r in (0, 1)]
    P += [put('tr_fallstein_crag', m, sd, l, facing='along', rot=r, scale=k, clearM=5, unlessBuilt=5, y=round(-1.5 * k, 2)) for m, sd, l, r, k in ((3560, 'right', 15, 30, .8), (3900, 'right', 16, 200, 1.0), (7420, 'right', 15, 80, 1.0), (7990, 'left', 14, 10, .9), (8260, 'left', 14, 300, 1.15), (8900, 'left', 15, 140, .9), (10620, 'left', 14, 220, .9), (11690, 'left', 15, 20, 1.1), (12950, 'left', 14, 250, 1.25), (13420, 'left', 14, 40, 1.1))]
    P += [put('tr_ved', m, sd, l, facing='along', rot=90, unlessBuilt=4, clearM=3) for m, sd, l in ((7640, 'left', 10.5), (8050, 'right', 10.5), (8690, 'left', 10.5), (8699, 'left', 10.5), (10480, 'right', 10.5))]
    # the old pale blocks: dark ones with moss on, from the same wall; clear of the road, none hanging over a steep place or before the rock of the bends
    old = [q for q in P if q['asset'] in ('no_ur', 'no_urb', 'no_bergvegg')]; P[:] = [q for q in P if q not in old]
    for q in old:
        m = q.get('atM', 0); k = round(.42 + .3 * R.random(), 2)
        if 13500 < m < 18860 or any(abs(m - x) < 16 for x in (11560, 11600, 12080, 12115, 12150, 12340, 12410, 12448, 12485, 12500)): continue
        P.append(put('tr_fallstein_crag', m, q['side'], round(max(q['lateralM'], 7.4 + 4.6 * k), 1), facing='along', rot=R.randrange(360), scale=k, clearM=3, y=round(-1.5 * k, 2)))
    P += [put('tr_fallstein_crag', m, 'right', l, facing='along', rot=(m * 7) % 360, scale=k, clearM=0, keep=True, y=round(-1.0 * k, 2)) for m, l, k in ((13075, 26, .55), (13098, 16.5, .42), (13120, 25, .6), (13148, 14.2, .45), (13160, 24, .4), (13196, 27, .6), (13212, 16, .42), (13238, 26, .5), (13262, 33, .7), (13300, 24, .45), (13330, 32, .55), (14470, 50, .7), (14500, 40, .5), (14530, 51, .6), (14600, 49, .5), (14690, 30, .5), (14716, 43, .7), (14760, 42, .5))]
    S['herdSpots'] = [dict(atM=11238, side='right', lat=13, kind=['goatWhite', 'goatBrown'], count=9, spreadM=9, walk=.2), dict(atM=11290, side='left', lat=11, kind=['goatWhite', 'goatBrown'], count=4, spreadM=5, walk=.1), dict(atM=17560, side='right', lat=9, kind=['goatBrown', 'goatWhite'], count=3, spreadM=3, walk=0)]
    S['fanSmoke'] = [dict(atM=11264, right=25, color='#c9ccc9', highM=10, wideM=2.2)]
    walk = [(620, 'left', 8.5), (1260, 'right', 8), (4320, 'left', 8.5), (5900, 'right', 8), (7660, 'left', 9), (8160, 'right', 8.5), (8890, 'left', 8.5), (10270, 'right', 8.5), (10690, 'left', 9), (11655, 'right', 8.2), (11905, 'right', 8.2), (12890, 'right', 8.2), (14010, 'right', 7.4)]
    P += [put('no_telt', m, 'right', l, rot=r, unlessBuilt=5, clearM=4) for m, l, r in ((9994, 15, 20), (10006, 19, 70), (10017, 14.5, 130), (10031, 18, 10))] + [put('no_bilb' if k else 'no_bil', m, sd, 7.2, facing='along', unlessBuilt=3, clearM=2) for k, (m, sd) in enumerate(((7925, 'left'), (10024, 'right'), (11640, 'right')))]
    S['roadsidePeople'] = [dict(atM=m, side=sd, lat=[l, l + 1.5], alongM=3, count=2, pose='cheer' if k % 3 else 'talk', face='road' if k % 3 else 'around') for k, (m, sd, l) in enumerate(walk)] + [dict(atM=13176, side='right', lat=[11.5, 12.5], alongM=1.5, count=1, pose='talk', face='away'), dict(atM=11226, side='right', lat=[15, 18], alongM=5, count=2, pose='talk', face='around'), dict(atM=5236, side='right', lat=[13, 15], alongM=4, count=2, pose='cheer', face='road'), dict(atM=6500, side='right', lat=[11, 13], alongM=5, count=3, pose='cheer', face='road'), dict(atM=2380, side='right', lat=[12, 14], alongM=4, count=2, pose='cheer', face='road')]
    P += [put('tr_fallstein_crag', m, 'right', 13, facing='along', rot=r, scale=k, clearM=7, y=round(-1.1 * k, 2)) for m, r, k in ((11860, 40, 1.7), (12235, 250, 1.5))]      # (blocks as big as a hut, come down off the wall)
    P.append(put('tr_stang', 13176, 'right', 13.1, facing='away' if False else 'along', rot=0, clearM=0, overRoad=True))
    S['life'].update(eagles=3, ravens=4)
