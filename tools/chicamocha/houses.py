#!/usr/bin/env python3
"""[chicamocha treatment, 24 Dec 2026] Which of the map's houses the shaped canyon leaves without level ground → tools/chicamocha/houses.json, circles for the scene's places.none, and the level ground beside the road → tools/chicamocha/level.json; tools/drop_houses.py then takes them out.
Run on the shaped grid:   python3 tools/chicamocha/houses.py && python3 tools/colombia_scenes.py chicamocha && python3 tools/drop_houses.py chicamocha"""
import gzip, json, os, struct, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chicamocha import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HERE = os.path.dirname(os.path.abspath(__file__))


def spans(ok, least):
    out, a = [], None
    for k, v in enumerate([*ok, False]):
        if v and a is None: a = k
        if not v and a is not None: (k - a) * 10 >= least and out.append([a * 10, k * 10]); a = None
    return out


def main():
    from chicamocha import ground; from citylib.grid_edit import Grid
    old = os.path.join('/', 'dev', 'shm', 'chicamocha-before.gz'); open(old, 'wb').write(subprocess.run(['git', 'show', sys.argv[1] if len(sys.argv) > 1 else '4e6c7d17:routes/scenes/chicamocha-terrain.grid.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout)
    O, Z, i = ground.shaped(Grid(old)); os.remove(old); gy, gx = np.gradient(Z, i['cell']); steep = ndimage.maximum_filter(np.hypot(gx, gy), 3)
    raw = gzip.decompress(subprocess.run(['git', 'show', '4e6c7d17:routes/scenes/chicamocha-places.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout); n = struct.unpack('<I', raw[4:8])[0]; out = []
    for b in json.loads(raw[8:8 + n])['buildings']:
        x, y = way.local(b[0], b[1]); j, k = int(round((i['Y'][0] - y) / i['cell'])), int(round((x - i['X'][0]) / i['cell'])); fall = Z[j, k] - O[j, k]
        m = i['m'][j, k]; long_ = max(max(b[2][q::2]) - min(b[2][q::2]) for q in (0, 1)) / 10
        if ((steep[j, k] > .44 or fall < -30) and m < 24000) or (long_ > 23 and 1200 < m < 25700): out.append([b[0], b[1], 3])      # (and the long blank blocks along the country road)
    # where a wall or a fence can stand, and where a field can lie: every 10 m of the road, each side
    at = lambda m, l: (lambda x, y: float(ndimage.map_coordinates(Z, [[(i['Y'][0] - y) / i['cell']], [(x - i['X'][0]) / i['cell']]], order=1)[0]))(*way.xy(m, l)); level, flat = {}, {}
    for sd, q in (('left', -1), ('right', 1)):
        ok = [abs(at(m, 11 * q) - at(m, 7 * q)) < 1.6 and abs(at(m, 9 * q) - way.high(m)) < 2.2 for m in range(0, way.END, 10)]; level[sd] = spans([ok[k] and ok[max(0, k - 1)] and ok[min(len(ok) - 1, k + 1)] for k in range(len(ok))], 60)
        flat[sd] = [v for v in spans([all(abs(at(m, l * q) - way.high(m)) < 4.5 for l in (12, 24, 38)) for m in range(0, way.END, 10)], 90) if 19600 < v[0] < 25500]
    json.dump({'level': level, 'flat': flat}, open(os.path.join(HERE, 'level.json'), 'w')); print({k: len(v) for k, v in level.items()}, flat)
    json.dump(out, open(os.path.join(HERE, 'houses.json'), 'w')); print(len(out), 'houses without level ground')


if __name__ == '__main__': main()
