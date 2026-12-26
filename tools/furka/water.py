"""The young Rhône: grey milk in many channels from the ice to Gletsch, under the road there, down the gorge beside it (nearer than in life). ground.py cuts its bed, the scene draws it."""
import functools
import numpy as np
from . import way
M = lambda m, lat, deep, half=5.2: (*way.xy(m, lat), half, way.h(m) - deep)      # beside the road: metre, metres right of it, metres under it
# downstream: x, y, half its width, height of the water
RIVER = [(1040., 3488., 9., 1760.8), (960., 3445., 8., 1759.7), (880., 3400., 6., 1758.6), (848., 3335., 5.6, 1757.8), (826., 3275., 5.4, 1757.3), (813., 3243., 5.2, 1756.9), (786., 3212., 5.2, 1756.5), (742., 3192., 5.2, 1756.0), M(6290, 35, 6.6), M(6200, 28, 8.4), M(6100, 26, 9.4), M(6000, 27, 11.5), M(5900, 26, 7.5), M(5800, 25, 6.8), M(5700, 24, 7.5), (338., 2690., 5.2, 1710.), (330., 2620., 5.2, 1700.), (322., 2545., 5.2, 1687.), M(4960, 27, 9.5), M(4850, 25, 8.5), M(4700, 23, 7.2), M(4500, 23, 7.2), M(4400, 23, 7.0), M(4200, 24, 7.6), M(4000, 23, 6.6), M(3850, 25, 8.6), M(3740, 25, 8.8), (556., 1360., 5.4, 1572.), (616., 1250., 5.6, 1560.), (668., 1120., 6., 1546.), (700., 1000., 6., 1530.)]
CROSS = 6472      # where it runs under the road
# the gravel plain between the ice and Gletsch: x, y, metres of bed to the left, to the right
PLAIN = [(2150., 4238., 24., 24.), (2085., 4160., 34., 34.), (1990., 4040., 46., 40.), (1850., 3930., 54., 44.), (1700., 3830., 56., 46.), (1540., 3745., 56., 44.), (1380., 3670., 54., 42.), (1230., 3590., 48., 38.), (1100., 3520., 40., 34.), (990., 3460., 28., 26.), (905., 3415., 13., 13.)]


@functools.lru_cache(None)
def line(step=8.):
    """→ x, y, half, height every few metres, smoothed, never rising"""
    P = np.array(RIVER); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.arange(0, d[-1], step); Q = np.stack([np.interp(s, d, P[:, k]) for k in range(4)], 1); k = np.hanning(11)[1:-1]; k /= k.sum()
    for c in (0, 1, 3):
        for _ in range(2): Q[:, c] = np.convolve(np.pad(Q[:, c], 4, mode='reflect', reflect_type='odd'), k, 'valid')
    Q[:, 3] = np.minimum.accumulate(Q[:, 3]); return Q


def apply(S, api):
    ll = lambda x, y: [round(v, 6) for v in way.ll(x, y)]; Q = line()
    S['streams'] = [{'name': 'Rhône', 'path': [ll(*q[:2]) for q in Q[::2]], 'widthM': 10.4, 'minRoadM': 0, 'roadKeepM': 12, 'belowRoadM': 3, 'bedM': .5, 'color': '#93a9a4', 'bank': False, 'wild': .6, 'riffle': .5, 'foam': .26}]
    S['braids'] = [{'name': 'Gletschboden', 'path': [[*ll(x, y), a, b] for x, y, a, b in PLAIN], 'channels': 5, 'seed': 7, 'flow': .8, 'colors': {'water': '#8fa3a0', 'gravel': '#a39e93'}}]


# brooks that leap down the bank and run under the road's two bridges: metre, how far out their lip lies (left), their foot, half their width
FALLS = [(4277, 47., 7.6, 2.5), (4914, 45., 7.6, 2.9)]
def leaps(m, top, foot, n=4):
    """→ [(metres left of the road, height), …] from the lip down: n leaps, a sloping run before each; the lip's height is the old ground's"""
    H0 = way.h(m) + {4277: 37.5, 4914: 43.}[m]; H1 = way.h(m) - 2.2; out = [(top + 1.5, H0 + .4)]
    for k in range(n): a, b = top + (foot - top) * k / n, top + (foot - top) * (k + 1) / n; h0, h1 = H0 + (H1 - H0) * k / n, H0 + (H1 - H0) * (k + 1) / n; q = a + (b - a) * .62; out += [(q, h0 + (h1 - h0) * .22), (b, h1)]
    return out


def brooks(S):
    S['veilWall'] = [{'name': f'Brook {m}', 'at': [round(v, 7) for v in way.at(m, -a)], 'bearing': round((way.head(m) + 90) % 360, 1), 'line': [[round(L[0][0] - lat, 2), round(h, 2), round(w * (.75 + .5 * i / len(L)), 2)] for i, (lat, h) in enumerate(L)], 'beds': 13, 'bankM': 15, 'jointM': 6, 'deepM': 2.6, 'color': '#5f5c56', 'color2': '#8f8b82', 'fine': 5, 'full': .62, 'seed': 9 + m % 7} for m, a, b, w in FALLS for L in [leaps(m, a, b)] for a in [L[0][0]]]
