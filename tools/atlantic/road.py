#!/usr/bin/env python3
"""The great bridge's line (the owner, 24 Dec 2026: work on the deck that looked straight past its top): the bend drawn tighter, bowed out over the strait as its sister in the pictures is.
Its ends stay where they are; only the points between them move, seaward of the chord.
    python3 tools/atlantic/road.py      starts from the line as it was at BASE (git), so it can be run again"""
import math, os, re, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); BASE, FILE = '9feab553', 'routes/parks/atlantic.gpx'
A, B, OUT, SKEW = 19398, 19792, 30, 1.25      # (m along; how far out; > 1: the bow's crown past the bridge's top)


def bow(la, lo):
    R = 6378137 * math.pi / 180; kx = R * math.cos(math.radians(la[0])); x, y = lo * kx, la * R; D = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    u = np.clip((D - A) / (B - A), 0, 1); k = OUT * np.sin(math.pi * u ** SKEW) ** 2; tx, ty = np.gradient(x), np.gradient(y); l = np.hypot(tx, ty); w = np.exp(-((D - (A + B) / 2) / 60) ** 2); nx, ny = (ty / l * w).sum(), (-tx / l * w).sum(); q = math.hypot(nx, ny); return (y + k * ny / q) / R, (x + k * nx / q) / kx, D


if __name__ == '__main__':
    s = subprocess.run(['git', 'show', f'{BASE}:{FILE}'], cwd=ROOT, capture_output=True, check=True, text=True).stdout; P = np.array([(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)"', s)]); la, lo, D = bow(*P.T)
    it = iter(zip(la, lo)); s = re.sub(r'<trkpt lat="[-\d.]+" lon="[-\d.]+"', lambda _: '<trkpt lat="%.6f" lon="%.6f"' % next(it), s); open(os.path.join(ROOT, FILE), 'w').write(s)
