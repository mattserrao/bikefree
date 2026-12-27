#!/usr/bin/env python3
"""[alpedhuez treatment, 26 Dec 2026] Alpe d'Huez, all 127 km of it from Gap: tools/alpedhuez/template.json (the scene as it was before the treatment; the Tourmalet and Mount Fuji copy that) dressed by the parts in tools/alpedhuez/.

    python3 tools/alpedhuez_scenes.py      → routes/scenes/alpedhuez.json

The Italian scripts start from tools/sources/alpedhuez-base.json, which this route no longer reads.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
OUT = os.path.join(ROOT, 'routes', 'scenes', 'alpedhuez.json')


def alpedhuez():
    import alpedhuez as A
    return A.dress(json.load(open(os.path.join(ROOT, 'tools', 'alpedhuez', 'template.json'))), {})


if __name__ == '__main__':
    S = alpedhuez(); open(OUT, 'w').write('{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in S.items()) + '\n}\n'); print('wrote routes/scenes/alpedhuez.json')
