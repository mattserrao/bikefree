"""Km 14–22.4: the rise through wind-bent lenga, the crest at km 16.6 where the whole wall stands open, the Río de las Vueltas far below on the right, rock under the last hills."""
from chalten.steppe import FLAG, SCRUB, DEAD


def apply(S, api):
    put, row = api['put'], api['row']; P = S['place']
    # the wood of the rise: thin at first, close by km 15, ending all at once below the crest
    S['treeRows'] += [row(14260, 14700, 12, 'both', FLAG, 17, latToM=60, gap=.12), row(14700, 16330, 8.8, 'both', FLAG, 6.5, latToM=15, gap=.05, scale=1.15), row(14700, 16330, 16, 'both', FLAG, 7, latToM=64, gap=.08, scale=1.05), row(14300, 16300, 10.5, 'both', SCRUB, 13, latToM=40, gap=.12), row(14900, 16250, 22, 'both', DEAD, 38, latToM=60, gap=.1), row(16330, 16480, 12, 'both', SCRUB, 9, latToM=40, gap=.1, scale=.8)]
    # after it the plain again: single flags left, nothing before the valley on the right
    S['treeRows'] += [row(17000, 20600, 20, 'left', FLAG, 150, latToM=110, gap=.2), row(16900, 22200, 14, 'left', SCRUB, 46, latToM=70, gap=.2), row(16950, 20800, 13, 'right', SCRUB, 90, latToM=60, gap=.3, scale=.7), row(19300, 19450, 15, 'left', FLAG, 11, latToM=60, gap=.1, scale=1.15), row(20950, 22250, 13, 'both', FLAG, 42, latToM=60, gap=.15), row(21000, 22250, 12, 'both', SCRUB, 24, latToM=50, gap=.15)]
    for k, m in enumerate(range(14420, 22300, 300)):
        sd = 'left' if 16700 < m < 21000 else ('left', 'right')[(k * 5 // 3) % 2]; m += (k * 83) % 120
        if 16500 < m < 16720 or 22200 < m: continue
        P.append(put(('ch_rock', 'ch_rockb')[k % 2], m, sd, 14 + (k * 7) % 13 + (3 if k % 2 == 0 else 0), clearM=9, unlessBuilt=6, rot=(k * 47) % 60 - 30, scale=round(.85 + .22 * ((k * 3) % 4), 2)))
    # the crest: a shelter, two walkers who have been here since before light
    P += [put('ch_reparo', 17120, 'left', 13.5, clearM=6), put('pt_camioneta', 17096, 'left', 7.5, clearM=3, facing='along')]
    S['roadsidePeople'] += [{'atM': 17122, 'side': 'left', 'lat': [10.8, 12.8], 'alongM': 2.4, 'count': 4, 'pose': 'mixed', 'face': 'away', 'kids': 0}, {'atM': 21700, 'side': 'right', 'lat': [8.5, 9.6], 'alongM': 3, 'count': 3, 'pose': 'cheer', 'face': 'road', 'kids': 0}]
    P += [put('pt_condor', m, sd, l, y=h, scale=1.5) for m, sd, l, h in ((15350, 'left', 17, 15), (16900, 'right', 26, 13), (19750, 'right', 30, 9))]
