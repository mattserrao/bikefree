#!/usr/bin/env python3
"""[rio treatment, 24 Dec 2026] The map calls the road through Tijuca "built" ground, and built ground is drawn as town paving: cobbles in the forest. Here the climb is forest floor, the Botanical Garden and the racecourse are grass.
Run it again whenever the places file was built or taken from main:      python3 tools/rio/cover.py && python3 tools/drop_houses.py rio"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from linncove.way import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/rio-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; built, grass, wood = (K.index(k) for k in ('built', 'meadow', 'broadleaf'))
    j, i = np.indices(C.shape).reshape(2, -1); la = L['north'] - (j + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (i + .5) * L['cellM'] / L['mlon']; r, m, lat, road = (np.asarray(q).reshape(la.shape) for q in Way('rio').near(la, lo)); was = C[j, i]
    climb = ((m > 10962) & (r < 150) | (m > 10880) & (r < 110) & (r > 13)) & (was != wood); lawn = ((m > 7690) & (m < 8370) & (lat < -8) & (lat > -190) | (m > 7110) & (m < 7700) & (lat > 9) & (lat < 260)) & (was != grass); C[j, i] = np.where(climb, wood, np.where(lawn, grass, was))
    W = Way('rio'); was_n = len(H['streets']); H['streets'] = [q for q in H['streets'] if not any(float(W.near(*a)[1]) > 10990 and float(W.near(*a)[0]) < 160 for a in q['pts'][::2] + q['pts'][-1:])]; print(was_n - len(H['streets']), 'paths out of the forest')      # (thin grey strips on the slopes)
    out = bytearray(body); out[o:o + n] = C.tobytes(); ((climb | lawn).any() or was_n != len(H['streets'])) and write(p, magic, H, bytes(out), 'tools/rio/cover.py'); print(int(climb.sum()), 'cells to forest,', int(lawn.sum()), 'to grass')
