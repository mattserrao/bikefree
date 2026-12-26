"""A clear dry-season morning, the sun behind the rider: low and golden on the market, high and white-bright on the great steps. The engine's side is the "vallesagrado" block in js/engine/routes.js."""


def apply(S, api):
    S['timeOfDay'] = 'morning'; Z = S['lighting'].get('fine'); S['lighting'] = {'windowM': 6000, 'baked': 'morning', 'sun': {'elev': 24, 'az': 56}, 'shade': [1, .62], **({'fine': Z} if Z else {}), 'tune': {'elev': 24, 'az': 56, 'top': '#2a63b4', 'horizon': '#c4d6e4', 'sun': '#ffe6bc', 'hemiSky': '#dfe8f2', 'hemiGround': '#9c8a68', 'hemiI': 1.6, 'sunI': 3.3, 'exposure': 1.08}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Clear dry-season morning', 'clouds': 'Clouds on the peaks', 'rain': 'A wet-season shower'}}
    S['atmosphere'] = {'fogNearM': 9000, 'fogFarM': 90000, 'airDensity': 3.4e-05, 'airFalloff': .0010, 'air': .35}
    S['vista']['haze'] = {'strength': .2, 'rangeM': 22000, 'falloffM': 2600, 'blue': .6}; S['vista']['rock'] = {'ribs': .1, 'ledges': .15, 'scree': .4, 'cuts': .4}
