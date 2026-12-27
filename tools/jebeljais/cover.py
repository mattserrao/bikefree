#!/usr/bin/env python3
"""[jebeljais treatment, 26 Dec 2026] The map of land cover: green on the stream's banks, bare rock and dry scrub everywhere else; no "built" ground, which comes out as grey sheets. Run it whenever the places file was taken from main:      python3 tools/jebeljais/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from jebeljais import plan as P, way as W


def main():
    p = os.path.join(W.ROOT, 'routes/scenes/jebeljais-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; K = H['landcoverClasses'].index; j, i = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; x, y = W.xy(la, lo); r, m, sd, _ = W.near(x, y); d, half, _ = P.river(x, y)
    C = np.full(la.shape, K('rock'), np.uint8); C[(r < 90) & (m < 5200)] = K('scrub'); g = d < half + 13; C[g & (r > 7) & (m < 5300)] = K('pasture'); new = L.get('beyond') != K('rock'); L['beyond'] = K('rock'); out = bytearray(body); out[o:o + n] = C.tobytes()
    if new or bytes(out) != bytes(body): write(p, magic, H, bytes(out), 'tools/jebeljais/cover.py')
    print(int(g.sum()), 'cells of green')


if __name__ == '__main__': main()
