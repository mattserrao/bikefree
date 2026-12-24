#!/usr/bin/env python3
"""[ghisallo treatment, 24 Dec 2026] What grows on the land far from the road. build_places.py maps the cover (wood, meadow, houses, rock) of the corridor alone; past it the engine knows nothing and draws bare brown earth, which shows wherever a route looks across
a lake or a valley. This tool lays ESA WorldCover over the whole height grid's box and keeps the corridor's own finer cover where there is any. Run it once after build_places.py; run again, it changes nothing.
    python3 tools/far_cover.py <id> [--pad 0]        → routes/scenes/<id>-places.bin.gz, its landcover as wide as routes/scenes/<id>-terrain.grid.bin.gz (© ESA WorldCover project 2021, CC BY 4.0)"""
import gzip, json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib.landcover import worldcover_window
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# WorldCover's classes in the places file's: trees, shrub, grass, crops, built, bare, snow, water, marsh, mangrove, moss
CLASS = {10: 1, 20: 6, 30: 4, 40: 5, 50: 10, 60: 7, 70: 9, 80: 11, 90: 4, 95: 1, 100: 6}


def read(path):
    raw = gzip.decompress(open(path, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; start = 8 + n + (4 - (8 + n) % 4) % 4
    return raw[:4], json.loads(raw[8:8 + n]), raw[start:]


def write(path, magic, H, blob, note):
    H['landcover']['h'] = {'$bin': [0, len(blob)]}; H.setdefault('provenance', {}).setdefault('edits', []).append(note); js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4)
    open(path, 'wb').write(gzip.compress(magic + struct.pack('<I', len(js)) + js + blob, 9, mtime=0))


def wide(H, body, box, sample):
    """The cover over box (south, west, north, east) in the cells H has: the corridor's own where it is known, else what sample(lat, lon) says → (landcover header, bytes)        pure"""
    L = H['landcover']; o, l = L['h']['$bin']; own = np.frombuffer(body, np.uint8, l, o).reshape(L['ny'], L['nx']); c = L['cellM']; dy, dx = c / L['mlat'], c / L['mlon']; s, w, n, e = box
    up, left = max(0, math.ceil((n - L['north']) / dy)), max(0, math.ceil((L['west'] - w) / dx)); down, right = max(0, math.ceil((L['south'] - s) / dy)), max(0, math.ceil((e - L['east']) / dx))
    ny, nx = L['ny'] + up + down, L['nx'] + left + right; north, west = L['north'] + up * dy, L['west'] - left * dx
    J, I = np.mgrid[0:ny, 0:nx]; wc = sample(north - (J + .5) * dy, west + (I + .5) * dx); out = np.vectorize(lambda v: CLASS.get(int(v), 0), otypes=[np.uint8])(wc)
    part = out[up:up + L['ny'], left:left + L['nx']]; part[own > 0] = own[own > 0]
    return {**L, 'north': north, 'south': north - ny * dy, 'west': west, 'east': west + nx * dx, 'nx': nx, 'ny': ny}, out.tobytes()


def main(rid):
    p = os.path.join(ROOT, 'routes/scenes', f'{rid}-places.bin.gz'); magic, H, body = read(p); _, G, _ = read(os.path.join(ROOT, 'routes/scenes', f'{rid}-terrain.grid.bin.gz')); box = (G['south'], G['west'], G['north'], G['east']); L = H['landcover']
    if L['north'] >= box[2] and L['west'] <= box[1] and L['south'] <= box[0] and L['east'] >= box[3]: print('as wide as the ground already'); return
    _, sample = worldcover_window(box[0] - .01, box[1] - .01, box[2] + .01, box[3] + .01); o, l = L['h']['$bin']; N, blob = wide(H, body, box, sample)
    assert o == 0 and len(body) - l < 4, 'the cover must be the only data after the header'
    H['landcover'] = N; was = os.path.getsize(p); write(p, magic, H, blob, 'tools/far_cover.py'); print(f'{rid}: cover {N["nx"]} × {N["ny"]} cells, {was // 1024} → {os.path.getsize(p) // 1024} KB')


if __name__ == '__main__': main(sys.argv[1])
