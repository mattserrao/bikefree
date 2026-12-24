"""Sunrise with the valleys full of fog, the road dipping into it twice, the last cloud closing at km 20.4 and tearing open at km 21 on the viaduct, then clear gold.
The engine's side is the "linncove" line in js/engine/routes.js (rideLight; fogSky: where the bank lies thick or opens)."""
from . import BRIDGES


def apply(S, api):
    S['weather'].update(presets=['clear', 'clouds', 'rain'], labels={'clear': 'Sunrise over the valley fog', 'clouds': 'Clouds on the ridge', 'rain': 'October rain'}, mist={'fromM': 1650, 'rampM': 700, 'toM': 21200, 'fadeM': 110, 'amount': .8, 'grey': .4})
    S['cloudSea'] = {'topM': 1082, 'reliefM': 62, 'cover': 1, 'power': .74, 'windMps': 2.4, 'windDeg': 70, 'lit': '#ffe6c8', 'shade': '#8a9cbc', 'rim': '#ffcf94', 'visibilityM': 60000, 'reachM': 60000, 'nearM': 12000, 'nearGround': True, 'aboveM': [1105, 1142], 'riseM': [1190, 1300, 1172]}
    S['cloudShreds'] = {'fromM': 20380, 'toM': 21170, 'windDeg': 60, 'mps': 7, 'count': 170, 'sizeM': [24, 66], 'highM': [0, 66], 'acrossM': 420, 'amount': 1}
    # the small bridges wear the parkway's stone: a plain deck here, the walls in chapters.py
    for b in S['bridges']:
        if b['toM'] < 20000: b['style'] = 'quay'
