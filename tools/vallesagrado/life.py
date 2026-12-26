"""What moves: condors in the narrows, doves going up from the fields, other riders; the steam train beside the river; and what the ride check reads as this road's sights."""
from . import land, peak, way


def apply(S, api):
    S['life']['movers'] = [{'kind': 'gliders', 'kit': 'mv_condor', 'label': 'condors in the narrows', 'center': list(way.at(m, l)), 'altAbs': round(way.ele(m) + h), 'count': n, 'alt': [-4, 8], 'r': [20, 42], 'spread': 16, 'speed': 9, 'bob': 3, 'bank': .3, 'scale': 1.7, 'when': 'day'} for m, l, h, n in ((13960, -46, 26, 2), (14620, -60, 24, 2), (16780, -70, 28, 2))]
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': 26, 'spreadM': 9, 'riseM': 15, 'span': .62, 'body': '#8f8a86', 'back': '#6f6a68', 'wing': '#4c4846'} for m, sd, l in ((1520, 'right', 13), (4340, 'left', 13), (9950, 'left', 13), (16560, 'right', 13))]
    S['company'] = 4; S['life'].pop('cows', None)
    for q in S['place']:
        if q['asset'] == 'an_tren': q['rot'] = 90
    from . import layout
    S['herdSpots'] = [{'atM': m, 'side': 'right' if sd > 0 else 'left', 'lat': 15, 'kind': ['llama', 'llamaBrown'] if k == 'llama' else k, 'count': n, 'spreadM': 8, 'walk': .2, 'scale': 1.1} for m, sd, k, n in layout.HERDS]
