"""Late gold in the valley, the sun gone behind the wall at its foot, blue hour and lamps on the folded road, the last red behind the araucarias (the owner's choice). The engine's side is the "rastro" entry in js/engine/routes.js (rideLight, fogSky); here is what phones have, the cloud that lifts, the road."""
from . import plan as P, way as W

CLEAR = 17690      # by here the mist on the road has gone


def apply(S, api):
    END = api['END']; S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 19, 'az': 283}, 'shade': [1, .66], 'windowM': 6000, 'tune': {'elev': 19, 'az': 283, 'top': '#3f74b8', 'horizon': '#f6d3a6', 'sun': '#ffd09a', 'hemiSky': '#e9e8ee', 'hemiGround': '#a59a80', 'hemiI': 1.6, 'sunI': 2.8, 'exposure': 1.1}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Last gold, then lamplight', 'clouds': 'Grey over the Serra', 'rain': 'Rain on the wall'}, 'mist': {'fromM': 16420, 'rampM': 420, 'toM': CLEAR, 'fadeM': 60, 'amount': .55, 'closeM': 800, 'grey': .4}}
    S['atmosphere'].update(fogNearM=6000, fogFarM=80000, haze=.18); S['vista']['haze'] = {'strength': .3, 'rangeM': 15000, 'falloffM': 1400, 'blue': .4}; S['vista'].setdefault('clouds', {}); S['vista']['clouds'] = {**S['vista']['clouds'], 'minM': 12000, 'maxM': 22000}
    # the bank before the wall: whole until the bend at km 17.7, then it tears from its foot upward while the lamps come on
    c = W.at(20450); S['cloudVeil'] = {'lat': round(c[0], 6), 'lon': round(c[1], 6), 'along': [900, 620, 20], 'highM': [985, 1400], 'sizeM': [150, 330], 'count': 72, 'dense': .95, 'windDeg': 20, 'mps': 5, 'acrossM': 900, 'keys': [[15600, .85], [17690, 1], [17808, 0]], 'liftM': 260}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.05, 'warm': .05, 'pavedM': 6.8, 'centre': 1, 'patches': .2, 'edges': False, **o}
    S['road'] = {**S['road'], 'zones': [z(0, P.TOWN[1], patches=.35), z(P.TOWN[1], 16300), z(16300, END, surface='fresh', tone=2.1, warm=.10, pavedM=6.4, patches=0)], 'damp': [[0, 0], [12950, 0], [13450, .5], [16150, .5], [16330, 0], [END, 0]]}
