#!/usr/bin/env python3
"""[swartberg treatment, 26 Dec 2026] The map of land cover: the Great Karoo is scrub, stones and bare rock, not pasture; orchards and lucerne only by the furrows of Prince Albert and by the farms; no "built" ground, which comes out as grey sheets.
Run it whenever the places file was taken from main:      python3 tools/swartberg/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from swartberg import plan as P, way as W


def main():
    p = os.path.join(W.ROOT, 'routes/scenes/swartberg-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; K = H['landcoverClasses'].index; j, i = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; x, y = W.xy(la, lo); r, m, sd, _ = W.near(x, y)
    C = np.full(la.shape, K('rock'), np.uint8); C[r < 420] = K('scrub'); out = bytearray(body); out[o:o + n] = C.tobytes()
    if bytes(out) != bytes(body): write(p, magic, H, bytes(out), 'tools/swartberg/cover.py')
    print({k: int((C == K(k)).sum()) for k in ('scrub', 'rock')})


if __name__ == '__main__': main()
