"""The water: each fall another kind, and one that the whole ride is about."""
FALLS = [      # metre, what it is
    dict(atM=4200, wideM=3.2, fromLat=4.6, highM=11, toLat=3.0, thick=.5, spray=.9),
    dict(atM=9538, wideM=6.5, fromLat=4.8, highM=9, toLat=3.4, thick=.42, spray=.8),
    dict(atM=11380, wideM=9, fromLat=-1.0, highM=8.6, toLat=-3.0, thick=.38, spray=1),
    dict(atM=13160, wideM=2.4, fromLat=4.6, highM=12, toLat=2.6, thick=.6, spray=.9),
    dict(name='San Juan', atM=18672, wideM=15, fromLat=-2.3, highM=12.4, aboveM=78, toLat=-3.4, downM=34, thick=.62, spray=1.7, mist=1),
    dict(atM=19004, wideM=4.5, fromLat=4.7, highM=12, toLat=2.0, thick=.6, spray=1.1, aboveM=30),
    dict(atM=22784, wideM=5, fromLat=9, highM=11, toLat=7.5, thick=.6, spray=1),
    dict(atM=24212, wideM=3.6, fromLat=4.7, highM=12, toLat=1.2, thick=.55, spray=1),
]


def apply(S, api):
    S['mountainRoad']['waterfalls'] = []; S['ledgeFalls'] = [{'side': 'left', 'edgeM': 3.75, 'downM': 26, 'name': 'Cascada', **f} for f in FALLS]
    S['ledgeRock']['bare'] = [[f['atM'] - f['wideM'] * .62, f['atM'] + f['wideM'] * .62] for f in FALLS]
    S['road']['soaked'] = [[13800, 23300, .42, 700]] + [[f['atM'] - f['wideM'] * .5, f['atM'] + f['wideM'] * .5, 1, 9] for f in FALLS]      # (black under each fall, ruts full of water in the cloud)
