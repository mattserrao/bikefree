"""Where things stand: beside the ride's own line, never in the lane, never in each other."""
import math
import numpy as np
from olympus import way as W
SIZE = {'oikia0': (10.8, 9.2), 'oikia1': (9, 9.6), 'oikia2': (12.4, 9.2), 'oikia3': (9.8, 10.2), 'oikia4': (11.6, 8.8), 'oikia5': (8.6, 9.2), 'stoa': (22.6, 7.4), 'stoab': (16.6, 7.4), 'naiskos': (10.8, 15.8), 'pagkos': (4, 2.8), 'krini': (5.6, 3.4), 'amforeis': (2, 1.6), 'amaxa': (2, 4.4), 'trapezi': (9.8, 4.4), 'erma': (.6, .6), 'sfigga': (3, 3), 'pyr': (.9, .9), 'dionysos': (4.7, 4.7), 'nymfi': (6.6, 6.6)}


class Ground:
    def __init__(s): s.items, s.boxes, s.bare = [], [], []
    def free(s, x, y, a, w, d, gap=.5, lane=5.2):
        c, q = math.cos(a), math.sin(a); g = [(i * (w / 2 + gap), j * (d / 2 + gap)) for i in (-1, -.5, 0, .5, 1) for j in (-1, -.5, 0, .5, 1)]; P = np.array([(x + u * c + v * q, y - u * q + v * c) for u, v in g]); la, lo = P[:, 1] / W.R, P[:, 0] / W.KX; r, *_ = W.near(la, lo)
        if r.min() < lane: return False
        for bx, by, ba, bw, bd in s.boxes:
            if math.hypot(bx - x, by - y) > (w + d + bw + bd) / 1.6: continue
            cc, qq = math.cos(ba), math.sin(ba); u = (P[:, 0] - bx) * cc - (P[:, 1] - by) * qq; v = (P[:, 0] - bx) * qq + (P[:, 1] - by) * cc
            if ((np.abs(u) < bw / 2) & (np.abs(v) < bd / 2)).any(): return False
        return True
    def put(s, asset, m, side, lat, rot=0, face='road', check=True, lane=5.2, gap=.4, bare=None, **o):
        """face road: its front (−z) looks at the road; back: at the rider who comes"""
        sg = 1 if side == 'right' else -1; h = W.head(m); f = {'road': h - 90 * sg, 'back': h + 180, 'along': h, 'away': h + 90 * sg}[face] + rot; la, lo = W.at(m, sg * lat); x, y = W.xy(la, lo); w, d = SIZE.get(asset, (2, 2)); w, d = w * o.get('scale', 1), d * o.get('scale', 1); a = math.radians(f)
        if check and not s.free(x, y, a, w, d, gap, lane): return False
        s.boxes.append((x, y, a, w, d)); s.items.append({'asset': asset, 'll': [la, lo], 'yaw': round(yaw(f), 1), **o})
        if bare: s.bare.append([round(m, 1), round(sg * lat, 1), bare])
        return True
def yaw(front): """compass way its front looks → the kit's turn (its front is −z, north, at 0; turning to the left)"""; return (-front) % 360
def off_road(asset, m, right, front, **o): la, lo = W.at(m, right); return {'asset': asset, 'll': [la, lo], 'yaw': round(yaw(front), 1), **o}
