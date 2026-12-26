#!/usr/bin/env python3
"""The cable car, written into the route's places file as the map would have it (js/world/toolbox/structures/cables.js draws it): from the station beside the finish up the volcano's flank to its shoulder. Run after drop_houses.py; twice does no harm.      python3 tools/teide/lift.py"""
import gzip, json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from teide import land, way as W
STATION = (25030, -40.)      # where the cabins leave: metre of the ride, metres right of the road


def line():
    x, z = W.plan(*STATION); tx, tz = land.TOP; d = math.hypot(tx - x, tz - z); return [list(map(lambda v: round(v, 6), W.latlon(x + (tx - x) * k / d, z + (tz - z) * k / d))) for k in (0, d - 640)]


if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'routes/scenes/teide-places.bin.gz'); raw = gzip.decompress(open(p, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]
    H['lifts'] = [{'name': 'Teleférico del Teide', 'kind': 'cable_car', 'pts': line()}]; js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(p, 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(H['lifts'])
