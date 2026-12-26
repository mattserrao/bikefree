#!/usr/bin/env python3
"""The map calls every other house in Buenavista "residential", which the game builds as a block of flats four storeys high: here they are houses, like their neighbours. After tools/build_places.py masca:   python3 tools/masca/houses.py"""
import gzip, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from masca import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/masca-places.bin.gz')

if __name__ == '__main__':
    raw = gzip.decompress(open(PATH, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]; K = H['kinds']; to = K.index('house'); k = 0
    # (whatever none.json missed by its middle: long blocks and what stands too near the road or on ground of ours)
    def stays(b):
        o = np.array(b[2], float).reshape(-1, 2) / 10; d, m, _, _ = (float(v) for v in way.near(*(np.array(v) for v in way.xz(b[0], b[1])))); return np.ptp(o, axis=0).max() < 21 and d > 26 and not (m > 21800 and d < 46) and not (m > 23000 and d < 320)
    was = len(H['buildings']); H['buildings'] = [b for b in H['buildings'] if stays(b)]; H['streets'] = []; print(was - len(H['buildings']), 'more taken out')
    for b in H['buildings']:
        if K[b[4]] in ('apartments', 'industrial', 'commercial', 'public', 'hotel'): b[4] = to; k += 1
    js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(PATH, 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(k, 'blocks are houses now')
