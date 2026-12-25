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
            if R.random() < .62: d = max(5.9, f - R.uniform(.2, 2.0)) if f < 14 else R.uniform(7, f - 1); beside(f'cn_boulder{R.randrange(3)}', q + R.uniform(-6, 6), sd * d, 'road', y='land', turn=R.uniform(-180, 180), scale=(.45 + .35 * R.random()) if d < 8 else R.uniform(.7, 1.7))
    for q in np.arange(M0 + 30, P.PASS + 30, 78): sd = 1 if int(q / 78) % 2 else -1; beside('ds_torch', q, sd * 5.3, 'road')
    for q, sd in ((M0 + 1215, 1), (M0 + 1180, -1)): beside('ds_tent', q, sd * 24, 'road', y='land'); beside('ds_fire', q + 10, sd * 15, 'road', y='land'); people(q + 8, sd * 13.5, 6, 'sit', 8)
    people(M0 + 1240, 7.2, 10, 'cheer', 22); people(P.PASS - 10, -6.4, 9, 'cheer', 16); people(P.PASS + 6, 6.4, 8, 'cheer', 14)
    for q in np.arange(P.PASS + 60, P.TEMPLE0 - 130, 92): sd = 1 if int(q / 92) % 2 else -1; beside('ds_torch', q, sd * 5.6, 'road'); beside('ds_tuft0', q + 30, -sd * 7, 'road', y='land')
