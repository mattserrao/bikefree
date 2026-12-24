#!/usr/bin/env python3
"""Which woods hide a lake from a look-out, and only those. [grid replacements, 24 Dec 2026]

    python3 tools/view_fan.py <route> <lake height m> "metre,fromDeg,toDeg[,reachM];…" [--tree 17]     → tools/sources/<route>-views.json: scene "viewLanes" circles ({ lat, lon, widthM })

From each look-out it follows the lines to the water over the baked ground (routes/scenes/<route>-terrain.grid.bin.gz) and marks where a tree this tall would stand in them. A scene script reads the file
(so it needs no ground to run): S['viewLanes'] += json.load(open(…)). Run it again after the ground or the road has changed."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import relief
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ground(rid):
    h, c, _ = relief.unpack(open(f'{ROOT}/routes/scenes/{rid}-terrain.grid.bin.gz', 'rb').read()); nx, ny = h['coarse']['nx'], h['coarse']['ny']
    C = np.cumsum(c.reshape(ny, nx).astype(np.uint16), axis=1, dtype=np.uint16) * h['scale'] + h['base']      # (rows are kept as differences)
    def at(la, lo):
        y = (h['north'] - la) / (h['north'] - h['south']) * (ny - 1); x = (lo - h['west']) / (h['east'] - h['west']) * (nx - 1); i, j = int(x), int(y); u, v = x - i, y - j
        return float((C[j, i] * (1 - u) + C[j, i + 1] * u) * (1 - v) + (C[j + 1, i] * (1 - u) + C[j + 1, i + 1] * u) * v) if 0 <= i < nx - 1 and 0 <= j < ny - 1 else None
    return at


def fan(rid, lake, looks, tree=17, eye=2.6):
    H = ground(rid); P = [tuple(map(float, m)) for m in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', open(f'{ROOT}/routes/parks/{rid}.gpx').read())]; out = []
    for m, a, b, reach in looks:
        la, lo, e = P[int(m) // 10]; k = 111320 * math.cos(math.radians(la)); at = lambda d, g: (la + d * math.cos(math.radians(g)) / 111320, lo + d * math.sin(math.radians(g)) / k); g = a
        while g <= b:
            top, wet = -9, None      # the nearest water seen on this line
            for d in range(60, int(reach), 40):
                z = H(*at(d, g))
                if z is None: break
                s = (z - e - eye) / d
                if abs(z - lake) < .4 and s >= top: wet = wet or d
                top = max(top, s)
            if wet:
                slope = (lake - e - eye) / (wet + 500); d = 30      # (half a kilometre of water open to the eye)
                while d < wet:
                    z = H(*at(d, g)); r = min(170, 26 + d * .13)
                    if z + tree > e + eye + slope * d and not any(math.hypot((q['lat'] - at(d, g)[0]) * 111320, (q['lon'] - at(d, g)[1]) * k) < r * .85 for q in out): la2, lo2 = at(d, g); out.append({'lat': round(la2, 6), 'lon': round(lo2, 6), 'widthM': round(r)})
                    d += r * .9
            g += 4
    return out


if __name__ == '__main__':
    tree = float(sys.argv[sys.argv.index('--tree') + 1]) if '--tree' in sys.argv else 17; looks = [(*map(float, q.split(',')), 9000)[:4] for q in sys.argv[3].split(';')]; F = fan(sys.argv[1], float(sys.argv[2]), looks, tree)
    json.dump(F, open(f'{ROOT}/tools/sources/{sys.argv[1]}-views.json', 'w'), separators=(',', ':')); print(len(F), 'circles')
