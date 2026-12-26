#!/usr/bin/env python3
"""The great stones the glaciers left (placed models, so that they wear the engine's own stone skin): a, b, c by themselves, d a heap.      python3 tools/aoraki/rocks.py      → models/aoraki/rocks.json"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from britain import rocks as B
from linncove.kit import M, write
B.GREY, B.DARK, B.PALE, B.TURF, B.STRAW = '#807e78', '#56554f', '#a09d94', '#7d7a45', '#a3935c'


def heap(far):
    m = M(77)
    for s, (a, b, c), (x, z) in ((71, (2.6, 1.9, 2.2), (0, 0)), (72, (1.7, 1.2, 1.5), (3.4, .8)), (73, (1.3, .9, 1.2), (-2.9, -1.0)), (74, (.9, .7, .9), (1.4, -2.4)), (75, (.8, .5, .7), (-1.2, 2.3)), (76, (.6, .45, .6), (4.6, -1.3))):
        q = B.boulder(s, a, b, c)(far); k = len(m.V); m.V += [v + [x, 0, z] for v in q.V]; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [i + k for i in q.I]
    return m


def lupins(far):      # a drift of them, 14 m along x (the engine draws its own flowers in its place: js/engine/prop-models.js)
    import numpy as np
    m = M(88); R = np.random.default_rng(88)
    for k in range((90, 44, 20)[far]): x, z, h = R.uniform(-7, 7), R.uniform(-1.6, 1.6), R.uniform(.6, 1.05); w = (.07, .10, .16)[far]; m.box(x, 0, z, w * 2.4, h * .5, w * 2.4, '#5f8a42'); m.box(x, h * .42, z, w, h * .6, w, ('#7a55b8', '#5a4fb0', '#c8609c', '#e6a0c4', '#8a6ac8', '#f0e8f2')[int(R.integers(6))])
    return m


KIT = {'ak_lupins': lupins, 'ak_wornrocka': B.boulder(61, 3.1, 2.7, 2.7), 'ak_wornrockb': B.boulder(62, 4.6, 4.3, 4.0), 'ak_wornrockc': B.boulder(63, 1.9, 1.35, 2.3), 'ak_wornrockd': heap}
if __name__ == '__main__': write(os.path.join(ROOT, 'models/aoraki/rocks.json'), KIT, 'Aoraki: erratics — tools/aoraki/rocks.py')
