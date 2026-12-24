"""Clear morning to km 19, the cloud from 20 to 31, sun above it from 33, its top lying in the valleys. The engine's side of it is the "letras" line in js/engine/routes.js (fogSky, rideLook)."""
from . import way


def apply(S, api):
    S['weather'].update(mist={'fromM': 19300, 'rampM': 3000, 'toM': 30900, 'fadeM': 2500, 'amount': .82, 'closeM': 80, 'grey': .8})
    S['cloudSea'] = {'topM': 3335, 'reliefM': 64, 'cover': 1, 'power': .72, 'windMps': 4, 'windDeg': 70, 'lit': '#f6efe4', 'shade': '#b4c0d2', 'rim': '#ffe9cc', 'visibilityM': 56000, 'reachM': 60000, 'nearGround': True, 'nearM': 12000, 'aboveM': [3372, 3428], 'riseM': [3452, 3530, 3405]}
    S['finishView'].update(liftM=6, pitchDeg=5)      # up at the Ruiz (its bearing: tools/finish.py, FINISH_LOOK)
    S['roadStub'] = {'lengthM': 60, 'markings': 'co'}
    S['lighting']['sun'] = {'elev': 27, 'az': 112}
    S['noGantryM'] = [api['FIN'] - 20, api['END']]      # (one arch at the top: the race's)
