#!/usr/bin/env python3
"""Lofoten's own small models, in numpy: a blue-grey arctic fox, a photographer's tripod with its red lamp. Three levels each, in the placed models' format.
  python3 tools/lofoten/kit.py      → models/lofoten/finds.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'falls'))
from pittsburgh_kit import M
from kit import lump, pack, SCALE      # Falls Creek's helpers (tools/falls/kit.py)
FUR, FURL, FURD, NOSE = '#59616e', '#8a94a3', '#3b414c', '#101216'


def tube(m, pts, rad, cols, seg, squash=1.0):      # one smooth skin along a line: rings of radius rad, each its own colour
    P = np.array(pts, float); V, N, C, I = [], [], [], []; cols = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in cols]
    for j, p in enumerate(P):
        d = P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .95 else np.array((1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(u, d)
        for i in range(seg): a = 2 * math.pi * i / seg; n = u * math.cos(a) + w * math.sin(a); V.append(p + (u * math.cos(a) * squash + w * math.sin(a)) * rad[j]); N.append(n); C.append(cols[j] * (.72 + .34 * max(0, n[1] * .5 + .5)))
    for j in range(len(P) - 1):
        for i in range(seg): a, b = j * seg + i, j * seg + (i + 1) % seg; I += [a, b, a + seg, b, b + seg, a + seg]
    A = np.array(V); t = I[:3]; f = np.cross(A[t[1]] - A[t[0]], A[t[2]] - A[t[0]])
    if f @ N[t[0]] < 0: I = [k for q in range(0, len(I), 3) for k in (I[q], I[q + 2], I[q + 1])]
    m.add(V, N, np.array(C), I)


def fox(far):      # front −z, standing, its head turned to the road: thick winter fur, small round ears, a tail as long as its body
    m = M(5); s = (18, 11, 7)[far]
    tube(m, [(0, .44, .40), (0, .44, .34), (0, .45, .20), (0, .43, .02), (0, .45, -.16), (0, .50, -.27), (.01, .56, -.34), (.02, .60, -.40), (.03, .585, -.47), (.04, .565, -.53), (.05, .555, -.585)], [.02, .12, .165, .160, .165, .140, .112, .098, .060, .034, .012], [FUR, FUR, FUR, FUR, FUR, FURL, FURL, FURL, FURL, FURL, NOSE], s, .92)
    tube(m, [(0, .45, .34), (-.02, .44, .46), (-.07, .38, .60), (-.13, .31, .74), (-.18, .27, .88), (-.21, .26, .99)], [.05, .085, .115, .120, .090, .01], [FUR, FUR, FUR, FUR, FURL, FURL], max(6, s - 4))
    for x in (-.058, .092): tube(m, [(x, .655, -.375), (x + .004, .715, -.37), (x + .008, .765, -.365)], [.040, .032, .004], [FUR, FUR, FURD], max(5, s // 2), 1.0)
    if far < 2:
        for x in (-.030, .088): m.ball(x, .618, -.462, .012, NOSE, 6, gloss=.8)
    for x, z in ((-.075, -.19), (.075, -.15), (-.08, .24), (.08, .19)): k = .03 if z > 0 else 0; tube(m, [(x, .42, z), (x, .26, z + k), (x, .13, z + k * 1.4), (x, .03, z - .005), (x, .0, z - .03)], [.075, .050, .032, .034, .026], [FUR, FUR, FURD, FURD, FURD], max(5, s // 2))
    return m


def tripod(far):      # front −z: three legs, a camera with a long hood tilted at the sky, a bag in the snow
    m = M(9); D, G = '#23262b', '#4a5058'
    for a in (.3, 2.4, 4.5): m.rod((0, 1.28, 0), (math.cos(a) * .48, -.05, math.sin(a) * .48), .020, .013, (6, 5, 3)[far], D)
    m.box(0, 1.27, 0, .10, .09, .10, G); m.box(0, 1.37, 0, .17, .12, .10, D); m.rod((0, 1.44, -.04), (0, 1.52, -.26), .050, .062, (12, 8, 5)[far], D); m.box(.45, -.02, .55, .42, .28, .24, '#a5342a', .5, snow=.03)
    return m


KIT = {'lo_fox': fox, 'lo_tripod': tripod}
if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'lofoten', 'finds.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Lofoten: an arctic fox, a photographer’s tripod — tools/lofoten/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p))
