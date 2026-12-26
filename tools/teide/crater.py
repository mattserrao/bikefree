"""From Boca Tauce over the crater's floor: the dark cleft whose columns close on the road and let go all at once, two black rivers of lava and a brown one with their torn walls, chimneys of spattered lava where they came up, then the pale open plain."""
import numpy as np
from . import land as L, way as W


def wall(a, b, side, high, off=L.WALL, step=4):
    """a wall of columns beside the road from a to b; high(m): how high it stands        (the rock on the right hand of whoever walks its line)"""
    sd = 1 if side == 'right' else -1; P = [[*W.at(m, sd * off), round(max(0., float(high(m))), 1)] for m in np.arange(a, b + .1, step)]; return P if sd > 0 else P[::-1]


def apply(S, api):
    a, b = L.CLEFT; h = lambda m: L.wall_high(m)
    S['columnRock'] = {'walls': [{'line': wall(a - 30, b + 10, 'left', h), 'seed': 5, 'clefts': 74, 'rough': .6, 'row': .22}, {'line': wall(a - 30, b + 6, 'right', lambda m: h(m) * 1.12), 'seed': 23, 'clefts': 82, 'rough': .65, 'row': .22}],
        'towers': [{'at': list(W.at(b + 16, 24)), 'highM': 13, 'wideM': 19, 'deepM': 14, 'turnDeg': 30, 'tops': [[-.1, 0, 1, .8], [.4, .1, .8, .7]], 'seed': 41}, {'at': list(W.at(b + 2, -26)), 'highM': 13, 'wideM': 18, 'deepM': 13, 'turnDeg': 100, 'tops': [[.1, 0, 1, .8], [-.4, .1, .75, .7]], 'seed': 47}],
        'color': '#2e2829', 'color2': '#443937', 'fresh': '#6a5144', 'stain': '#191516', 'dust': '#4d3d35', 'grass': '#6b5a40', 'reachM': 2600}
    z = lambda a, b, lo, hi, **o: {'fromM': a, 'toM': b, 'wallM': [lo, hi], 'outM': 110, 'stout': 1, 'thick': .8, 'torn': .65, **o}; BROWN = '#c79a78'
    S['lavaSea'] = {'seed': 11, 'zones': [z(15180, 15640, .8, 3.4), z(16040, 16620, 1.0, 3.9, torn=.62, outM=130), z(16900, 17330, .8, 3.6, tint=BROWN, thick=.7), z(17560, 18080, .9, 3.6, torn=.6), z(22500, 22740, .4, 2.6, outM=90), z(23470, 23650, .4, 2.2, outM=80, tint=BROWN)], 'gaps': [[15560, 15650, 'left'], [16190, 16320, 'left'], [16110, 16320, 'right'], [17080, 17190, 'left'], [17700, 17830, 'left']]}
    c = lambda m, side, lat, hi, wide, n, red: {'atM': m, 'side': side, 'lat': lat, 'highM': hi, 'wideM': wide, 'n': n, 'glow': 0, 'red': red}
    S['hornitos'] = [c(15860, 'right', 15, 6.5, 7, 2, .8), c(15980, 'left', 17, 5, 6, 3, .9), c(17420, 'left', 15, 7.5, 7.5, 2, 1), c(17466, 'right', 14, 6, 6.5, 2, .7), c(22860, 'left', 18, 6, 7, 2, .9)]
    # the white chapel under the Roques
    from .build import put
    put(S, 'ermita', 21712, 'right', 23, y=round(W.ele(21712) - .5, 2)); put(S, 'td_mesa', 21698, 'right', 12); put(S, 'td_letrero4', 21690, 'right', 8)
