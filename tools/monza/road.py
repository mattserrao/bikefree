"""The road's own face: patched tarmac in the park, white lines and kerbs are models (ways.py). [monza, 28 Dec 2026]"""
from . import way as W
def apply(S, api):
    E = api['END']; T = W.m
    S['road'] = {'markings': 'it', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': T(850), 'surface': 'fresh', 'tone': 1.0, 'warm': .1, 'edges': False, 'centre': 0}, {'fromM': T(850), 'toM': T(5300), 'surface': 'worn', 'tone': 1.08, 'warm': .2, 'edges': False, 'centre': 0}, {'fromM': T(5300), 'toM': T(6012), 'surface': 'fresh', 'tone': 1.0, 'warm': .1, 'edges': False, 'centre': 0}, {'fromM': T(6012), 'toM': T(9334), 'surface': 'worn', 'tone': 1.14, 'warm': .25, 'edges': False, 'centre': 0}, {'fromM': T(9334), 'toM': E, 'surface': 'fresh', 'tone': 1.0, 'warm': .1, 'edges': False, 'centre': 0}]}
