"""Km 14–22.4: the rise through wind-bent lenga, the crest at km 16.6 where the whole wall stands open, the Río de las Vueltas far below on the right, rock under the last hills."""
from chalten.steppe import FLAG, SCRUB, DEAD


def apply(S, api):
    put, row = api['put'], api['row']; P = S['place']
    # the wood of the rise: thin at first, close by km 15, ending all at once below the crest
    S['treeRows'] += [row(14260, 14700, 12, 'both', FLAG, 17, latToM=60, gap=.12), row(14700, 16330, 8.8, 'both', FLAG, 6.5, latToM=15, gap=.05, scale=1.15), row(14700, 16330, 16, 'both', FLAG, 7, latToM=64, gap=.08, scale=1.05), row(14300, 16300, 10.5, 'both', SCRUB, 13, latToM=40, gap=.12), row(14900, 16250, 22, 'both', DEAD, 38, latToM=60, gap=.1), row(16330, 16480, 12, 'both', SCRUB, 9, latToM=40, gap=.1, scale=.8)]
    # after it the plain again: single flags left, nothing before the valley on the right
    S['treeRows'] += [row(17000, 20600, 20, 'left', FLAG, 150, latToM=110, gap=.2), row(16900, 22200, 14, 'left', SCRUB, 46, latToM=70, gap=.2), row(16950, 20800, 13, 'right', SCRUB, 90, latToM=60, gap=.3, scale=.7), row(20260, 20560, 11, 'left', FLAG, 8, latToM=60, gap=.08, scale=1.15), row(21020, 21420, 10.5, 'both', FLAG, 9, latToM=46, gap=.1, scale=1.1), row(19300, 19450, 15, 'left', FLAG, 11, latToM=60, gap=.1, scale=1.15), row(20950, 22250, 13, 'both', FLAG, 42, latToM=60, gap=.15), row(21000, 22250, 12, 'both', SCRUB, 24, latToM=50, gap=.15)]
    for k, m in enumerate(range(14420, 22300, 300)):
        sd = 'left' if 16700 < m < 21000 else ('left', 'right')[(k * 5 // 3) % 2]; m += (k * 83) % 120
        if 14900 < m < 17150 or 18350 < m < 18550 or 18900 < m < 19050 or 22200 < m: continue
        P.append(put(('ch_rock', 'ch_rockb')[k % 2], m, sd, 14 + (k * 7) % 13 + (3 if k % 2 == 0 else 0), clearM=9, unlessBuilt=6, rot=(k * 47) % 60 - 30, scale=round(.85 + .22 * ((k * 3) % 4), 2)))
    # km 18.1-18.4: a tongue of the wood in a gully down to the river, among whalebacks of granite
    S['treeRows'] += [row(18090, 18420, 10.5, 'right', FLAG, 8, latToM=62, gap=.08, scale=1.12), row(18120, 18380, 11, 'left', FLAG, 15, latToM=34, gap=.12, scale=1.0), row(18090, 18420, 10, 'right', SCRUB, 12, latToM=50, gap=.1)]
    P[:] = [p for p in P if not (p.get('atM') and 18060 < p['atM'] < 18440 and (p.get('piece') or p.get('model') or '').startswith('ch_rock'))]
    P += [put(n, m, sd, l, clearM=9, rot=t, scale=c) for n, m, sd, l, t, c in (('ch_rock', 18105, 'left', 19, 15, 1.2), ('ch_rockb', 18170, 'right', 15, -20, 1.0), ('ch_rock', 18290, 'right', 21, 30, 1.25), ('ch_rockb', 18365, 'left', 16, 40, 1.1))]
    # the crest: a shelter, two walkers who have been here since before light
    P += [put('ch_reparo', 17560, 'left', 13.5, clearM=6), put('pt_camioneta', 17530, 'left', 7.5, clearM=3, facing='along')]
    S['roadsidePeople'] += [{'atM': 17562, 'side': 'left', 'lat': [10.8, 12.8], 'alongM': 2.4, 'count': 4, 'pose': 'mixed', 'face': 'away', 'kids': 0}, {'atM': 21700, 'side': 'right', 'lat': [8.5, 9.6], 'alongM': 3, 'count': 3, 'pose': 'cheer', 'face': 'road', 'kids': 0}]
    P += [put('pt_condor', m, sd, l, y=h, scale=1.5) for m, sd, l, h in ((15350, 'left', 17, 15), (16900, 'left', 16, 14), (19750, 'right', 30, 9))]
    # a herder's hut on the high side of the valley, its poplars bowed over it
    P += [put('pt_casab', 19130, 'left', 22, clearM=12), put('ch_corrales', 19172, 'left', 26, clearM=13), put('ch_molino', 19104, 'left', 20, clearM=4), put('pt_gaucho', 19150, 'left', 15, clearM=4)]; S['treeRows'].append(row(19100, 19165, 40, 'left', ('alamo0', 'alamo1'), 6)); S['herdSpots'].append({'atM': 19172, 'side': 'left', 'lat': 32, 'kind': 'sheep', 'count': 20, 'spreadM': 7, 'walk': .05, 'scale': 1.1})
