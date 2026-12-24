"""Fog to km 5.5, thinning to 6.4, sun above; a broken sea of cloud lies over the city and lifts after the rider, about 85 m under the road at both views. The engine's side of it: the km18 line in js/engine/routes.js."""
VIEWS = [      # where the camera turns to the open side: the city below at km 6.4 and 6.9, from the lookout at 9.4, far off at 13.8
    ('Cali under the cloud', 6370, 6580, 3.44684, -76.55017, 64, 60, 4.2), ('The city again', 6880, 6980, 3.43952, -76.55825, 42, 35, 2.2), ('Mirador', 9320, 9430, 3.48098, -76.56621, 45, 35, 2.5), ('Cali far below', 13660, 13900, 3.47061, -76.57693, 50, 70, 3.5)]


def apply(S):
    S['weather']['mist'] = {'fromM': -3000, 'rampM': 1000, 'toM': 5500, 'fadeM': 950, 'amount': .6}
    S['weather']['labels']['clear'] = 'Morning fog, clearing'
    S['cloudSea'] = {'topM': 1303, 'reliefM': 105, 'cover': .86, 'power': .72, 'windMps': 3, 'windDeg': 70, 'lit': '#fff3e2', 'shade': '#8fa4bd', 'rim': '#ffe6bf', 'visibilityM': 52000, 'reachM': 60000, 'nearM': 12000, 'aboveM': [1352, 1388], 'riseM': [1400, 1860, 1775]}
    S['glances'] = [{'name': n, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': 60, 'maxDeg': d, 'backM': 4, 'clearM': 160, 'wideDeg': 6, 'easeM': e, 'riseM': up} for n, a, b, la, lo, d, e, up in VIEWS]
    w = S['vegetation']['windows']; w['at'] = [6450, 6930, 7600, 8900, 9380, 12300, 13780]; w['downhillM'] = 220
