#!/usr/bin/env python3
"""[cairo, 25 Dec 2026] The camera's turns, written into tools/sights/glances.json as Cairo's own block (nothing else in that file is touched).   cd tools; python3 -m cairo.glances"""
import json, os
import numpy as np
from . import plan as P, way
from .plan import find, off
m = way.m; F = P.BR1; a = P.TEMPLE0; st = P.STEP; king = P.VIEW - 330
def g(name, fr, to, p, top, deg, wide=3, back=2, ease=50, **o): la, lo = P.ll(*p); return {'name': name, 'fromM': round(m(fr)), 'toM': round(m(to)), 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': deg, 'backM': back, 'wideDeg': wide, 'easeM': ease, **o}
LIST = [g('Sails on the Nile', P.QUAY + 210, P.QUAY + 470, off(P.QUAY + 520, 120), 16, 48, 8), g('A water wheel', F + 330, F + 412, off(F + 420, 9), 3, 16, -4, 0, 30), g('A fallen king', king - 95, king - 22, off(king, -15), 58, 24, -4, 0, 30), g('The pyramids from the dunes', P.VIEW - 230, P.VIEW + 60, P.PYR['Khafre'][:2], 150, 34, -8, 0, 70),
        g('The oasis', P.VIEW + 1100, P.VIEW + 1165, off(P.VIEW + 1186, -31), 24, 44, 0, 1, 44, liftM=2.6, downDeg=7),
        g('The Step Pyramid', P.STEPM - 700, P.STEPM - 130, st[:2], 118, 44, 4, 2, 90), g('First sight from the pass', P.PASS + 10, P.PASS + 190, P.PYR['Khafre'][:2], 250, 30, -10, 0, 60), g('Somebody waves', a + 14, a + 50, off(a + 60.6, 5.7), 48, 16, -8, 0, 20), g('A mummy in training', a + 130, a + 157, off(a + 164.6, 4.9), 47, 14, -8, 0, 18), g('The Great Sphinx', P.SPHINXM - 300, P.SPHINXM - 105, (P.SPHINX[0], P.SPHINX[1] - 8), 60, 24, 0, 2, 70)]
def main():
    f = os.path.join(P.ROOT, 'tools/sights/glances.json'); T = open(f).read(); was = json.loads(T); body = ' "cairo": [\n' + ',\n'.join('  ' + json.dumps(q, ensure_ascii=False) for q in LIST) + '\n ]'
    if 'cairo' in was: i = T.index(' "cairo": ['); j = T.index('\n ]', i) + 3; T = T[:i] + body + T[j:]
    else: j = T.rindex('\n}'); T = T[:j].rstrip() + ',\n' + body + '\n}\n'
    now = json.loads(T); assert {k: v for k, v in now.items() if k != 'cairo'} == {k: v for k, v in was.items() if k != 'cairo'}; open(f, 'w').write(T); print('glances', len(LIST))
if __name__ == '__main__': main()
