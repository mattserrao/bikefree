"""The Ghisallo's road in metres, and the level places laid beside it. at(m, right) → (lat, lon); the earth's radius is the engine's (sea_slope.Way)."""
import numpy as np
from sea_slope import Way
W = Way('ghisallo'); at, ele, END = W.at, W.ele, 13440
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# (from m, to m, side −1 left 1 right, level this far out from the road's middle: from, to, metres over the road, how wide the slope back to the old ground)
BENCHES = []


def benches(h, la, lo):
    r, m, side, road = W.near(la, lo); r, m, side, road = (np.reshape(q, h.shape) for q in (r, m, side, road)); out = h.copy()
    for a, b, sd, r0, r1, up, soft in BENCHES:
        k = S(a - soft, a, m) * S(b + soft, b, m) * S(r1 + soft, r1, r) * S(r0 - 3, r0, r) * (side == sd); out = out + (road + up - out) * k
    return out
