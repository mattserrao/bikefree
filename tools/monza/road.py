"""The road's own face: patched tarmac in the park, white lines and kerbs are models (ways.py). [monza, 28 Dec 2026]"""
from . import way as W
def apply(S, api):
    E = api['END']; T = W.m
    S['road'] = {'markings': 'it', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': T(850), 'surface': 'fresh', 'tone': 1.0, 'warm': .1, 'edges': False, 'centre': 0}, {'fromM': T(850), 'toM': T(5300), 'surface': 'worn', 'tone': 1.08, 'warm': .2, 'edges': False, 'centre': 0}, {'fromM': T(5300), 'toM': T(6012), 'surface': 'fresh', 'tone': 1.0, 'warm': .1, 'edges': False, 'centre': 0}, {'fromM': T(6012), 'toM': T(9334), 'surface': 'worn', 'tone': 1.14, 'warm': .25, 'edges': False, 'centre': 0}, {'fromM': T(9334), 'toM': E, 'surface': 'fresh', 'tone': 1.0, 'warm': .1, 'edges': False, 'centre': 0}]}
    S['road']['rubber'] = rubber()


def rubber():
    """seventy years of racing in the tarmac: the dark line everybody takes, and tyre marks where the wheels brake for a bend (js/engine/leaf-litter.js vergeRubber); none on the bankings, whose concrete has its own"""
    import numpy as np
    from scipy.ndimage import gaussian_filter1d as g
    from . import rd
    T = W.m; c = g(rd._c, 9, mode='wrap'); w = g(c, 24, mode='wrap') - .8 * g(c, 80, mode='wrap'); d = 2.2 * np.tanh(w * 260); hard = np.clip(g(np.abs(c), 40, mode='wrap') * 90, 0, 1); d = g(d, 14, mode='wrap'); n = len(d)
    on = np.array([0.0 if T(5985) < m < T(7258) or T(8205) < m < T(9355) else 1.0 for m in range(n)]); on = g(on, 5)
    line = [[int(m), round(float(d[m]), 2), round(float((.42 + .5 * hard[m]) * on[m]), 2)] for m in range(0, n - 4, 12)] + [[round(float(rd.END), 1), round(float(d[0]), 2), .42]]
    Q = np.random.default_rng(22); marks = []
    for m, sd in ((980, 1), (2100, 1), (2465, 1), (3590, -1), (4740, 1), (9540, 1), (5420, -1), (300, 1)):
        for k in range(4):
            L = Q.uniform(26, 60); e = T(m) - Q.uniform(-10, 40); a = float(np.interp(e - L, range(n), d)) + Q.uniform(-1.2, 1.2); marks.append([round(e - L, 1), round(e, 1), round(float(np.clip(a, -2.6, 2.6)), 2), round(float(np.clip(a + sd * Q.uniform(.2, 1.0), -2.6, 2.6)), 2), round(Q.uniform(.4, .9), 2)])
    return {'marks': marks, 'line': line}
