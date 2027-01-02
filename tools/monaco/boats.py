#!/usr/bin/env python3
"""[monaco 3, 2 Jan 2027] The varnished speedboat that races the rider along the tunnel's open side (js/world/toolbox/life/lake-fleet.js "pace") and one like it at Portier's jetty. Bow at -z, y 0 the water, metres. Nobody's make.
   python3 tools/monaco/boats.py      -> models/monaco/boats.json"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from linncove import kit as L
from monaco.forms import V, tint, rgb
WOOD, DARK, PALE, CHROME, HIDE = '#9a4a22', '#6b2f16', '#e2b070', '#dfe6ea', '#f1e7d2'


def speedboat(crew):
    def f(far):
        m = V(640); n = 8 if far else 18; Z = np.linspace(4.6, -4.6, n + 1); half = lambda z: 1.28 * (1 - max(0, (-z - .2) / 4.4) ** 2.1) * (.93 + .07 * min(1, (4.6 - z) / 3)); deck = lambda z: .86 + .34 * max(0, -z / 4.6) ** 1.6; keel = lambda z: -.45 + .95 * max(0, (-z - 1.8) / 2.8) ** 2
        for a, b in zip(Z, Z[1:]):
            for s in (-1, 1):
                p = [(s * half(a) * .72, keel(a) + .12, a), (s * half(b) * .72, keel(b) + .12, b), (s * half(b), deck(b), b), (s * half(a), deck(a), a)]; w = [(s * half(a) * .72, keel(a) + .12, a), (s * half(b) * .72, keel(b) + .12, b), (0, keel(b), b), (0, keel(a), a)]; q = lambda P, c, g: m.quad(*(P if s < 0 else (P[1], P[0], P[3], P[2])), c, 0, g)
                q(p, WOOD, .3); m.quad(*(w if s > 0 else (w[1], w[0], w[3], w[2])), '#f2efe6')
                e = [(s * (half(a) + .03), deck(a) - .10, a), (s * (half(b) + .03), deck(b) - .10, b), (s * (half(b) + .03), deck(b) + .01, b), (s * (half(a) + .03), deck(a) + .01, a)]; q(e, CHROME, .6)
                if far: m.quad((0, deck(a) + .02, a), (s * half(a), deck(a), a), (s * half(b), deck(b), b), (0, deck(b) + .02, b), WOOD, 0, .3, both=True); continue
                k = 5      # planks of the deck, pale seams between them
                for i in range(k):
                    u0, u1 = i / k, (i + 1) / k
                    if not (-.9 < (a + b) / 2 < 3.0 and i < 4): m.quad((s * half(a) * u0, deck(a) + .03 * (1 - u0), a), (s * half(a) * u1, deck(a) + .03 * (1 - u1), a), (s * half(b) * u1, deck(b) + .03 * (1 - u1), b), (s * half(b) * u0, deck(b) + .03 * (1 - u0), b), WOOD if i % 2 else tint(WOOD, 1.16), 0, .35, both=True); m.quad((s * (half(a) * u1 - .03), deck(a) + .035, a), (s * half(a) * u1, deck(a) + .035, a), (s * half(b) * u1, deck(b) + .035, b), (s * (half(b) * u1 - .03), deck(b) + .035, b), PALE, both=True)
        b = half(4.6); m.quad((-b * .72, keel(4.6) + .1, 4.6), (b * .72, keel(4.6) + .1, 4.6), (b, deck(4.6), 4.6), (-b, deck(4.6), 4.6), DARK, 0, .3, both=True)
        m.box(0, .18, 1.05, 2.0, .08, 3.9, DARK); m.box(0, .26, .75, 1.95, .34, .62, HIDE); m.box(0, .58, 1.08, 1.95, .55, .18, HIDE); m.box(0, .26, 2.35, 1.95, .34, .62, '#3f9fae'); m.box(0, .58, 2.68, 1.95, .55, .18, '#3f9fae')
        for s in (-1, 1): m.quad((0, .92, -1.30), (s * 1.08, .90, -.55), (s * 1.02, 1.42, -.38), (0, 1.48, -1.02), '#bfe0ea', 0, .8, both=True); m.rod((0, 1.48, -1.02), (s * 1.02, 1.42, -.38), .025, .025, 4, CHROME)
        m.lathe(0, 1.22, -4.1, [(.05, 0), (.02, .5)], 4, CHROME); m.lathe(0, .86, 4.3, [(.03, 0), (.02, 1.5)], 4, CHROME); m.quad((0, 1.7, 4.32), (0, 1.6, 5.25), (0, 2.05, 5.25), (0, 2.15, 4.32), '#c8202c', both=True); m.quad((0, 1.95, 4.33), (0, 1.83, 5.25), (0, 1.62, 5.25), (0, 1.7, 4.33), '#f7f5f0', both=True)
        if crew:
            for x, z, c, hat, wave in ((-.48, .72, '#f7f5f0', '#f3e2b8', 0), (.48, .74, '#c8202c', '#e9c46a', 1), (-.1, 2.34, '#2f5a8a', '#4a3020', 1)):
                m.lathe(x, .58, z, [(.20, 0), (.25, .46), (.08, .62)], 6 if far else 9, c); m.ball(x, 1.36, z, .14, '#d9a27a', 7); m.ball(x, 1.44, z + .03, .15, hat, 7, sy=.72)
                for s in (-1, 1): m.rod((x + s * .22, 1.02, z), (x + s * (.42 if wave and s > 0 else .2), 1.62 if wave and s > 0 else .95, z - (.1 if wave and s > 0 else .5)), .05, .04, 5, '#d9a27a')
            if not far: m.lathe(-.48, .98, .22, [(.17, 0), (.19, .02), (.17, .04)], 10, '#2a1a12')
        return m
    return f


if __name__ == '__main__': L.write(os.path.join(ROOT, 'models/monaco/boats.json'), {'rb_speedboat': speedboat(True), 'rb_moored': speedboat(False)}, 'Monaco’s varnished speedboats: tools/monaco/boats.py')
