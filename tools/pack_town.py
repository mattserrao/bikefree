#!/usr/bin/env python3
"""[sydney treatment, 23 Dec 2026] A house kit (bikefree-town-1: models/town/*.json) stored so that a web server's zip likes it: every number as the step from the one before it, first all x, then all y …, a number's low bytes apart from its high ones.
Nothing is lost: unpack() gives back the same bytes. A level packed so carries "d": 1; js/world/toolbox/city/old-town.js loadTown reads both. The last step of building a kit (tools/blender/town/town_rocks.py).      python3 tools/pack_town.py models/town/town-rk.json"""
import base64, gzip, json, os, sys
import numpy as np
KEYS = {'p': (2, 4), 'm': (1, 4), 'c': (1, 4), 'k': (1, 4), 'i': (2, 1)}      # (bytes a number, numbers a corner)


def squeeze(raw, w, n):
    v = np.frombuffer(raw, '<u2' if w == 2 else 'u1').reshape(-1, n).T; v = np.diff(v, axis=1, prepend=v.dtype.type(0)).astype(v.dtype).reshape(-1); return v.tobytes() if w == 1 else np.concatenate([(v & 255).astype('u1'), (v >> 8).astype('u1')]).tobytes()
def spread(raw, w, n):
    b = np.frombuffer(raw, 'u1'); v = b if w == 1 else b[:len(b) // 2].astype('<u2') | b[len(b) // 2:].astype('<u2') << 8; return np.cumsum(v.reshape(n, -1), axis=1, dtype=v.dtype).T.copy().tobytes()
def each(L, f): [L.__setitem__(q, base64.b64encode(f(base64.b64decode(L[q]), *KEYS[q])).decode()) for q in KEYS]


def pack(path):
    was = open(path, 'rb').read(); d = json.loads(was)
    for a in d['assets'].values():
        for L in a['lods']:
            if not L.get('d'): old = {q: L[q] for q in KEYS}; each(L, squeeze); back = dict(L); each(back, spread); assert all(back[q] == old[q] for q in KEYS); L['d'] = 1
    now = json.dumps(d, separators=(',', ':')).encode(); open(path, 'wb').write(now); print(os.path.basename(path), len(gzip.compress(was, 6, mtime=0)) // 1024, '->', len(gzip.compress(now, 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': [pack(f) for f in sys.argv[1:]]
