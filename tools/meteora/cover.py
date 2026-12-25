#!/usr/bin/env python3
"""[meteora treatment, 25 Dec 2026] The map calls whole hillsides "built", and built ground is drawn as grey sheets with bare joints: here it is grass, but for the middle of Kalambaka.
Run it whenever the places file was taken from main:      python3 tools/meteora/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from meteora import Road
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    p = os.path.join(ROOT, 'routes/scenes/meteora-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; built, grass = K.index('built'), K.index('meadow')
    j, i = np.nonzero(C == built); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; r, m, side, road = Road().near(la, lo); stay = (r < 34) & ((m < 960) | (m > 12860) | (m > 1490) & (m < 1720)); C[j[~stay], i[~stay]] = grass; out = bytearray(body); out[o:o + n] = C.tobytes()
    if (~stay).any(): write(p, magic, H, bytes(out), 'tools/meteora/cover.py')
    print(int((~stay).sum()), 'cells of', len(j), 'built ones changed')


if __name__ == '__main__': main()
