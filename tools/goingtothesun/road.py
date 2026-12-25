#!/usr/bin/env python3
"""Draws the shorter road: the real one (git: BASE) through squeeze.py, one way. Apgar gets its village street along the foot of Lake McDonald, the Loop a bend wide enough to ride with its two legs well apart,
and the last kilometre rounds the foot of St. Mary Lake and comes back down its east shore, so that the finish looks up the lake (owner, 24 Dec 2026).
Writes routes/parks/goingtothesun.gpx:      python3 tools/goingtothesun/road.py"""
import math, os, re, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from goingtothesun.squeeze import xy, height, LAT0, LON0, KX, KY
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); BASE = 'd8bc7a792943405f75a218a0b628f8e4525d62a0'; GPX = 'routes/parks/goingtothesun.gpx'
START = [(-7935, -6452), (-7900, -6446), (-7860, -6441), (-7800, -6470), (-7740, -6480), (-7680, -6440), (-7620, -6418), (-7570, -6400)]      # Apgar's street, east and west metres from Logan Pass
END = [(6838, 3030), (6856, 3095), (6874, 3155), (6892, 3208), (6922, 3244), (6962, 3236), (6986, 3190), (6990, 3120), (6974, 3010), (6958, 2900), (6952, 2800), (6956, 2700), (6968, 2600), (6984, 2500), (6993, 2400), (6992, 2352)]      # round the lake's foot, the finish on its shore
MAXUP, MAXDOWN = .076, .080


def even(x, y, z, step):
    s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; u = np.arange(0, s[-1], step); return np.interp(u, s, x), np.interp(u, s, y), np.interp(u, s, z)


def loop(x, y, z):
    """The Loop: its lower leg moved out over the valley, its upper leg into the slope, a round bend between them."""
    k = int(np.argmin(np.where((np.arange(len(x)) * 5 > 10000) & (np.arange(len(x)) * 5 < 17000), x + 0., 1e9))); d = np.arange(len(x)) * 5. - k * 5.; nx, ny = .50, .866      # square to both legs, up the slope
    away = 47 * np.clip((900 - np.abs(d)) / 520, 0, 1) ** 1.0; away = smooth(away, 14); x = x + np.where(d > 0, 1, -1) * away * nx; y = y + np.where(d > 0, 1, -1) * away * ny
    a, b = k - 12, k + 12; cx, cy = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; r = math.hypot(x[b] - x[a], y[b] - y[a]) / 2; t0, t1 = math.atan2(y[a] - cy, x[a] - cx), math.atan2(y[b] - cy, x[b] - cx); t1 -= 2 * math.pi * (t1 > t0); t = np.linspace(t0, t1, 28)[1:-1]
    zz = np.linspace(z[a], z[b], 28)[1:-1]; return np.r_[x[:a + 1], cx + r * np.cos(t), x[b:]], np.r_[y[:a + 1], cy + r * np.sin(t), y[b:]], np.r_[z[:a + 1], zz, z[b:]]


def capped(z, step):
    """No steeper than a park road over a hundred metres."""
    z = np.array(z)
    for _ in range(4000):
        g = np.diff(z); over = np.where(g > MAXUP * step, g - MAXUP * step, np.where(g < -MAXDOWN * step, g + MAXDOWN * step, 0)) * .45
        if np.abs(over).max() < 1e-4: break
        z[:-1] += over; z[1:] -= over
    return z


def build():
    t = subprocess.run(['git', 'show', f'{BASE}:{GPX}'], cwd=ROOT, capture_output=True, check=True, text=True).stdout; P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"[^>]*>\s*<ele>([-\d.]+)', t)]); P = P[:len(P) // 2 + 1]
    x, y = xy(P[:, 0], P[:, 1]); z = height(P[:, 2]); x, y, z = even(x, y, z, 5.); n = np.arange(len(x)) * 5.
    keep = (n > 40) & (n < 32420) & ~((n > 3780) & (n < 4010)) & ~((n > 28500) & (n < 28780)); x, y, z = even(x[keep], y[keep], z[keep], 5.); x, y, z = loop(x, y, z); x, y, z = even(x, y, z, 5.); x, y = smooth(x, 6, mode='nearest'), smooth(y, 6, mode='nearest')
    s, e = np.array(START, float), np.array(END, float); x = np.r_[s[:, 0], x, e[:, 0]]; y = np.r_[s[:, 1], y, e[:, 1]]; z = np.r_[np.linspace(963.4, 965.5, len(s)), z, np.interp(np.arange(len(e)), [0, 3, 6, len(e) - 1], [1218.0, 1216.6, 1215.6, 1215.0])]
    x, y, z = even(x, y, z, 5.); x, y = smooth(x, 3.2, mode='nearest'), smooth(y, 3.2, mode='nearest'); x, y, z = even(x, y, z, 10.); return x, y, smooth(capped(smooth(z, 8, mode='nearest'), 10.), 3, mode='nearest')


if __name__ == '__main__':
    x, y, z = build(); la, lo = LAT0 + y / KY, LON0 + x / KX
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Going-to-the-Sun Road</name><desc>Apgar → Logan Pass → St. Mary, Glacier National Park, Montana. The real road drawn together to under half its length (tools/goingtothesun/squeeze.py). Routed with BRouter on OpenStreetMap data (© OpenStreetMap contributors, ODbL); elevation from AWS Terrain Tiles.</desc></metadata>
  <trk><name>Going-to-the-Sun Road</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, z)) + '  </trkseg></trk>\n</gpx>\n')
    h = np.unwrap(np.arctan2(np.gradient(y), np.gradient(x))); r = 10 / np.maximum(np.abs(np.gradient(h)), 1e-6); g = (z[10:] - z[:-10]); up = np.maximum(np.diff(smooth(z, 2)), 0).sum()
    print(f'{len(x) / 100:.2f} km, up {up:.0f} m, top {z.max():.0f} m at km {z.argmax() / 100:.1f}, steepest 100 m {g.max():.1f} / {g.min():.1f} %, tightest bends', [(round(float(k) / 100, 2), int(r[k])) for k in np.flatnonzero((r < 45) & (r <= np.roll(r, 1)) & (r <= np.roll(r, -1)))])
