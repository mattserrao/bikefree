"""The bends: every leg stands on a pale coped wall (terraceWalls), so that from above and from below the road reads as one line laid down the mountain."""
import math
import numpy as np
from scipy.signal import find_peaks
from . import land, way as W
PALE = {'color': '#c9bea2', 'cope': '#e9e2cd', 'verge': '#b9ad90', 'side': 'fall', 'offM': 4.5, 'parapetM': .66, 'leanM': .2, 'maxM': 13, 'pierM': 0, 'minDropM': 1.1}


def tips():
    """the innermost metre of every tight bend"""
    h = np.unwrap(np.arctan2(W.FX, -W.FZ)); k = np.abs(np.gradient(h)); k = np.convolve(k, np.ones(9) / 9, 'same'); return [int(W.M[i]) for i in find_peaks(k, height=1 / 26., distance=30)[0]]


def apply(S, api):
    T = tips(); S['terraceWalls'] = S.get('terraceWalls', []) + [{**PALE, 'fromM': a, 'toM': b} for a, b in land.STACK if a < 9200]; spans = []
    for a, b in land.STACK:
        cut = [a + 7, *[m for m in T if a + 20 < m < b - 20], b - 7]; spans += [[p + (7 if i else 0), q - 7] for i, (p, q) in enumerate(zip(cut, cut[1:])) if q - p > 30]
    S['groundMesh'].update(easeM=[5.4, 24], terraces=spans); S['hairpinWalls']['skip'] = [list(q) for q in land.STACK]
