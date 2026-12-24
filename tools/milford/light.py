"""Low cloud and a wet road from the boats to The Chasm, breaking up under the walls; out of Homer Tunnel into the sun.
The engine's side of it is the "milford" line in js/engine/routes.js (fogSky, rideLook, bore)."""


def apply(S, api):
    T0, T1 = api['T0'], api['T1']
    S['weather'].update(presets=['clear', 'clouds', 'rain'], labels={'clear': 'Mist, then sun', 'rain': 'Seven metres a year', 'clouds': 'Cloud in the valley'}, mist={'fromM': 500, 'rampM': 900, 'toM': 9900, 'fadeM': 3000, 'amount': .75, 'closeM': 90, 'grey': .7})
    t = S['mountainRoad']['tunnels'][0]; t.update(hewn={'lampM': 46}, rock=['#6b6f6b', '#737772', '#616561'])
    S['finishView'].update(bearingDeg=292, side='left', liftM=9, pushM=6, pitchDeg=4)      # back at the hole in the mountain, and the water coming down round it
    S['paving'][0]['toM'], S['paving'][1]['fromM'] = 80, api['FIN'] - 30
    for q in S['paving']: q['mesh'] = False      # trodden ground at the start and the finish, no slab with a sawn edge
