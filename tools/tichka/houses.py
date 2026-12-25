#!/usr/bin/env python3
"""The map's own buildings: outside Taddert they stood in the way of the new places, or hung as plain white boxes over the road (km 20.2, the sheds at the finish). Writes none.json, which land.py puts in the scene's places.none.
   python3 tools/tichka/houses.py && python3 tools/morocco_scenes.py tichka && python3 tools/drop_houses.py tichka       [tichka treatment, 24 Dec 2026]"""
import gzip, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tichka import Road
HERE = os.path.dirname(os.path.abspath(__file__)); W = Road(); raw = gzip.decompress(open(os.path.join(HERE, '../../routes/scenes/tichka-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; B = json.loads(raw[8:8 + n])['buildings']; out = []
for b in B:
    r, m, _, _ = (float(v) for v in W.near(np.array(b[0]), np.array(b[1])))
    if not (15400 < m < 16100 and r > 24): out.append([round(b[0], 6), round(b[1], 6), 1.5])
json.dump(out, open(os.path.join(HERE, 'none.json'), 'w')); print(len(B), 'on the map,', len(out), 'taken out')
