#!/usr/bin/env python3
"""[rastro treatment, 26 Dec 2026] The great rocks of the Serra: the two halves of the gate at km 13.6 (one leans over the road), the cheeks of the waterfall's bowl, knobs beside the bends: dark basalt in level beds, moss on every ledge. Cut out of a field like the Dadès's outcrops
(tools/dades/outcrop_kit.py) and drawn with the same weathered skin ("…_vrachosbeds", js/engine/weathered-rock.js). −z is the face to the road.
   python3 tools/rastro/rock_kit.py      → models/rastro/rock.json"""
import base64, gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dades import outcrop_kit as O
from rastro.way import ROOT, S
#        half its length, height, half its depth, clefts across it, seed, how far its head leans out to the road
SHAPES = {'a': (25, 21, 9.5, ((-9, 1.1), (8, .9)), 103, 3.6), 'b': (22, 17, 9, ((-4, 1.0), (11, .8)), 214, 1.2), 'c': (13, 24, 8, ((3, .9),), 325, 0.), 'd': (9, 9, 5.5, ((-2, .8),), 436, .5), 'e': (5, 5.5, 4, (), 547, 0.)}


def cut(q, c):
    a, h, b, cuts, sd, lean = q; was = O.field; O.field = lambda X, Y, Z, _: was(X, Y, Z + lean * np.clip(Y / h, 0, 1.2) ** 2, (a, h, b, cuts, sd))
    try: m = O.cut((a, h, b, cuts, sd), c)
    finally: O.field = was
    g = lambda k, t: np.frombuffer(base64.b64decode(m[k]), t).reshape(-1, 3).astype(float); P, N, C = g('position', '<i2') / O.SCALE, g('normal', 'i1') / 127, g('color', 'u1'); lum = C.mean(1) / 150; up = S(.25, .8, N[:, 1]); w = .5 + .5 * np.sin(P[:, 0] * .7 + P[:, 1] * .9 + sd)
    rock = np.outer(lum, (92, 94, 84)); moss = np.outer(lum, (74, 98, 40)); k = np.clip(up * (.75 + .3 * w) + .22 * S(.5, 1, w) * S(h * .1, 0, np.abs(P[:, 1] % 3.5 - 1)), 0, 1)[:, None]; C = rock + (moss - rock) * k; C *= (.72 + .28 * S(-1, 4, P[:, 1]))[:, None]
    m['color'] = base64.b64encode(np.clip(np.round(C / 6) * 6, 0, 252).astype(np.uint8).tobytes()).decode(); return m


def main():
    A = {}
    for k, q in SHAPES.items():
        big = q[0] > 12
        for l, c in enumerate((.95, 1.7, 3.2) if big else (.62, 1.1, 2.1)): A[f'rr_rocha{k}_vrachosbeds' + ('' if not l else f'-lod{l}')] = cut(q, c)
        print(k, [A[f'rr_rocha{k}_vrachosbeds' + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    f = os.path.join(ROOT, 'models/rastro/rock.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': O.SCALE, 'note': 'Serra do Rio do Rastro: tools/rastro/rock_kit.py', 'assets': A}, open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')


if __name__ == '__main__': main()
