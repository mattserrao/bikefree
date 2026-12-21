#!/usr/bin/env python3
"""Draw a far peak taller in a route's far grid, as the Remarkables were (newzealand_scenes.remarkables). [visual review, 21 Dec 2026]
(owner: "open views + enlarge" for great sights that stand too small in the picture: the Ortler from the Stelvio, Mount Jackson from Going-to-the-Sun)

    python3 tools/raise_peak.py <route> <lat> <lon> <radiusM> <factor> [--floorM 1500] [--dry]

Heights above floorM within radiusM of the peak are multiplied by factor, easing out smoothly to the radius; nothing within 4.7 km of the
road changes (the near ground takes over there). Writes routes/scenes/<route>-far.json. Run it once after far_terrain_route.py, not twice.
"""
import base64, json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def route_points(rid):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from iconic_scenes import line   # (every scene script shares this: the route's points)
    return line(rid)


def main():
    a = sys.argv[1:]; dry = '--dry' in a; a = [x for x in a if x != '--dry']
    floor = float(a.pop(a.index('--floorM') + 1)) if '--floorM' in a else 1500.
    rid, la, lo, rad, k = a[0], float(a[1]), float(a[2]), float(a[3]), float(a[4])
    path = os.path.join(ROOT, 'routes', 'scenes', f'{rid}-far.json'); d = json.load(open(path)); n, c = d['n'], d['cellM']
    H = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']
    la0, lo0 = d['center']; kx = 111320 * math.cos(math.radians(la0)); ii, jj = np.meshgrid(np.arange(n), np.arange(n))
    X = (ii - (n - 1) / 2) * c; Y = ((n - 1) / 2 - jj) * c
    px, py = (lo - lo0) * kx, (la - la0) * 110540; r = np.hypot(X - px, Y - py)
    P = route_points(rid)[::40]; D = np.min([np.hypot(X - (q[1] - lo0) * kx, Y - (q[0] - la0) * 110540) for q in P], axis=0)
    w = np.clip(1 - r / rad, 0, 1); w = w * w * (3 - 2 * w) * np.clip((D - 4700) / 1500, 0, 1)
    G = H + w * (k - 1) * np.clip(H - floor, 0, None)
    print(f'{rid}: peak {H[r < rad * .2].max():.0f} m → {G[r < rad * .2].max():.0f} m; {int((w > 0).sum())} cells changed')
    if dry: return
    q = np.clip(np.round(G - d['base']), 0, 32767).astype('<i2'); d['h'] = base64.b64encode(q.tobytes()).decode()
    json.dump(d, open(path, 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main()
