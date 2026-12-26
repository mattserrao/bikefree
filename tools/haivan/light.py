"""Sun over the lagoon, a cap of cloud on the pass; into the cloud at km 7, two windows in it, thickest before the gate; out of the second arch into a clear late morning, the cloud pouring over the ridge behind (the owner's choice). The engine's side is
the "haivan" entry in js/engine/routes.js (rideLight, fogSky)."""
from . import way

OUT = 12688      # where the cloud ends: the south gate's far side


def apply(S, api):
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 42, 'az': 112}, 'windowM': 6000, 'tune': {**S['lighting']['tune'], 'top': '#2a70c0', 'horizon': '#dbe8ee', 'sun': '#fff1da', 'sunI': 1.45}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Cloud in the north, sun in the south', 'clouds': 'Grey all the way', 'rain': 'Rain off the sea'}, 'mist': {'fromM': 6700, 'rampM': 1300, 'toM': OUT, 'fadeM': 46, 'amount': .8, 'closeM': 700, 'grey': .5}}
    S['atmosphere'].update(fogNearM=6000, fogFarM=80000, haze=.18); S['vista']['haze'] = {'strength': .3, 'rangeM': 15000, 'falloffM': 1400, 'blue': .45}
    g = way.at(12640)
    # the cap that lies on the pass while he rides below it, and the bank that stands in the north when he looks back
    S['cloudVeil'] = {'lat': g[0], 'lon': g[1], 'along': [5200, 1500, 100], 'highM': [430, 760], 'sizeM': [260, 560], 'count': 150, 'dense': .9, 'windDeg': 165, 'mps': 9, 'acrossM': 1500, 'keys': [[0, .85], [6200, 1], [7500, 0], [22500, 0], [24500, 1], [25240, 1]]}
    # cloud pouring over the saddle and the ridge west of it: straight ahead when the road turns back at km 13.6
    P = lambda *q: [list(way.latlon(x, z)) for x, z in q]
    S['cloudFall'] = [{'path': P((2560, -1150), (2540, -800), (2530, -420), (2500, -230), (2440, -60), (2400, 130)), 'widthM': [520, 300], 'count': 240, 'sizeM': [70, 160], 'mps': 9, 'deepM': 44, 'seed': 126, 'keys': [[12660, 0], [12860, .4], [13250, 1], [14700, 1], [15600, .4], [16400, 0]]},
                      {'path': P((1500, -1150), (1700, -700), (1850, -260), (1980, 120), (2080, 480)), 'widthM': [900, 700], 'count': 260, 'sizeM': [120, 260], 'mps': 9, 'deepM': 80, 'seed': 127, 'keys': [[12660, 0], [12900, 1], [16000, 1], [17400, 0]]}]
    S['vista']['clouds'] = {**S['vista']['clouds'], 'minM': 12000, 'maxM': 22000}      # (nearer ones stood white before fogged hills)
    S['cloudShreds'] = {'fromM': 11860, 'toM': 12610, 'windDeg': 165, 'mps': 7, 'count': 110, 'sizeM': [18, 48], 'highM': [0, 40], 'acrossM': 300, 'amount': .8}
    S['road'] = {**S['road'], 'zones': [{**S['road']['zones'][0], 'edges': False, 'toM': api['END'], 'patches': .12}], 'damp': [[0, 0], [6800, 0], [7800, .35], [12600, .45], [12900, 0], [25240, 0]]}
