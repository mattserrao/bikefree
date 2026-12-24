"""The three towers, where the ride looks at them, and the hour: late sun over the lake, gold on the way up, rose on the towers at the finish."""
from trecime import massif


def apply(S, api):
    la, lo = massif.HERE; S['place'] = [p for p in S['place'] if p['asset'] != 'it_cime'] + [api['pinned']('tc_cime', la, lo, 0, yAbs=2000, scale=20, clearM=0)]
    # the glow: the sun's last red on the rock, first on their heads, then down to their feet
    S['summitLight'] = {'azDeg': 262, 'upDeg': 10, 'color': '#ff5b3a', 'softM': 150, 'assets': 'tc_cime', 'keys': [[0, 3400, 0], [4600, 3150, 0], [5600, 2850, .9], [6700, 2560, 1.7], [7560, 2420, 2.6]]}
    # Lake Misurina, still: the towers stand in it upside down while the road runs along the shore
    S['stillLake'] = {'lat': 46.5820, 'lon': 12.2547, 'fromM': 0, 'toM': 430, 'easeM': 70, 'ripple': 1}
