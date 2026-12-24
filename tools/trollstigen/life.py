"""Small finds and who lives here: a troll the sun turned to stone, hay on its racks, the summer farm's goats and its smoke, an angler on the Istra."""


def apply(S, api):
    P, put, up, R = S['place'], api['put'], api['up'], api['R']
    P[:] = [q for q in P if not (q['asset'] == 'no_troll' and q.get('atM') in (13786, api['FIN'] - 168) or q['asset'] == 'no_sau' and q.get('atM') == 11240 or q['asset'] in ('no_urb', 'no_ur') and abs(q.get('atM', 0) - 12520) < 34)]
    sd = up(12520); P.append(put('tr_hode_crag', 12520, sd, 14.5, rot=(52 if sd == 'right' else -52), scale=1.2, clearM=9, keep=True, y=-2.6))
    for m0, sd, n, l in ((5330, 'left', 3, 13), (5690, 'right', 3, 15), (6850, 'right', 4, 14), (7180, 'right', 3, 14), (8480, 'left', 3, 14), (9215, 'right', 4, 15), (10240, 'right', 4, 14), (10905, 'right', 3, 14), (11480, 'right', 3, 15)):
        P += [put('tr_hesje', m0 + k * 13.5, sd, l + r * 8, facing='along', rot=90 + (k * 37 + r * 11) % 9 - 4, unlessBuilt=5, clearM=4) for k in range(n) for r in (0, 1)]
    P += [put('tr_stein_crag', m, sd, l, facing='along', rot=r, scale=k, clearM=5, unlessBuilt=5, y=-.9) for m, sd, l, r, k in ((3560, 'right', 15, 30, .8), (3900, 'right', 16, 200, 1.0), (7420, 'right', 15, 80, 1.0), (7990, 'left', 14, 10, .9), (8260, 'left', 14, 300, 1.15), (8900, 'left', 15, 140, .9), (10060, 'left', 15, 60, 1.0), (10620, 'left', 14, 220, .9), (11760, 'left', 13.5, 20, 1.2), (12060, 'left', 14, 110, 1.0), (12950, 'left', 14, 250, 1.25), (13420, 'left', 14, 40, 1.1), (13660, 'right', 15, 170, 1.2))]
    P += [put('tr_ved', m, sd, l, facing='along', rot=90, unlessBuilt=4, clearM=3) for m, sd, l in ((7640, 'left', 10.5), (8050, 'right', 10.5), (8690, 'left', 10.5), (8699, 'left', 10.5), (10480, 'right', 10.5), (12240, 'right', 10.5))]
    for q in P:      # (the old pale blocks: dark ones with moss on, from the same wall)
        if q['asset'] in ('no_ur', 'no_urb', 'no_bergvegg'): q.update(asset='tr_stein_crag', scale=round(.42 + .3 * R.random(), 2), rot=R.randrange(360)); q.pop('roadYM', None); q.pop('lean', None); q['y'] = -.6
    S['herdSpots'] = [dict(atM=11238, side='right', lat=13, kind=['goatWhite', 'goatBrown'], count=9, spreadM=9, walk=.2), dict(atM=11290, side='left', lat=11, kind=['goatWhite', 'goatBrown'], count=4, spreadM=5, walk=.1), dict(atM=17560, side='right', lat=9, kind=['goatBrown', 'goatWhite'], count=3, spreadM=3, walk=0)]
    S['fanSmoke'] = [dict(atM=11264, right=25, color='#c9ccc9', highM=10, wideM=2.2)]
    S['roadsidePeople'] = [dict(atM=13176, side='right', lat=[11.5, 12.5], alongM=1.5, count=1, pose='talk', face='away'), dict(atM=11226, side='right', lat=[15, 18], alongM=5, count=2, pose='talk', face='around'), dict(atM=5236, side='right', lat=[13, 15], alongM=4, count=2, pose='cheer', face='road'), dict(atM=6500, side='right', lat=[11, 13], alongM=5, count=3, pose='cheer', face='road'), dict(atM=2380, side='right', lat=[12, 14], alongM=4, count=2, pose='cheer', face='road')]
    P.append(put('tr_stang', 13176, 'right', 13.1, facing='away' if False else 'along', rot=0, clearM=0, overRoad=True))
    S['life'].update(eagles=3, ravens=4)
