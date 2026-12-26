"""How much of Kyoto's ride has something of size beside the road, by the rule of tools/polish/ride_check.mjs (which does not know the houses that come from a street's kits): python3 tools/kyoto/share.py"""
import json, os, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, 'tools'))
from kyoto import forms, houses, plan, sights, things      # noqa: F401 (they fill forms.THINGS)
from kyoto.way import scene_xz
STEP = 50


def main():
    S = json.load(open(f'{R}/routes/scenes/kyoto.json')); box, P = {}, []; O = np.array(scene_xz(0, 0), float); M = np.linalg.inv(np.array([np.array(scene_xz(1000, 0), float) - O, np.array(scene_xz(0, 1000), float) - O]).T / 1000)      # (the scene's metres → the plan's)
    for q in S['street']['items']:
        n = q['asset']
        if n not in forms.THINGS or 'xz' not in q: continue
        if n not in box: v = np.array(forms.THINGS[n](True).V, float).reshape(-1, 3); a, b = v.min(0), v.max(0); box[n] = (b[1], max(b[0] - a[0], b[2] - a[2]))
        k = q.get('scale', 1); h, w = box[n]; x, y = M @ (np.array(q['xz'], float) - O); P.append((x, y, h * k, w * k))
    rows = S['treeRows']; rows = rows if isinstance(rows, list) else rows.get('rows', rows.get('zones', []))
    for z, h, w in [(z, 6.5, 8) for z in S['sakura']['rows']] + [(z, 8, 7) for z in rows if 'fromM' in z]:
        for m in np.arange(z['fromM'], z['toM'], z['everyM']):
            for sd in ('left', 'right'):
                if z.get('side') in (None, 'both', sd): c = plan.off(m / .99888, (1 if sd == 'right' else -1) * z['lateralM']); P.append((c[0], c[1], h * z.get('scale', 1), w * z.get('scale', 1)))
    P = np.array(P); ok = []; at = np.arange(0, plan.END, STEP)
    for s in at:
        p, f = np.array(plan.at(s)), np.array(plan.way(s)); d = P[:, :2] - p; along = d @ f; l = np.abs(d[:, 0] * f[1] - d[:, 1] * f[0]) - P[:, 3] * .3; r = np.hypot(*d.T)
        ok.append(bool(((along >= -10) & (r <= 110) & (l < 42) & (np.maximum(P[:, 2], P[:, 3] * .35) / np.maximum(12, r) > .16)).any()))
    run = worst = end = 0
    for s, v in zip(at, ok):
        run = 0 if v else run + STEP
        if run > worst: worst, end = run, s
    print(f'something of size beside the road on {100 * np.mean(ok):.0f} % of the ride; the longest stretch without: {worst} m, to {end:.0f} m; without:', [int(s) for s, v in zip(at, ok) if not v])


if __name__ == '__main__': main()
