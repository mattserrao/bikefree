#!/usr/bin/env python3
"""[masca treatment, 25 Dec 2026] The teeth of old basalt over the ravines, in the scenery kits' form (js/world/toolbox/city/kit-loader.js), so that the engine lays its rock on them (names that end in _aguja: ROCKY in js/engine/adopt.js):
  mc_catana_aguja Roque Catana, 74 m · mc_grande_aguja 46 m, mc_mediana_aguja 30 m, mc_menuda_aguja 17 m, mc_ancha_aguja a broad low one of 24 m           python3 tools/masca/rock_kit.py → models/masca/rock.json"""
import gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE
from masca.kit import ROOT, tooth
ROCKS = {'mc_catana_aguja': (74, 14.5, 18, 4, -26, (-5, 4)), 'mc_grande_aguja': (46, 10, 13, 11, -16, (3, -3)), 'mc_mediana_aguja': (30, 8.5, 10, 21, -10, (-2, 2)), 'mc_menuda_aguja': (17, 6, 8, 28, -7, (1, 1)), 'mc_ancha_aguja': (24, 14, 9, 37, -9, (2, 0))}


def main():
    A = {}
    for n, (H, a, b, seed, foot, lean) in ROCKS.items():
        for l in range(3): m = M(7); m.l = l; tooth(m, H, a, b, seed, l, foot, lean); q = m.out(); A[n + (f'-lod{l}' if l else '')] = q
        print(n, A[n]['triangles'])
    out = os.path.join(ROOT, 'models/masca/rock.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Masca — tools/masca/rock_kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':')); print(len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
