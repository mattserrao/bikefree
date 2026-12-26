#!/usr/bin/env python3
"""The map calls every other house in Buenavista "residential", which the game builds as a block of flats four storeys high: here they are houses, like their neighbours. After tools/build_places.py masca:   python3 tools/masca/houses.py"""
import gzip, json, os, struct
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/masca-places.bin.gz')

if __name__ == '__main__':
    raw = gzip.decompress(open(PATH, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]; K = H['kinds']; to = K.index('house'); k = 0
    for b in H['buildings']:
        if K[b[4]] in ('apartments', 'industrial', 'commercial', 'public', 'hotel'): b[4] = to; k += 1
    js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(PATH, 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(k, 'blocks are houses now')
