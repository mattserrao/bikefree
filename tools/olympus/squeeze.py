#!/usr/bin/env python3
"""A street kit's file made lighter, after pack_kit.pack: triangles walked neighbour by neighbour and corners numbered as they are met (the lists zip to about a quarter), places kept to about 1/2000 of the model's size, colours and normals in steps the eye cannot see.
   python3 tools/olympus/squeeze.py models/olympus/gods.json"""
import base64, gzip, json, sys
from collections import defaultdict
import numpy as np
un = lambda s, t: np.frombuffer(base64.b64decode(s), t); en = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def order(I, n):
    """corner numbers (3 a triangle) → the same triangles, each beside the one before where it can be, corners numbered as met; and which old corner each new one is"""
    T = I.reshape(-1, 3).tolist(); E = defaultdict(list); key = lambda u, v: (u, v) if u < v else (v, u)
    for t, (a, b, c) in enumerate(T): [E[key(u, v)].append(t) for u, v in ((a, b), (b, c), (c, a))]
    done, out = [False] * len(T), []
    for s in range(len(T)):
        st = [(s, T[s])]
        while st:
            t, r = st.pop()
            if done[t]: continue
            done[t] = True; out.append(r); a, b, c = r
            for u, v in ((a, b), (c, a), (b, c)):
                for w in E[key(u, v)]:
                    if not done[w]: x = T[w]; k = next((i for i in range(3) if x[i] not in (u, v)), 0); st.append((w, x[k + 1:] + x[:k + 1]))
    J = np.array(out).ravel(); first = np.unique(J, return_index=True); old = first[0][np.argsort(first[1])]; m = np.zeros(n, int); m[old] = np.arange(len(old)); return m[J], old


def squeeze(path, fine=2000):
    D = json.load(open(path)); was = len(gzip.compress(open(path, 'rb').read(), 6, mtime=0))
    for lods in D['assets'].values():
        for L in lods:
            if 'j' not in L: continue
            n = L['n']; I = np.cumsum(un(L['j'], np.uint16).astype(np.int64)).astype(np.uint16).astype(int); X = np.cumsum(un(L['q'], np.int16).reshape(3, n).astype(np.int64), 1).astype(np.int16).T / L['s']; J, P = order(I, n); s = min(L['s'], max(20, round(fine / max(np.ptp(X, 0).max(), .1))))
            q = np.round(X[P] * s).astype(np.int64); L.update(s=s, n=len(P), j=en(np.diff(J, prepend=0).astype(np.uint16)), q=en(np.diff(q, axis=0, prepend=0).astype(np.int16).T.copy()))
            for k, t, step, lo in (('m', np.int8, 6, -127), ('c', np.uint8, 5, 0)): v = un(L[k], t).reshape(n, -1)[P].astype(int).copy(); w = v[:, :3]; w[:] = np.clip(np.round(w / step) * step, lo, 127 if lo else 255); L[k] = en(v.astype(t))
            for k in ('k', 'u'):
                if L.get(k) is not None: raw = base64.b64decode(L[k]); a = np.frombuffer(raw[:len(raw) // n * n], np.uint8).reshape(n, -1); L[k] = en(a[P])
    now = json.dumps(D, separators=(',', ':')).encode(); open(path, 'wb').write(now); print(path.split('/')[-1], was // 1024, '->', len(gzip.compress(now, 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': [squeeze(f) for f in sys.argv[1:]]
