#!/usr/bin/env python3
"""[chicamocha treatment, 24 Dec 2026] Which of the map's houses the shaped canyon leaves without level ground → tools/chicamocha/houses.json, circles for the scene's places.none; tools/drop_houses.py then takes them out.
Run on the shaped grid:   python3 tools/chicamocha/houses.py && python3 tools/colombia_scenes.py chicamocha && python3 tools/drop_houses.py chicamocha"""
import gzip, json, os, struct, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chicamocha import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    from chicamocha import ground; from citylib.grid_edit import Grid
    old = os.path.join('/', 'dev', 'shm', 'chicamocha-before.gz'); open(old, 'wb').write(subprocess.run(['git', 'show', sys.argv[1] if len(sys.argv) > 1 else 'origin/main:routes/scenes/chicamocha-terrain.grid.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout)
    O, Z, i = ground.shaped(Grid(old)); os.remove(old); gy, gx = np.gradient(Z, i['cell']); steep = ndimage.maximum_filter(np.hypot(gx, gy), 3)
    raw = gzip.decompress(subprocess.run(['git', 'show', 'origin/main:routes/scenes/chicamocha-places.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout); n = struct.unpack('<I', raw[4:8])[0]; out = []
    for b in json.loads(raw[8:8 + n])['buildings']:
        x, y = way.local(b[0], b[1]); j, k = int(round((i['Y'][0] - y) / i['cell'])), int(round((x - i['X'][0]) / i['cell'])); fall = Z[j, k] - O[j, k]
        if (steep[j, k] > .62 or fall < -30) and i['m'][j, k] < 24000: out.append([b[0], b[1], 3])
    json.dump(out, open(os.path.join(HERE, 'houses.json'), 'w')); print(len(out), 'houses without level ground')


if __name__ == '__main__': main()
