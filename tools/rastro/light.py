"""Late gold in the valley, the sun gone behind the wall at its foot, blue hour and lamps on the folded road, the last red behind the araucarias (the owner's choice). The engine's side is the "rastro" entry in js/engine/routes.js (rideLight, fogSky); here is what phones have, the cloud that lifts, the road."""
from . import plan as P, way as W

CLEAR = 17690      # by here the mist on the road has gone


def apply(S, api):
    END = api['END']; S['timeOfDay'] = 'golden'; S['lighting'] = {'tune': {'elev': 19, 'az': 283, 'top': '#3f74b8', 'horizon': '#f6d3a6', 'sun': '#ffd09a', 'hemiSky': '#e9e8ee', 'hemiGround': '#a59a80', 'hemiI': 1.6, 'sunI': 2.8, 'exposure': 1.1}}
    # (phones: the same evening in five steps; the engine has its own, in js/engine/routes.js)
    S['rideLight'] = [{'fromM': a, 'toM': b, 'to': q} for a, b, q in ((6500, 12000, {'elev': 11, 'az': 281, 'top': '#4a72b0', 'horizon': '#ffc88e', 'sun': '#ffbc78', 'sunI': 2.4}), (12600, 16300, {'elev': 5, 'az': 279, 'top': '#4a62a4', 'horizon': '#f0a880', 'sun': '#ffa86c', 'sunI': 1.3, 'hemiSky': '#c4bcd6', 'hemiGround': '#88846c', 'hemiI': 2.0, 'exposure': 1.22}),
        (16400, 18000, {'elev': 7, 'az': 281, 'top': '#4668a8', 'horizon': '#c8b4b4', 'sun': '#f0d0b0', 'sunI': 1.7, 'hemiSky': '#c0d0de', 'hemiGround': '#94a080', 'hemiI': 2.6, 'exposure': 1.32}), (19000, 23200, {'elev': 7, 'top': '#365492', 'horizon': '#b0a4b8', 'sun': '#d0d0d8', 'sunI': 1.4, 'hemiSky': '#b4c6dc', 'hemiGround': '#8c987c', 'hemiI': 2.5, 'exposure': 1.3}))]
    S['palette'] = {**S['palette'], 'rock': '#5f6256', 'cliff': '#51554a', 'cutRock': '#5c6052', 'scree': '#6a6a5a', 'forest': '#26472a', 'canopy': '#234626', 'grass': '#577a38', 'meadow': '#648440'}
    S['suite']['trees']['guayacan0'] = 'gualanday'      # (phones: violet in flower, as the hills are in the engine; its own is yellow)
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Last gold, then lamplight', 'clouds': 'Grey over the Serra', 'rain': 'Rain on the wall'}, 'mist': {'fromM': 16420, 'rampM': 420, 'toM': CLEAR, 'fadeM': 60, 'amount': .55, 'closeM': 800, 'grey': .4}}
    S['atmosphere'].update(fogNearM=6000, fogFarM=80000, haze=.18); S['vista']['haze'] = {'strength': .3, 'rangeM': 15000, 'falloffM': 1400, 'blue': .4}; S['vista'].setdefault('clouds', {}); S['vista']['clouds'] = {**S['vista']['clouds'], 'minM': 12000, 'maxM': 22000}
    # the bank before the wall: whole until the bend at km 17.7, then it tears from its foot upward while the lamps come on
    c = W.at(20450); S['cloudVeil'] = {'lat': round(c[0], 6), 'lon': round(c[1], 6), 'along': [900, 620, 20], 'highM': [985, 1400], 'sizeM': [150, 330], 'count': 72, 'dense': .95, 'windDeg': 20, 'mps': 5, 'acrossM': 900, 'keys': [[15600, .85], [17690, 1], [17808, 0]], 'liftM': 260}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.05, 'warm': .05, 'pavedM': 6.8, 'centre': 1, 'patches': .2, 'edges': False, **o}
    S['road'] = {**S['road'], 'zones': [z(0, P.TOWN[1], patches=.35), z(P.TOWN[1], 16300), z(16300, END, surface='fresh', tone=2.1, warm=.10, pavedM=6.4, patches=0)], 'damp': [[0, 0], [12950, 0], [13450, .5], [16150, .5], [16330, 0], [END, 0]]}
