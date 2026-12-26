"""[cairo, 25 Dec 2026] From where the road can see the pyramids, the Nile, the Citadel, the Step Pyramid and the Sphinx, worked out on the plan's own land: a line from the saddle to several points of each sight, stopped by the land, and in the city by the roofs.
  python3 -m cairo.views        (in tools/)"""
import json, sys
import numpy as np
from . import plan as P
X0, X1, Y0, Y1, C = -2600, 9400, -6900, 3200, 10
STREET = 13.5      # the city's roofs above their street
def field():
    xs, ys, H = P.land(X0, X1, Y0, Y1, C); X, Y = np.meshgrid(xs, ys); D, M = P.near(X, Y); town = (X > 6960) & (X < 8500) & (Y > 780) & (Y < 2560) & (D > 13); a = P.at(P.GATE); b = P.at(P.QUAY)
    lane = np.abs((X - a[0]) * (b[1] - a[1]) - (Y - a[1]) * (b[0] - a[0])) / np.hypot(*(b - a)) < 13; H = np.where(town & ~(lane & (X < a[0] + 60)), H + STREET, H); return xs, ys, H
def sampler(xs, ys, H):
    def f(x, y): i, j = (x - X0) / C, (Y1 - y) / C; i0, j0 = np.clip(i.astype(int), 0, len(xs) - 2), np.clip(j.astype(int), 0, len(ys) - 2); a, b = np.clip(i - i0, 0, 1), np.clip(j - j0, 0, 1); return (H[j0, i0] * (1 - a) + H[j0, i0 + 1] * a) * (1 - b) + (H[j0 + 1, i0] * (1 - a) + H[j0 + 1, i0 + 1] * a) * b
    return f
SOLID = {**P.PYR, 'Step Pyramid': P.STEP}
def solid(px, py, pz, skip):      # is this point inside another pyramid
    o = np.zeros(px.shape, bool)
    for n, (x, y, half, h, foot) in SOLID.items():
        if n != skip: r = np.maximum(np.abs(px - x), np.abs(py - y)); o |= pz < foot + h * (1 - r / half)
    return o
def sees(f, eye, to, skip=None):
    d = np.hypot(*(np.array(to[:2]) - eye[:2])); t = np.arange(12, d - 6, 9.0) / d; x, y, z = (eye[i] + (to[i] - eye[i]) * t for i in range(3)); z = z - 0.0
    return not (np.any(f(x, y) > z) or solid(x, y, z, skip).any())
def main():
    xs, ys, H = field(); f = sampler(xs, ys, H); out = {}; T = {**{n: (x, y, foot, h, 2 * half) for n, (x, y, half, h, foot) in P.PYR.items()}, 'Step Pyramid': (P.STEP[0], P.STEP[1], P.STEP[4], P.STEP[3], 170), 'Sphinx': (*P.SPHINX[:2], P.SPHINX[4], 34, 30), 'Citadel': (P.CITADEL[0], P.CITADEL[1], P.CITADEL[4], 70, 120)}
    for n, (x, y, foot, h, w) in T.items():
        R = []
        for m in np.arange(0, P.END, 40):
            e = (*P.at(m), P.height(m) + 2.6); d = float(np.hypot(x - e[0], y - e[1])); k = sum(sees(f, e, (x, y, foot + h * q), n) for q in (.98, .75, .5, .25, .08)) / 5; turn = (np.degrees(np.arctan2(x - e[0], y - e[1])) - P.heading(m) + 180) % 360 - 180; R.append((float(m), k, float(turn), float(np.degrees(np.arctan2(foot + h - e[2], d))), d))
        out[n] = R; run = None; print(n)
        good = [r for r in R if r[1] > 0 and abs(r[2]) < 40]; print('   in front of the rider for', len(good) * 40, 'm')
        for r in R + [(0, 0, 0, 0, 0)]:
            ok = r[1] > 0 and abs(r[2]) < 40
            if ok and run is None: run = [r]
            elif ok: run.append(r)
            elif run:
                if len(run) > 1: b = max(run, key=lambda q: q[1] * q[3]); print(f'   km {run[0][0] / 1000:5.2f}-{run[-1][0] / 1000:5.2f}  best at {b[0] / 1000:5.2f}: {b[1] * 100:3.0f} % of it, {b[2]:+4.0f}° to the side, {b[3]:4.1f}° high, {b[4]:.0f} m off')
                run = None
    side = [m for m in np.arange(0, P.END, 40) for e in [(*P.at(m), P.height(m) + 2.6)] if any(sees(f, e, (*(P.off(m, sd * d)), P.WATER + .5)) and abs(P.off(m, sd * d)[0] - P.nile(P.off(m, sd * d)[1])[0]) < P.nile(P.off(m, sd * d)[1])[1] - 5 for sd in (-1, 1) for d in (60, 120, 250))]
    print('Nile water beside the road: km', side and (round(side[0] / 1000, 2), round(side[-1] / 1000, 2)), len(side) * 40, 'm')
    can = [(m, max(H[(np.abs(ys - P.off(m, s * d)[1])).argmin(), (np.abs(xs - P.off(m, s * d)[0])).argmin()] for s in (-1, 1) for d in (15, 25, 35)) - P.height(m)) for m in np.arange(P.MOUTH, P.PASS, 60)]; print('canyon wall over the road:', ' '.join(f'{v:.0f}' for _, v in can)); print('steepest land in dunes', np.round(np.percentile(np.hypot(*np.gradient(H, C))[(P.near(*np.meshgrid(xs, ys))[1] > P.EDGE) & (P.near(*np.meshgrid(xs, ys))[1] < P.MOUTH - 300)], [50, 90, 99]), 2))
    return xs, ys, H, out
if __name__ == '__main__': main()
