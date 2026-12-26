"""The Rhone Glacier: its surface as js/world/toolbox/landscape/ice-tongues.js reckons it (ground.py lays the land under it), and the scene's "iceTongues"."""
import functools, math
import numpy as np
from paine.ground import noise
from . import plan, way


@functools.lru_cache(None)
def line(name):
    """flowLine() of ice-tongues.js: x, y, half, top, gx, gy every five metres"""
    p = np.array(plan.ICE[name]); P = []; n = len(p)
    for i in range(n - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(n - 1, i + 2)]; k = max(2, int(math.hypot(*(c - b)[:2]) / 30))
        for q in range(k): t = q / k; P.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    P = np.array(P + [p[-1]]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.arange(0, D[-1], 5.); Q = np.stack([np.interp(s, D, P[:, j]) for j in range(4)], 1); g = np.empty((len(Q), 2)); g[1:-1] = Q[2:, :2] - Q[:-2, :2]; g[0] = Q[1, :2] - Q[0, :2]; g[-1] = Q[-1, :2] - Q[-2, :2]; return np.c_[Q, g / np.hypot(*g.T)[:, None]]


def surface(name, x, y):
    """→ the ice's height there, metres in from its margin (under 0: outside)"""
    from scipy.spatial import cKDTree
    F = line(name); x, y = np.asarray(x, float), np.asarray(y, float); s = x.shape; X, Y = x.ravel(), y.ravel(); i = cKDTree(F[:, :2]).query(np.c_[X, Y], workers=-1)[1]; q = F[i]; e = F[-1]; past = (X - e[0]) * e[4] + (Y - e[1]) * e[5]; end = np.where(i == len(F) - 1, past, -(len(F) - 1 - i) * 5.); lat = np.abs((X - q[:, 0]) * q[:, 5] - (Y - q[:, 1]) * q[:, 4])
    R, foot = plan.RAG[name], plan.FOOT[name]; rag = R * noise(X, Y, R * 4.2, 11) + R * .4 * noise(X, Y, R * 1.7, 12); into = np.minimum(q[:, 2] - lat, -end) + rag; k = np.clip(1 - into / np.maximum(q[:, 2] * .75, 60), 0, 1); into = np.where((i == 0) & (lat < 1e9) & (((X - F[0, 0]) * F[0, 4] + (Y - F[0, 1]) * F[0, 5]) < -10), -999, into)
    return (foot + np.maximum(0, q[:, 3] - foot) * (1 - plan.EDGE[name] * k ** 3)).reshape(s), into.reshape(s)


def apply(S, api):
    look = {'Rhonegletscher': dict(reachM=3400, cellM=8, seracM=13, brokenM=980, fineM=980, crackK=.42, dirt=.05, ash=[[-.93, .10, .7], [.94, .09, .7], [-.28, .035, .45]], wallM=420, pillarM=1.5, seeM=9000), 'Lappen': dict(reachM=420, cellM=5, seracM=4, dirt=.04, ash=[[-.9, .12, .5], [.9, .12, .5]], wallM=230, pillarM=1.35, seeM=3500)}
    S['iceTongues'] = {'origin': [way.LA0, way.LO0], 'list': [{'name': n, 'path': [list(p) for p in P], 'footM': plan.FOOT[n], 'raggedM': plan.RAG[n], 'edge': plan.EDGE[n], **look[n]} for n, P in plan.ICE.items()]}
    S['glaciers'] = [g for g in S['glaciers'] if 'firn' in g['name']]
    S['iceTongues']['list'][0]['bandK'] = .22      # (thin veils of ash, not stripes)
