"""The Ghisallo's road in metres, and the level places laid beside it. at(m, right) → (lat, lon); the earth's radius is the engine's (sea_slope.Way)."""
import numpy as np
from sea_slope import Way
W = Way('ghisallo'); at, ele, END = W.at, W.ele, 13440
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# (from m, to m, side −1 left 1 right, level this far out from the road's middle: from, to, metres over the road, how wide the slope back to the old ground)
BENCHES = [(1612, 1682, 1, 9, 37, 1.6, 14),      # the villa's terrace
           *[(a, b, s, 5, 22 if a < 3300 else 19, .1, 14) for a, b in ((2940, 3262), (3556, 3872), (4428, 4738)) for s in (-1, 1)]]      # Guggiate's street; the ways into Bellagio and out of it

# (from m, to m, side, from this far out, metres under the road there, metres down for each metre out): what stands higher goes, so that the lake shows from the saddle
FALLS = [(-40, 640, -1, 7, .8, .55), (1640, 1900, -1, 9, 1., .22), (2080, 2420, -1, 12, 1.2, .16)]


def benches(h, la, lo):
    r, m, side, road = W.near(la, lo); r, m, side, road = (np.reshape(q, h.shape) for q in (r, m, side, road)); out = h.copy()
    for a, b, sd, r0, r1, up, soft in BENCHES:
        k = S(a - soft, a, m) * S(b + soft, b, m) * S(r1 + soft, r1, r) * S(r0 - 3, r0, r) * (side == sd); out = out + (road + up - out) * k
    for a, b, sd, r0, up, fall in FALLS:
        k = S(a - 30, a + 30, m) * S(b + 40, b - 40, m) * S(260, 180, r) * S(r0 - 2, r0 + 3, r) * (side == sd); out = out + (np.minimum(out, np.maximum(road - up - fall * np.maximum(r - r0, 0), 186)) - out) * k
    return out
