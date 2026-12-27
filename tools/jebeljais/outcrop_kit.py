#!/usr/bin/env python3
"""[jebeljais treatment, 26 Dec 2026] Limestone that breaks out of the slopes, as placed models with the weathered skin ("…_vrachosbeds"): the Dadès's worn backs (tools/dades/outcrop_kit.py) in this mountain's grey and ochre.      python3 tools/jebeljais/outcrop_kit.py      → models/jebeljais/place.json"""
import base64, gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dades.outcrop_kit as O
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TONE = {'grigia': (.92, .90, .84), 'ocra': (1.12, .92, .66)}


def tinted(q, tone):
    c = np.frombuffer(base64.b64decode(q['color']), np.uint8).reshape(-1, 3).astype(float); l = (c[:, :1] * .3 + c[:, 1:2] * .5 + c[:, 2:] * .2); l = 158 + (l - l.mean()) * 1.15; return {**q, 'color': base64.b64encode(np.clip(np.round(l * tone / 6) * 6, 0, 252).astype(np.uint8).tobytes()).decode()}


def main():
    A = {}
    for k in 'abde':
        for l, c in enumerate((.85, 1.5, 2.8)):
            q = O.cut(O.SHAPES[k], c)
            for t, tone in TONE.items(): A[f'jais_{t}{k}_vrachosbeds' + ('' if not l else f'-lod{l}')] = tinted(q, tone)
    f = os.path.join(ROOT, 'models/jebeljais/place.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': O.SCALE, 'note': 'Jebel Jais: tools/jebeljais/outcrop_kit.py', 'assets': A}, open(f, 'w'), separators=(',', ':')); print({k: v['triangles'] for k, v in A.items() if 'grigia' in k}, os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')


if __name__ == '__main__': main()
