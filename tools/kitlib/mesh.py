"""Solid things for placed models, on tools/pittsburgh_kit.py's M: a boulder, a plain person, colours mixed, and a mesh packed into the placed models' format (models/southern/falls.json).
noise here is a few sines over points in space; the noise that shapes land by the metre is kitlib/ground.py's."""
import base64, math
import numpy as np
from pittsburgh_kit import rgb
b64 = lambda a: base64.b64encode(a.tobytes()).decode(); SCALE = 50
mix = lambda a, b, k: rgb(a) * (1 - k) + rgb(b) * k
hexed = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
hue = lambda a, b, k: hexed(mix(a, b, k))
LICH = '#767b62'      # lichen: lump makes a squarer stone under it


def noise(p, seed):      # smooth and cheap: a few sines in three directions
    r = np.random.default_rng(seed); o = 0
    for k in range(7): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin(p @ d * (1.1 + k * .75) + r.uniform(0, 6)) / (1 + k * .55)
    return o / 2.6


def lump(m, at, size, seed, seg, base, top=None, rough=.16, flat=0, topfrom=.45):
    """A boulder or a clod: a ball pushed in and out, what faces up in another colour."""
    n, k = max(4, seg // 2), seg; V, I = [], []
    for j in range(n + 1):
        t = math.pi * j / n
        for i in range(k): a = 2 * math.pi * i / k; V.append((math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a)))
    V = np.array(V); q = 1 + rough * noise(V * 1.6, seed); P = np.sign(V) * np.abs(V) ** (.72 if seed < 20 and top == LICH else .86) * q[:, None]; P = P * size
    for j in range(n):
        for i in range(k): a, b, c, d = j * k + i, j * k + (i + 1) % k, (j + 1) * k + i, (j + 1) * k + (i + 1) % k; I += [(a, c, b), (b, c, d)]
    N = np.zeros_like(P)
    for a, b, c in I: f = np.cross(P[b] - P[a], P[c] - P[a]); N[[a, b, c]] += f
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    C = np.tile(rgb(base), (len(P), 1)) * (.86 + .16 * noise(V * 3.1, seed + 5))[:, None] * (.66 + .34 * np.clip((V[:, 1:2] + 1) / 1.1, 0, 1))
    if top is not None: w = np.clip((N[:, 1] - topfrom) * 3 + .8 * noise(V * 2.7, seed + 9), 0, 1)[:, None]; C = C * (1 - w) + rgb(top) * w
    m.add(P + np.array(at, float), N, C, [x for t in I for x in t])


def person(m, x, z, yaw, far, coat, legs, hat, sit=0, y=0., arms=()):      # a plain clean figure facing −z before the turn; arms: where each hand is
    c, s = math.cos(yaw), math.sin(yaw); T = lambda p: (x + p[0] * c - p[2] * s, y + p[1], z + p[0] * s + p[2] * c); n = (10, 7, 5)[far]; h = .52 if sit else .92; skin = '#d9a07a'
    for q in (-.11, .11):
        if sit: m.rod(T((q, h, 0)), T((q * 1.3, h, -.46)), .095, .08, n, legs); m.rod(T((q * 1.3, h, -.46)), T((q * 1.3, .06, -.50)), .08, .06, n, legs); m.ball(*T((q * 1.3, .07, -.58)), .085, '#3a2a20', n, sy=.7)
        else: m.rod(T((q, h, 0)), T((q * 1.25, .06, .02 * q)), .10, .07, n, legs); m.ball(*T((q * 1.25, .07, -.06)), .09, '#3a2a20', n, sy=.7)
    m.rod(T((0, h - .08, 0)), T((0, h + .34, 0)), .175, .20, n, coat); m.rod(T((0, h + .34, 0)), T((0, h + .55, 0)), .20, .10, n, coat); m.ball(*T((0, h + .76, -.01)), .145, skin, n + 2)
    m.lathe(*T((0, h + .82, 0)), [(.25, 0), (.25, .025), (.14, .03), (.125, .15), (.001, .16)], n + 2, hat)
    for q, hand in zip((-1, 1), arms): e = ((q * .30 + hand[0]) / 2 + q * .06, h + .28, hand[2] * .4); m.rod(T((q * .20, h + .46, 0)), T(e), .062, .055, n, coat); m.rod(T(e), T(hand), .055, .042, n, coat); m.ball(*T(hand), .055, skin, 6)
    return T


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); return {'position': b64(np.round(V[I] * SCALE).astype('<i2')), 'normal': b64(np.round(N[I] * 127).astype('i1')), 'color': b64(np.clip(C[I], 0, 255).astype('u1')), 'triangles': len(I) // 3}
