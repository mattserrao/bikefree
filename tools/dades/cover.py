#!/usr/bin/env python3
"""[dades treatment, 26 Dec 2026] The map of land cover: fields (which the engine draws as crops) along the river and on the steps by the villages, groves on the river's banks, dry scrub and rock everywhere else; no "built" ground, which comes out as grey sheets.
Run it whenever the places file was taken from main:      python3 tools/dades/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from dades import plan as P, way as W


def main():
    p = os.path.join(W.ROOT, 'routes/scenes/dades-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; K = H['landcoverClasses'].index; j, i = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; x, y = W.xy(la, lo); r, m, sd, _ = W.near(x, y); d, half, _ = P.river(x, y)
    C = np.full(la.shape, K('rock'), np.uint8); C[r < 260] = K('scrub'); green = np.zeros(la.shape, bool)
    for a, b in P.GREENS: green |= (m > a) & (m < b) & (d < 92) & (sd > 0) & (r > 10)
    for a, b, s, r0, r1, *_ in P.STEPS: green |= (m > a - 10) & (m < b + 10) & (sd == (1 if s == 'right' else -1)) & (r > r0 - 4) & (r < r1 + 8)
    C[green] = K('farmland'); out = bytearray(body); out[o:o + n] = C.tobytes()
    if bytes(out) != bytes(body): write(p, magic, H, bytes(out), 'tools/dades/cover.py')
    print(int(green.sum()), 'cells of field')


if __name__ == '__main__': main()
