#!/usr/bin/env python3
"""[santorini treatment, 24 Dec 2026] The road as the ride lays it, every 2 m: lat, lon, height (tools/santorini/line.json.gz). Run again only if the road itself changes:   python3 tools/santorini/line.py"""
import glob, gzip, json, math, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); R = 6378137 * math.pi / 180

if __name__ == '__main__':
    P = [tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(glob.glob(os.path.join(ROOT, 'routes/*/santorini.gpx'))[0]).read())]; la, lo = [p[0] for p in P], [p[1] for p in P]; c = ((min(la) + max(la)) / 2, (min(lo) + max(lo)) / 2); k = R * math.cos(math.radians(c[0]))
    F = [list(map(float, l.split())) for l in subprocess.run(['node', os.path.join(HERE, 'frames.mjs')], capture_output=True, text=True, check=True).stdout.split('\n')]
    out = [[round(c[0] - z / R, 7), round(c[1] + x / k, 7), round(y, 2)] for x, z, rx, rz, y in F]; open(os.path.join(HERE, 'line.json.gz'), 'wb').write(gzip.compress(json.dumps(out, separators=(',', ':')).encode(), 9, mtime=0)); print(len(out), 'points', (len(out) - 1) * 2, 'm')
