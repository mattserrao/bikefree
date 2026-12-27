"""Bright over Ramsey and the gorse; from km 7.4 into the island's own cloud, with a window over the sea where the tram sets off; thickest before the top; there it tears open on the evening (the owner's choice), gold down to the inn, lamps at Douglas.
The engine's side is the "snaefell" entry in js/engine/routes.js (rideLight, fogSky)."""
from . import way

OPEN = 12560      # the metre where it tears


def apply(S, api):
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'baked': 'afternoon', 'sun': {'elev': 34, 'az': 142}, 'windowM': 6000, 'tune': {**S['lighting']['tune'], 'top': '#2468bc', 'horizon': '#d9e6ee', 'sun': '#fff0d6'}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sun, Manannán’s cloak, then gold', 'clouds': 'The cloak stays on', 'rain': 'Rain off the Irish Sea'}, 'mist': {'fromM': 7350, 'rampM': 1200, 'toM': OPEN + 6, 'fadeM': 30, 'amount': .8, 'closeM': 700, 'grey': .5}}
    S['atmosphere'].update(fogNearM=6000, fogFarM=80000, haze=.18); S['vista']['clouds'] = {**S['vista']['clouds'], 'count': 14, 'minM': 14000, 'maxM': 26000}
    P = lambda *q: [list(way.at(m, r)) for m, r in q]; g = way.at(11000)
    # the cap on the mountain, seen from below: it takes the rider in, and stands behind him afterwards
    S['cloudVeil'] = {'lat': g[0], 'lon': g[1], 'along': [5200, 1700, 25], 'highM': [430, 760], 'sizeM': [260, 560], 'count': 140, 'dense': .85, 'windDeg': 70, 'mps': 9, 'acrossM': 1500, 'keys': [[0, .75], [5600, 1], [7500, 0], [15400, 0], [16400, .55], [18500, .3], [22480, .2]]}
    # torn: rags of it across the road, rivers of it pouring off the ridges to the left and falling into the valley on the right
    S['cloudShreds'] = {'fromM': 12330, 'toM': 12690, 'windDeg': 70, 'mps': 11, 'count': 130, 'sizeM': [18, 60], 'highM': [0, 46], 'acrossM': 420, 'amount': .85}
    S['cloudFall'] = [{'path': P((12560, -420), (12700, -200), (12860, -60), (12960, 70), (13020, 260), (13040, 520)), 'widthM': [420, 260], 'count': 380, 'sizeM': [40, 95], 'mps': 9, 'deepM': 13, 'seed': 126, 'keys': [[12540, 0], [12590, .9], [12680, .5], [12770, 0]]},
                      {'path': P((13300, -900), (13420, -560), (13560, -300), (13680, -120)), 'widthM': [620, 420], 'count': 360, 'sizeM': [70, 150], 'mps': 9, 'deepM': 24, 'seed': 127, 'keys': [[12540, 0], [12660, .7], [12800, .35], [14000, .35], [15000, 0]]}]
