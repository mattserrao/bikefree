"""Fog to km 19, thinning to 21, clear above, the cloud left lying in the valley. The engine's side of it is the "falls" line in js/engine/routes.js (rideLook)."""
TOP = 1085


def apply(S, api):
    S['weather'].update(presets=['clear', 'clouds', 'rain'], mist={'fromM': 1500, 'rampM': 900, 'toM': 18600, 'fadeM': 2900, 'amount': 2.5})
    S['cloudSea'] = {'topM': TOP, 'reliefM': 95, 'cover': 1, 'windMps': 3, 'windDeg': 80, 'lit': '#fff6ea', 'shade': '#93a6c0', 'rim': '#ffe0b8', 'visibilityM': 52000, 'reachM': 60000, 'nearM': 12000, 'aboveM': [1130, 1230]}
