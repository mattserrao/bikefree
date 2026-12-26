#!/usr/bin/env python3
"""Which of the map's houses go (none.json, read by base.py): whatever stands where our village street is, the long blank blocks (the bottling plant, the hotels under the Roques), all that stands alone in the forest and the crater.
   git show origin/main:routes/scenes/teide-places.bin.gz > routes/scenes/teide-places.bin.gz; python3 tools/teide/none.py; python3 tools/nextregions_scenes.py teide; python3 tools/drop_houses.py teide; python3 tools/teide/lift.py"""
import gzip, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from teide import way as W

if __name__ == '__main__':
    raw = gzip.decompress(open(os.path.join(W.ROOT, 'routes/scenes/teide-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); out = []
    for b in H['buildings']:
        x, z = W.xz(b[0], b[1]); r, m, s, _ = (float(q) for q in W.near(np.array(x), np.array(z))); L = float(np.ptp(np.array(b[2], float).reshape(-1, 2) / 10, axis=0).max())
        if L > 21 or m > 1080 or (m <= 700 and r < 41) or (m > 700 and r < 30): out.append([round(b[0], 6), round(b[1], 6), 2])
    json.dump(out, open(os.path.join(W.ROOT, 'tools/teide/none.json'), 'w'), separators=(',', ':')); print(len(out), 'of', len(H['buildings']), 'go')
