"""A low gold sun on the valley, cloud from Viapará to km 8.6, hard morning sun above it and the cloud's own top below. The engine's side: ENGINE_ROUTES.angliru (rideLight, fogSky)."""
from . import plan as P


def apply(S, api):
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Morning mist, then sun', 'clouds': 'In the cloud', 'rain': 'Orbayu'}, 'mist': {'fromM': P.VIAP - 60, 'rampM': 1500, 'toM': P.SUN - 60, 'fadeM': 110, 'amount': .88, 'closeM': 85, 'grey': .7}}
    S['cloudSea'] = {'topM': 955, 'reliefM': 150, 'cover': 1, 'power': .72, 'windMps': 3, 'windDeg': 70, 'lit': '#fff4e4', 'shade': '#8ea0be', 'rim': '#ffe2b8', 'visibilityM': 60000, 'reachM': 60000, 'nearM': 12000, 'nearGround': True, 'puff': 1, 'cool': .55, 'aboveM': [1022, 1040]}
    S['lighting'].pop('baked', None); S['lighting']['sun'] = {'elev': 26, 'az': 112}
    S['timeOfDay'] = 'morning'
