#!/usr/bin/env python3
"""The last six kilometres drawn anew (the owner, 28 Dec 2026: "redraw last 6 km"): the old road ran straight at the narrow end of the great bridge. Now it swings round to it over the low bridges, so that the bridge stands side-on ahead,
rides out in a wide bend over the skerries and comes home facing it across the water. Every point keeps its step of ten metres and its height (none lower than 3.2 m, so that the swell stays under the road): length, climbs and the bridge's own metres stay.
    python3 tools/atlantic/loop.py      starts from the line as it was at BASE (git), so it can be run again"""
import math, os, re, subprocess
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); BASE, FILE = '6b7ea7de7', 'routes/parks/atlantic.gpx'; FROM = 17300
# (metre, compass): the way out, the swing to the bridge, over it, round the skerries, home to the west
TURNS = [(17650, 70), (18250, 74), (18700, 72), (19000, 40), (19330, -4), (19420, -7), (19585, -19), (19760, -32), (19850, -24), (20400, 82), (21700, 96), (22550, 262), (22750, 262), (23500, 262)]


def loop(P):
    la, lo = P[:, 0], P[:, 1]; R = 111319.49; kx = R * math.cos(math.radians(la.mean())); x, y = lo * kx, la * R; D = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; i = int(np.searchsorted(D, FROM)); d = D[i:]; h0 = math.degrees(math.atan2(x[i + 1] - x[i - 1], y[i + 1] - y[i - 1]))
    a, b = np.array([(D[i], h0)] + TURNS).T; g = np.radians(gaussian_filter1d(PchipInterpolator(a, b)(np.clip(d, None, 23500)), 4, mode='nearest')); s = np.diff(d); g = (g[1:] + g[:-1]) / 2; x[i:] = x[i] + np.r_[0, np.cumsum(np.sin(g) * s)]; y[i:] = y[i] + np.r_[0, np.cumsum(np.cos(g) * s)]; return y / R, x / kx


if __name__ == '__main__':
    s = subprocess.run(['git', 'show', f'{BASE}:{FILE}'], cwd=ROOT, capture_output=True, check=True, text=True).stdout; P = np.array([(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)"', s)]); la, lo = loop(P)
    open(os.path.join(ROOT, 'tools/atlantic/first.gpx'), 'w').write(s); q = re.findall(r'<trkpt lat="[-\d.]+" lon="[-\d.]+"[^>]*>\s*<ele>([-\d.]+)', s); h = np.array(q, float); n = int(FROM / 10); low = np.maximum(h, 3.2); k = np.clip((np.arange(len(h)) - n) / 20, 0, 1); h = np.round(np.where(h < 3.4, h + (gaussian_filter1d(low, 4) - h) * k, h), 1)
    it = iter(zip(la, lo, h, q)); one = lambda _: (lambda a, b, c, o: f'<trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{o if float(o) == c else f"{c:g}"}')(*next(it)); assert len(q) == len(P); open(os.path.join(ROOT, FILE), 'w').write(re.sub(r'<trkpt lat="[-\d.]+" lon="[-\d.]+">\s*<ele>[-\d.]+', one, s))
