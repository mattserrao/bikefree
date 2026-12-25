"""An afternoon that ends above the clouds: hot sun over the bananas, thick cloud from km 13.5 that opens on the great wall and closes again, then out of it at km 23.6 into a low gold sun, the cloud lying in the valley below.
The engine's side is the "deathroad" line in js/engine/routes.js (rideLight, fogSky)."""


def apply(S, api):
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'windowM': 6000, 'baked': 'afternoon', 'sun': {'elev': 34, 'az': 306}, 'shade': [1, .62], 'tune': {'elev': 34, 'az': 306, 'top': '#3f7cc6', 'horizon': '#dfe0da', 'sun': '#ffe6c0', 'hemiSky': '#e9edf0', 'hemiGround': '#8c8a66', 'hemiI': 1.6, 'sunI': 2.8, 'exposure': 1.08}}
    S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': .94, 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1, 'flare': 2}
    S['effects'].update(grade={'saturation': .92, 'contrast': .07, 'warm': .2, 'lift': .02, 'sun': 1.14, 'sky': .95}, sky={'clouds': .22, 'glow': .42, 'burst': 1})
    S['atmosphere'] = {'fogNearM': 7000, 'fogFarM': 70000, 'airDensity': 6e-05, 'airFalloff': .0012, 'air': .35}; S['vista']['haze'] = {'strength': .34, 'rangeM': 9000, 'falloffM': 900, 'blue': .6}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sun, cloud, then above it', 'clouds': 'Low cloud', 'rain': 'Yungas rain'}, 'mist': {'fromM': 13300, 'rampM': 1500, 'toM': 23350, 'fadeM': 420, 'amount': .9, 'closeM': 90, 'grey': .8}}
    S['cloudSea'] = {'topM': 2690, 'reliefM': 120, 'cover': 1, 'power': .72, 'windMps': 3, 'windDeg': 120, 'lit': '#fff0dc', 'shade': '#7f8fb0', 'rim': '#ffd8a0', 'visibilityM': 60000, 'reachM': 60000, 'nearM': 12000, 'nearGround': True, 'puff': 1, 'cool': .8, 'aboveM': [2738, 2782], 'riseM': [2850, 2960, 2800]}
