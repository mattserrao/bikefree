"""[cairo, 25 Dec 2026] Km 16.4-20.4: the red canyon, its arch, its fallen rocks and torches, the pass, the bends down."""
import numpy as np
from . import plan as P
from .place import R, beside, ground, put
from .plan import at, height, off, way


def apply(S, api):
    m = api['m']; people = api['people']; M0 = P.MOUTH; floor = lambda q: float(np.interp(q - M0, *np.array(P.WIDE).T))
    for q, k in ((M0 + 800, 1.0), (M0 + 1880, .92)): beside('cn_arch', q, .01, 'back', y=-.6, scale=k)
    for i, q in enumerate(np.arange(M0 - 40, P.PASS + 60, 17)):
        for sd in (-1, 1):
            f = floor(q)
            if R.random() < .62: d = max(5.9, f - R.uniform(.2, 2.0)) if f < 14 else R.uniform(7, f - 1); beside(f'cn_boulder{R.randrange(3)}', q + R.uniform(-6, 6), sd * d, 'road', y=-.25, turn=R.uniform(-180, 180), scale=(.45 + .35 * R.random()) if d < 8 else R.uniform(.6, 1.1))
    for q in np.arange(M0 + 30, P.PASS + 30, 78): sd = 1 if int(q / 78) % 2 else -1; beside('ds_torch', q, sd * 5.3, 'road')
    for q, sd in ((M0 + 1215, 1), (M0 + 1180, -1)): beside('ds_tent', q, sd * 24, 'road', y='land'); beside('ds_fire', q + 10, sd * 15, 'road', y='land'); people(q + 8, sd * 13.5, 6, 'sit', 8)
    # halls cut into the red rock round the open courts, and a very old drawing
    for q, d, k in ((M0 + 1190, 52, 1.25), (M0 + 1260, -47, 1.1), (M0 + 1130, -42, .95), (M0 + 1895, 26, .95), (M0 + 1915, -26, .9), (M0 + 562, -30, .95), (M0 + 1348, -26.5, 1.0), (M0 + 1962, 19, .8)): beside('cn_tomb', q, d, 'road', y=-.1, scale=k); [beside('ds_torch', q + e, d * .8, 'road', y=-.05, scale=1.3) for e in (-9, 9)]
    beside('cn_glyph', M0 + 575, 21, 'road', y='land', turn=20, scale=1.15)
    people(M0 + 1240, 7.2, 10, 'cheer', 22); people(P.PASS - 10, -6.4, 9, 'cheer', 16); people(P.PASS + 6, 6.4, 8, 'cheer', 14)
    # going down: the temple's forecourts, long gone to the desert: columns, a king to his chest, a fallen needle
    for i, (k, d0, sd, dy, sc) in enumerate((('tm_stub0', 330, -1, -1.5, 1), ('tm_obelisk', 420, 1, -9, 1), ('tm_stub1', 520, -1, -2, 1), ('tm_col1', 610, 1, -8, 1), ('tm_king', 730, -1, -4.5, 1.15), ('tm_stub0', 800, 1, -.8, 1), ('tm_col0', 905, -1, -7, 1), ('tm_col0', 960, 1, -5, 1), ('tm_stub1', 1030, -1, -1, 1), ('tm_king', 1110, 1, -2.5, 1.15), ('tm_col1', 1190, -1, -4, 1), ('tm_obelisk', 1290, 1, -3, 1), ('tm_col0', 1360, -1, -2.5, 1), ('tm_col0', 1420, 1, -1.2, 1), ('tm_col1', 1480, -1, -1.0, 1), ('tm_col1', 1530, 1, -.6, 1))):
        q = P.PASS + d0; d = sd * (13 + (i * 5) % 9)
        if q < P.TEMPLE0 - 120: p = off(q, d); u = way(q); r = np.array((u[1], -u[0])) * -sd; put(k, p, r, y=ground(p) + dy, scale=sc); beside('ds_torch', q + 6, sd * 8.5, 'road', y='land', scale=1.2) if i % 2 else beside('tm_drum', q - 8, d * .8, 'road', y='land', turn=40 * i)
    for q in np.arange(P.PASS + 60, P.TEMPLE0 - 130, 92): sd = 1 if int(q / 92) % 2 else -1; beside('ds_torch', q, sd * 5.6, 'road'); beside('ds_tuft0', q + 30, -sd * 7, 'road', y='land')
