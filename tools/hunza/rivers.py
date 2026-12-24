"""The Hunza as the ride sees it, metres east and north of the route's middle (hunza.Road.xy): the lake's upper arm under the rope bridge, and the braided river on its gravel before the finish.
ARM, BRAID: {'p': points every 20 m, 'l': the water's height at each}; the beds are cut in ground.py, the water is laid by sights.py ("gorgeRiver")."""
import json, math, os
import numpy as np
from scipy.ndimage import gaussian_filter1d
from hunza import Road
W = Road(); HERE = os.path.dirname(os.path.abspath(__file__))
_r = np.array([[float(v) for v in W.xy(la, lo)] for la, lo in json.load(open(os.path.join(HERE, '..', 'sources', 'new-regions', 'wave2a-rivers.json')))['hunza/Hunza River']]); _s = np.r_[0, np.cumsum(np.hypot(*np.diff(_r, axis=0).T))]


def _cut(a, b, step=20): s = np.arange(a, b, step); return np.c_[np.interp(s, _s, _r[:, 0]), np.interp(s, _s, _r[:, 1])], s


def _arm():
    P, s = _cut(15950, 19300)
    la, lo = W.ll(P[:, 0], P[:, 1]); r, m, side, _ = W.near(la, lo)      # by the rope bridge the water comes nearer to the road
    for i in range(len(P)):
        k = max(0., 1 - max(0, abs(m[i] - 12300) - 260) / 260) if side[i] > 0 else 0.
        if k and r[i] > 168: q = np.array(W.pos(m[i], 168.)); P[i] = P[i] * (1 - k) + q * k
    P = gaussian_filter1d(P, 5, axis=0, mode='nearest'); return {'p': P, 'l': np.linspace(2411.0, 2409.2, len(P))}


def _braid(): P, s = _cut(500, 5300); return {'p': gaussian_filter1d(P, 3, axis=0, mode='nearest'), 'l': 2514.5 - (s - 500) * .0036}


ARM, BRAID = _arm(), _braid()
# the braids: how far beside the middle each runs, metres along the river → metres to its left; how wide
def braids(s): return [(52 * np.sin(s / 190.) + 22 * np.sin(s / 71. + 1), 20.), (-46 + 40 * np.sin(s / 240. + 2.2), 13.), (74 + 30 * np.sin(s / 160. + 4), 9.)]


def near(R, x, y):
    """(metres to the river's left (negative) or right, metres along, the water's height there)"""
    from scipy.spatial import cKDTree
    if 't' not in R: R['t'] = cKDTree(R['p']); d = np.gradient(R['p'], axis=0); R['d'] = d / np.hypot(*d.T)[:, None]; R['s'] = np.r_[0, np.cumsum(np.hypot(*np.diff(R['p'], axis=0).T))]
    q = np.c_[np.ravel(x), np.ravel(y)]; _, i = R['t'].query(q); v = q - R['p'][i]; d = R['d'][i]; al = (v * d).sum(1); of = v[:, 0] * d[:, 1] - v[:, 1] * d[:, 0]; end = ((i == 0) & (al < -30)) | ((i == len(R['p']) - 1) & (al > 30)); of = np.where(end, 1e6, np.sign(of + 1e-9) * np.hypot(np.abs(of), np.maximum(0, np.abs(al) - 14))); n = np.shape(x); return of.reshape(n), (R['s'][i] + al).reshape(n), R['l'][i].reshape(n)


def path(R, off=None):
    P = R['p']; near(R, P[:1, 0], P[:1, 1]); d = R['d']
    if off is not None: o = off(R['s']); P = np.c_[P[:, 0] + d[:, 1] * o, P[:, 1] - d[:, 0] * o]
    la, lo = W.ll(P[:, 0], P[:, 1]); return [[round(float(a), 6), round(float(b), 6)] for a, b in zip(la, lo)]
