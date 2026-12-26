"""Km 9.2–9.72: the Nus de sa Corbata. A bridge of cut stone (kit.py builds it on the road's own line), a rock inside the loop, coped walls round it, the bar above; people only on the outside of the loop and on the bridge's wall."""
from . import build as B, land, way as W
from .build import pin, put
from .snake import PALE


def apply(S, api):
    x, z = W.plan(9364); pin(S, 'sc_pont', x, z, W.ele(9364), 0, foot=False, held=True)
    S['bridgeColors'] = {'structure': '#c9bea2', 'rail': '#e9e2cd'}
    S['terraceWalls'] = S['terraceWalls'] + [{**PALE, 'fromM': 9205, 'toM': 9352}, {**PALE, 'fromM': 9530, 'toM': 9700}]
    m = 9578; put(S, 'sc_bar', m, 'left', 15.5, y=round(W.ele(m) - .02, 2)); put(S, 'sc_bicis', 9566, 'left', 6.6); put(S, 'sc_casa7', 9600, 'left', 13, y=round(W.ele(9600) - .02, 2)); put(S, 'sc_punxada', 9148, B.hill(9148), 6.6)
