"""The hour: the end of night in Kalambaka, first light on the monasteries one after another, the sun up over the plain on the climb, clear gold on the high road and on the whole second lap; mist on the plain below (the sky and the sun themselves: js/engine/routes.js "meteora")."""


def apply(S, api):
    S.setdefault('homes', {})
    # the first sun touches the highest walls while the road is still in blue shade, then slides down to their feet; once: on the second lap the sun is up
    S['summitLight'] = {'azDeg': 116, 'upDeg': 9, 'color': '#ff7a3e', 'softM': 34, 'once': True, 'assets': '(?:mt_moni|gr_vrachos)[a-z]*(?= LOD)', 'keys': [[0, 700, 0], [1250, 610, .5], [2300, 575, 2.1], [3000, 520, 2.6], [3500, 420, 2.4], [4200, 340, 1.3], [5000, 300, 0]]}
    S['cloudSea'] = {'topM': 392, 'reliefM': 46, 'cover': 1, 'windMps': 2.2, 'windDeg': 70, 'lit': '#fff1de', 'shade': '#93a3bf', 'rim': '#ffc48c', 'power': .74, 'visibilityM': 60000, 'reachM': 60000, 'aboveM': [408, 462], 'puff': 1}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunrise over the mist', 'clouds': 'High cloud', 'rain': 'Autumn rain'}, 'mist': {'fromM': -400, 'rampM': 300, 'toM': api['END'] + 400, 'fadeM': 300, 'amount': .42, 'closeM': 320, 'grey': .1}}
