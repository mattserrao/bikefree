"""Forms for Chicago's kits, on top of Venice's and Monaco's: steel, brick, terracotta and limestone. A front looks along -z and stands at z 0; y 0 is the pavement. Metres. [chicago, 28 Dec 2026]"""
import math
import numpy as np
from venice.forms import V, tint, rgb, head, outline, window, door, rail, dome, LIT, GLASS
STEEL, STEEL2, RIVET, RUST, TIE, RAIL, CONC, CONC2, LIME, LIME2, TERRA, BRICK, BRICK2, DARK = '#6d5a4a', '#57483c', '#83705d', '#8a4f35', '#54473a', '#b9bcbc', '#8d8a83', '#77746e', '#d9cfba', '#c4b89f', '#efe6d2', '#9a5140', '#7d4336', '#2f3236'
GREEN, GOLD, GLOWW, PANE, SODIUM = '#4f6a5c', '#d4a53c', '#e9bd84', '#36454f', '#ffb864'
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f


class Curve:
    """a line on the map that knows its length: at(s), right(s), h(s) over the lake"""
    def __init__(c, P, h, step=1.0):
        P = np.array(P, float); D = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, round(D[-1] / step)) + 1; c.S = np.linspace(0, D[-1], n); c.P = np.c_[np.interp(c.S, D, P[:, 0]), np.interp(c.S, D, P[:, 1])]; g = np.gradient(c.P, axis=0); g /= np.hypot(*g.T)[:, None]; c.R = np.c_[g[:, 1], -g[:, 0]]; c.H = np.array([h(*q) for q in c.P]) if callable(h) else np.interp(c.S, D, h); c.len = float(D[-1])
    def _i(c, A, s): return np.array([np.interp(s, c.S, A[:, k]) for k in (0, 1)])
    def at(c, s): return c._i(c.P, s)
    def right(c, s): r = c._i(c.R, s); return r / np.hypot(*r)
    def way(c, s): r = c.right(s); return np.array((-r[1], r[0]))
    def off(c, s, d=0, along=0): return c.at(s) + d * c.right(s) + along * c.way(s)
    def h(c, s): return float(np.interp(s, c.S, c.H))
def rounded(P, r):
    """a polyline with its corners as arcs of radius r"""
    o = [np.array(P[0], float)]
    for a, b, c in zip(P, P[1:], P[2:]):
        a, b, c = (np.array(q, float) for q in (a, b, c)); u, v = a - b, c - b; lu, lv = np.hypot(*u), np.hypot(*v); u /= lu; v /= lv; turn = math.pi - math.acos(max(-1, min(1, float(u @ v))))
        if turn < .06: o.append(b); continue
        t = min(r * math.tan(turn / 2), lu * .48, lv * .48); q0, q1 = b + u * t, b + v * t
        for k in np.linspace(0, 1, max(4, int(turn * r / 1.5))): o.append((1 - k) ** 2 * q0 + 2 * k * (1 - k) * (b * .82 + (q0 + q1) * .09) + k * k * q1)
    return o + [np.array(P[-1], float)]
