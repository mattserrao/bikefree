#!/usr/bin/env python3
"""tools/settle.py for KM18, whose scene script stands alone: finds level ground for what stands beside the road, keeps the moves in tools/sources/settle/km18.json, writes the scene again.
  python3 tools/km18/settle_km18.py"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); import settle
run = lambda **e: subprocess.run([sys.executable, os.path.join(HERE, 'km18_scene.py')], check=True, env={**os.environ, **e})
if __name__ == '__main__':
    run(BIKEFREE_RAW='1'); M, n = settle.solve('km18')
    open(os.path.join(settle.DIR, 'km18.json'), 'w').write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in M.items() if not (v is None and settle.KEEP_RUNS.search(k))) + '\n}\n'); run(); print(n)
