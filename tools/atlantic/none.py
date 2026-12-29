#!/usr/bin/env python3
"""The map's houses that stood where the sea now comes in, or at the end of the old road: none.json, circles for the scene's places.none.      python3 tools/atlantic/none.py && python3 tools/norway_scenes.py atlantic && python3 tools/drop_houses.py atlantic
Run on the places file as it was before the second round (git, 6b7ea7de7)."""
import gzip, json, os, struct, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from atlantic import edge
from atlantic.rock_kit import BACKS, Land, W, ROOT
if __name__ == '__main__':
    f = 'routes/scenes/atlantic-places.bin.gz'; b = subprocess.run(['git', 'show', '6b7ea7de7:' + f], cwd=ROOT, capture_output=True, check=True).stdout; open(os.path.join(ROOT, f), 'wb').write(b); raw = gzip.decompress(b); n = struct.unpack('<I', raw[4:8])[0]; B = json.loads(raw[8:8 + n])['buildings']
    la, lo = np.array([q[0] for q in B]), np.array([q[1] for q in B]); x, z = W.plan(la, lo); r, m, sd, _ = W.near(x, z); L, s = edge.shore(W); d, _ = s(x, z); L_ = Land(); low = np.min([L_.at(x + a, z + b) for a in (-12, 0, 12) for b in (-12, 0, 12)], 0); wet = (low < 1.5) | (m < 16830) & (sd < 0) & (d < 22) | (m > 16700) & (r < 1500) | (m > 15480) & (m < 16500) & (sd < 0) | (r < 11)
    area = np.array([abs(sum(a * d - c * b for a, b, c, d in zip(q[2][::2], q[2][1::2], q[2][2::2] + q[2][:1], q[2][3::2] + q[2][1:2]))) / 200 for q in B]); long_ = np.array([max(max(q[2][::2]) - min(q[2][::2]), max(q[2][1::2]) - min(q[2][1::2])) / 10 for q in B]); wet |= ((area > 620) | (long_ > 34)) & (r < 330); wet |= np.array([any(abs(a - c) < n / 2 + 9 and (q > 0) == (b > 0) and e < abs(b) + 2 * (8.5 + h * 1.1) + 9 for c, b, n, h in BACKS) for a, q, e in zip(m, sd, r)])      # (and the great plain sheds beside the road)
    out = [[round(float(a), 5), round(float(b), 5), 3] for a, b in zip(la[wet], lo[wet])]; json.dump(out, open(os.path.join(ROOT, 'tools/atlantic/none.json'), 'w'), separators=(',', ':')); print(len(B), 'houses,', len(out), 'go')
