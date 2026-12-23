#!/usr/bin/env python3
"""[london treatment, 23 Dec 2026] Smaller street kits, for any route: each model's corners list ("i") and its places ("p") are kept as steps from one number to the next ("j", "q"), which a web server's zip likes far better (js/world/toolbox/city/tokyo-street.js
loadStreetKit reads both). The same as tools/paris/pack.py, for the files you name; a file packed already stays as it is.      python3 tools/pack_kit.py models/london/*.json"""
import base64, gzip, json, os, sys
import numpy as np


def pack(path):
    was = open(path, 'rb').read(); d = json.loads(was)
    for lods in [*d['assets'].values(), *([v] for v in d.get('fars', {}).values())]:
        for L in lods:
            if 'p' in L: q = np.frombuffer(base64.b64decode(L.pop('p')), np.int16).reshape(-1, 4)[:, :3]; L['q'] = base64.b64encode(np.diff(q.astype(np.int32), axis=0, prepend=0).astype(np.int16).T.copy().tobytes()).decode()
            if 'i' in L: i = np.frombuffer(base64.b64decode(L.pop('i')), np.uint16).astype(np.int32); L['j'] = base64.b64encode(np.diff(i, prepend=0).astype(np.uint16).tobytes()).decode()
            if L.get('u') is not None and not any(base64.b64decode(L['u'])): del L['u']
    now = json.dumps(d, separators=(',', ':')).encode(); open(path, 'wb').write(now); print(os.path.basename(path), len(gzip.compress(was, 6, mtime=0)) // 1024, '->', len(gzip.compress(now, 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': [pack(f) for f in sys.argv[1:]]
