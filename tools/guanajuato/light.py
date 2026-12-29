"""The light of the sunk streets, worked out beforehand and kept in the stones: candles and lanterns throw it on walls, vault, pavement and kerb, and what they light throws it on once more. [guanajuato, second round, 28 Dec 2026, after the velodrome's hall]

    SRC                       the lights: metre, right of the middle, height over the road, strength, reach of its soft middle (m)
    B = Bounce(a, b, P)       the light that has gone from stone to stone in a vault from a to b with the profile P
    lit(m, d, h, n, bounce)   how much falls on a place (metre, right, height; n: which way it faces, along, right, up)
    code(e)                   the same as a face's "glow" (js/world/toolbox/materials/kit-stone.js turns it back: 3.2 g²)

A vault has no corner to hide behind, so no ray needs to be tested for what stands in its way."""
import math
import numpy as np
TOP = 3.2
SRC = np.zeros((0, 5))
def sources(L): global SRC; SRC = np.array(sorted(L), float).reshape(-1, 5)
code = lambda e: np.sqrt(np.clip(np.asarray(e) / TOP, 0, 1))


def direct(m, d, h, n, reach=16):
    """m, d, h: arrays of places; n: (k, 3)"""
    m, d, h = (np.atleast_1d(np.asarray(v, float)) for v in (m, d, h)); n = np.atleast_2d(n); out = np.zeros(len(m)); o = np.argsort(m)
    for k in range(0, len(o), 400):
        i = o[k:k + 400]; a, b = np.searchsorted(SRC[:, 0], (m[i].min() - reach, m[i].max() + reach)); Q = SRC[a:b]
        if not len(Q): continue
        v = np.stack([Q[None, :, 0] - m[i, None], Q[None, :, 1] - d[i, None], Q[None, :, 2] - h[i, None]], -1); r2 = (v ** 2).sum(-1); s = Q[None, :, 4] ** 2
        c = (v * n[i][:, None, :]).sum(-1) / np.sqrt(r2 + 1e-9); f = np.clip(c * .86 + .14, 0, 1) * Q[None, :, 3] / (r2 + s) * np.clip(1 - r2 / reach ** 2, 0, 1) ** 2; out[i] = f.sum(1)      # (a flame is no point: a little light comes round the edge)
    return out


class Bounce:
    """patches 2 m long round the whole section, floor too: what each gets straight from the flames it gives on, and that once more"""
    def __init__(s, a, b, P, road=4.0, step=2.0, stone=.46, floor=.34):
        R = [(-x, y) for x, y in P[:-1]] + [(x, y) for x, y in P[::-1]]; W = P[0][0]; R += [(W * t, 0) for t in np.linspace(1, -1, 8)[1:-1]]      # (once round: up the left, over the crown, down the right, back over the floor)
        q = np.array(R + R[:1], float); c = (q[:-1] + q[1:]) / 2; e = q[1:] - q[:-1]; L = np.hypot(*e.T); N = np.c_[-e[:, 1], e[:, 0]] / L[:, None]; inn = np.array((0, 2.4)) - c; N *= np.where((N * inn).sum(1) < 0, -1, 1)[:, None]
        s.M = np.arange(a + step / 2, b, step); s.c, s.k = c, len(c); m = np.repeat(s.M, s.k); D, H = np.tile(c[:, 0], len(s.M)), np.tile(c[:, 1], len(s.M)); n = np.c_[np.zeros(len(m)), np.tile(N[:, 0], len(s.M)), np.tile(N[:, 1], len(s.M))]
        E = direct(m, D, H, n); A = np.tile(L * step, len(s.M)); al = np.where(H < .05, floor, stone); X = np.c_[m, D, H]; G = E.copy(); s.G = np.zeros_like(E)
        for _ in range(2):
            out = np.zeros_like(E)
            for j in range(len(s.M)):
                i = np.arange(j * s.k, (j + 1) * s.k); a_, b_ = max(0, j - 6), min(len(s.M), j + 7); o = np.arange(a_ * s.k, b_ * s.k); v = X[o][None] - X[i][:, None]; r2 = (v ** 2).sum(-1) + .5; ci = np.clip((v * n[i][:, None]).sum(-1), 0, None) / np.sqrt(r2); co = np.clip(-(v * n[o][None]).sum(-1), 0, None) / np.sqrt(r2); out[i] = (ci * co / (math.pi * r2) * (G[o] * al[o] * A[o])[None]).sum(1)
            G = out; s.G += out
        s.G = s.G.reshape(len(s.M), s.k)
    def at(s, m, d, h):
        """by the nearest patches: a soft mean over the section, straight between the metres"""
        m, d, h = (np.atleast_1d(np.asarray(v, float)) for v in (m, d, h)); w = np.exp(-(((d[:, None] - s.c[None, :, 0]) ** 2 + (h[:, None] - s.c[None, :, 1]) ** 2) / 1.6)) + 1e-9; w /= w.sum(1, keepdims=True)
        j = np.clip((m - s.M[0]) / (s.M[1] - s.M[0]), 0, len(s.M) - 1.001); i = j.astype(int); f = (j - i)[:, None]; return ((s.G[i] * (1 - f) + s.G[i + 1] * f) * w).sum(1)
