"""Km 9.72–10.04: the Coll dels Reis. The pass stands open, a stone hut and a low wall; the finish looks back down over the bends to the sea."""
from . import build as B, way as W
from .build import put


def apply(S, api):
    END, FIN = api['END'], api['FIN']; put(S, 'sc_caseta', FIN - 26, 'left', 14, up=.05); put(S, 'sc_casa1', FIN - 70, 'left', 17, up=.05); put(S, 'sc_mirador', END + 4, 'right', 15, face='away')
    S['finishView'].update(bearingDeg=322, side='right', pushM=30, liftM=26, pitchDeg=-13, coastM=22, viewDeg=74)
    F = S['raceDay']; F['barriers'] = [{'fromM': 0, 'toM': 44}, {'fromM': FIN - 90, 'toM': END}]
