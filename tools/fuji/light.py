"""The air: first red on the snow, a belt of cloud round the mountain's waist, the cloud the road climbs into and out of, and the mountain's shadow on it. The sun's own way is in js/engine/routes.js (ENGINE_ROUTES.fuji)."""
PEAK = dict(lat=35.3606, lon=138.7274)


def apply(S, api):
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'First light, cloud, sunrise', 'clouds': 'High cloud', 'rain': 'Mountain rain'}, 'mist': {'fromM': 7500, 'rampM': 900, 'toM': 11950, 'fadeM': 520, 'amount': .85, 'closeM': 90, 'grey': .7}}
    S['cloudSea'] = {'topM': 1610, 'reliefM': 120, 'cover': 1, 'power': .66, 'windMps': 4, 'windDeg': 80, 'lit': '#fff0dc', 'shade': '#8c9cc4', 'rim': '#ffd0a0', 'visibilityM': 90000, 'reachM': 90000, 'nearM': 9000, 'nearGround': True, 'puff': 1, 'cool': .6, 'aboveM': [1640, 1672],
                     'shadow': {**PEAK, 'topM': 4200, 'baseM': 900, 'spreadM': 4100, 'sunDeg': .9, 'amount': .9, 'color': '#6478a8'}}
    S['summitLight'] = {'azDeg': 84, 'upDeg': 6, 'color': '#ff6242', 'softM': 420, 'keys': [[0, 4000, .9], [700, 3500, 2.6], [2600, 2700, 3.2], [4300, 2100, 1.7], [6800, 1700, 0]]}
    S['cloudVeil'] = {**PEAK, 'reachM': [4300, 6300], 'highM': [1500, 1760], 'sizeM': [300, 620], 'count': 120, 'acrossM': 1100, 'windDeg': 95, 'mps': 6, 'dense': .85, 'keys': [[0, .9], [3600, .9], [6600, .45], [7600, 0]]}
    S['peakShadow'] = {'azDeg': 264, 'upDeg': 6.2, 'wideDeg': 21, 'amount': .85, 'color': '#4468c4', 'zones': [[15900, 19700]], 'easeM': 500}
    S['landPaint'] = {'file': 'textures/land/fuji.webp', 'box': [35.4090, 35.3400, 138.6860, 138.7710], 'nearM': 4.0}      # (paint.py: black slag, rust, tongues of snow)
