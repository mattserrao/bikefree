#!/usr/bin/env python3
"""[teide treatment, 26 Dec 2026] The land shaped by hand (land.py says how) in the baked ground and in the far land that phones and the horizon draw. Run on main's own files (it refuses a second time):
   git show origin/main:routes/scenes/teide-terrain.grid.bin.gz > routes/scenes/teide-terrain.grid.bin.gz; git show origin/main:routes/scenes/teide-far.json > routes/scenes/teide-far.json; python3 tools/teide/ground.py"""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from teide import land, way
PATH, FAR = (os.path.join(way.ROOT, 'routes/scenes', f) for f in ('teide-terrain.grid.bin.gz', 'teide-far.json')); NOTE = 'tools/teide/ground.py'

if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in str(G.H.get('provenance', {}).get('edits', [])), 'the land is shaped already'
    G.each(lambda h, la, lo: np.round(land.shape(h, *way.xz(la, lo)), 2)); G.save(NOTE)
    d = json.load(open(FAR)); assert 'raised' not in d; n = d['n']; H = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; s = (np.arange(n) - (n - 1) / 2) * d['cellM']; E, Z = np.meshgrid(s, s); la, lo = d['center'][0] - Z / 110540., d['center'][1] + E / (111320 * np.cos(np.radians(d['center'][0])))
    H = land.shape(H, *way.xz(la, lo), far=True); d['h'] = base64.b64encode(np.clip(np.round(H - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d['raised'] = f'Teide ({NOTE})'; json.dump(d, open(FAR, 'w'), separators=(',', ':')); print('highest', H.max())
