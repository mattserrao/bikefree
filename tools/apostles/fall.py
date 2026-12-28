#!/usr/bin/env python3
"""The Apostle that falls, cut into the pieces it comes down in: one of rock_kit.py's stacks, its stump and eight blocks (four tiers, two halves each), each closed, their seams unseen while it stands.
    python3 tools/apostles/fall.py      → models/apostles/fall.json; base(S) is the scene's "stackFall" (js/world/toolbox/effects/stack-fall.js)"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apostles.rock_kit import stack, ROOT, BROWN, GOLD
from apostles.stacks import FALL
from apostles.kit import SCALE
import base64
ROWS = [0, 7, 18, 30, 42, 55]; SEED = 2005


def pieces():
    V, C = stack(SEED, FALL[2], FALL[3], n=60, m=56); n, m = V.shape[:2]; du = np.roll(V, -1, 0) - np.roll(V, 1, 0); dv = np.gradient(V, axis=1); N = np.cross(dv, du); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; axis = V.mean(0); out = []
    if (N[:, 20] * (V[:, 20] - axis[20])).sum() < 0: N = -N
    def block(cols, a, b, full):
        P, Q, K = [], [], []; rows = range(a, b + 1)
        def tri(p, q, c):
            p = np.array(p, float); f = np.cross(p[1] - p[0], p[2] - p[0]); o = [0, 1, 2] if (f * np.sum(q, 0)).sum() > 0 else [0, 2, 1]
            if np.linalg.norm(f) > 1e-6: P.extend(p[o]); Q.extend(np.array(q)[o]); K.extend(np.array(c)[o])
        def quad(p, q, c): tri([p[0], p[1], p[2]], [q[0], q[1], q[2]], [c[0], c[1], c[2]]); tri([p[0], p[2], p[3]], [q[0], q[2], q[3]], [c[0], c[2], c[3]])
        for i in cols:
            j = (i + 1) % n
            for r in rows[:-1]: quad(*[[A[i, r], A[j, r], A[j, r + 1], A[i, r + 1]] for A in (V, N, C)])
            for r, up in ((a, -1), (b, 1)):
                if r == 0 or r == m - 1: continue
                tri([V[i, r], V[j, r], axis[r]], [np.array([0, up, 0.])] * 3, [mix(C[i, r]), mix(C[j, r]), mix(GOLD * .9)])
        if not full:      # (the two broken faces, from the axis out)
            for i, sg in ((cols[0], -1), ((cols[-1] + 1) % n, 1)):
                for r in rows[:-1]: t = V[(i + 1) % n, r] - V[(i - 1) % n, r]; t = t * [1, 0, 1]; t = t / (np.linalg.norm(t) + 1e-9) * sg; quad([axis[r], V[i, r], V[i, r + 1], axis[r + 1]], [t] * 4, [mix(GOLD * .95), mix(C[i, r]), mix(C[i, r + 1]), mix(GOLD * .95)])
        return np.array(P), np.array(Q), np.array(K)
    mix = lambda c: np.asarray(c) * .72 + BROWN * .28
    out.append((*block(list(range(n)), 0, ROWS[1], True), 0))
    for t, (a, b) in enumerate(zip(ROWS[1:-1], ROWS[2:])):
        s = (7 + 17 * t) % n; h = n // 2 + (3 if t % 2 else -4); idx = [(s + i) % n for i in range(n)]; out.append((*block(idx[:h], a, b, False), t)); out.append((*block(idx[h:], a, b, False), t))
    return out


def base(S):
    m, right, H, R = FALL; J = json.load(open(os.path.join(ROOT, 'models/apostles/fall.json'))); S['kits'] = S['kits'] + ['models/apostles/fall.json']; S['stackFall'] = [{'asset': 'ap_fall', 'pieces': J['pieces'], 'atM': m, 'right': right, 'fromM': m - 176, 'highM': H, 'wideM': R}]


if __name__ == '__main__':
    A, D = {}, []; b = lambda a: base64.b64encode(a.tobytes()).decode()
    for i, (P, N, C, t) in enumerate(pieces()): lo, hi = P.min(0), P.max(0); D.append([*[round(float(v), 1) for v in (lo + hi) / 2], round(float((hi - lo)[1] / 2), 1), t]); A[f'ap_fall{i}_vrachosfall'] = {'position': b(np.round(P * SCALE).astype(np.int16)), 'normal': b(np.round(N * 127).clip(-127, 127).astype(np.int8)), 'color': b(np.round(C).clip(0, 255).astype(np.uint8)), 'triangles': len(P) // 3}
    t = json.dumps({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Apostle that falls — tools/apostles/fall.py', 'pieces': D, 'assets': A}, separators=(',', ':')); open(os.path.join(ROOT, 'models/apostles/fall.json'), 'w').write(t); print(D, len(t) // 1024, 'KB', len(gzip.compress(t.encode(), 9, mtime=0)) // 1024, 'zipped', sum(a['triangles'] for a in A.values()))
