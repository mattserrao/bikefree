#!/usr/bin/env python3
"""[teide treatment, 26 Dec 2026] The road goes on some 200 m past the old finish (owner: yes), almost level, in one easy bend towards the volcano, on to the square below the cable car.
Every metre up to the old finish stays as it was. Run once (it refuses a second time):   python3 tools/teide/line.py"""
import math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'routes/parks/teide.gpx'); K = 6378137 * math.pi / 180; NOTE = 'tools/teide/line.py'
LONG, STEP, BEND, UP = 208., 8., 20., .020      # metres more, between points, degrees turned to the left on the way, rise

if __name__ == '__main__':
    s = open(FILE).read(); assert NOTE not in s, 'the road goes on already'
    P = [tuple(map(float, q)) for q in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">\s*<ele>([-\d.]+)', s)]; (a0, b0, _), (la, lo, h) = P[-4], P[-1]; kx = K * math.cos(math.radians(la)); head = math.atan2((lo - b0) * kx, (la - a0) * K); g0 = .035; new = ''; n = int(LONG / STEP)
    for i in range(1, n + 1):
        u = i / n; a = head - math.radians(BEND) * u; la += STEP * math.cos(a) / K; lo += STEP * math.sin(a) / kx; h += STEP * (g0 + (UP * .6 - g0) * min(1, u * 1.6)); new += f'    <trkpt lat="{la:.7f}" lon="{lo:.7f}"><ele>{h:.1f}</ele></trkpt>\n'
    i = s.rindex('</trkpt>') + 9; s = s[:i] + new + s[i:]; s = s.replace('  <trk><name>', f'  <!-- the last {LONG:.0f} m, up to the square, are drawn by hand: {NOTE} -->\n  <trk><name>', 1) if '  <trk><name>' in s else s.replace('<trk>', f'<!-- the last {LONG:.0f} m are drawn by hand: {NOTE} --><trk>', 1); assert NOTE in s; open(FILE, 'w').write(s); print(f'{LONG:.0f} m more, now at {h:.0f} m')
