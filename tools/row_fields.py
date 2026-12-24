#!/usr/bin/env python3
"""[ventoux treatment, 23 Dec 2026] Fields in rows beside a road (lavender, vines: js/engine/row-fields.js), from metres along it to the places a scene names. For any route.

    from row_fields import rows
    S['rowFields'], clear = rows('<id>', [('lavender', atM, 'right', along m, deep m), ('vine', atM, 'left', along m, deep m, turn), …]); S['viewLanes'] = S.get('viewLanes', []) + clear

atM: where the field's middle lies along the road; its near edge keeps 7.5 m from the road's middle at every point, bends too. The rows run away from the road, so that they open like a fan as it is ridden past;
turn (degrees, 0): turned from that; 90: rows along the road."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_slope import Way, R
KEEP = 7.5


def rows(rid, fields):
    """→ (the scene's rowFields, viewLanes that keep trees out of them)"""
    W = Way(rid); out, clear = [], []
    for kind, m, side, along, deep, *turn in fields:
        a = math.radians(W.head(m)); f = np.array([math.sin(a), math.cos(a)]); o = np.array([f[1], -f[0]]) * (1 if side == 'right' else -1); y, x = W.at(m); base = np.array([x * W.kx, y * R])      # (east, north)
        d = KEEP
        while True:      # further out until no corner or edge comes nearer than it may
            c = base + o * (d + deep / 2); E = np.array([c + f * u * along / 2 + o * v * deep / 2 for u in np.linspace(-1, 1, 25) for v in (-1, -.5, 0, .5, 1)]); r = W.near(E[:, 1] / R, E[:, 0] / W.kx)[0].min()
            if r >= KEEP: break
            d += .5; assert d < 60, (kind, m, 'does not fit beside the road')
        t = turn[0] if turn else 0; deg = (math.degrees(math.atan2(o[0], o[1])) + t) % 360; long, wide = (deep, along) if abs(t) < 45 else (along, deep)
        out.append({'kind': kind, 'lat': round(c[1] / R, 6), 'lon': round(c[0] / W.kx, 6), 'deg': round(deg, 1), 'longM': long, 'wideM': wide})
        na, nd = max(1, round(along / 15)), max(1, round(deep / 15))
        for i in range(na):
            for j in range(nd): q = c + f * ((i + .5) / na - .5) * along + o * ((j + .5) / nd - .5) * deep; clear.append({'lat': round(q[1] / R, 6), 'lon': round(q[0] / W.kx, 6), 'widthM': 12})
    return out, clear
