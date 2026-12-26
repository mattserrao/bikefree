"""The finish: a level square of dark flags at the foot of the volcano, a low wall of lava round it, the cable car's station with its red wheels on the left, cabins on their way up; the camera turns to the summit."""
from . import land, lift, way as W
from .build import put
from . import build as B


def apply(S, api):
    END, FIN = api['END'], api['FIN']; B.walk(S, 24936, END, ('left', 'right')); m, r = lift.STATION; y = W.ele(m)
    put(S, 'td_estacion', m + 6, 'left', 27, y=round(y - .12, 2), rot=0)
    for k in range(int((END - 24936) / 6.1)): a = 24939 + 6.1 * k; put(S, 'td_muro', a, 'right', 18.0, y=round(W.ele(a) + .1, 2))
    for a, sd, l, n in ((24950, 'right', 14.5, 'td_mesa'), (24960, 'right', 14.5, 'td_mesa'), (25084, 'right', 15, 'banco'), (25096, 'right', 15, 'banco'), (25108, 'right', 14.5, 'td_catalejo')): put(S, n, a, sd, l, y=round(W.ele(a) + .15, 2))
    S['finishView'] = {'coastM': 20, 'brakeMps2': 3.2, 'side': 'left', 'swingS': 7, 'holdS': 14, 'arcM': 6, 'arcUpM': 4, 'liftM': 8, 'pushM': -36, 'pitchDeg': 11, 'wideDeg': 6, 'summaryDelayS': 20, 'bearingDeg': 298}
    P = S['place']; P += [{'asset': n, 'atM': a, 'side': 'right', 'lateralM': l} for n, a, l in ()]
