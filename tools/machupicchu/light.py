"""First light. The gorge is dark and steams, the lamps of the town still burn; the climb goes up through dripping cloud, thickest at the orchids; rags of it over the moss forest; it shuts once more at the gate and is torn open
where the road comes round the shoulder of the hill: the whole citadel in the sun. The engine's side is the "machupicchu" line in js/engine/routes.js (rideLight, fogSky)."""
from . import land
OPEN = 8716      # where it tears


def apply(S, api):
    S['timeOfDay'] = 'morning'; S['lighting'] = {'windowM': 6000, 'baked': 'morning', 'sun': {'elev': 16, 'az': 82}, 'shade': [1, .62], 'tune': {'elev': 16, 'az': 82, 'top': '#5c8cc4', 'horizon': '#e6e0d4', 'sun': '#ffdcae', 'hemiSky': '#e4e9ee', 'hemiGround': '#84886a', 'hemiI': 1.6, 'sunI': 2.8, 'exposure': 1.08}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'First light, then above the cloud', 'clouds': 'In and out of cloud', 'rain': 'Cloud-forest rain'}, 'mist': {'fromM': -900, 'rampM': 800, 'toM': OPEN + 14, 'fadeM': 58, 'amount': .8, 'closeM': 110, 'grey': .55}}
    S['atmosphere'] = {'fogNearM': 7000, 'fogFarM': 70000, 'airDensity': 6e-05, 'airFalloff': .0012, 'air': .35}; S['vista']['haze'] = {'strength': .34, 'rangeM': 9000, 'falloffM': 900, 'blue': .6}
    la, lo = land.latlon(10, 120)
    S['cloudVeil'] = {'lat': la, 'lon': lo, 'along': [520, 330, 90], 'highM': [2420, 2560], 'sizeM': [70, 150], 'count': 170, 'dense': .95, 'windDeg': 62, 'mps': 15, 'acrossM': 700, 'keys': [[0, 0], [8300, 0], [8540, 1], [OPEN - 30, 1], [OPEN + 58, .12], [OPEN + 120, .05]]}
    S['cloudShreds'] = {'fromM': 8240, 'toM': OPEN - 40, 'windDeg': 62, 'mps': 8, 'count': 130, 'sizeM': [20, 52], 'highM': [0, 48], 'acrossM': 320, 'amount': 1}
