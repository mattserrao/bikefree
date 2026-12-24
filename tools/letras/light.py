"""Clear morning to km 19, the cloud from 20 to 31, sun above it from 33, its top lying in the valleys. The engine's side of it is the "letras" line in js/engine/routes.js (fogSky, rideLook)."""
from . import way


def apply(S, api):
    S['weather'].update(mist={'fromM': 19300, 'rampM': 3000, 'toM': 30900, 'fadeM': 1900, 'amount': .82, 'closeM': 80, 'grey': .8})
    S['cloudSea'] = {'topM': 3335, 'reliefM': 120, 'cover': 1, 'power': .72, 'windMps': 4, 'windDeg': 70, 'lit': '#f6efe4', 'shade': '#8ea0ba', 'rim': '#ffe9cc', 'visibilityM': 56000, 'reachM': 60000, 'nearM': 12000, 'aboveM': [3372, 3428], 'riseM': [3452, 3530, 3428]}
    S['finishView'].update(liftM=6, pitchDeg=5)      # up at the Ruiz (its bearing: tools/finish.py, FINISH_LOOK)
    S['roadStub'] = {'lengthM': 34, 'markings': 'co'}
    S['lighting']['sun'] = {'elev': 27, 'az': 112}
