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


KIT = {'ak_rocka': B.boulder(61, 3.1, 2.7, 2.7), 'ak_rockb': B.boulder(62, 4.6, 4.3, 4.0), 'ak_rockc': B.boulder(63, 1.9, 1.35, 2.3), 'ak_rockd': heap}
if __name__ == '__main__': write(os.path.join(ROOT, 'models/aoraki/rocks.json'), KIT, 'Aoraki: erratics — tools/aoraki/rocks.py')
