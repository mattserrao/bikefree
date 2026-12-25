#!/usr/bin/env python3
"""Does anything of Meteora's road kit stand in the lane? Every thing's box against the whole road, both passes: less than 3.9 m from the middle is a fault (tools/polish/lane_check.py does not read road kits).      python3 tools/meteora/check.py"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora import Road
from meteora.street_kit import EXTRA


def main():
    W = Road(); S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../routes/scenes/meteora.json'))); B, bad = {}, 0
    for q in S['roadKit']['items']:
        n = q['asset']; k = q.get('scale', 1)
        if n not in B: V = np.array(EXTRA[n](1).V, float); V = V[(V[:, 1] > .25) & (V[:, 1] < 4)]; B[n] = (V[:, 0].min(), V[:, 0].max(), V[:, 2].min(), V[:, 2].max())
        x0, x1, z0, z1 = (v * k for v in B[n])
        if 'll' in q: x, y = W.xy(*q['ll']); a = math.radians(-q['yaw'])
        else: sd = -1 if q['side'] == 'left' else 1; x, y = W.pos(q['atM'], sd * q['lat']); a = math.radians(W.head(q['atM']) - 90 * sd - q.get('rot', 0))      # (its front, −z, looks at the road)
        P = [(x + u * math.cos(a) - v * math.sin(a), y - u * math.sin(a) - v * math.cos(a)) for u in np.linspace(x0, x1, 5) for v in np.linspace(z0, z1, 5)]; r, m, _, _ = W.near(*W.ll(*np.array(P).T)); i = int(np.argmin(r))
        if r[i] < 3.9 and 'y' not in q or r[i] < 3.9 and abs(q['y'] - W.ele(float(m[i]))) < 6: bad += 1; print(f"{n} {q.get('atM', 'on the map')} {q.get('side', '')}: {r[i]:.1f} m from the road at {m[i]:.0f}")
    print(len(S['roadKit']['items']), 'things,', bad, 'in the lane')


if __name__ == '__main__': main()
