"""The lane: two cars wide to Little Langdale, one car wide over the passes, with places to pull in; no lines on it past the last village."""
from . import way


def apply(S, api):
    END = api['END']; LIT = 7630
    S['road']['narrow'] = {'k': .58, 'keep': [[0, LIT + 120], [23780, END]], 'easeM': 120}; S['road']['damp'] = [[a, b, k] for a, b, k in ()] or S['road'].get('damp')
    if S['road']['damp'] is None: S['road'].pop('damp')
    S['groundMesh'] = {**S['groundMesh'], 'easeM': [4.4, 13]}      # (the land comes close to the lane: a cut bank above it, a steep one below)
