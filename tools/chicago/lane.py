#!/usr/bin/env python3
"""Proves that nothing solid stands in the ridden lane or in the way of the camera behind the rider: every corner and edge of every model against the ridden line (python3 tools/chicago/lane.py). [chicago, 28 Dec 2026]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from chicago import city, forms, houses, rd, sights, ways
SIDE, LOW, HIGH = 3.4, .45, 4.3      # m either side of the line, m over the road
M = np.arange(0, rd.END, 2.0); P = np.array([rd.at(m) for m in M]); H = np.array([rd.height(m) for m in M]); R = np.array([rd.right(m) for m in M]); U = np.array([rd.way(m) for m in M])
from scipy.spatial import cKDTree
T = cKDTree(P)
def points(m):
    """points about .7 m apart on a model's faces"""
    V = np.array(m.V, float); I = np.array(m.I if hasattr(m, 'I') else m.T).reshape(-1, 3); out = [V]; A, B, C = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; L = np.maximum(np.linalg.norm(B - A, axis=1), np.linalg.norm(C - A, axis=1))
    for k in range(len(I)):
        n = int(min(60, L[k] / .7))
        if n < 2: continue
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); q = u + v <= 1; out.append(A[k] + (B[k] - A[k]) * u[q][:, None] + (C[k] - A[k]) * v[q][:, None])
    return np.concatenate(out)
def test(name, W, y):      # W: map places, y: heights over the lake
    hit = {}
    for i, js in enumerate(T.query_ball_point(W, 4.2)):
        for j in js:
            d = W[i] - P[j]; lat, al = d @ R[j], d @ U[j]
            if abs(al) <= 1.05 and abs(lat) < SIDE and LOW < y[i] - H[j] < HIGH: hit.setdefault(int(M[j] // 10 * 10), []).append((round(float(lat), 1), round(float(y[i] - H[j]), 1)))
    return hit
if __name__ == '__main__':
    bad = 0; ways.build()
    for k, p in ways.pieces.items():
        if not p.m[False].V: continue
        V = points(p.m[False]); W = np.c_[V[:, 0] + p.o[0], p.o[1] - V[:, 2]]
        for m, q in test(k, W, V[:, 1]).items(): bad += 1; print(k, 'km', m / 1000, len(q), q[:3])
    I = city.lay(); C = {}
    for q in I:
        if T.query(q['p'])[0] > 75 or q['asset'][:2] == 'sk': continue
        a = q['asset']; V = C.get(a)
        if V is None: V = C[a] = points(forms.THINGS[a](False))
        s = q.get('scale') or 1; t = math.radians(q['yaw']); c, n = math.cos(t), math.sin(t); X, Z = V[:, 0] * s, V[:, 2] * s; x, z = X * c + Z * n, -X * n + Z * c; near = np.hypot(x, z) > -1; W = np.c_[q['p'][0] + x, q['p'][1] - z]
        for m, h in test(a, W, V[:, 1] * s + q['y']).items(): bad += 1; print(a, 'at', q['p'], 'km', m / 1000, len(h), h[:3])
    print('in the way:', bad)
