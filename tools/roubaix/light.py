"""The day (the owner's choices, 25 Dec 2026): a grey dawn at the pit, a storm that passes along the horizon of the fields, low gold sun from the crossroads on. The engine's own look and its keys are in js/engine/routes.js; this is the classic's, which phones ride in, and the words."""


def apply(S, api):
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'windowM': 6000, 'sun': {'elev': 13, 'az': 262}, 'tune': {'elev': 13, 'az': 262, 'top': '#5f8ab0', 'horizon': '#e6d2ae', 'sun': '#ffd49a', 'hemiSky': '#e4e4e2', 'hemiGround': '#929070', 'hemiI': 1.5, 'sunI': 3.0, 'exposure': 1.08}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Grey dawn to low gold', 'clouds': 'Low northern sky', 'rain': 'Mud on the stones'}}
    S['atmosphere'] = {'fogNearM': 4200, 'fogFarM': 42000, 'airDensity': .00016, 'airFalloff': .0014, 'air': .4}; S['vista'] = {**S.get('vista', {}), 'haze': {'strength': .3, 'rangeM': 9000, 'falloffM': 400, 'blue': .12}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.0, 'contrast': .08, 'warm': .1, 'lift': .014, 'sun': 1.14, 'sky': 1.0}, 'sky': {'clouds': .4, 'glow': .42, 'burst': 1}}
