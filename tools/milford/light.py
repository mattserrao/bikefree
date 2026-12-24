"""Low cloud and a wet road from the boats to The Chasm, breaking up under the walls; out of Homer Tunnel into the sun.
The engine's side of it is the "milford" line in js/engine/routes.js (fogSky, rideLook, bore)."""


def apply(S, api):
    T0, T1 = api['T0'], api['T1']
    S['weather'].update(presets=['clear', 'clouds', 'rain'], labels={'clear': 'Mist, then sun', 'rain': 'Seven metres a year', 'clouds': 'Cloud in the valley'}, mist={'fromM': -560, 'rampM': 1150, 'toM': 9900, 'fadeM': 3000, 'amount': .75, 'closeM': 90, 'grey': .7})
    # the way out of the tunnel is kept clear: no arch in it, people from the first bend on
    S['raceDay']['kom'] = []; S['raceDay']['noCrowd'] = [[T0 - 30, T1 + 8]]
    S['raceDay']['crowd'] += [{'fromM': a, 'toM': b, 'perM': p, 'rows': r, 'flags': .1, 'orange': .12, 'cheer': .8, 'name': n} for a, b, p, r, n in ((3490, 3540, .16, 1, 'Tūtoko'), (9440, 9490, .14, 1, 'The Chasm'), (14590, 14650, .16, 1, 'The shelter'), (T1 + 12, api['FIN'] - 240, .8, 2, 'Into the light'))]
    S['mountainRoad']['guardwalls'] = [{**g, 'minRunM': 60} for g in S['mountainRoad']['guardwalls']]
    # one run of road paint to the line: where two met, one slogan lay on another
    pt = S['raceDay']['paint']; S['raceDay']['paint'] = [q for q in pt if q['toM'] < T1] + [{**pt[-1], 'fromM': min(q['fromM'] for q in pt if q['fromM'] > T1)}]
    t = S['mountainRoad']['tunnels'][0]; t.update(hewn={'lampM': 46}, rock=['#6b6f6b', '#737772', '#616561'])
    S['finishView'].update(bearingDeg=292, side='left', liftM=9, pushM=6, pitchDeg=4)      # back at the hole in the mountain, and the water coming down round it
    S['paving'][0]['toM'], S['paving'][1]['fromM'] = 80, api['FIN'] - 30
    for q in S['paving']: q['mesh'] = False      # trodden ground at the start and the finish, no slab with a sawn edge
