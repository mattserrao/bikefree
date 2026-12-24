#!/usr/bin/env python3
"""What grows on Siena's land (the owner, 24 Dec 2026: rolling clay hills and wheat, single cypresses, long views; one short oak wood). The satellite's woods in the country (km 0–13.5) become farmland but for the wood at km 8.6–9.1 and a
few far copses; the lawns and plots of the town edge stay as mapped. Run once:   python3 tools/far_cover.py siena && python3 tools/far_terrain_route.py siena && python3 tools/siena/ground.py"""
import os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from siena import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/siena/ground.py'; COUNTRY, WOOD = 13450, (8560, 9080)


def cover(a, r, m, side, copse):
    """a: the classes (1–3 woods, 4 meadow, 5 farmland, 6 scrub, 10 built, 12 orchard); r, m, side: how far off the road, at which metre; copse 0–1        pure"""
    out = a.copy(); wood = np.isin(a, (1, 2, 3, 6)); far = r > 420 + 900 * copse
    c = (m < COUNTRY) | ((r > 700) & (m < 17000)); out[c & wood] = 5; out[c & (a == 10)] = 5
    out[c & wood & far & (copse > .60)] = 1                                              # copses on the far slopes
    out[(m > WOOD[0]) & (m < WOOD[1]) & (r < 95 + 60 * copse)] = 1                       # the oak wood
    town = (m >= COUNTRY) & (r < 130); out[town & np.isin(a, (1, 2, 3, 6))] = 4            # gardens and streets are planted by hand (edge.py, avenue.py)
    out[(m >= COUNTRY) & (r < 420) & (a == 10)] = 4                                       # (the maps call the land round every house built-up, which is drawn as bare plots with pale lines between)
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/siena-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; assert NOTE not in H.get('provenance', {}).get('edits', []), 'done already'
    n = L['nx'] * L['ny']; a = np.frombuffer(body, np.uint8, n).reshape(L['ny'], L['nx']); J, I = np.mgrid[0:L['ny'], 0:L['nx']]
    la = L['north'] - (J + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (I + .5) * L['cellM'] / L['mlon']; r, m, s, _ = (np.reshape(q, a.shape) for q in way.near(la, lo))
    q = ndimage.gaussian_filter(np.random.default_rng(7).random(a.shape), 5); q = (q - q.min()) / (q.max() - q.min()); out = cover(a, r, m, s, q); print(np.bincount(a.ravel(), minlength=14), np.bincount(out.ravel(), minlength=14)); write(p, magic, H, out.tobytes() + body[n:], NOTE)
