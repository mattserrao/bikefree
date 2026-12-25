"""The water: each fall another kind, and one that the whole ride is about."""
FALLS = [      # metre, what it is
    dict(atM=4200, aboveM=12, wideM=3.2, fromLat=4.6, highM=11, toLat=3.0, thick=.5, spray=.9),
    dict(atM=9538, wideM=6.5, fromLat=4.8, highM=9, toLat=3.4, thick=.42, spray=.8),
    dict(atM=11380, wideM=9, fromLat=-1.0, highM=8.6, toLat=-4.3, deepM=2.6, thick=.45, spray=1),
    dict(atM=13160, wideM=3.8, fromLat=4.6, highM=12, toLat=2.6, thick=.6, spray=.9),
    dict(name='San Juan', atM=18672, wideM=20, fromLat=-2.3, highM=12.4, aboveM=96, toLat=-4.5, downM=80, deepM=7, thick=.74, spray=1.7, mist=1),
    dict(atM=19004, wideM=6, fromLat=4.7, highM=12, toLat=2.0, deepM=2.2, thick=.6, spray=1.1, aboveM=30),
    dict(name='Río Carmen', atM=22792, wideM=6, fromLat=9.5, highM=13, toLat=7.6, under=True, straight=True, thick=.6, spray=0),
    dict(atM=21874, wideM=11, fromLat=-1.2, highM=9.2, aboveM=34, toLat=-4.3, deepM=3, thick=.34, spray=.9),
    dict(atM=24212, wideM=3.6, fromLat=4.7, highM=12, toLat=1.2, thick=.55, spray=1),
]


def apply(S, api):
    S['mountainRoad']['waterfalls'] = []; S['mountainRoad'].pop('culverts', None); S['ledgeFalls'] = [{'side': 'left', 'edgeM': 3.75, 'downM': 26, 'name': 'Cascada', **f} for f in FALLS]
    S['ledgeRock']['bare'] = [[f['atM'] - f['wideM'] * .62, f['atM'] + f['wideM'] * .62] for f in FALLS]
    S['road']['soaked'] = [[13800, 23300, .42, 700]] + [[f['atM'] - f['wideM'] * .5, f['atM'] + f['wideM'] * .5, 1, 9] for f in FALLS if not f.get('under')]      # (black under each fall, ruts full of water in the cloud)
